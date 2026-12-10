"""Methods phase B, deliverable 3: comparison-set calls (ribosomal proteins, chaperones, oxidative
stress = Cyanorak D.1.4, photosystem II) per unit x direction, target strains and MED4.

No hli set is tested here. Testable time points and units are the hli-defined ones after the marker
checks (testable.csv: testable and in_unit_after_markers). Per organism, one gene_set_enrichment call
with the four sets over the experiments of its units (background='auto', include_nonsignificant=True);
raw p only. Chain (hli_method): Simes over an experiment's testable time points -> Simes over the
unit's experiments -> BH per gene set and direction over every testable unit of the family
(family 1: target units, stress + not stress + unclear; family 2: MED4 units, stress + not stress +
unclear; MED4 light-onset conditions are not in it). Called at q < 0.05. Unit call: up if called up
(mixed flag if also called down); down if only called down.
"up at k of n time points": n = the unit's testable time points in that direction, k = those with raw
time-point p < 0.05 for the set.
A testable time point with no tool row (set absent from the background) would get p = 1 and is counted
in n_no_tool_row.
Outputs (methods/data/): comparison_set_calls.csv, comparison_set_timepoints.csv,
  qc_ribosomal_negative_control.csv
Run from the repo root (after 09_marker_checks.py):
  uv run python analyses/2026-12-10-hli_non_med4_rerun/methods/scripts/11_comparison_set_calls.py
"""
import sys
from pathlib import Path

import pandas as pd
from multiomics_explorer import GraphConnection, gene_set_enrichment

M = Path("analyses/2026-12-10-hli_non_med4_rerun/methods")
sys.path.insert(0, str(M))
import hli_method as hm  # noqa: E402

D = M / "data"
tt = pd.read_csv(D / "testable.csv", encoding="utf-8", keep_default_na=False)
tt["testable"] = tt["testable"].map(hm._truthy)
tt["in_unit_after_markers"] = tt["in_unit_after_markers"].map(hm._truthy)
comp = pd.read_csv(D / "comparison_sets.csv", encoding="utf-8")
SETS = ["ribosomal_proteins", "chaperones", "oxidative_stress", "photosystem_II"]
fam_of = {"target": "target", "reference_MED4": "MED4"}
use = tt[tt["role"].isin(fam_of) & tt["in_unit_after_markers"] & (tt["class"] != "control")].copy()
use["family"] = use["role"].map(fam_of)

tps, warns = [], []
with GraphConnection() as conn:
    for org, g in use.groupby("organism"):
        ids = sorted(g["experiment_id"].unique())
        sets = {s: comp.loc[(comp.organism == org) & (comp.set_name == s), "locus_tag"].tolist() for s in SETS}
        res = gene_set_enrichment(organism=org, experiment_ids=ids, gene_sets=sets, include_nonsignificant=True, conn=conn)
        warns += [f"{org}: {w}" for w in res.warnings]
        r = res.results[["experiment_id", "timepoint", "direction", "term_id", "count", "gene_ratio", "bg_ratio",
                         "pvalue", "fold_enrichment", "background_mode"]].rename(columns={"term_id": "set_name"})
        for s in SETS:
            x = g.merge(r[r.set_name == s], on=["experiment_id", "timepoint", "direction"], how="left",
                        validate="one_to_one")
            x["set_name"] = s
            x["tool_row"] = x["pvalue"].notna()
            x["pvalue"] = x["pvalue"].fillna(1.0)
            tps.append(x)
tp = pd.concat(tps, ignore_index=True)
tp.to_csv(D / "comparison_set_timepoints.csv", index=False, encoding="utf-8")

