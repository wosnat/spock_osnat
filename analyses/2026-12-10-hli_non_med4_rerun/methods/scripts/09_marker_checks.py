"""Methods phase B, deliverable 1: marker checks (proposal Controls table, decision 5.34), then the
unit table recomputed after marker removals.

Marker genes are control genes, not hli. For each experiment with a marker set, each marker's call
at each kept time point is made with hli_method.gene_call from differential_expression_by_gene rows
(listed = a row exists at that time point; significant = expression_status significant_up/down).
Independent check: the same cells from response_matrix(group_by='timepoint')
(up -> up, down -> down, not_responded -> not_changed, not_known -> not_measured).

Pass rule (coordinator decision after code review, recorded in decisions_log.md): markers are
counted by gene NAME (the marker name searched, query_name in marker_sets.csv: pstS x2, phoR x3,
idiA2 -> idiA, pstS2 -> pstS each count as one name). A name is up if any of its copies is called up
at one or more kept time points. The denominator is the names MEASURED (any copy measured at >= 1
kept time point); unmeasured names are listed. Needed = ceil(measured names / 2); iron: 1 of 2.
The old per-copy count is kept in *_per_copy columns for comparison.
MIT9313 phosphate: the KG calls PMT_0995 and PMT_0996 (both named phoR) "fragment, likely
pseudogene". The check is computed with them (the frozen set; this is the call) and without them;
a disagreement is flagged.
Status: pass / fail (experiment removed from its unit) / no marker check (stress without markers) /
not applicable (not stress, unclear, control).

Outputs (methods/data/): marker_gene_calls.csv, marker_checks.csv, testable_units.csv (recomputed),
testable.csv (adds in_unit_after_markers)
Run from the repo root (after 06_testable.py):
  uv run python analyses/2026-12-10-hli_non_med4_rerun/methods/scripts/09_marker_checks.py
"""
import math
import sys
from pathlib import Path

import pandas as pd
from multiomics_explorer import GraphConnection, differential_expression_by_gene, response_matrix

M = Path("analyses/2026-12-10-hli_non_med4_rerun/methods")
sys.path.insert(0, str(M))
import hli_method as hm  # noqa: E402

D = M / "data"
ex = pd.read_csv(D / "experiments.csv", encoding="utf-8", keep_default_na=False)
mk = pd.read_csv(D / "marker_sets.csv", encoding="utf-8", keep_default_na=False)
tt = pd.read_csv(D / "testable.csv", encoding="utf-8", keep_default_na=False)
PSEUDO = set(mk.loc[mk["note"] != "", "locus_tag"])
MAP_RM = {"up": "up", "down": "down", "not_responded": "not_changed", "not_known": "not_measured"}

calls, warns = [], []
with GraphConnection() as conn:
    for e, g in mk.assign(exp=mk["applies_to_experiments"].str.split(";")).explode("exp").groupby("exp"):
        er = ex.set_index("experiment_id").loc[e]
        org, scope = er["organism"], er["table_scope"]
        kept = er["kept_timepoints"].split(";")
        tags = sorted(g["locus_tag"])
        r = differential_expression_by_gene(organism=org, locus_tags=tags, experiment_ids=[e], limit=None, conn=conn)
        assert r["returned"] == r["total_matching"]
        warns += [f"{e}: {w}" for w in r.get("warnings", [])]
        rows = {(x["locus_tag"], x["timepoint"]): x for x in r["results"]}
        assert len(rows) == r["returned"], f"{e}: duplicate (locus_tag, timepoint) rows"
        rm = response_matrix(genes=tags, organism=org, experiment_ids=[e], group_by="timepoint", conn=conn)
        warns += [f"{e} response_matrix: {w}" for w in rm.attrs.get("warnings", [])]
        tpmap = {k: v.get("timepoint") for k, v in rm.attrs.get("timepoints", {}).items()}
        order = {v.get("timepoint"): v.get("timepoint_order") for v in rm.attrs.get("timepoints", {}).values()}
        for t in tags:
            gr = g[g["locus_tag"] == t].iloc[0]
            for tp in kept:
                x = rows.get((t, tp))
                status = x["expression_status"] if x else ""
                sig = status.startswith("significant")
                direction = status.replace("significant_", "") if sig else ""
                call = hm.gene_call(scope, x is not None, sig, direction)
                col = next((k for k, v in tpmap.items() if v == tp), None)
                if col is None:  # a time point no gene has a row for: match by order
                    tord = int(tt.loc[(tt.experiment_id == e) & (tt.timepoint == tp), "timepoint_order"].iloc[0])
                    col = next((k for k in rm.columns if k.endswith(f"|{tord}")), None)
                rmc = MAP_RM.get(rm.loc[t, col], rm.loc[t, col]) if (col is not None and t in rm.index) else "absent"
                calls.append({"experiment_id": e, "organism": org, "marker_set": gr["marker_set"],
                              "marker_name": gr["query_name"], "locus_tag": t,
                              "gene_name": gr["gene_name"], "product": gr["product"], "timepoint": tp,
                              "table_scope": scope, "listed": x is not None, "expression_status": status,
                              "log2fc": x["log2fc"] if x else None, "padj": x["padj"] if x else None,
                              "call": call, "response_matrix_call": rmc, "check_agrees": call == rmc,
                              "pseudogene_fragment": t in PSEUDO})
gc = pd.DataFrame(calls)
gc.to_csv(D / "marker_gene_calls.csv", index=False, encoding="utf-8")
print(f"marker gene calls: {len(gc)} rows; response_matrix disagreements: {int((~gc.check_agrees).sum())}")


