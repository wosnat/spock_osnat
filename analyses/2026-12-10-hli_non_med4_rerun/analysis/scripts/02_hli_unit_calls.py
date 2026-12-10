"""Analysis phase A, steps 2-3: hli unit calls, kind x strain calls, and the prediction-1 decision rule.

Chain (methods/hli_method.py): Simes over an experiment's testable time points -> Simes over the unit's
experiments -> BH per direction over every testable unit of the family (target: stress + not stress +
unclear; MED4 reference: its own family; light-onset control and NATL2A axenic darkness not in either).
Called at q < 0.05. Unit call via hm.unit_set_call (up, mixed flag if also called down; down if only down).
Output columns match methods/data/comparison_set_calls.csv (family, set_name = hli) plus `status`.

Decision rule (proposal "Decision rule"), applied mechanically to the target family; the same steps
applied to MED4 and labelled reference. Kind testable = at least one of its units testable in the up
direction (the direction the rule reads); the either-direction count is reported beside it.
Fisher: one-sided (alternative='greater'), rows stress / not stress, columns hli up / not up, over
units testable in the up direction.

Also written to the JSON: kinds grouped by kind ("plastic (MIT9312, NATL2A)") and an exploratory Fisher
"fragility" block (not part of the decision rule): the not-stress units called up; p with them set to not up;
p with one more stress unit up.

Outputs (analysis/data/): hli_unit_calls.csv, hli_kind_calls.csv, prediction1_reading.json,
  prediction1_steps.csv, hli_strain_summary.csv, qc_testable_units_check.csv
Run from the repo root (after 01):
  uv run python analyses/2026-12-10-hli_non_med4_rerun/analysis/scripts/02_hli_unit_calls.py
"""
import json
import sys
from pathlib import Path

import pandas as pd
from scipy.stats import fisher_exact

A = Path("analyses/2026-12-10-hli_non_med4_rerun")
M, AN = A / "methods", A / "analysis"
sys.path.insert(0, str(M))
import hli_method as hm  # noqa: E402

D, OUT = M / "data", AN / "data"
tp = pd.read_csv(OUT / "hli_timepoints.csv", encoding="utf-8", keep_default_na=False)
for c in ("testable", "tool_row", "in_unit_after_markers"):
    tp[c] = tp[c].map(hm._truthy)
tp["pvalue"] = tp["pvalue"].astype(float)
tu = pd.read_csv(D / "testable_units.csv", encoding="utf-8", keep_default_na=False)
for c in ("testable_up", "testable_down", "testable_either"):
    tu[c] = tu[c].map(hm._truthy)

fam = tp[tp["class"] != "sensitivity_only"]
rows = []
for (f, d), g in fam.groupby(["family", "direction"]):
    unit_p, info = {}, {}
    for u, gu in g.groupby("unit_id"):
        ch = hm.unit_chain(gu.to_dict("records"))
        unit_p[u] = ch["unit_p"]
        te = gu[gu["testable"]]
        best = min(ch["experiments"].items(), key=lambda kv: kv[1]["p"])[0] if ch["experiments"] else ""
        info[u] = {"organism": gu["organism"].iloc[0], "class": gu["class"].iloc[0],
                   "stress_kind": gu["stress_kind"].iloc[0],
                   "n_testable_timepoints": len(te), "k_timepoints_p_lt_0.05": int((te["pvalue"] < 0.05).sum()),
                   "experiment_p": ";".join(f"{e}={v['p']:.3g}" for e, v in ch["experiments"].items()),
                   "min_p_experiment": best}
    calls = hm.bh_calls(unit_p)
    nfam = sum(p is not None for p in unit_p.values())
    for u in unit_p:
        rows.append({"family": f, "set_name": "hli", "direction": d, "unit_id": u, **info[u],
                     "unit_p": unit_p[u], "bh_q": calls[u]["q"], "called": calls[u]["called"], "bh_family_size": nfam})
cc = pd.DataFrame(rows)
cc.to_csv(OUT / "qc_hli_unit_calls_long.csv", index=False, encoding="utf-8")
up = cc[cc.direction == "up"].set_index(["family", "set_name", "unit_id"])
dn = cc[cc.direction == "down"].set_index(["family", "set_name", "unit_id"])
w = up[["organism", "class", "stress_kind", "unit_p", "bh_q", "called", "n_testable_timepoints",
        "k_timepoints_p_lt_0.05", "bh_family_size"]].add_suffix("_up").join(
    dn[["organism", "class", "stress_kind", "unit_p", "bh_q", "called", "n_testable_timepoints",
        "k_timepoints_p_lt_0.05", "bh_family_size"]].add_suffix("_down"),
    how="outer")
