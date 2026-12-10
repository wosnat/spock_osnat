"""Daily-rhythm calls for the NATL2A hli genes, from the KG (Biller et al. 2018 Table S4A).

The Supplementary Text first took "37 of 38 genes annotated hli are periodic in the
light-dark controls" from the paper's PDF. The KG holds the same table as boolean
derived metrics on the NATL2A extended-darkness experiments (open issue S1), so the
number is re-read here for our own hli set (spike/data/hli_set.csv, NATL2A rows).

Writes evaluation/data/periodicity_natl2a_hli.csv (one row per hli gene x metric)
and evaluation/data/periodicity_natl2a_hli_summary.csv (counts per metric).
"""
from pathlib import Path

import pandas as pd
from multiomics_explorer import genes_by_boolean_metric, list_derived_metrics, to_dataframe

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
A = ROOT / "analyses/2026-12-10-hli_non_med4_rerun"
DOI = "10.1128/mSystems.00040-18"

hli = pd.read_csv(A / "spike/data/hli_set.csv", encoding="utf-8")
hli = hli[hli["organism"].str.contains("NATL2A")]
print("NATL2A hli genes:", len(hli), hli["status"].value_counts().to_dict())

dms = list_derived_metrics(publication_dois=[DOI], organism="NATL2A", value_kind="boolean", limit=50)
dmdf = to_dataframe(dms)
print(dmdf[["derived_metric_id", "metric_type"]].to_string(index=False))

res = genes_by_boolean_metric(derived_metric_ids=list(dmdf["derived_metric_id"]),
                              locus_tags=list(hli["locus_tag"]), limit=1000)
print("total_matching", res["total_matching"], "returned", res["returned"], "warnings", res.get("warnings"))
for m in res["by_metric"]:
    print({k: m.get(k) for k in ("derived_metric_id", "metric_type", "true_count", "false_count", "dm_false_count")})
rows = to_dataframe(res)
rows = rows.merge(dmdf[["derived_metric_id", "metric_type"]], on="derived_metric_id", how="left")
rows = rows.merge(hli[["locus_tag", "status"]], on="locus_tag", how="left")
rows.to_csv(A / "evaluation/data/periodicity_natl2a_hli.csv", index=False, encoding="utf-8")

flagged = rows[rows["value"].astype(str).isin(["flagged", "True", "true"])]
summ = []
for mt in dmdf["metric_type"]:
    f = flagged[flagged["metric_type"] == mt]
    summ.append(dict(metric_type=mt, hli_genes=len(hli), core_genes=int((hli["status"] == "core").sum()),
                     flagged_all=f["locus_tag"].nunique(), flagged_core=f.loc[f["status"] == "core", "locus_tag"].nunique()))
summ = pd.DataFrame(summ)
print(summ.to_string(index=False))
summ.to_csv(A / "evaluation/data/periodicity_natl2a_hli_summary.csv", index=False, encoding="utf-8")
