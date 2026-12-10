"""Prediction 2 reference (researcher's question): can every gene in the target
strains get the same breadth label as hli (Cyanorak group Prochlorococcus-only vs
shared with Synechococcus/Cyanobium), so hli's difference can be set against the
genome's? Annotation only; no expression.

Output: spike/data/genome_breadth_by_strain.csv
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/spike/scripts/11_genome_breadth.py
"""
from pathlib import Path

import pandas as pd
from multiomics_explorer import run_cypher

D = Path("analyses/2026-12-10-hli_non_med4_rerun/spike/data")
STRAINS = ["AS9601", "NATL1A", "NATL2A", "MIT9313", "MIT0604", "MIT9312", "MED4"]  # MED4 = reference

q = """
MATCH (g:Gene) WHERE g.organism_name IN $orgs
OPTIONAL MATCH (g)-[:Gene_in_ortholog_group]->(og:OrthologGroup {source:'cyanorak'})
WITH g, og,
     CASE WHEN og IS NULL THEN 'no_cyanorak_group'
          WHEN any(x IN og.genera WHERE x <> 'Prochlorococcus') THEN 'shared'
          ELSE 'pro_only' END AS breadth
WITH g.organism_name AS organism, g.locus_tag AS locus_tag, og.id AS group_id, breadth
OPTIONAL MATCH (h:Gene)-[:Gene_in_ortholog_group]->(:OrthologGroup {id: group_id})
WHERE h.organism_name = organism
RETURN organism, locus_tag, group_id, breadth, count(DISTINCT h) AS copies_in_strain
"""
orgs = [f"Prochlorococcus {s}" for s in STRAINS]
cy = q.replace("$orgs", "[" + ",".join(f"'{o}'" for o in orgs) + "]")
r = run_cypher(query=cy, limit=None)
d = pd.DataFrame(r["results"])
print("rows:", len(d), "| truncated:", r.get("truncated"))
d["multi_copy"] = d["copies_in_strain"] > 1
tab = d.pivot_table(index="organism", columns="breadth", values="locus_tag", aggfunc="nunique", fill_value=0)
tab["multi_copy_pro_only"] = d[(d.breadth == "pro_only") & d.multi_copy].groupby("organism")["locus_tag"].nunique()
tab["multi_copy_shared"] = d[(d.breadth == "shared") & d.multi_copy].groupby("organism")["locus_tag"].nunique()
tab = tab.fillna(0).astype(int)
tab.to_csv(D / "genome_breadth_by_strain.csv", encoding="utf-8")
print(tab.to_string())