for c in ("organism", "class", "stress_kind"):  # a unit with rows in one direction only keeps its labels
    w[c] = w[f"{c}_up"].where(w[f"{c}_up"].notna(), w[f"{c}_down"])
w = w.drop(columns=[f"{c}_{d}" for c in ("organism", "class", "stress_kind") for d in ("up", "down")])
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
w["status"] = ["tested" if (a or b) else "not testable" for a, b in zip(w["testable_up"], w["testable_down"])]
w = w.reset_index()
up_exp = up["min_p_experiment"].reset_index().rename(columns={"min_p_experiment": "min_p_experiment_up"})
up_ep = up["experiment_p"].reset_index().rename(columns={"experiment_p": "experiment_p_up"})
w = w.merge(up_exp, on=["family", "set_name", "unit_id"], how="left", validate="one_to_one").merge(
    up_ep, on=["family", "set_name", "unit_id"], how="left", validate="one_to_one")

# units removed by markers (not in the family): listed with status
fam_of = {"target": "target", "reference_MED4": "MED4"}
missing = tu[tu["role"].isin(fam_of) & (tu["class"] != "control") & ~tu["unit_id"].isin(w["unit_id"])]
extra = []
for _, r in missing.iterrows():
    extra.append({"family": fam_of[r["role"]], "set_name": "hli", "unit_id": r["unit_id"], "organism": r["organism"],
                  "class": r["class"], "stress_kind": r["stress_kind"],
                  "called_up": False, "called_down": False, "unit_call": "not testable", "mixed": False,
                  "testable_up": False, "testable_down": False,
                  "status": "not testable" + (f" (experiments removed by marker check: {r['marker_status']})"
                                              if r["experiments_removed_by_markers"] else "")})
w = pd.concat([w, pd.DataFrame(extra)], ignore_index=True)
w.loc[w["status"] == "not testable", "unit_call"] = "not testable"
cols = list(pd.read_csv(D / "comparison_set_calls.csv", nrows=0).columns) + [
    "status", "min_p_experiment_up", "experiment_p_up"]
w = w[cols].sort_values(["family", "class", "organism", "unit_id"])
w.to_csv(OUT / "hli_unit_calls.csv", index=False, encoding="utf-8")
pd.set_option("display.width", 250)
print(w[["family", "unit_id", "class", "unit_p_up", "bh_q_up", "unit_p_down", "bh_q_down", "unit_call", "mixed",
         "up_at_k_of_n", "down_at_k_of_n", "status"]].to_string(index=False))

# verify: every unit in testable_units.csv (target / MED4, non-control) is in hli_unit_calls with matching testability
chk = tu[tu["role"].isin(fam_of) & (tu["class"] != "control")][["unit_id", "testable_up", "testable_down"]].merge(
    w[["unit_id", "testable_up", "testable_down"]], on="unit_id", how="left", suffixes=("_testable_units", "_hli_calls"),
    indicator=True)
chk["match"] = (chk["_merge"] == "both") & (chk["testable_up_testable_units"] == chk["testable_up_hli_calls"]) & (
    chk["testable_down_testable_units"] == chk["testable_down_hli_calls"])
chk.drop(columns="_merge").to_csv(OUT / "qc_testable_units_check.csv", index=False, encoding="utf-8")
print(f"\ntestable_units check: {len(chk)} units, mismatches {int((~chk['match']).sum())}")

# ------------------------------------------------------------ kind x strain
KINDS_TARGET = ["salt", "darkness", "nitrogen", "iron", "phosphorus", "DNA_damage", "plastic"]
STRAIN = lambda o: o.replace("Prochlorococcus ", "")  # noqa: E731


def kind_table(fam_name):
    s = w[(w.family == fam_name) & (w["class"] == "stress")]
    out = []
    for (k, o), g in s.groupby(["stress_kind", "organism"]):
        upu = g[g["called_up"] == True]  # noqa: E712
        out.append({"family": fam_name, "stress_kind": k, "strain": STRAIN(o), "label": f"{k} ({STRAIN(o)})",
                    "units": ";".join(g["unit_id"]), "n_units": len(g),
                    "n_units_testable_up": int(g["testable_up"].sum()),
                    "n_units_testable_either": int((g["testable_up"] | g["testable_down"]).sum()),
                    "testable_up": bool(g["testable_up"].any()),
                    "testable_either": bool((g["testable_up"] | g["testable_down"]).any()),
                    "up": len(upu) > 0, "units_up": ";".join(upu["unit_id"]),
                    "experiment_carrying_up": ";".join(upu["min_p_experiment_up"].fillna("")),
                    "unit_q_up": ";".join(f"{q:.3g}" for q in upu["bh_q_up"]),
                    "mixed": bool(upu["mixed"].any()),
                    "units_down": ";".join(g.loc[g["called_down"] == True, "unit_id"]),  # noqa: E712
                    "unit_calls": ";".join(f"{u}={c}" for u, c in zip(g["unit_id"], g["unit_call"]))})
    return pd.DataFrame(out)


