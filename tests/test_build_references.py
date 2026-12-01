"""Tests for scripts/build_references.py — paper.md references from KG publications."""
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_references as br  # noqa: E402


def pub(doi, authors, year=2006, title="A title", journal="A Journal"):
    return dict(doi=doi, authors=authors, year=year, title=title, journal=journal)


# ---- family names
@pytest.mark.parametrize("name, family", [
    ("Claudia Steglich", "Steglich"),
    ("Sallie W. Chisholm", "Chisholm"),
    ("Maya I. Anjur-Dietrich", "Anjur-Dietrich"),
    ("Ludwig van Beethoven", "van Beethoven"),
    ("Jan van der Meer", "van der Meer"),
    ("John Smith Jr.", "Smith"),
    ("John Smith III", "Smith"),
    ("Smith, John", "Smith"),
    ("Plato", "Plato"),
    ("  Daniel   Sher ", "Sher"),
])
def test_family_name(name, family):
    assert br.family_name(name) == family


# ---- cite keys
def test_cite_one_two_and_many_authors():
    pubs = [pub("d1", ["Ann Smith"]), pub("d2", ["Ann Smith", "Bo Jones"], 2007),
            pub("d3", ["Ann Smith", "Bo Jones", "Cy Lee"], 2008)]
    assert br.cite_keys(pubs) == {"d1": "Smith (2006)", "d2": "Smith & Jones (2007)", "d3": "Smith et al. (2008)"}


def test_cite_same_key_gets_letters_in_title_order():
    pubs = [pub("d1", ["Ann Smith", "B C", "D E"], title="Zebra"),
            pub("d2", ["Ann Smith", "F G", "H I"], title="Apple")]
    assert br.cite_keys(pubs) == {"d2": "Smith et al. (2006a)", "d1": "Smith et al. (2006b)"}


def test_cite_missing_year_and_authors():
    keys = br.cite_keys([pub("d1", ["Ann Smith"], year=None), pub("d2", [], 2010)])
    assert keys == {"d1": "Smith (n.d.)", "d2": "Anonymous (2010)"}


# ---- reference lines
def test_reference_line_format():
    p = pub("10.1/x", ["Ann Smith", "Bo Jones"], 2016, "Light sensing.", "The ISME Journal")
    assert br.format_reference(p) == "Ann Smith, Bo Jones (2016). Light sensing. *The ISME Journal*. https://doi.org/10.1/x"


def test_reference_escapes_markdown_characters():
    p = pub("10.1/x", ["Ann Smith"], title="The *hli* family_genes")
    assert "The \\*hli\\* family\\_genes." in br.format_reference(p)


def test_reference_caps_long_author_lists():
    authors = [f"Author{i} Name{i}" for i in range(30)]
    line = br.format_reference(pub("d", authors), max_authors=20)
    assert "Author19 Name19, et al. (2006)" in line and "Author20" not in line


def test_reference_without_journal_or_authors():
    line = br.format_reference(pub("10.1/x", [], journal=None))
    assert line == "Anonymous (2006). A title. https://doi.org/10.1/x"


# ---- the table
def test_build_sorts_by_cite_key_and_keeps_every_doi():
    pubs = [pub("d1", ["Zed Young"], 2001), pub("d2", ["Amy Adams"], 2005), pub("d3", ["Amy Adams"], 2003)]
    t = br.build(pubs)
    assert list(t.columns) == ["cite", "doi", "year", "reference"]
    assert list(t.doi) == ["d3", "d2", "d1"]


def test_build_rejects_duplicate_dois():
    with pytest.raises(ValueError, match="duplicate"):
        br.build([pub("d1", ["A B"]), pub("d1", ["A B"])])


# ---- DOIs from the analysis
def test_read_dois_from_csv_column_deduplicates_and_drops_blanks(tmp_path):
    f = tmp_path / "experiments.csv"
    pd.DataFrame({"publication_doi": ["d2", "d1", "d2", "", None]}).to_csv(f, index=False)
    assert br.read_dois(f, "publication_doi") == ["d1", "d2"]


def test_read_dois_missing_column_names_it(tmp_path):
    f = tmp_path / "e.csv"
    pd.DataFrame({"doi": ["d1"]}).to_csv(f, index=False)
    with pytest.raises(KeyError, match="publication_doi"):
        br.read_dois(f, "publication_doi")


# ---- command line (KG call replaced by a fake)
def fake_fetch(dois):
    known = {"10.1/a": pub("10.1/a", ["Ann Smith"], 2016, "Ä title with ümlauts")}
    return [known[d] for d in dois if d in known], [d for d in dois if d not in known]


def test_cli_writes_csv_and_markdown_utf8(tmp_path, monkeypatch):
    monkeypatch.setattr(br, "fetch_publications", fake_fetch)
    root = tmp_path / "analyses" / "x"
    root.mkdir(parents=True)
    assert br.main([str(root), "--doi", "10.1/a"]) == 0
    t = pd.read_csv(root / "references.csv", encoding="utf-8")
    assert t.cite.tolist() == ["Smith (2016)"]
    md = (root / "references.md").read_text(encoding="utf-8")
    assert md.splitlines()[-1] == "- Ann Smith (2016). Ä title with ümlauts. *A Journal*. https://doi.org/10.1/a"


