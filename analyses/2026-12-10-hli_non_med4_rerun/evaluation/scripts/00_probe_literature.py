"""Discovery probe for Task A: which KG publications name hli genes (any strain) or mention hli in text.

Pulls:
  - list_publications(verbose=True, limit=None): every publication, with abstract and description;
  - discussed_by_publication(all DOIs, verbose=True, limit=None): every discusses edge with evidence quote.
Writes evaluation/data/lit_raw_publications.csv, lit_raw_discusses_hli.csv, lit_raw_kg_calls.csv.
Run from repo root:
  uv run python -X utf8 analyses/2026-12-10-hli_non_med4_rerun/evaluation/scripts/00_probe_literature.py
"""
import re
from pathlib import Path

import pandas as pd
import multiomics_explorer as me

ROOT = Path("analyses/2026-12-10-hli_non_med4_rerun")
OUT = ROOT / "evaluation" / "data"
OUT.mkdir(parents=True, exist_ok=True)
HLI_RE = re.compile(r"\bhli|high[\s-]*light[\s-]*induc|\bHLIP|\bscp[A-E]\b|small CAB", re.IGNORECASE)

hli = pd.read_csv(ROOT / "methods" / "data" / "hli_set.csv", encoding="utf-8")
hli_tags = set(hli.locus_tag)
print("hli set locus tags:", len(hli_tags))

calls = []
rel = me.kg_release_info()
print({k: rel.get(k) for k in list(rel)[:12]})

pubs = me.list_publications(verbose=True, limit=None)
calls.append(dict(tool="list_publications", args="verbose=True, limit=None",
                  total_matching=pubs["total_matching"], returned=len(pubs["results"]),
                  truncated=pubs.get("truncated"), warnings=" | ".join(pubs.get("warnings") or [])))
P = pd.DataFrame(pubs["results"])
keep_cols = [c for c in ["doi", "title", "authors", "year", "organisms", "experiment_count", "treatment_types",
                         "discussed_gene_count", "discussed_pathway_count", "abstract", "description"] if c in P.columns]
P[keep_cols].to_csv(OUT / "lit_raw_publications.csv", index=False, encoding="utf-8")
dois = list(P.doi)
print("publications:", len(dois))

disc = me.discussed_by_publication(publication_dois=dois, verbose=True, limit=None)
calls.append(dict(tool="discussed_by_publication", args=f"publication_dois=all {len(dois)} DOIs, verbose=True, limit=None",
                  total_matching=disc["total_matching"], returned=len(disc["results"]),
                  truncated=disc.get("truncated"), warnings=" | ".join(disc.get("warnings") or [])))
D = pd.DataFrame(disc["results"]).rename(columns={"organism_name": "organism"})  # explorer 0.1.0-alpha.7 renamed the field organism -> organism_name
print("discusses rows:", len(D), "not_found:", disc["not_found"], "not_matched:", disc["not_matched"])
D["is_hli_tag"] = D.entity_id.isin(hli_tags)
D["text_match"] = D.evidence.fillna("").str.contains(HLI_RE) | D.entity_name.fillna("").str.contains(HLI_RE)
H = D[D.is_hli_tag | D.text_match].copy()
H.to_csv(OUT / "lit_raw_discusses_hli.csv", index=False, encoding="utf-8")
pd.DataFrame(calls).to_csv(OUT / "lit_raw_kg_calls.csv", index=False, encoding="utf-8")
print("hli-related discusses rows:", len(H), "of which hli tags:", int(H.is_hli_tag.sum()))
print(H.groupby(["doi", "organism"], dropna=False).agg(n=("entity_id", "size"), n_hli=("is_hli_tag", "sum")).to_string())

# publication text mentions
for fld in ("abstract", "description"):
    if fld in P.columns:
        m = P[P[fld].fillna("").str.contains(HLI_RE)]
        print(fld, "mentions hli:", list(m.doi))
