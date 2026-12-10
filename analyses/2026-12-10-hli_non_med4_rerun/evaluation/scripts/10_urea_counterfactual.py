"""Urea counterfactual for the stress vs not-stress comparison (exploratory, decision A3).

Had hli not risen in the urea dataset (MIT9313_N_source), the not-stress side loses its one rise.
Computed with and without NATL2A darkness from wd_fisher.csv tables, one-sided Fisher as in the plan.
Writes evaluation/data/wd_urea_counterfactual.csv.
"""
from pathlib import Path

import pandas as pd
from scipy.stats import fisher_exact

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
EV = ROOT / "analyses/2026-12-10-hli_non_med4_rerun/evaluation/data"
wd = pd.read_csv(EV / "wd_fisher.csv")
print(wd.columns.tolist())
rows = []
for _, r in wd.iterrows():
    su, sn, nu, nn = (int(r[c]) for c in ("stress_up", "stress_not_up", "not_stress_up", "not_stress_not_up"))
    p0 = fisher_exact([[su, sn], [nu, nn]], alternative="greater")[1]
    assert abs(p0 - r["p_one_sided"]) < 1e-9, (p0, r["p_one_sided"])
    p1 = fisher_exact([[su, sn], [nu - 1, nn + 1]], alternative="greater")[1] if nu >= 1 else float("nan")
    rows.append(dict(variant=r.iloc[0], table=f"[[{su},{sn}],[{nu},{nn}]]", p=p0,
                     table_without_urea_rise=f"[[{su},{sn}],[{nu-1},{nn+1}]]", p_without_urea_rise=p1))
out = pd.DataFrame(rows)
print(out.to_string(index=False))
out.to_csv(EV / "wd_urea_counterfactual.csv", index=False, encoding="utf-8")
