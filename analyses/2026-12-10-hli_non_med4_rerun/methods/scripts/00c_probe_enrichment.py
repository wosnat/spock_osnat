"""Probe de_enrichment_inputs and gene_set_enrichment output shapes on one MIT9313 experiment,
with the ribosomal-protein set (no hli). Prints only.
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/methods/scripts/00c_probe_enrichment.py
"""
import inspect

import pandas as pd
from multiomics_explorer import de_enrichment_inputs, gene_set_enrichment

pd.set_option("display.width", 250)
print(inspect.signature(de_enrichment_inputs))
print(inspect.signature(gene_set_enrichment))
E = ["10.1038/msb4100087_nitrogen_nitrogen_deprivation_mit9313_mit9313_microarray",
     "10.1038/ismej.2011.49_iron_iron_starvation_mit9313_mit9313_microarray"]
inp = de_enrichment_inputs(experiment_ids=E, organism="MIT9313", direction="both", significant_only=True)
print(type(inp), [k for k in dir(inp) if not k.startswith("_")][:40])
for k in sorted(inp.gene_sets):
    print(k, len(inp.gene_sets[k]), len(inp.background[k]), inp.cluster_metadata[k])
print("not_found", inp.not_found, "not_matched", inp.not_matched, "no_expression", inp.no_expression)

rib = pd.read_csv("analyses/2026-12-10-hli_non_med4_rerun/methods/data/comparison_sets.csv", encoding="utf-8")
rib = rib[(rib.set_name == "ribosomal_proteins") & (rib.organism == "Prochlorococcus MIT9313")]["locus_tag"].tolist()
res = gene_set_enrichment(organism="MIT9313", experiment_ids=E, gene_sets={"ribosomal_proteins": rib},
                          include_nonsignificant=True)
print(type(res), res.params)
print(res.results.columns.tolist())
print(res.results.drop(columns=[c for c in res.results.columns if c in ("gene_ids", "overlap_genes")], errors="ignore").head(20).to_string())
env = res.to_envelope(summary=True)
print({k: env[k] for k in env if k not in ("results",)})
