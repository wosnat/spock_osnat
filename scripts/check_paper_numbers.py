"""List the numbers added to or removed from analyses/<slug>/paper.md since a git version.

Purpose: rewrites after a review can drop a number the argument needed, keep a
stale one, or slip in a new one nobody checked. Comparing the numbers, not the
words, shows exactly which values changed since the version the critic saw, so
the delta pass (or the author) can trace each one to its data file.

Numbers read: decimals (0.18, −1.34), percentages (30%), scientific notation
(2.9 × 10⁻⁴, 1.6e-9) and whole numbers (counts such as "4 of 7"). Not read:
names (MIT9313, PMT_2832), figure and table numbers (Fig. 3, Table S4A), years
(1900–2100), version strings. The References section is skipped.

A number that only moved, or whose sentence was reworded, is not listed; the
comparison counts how often each number appears in the paper.

Usage (from the repo root):
    uv run python scripts/check_paper_numbers.py analyses/<slug> --since <commit>
    # e.g. --since the commit whose paper.md the last critic pass reviewed
Exit code 0, or 1 with --strict when anything is listed.

Tried first and dropped: checking each number against every value in the
analysis's data files. With ~900,000 data values, any two-decimal number or
percentage found a match (200 of 200 random values), so it caught nothing.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+")
NUM = r"[−-]?\d+(?:\.\d+)?"
START = r"(?<![\w.−_-])"  # not glued to a name, a decimal point or a range
END = r"(?![\w]|[.,]\d)"

PATTERNS = [
    re.compile(START + rf"{NUM}\s*[×x]\s*10[⁻⁺]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+"),
    re.compile(START + rf"{NUM}[eE][−+-]?\d+" + END),
    re.compile(START + rf"{NUM}\s?%"),
    re.compile(START + r"[−-]?\d+\.\d+" + END),
    re.compile(START + r"\d+" + END),
]
LABEL_BEFORE = re.compile(r"(?:Figs?\.?|Figures?|Tables?|Supplementary|S)\s*$")


@dataclass(frozen=True)
class Number:
    text: str
    start: int


@dataclass(frozen=True)
class Change:
    text: str
    section: str
    context: str


def extract_numbers(text: str) -> list[Number]:
    """Numbers in `text`, left to right; a span read by an earlier pattern is not read again."""
    taken = [False] * len(text)
    found = []
    for pat in PATTERNS:
        for m in pat.finditer(text):
            if any(taken[m.start():m.end()]):
                continue
            t = m.group(0)
            if LABEL_BEFORE.search(text[max(0, m.start() - 14):m.start()]):
                continue
            if re.fullmatch(r"\d+", t) and 1900 <= int(t) <= 2100:
                continue
            for i in range(m.start(), m.end()):
                taken[i] = True
            found.append(Number(t, m.start()))
    return sorted(found, key=lambda n: n.start)


def _numbers_by_section(md: str) -> list[Change]:
    out, section = [], ""
    for line in md.splitlines():
        h = re.match(r"^##\s+(.*)", line)
        if h and not line.startswith("###"):
            section = h.group(1).strip()
            continue
        if section.lower().startswith("references") or line.startswith("#"):
            continue
        for n in extract_numbers(line):
            a = max(0, n.start - 50)
            out.append(Change(n.text, section, line[a:n.start + len(n.text) + 30].strip()))
    return out


def diff(old_md: str, new_md: str) -> tuple[list[Change], list[Change]]:
    """(removed, added): numbers whose count in the paper went down or up."""
    old, new = _numbers_by_section(old_md), _numbers_by_section(new_md)
    co, cn = Counter(c.text for c in old), Counter(c.text for c in new)
    removed, added = [], []
    left = {t: co[t] - cn[t] for t in co if co[t] > cn[t]}
    for c in reversed(old):
        if left.get(c.text, 0) > 0:
            removed.append(c)
            left[c.text] -= 1
    right = {t: cn[t] - co[t] for t in cn if cn[t] > co[t]}
    for c in reversed(new):
        if right.get(c.text, 0) > 0:
            added.append(c)
            right[c.text] -= 1
    return removed[::-1], added[::-1]


def check(analysis: Path, since: str) -> tuple[list[Change], list[Change]]:
    analysis = Path(analysis).resolve()
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=analysis,
                         capture_output=True, text=True, check=True).stdout.strip()
    rel = (analysis / "paper.md").relative_to(Path(top).resolve()).as_posix()
    old = subprocess.run(["git", "show", f"{since}:{rel}"], cwd=top, capture_output=True,
                         check=True).stdout.decode("utf-8")
    new = (analysis / "paper.md").read_text(encoding="utf-8")
    return diff(old, new)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("analysis", type=Path)
    ap.add_argument("--since", required=True, help="git commit to compare with (e.g. the last reviewed one)")
    ap.add_argument("--strict", action="store_true", help="exit 1 when anything is listed")
    a = ap.parse_args(argv)
    removed, added = check(a.analysis, a.since)
    for title, rows in (("Removed", removed), ("Added", added)):
        print(f"{title} since {a.since}: {len(rows)}")
        for c in rows:
            print(f"  [{c.section}]  {c.text:>12}   …{c.context}…")
    return 1 if (removed or added) and a.strict else 0


if __name__ == "__main__":
    sys.exit(main())