kt = pd.concat([kind_table("target"), kind_table("MED4")], ignore_index=True)
kt["label_family"] = kt["family"].map({"target": "target", "MED4": "reference, already seen"})
kt.to_csv(OUT / "hli_kind_calls.csv", index=False, encoding="utf-8")
print("\n" + kt.drop(columns=["units", "unit_calls"]).to_string(index=False))


# ------------------------------------------------------------ decision rule
def decision(fam_name):
    k = kt[kt.family == fam_name]
    kinds = sorted(k["stress_kind"].unique())
    kind_testable_up = {kd: bool(k.loc[k.stress_kind == kd, "testable_up"].any()) for kd in kinds}
    kind_testable_either = {kd: bool(k.loc[k.stress_kind == kd, "testable_either"].any()) for kd in kinds}
    kind_up = {kd: bool(k.loc[k.stress_kind == kd, "up"].any()) for kd in kinds}
    n_test = sum(kind_testable_up.values())
    n_test_either = sum(kind_testable_either.values())
    n_up = sum(kind_up[kd] for kd in kinds if kind_testable_up[kd])
    named_up = k.loc[k["up"], "label"].tolist()
    named_test = k.loc[k["testable_up"], "label"].tolist()
    def grouped(mask):
        g = k[mask].groupby("stress_kind")["strain"].apply(lambda x: ", ".join(sorted(x)))
        return [f"{kd} ({st})" for kd, st in g.items()]

    steps, out = [], {"family": fam_name,
                      "kinds_testable_grouped": grouped(k["testable_up"]),
                      "kinds_up_grouped": grouped(k["up"]),
                      "kinds_testable_not_up_grouped": [x for x in grouped(k["testable_up"] & ~k["stress_kind"].isin(
                          [kd for kd in kinds if kind_up[kd]]))], "n_kinds_in_family": len(kinds), "kinds": kinds,
                      "kinds_testable_definition": "kind testable = at least one unit testable in the up direction",
                      "n_kinds_testable_up": n_test, "n_kinds_testable_either": n_test_either,
                      "kinds_testable_named": named_test,
                      "kinds_not_testable": [kd for kd in kinds if not kind_testable_up[kd]],
                      "n_kinds_up": n_up, "kinds_up_named": named_up,
                      "kinds_testable_not_up_named": k.loc[k["testable_up"] & ~k["up"], "label"].tolist(),
                      "mixed_named": k.loc[k["mixed"], "label"].tolist()}
    if fam_name == "target":
        out["n_kinds_planned"] = len(KINDS_TARGET)
        out["kinds_planned_absent_from_family"] = [kd for kd in KINDS_TARGET if kd not in kinds]
    total = len(KINDS_TARGET) if fam_name == "target" else len(kinds)
    s1 = n_test < 4
    steps.append({"step": 1, "test": f"kinds testable < 4 (of {total})", "value": n_test, "met": s1,
                  "reading_if_met": "too little data"})
    reading, reached = None, 1
    if s1:
        reading = "too little data"
    else:
        reached = 2
        s2 = n_up == 0
        steps.append({"step": 2, "test": "no kind up", "value": n_up, "met": s2, "reading_if_met": "not induced"})
        if s2:
            reading = "not induced"
        else:
            reached = 3
            s3 = n_up < n_test / 2
            steps.append({"step": 3, "test": f"kinds up < half of testable kinds ({n_test}/2 = {n_test / 2})",
                          "value": n_up, "met": s3, "reading_if_met": "stress-specific"})
            if s3:
                reading = "stress-specific"
            else:
                reached = 4
                units = w[(w.family == fam_name) & w["class"].isin(["stress", "not_stress"])]
                t_up = units[units["testable_up"] == True]  # noqa: E712
                t_either = units[(units["testable_up"] == True) | (units["testable_down"] == True)]  # noqa: E712
                n_ns = int((t_up["class"] == "not_stress").sum())
                n_ns_either = int((t_either["class"] == "not_stress").sum())
                s4a = n_ns < 3
                steps.append({"step": "4a", "test": "not-stress units testable (up) < 3", "value": n_ns, "met": s4a,
                              "reading_if_met": "broad response, stress selectivity not testable"})
                if s4a:
                    reading = "broad response, stress selectivity not testable"
                else:
                    def tab(df):
                        a = int(((df["class"] == "stress") & (df["called_up"] == True)).sum())  # noqa: E712
                        b = int(((df["class"] == "stress") & (df["called_up"] != True)).sum())  # noqa: E712
                        c = int(((df["class"] == "not_stress") & (df["called_up"] == True)).sum())  # noqa: E712
                        d_ = int(((df["class"] == "not_stress") & (df["called_up"] != True)).sum())  # noqa: E712
                        return [[a, b], [c, d_]]
                    t = tab(t_up)
                    orr, p = fisher_exact(t, alternative="greater")
                    te = tab(t_either)
                    _, pe = fisher_exact(te, alternative="greater")
                    out["fisher"] = {"definition": "units testable in the up direction",
                                     "table": {"rows": ["stress", "not_stress"], "cols": ["hli_up", "hli_not_up"], "values": t},
                                     "stress_units": t_up.loc[t_up["class"] == "stress", "unit_id"].tolist(),
                                     "not_stress_units": t_up.loc[t_up["class"] == "not_stress", "unit_id"].tolist(),
                                     "odds_ratio": float(orr), "p_one_sided": float(p),
                                     "either_direction_table": te, "either_direction_p": float(pe),
                                     "either_direction_differs": te != t,
                                     "n_not_stress_testable_either": n_ns_either}
                    # exploratory fragility (not part of the decision rule)
                    ns_up = t_up[(t_up["class"] == "not_stress") & (t_up["called_up"] == True)]  # noqa: E712
                    frag = {"label": "exploratory; not part of the decision rule",
                            "not_stress_units_called_up": [
                                {"unit_id": r["unit_id"], "q_up": r["bh_q_up"],
                                 "experiment_carrying_up": r["min_p_experiment_up"],
                                 "experiment_p_up": r["experiment_p_up"]} for _, r in ns_up.iterrows()]}
                    t_drop = [[t[0][0], t[0][1]], [t[1][0] - len(ns_up), t[1][1] + len(ns_up)]]
                    frag["table_if_not_stress_up_units_set_not_up"] = t_drop
                    frag["p_if_not_stress_up_units_set_not_up"] = float(fisher_exact(t_drop, alternative="greater")[1])
                    t_plus = [[t[0][0] + 1, t[0][1] - 1], t[1]] if t[0][1] > 0 else None
                    frag["table_if_one_more_stress_unit_up"] = t_plus
                    frag["p_if_one_more_stress_unit_up"] = (float(fisher_exact(t_plus, alternative="greater")[1])
                                                            if t_plus else None)
                    out["fisher"]["fragility"] = frag
                    s4b = p < 0.05
                    steps.append({"step": "4b", "test": "one-sided Fisher p < 0.05", "value": float(p), "met": s4b,
                                  "reading_if_met": "general stress response"})
                    reading = "general stress response" if s4b else "broad response, stress selectivity not shown"
    out["step_reached"] = reached
    out["reading"] = reading
    out["steps"] = steps
    return out