def verdict(sub):
    """By name: measured names, up names, needed, pass, up names list, unmeasured names list."""
    up = sub.groupby("marker_name")["call"].apply(lambda s: "up" in set(s))
    meas = sub.groupby("marker_name")["call"].apply(lambda s: any(c != "not_measured" for c in s))
    n, k = int(meas.sum()), int((up & meas).sum())
    need = 1 if sub["marker_set"].iloc[0] == "iron" else math.ceil(n / 2)
    return n, k, need, k >= need, ";".join(sorted(up[up].index)), ";".join(sorted(meas[~meas].index))


def verdict_per_copy(sub):
    per = sub.groupby("locus_tag")["call"].apply(lambda s: "up" in set(s))
    n, k = len(per), int(per.sum())
    need = math.ceil(n / 2)
    return n, k, need, k >= need, ";".join(sorted(per[per].index))


res = []
for e, sub in gc.groupby("experiment_id"):
    n, k, need, ok, ups, unmeas = verdict(sub)
    n0, k0, need0, ok0, ups0 = verdict_per_copy(sub)
    row = {"experiment_id": e, "organism": sub["organism"].iloc[0], "marker_set": sub["marker_set"].iloc[0],
           "kept_timepoints": ";".join(sub["timepoint"].unique()),
           "n_names": sub["marker_name"].nunique(), "n_names_measured": n, "names_not_measured": unmeas,
           "n_names_up": k, "n_needed": need, "pass": ok, "names_up": ups,
           "n_markers_per_copy": n0, "n_up_per_copy": k0, "n_needed_per_copy": need0, "pass_per_copy": ok0,
           "copies_up": ups0, "rule_changes_status": ok != ok0}
    nop = sub[~sub["pseudogene_fragment"]]
    if len(nop) < len(sub):
        n2, k2, need2, ok2, ups2, _ = verdict(nop)
        row.update({"n_names_measured_without_fragments": n2, "n_names_up_without_fragments": k2,
                    "n_needed_without_fragments": need2, "pass_without_fragments": ok2,
                    "names_up_without_fragments": ups2, "with_without_disagree": ok != ok2})
    res.append(row)
mc = pd.DataFrame(res)

# experiment status for every experiment
st = ex[["organism", "experiment_id", "class", "stress_kind", "unit_id", "role", "marker_set"]].copy()
mstat = dict(zip(mc["experiment_id"], mc["pass"]))


def status(r):
    if r.experiment_id in mstat:
        return "pass" if mstat[r.experiment_id] else "fail_removed_from_unit"
    if r["class"] in ("stress", "sensitivity_only") and r.marker_set in ("no marker check", "not specified in proposal (MED4 reference)"):
        return "no marker check"
    return "not applicable"


st["marker_status"] = st.apply(status, axis=1)
mc = st.merge(mc.drop(columns=["organism", "marker_set"]), on="experiment_id", how="left")
mc = mc[mc["class"] != "dropped"].sort_values(["role", "organism", "unit_id", "experiment_id"])
mc.to_csv(D / "marker_checks.csv", index=False, encoding="utf-8")
pd.set_option("display.width", 250)
print(mc[mc["marker_status"].isin(["pass", "fail_removed_from_unit"])].drop(columns=["class", "role", "stress_kind"]).to_string(index=False))

# recompute testable units after removals
removed = set(mc.loc[mc["marker_status"] == "fail_removed_from_unit", "experiment_id"])
tt["marker_status"] = tt["experiment_id"].map(dict(zip(st["experiment_id"], st["marker_status"])))
tt["in_unit_after_markers"] = (tt["unit_id"] != "") & ~tt["experiment_id"].isin(removed)
tt.to_csv(D / "testable.csv", index=False, encoding="utf-8")
use = tt[tt["unit_id"] != ""]
rows = []
for keys, g in use.groupby(["role", "organism", "class", "stress_kind", "unit_id"]):
    k = g[g["in_unit_after_markers"]]
    rows.append(dict(zip(["role", "organism", "class", "stress_kind", "unit_id"], keys)) | {
        "experiments": ";".join(sorted(g["experiment_id"].unique())),
        "experiments_removed_by_markers": ";".join(sorted(set(g["experiment_id"]) & removed)),
        "marker_status": ";".join(sorted(set(g["marker_status"]))),
        "n_timepoints_kept": k[["experiment_id", "timepoint"]].drop_duplicates().shape[0],
        "n_testable_up": int(k.loc[k.direction == "up", "testable"].sum()),
        "n_testable_down": int(k.loc[k.direction == "down", "testable"].sum()),
        "n_testable_up_before_markers": int(g.loc[g.direction == "up", "testable"].sum()),
        "n_testable_down_before_markers": int(g.loc[g.direction == "down", "testable"].sum())})
units = pd.DataFrame(rows)
units["testable_up"] = units["n_testable_up"] > 0
units["testable_down"] = units["n_testable_down"] > 0
units["testable_either"] = units["testable_up"] | units["testable_down"]
units.to_csv(D / "testable_units.csv", index=False, encoding="utf-8")
print(units[units.role == "target"].drop(columns=["experiments", "role"]).to_string(index=False))
print("\nwarnings:")
for w in sorted(set(warns)):
    print("  ", w)
(D / "qc_09_warnings.txt").write_text("\n".join(sorted(set(warns))) + "\n", encoding="utf-8")
