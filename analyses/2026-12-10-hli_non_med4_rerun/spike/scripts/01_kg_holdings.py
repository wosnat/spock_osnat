"""Plan step 2: what the KG holds for hli outside MED4.

Purpose: per cyanobacterial strain, count hli genes (members of the curated
Cyanorak hli ortholog groups) and list transcriptome experiments (RNA-seq,
microarray) with treatment, table scope, time points and caveats.
Inputs: the KG (via multiomics_explorer). No expression values are read.
Outputs (spike/data/):
  hli_groups.csv          - the curated Cyanorak hli groups found by text search
  hli_genes_by_strain.csv - one row per (locus_tag, group)
  experiments_by_strain.csv - one row per transcriptome experiment x time point
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/spike/scripts/01_kg_holdings.py
"""
from pathlib import Path

import pandas as pd
from multiomics_explorer import (
    genes_by_homolog_group,
    list_experiments,
    search_homolog_groups,
    to_dataframe,
)

OUT = Path("analyses/2026-12-10-hli_non_med4_rerun/spike/data")
OUT.mkdir(parents=True, exist_ok=True)

# 1. hli groups: curated Cyanorak, product mentions high light inducible protein
g = search_homolog_groups(search_text='"high light inducible protein"', source="cyanorak", limit=None)
groups = to_dataframe(g)
groups = groups[groups["consensus_product"].str.contains("high light inducible protein", case=False, na=False)]
groups.to_csv(OUT / "hli_groups.csv", index=False, encoding="utf-8")
print(f"hli groups: {len(groups)}  (possible/putative: {groups['consensus_product'].str.contains('possible|putative').sum()})")

# 2. transcriptome experiments for cyanobacteria other than MED4
rows = []
for genus in ["Prochlorococcus", "Synechococcus"]:
    r = list_experiments(organism=genus, omics_type=["RNASEQ", "MICROARRAY"], limit=None)
    rows.extend(r["results"])
exps = pd.DataFrame(rows)
exps = exps[exps["organism_name"] != "Prochlorococcus MED4"]
tp_rows = []
for _, e in exps.iterrows():
    tps = e["timepoints"] if isinstance(e["timepoints"], list) and e["timepoints"] else [None]
    for tp in tps:
        st = (tp or {}).get("genes_by_status") or e["genes_by_status"]
        tp_rows.append({
            "organism": e["organism_name"],
            "experiment_id": e["experiment_id"],
            "experiment_name": e["experiment_name"],
            "treatment_type": "+".join(e["treatment_type"] or []),
            "background_factors": "+".join(e["background_factors"] or []),
            "omics_type": e["omics_type"],
            "table_scope": e["table_scope"],
            "control_timing": e["control_timing"],
            "data_caveats": ";".join(e["data_caveats"] or []),
            "timepoint": (tp or {}).get("timepoint"),
            "growth_phase": (tp or {}).get("growth_phase"),
            "genes_in_table": (tp or {}).get("gene_count", e["gene_count"]),
            "sig_up": st.get("significant_up"),
            "sig_down": st.get("significant_down"),
            "design_notes": e.get("design_notes"),
        })
tp_df = pd.DataFrame(tp_rows).sort_values(["organism", "treatment_type", "experiment_id"])
tp_df.to_csv(OUT / "experiments_by_strain.csv", index=False, encoding="utf-8")
strains = sorted(tp_df["organism"].unique())
print(f"non-MED4 cyanobacterial strains with transcriptome experiments: {len(strains)}")

# 3. hli genes in those strains
m = genes_by_homolog_group(group_ids=groups["group_id"].tolist(), organisms=strains, limit=None)
genes = to_dataframe(m)
genes.to_csv(OUT / "hli_genes_by_strain.csv", index=False, encoding="utf-8")
print("not matched organisms:", m.get("not_matched_organisms") or m.get("organisms_not_matched"))

# Summary per strain
gcount = genes.groupby("organism_name")["locus_tag"].nunique().rename("hli_genes")
ecount = tp_df.groupby("organism").agg(
    experiments=("experiment_id", "nunique"),
    treatments=("treatment_type", lambda s: ", ".join(sorted(set(s)))),
)
summary = ecount.join(gcount).fillna({"hli_genes": 0})
summary.to_csv(OUT / "strain_summary.csv", encoding="utf-8")
with pd.option_context("display.width", 200, "display.max_colwidth", 80):
    print(summary)