res = {"target": decision("target"), "MED4_reference_already_seen": decision("MED4")}
(OUT / "prediction1_reading.json").write_text(json.dumps(res, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
st = []
for fk, r in res.items():
    for s in r["steps"]:
        st.append({"family": fk, **s})
pd.DataFrame(st).to_csv(OUT / "prediction1_steps.csv", index=False, encoding="utf-8")
print("\n" + json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))

# ------------------------------------------------------------ per-strain summary
ss = []
for (f, o), g in w.groupby(["family", "organism"]):
    row = {"family": f, "label_family": "target" if f == "target" else "reference, already seen", "strain": STRAIN(o)}
    for c in ("stress", "not_stress", "unclear"):
        gc = g[g["class"] == c]
        row[f"{c}_units"] = len(gc)
        row[f"{c}_testable_up"] = int((gc["testable_up"] == True).sum())  # noqa: E712
        row[f"{c}_up"] = int((gc["called_up"] == True).sum())  # noqa: E712
        row[f"{c}_down"] = int((gc["called_down"] == True).sum())  # noqa: E712
        row[f"{c}_mixed"] = int((gc["mixed"] == True).sum())  # noqa: E712
        row[f"{c}_units_up"] = ";".join(gc.loc[gc["called_up"] == True, "unit_id"])  # noqa: E712
    ss.append(row)
ss = pd.DataFrame(ss)
ss.to_csv(OUT / "hli_strain_summary.csv", index=False, encoding="utf-8")
print("\n" + ss.to_string(index=False))
