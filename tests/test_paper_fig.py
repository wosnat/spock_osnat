"""Tests for scripts/paper_fig.py — the paper-figure frame (fixed width, minimum font size, PNG + SVG)."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pytest  # noqa: E402
from PIL import Image  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import paper_fig as pf  # noqa: E402


@pytest.fixture(autouse=True)
def _close_all():
    yield
    plt.close("all")


def good_figure(width=pf.PAGE_W, height=3.0):
    fig = pf.figure(height, width=width)
    ax = pf.axes_at(fig, 0.8, 0.6, width - 1.2, height - 1.0)
    ax.plot([0, 1], [0, 1])
    ax.set_xlabel("time (h)", fontsize=9)
    ax.tick_params(labelsize=8)
    return fig


def test_constants_match_the_skill():
    assert (pf.PAGE_W, pf.COL_W, pf.MIN_PT) == (7.2, 3.5, 8)


def test_figure_has_requested_size():
    fig = pf.figure(4.0)
    assert tuple(fig.get_size_inches()) == pytest.approx((7.2, 4.0))


def test_axes_at_places_axes_in_inches():
    fig = pf.figure(4.0)
    ax = pf.axes_at(fig, 1.0, 0.5, 3.0, 2.0)
    box = ax.get_position()
    assert (box.x0 * 7.2, box.y0 * 4.0, box.width * 7.2, box.height * 4.0) == pytest.approx((1.0, 0.5, 3.0, 2.0))


def test_panel_letter_is_bold_11pt_at_top_left_inches():
    fig = pf.figure(4.0)
    t = pf.panel_letter(fig, 0.1, 0.2, "a")
    assert (t.get_text(), t.get_fontsize(), t.get_fontweight()) == ("a", 11, "bold")
    assert t.get_position() == pytest.approx((0.1 / 7.2, 1 - 0.2 / 4.0))


def test_clean_spines_keeps_only_left_and_bottom():
    fig = pf.figure(3.0)
    ax = pf.axes_at(fig, 1, 1, 2, 1)
    pf.clean_spines(ax)
    assert {s: ax.spines[s].get_visible() for s in ax.spines} == {
        "left": True, "bottom": True, "top": False, "right": False}


def test_check_passes_on_a_good_figure():
    pf.check_figure(good_figure())


def test_check_passes_on_a_column_figure_checked_at_column_width():
    pf.check_figure(good_figure(width=pf.COL_W, height=2.5), width=pf.COL_W)


def test_check_fails_on_wrong_width():
    fig = good_figure(width=6.0)
    with pytest.raises(pf.FigureCheckError, match="width 6.00 in"):
        pf.check_figure(fig)


def test_check_fails_on_small_tick_labels():
    fig = good_figure()
    fig.axes[0].tick_params(labelsize=6)
    with pytest.raises(pf.FigureCheckError, match="below 8 pt"):
        pf.check_figure(fig)


def test_check_ignores_invisible_and_empty_text():
    fig = good_figure()
    fig.text(0.5, 0.5, "hidden", fontsize=5).set_visible(False)
    fig.text(0.5, 0.5, "   ", fontsize=5)
    pf.check_figure(fig)


def test_check_fails_on_text_cut_off_at_the_edge():
    fig = good_figure()
    fig.text(0.98, 0.5, "a long label that runs off the page", fontsize=9)
    with pytest.raises(pf.FigureCheckError, match="outside the figure.*right"):
        pf.check_figure(fig)


def test_save_writes_png_and_svg_at_exact_width(tmp_path):
    fig = good_figure()
    pf.save_paper_figure(fig, tmp_path / "fig1")
    with Image.open(tmp_path / "fig1.png") as im:
        assert im.size[0] == round(7.2 * 300)
    assert (tmp_path / "fig1.svg").read_text(encoding="utf-8").lstrip().startswith("<?xml")


def test_save_closes_the_figure(tmp_path):
    fig = good_figure()
    pf.save_paper_figure(fig, tmp_path / "fig1")
    assert not plt.fignum_exists(fig.number)


def test_save_is_byte_reproducible(tmp_path):
    pf.save_paper_figure(good_figure(), tmp_path / "a")
    pf.save_paper_figure(good_figure(), tmp_path / "b")
    assert (tmp_path / "a.svg").read_bytes() == (tmp_path / "b.svg").read_bytes()
    assert (tmp_path / "a.png").read_bytes() == (tmp_path / "b.png").read_bytes()


def test_save_refuses_a_failing_figure_and_writes_nothing(tmp_path):
    fig = good_figure(width=6.0)
    with pytest.raises(pf.FigureCheckError):
        pf.save_paper_figure(fig, tmp_path / "bad")
    assert list(tmp_path.iterdir()) == []


def test_save_creates_the_folder(tmp_path):
    pf.save_paper_figure(good_figure(), tmp_path / "figures" / "paper" / "fig2")
    assert (tmp_path / "figures" / "paper" / "fig2.png").exists()


# ---- from the code review
def test_save_keeps_exact_width_when_rcparams_say_tight(tmp_path):
    with matplotlib.rc_context({"savefig.bbox": "tight"}):
        fig = good_figure()
        pf.save_paper_figure(fig, tmp_path / "fig1")
    with Image.open(tmp_path / "fig1.png") as im:
        assert im.size[0] == round(7.2 * 300)


def test_save_keeps_a_dot_in_the_stem(tmp_path):
    pf.save_paper_figure(good_figure(), tmp_path / "figS2_N_0.5uM")
    assert sorted(p.name for p in tmp_path.iterdir()) == ["figS2_N_0.5uM.png", "figS2_N_0.5uM.svg"]


def test_column_figure_saves_without_naming_the_width(tmp_path):
    pf.save_paper_figure(good_figure(width=pf.COL_W, height=2.5), tmp_path / "col")
    with Image.open(tmp_path / "col.png") as im:
        assert im.size[0] == round(3.5 * 300)


def test_default_width_check_names_both_allowed_widths():
    with pytest.raises(pf.FigureCheckError, match="7.2 or 3.5"):
        pf.check_figure(good_figure(width=6.0))


def test_edge_check_runs_at_print_resolution_and_restores_dpi():
    fig = good_figure()
    before = fig.get_dpi()
    seen = []
    orig = fig.get_tightbbox
    fig.get_tightbbox = lambda *a, **k: (seen.append(fig.get_dpi()), orig(*a, **k))[1]
    pf.check_figure(fig)
    assert seen == [pf.DPI] and fig.get_dpi() == before


def test_save_does_not_double_a_png_or_svg_extension(tmp_path):
    pf.save_paper_figure(good_figure(), tmp_path / "fig1.png")
    assert sorted(p.name for p in tmp_path.iterdir()) == ["fig1.png", "fig1.svg"]
