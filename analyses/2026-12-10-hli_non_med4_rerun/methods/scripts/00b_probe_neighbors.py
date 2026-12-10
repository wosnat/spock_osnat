"""Probe gene_neighbors output shape and ordering on two hli anchors (annotation only).

Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/methods/scripts/00b_probe_neighbors.py
"""
import pandas as pd
from multiomics_explorer import gene_neighbors, to_dataframe

r = gene_neighbors(locus_tags=["PMN2A_0576", "PMN2A_RS05980"], window=4, limit=None)
print({k: v for k, v in r.items() if k != "results"})
df = to_dataframe(r)
pd.set_option("display.width", 250)
print(df.to_string())
