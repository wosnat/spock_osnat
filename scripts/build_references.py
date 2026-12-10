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
SUFFIXES = {"jr", "jr.", "sr", "sr.", "ii", "iii", "iv", "junior", "júnior"}
# Portuguese/Spanish generational names belong to the family name ("Barreto Filho").
GENERATIONAL = {"filho", "filha", "neto", "neta", "sobrinho"}
GROUP_WORDS = {"consortium", "group", "project", "collaboration", "initiative", "team", "network"}
# Python-Markdown (scripts/build_paper.py) backslash-escapes these; '<' has no
# backslash escape there, so it becomes an entity.
MD_SPECIAL = str.maketrans({**{c: "\\" + c for c in "*_[]`"}, "<": "&lt;"})


def family_name(full_name: str) -> str:
    """Family name from 'Given Middle Family', 'Family, Given' or 'Family Initials'.

    Particles are kept ("van der Meer"), suffixes dropped ("Smith Jr." -> "Smith"),
    generational names kept with the family ("Barreto Filho"), and a group name
    ("... Consortium") returned whole. Anything else: pass --cite-override.
    """
    name = " ".join(full_name.split())
    if "," in name:
        return name.split(",")[0].strip()
    parts = name.split(" ")
    if len(parts) >= 3 and any(p.lower() in GROUP_WORDS for p in parts):  # 'X Genome Consortium'
        return name
    while len(parts) > 1 and parts[-1].lower() in SUFFIXES:
        parts.pop()
    if len(parts) > 1 and _is_initials(parts[-1]) and not _is_initials(parts[0]):
        while len(parts) > 1 and _is_initials(parts[-1]):  # 'Steglich CJ', 'van der Meer J'
            parts.pop()
        return " ".join(parts)
    i = len(parts) - 1
    if i > 1 and parts[i].lower() in GENERATIONAL:  # 'Marcelo Barreto Filho'; 'José Neto' is Neto
        i -= 1
    while i > 1 and parts[i - 1].lower() in PARTICLES:
        i -= 1
    return " ".join(parts[i:])


def _is_initials(token: str) -> bool:
    letters = token.replace(".", "").replace("-", "")
    return 0 < len(letters) <= 3 and letters.isalpha() and letters.isupper()


def _year(p) -> str:
    y = p.get("year")
    try:
        return str(int(float(y)))
    except (TypeError, ValueError, OverflowError):  # None, "", NaN, junk
        return "n.d."


def _base_key(p) -> str:
    if p.get("cite_override"):
        return p["cite_override"]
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


def normalize_doi(raw: str) -> str:
    """'https://doi.org/10.1/X', 'doi:10.1/X', ' 10.1/X ' -> '10.1/X' (case kept)."""
    d = raw.strip()
    for prefix in ("https://doi.org/", "http://doi.org/", "https://dx.doi.org/", "http://dx.doi.org/", "doi:"):
        if d.lower().startswith(prefix):
            return d[len(prefix):].strip()
    return d


def _match_found(dois: list[str], found: list[dict]) -> tuple[list[dict], list[str]]:
    """DOIs are case-insensitive: match on casefold, keep the KG's spelling."""
    by_key = {p["doi"].casefold(): p for p in found}
    if len(by_key) != len(found):
        clash = sorted({p["doi"] for p in found if sum(q["doi"].casefold() == p["doi"].casefold() for q in found) > 1})
        raise ValueError(f"KG DOIs differ only in case, can't tell them apart: {clash}")
    hits = {d.casefold() for d in dois} & by_key.keys()
    return [by_key[k] for k in sorted(hits)], [d for d in dois if d.casefold() not in by_key]


def fetch_publications(dois: list[str]) -> tuple[list[dict], list[str]]:
    """(publications found in the KG, DOIs not found), matched case-insensitively."""
    import multiomics_explorer as me
    res = me.list_publications(publication_dois=list(dois), limit=None)
    return _match_found(dois, res["results"])


def _source_id(raw: str) -> str:
    """'data_source:Cyanorak' / ' eggnog ' -> 'cyanorak' / 'eggnog'."""
    s = raw.strip().lower()
    return s[len("data_source:"):] if s.startswith("data_source:") else s


def pick_sources(sources: list[dict], ids: list[str]) -> tuple[list[dict], list[str]]:
    """(the DataSource entries named, ids the KG doesn't list); ids as rows and kg_release_info give them."""
    by_id = {_source_id(s["source"]): s for s in sources}
    wanted = list(dict.fromkeys(_source_id(i) for i in ids if i.strip()))
    return [by_id[i] for i in wanted if i in by_id], [i for i in wanted if i not in by_id]


