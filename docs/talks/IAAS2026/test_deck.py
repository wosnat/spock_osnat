"""Structure checks for the IAAS 2026 deck.

Run: uv run --no-project --with python-pptx --with pytest --with matplotlib \
         python -m pytest docs/talks/IAAS2026/test_deck.py -v
"""
import sys
from pathlib import Path

import pytest
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_deck  # noqa: E402

BADGES = {3: "INTEGRATION", 4: "DONE RIGHT", 6: "INTEGRATION", 7: "DONE RIGHT",
          8: "DONE RIGHT", 9: "DONE RIGHT", 10: "INTEGRATION", 11: "INTEGRATION",
          12: "BOTH"}
PENDING_SLIDES = {6, 7, 8, 9, 10, 11}


@pytest.fixture(scope="module")
def deck(tmp_path_factory):
    out = tmp_path_factory.mktemp("deck") / "deck.pptx"
    build_deck.build(out, pending=True)
    return Presentation(out)


def names(slide):
    return {sh.name for sh in slide.shapes}


def test_twelve_slides(deck):
    assert len(deck.slides) == 12


def test_every_slide_has_notes(deck):
    for i, s in enumerate(deck.slides, 1):
        assert s.has_notes_slide and s.notes_slide.notes_text_frame.text.strip(), f"slide {i}"


def test_badges_match_outline(deck):
    for i, s in enumerate(deck.slides, 1):
        found = {n[len("badge_"):] for n in names(s) if n.startswith("badge_")}
        expected = {BADGES[i]} if i in BADGES else set()
        assert found == expected, f"slide {i}: {found} != {expected}"


def test_figs_exist():
    missing = [f"{k}: {p}" for k, p in build_deck.FIGS.items() if not Path(p).exists()]
    assert not missing, missing


def test_missing_fig_fails_loudly(tmp_path, monkeypatch):
    monkeypatch.setitem(build_deck.FIGS, "overview", tmp_path / "nope.png")
    with pytest.raises(FileNotFoundError, match="nope.png"):
        build_deck.build(tmp_path / "x.pptx")


def test_pictures_inside_slide(deck):
    W, H = deck.slide_width, deck.slide_height
    for i, s in enumerate(deck.slides, 1):
        for sh in s.shapes:
            if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                assert sh.left >= 0 and sh.top >= 0, f"slide {i} {sh.name}"
                assert sh.left + sh.width <= W and sh.top + sh.height <= H, f"slide {i} {sh.name}"


def test_pending_tag_on(deck):
    on = {i for i, s in enumerate(deck.slides, 1) if "pending_tag" in names(s)}
    assert on == PENDING_SLIDES


def test_pending_tag_off(tmp_path):
    out = tmp_path / "final.pptx"
    build_deck.build(out, pending=False)
    assert not any("pending_tag" in names(s) for s in Presentation(out).slides)


def test_descriptive_labels(deck):
    for i in (10, 11):
        assert "label_descriptive" in names(deck.slides[i - 1]), f"slide {i}"


def test_left_out_items_absent(deck):
    text = " ".join(sh.text_frame.text for s in deck.slides for sh in s.shapes if sh.has_text_frame)
    notes = " ".join(s.notes_slide.notes_text_frame.text for s in deck.slides)
    for banned in ("82%", "wrong genes", "DNA damage", "DNA-damage"):
        assert banned not in text + notes, banned
