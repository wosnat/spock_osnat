"""Methods phase A, step 0: pull every transcriptome experiment's metadata (no expression values).

Writes methods/data/qc_experiments_raw.csv: one row per experiment x time point, with
table_scope, gene counts, significant up/down per time point, caveats, design notes.
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/methods/scripts/00_explore_experiments.py
"""
from pathlib import Path

import pandas as pd
from multiomics_explorer import GraphConnection, kg_release_info, list_experiments, to_dataframe

OUT = Path("analyses/2026-12-10-hli_non_med4_rerun/methods/data")
OUT.mkdir(parents=True, exist_ok=True)

with GraphConnection() as conn:
    print(kg_release_info(conn=conn))
    frames = []
    for genus in ["Prochlorococcus", "Synechococcus"]:
        r = list_experiments(organism=genus, omics_type=["RNASEQ", "MICROARRAY"], verbose=True, limit=None, conn=conn)
        print(genus, "total_matching", r["total_matching"], "returned", r["returned"], "warnings", r.get("warnings"))
        df = to_dataframe(r)
        frames.append(df)
    ex = pd.concat(frames, ignore_index=True)
print(ex.columns.tolist())
ex.to_csv(OUT / "qc_experiments_raw.csv", index=False, encoding="utf-8")
print(ex.shape)
