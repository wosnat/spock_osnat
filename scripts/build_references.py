"""References for paper.md from KG publications.

Writes, at the analysis root:
  references.csv  cite key, DOI, year and the full reference line, one row per publication
  references.md   the "Data sources" list for paper.md's References section

Usage (from the repo root):
  uv run python scripts/build_references.py analyses/<slug> --dois-from analyses/<slug>/methods/data/experiments.csv
  uv run python scripts/build_references.py analyses/<slug> --doi 10.1128/JB.01097-06 --doi ...

Cite keys are author–year: "Smith (2006)", "Smith & Jones (2006)", "Smith et al.
(2006)", with 2006a / 2006b when two keys collide. Every DOI must be in the KG
(research-notebook.md — Citations): a DOI the KG doesn't hold stops the run and
nothing is written. Literature found outside the KG is listed by hand, after
these, marked as literature.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

PARTICLES = {"van", "von", "der", "den", "de", "del", "della", "di", "da", "du", "la", "le", "ter", "ten", "dos", "das"}
SUFFIXES = {"jr", "jr.", "sr", "sr.", "ii", "iii", "iv"}
MD_SPECIAL = str.maketrans({"*": r"\*", "_": r"\_"})


def family_name(full_name: str) -> str:
    """Family name from 'Given Middle Family', 'Family, Given', with particles kept and suffixes dropped."""
    name = " ".join(full_name.split())
    if "," in name:
        return name.split(",")[0].strip()
    parts = name.split(" ")
    while len(parts) > 1 and parts[-1].lower() in SUFFIXES:
        parts.pop()
    i = len(parts) - 1
    while i > 1 and parts[i - 1].lower() in PARTICLES:
        i -= 1
    return " ".join(parts[i:])


def _year(p) -> str:
    y = p.get("year")
    return "n.d." if y is None or (isinstance(y, float) and pd.isna(y)) else str(int(y))


def _base_key(p) -> str:
    a = [x for x in (p.get("authors") or []) if x and x.strip()]
    if not a:
        who = "Anonymous"
    elif len(a) == 1:
        who = family_name(a[0])
    elif len(a) == 2:
        who = f"{family_name(a[0])} & {family_name(a[1])}"
    else:
        who = f"{family_name(a[0])} et al."
    return who


def cite_keys(pubs: list[dict]) -> dict[str, str]:
    """DOI → cite key; keys that would collide get a / b / … after the year, in title order."""
    groups: dict[tuple[str, str], list[dict]] = {}
    for p in pubs:
        groups.setdefault((_base_key(p), _year(p)), []).append(p)
    keys = {}
    for (who, year), ps in groups.items():
        if len(ps) == 1:
            keys[ps[0]["doi"]] = f"{who} ({year})"
            continue
        for i, p in enumerate(sorted(ps, key=lambda q: ((q.get("title") or "").casefold(), q["doi"]))):
            keys[p["doi"]] = f"{who} ({year}{chr(ord('a') + i)})"
    return keys


def format_reference(p: dict, max_authors: int = 20, year_label: str | None = None) -> str:
    """'Authors (Year). Title. *Journal*. https://doi.org/DOI', markdown-escaped."""
    a = [x.strip() for x in (p.get("authors") or []) if x and x.strip()]
    if not a:
        authors = "Anonymous"
    elif len(a) > max_authors:
        authors = ", ".join(a[:max_authors]) + ", et al."
    else:
        authors = ", ".join(a)
    year = year_label or _year(p)
    title = (p.get("title") or "").strip().rstrip(".")
    parts = [f"{authors} ({year})".translate(MD_SPECIAL), f"{title}.".translate(MD_SPECIAL)]
    if p.get("journal"):
        parts.append(f"*{p['journal'].strip().translate(MD_SPECIAL)}*.")
    parts.append(f"https://doi.org/{p['doi']}")
    return " ".join(parts[:1]) + ". " + " ".join(parts[1:])


def build(pubs: list[dict]) -> pd.DataFrame:
    """One row per publication: cite, doi, year, reference; sorted by cite key."""
    dois = [p["doi"] for p in pubs]
    dup = sorted({d for d in dois if dois.count(d) > 1})
    if dup:
        raise ValueError(f"duplicate DOIs: {dup}")
    keys = cite_keys(pubs)
    rows = []
    for p in pubs:
        letter = keys[p["doi"]].rsplit("(", 1)[1].rstrip(")")  # year label incl. a/b
        rows.append(dict(cite=keys[p["doi"]], doi=p["doi"], year=p.get("year"),
                         reference=format_reference(p, year_label=letter)))
    t = pd.DataFrame(rows, columns=["cite", "doi", "year", "reference"])
    return t.sort_values("cite", key=lambda s: s.str.casefold(), kind="stable").reset_index(drop=True)


def read_dois(csv_path, column: str) -> list[str]:
    """Unique, sorted, non-blank DOIs from one column of a CSV."""
    df = pd.read_csv(csv_path, encoding="utf-8", dtype=str)
    if column not in df.columns:
        raise KeyError(f"column {column!r} not in {csv_path} (columns: {list(df.columns)})")
    return sorted({d.strip() for d in df[column].dropna() if d.strip()})


def fetch_publications(dois: list[str]) -> tuple[list[dict], list[str]]:
    """(publications found in the KG, DOIs not found)."""
    import multiomics_explorer as me
    res = me.list_publications(publication_dois=list(dois), limit=None)
    found = [p for p in res["results"] if p["doi"] in set(dois)]
    have = {p["doi"] for p in found}
    return found, [d for d in dois if d not in have]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("analysis", type=Path, help="analyses/<slug>")
    ap.add_argument("--doi", action="append", default=[], help="a publication DOI (repeatable)")
    ap.add_argument("--dois-from", type=Path, help="CSV with a DOI column, e.g. methods/data/experiments.csv")
    ap.add_argument("--column", default="publication_doi", help="DOI column in --dois-from (default publication_doi)")
    args = ap.parse_args(argv)
    dois = set(d.strip() for d in args.doi if d.strip())
    if args.dois_from:
        dois |= set(read_dois(args.dois_from, args.column))
    if not dois:
        ap.error("give --doi or --dois-from")
    pubs, missing = fetch_publications(sorted(dois))
    if missing:
        print(f"Not in the KG (nothing written): {missing}", file=sys.stderr)
        return 1
    t = build(pubs)
    t.to_csv(args.analysis / "references.csv", index=False, encoding="utf-8")
    lines = ["<!-- generated by scripts/build_references.py; copy into paper.md References -->", "",
             "Data sources (publication metadata from the knowledge graph):", ""]
    lines += [f"- {r}" for r in t.reference]
    (args.analysis / "references.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {len(t)} references to {args.analysis / 'references.csv'} and references.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