def test_cli_fails_on_doi_not_in_kg_and_writes_nothing(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(br, "fetch_publications", fake_fetch)
    root = tmp_path / "x"
    root.mkdir()
    assert br.main([str(root), "--doi", "10.1/a", "--doi", "10.9/missing"]) == 1
    assert "10.9/missing" in capsys.readouterr().err
    assert not (root / "references.csv").exists()


def test_cli_needs_some_dois(tmp_path):
    with pytest.raises(SystemExit):
        br.main([str(tmp_path)])


# ---- live KG (skipped when no KG is reachable; checked only when this test runs)
def _require_kg():
    try:
        import multiomics_explorer as me
        me.kg_release_info()
    except Exception as e:
        pytest.skip(f"no KG reachable: {type(e).__name__}")


def test_live_fetch_finds_a_known_publication_and_reports_a_missing_one():
    _require_kg()
    found, missing = br.fetch_publications(["10.1128/JB.01097-06", "10.0000/not-a-real-doi"])
    assert [p["doi"] for p in found] == ["10.1128/JB.01097-06"]
    assert missing == ["10.0000/not-a-real-doi"]
    assert br.build(found).cite.tolist() == ["Steglich et al. (2006)"]


# ---- from the code review
@pytest.mark.parametrize("name, family", [
    ("Marcelo Malisano Barreto Filho", "Barreto Filho"),
    ("João Silva Neto", "Silva Neto"),
    ("Smith J", "Smith"),
    ("Steglich CJ", "Steglich"),
    ("Prochlorococcus Genome Consortium", "Prochlorococcus Genome Consortium"),
])
def test_family_name_review_cases(name, family):
    assert br.family_name(name) == family


@pytest.mark.parametrize("year, label", [(2006, "2006"), (2006.0, "2006"), ("2006", "2006"), ("2006.0", "2006"),
                                         (None, "n.d."), ("", "n.d."), (float("nan"), "n.d.")])
def test_year_label_tolerates_strings_and_floats(year, label):
    assert br.cite_keys([pub("d", ["A Smith"], year=year)]) == {"d": f"Smith ({label})"}


def test_reference_renders_special_characters_literally_in_paper_html():
    import markdown
    line = br.format_reference(pub("10.1/x", ["A_B Smith*"], title="[Fe-S] <i>clusters</i> `x` and 5 < 6"))
    html = markdown.markdown("- " + line, extensions=["tables", "fenced_code", "sane_lists"])
    assert "\\" not in html and "<i>" not in html and "<code>" not in html
    assert "A_B Smith* (2006)" in html
    assert "[Fe-S] &lt;i" in html and "`x` and 5 &lt; 6" in html


def test_normalize_doi_strips_prefixes():
    for raw in ["https://doi.org/10.1/AbC", "http://dx.doi.org/10.1/AbC", "doi:10.1/AbC", " 10.1/AbC "]:
        assert br.normalize_doi(raw) == "10.1/AbC"


def fake_fetch_case(dois):
    kg = {"10.1128/JB.01097-06": pub("10.1128/JB.01097-06", ["Claudia Steglich", "B C", "D E"])}
    found = [kg[k] for k in kg if k.casefold() in {d.casefold() for d in dois}]
    return br._match_found(dois, found)


def test_cli_matches_doi_case_insensitively_and_keeps_kg_spelling(tmp_path, monkeypatch):
    monkeypatch.setattr(br, "fetch_publications", fake_fetch_case)
    assert br.main([str(tmp_path), "--doi", "https://doi.org/10.1128/jb.01097-06"]) == 0
    assert pd.read_csv(tmp_path / "references.csv").doi.tolist() == ["10.1128/JB.01097-06"]


def test_cli_cite_override(tmp_path, monkeypatch):
    monkeypatch.setattr(br, "fetch_publications", fake_fetch)
    assert br.main([str(tmp_path), "--doi", "10.1/a", "--cite-override", "10.1/a=Smith Lab"]) == 0
    t = pd.read_csv(tmp_path / "references.csv")
    assert t.cite.tolist() == ["Smith Lab (2016)"]
    assert (tmp_path / "references.md").read_text(encoding="utf-8").splitlines()[-1].startswith("- Ann Smith (2016).")


@pytest.mark.parametrize("name, family", [
    ("José Neto", "Neto"),           # two tokens: Neto is the surname
    ("Smith Junior", "Smith"),       # a suffix, like Jr.
    ("Anne Team", "Team"),           # a person, not a group
])
def test_family_name_delta_review_cases(name, family):
    assert br.family_name(name) == family


def test_cli_rejects_a_cite_override_for_a_doi_not_in_the_run(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(br, "fetch_publications", fake_fetch)
    with pytest.raises(SystemExit):
        br.main([str(tmp_path), "--doi", "10.1/a", "--cite-override", "10.9/typo=Foo"])
    assert "10.9/typo" in capsys.readouterr().err
    assert not (tmp_path / "references.csv").exists()


def test_match_found_refuses_kg_dois_differing_only_in_case():
    with pytest.raises(ValueError, match="differ only in case"):
        br._match_found(["10.1/a"], [pub("10.1/A", ["A B"]), pub("10.1/a", ["C D"])])
