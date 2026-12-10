"""Probe: oxidative-stress candidate terms in the curated / role ontologies and GO, with term ids.

Annotation only. Prints, writes nothing.
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/methods/scripts/03_probe_ontology.py
"""
import pandas as pd
from multiomics_explorer import GraphConnection, search_ontology

pd.set_option("display.width", 250)
pd.set_option("display.max_colwidth", 110)
with GraphConnection() as conn:
    for onto, q in [("cyanorak_role", None), ("tigr_role", "detoxification OR oxidative OR stress OR adaptation"),
                    ("go_bp", "oxidative OR \"hydrogen peroxide\" OR superoxide OR \"reactive oxygen\""),
                    ("go_mf", "antioxidant OR peroxidase OR \"superoxide dismutase\" OR catalase OR peroxiredoxin"),
                    ("kegg", "peroxiredoxin OR \"superoxide dismutase\" OR catalase OR peroxidase"),
                    ("cog_category", None)]:
        r = search_ontology(search_text=q, ontology=onto, limit=200, organism=None, conn=conn)
        rows = pd.DataFrame(r["results"])
        print(f"\n=== {onto} / {q}: total_matching={r.get('total_matching')} cols={rows.columns.tolist()[:12]}")
        if rows.empty:
            continue
        if onto == "cyanorak_role":
            rows = rows[rows["id"].str.contains(r"role:D", na=False)] if "id" in rows else rows
        cols = [c for c in ["id", "term_id", "name", "level", "gene_count", "organism_count"] if c in rows.columns]
        print(rows[cols].to_string(index=False))
