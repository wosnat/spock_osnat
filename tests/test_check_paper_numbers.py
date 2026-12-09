"""Tests for scripts/check_paper_numbers.py — numbers added to or removed from paper.md since a version."""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_paper_numbers as cpn  # noqa: E402


def texts(text):
    return [n.text for n in cpn.extract_numbers(text)]


# ---- extraction

def test_extracts_decimal_percent_scientific_and_counts():
    got = texts("p = 0.18; 30% of cases; corrected p = 2.9 × 10⁻⁴; log2 fold change −1.34; 4 of 7; p = 1.6e-9")
    assert got == ["0.18", "30%", "2.9 × 10⁻⁴", "−1.34", "4", "7", "1.6e-9"]


def test_skips_names_figures_tables_years():
    assert texts("MIT9313 and WH8102 (Fig. 3; Table S4A; Supplementary Fig. S1a; Biller et al. 2018), log2") == []


def test_skips_version_strings_and_ranges_inside_words():
    assert texts("template 0.2.0-alpha.3, PMT_2832, EW14_1561") == []


# ---- diff

def test_diff_lists_removed_and_added_with_section():
    old = "## Results\n\nPlanned p = 0.12; had urea not risen, p = 0.049.\n\n## Discussion\n\nIt rose in 30% of cases.\n"
    new = "## Results\n\nPlanned p = 0.12.\n\n## Discussion\n\nIt rose in 31% of cases.\n"
    removed, added = cpn.diff(old, new)
    assert [(c.text, c.section) for c in removed] == [("0.049", "Results"), ("30%", "Discussion")]
    assert [(c.text, c.section) for c in added] == [("31%", "Discussion")]


def test_diff_ignores_moved_numbers_and_references():
    old = "## Results\n\nA p = 0.18.\n\n## References\n\nSmith 0.99.\n"
    new = "## Discussion\n\nAs shown, p = 0.18.\n\n## References\n\nJones 0.77.\n"
    assert cpn.diff(old, new) == ([], [])


def test_counts_repeated_numbers(tmp_path):
    old = "## Results\n\n0.18 and 0.18.\n"
    new = "## Results\n\n0.18.\n"
    removed, added = cpn.diff(old, new)
    assert [c.text for c in removed] == ["0.18"] and added == []


def test_old_text_from_git(tmp_path):
    def git(*a):
        subprocess.run(["git", *a], cwd=tmp_path, check=True, capture_output=True)
    git("init", "-q")
    git("config", "user.email", "t@t"); git("config", "user.name", "t")
    a = tmp_path / "analyses" / "x"
    a.mkdir(parents=True)
    (a / "paper.md").write_text("## Results\n\np = 0.049.\n", encoding="utf-8")
    git("add", "."); git("commit", "-qm", "v1")
    (a / "paper.md").write_text("## Results\n\nNothing.\n", encoding="utf-8")
    removed, added = cpn.check(a, "HEAD")
    assert [c.text for c in removed] == ["0.049"] and added == []


def test_reports_the_changed_line_not_another_occurrence():
    old = ("## Supplementary\n\nOnly 11 of them still did.\n\n"
           "Controls on a 13 h light : 11 h dark cycle.\n")
    new = ("## Supplementary\n\nOnly 10 still were.\n\n"
           "Controls on a 13 h light : 11 h dark cycle.\n")
    removed, added = cpn.diff(old, new)
    assert [(c.text, c.context) for c in removed] == [("11", "Only 11 of them still did.")]
    assert [(c.text, c.context) for c in added] == [("10", "Only 10 still were.")]


def test_unchanged_lines_never_reported():
    old = "## Results\n\nNew text.\n\nAS9601 5/6, MIT9312 8/10.\n"
    new = "## Results\n\nNew text with 10 genes.\n\nAS9601 5/6, MIT9312 8/10.\n"
    removed, added = cpn.diff(old, new)
    assert removed == [] and [(c.text, c.context) for c in added] == [("10", "New text with 10 genes.")]