rows = []
for (fam, s, d), g in tp.groupby(["family", "set_name", "direction"]):
    unit_p, info = {}, {}
    for u, gu in g.groupby("unit_id"):
        ch = hm.unit_chain(gu.to_dict("records"))
        unit_p[u] = ch["unit_p"]
        te = gu[gu["testable"]]
        info[u] = {"organism": gu["organism"].iloc[0], "class": gu["class"].iloc[0],
                   "stress_kind": gu["stress_kind"].iloc[0],
                   "n_testable_timepoints": len(te), "k_timepoints_p_lt_0.05": int((te["pvalue"] < 0.05).sum()),
                   "n_kept_timepoints": gu[["experiment_id", "timepoint"]].drop_duplicates().shape[0],
                   "experiment_p": ";".join(f"{e}={v['p']:.3g}" for e, v in ch["experiments"].items()),
                   "n_no_tool_row": int((~te["tool_row"]).sum())}
    calls = hm.bh_calls(unit_p)
    nfam = sum(p is not None for p in unit_p.values())
    for u in unit_p:
        rows.append({"family": fam, "set_name": s, "direction": d, "unit_id": u, **info[u],
                     "unit_p": unit_p[u], "bh_q": calls[u]["q"], "called": calls[u]["called"],
                     "bh_family_size": nfam})
cc = pd.DataFrame(rows)
up = cc[cc.direction == "up"].set_index(["family", "set_name", "unit_id"])
dn = cc[cc.direction == "down"].set_index(["family", "set_name", "unit_id"])
w = up[["organism", "class", "stress_kind", "unit_p", "bh_q", "called", "n_testable_timepoints",
        "k_timepoints_p_lt_0.05", "bh_family_size"]].add_suffix("_up").join(
    dn[["unit_p", "bh_q", "called", "n_testable_timepoints", "k_timepoints_p_lt_0.05", "bh_family_size"]].add_suffix("_down"),
    how="outer")
w = w.rename(columns={"organism_up": "organism", "class_up": "class", "stress_kind_up": "stress_kind"})
calls2 = [hm.unit_set_call(bool(a) if a == a else False, bool(b) if b == b else False)
          for a, b in zip(w["called_up"], w["called_down"])]
w["unit_call"] = [c[0] for c in calls2]
w["mixed"] = [c[1] for c in calls2]
w["up_at_k_of_n"] = [f"{int(k)} of {int(n)}" if n == n else "" for k, n in
                     zip(w["k_timepoints_p_lt_0.05_up"], w["n_testable_timepoints_up"])]
w["down_at_k_of_n"] = [f"{int(k)} of {int(n)}" if n == n else "" for k, n in
                       zip(w["k_timepoints_p_lt_0.05_down"], w["n_testable_timepoints_down"])]
w["testable_up"] = w["unit_p_up"].notna()
w["testable_down"] = w["unit_p_down"].notna()
w = w.reset_index().sort_values(["family", "set_name", "class", "organism", "unit_id"])
w.to_csv(D / "comparison_set_calls.csv", index=False, encoding="utf-8")
pd.set_option("display.width", 250)
print(w[["family", "set_name", "unit_id", "class", "unit_p_up", "bh_q_up", "unit_p_down", "bh_q_down", "unit_call",
         "mixed", "up_at_k_of_n", "down_at_k_of_n"]].to_string(index=False))

# ribosomal negative-control summary (target stress units)
rb = w[(w.family == "target") & (w.set_name == "ribosomal_proteins") & (w["class"] == "stress")]
summ = pd.DataFrame([{
    "family": "target", "set_name": "ribosomal_proteins", "class": "stress",
    "n_stress_units": len(rb), "n_testable_up": int(rb["testable_up"].sum()),
    "n_called_up": int((rb["called_up"] == True).sum()),  # noqa: E712
    "units_called_up": ";".join(rb.loc[rb["called_up"] == True, "unit_id"]),  # noqa: E712
    "n_testable_down": int(rb["testable_down"].sum()), "n_called_down": int((rb["called_down"] == True).sum()),  # noqa: E712
    "units_called_down": ";".join(rb.loc[rb["called_down"] == True, "unit_id"])}])  # noqa: E712
summ.to_csv(D / "qc_ribosomal_negative_control.csv", index=False, encoding="utf-8")
print("\nribosomal negative control:\n" + summ.T.to_string())
print(f"\ntestable time points without a tool row: {int(((~tp.tool_row) & tp.testable).sum())}")
(D / "qc_11_warnings.txt").write_text("\n".join(sorted(set(warns))) + "\n", encoding="utf-8")
for x in sorted(set(warns)):
    print("  ", x[:300])
