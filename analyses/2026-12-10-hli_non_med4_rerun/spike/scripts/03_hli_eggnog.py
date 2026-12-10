"""Plan step 2: eggNOG ortholog groups as a third route to hli genes.

Purpose: take the eggNOG groups that hold the hli genes of the 12 Cyanorak
strains (Cyanorak groups + name/product), plus eggNOG groups whose consensus
names them hli, and ask per taxonomic level:
  - recall in Cyanorak strains: how many known hli genes fall in them
  - precision in Cyanorak strains: what else falls in them
  - what they find in the 3 non-Cyanorak Synechococcus, vs name/product
Inputs: spike/data/hli_genes_by_strain.csv, hli_name_product_hits.csv,
  experiments_by_strain.csv (scripts 01, 02); the KG.
Outputs (spike/data/):
  eggnog_hli_groups.csv     - candidate eggNOG groups with how they were found
  eggnog_hli_members.csv    - members in the 15 strains, with known-hli flag
  eggnog_hli_by_strain.csv  - per strain x level: recall / extra / new
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/spike/scripts/03_hli_eggnog.py
"""
from pathlib import Path

import pandas as pd
from multiomics_explorer import gene_homologs, genes_by_homolog_group, search_homolog_groups, to_dataframe

D = Path("analyses/2026-12-10-hli_non_med4_rerun/spike/data")
strains = sorted(pd.read_csv(D / "experiments_by_strain.csv", encoding="utf-8")["organism"].unique())
NON_CYANORAK = ["Synechococcus PCC 7002", "Synechococcus elongatus PCC 7942", "Synechococcus elongatus UTEX 2973"]
grp = pd.read_csv(D / "hli_genes_by_strain.csv", encoding="utf-8")
txt = pd.read_csv(D / "hli_name_product_hits.csv", encoding="utf-8")
known = set(grp["locus_tag"]) | set(txt.loc[txt["class"] == "hli_by_name_or_product", "locus_tag"])
cab = set(txt.loc[txt["class"] == "cab_family_candidate", "locus_tag"])
other_text = txt.set_index("locus_tag")["product"].to_dict()

# 1. eggNOG groups of known hli genes (all strains, incl. non-Cyanorak name hits)
h = to_dataframe(gene_homologs(locus_tags=sorted(known), source="eggnog", limit=None))
from_members = h.groupby(["group_id", "taxonomic_level", "consensus_gene_name", "consensus_product"], dropna=False)[
    "locus_tag"].nunique().rename("known_hli_seed_genes").reset_index()
# 2. eggNOG groups whose consensus says hli
s = to_dataframe(search_homolog_groups(search_text='"high light inducible" OR hli*', source="eggnog", limit=None))
s = s[s["consensus_product"].str.contains("high light inducible", case=False, na=False)
      | s["consensus_gene_name"].fillna("").str.match(r"^hli")]
cand = from_members.merge(s[["group_id"]].assign(named_hli=True), on="group_id", how="outer")
cand["named_hli"] = cand["named_hli"].fillna(False)
cand["found_by"] = cand.apply(lambda r: ("member" if pd.notna(r.get("known_hli_seed_genes")) else "")
                              + ("+name" if r["named_hli"] else ""), axis=1)
cand = cand.drop(columns=["taxonomic_level", "consensus_gene_name", "consensus_product"]).merge(
    pd.concat([h[["group_id", "taxonomic_level", "consensus_gene_name", "consensus_product"]],
               s[["group_id", "taxonomic_level", "consensus_gene_name", "consensus_product"]]]).drop_duplicates("group_id"),
    on="group_id", how="left")
cand.to_csv(D / "eggnog_hli_groups.csv", index=False, encoding="utf-8")
print(cand.groupby(["taxonomic_level", "found_by"]).size().to_string())

# 3. members of candidate groups in the 15 strains
mem = to_dataframe(genes_by_homolog_group(group_ids=cand["group_id"].tolist(), organisms=strains, limit=None))
mem = mem.merge(cand[["group_id", "taxonomic_level", "consensus_product"]], on="group_id", how="left")
mem["status"] = mem["locus_tag"].map(lambda t: "known_hli" if t in known else ("cab_candidate" if t in cab else "other"))
mem.to_csv(D / "eggnog_hli_members.csv", index=False, encoding="utf-8")

rows = []
for lvl, ml in mem.groupby("taxonomic_level"):
    for st in strains:
        k_st = {t for t in known if t in set(grp.loc[grp.organism_name == st, "locus_tag"])
                or t in set(txt.loc[txt.organism_name == st, "locus_tag"])}
        m_st = ml[ml["organism_name"] == st]
        found = set(m_st["locus_tag"])
        rows.append({"level": lvl, "organism": st, "cyanorak": st not in NON_CYANORAK,
                     "known_hli": len(k_st), "known_in_eggnog": len(k_st & found),
                     "cab_candidates_found": len(found & cab),
                     "other_found": len(found - k_st - cab)})
out = pd.DataFrame(rows)
out.to_csv(D / "eggnog_hli_by_strain.csv", index=False, encoding="utf-8")
pd.set_option("display.width", 200)
print(out.to_string(index=False))
print("\n'other' members (not known hli, not CAB candidate), by level:")
oth = mem[mem["status"] == "other"].drop_duplicates(["taxonomic_level", "locus_tag"])
print(oth.assign(product=oth["product"] if "product" in oth else oth["locus_tag"].map(other_text))
      .groupby(["taxonomic_level", "product"], dropna=False).size().to_string())
