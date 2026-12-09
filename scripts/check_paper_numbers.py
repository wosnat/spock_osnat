"""List the numbers added to or removed from analyses/<slug>/paper.md since a git version.

Purpose: rewrites after a review can drop a number the argument needed, keep a
stale one, or slip in a new one nobody checked. Comparing the numbers, not the
words, shows exactly which values changed since the version the critic saw, so
the delta pass (or the author) can trace each one to its data file.

Numbers read: decimals (0.18, −1.34), percentages (30%), scientific notation
(2.9 × 10⁻⁴, 1.6e-9) and whole numbers (counts such as "4 of 7"). Not read:
names (MIT9313, PMT_2832), figure and table numbers (Fig. 3, Table S4A), years
(1900–2100), version strings. The References section is skipped.

Only changed lines are compared. A number that only moved, or whose sentence
was reworded, cancels out between the removed and the added side.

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
import difflib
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


def _lines(md: str) -> list[tuple[str, str]]:
    """(section, line) for every body line outside References."""
    out, section = [], ""
    for line in md.splitlines():
        h = re.match(r"^##\s+(.*)", line)
        if h and not line.startswith("###"):
            section = h.group(1).strip()
            continue
        if section.lower().startswith("references") or line.startswith("#"):
            continue
        out.append((section, line))
    return out


def _numbers(lines: list[tuple[str, str]]) -> list[Change]:
    out = []
    for section, line in lines:
        for n in extract_numbers(line):
            a = max(0, n.start - 50)
            out.append(Change(n.text, section, line[a:n.start + len(n.text) + 30].strip()))
    return out


def diff(old_md: str, new_md: str) -> tuple[list[Change], list[Change]]:
    """(removed, added): numbers on changed lines that did not reappear on another changed line.

    Unchanged lines are never reported. A number that only moved, or whose sentence
    was reworded, cancels out between the removed and the added side.
    """
    old, new = _lines(old_md), _lines(new_md)
    sm = difflib.SequenceMatcher(a=[l for _, l in old], b=[l for _, l in new], autojunk=False)
    gone, came = [], []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != "equal":
            gone += _numbers(old[i1:i2])
            came += _numbers(new[j1:j2])
    cg, cc = Counter(c.text for c in gone), Counter(c.text for c in came)
    keep_gone = {t: cg[t] - cc[t] for t in cg if cg[t] > cc[t]}
    keep_came = {t: cc[t] - cg[t] for t in cc if cc[t] > cg[t]}

    def pick(items, keep):
        out = []
        for c in items:
            if keep.get(c.text, 0) > 0:
                out.append(c)
                keep[c.text] -= 1
        return out
    return pick(gone, keep_gone), pick(came, keep_came)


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
