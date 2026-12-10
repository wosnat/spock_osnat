"""Plan step 5 (decision 5.16): MED4 as a reference — the same throwaway checks.

Annotation, experiment metadata and control genes only; no hli fold changes in
non-light tables are read (MED4 hli in the light-onset tables is the known-answer
control, already checked in script 05).
Purpose:
  1. MED4 transcriptome experiments, sorted with the same rules as script 05
     (stress / not stress / unclear / dropped) — for the researcher to confirm.
  2. MED4 hli set by the same three routes (Cyanorak groups, name/product,
     Cyanobacteria-level eggNOG hli groups) and its breadth / copy labels.
  3. Control genes (markers, chaperones) and de_table_qc on them.
Inputs: spike/data/hli_groups.csv (01), eggnog_hli_groups.csv (03).
Outputs (spike/data/): med4_experiments.csv, med4_hli_set.csv, med4_table_qc.csv
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/spike/scripts/09_med4_reference.py
"""
import re
from pathlib import Path

import pandas as pd
from multiomics_explorer import (
    de_table_qc,
    gene_details,
    genes_by_function,
    genes_by_homolog_group,
    genes_by_ontology,
    list_experiments,
    resolve_gene,
    to_dataframe,
)

D = Path("analyses/2026-12-10-hli_non_med4_rerun/spike/data")
ORG = "Prochlorococcus MED4"

# 1. experiments
r = list_experiments(organism="MED4", omics_type=["RNASEQ", "MICROARRAY"], verbose=True, limit=None)
ex = pd.DataFrame(r["results"])
ex["treatment"] = ex["treatment_type"].map(lambda v: "+".join(v or []))
ex["n_tp"] = ex["timepoints"].map(lambda v: len(v) if isinstance(v, list) else 0)


def classify(e):
    n, t = e.experiment_name.lower(), e.treatment
    if e.table_scope is None or e.gene_count == 0 or "viral" in t:
        return "dropped"
    if "phosph" in t:
        return "dropped"  # 34-gene table (decision 5.17); confirmed below by gene_count
    if "light" in t and "jb.01097-06" in e.experiment_id.lower():
        return "known_answer"
    if t in ("light", "darkness", "diel"):
        return "stress"  # light/dark schedule changes, constant dark vs light
    if "coculture" in t or "growth_phase" in t:
        return "not_stress"
    if "urea" in n or "cyanate" in n:
        return "not_stress"
    if "iron" in t and ("re-add" in n or "rescue" in n or "addition" in n):
        return "unclear"
    if "air" in n or ("carbon" in t and "time 0" in n):
        return "unclear"
    if t in ("nitrogen", "iron", "salt", "carbon", "chemical"):
        return "stress"
    return "unsorted"


ex["class"] = ex.apply(classify, axis=1)
cols = ["experiment_id", "experiment_name", "treatment", "omics_type", "table_scope", "n_tp", "gene_count",
        "control_timing", "data_caveats", "design_notes", "class"]
ex[cols].to_csv(D / "med4_experiments.csv", index=False, encoding="utf-8")
pd.set_option("display.width", 250)
pd.set_option("display.max_colwidth", 90)
print(ex[["class", "treatment", "table_scope", "n_tp", "gene_count", "experiment_name"]]
      .sort_values(["class", "treatment"]).to_string(index=False))

# 2. hli set, three routes
groups = pd.read_csv(D / "hli_groups.csv", encoding="utf-8")
egg = pd.read_csv(D / "eggnog_hli_groups.csv", encoding="utf-8")
egg = egg[egg["taxonomic_level"] == "Cyanobacteria"]
g = to_dataframe(genes_by_homolog_group(group_ids=groups["group_id"].tolist(), organisms=[ORG], limit=None))
e = to_dataframe(genes_by_homolog_group(group_ids=egg["group_id"].tolist(), organisms=[ORG], limit=None))
t = to_dataframe(genes_by_function(search_text='"high light inducible" OR "high-light-inducible" OR hli* OR "chlorophyll a/b binding" OR "chlorophyll a/b-binding" OR "one-helix"', organism=ORG, limit=None))
t = t[t["organism_name"] == ORG]
t_hli = t[t["product"].str.contains(r"high[ -]light[ -]inducible|one-helix", case=False, na=False)
          | t["gene_name"].fillna("").str.match(r"^(hli|scp[B-E]|ohp)", case=False)]