def format_source(s: dict) -> str:
    """'Name, version: citation. https://doi.org/DOI; …' — the KG's citation text paired with its DOI.

    Without citation text (an older explorer) the DOIs alone; without a version, it says so.
    """
    version = s.get("version") or "version not recorded in the knowledge graph"
    label = f"{s['name']}, {version}".translate(MD_SPECIAL)
    dois = [d for d in (s.get("dois") or []) if d]
    cites = [c for c in (s.get("citations") or []) if c]
    links = [f"https://doi.org/{d}" for d in dois]
    if cites and len(cites) == len(links):
        refs = [f"{c.strip().rstrip('.')}.".translate(MD_SPECIAL) + f" {u}" for c, u in zip(cites, links)]
    else:
        refs = [f"{c.strip().rstrip('.')}.".translate(MD_SPECIAL) for c in cites] + links
    return f"{label}: " + "; ".join(refs or [s.get("url") or "no citation in the knowledge graph"])


def build_sources(sources: list[dict]) -> pd.DataFrame:
    """One row per database or tool: source, name, version, reference; sorted by name."""
    rows = [dict(source=_source_id(s["source"]), name=s["name"], version=s.get("version"),
                 reference=format_source(s)) for s in sources]
    t = pd.DataFrame(rows, columns=["source", "name", "version", "reference"])
    return t.sort_values("name", key=lambda c: c.str.casefold(), kind="stable").reset_index(drop=True)


def fetch_data_sources() -> list[dict]:
    """kg_release_info's data_sources: every database and tool the KG was built from."""
    import multiomics_explorer as me
    return me.kg_release_info().get("data_sources") or []


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("analysis", type=Path, help="analyses/<slug>")
    ap.add_argument("--doi", action="append", default=[], help="a publication DOI (repeatable)")
    ap.add_argument("--dois-from", type=Path, help="CSV with a DOI column, e.g. methods/data/experiments.csv")
    ap.add_argument("--column", default="publication_doi", help="DOI column in --dois-from (default publication_doi)")
    ap.add_argument("--cite-override", action="append", default=[], metavar="DOI=NAME",
                    help="the author part of a cite key, when the name isn't parsed right (repeatable)")
    ap.add_argument("--source", action="append", default=[], metavar="ID",
                    help="a database or tool the results drew on, by its KG source id: "
                         "cyanorak, eggnog, kegg, go, ... (repeatable)")
    args = ap.parse_args(argv)
    dois = {normalize_doi(d) for d in args.doi if d.strip()}
    if args.dois_from:
        dois |= {normalize_doi(d) for d in read_dois(args.dois_from, args.column)}
    overrides = {}
    for o in args.cite_override:
        doi, sep, who = o.partition("=")
        if not sep or not who.strip():
            ap.error(f"--cite-override needs DOI=NAME, got {o!r}")
        key = normalize_doi(doi).casefold()
        if key in overrides and overrides[key] != who.strip():
            ap.error(f"two --cite-override values for {doi}")
        overrides[key] = who.strip()
    if not dois and not args.source:
        ap.error("give --doi, --dois-from or --source")
    srcs = []
    if args.source:
        available = fetch_data_sources()
        srcs, unknown = pick_sources(available, args.source)
        if unknown:
            valid = ", ".join(sorted(_source_id(s["source"]) for s in available)) or "none (explorer too old?)"
            print(f"Source ids the KG doesn't list (nothing written): {unknown}. Valid ids: {valid}",
                  file=sys.stderr)
            return 1
    t = pd.DataFrame(columns=["cite", "doi", "year", "reference"])
    if dois:
        pubs, missing = fetch_publications(sorted(dois))
        if missing:
            print(f"Not in the KG (nothing written): {missing}", file=sys.stderr)
            return 1
        unused = sorted(set(overrides) - {p["doi"].casefold() for p in pubs})
        if unused:
            ap.error(f"--cite-override for DOIs not in this run (typo?): {unused}")
        pubs = [dict(p, cite_override=overrides.get(p["doi"].casefold())) for p in pubs]
        t = build(pubs)
        t.to_csv(args.analysis / "references.csv", index=False, encoding="utf-8")
    lines = ["<!-- generated by scripts/build_references.py; copy into paper.md References -->", ""]
    if len(t):
        lines += ["Data sources (publication metadata from the knowledge graph):", ""]
        lines += [f"- {r}" for r in t.reference]
    if srcs:
        s = build_sources(srcs)
        s.to_csv(args.analysis / "data_sources.csv", index=False, encoding="utf-8")
        lines += ([""] if len(t) else []) + [
            "Databases and annotation tools (versions and citations from the knowledge graph):", ""]
        lines += [f"- {r}" for r in s.reference]
    (args.analysis / "references.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {len(t)} publications and {len(srcs)} databases/tools to {args.analysis / 'references.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
