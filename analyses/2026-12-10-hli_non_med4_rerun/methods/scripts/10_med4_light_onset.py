"""Methods phase B, deliverable 2: the MED4 light-onset known-answer control (proposal Controls;
decision 5.40), the one place hli is tested in this milestone.

Per condition, outside the unit rule: raw time-point p from gene_set_enrichment (hli set, MED4,
background='auto', include_nonsignificant=True); Simes over the condition's testable time points
(testability from testable.csv: 10-gene rule and power floor); BH over the testable conditions of
blue / red / white 13 / white 55, separately per direction; called at q < 0.05. Verdict: pass if
>= 3 conditions are testable (up) and >= 3 are called up. Green and DCMU are run in the same call
and reported beside, outside the BH and the verdict.
Note: the call's p_adjust (tool BH across the 6 tables) is not used; only raw p enters.
Output: methods/data/control_med4_light_onset.csv
Run from the repo root (after 09_marker_checks.py):
  uv run python analyses/2026-12-10-hli_non_med4_rerun/methods/scripts/10_med4_light_onset.py
"""
import sys
from pathlib import Path

import pandas as pd
from multiomics_explorer import gene_set_enrichment

M = Path("analyses/2026-12-10-hli_non_med4_rerun/methods")
sys.path.insert(0, str(M))
import hli_method as hm  # noqa: E402

D = M / "data"
ex = pd.read_csv(D / "experiments.csv", encoding="utf-8", keep_default_na=False)
tt = pd.read_csv(D / "testable.csv", encoding="utf-8", keep_default_na=False)
hli = pd.read_csv(D / "hli_set.csv", encoding="utf-8")
ORG = "Prochlorococcus MED4"
lo = ex[(ex["organism"] == ORG) & (ex["class"] == "control")]
CHECK = {"MED4_light_blue", "MED4_light_red", "MED4_light_white13", "MED4_light_white55"}
ids = lo["experiment_id"].tolist()
genes = hli.loc[hli["organism"] == ORG, "locus_tag"].tolist()

res = gene_set_enrichment(organism=ORG, experiment_ids=ids, gene_sets={"hli": genes}, include_nonsignificant=True)
print("warnings:", res.warnings)
print("not_found_genes:", res.inputs.model_dump().get("not_found") if hasattr(res, "inputs") else None)
r = res.results[["experiment_id", "timepoint", "direction", "count", "gene_ratio", "bg_ratio", "pvalue",
                 "p_adjust", "fold_enrichment", "background_mode"]]
t = tt[tt["experiment_id"].isin(ids)][["experiment_id", "unit_id", "stress_kind", "timepoint", "direction",
                                       "n_background", "n_changed", "power_floor", "n_hli_in_background", "testable"]]
df = t.merge(r, on=["experiment_id", "timepoint", "direction"], how="left", validate="one_to_one")
df["testable"] = df["testable"].map(hm._truthy)
df["k_hli_changed"] = df["count"].fillna(0).astype(int)
df["tool_row"] = df["pvalue"].notna()
df["pvalue"] = df["pvalue"].fillna(1.0)  # tool skips tests with nothing changed; those are not testable

out = []
for d in ["up", "down"]:
    sub = df[df["direction"] == d].copy()
    cond_p = {}
    for u, g in sub.groupby("unit_id"):
        ch = hm.unit_chain(g.to_dict("records"))
        cond_p[u] = ch["unit_p"]
    fam = {u: p for u, p in cond_p.items() if u in CHECK}
    calls = hm.bh_calls(fam)
    sub["condition_p_simes"] = sub["unit_id"].map(cond_p)
    sub["bh_q"] = sub["unit_id"].map(lambda u: calls.get(u, {}).get("q"))
    sub["called"] = sub["unit_id"].map(lambda u: calls.get(u, {}).get("called", False))
    sub["in_check"] = sub["unit_id"].isin(CHECK)
    sub["bh_family_size"] = sum(p is not None for p in fam.values())
    out.append(sub)
out = pd.concat(out)
up = out[(out.direction == "up") & out.in_check]
cond = up.groupby("unit_id")[["testable", "called"]].any().sum()  # count conditions, not rows
n_test, n_up = int(cond["testable"]), int(cond["called"])
verdict = "pass" if (n_test >= 3 and n_up >= 3) else "fail"
out["verdict_testable_up"] = n_test
out["verdict_called_up"] = n_up
out["verdict"] = verdict
cols = ["unit_id", "stress_kind", "in_check", "direction", "timepoint", "k_hli_changed", "n_hli_in_background",
        "n_changed", "n_background", "power_floor", "testable", "pvalue", "condition_p_simes", "bh_family_size",
        "bh_q", "called", "gene_ratio", "bg_ratio", "fold_enrichment", "background_mode", "tool_row",
        "p_adjust", "experiment_id", "verdict_testable_up", "verdict_called_up", "verdict"]
out = out[cols].sort_values(["in_check", "unit_id", "direction"], ascending=[False, True, False])
out.to_csv(D / "control_med4_light_onset.csv", index=False, encoding="utf-8")
pd.set_option("display.width", 250)
print(out.drop(columns=["experiment_id", "p_adjust", "gene_ratio", "bg_ratio", "verdict_testable_up",
                        "verdict_called_up", "verdict", "stress_kind"]).to_string(index=False))
print(f"\nverdict: {verdict} (testable up: {n_test} of 4; called up: {n_up})")
