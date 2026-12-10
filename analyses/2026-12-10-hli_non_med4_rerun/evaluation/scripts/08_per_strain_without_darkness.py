"""Per-strain rises under stress without NATL2A darkness: copy number and core/accessory (exploratory, A14).

Cell rule as og_stress_summary panel b: rose = up or mixed, over measured cells in testable target stress units.
Writes evaluation/data/wd_per_strain.csv (strain x class: rose, n).
"""
from pathlib import Path

import pandas as pd

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
A = ROOT / "analyses/2026-12-10-hli_non_med4_rerun"
cells = pd.read_csv(A / "analysis/data/gene_unit_cells.csv")
calls = pd.read_csv(A / "analysis/data/hli_unit_calls.csv")
stress = set(calls[(calls.family == "target") & (calls["class"] == "stress") & (calls.testable_up | calls.testable_down)].unit_id)
stress.discard("NATL2A_darkness")

c = cells[cells.unit_id.isin(stress) & cells.cell.isin(["up", "down", "mixed", "not_changed"]) & cells.group_id.notna()].copy()
c["strain"] = c.organism.str.replace("Prochlorococcus ", "", regex=False)
c["rose"] = c.cell.isin(["up", "mixed"])


def cls_copy(r):
    if r.breadth == "shared":
        return "conserved"
    return "Pro-specific, multi-copy" if r.copies_in_strain > 1 else "Pro-specific, single-copy"


def cls_core(r):
    if r.breadth == "shared":
        return "conserved"
    return f"Pro {r.core_or_accessory}"


rows = []
for name, fn in (("copy", cls_copy), ("core", cls_core)):
    c["cls"] = c.apply(fn, axis=1)
    for (strain, cls), g in c.groupby(["strain", "cls"]):
        rows.append(dict(split=name, strain=strain, cls=cls, rose=int(g.rose.sum()), n=len(g)))
out = pd.DataFrame(rows)
# reconcile with the pooled file
pooled = pd.read_csv(A / "evaluation/data/wd_copy_number.csv")
wd = pooled[pooled.variant == "without NATL2A darkness"].set_index("set")
cp = out[out.split == "copy"].groupby("cls")[["rose", "n"]].sum()
assert cp.loc["Pro-specific, single-copy", "n"] == wd.loc["Prochlorococcus-specific, single-copy", "n"]
assert cp.loc["Pro-specific, multi-copy", "n"] == wd.loc["Prochlorococcus-specific, multi-copy", "n"]
out.to_csv(A / "evaluation/data/wd_per_strain.csv", index=False, encoding="utf-8")
for s in ("copy", "core"):
    print(out[out.split == s].pivot(index="strain", columns="cls", values=["rose", "n"]).to_string())
