"""Plan step 4: hli set per strain, group breadth / copy number labels, candidate check.

Annotation only — no expression values are read.
Purpose:
  1. Assemble the core hli set (decision 2.3): Cyanorak hli groups + name/product hits
     + Cyanobacteria-level eggNOG hli groups, minus relatives (ferrochelatase etc.).
     Genes reached only via eggNOG or a bare 'chlorophyll a/b-binding' annotation
     are 'candidates'.
  2. Label each hli gene (prediction 2, decision 3.7):
       breadth   = 'pro_only' if its Cyanorak hli group has members only in
                   Prochlorococcus, 'shared' if the group also has Synechococcus /
                   Cyanobium (or other) members; 'no_cyanorak_group' otherwise.
       copies    = number of the strain's hli genes in the same Cyanorak group.
  3. Candidates: protein length, Pfam domains, eggNOG group, neighbours not checked.
Inputs: spike/data/ from scripts 01-03.
Outputs (spike/data/):
  hli_set.csv              - one row per gene (core + candidates) with labels
  hli_group_breadth.csv    - per Cyanorak hli group: organism counts by genus
  hli_breadth_by_strain.csv- per strain: genes per breadth label, candidates
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/spike/scripts/04_hli_groups_and_candidates.py
"""
from pathlib import Path

import pandas as pd
from multiomics_explorer import gene_details, gene_ontology_terms, genes_by_homolog_group, to_dataframe

D = Path("analyses/2026-12-10-hli_non_med4_rerun/spike/data")
grp = pd.read_csv(D / "hli_genes_by_strain.csv", encoding="utf-8")
txt = pd.read_csv(D / "hli_name_product_hits.csv", encoding="utf-8")
egg = pd.read_csv(D / "eggnog_hli_members.csv", encoding="utf-8")
egg = egg[egg["taxonomic_level"] == "Cyanobacteria"]

RELATIVE = r"ferrochelatase|light harvesting|light-harvesting|CP43|iron stress|ligh-induced"
known_text = txt[txt["class"] == "hli_by_name_or_product"]

genes = {}
for _, r in grp.iterrows():
    genes.setdefault(r.locus_tag, {"organism": r.organism_name, "routes": set()})["routes"].add("cyanorak")
for _, r in known_text.iterrows():
    genes.setdefault(r.locus_tag, {"organism": r.organism_name, "routes": set()})["routes"].add("name_product")
for _, r in egg.iterrows():
    genes.setdefault(r.locus_tag, {"organism": r.organism_name, "routes": set()})["routes"].add("eggnog")
for _, r in txt[txt["class"] == "cab_family_candidate"].iterrows():
    genes.setdefault(r.locus_tag, {"organism": r.organism_name, "routes": set()})["routes"].add("bare_cab")

det = to_dataframe(gene_details(locus_tags=sorted(genes), limit=None)).set_index("locus_tag")
pf = to_dataframe(gene_ontology_terms(locus_tags=sorted(genes), ontology="pfam", limit=None))
pfam = pf.groupby("locus_tag")["term_id"].apply(lambda s: ";".join(sorted(set(s)))) if not pf.empty else pd.Series(dtype=str)

rows = []
for t, g in genes.items():
    d = det.loc[t] if t in det.index else {}
    prod = str(d.get("product", ""))
    seq = d.get("sequence")
    is_rel = bool(pd.Series([prod]).str.contains(RELATIVE, case=False).iloc[0])
    core = ("cyanorak" in g["routes"]) or ("name_product" in g["routes"])
    if not core and "eggnog" in g["routes"] and not is_rel:
        # eggNOG-only: core only if its product itself says hli
        core = "high light inducible" in prod.lower()
    status = "relative_excluded" if is_rel else ("core" if core else "candidate")
    rows.append({"locus_tag": t, "organism": g["organism"], "routes": "+".join(sorted(g["routes"])),
                 "product": prod, "gene_name": d.get("gene_name"),
                 "aa_length": len(seq) if isinstance(seq, str) else None,
                 "pfam": pfam.get(t, ""), "status": status})
hs = pd.DataFrame(rows)

# breadth of each Cyanorak hli group, over all organisms in the KG
gids = sorted(grp["group_id"].unique())
allm = to_dataframe(genes_by_homolog_group(group_ids=gids, limit=None))
allm["genus"] = allm["organism_name"].str.split().str[0]
br = allm.groupby(["group_id", "genus"])["organism_name"].nunique().unstack(fill_value=0)
br["breadth"] = br.apply(lambda r: "pro_only" if r.drop("Prochlorococcus", errors="ignore").sum() == 0 else "shared", axis=1)
br.to_csv(D / "hli_group_breadth.csv", encoding="utf-8")

g2 = grp[["locus_tag", "group_id"]].drop_duplicates("locus_tag")
hs = hs.merge(g2, on="locus_tag", how="left")
hs["breadth"] = hs["group_id"].map(br["breadth"]).fillna("no_cyanorak_group")
cp = grp.groupby(["organism_name", "group_id"])["locus_tag"].nunique()
hs["copies_in_strain"] = hs.apply(lambda r: cp.get((r.organism, r.group_id), None) if pd.notna(r.group_id) else None, axis=1)
hs.to_csv(D / "hli_set.csv", index=False, encoding="utf-8")

core = hs[hs["status"] == "core"]
tab = core.pivot_table(index="organism", columns="breadth", values="locus_tag", aggfunc="count", fill_value=0)
tab["multi_copy"] = core[core["copies_in_strain"] > 1].groupby("organism").size()
tab["candidates"] = hs[hs["status"] == "candidate"].groupby("organism").size()
tab["relatives_excluded"] = hs[hs["status"] == "relative_excluded"].groupby("organism").size()
tab = tab.fillna(0).astype(int)
tab.to_csv(D / "hli_breadth_by_strain.csv", encoding="utf-8")
pd.set_option("display.width", 200)
print(tab.to_string())
print("\ncross-tab breadth x multi-copy (core, Prochlorococcus):")
pc = core[core["organism"].str.startswith("Prochlorococcus")]
print(pd.crosstab(pc["breadth"], pc["copies_in_strain"].fillna(0) > 1).to_string())
print("\ncandidates:")
print(hs[hs["status"] != "core"][["organism", "locus_tag", "routes", "product", "aa_length", "pfam", "status"]].to_string(index=False))
print("\ncore aa_length by breadth:")
print(core.groupby("breadth")["aa_length"].describe().to_string())