allt = sorted(set(g["locus_tag"]) | set(e["locus_tag"]) | set(t_hli["locus_tag"]))
det = to_dataframe(gene_details(locus_tags=allt, limit=None)).set_index("locus_tag")
hs = pd.DataFrame({"locus_tag": allt})
hs["routes"] = hs["locus_tag"].map(lambda x: "+".join(k for k, s in [("cyanorak", set(g.locus_tag)), ("eggnog", set(e.locus_tag)), ("name_product", set(t_hli.locus_tag))] if x in s))
hs["product"] = hs["locus_tag"].map(det["product"])
hs["aa_length"] = hs["locus_tag"].map(det["sequence"].map(lambda q: len(q) if isinstance(q, str) else None))
br = pd.read_csv(D / "hli_group_breadth.csv", encoding="utf-8").set_index("group_id")["breadth"]
gg = g.drop_duplicates("locus_tag").set_index("locus_tag")["group_id"]
hs["group_id"] = hs["locus_tag"].map(gg)
hs["breadth"] = hs["group_id"].map(br).fillna("no_cyanorak_group")
hs["copies_in_strain"] = hs["group_id"].map(g.groupby("group_id")["locus_tag"].nunique())
hs["relative"] = hs["product"].str.contains(r"ferrochelatase|light harvesting|light-harvesting|CP43|iron stress|ligh-induced", case=False, na=False)
hs.to_csv(D / "med4_hli_set.csv", index=False, encoding="utf-8")
print(f"\nMED4 hli genes: {len(hs)}; routes:\n{hs['routes'].value_counts().to_string()}")
print(hs.groupby(["breadth", hs['copies_in_strain'] > 1]).size().to_string())
print(hs[hs["routes"] != "cyanorak+eggnog+name_product"][["locus_tag", "routes", "product", "aa_length", "relative"]].to_string(index=False))

# 3. control genes and table checks
MARK = {"phosphorus": ["pstS", "phoA", "phoX", "sphX", "pstC", "pstA", "pstB", "phoB", "phoR", "ptrA"],
        "nitrogen": ["glnA", "glnB", "amt1", "amtB", "ntcA", "glsF", "pipX", "urtA"],
        "iron": ["isiB", "idiA", "futA", "isiA", "feoB"],
        "DNA damage": ["recA", "lexA", "umuC", "umuD", "recN"],
        "chaperones_by_name": ["dnaK", "dnaJ", "groEL", "groES", "groL", "groS", "clpB", "htpG", "grpE", "hspA"]}
ctrl = []
for kind, names in MARK.items():
    for nm in names:
        for x in resolve_gene(identifier=nm, organism="MED4")["results"]:
            if x["organism_name"] == ORG:
                ctrl.append({"kind": kind, "locus_tag": x["locus_tag"], "gene_name": x.get("gene_name")})
for x in genes_by_ontology(ontology="cyanorak_role", organism="MED4", term_ids=["cyanorak.role:D.4"], min_gene_set_size=1, limit=None)["results"]:
    ctrl.append({"kind": "chaperones_cyanorak_D4", "locus_tag": x["locus_tag"], "gene_name": x.get("gene_name")})
cg = pd.DataFrame(ctrl).drop_duplicates(["kind", "locus_tag"])
cg.to_csv(D / "med4_control_genes.csv", index=False, encoding="utf-8")
print("\nMED4 control genes:", cg.groupby("kind")["locus_tag"].nunique().to_dict())
ids = ex.loc[~ex["class"].isin(["dropped"]), "experiment_id"].tolist()
q = de_table_qc(locus_tags=sorted(cg["locus_tag"].unique()), experiment_ids=ids, verbose=True, limit=None)
qc = pd.DataFrame(q["results"])
for c in qc.columns:
    if qc[c].map(lambda v: isinstance(v, (list, dict))).any():
        qc[c] = qc[c].map(lambda v: repr(v) if isinstance(v, (list, dict)) else v)
qc.to_csv(D / "med4_table_qc.csv", index=False, encoding="utf-8")
s = qc.groupby("experiment_id").agg(name=("experiment_name", "first"), scope=("table_scope", "first"),
                                    n_tp=("timepoint", "size"), caveats=("data_caveats", "first"),
                                    neg_min=("negative_fraction", "min"), neg_max=("negative_fraction", "max"),
                                    ctrl_listed_max=("targets_reported", "max"), ctrl_total=("targets_total", "max"))
s["name"] = s["name"].str[:60]
print(s.to_string(index=False))
