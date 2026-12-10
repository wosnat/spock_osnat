"""Plan step 5 (described part, per-OG heatmaps): how many hli ortholog groups hold
more than a few genes, and in which strains.

Annotation only (hli_set.csv from script 04, med4_hli_set.csv from script 09).
Output: spike/data/og_sizes.csv
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/spike/scripts/10_og_sizes.py
"""
from pathlib import Path

import pandas as pd

D = Path("analyses/2026-12-10-hli_non_med4_rerun/spike/data")
TARGET = ["AS9601", "NATL1A", "NATL2A", "MIT9313", "MIT0604", "MIT9312"]

hs = pd.read_csv(D / "hli_set.csv", encoding="utf-8")
hs = hs[hs["status"].isin(["core", "candidate"])].copy()
m4 = pd.read_csv(D / "med4_hli_set.csv", encoding="utf-8")
m4 = m4[~m4["relative"]].assign(organism="Prochlorococcus MED4")
allg = pd.concat([hs[["organism", "locus_tag", "group_id"]], m4[["organism", "locus_tag", "group_id"]]])
allg["short"] = allg["organism"].str.replace("Prochlorococcus ", "", regex=False)
allg["side"] = allg["short"].map(lambda s: "target" if s in TARGET else ("MED4" if s == "MED4" else
                                 ("Syn" if s.startswith("Synechococcus") else "other Pro")))
allg["group_id"] = allg["group_id"].fillna("(no Cyanorak group)")

br = pd.read_csv(D / "hli_group_breadth.csv", encoding="utf-8").set_index("group_id")["breadth"]
t = allg[allg["side"] == "target"]
out = pd.DataFrame({
    "breadth": allg.groupby("group_id")["group_id"].first().map(br),
    "target_genes": t.groupby("group_id")["locus_tag"].nunique(),
    "target_strains": t.groupby("group_id")["short"].nunique(),
    "per_strain": t.groupby("group_id")["short"].apply(lambda s: ", ".join(f"{k} {v}" for k, v in s.value_counts().items())),
    "med4_genes": allg[allg["side"] == "MED4"].groupby("group_id")["locus_tag"].nunique(),
    "syn_genes": allg[allg["side"] == "Syn"].groupby("group_id")["locus_tag"].nunique(),
}).fillna({"target_genes": 0, "target_strains": 0, "med4_genes": 0, "syn_genes": 0})
out = out.sort_values("target_genes", ascending=False)
out.to_csv(D / "og_sizes.csv", encoding="utf-8")
pd.set_option("display.width", 250)
pd.set_option("display.max_colwidth", 90)
print(out.to_string())
for k in (1, 3, 5, 10):
    print(f"groups with >= {k} target genes: {(out['target_genes'] >= k).sum()}")
print("groups with >= 2 target strains:", (out["target_strains"] >= 2).sum())
