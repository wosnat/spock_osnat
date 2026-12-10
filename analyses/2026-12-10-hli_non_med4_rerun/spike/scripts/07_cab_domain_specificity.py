"""Plan step 4: is the chlorophyll a/b-binding domain (Pfam PF00504) hli-specific?

Annotation only. Per strain, every gene with PF00504 (and the HliA-D-like PF31213),
cross-tabulated with the hli set (spike/data/hli_set.csv, script 04) and by product.
Output: spike/data/cab_domain_genes.csv; prints per-strain counts and products.
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/spike/scripts/07_cab_domain_specificity.py
"""
from pathlib import Path

import pandas as pd
from multiomics_explorer import gene_details, genes_by_ontology, to_dataframe

D = Path("analyses/2026-12-10-hli_non_med4_rerun/spike/data")
hs = pd.read_csv(D / "hli_set.csv", encoding="utf-8")
strains = sorted(hs["organism"].unique())
rows = []
for pf in ["pfam:PF00504", "pfam:PF31213"]:
    for s in strains:
        r = genes_by_ontology(ontology="pfam", organism=s, term_ids=[pf], min_gene_set_size=1, limit=None)
        for x in r["results"]:
            rows.append({"organism": s, "pfam": pf, "locus_tag": x["locus_tag"]})
d = pd.DataFrame(rows)
det = to_dataframe(gene_details(locus_tags=sorted(d["locus_tag"].unique()), limit=None))
det["aa_length"] = det["sequence"].map(lambda q: len(q) if isinstance(q, str) else None)
d = d.merge(det[["locus_tag", "product", "gene_name", "aa_length"]], on="locus_tag", how="left")
d = d.merge(hs[["locus_tag", "status"]], on="locus_tag", how="left")
d["status"] = d["status"].fillna("not_in_hli_set")
d.to_csv(D / "cab_domain_genes.csv", index=False, encoding="utf-8")

pd.set_option("display.width", 220)
pd.set_option("display.max_colwidth", 70)
for pf, dd in d.groupby("pfam"):
    print(f"\n=== {pf}: genes per strain by hli-set status")
    print(dd.pivot_table(index="organism", columns="status", values="locus_tag", aggfunc="nunique", fill_value=0).to_string())
    print(f"\n{pf}: products of genes NOT in the core hli set")
    nh = dd[dd["status"] != "core"]
    print(nh.groupby(["product", "status"]).agg(n=("locus_tag", "nunique"), aa_min=("aa_length", "min"),
                                                 aa_max=("aa_length", "max")).to_string())
core = hs[hs["status"] == "core"]
with_dom = core["locus_tag"].isin(d.loc[d["pfam"] == "pfam:PF00504", "locus_tag"])
print(f"\ncore hli genes with PF00504: {with_dom.sum()} of {len(core)}")
print(core.assign(has=with_dom).groupby("organism")["has"].agg(["sum", "size"]).to_string())
