"""Copy number within Prochlorococcus-specific hli genes, stress side, with and without NATL2A darkness.

Exploratory (A12/A13). Same cell rule as og_stress_summary panel b: up share = (up + mixed) / measured
cells in testable target stress units. Checks the with-darkness numbers against explore_c4_copy_number.csv.
Writes evaluation/data/wd_copy_number.csv.
"""
from pathlib import Path

import pandas as pd

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
A = ROOT / "analyses/2026-12-10-hli_non_med4_rerun"
cells = pd.read_csv(A / "analysis/data/gene_unit_cells.csv")
calls = pd.read_csv(A / "analysis/data/hli_unit_calls.csv")
stress_units = set(calls[(calls.family == "target") & (calls["class"] == "stress") & (calls.testable_up | calls.testable_down)].unit_id)

c = cells[cells.unit_id.isin(stress_units) & cells.cell.isin(["up", "down", "mixed", "not_changed"]) & (cells.breadth != "shared") & cells.group_id.notna()].copy()
c["copy"] = c.copies_in_strain.map(lambda n: "single-copy" if n == 1 else "multi-copy")
c["up"] = c.cell.isin(["up", "mixed"])
c["down"] = c.cell.isin(["down", "mixed"])
cons = cells[cells.unit_id.isin(stress_units) & cells.cell.isin(["up", "down", "mixed", "not_changed"]) & (cells.breadth == "shared")].copy()
cons["up"] = cons.cell.isin(["up", "mixed"])

rows = []
for variant, mask_dark in (("all stress experiments", None), ("without NATL2A darkness", "NATL2A_darkness")):
    d = c if mask_dark is None else c[c.unit_id != mask_dark]
    k = cons if mask_dark is None else cons[cons.unit_id != mask_dark]
    for copy, g in d.groupby("copy"):
        rows.append(dict(variant=variant, set=f"Prochlorococcus-specific, {copy}", n=len(g), up_share=g.up.mean(), down_share=g.down.mean()))
    rows.append(dict(variant=variant, set="conserved (all single-copy)", n=len(k), up_share=k.up.mean(), down_share=float("nan")))
out = pd.DataFrame(rows)
print(out.round(3).to_string(index=False))

# check against the earlier exploration (with darkness)
ref = out[out.variant == "all stress experiments"].set_index("set")
# expected n read from explore_c4_copy_number.csv (target, pooled (all cells)); was hard-coded 46 / 109 on KG alpha.9
c4 = pd.read_csv(A / "evaluation/data/explore_c4_copy_number.csv", encoding="utf-8")
c4 = c4[(c4.family == "target") & (c4.strain == "pooled (all cells)")].set_index("group")["n"]
assert ref.loc["Prochlorococcus-specific, single-copy", "n"] == int(c4["single-copy"]), ref
assert ref.loc["Prochlorococcus-specific, multi-copy", "n"] == int(c4["multi-copy"]), ref
out.to_csv(A / "evaluation/data/wd_copy_number.csv", index=False, encoding="utf-8")
