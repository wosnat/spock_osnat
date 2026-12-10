"""Weissberg et al. 2025 (bioRxiv 10.1101/2025.11.24.690089), MED4 transcriptome:
% of genes significantly up over time, for conserved hli, Prochlorococcus-only hli and all genes.

Experiments (KG 0.1.0-alpha.10, RNA-seq, table_scope all_detected_genes):
  coculture: MED4 + Alteromonas HOT1A3, PRO99-lowN starvation vs the same series on day 11 (exponential);
             days 18, 31, 60, 89 (the pooled "days 60+89" point is left out)
  axenic:    MED4 alone, PRO99-lowN starvation day 14 vs the same series on day 7 (exponential);
             the KG has no axenic RNA after day 14
"Up" = the study's own significance call (expression_status == significant_up).
Denominator = genes present in that table at that time point.

hli genes and their class come from the frozen re-run analysis:
  analyses/2026-12-10-hli_non_med4_rerun/analysis/data/gene_categories.csv (MED4 rows; breadth
  'shared' = conserved with Synechococcus/Cyanobium, 'pro_only' = Prochlorococcus-only).

Outputs (data/): de_rows.csv (raw per-gene rows), hli_up_timecourse.csv (the plotted values),
  hli_not_in_tables.csv (MED4 hli genes absent from both tables)
Next: 02_fig_hli_up_timecourse.py reads hli_up_timecourse.csv.
Run from the repo root:
  uv run python -X utf8 analyses/2026-12-10-weissberg2025_hli_timecourse/scripts/01_extract_hli_up.py
"""
from pathlib import Path

import pandas as pd
from multiomics_explorer import GraphConnection, differential_expression_by_gene

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())

A = ROOT / "analyses/2026-12-10-weissberg2025_hli_timecourse"
DATA = A / "data"
DATA.mkdir(parents=True, exist_ok=True)

DOI = "10.1101/2025.11.24.690089"
EXPS = {
    f"{DOI}_growth_state_pro99lown_nutrient_starvation_med4_rnaseq_coculture": "coculture",
    f"{DOI}_growth_state_pro99lown_nutrient_starvation_med4_rnaseq_axenic": "axenic",
}
CATS = ROOT / "analyses/2026-12-10-hli_non_med4_rerun/analysis/data/gene_categories.csv"
GROUPS = ["Prochlorococcus-only hli", "conserved hli", "all genes"]

# ---------------------------------------------------------------- hli classes
cats = pd.read_csv(CATS, encoding="utf-8")
cats = cats[cats["organism"] == "Prochlorococcus MED4"]
hli_class = dict(zip(cats["locus_tag"], cats["breadth"].map({"pro_only": GROUPS[0], "shared": GROUPS[1]})))
assert len(hli_class) == 23 and set(hli_class.values()) == set(GROUPS[:2]), hli_class

# ---------------------------------------------------------------- KG rows
rows = []
with GraphConnection() as conn:
    for eid in EXPS:
        off = 0
        while True:
            r = differential_expression_by_gene(experiment_ids=[eid], organism="MED4",
                                                limit=5000, offset=off, conn=conn)
            for w in r.get("warnings", []):
                print("warning:", w)
            rows += r["results"]
            off += len(r["results"])
            if not r["results"] or not r.get("truncated"):
                break
de = pd.DataFrame(rows)
print("columns:", list(de.columns))
de.to_csv(DATA / "de_rows.csv", index=False, encoding="utf-8")

de = de[de["experiment_id"].isin(EXPS)].copy()
de["condition"] = de["experiment_id"].map(EXPS)
de = de[de["timepoint"].astype(str) != "days 60+89"] if "timepoint" in de else de
tp = de["timepoint"].astype(str)
de["day"] = tp.str.extract(r"day (\d+)")[0].astype(float)
# the axenic experiment is a single comparison; its time point is day 14 (design notes)
de.loc[de["condition"] == "axenic", "day"] = de.loc[de["condition"] == "axenic", "day"].fillna(14.0)
assert de["day"].notna().all(), de.loc[de["day"].isna(), ["condition", "timepoint"]].drop_duplicates()
de["up"] = de["expression_status"] == "significant_up"

out = []
for (cond, day), g in de.groupby(["condition", "day"]):
    for grp in GROUPS:
        sel = g if grp == "all genes" else g[g["locus_tag"].map(hli_class) == grp]
        out.append(dict(condition=cond, day=int(day), group=grp, n_measured=len(sel),
                        n_up=int(sel["up"].sum()), pct_up=100 * sel["up"].mean() if len(sel) else float("nan")))
tab = pd.DataFrame(out)
present = set(de["locus_tag"])
miss = cats[~cats["locus_tag"].isin(present)][["locus_tag", "gene_name", "breadth", "group_id", "copies_in_strain"]]
miss.to_csv(DATA / "hli_not_in_tables.csv", index=False, encoding="utf-8")
print(f"hli genes absent from both tables: {len(miss)}")
print(miss.to_string(index=False))
tab.to_csv(DATA / "hli_up_timecourse.csv", index=False, encoding="utf-8")
print(tab.to_string(index=False))

