"""Probe differential_expression_by_gene row fields on two MIT0604 DNA-repair markers (control genes).
Prints only.
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/methods/scripts/00d_probe_de_rows.py
"""
from multiomics_explorer import differential_expression_by_gene

r = differential_expression_by_gene(organism="MIT0604", locus_tags=["EW14_1920", "EW14_1561"],
                                    experiment_ids=["10.1016/j.cell.2022.12.006_uv_dna_damage_mit0604"], limit=None)
print({k: v for k, v in r.items() if k != "results"})
for x in r["results"]:
    print(x)
