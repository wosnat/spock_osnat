"""Plan step 2: hli genes by name/product search, compared with the Cyanorak group set.

Purpose: per strain, find hli candidates by gene name / product text and compare
with members of the curated Cyanorak hli groups (01_kg_holdings.py output).
Inputs: spike/data/experiments_by_strain.csv, spike/data/hli_genes_by_strain.csv
  (both from 01_kg_holdings.py); the KG.
Outputs (spike/data/):
  hli_name_product_hits.csv - every text hit with its class
  hli_sources_by_strain.csv - per strain: group-only, text-only, both
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/spike/scripts/02_hli_by_name_product.py
"""
import re
from pathlib import Path

import pandas as pd
from multiomics_explorer import genes_by_function, to_dataframe

D = Path("analyses/2026-12-10-hli_non_med4_rerun/spike/data")
strains = sorted(pd.read_csv(D / "experiments_by_strain.csv", encoding="utf-8")["organism"].unique())
group_genes = pd.read_csv(D / "hli_genes_by_strain.csv", encoding="utf-8")

QUERY = ('"high light inducible" OR "high-light-inducible" OR "high light-inducible" OR hli* '
         'OR "chlorophyll a/b binding" OR "chlorophyll a/b-binding" OR "one-helix"')

HLI_PRODUCT = re.compile(r"high[ -]light[ -]inducible|one-helix", re.I)
HLI_NAME = re.compile(r"^(hli[A-Za-z0-9]*|scp[B-E]|ohp)$", re.I)
CAB_PRODUCT = re.compile(r"^chlorophyll a/b[ -]binding( protein)?$", re.I)


def classify(row):
    name = str(row.get("gene_name") or "")
    prod = str(row.get("product") or "")
    if HLI_PRODUCT.search(prod) or HLI_NAME.match(name):
        return "hli_by_name_or_product"
    if CAB_PRODUCT.match(prod):
        return "cab_family_candidate"  # bare 'chlorophyll a/b-binding protein'; may be hli
    return "other_hit"  # ferrochelatase, light-harvesting, etc.


hits = []
for s in strains:
    r = genes_by_function(search_text=QUERY, organism=s, limit=None)
    df = to_dataframe(r)
    if df.empty:
        continue
    df = df[df["organism_name"] == s].copy()
    df["class"] = df.apply(classify, axis=1)
    hits.append(df)
hits = pd.concat(hits, ignore_index=True)
hits["in_cyanorak_hli_group"] = hits["locus_tag"].isin(group_genes["locus_tag"])
hits.to_csv(D / "hli_name_product_hits.csv", index=False, encoding="utf-8")

rows = []
for s in strains:
    grp = set(group_genes.loc[group_genes["organism_name"] == s, "locus_tag"])
    h = hits[hits["organism_name"] == s]
    txt = set(h.loc[h["class"] == "hli_by_name_or_product", "locus_tag"])
    cab = set(h.loc[h["class"] == "cab_family_candidate", "locus_tag"])
    rows.append({
        "organism": s,
        "cyanorak_group": len(grp),
        "name_product": len(txt),
        "both": len(grp & txt),
        "group_only": len(grp - txt),
        "name_product_only": len(txt - grp),
        "cab_candidates_not_in_group": len(cab - grp),
        "cab_candidates_in_group": len(cab & grp),
        "union_hli": len(grp | txt),
    })
out = pd.DataFrame(rows)
out.to_csv(D / "hli_sources_by_strain.csv", index=False, encoding="utf-8")
print(out.to_string(index=False))
print("\nother_hit products (not counted):")
print(hits.loc[hits["class"] == "other_hit", "product"].value_counts().head(20).to_string())
print("\ngroup members whose name/product do not say hli (sample):")
gm = group_genes[~group_genes["locus_tag"].isin(hits.loc[hits["class"] == "hli_by_name_or_product", "locus_tag"])]
print(gm[["organism_name", "locus_tag", "gene_name", "product"]].head(25).to_string(index=False))
