"""Plan step 4: describe the short, domain-less hli candidates.

Annotation only. For each candidate without Pfam PF00504: route, product, length,
protein sequence, eggNOG group, and its genomic neighbours (+-3 genes) with a flag
for neighbours in the hli set.
Inputs: spike/data/hli_set.csv (04), cab_domain_genes.csv (07).
Output: spike/data/short_candidates.csv, short_candidate_neighbours.csv
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/spike/scripts/08_short_candidates.py
"""
from pathlib import Path

import pandas as pd
from multiomics_explorer import gene_details, gene_homologs, gene_neighbors, to_dataframe

D = Path("analyses/2026-12-10-hli_non_med4_rerun/spike/data")
hs = pd.read_csv(D / "hli_set.csv", encoding="utf-8")
cab = pd.read_csv(D / "cab_domain_genes.csv", encoding="utf-8")
short = hs[(hs["status"] == "candidate") & ~hs["locus_tag"].isin(cab["locus_tag"])].copy()
tags = short["locus_tag"].tolist()

det = to_dataframe(gene_details(locus_tags=tags, limit=None)).set_index("locus_tag")
short["sequence"] = short["locus_tag"].map(det["sequence"])
h = to_dataframe(gene_homologs(locus_tags=tags, source="eggnog", taxonomic_level="Cyanobacteria", limit=None))
short["eggnog_cyano"] = short["locus_tag"].map(
    h.groupby("locus_tag").apply(lambda g: ";".join(g["group_id"] + " (" + g["consensus_product"].fillna("") + ")"))
    if not h.empty else {})
short.to_csv(D / "short_candidates.csv", index=False, encoding="utf-8")

nb = to_dataframe(gene_neighbors(locus_tags=tags, window=3, limit=None))
nb.to_csv(D / "short_candidate_neighbours.csv", index=False, encoding="utf-8")
print("neighbour columns:", nb.columns.tolist())
hli_core = set(hs.loc[hs["status"] == "core", "locus_tag"])
nbcol = next(c for c in nb.columns if c in ("neighbor_locus_tag", "neighbour_locus_tag", "neighbor"))
anchor = next(c for c in nb.columns if c in ("locus_tag", "anchor_locus_tag", "query_locus_tag"))
near = nb[nb[nbcol].isin(hli_core)].groupby(anchor)[nbcol].apply(lambda s: ";".join(sorted(set(s))))
short["hli_neighbours_within_3"] = short["locus_tag"].map(near).fillna("")
pd.set_option("display.width", 250)
pd.set_option("display.max_colwidth", 60)
print(short[["organism", "locus_tag", "routes", "product", "aa_length", "eggnog_cyano", "hli_neighbours_within_3"]].to_string(index=False))
print()
for _, r in short.iterrows():
    print(f"{r.locus_tag:16s} {r.sequence}")
