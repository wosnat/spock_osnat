"""Paper-figure frame: fixed print width, a minimum font size, nothing cut off, PNG + SVG.

For the paper figure set (figures-and-reports.md — "Paper figures"), not the
exploration figures. Layout is in inches at print size, so what you draw is what
prints: build the figure at its final width and never let the saver crop it.

Import from an analysis script (scripts run from the repo root):

    import sys
    from pathlib import Path
    ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
    sys.path.insert(0, str(ROOT / "scripts"))
    from paper_fig import PAGE_W, figure, axes_at, panel_letter, clean_spines, save_paper_figure

    fig = figure(3.2)                              # 7.2 in wide, 3.2 in tall
    ax = axes_at(fig, 0.6, 0.5, 3.0, 2.4)          # left, bottom, width, height in inches
    panel_letter(fig, 0.05, 0.05, "a")             # x, y from the top-left corner, inches
    ...
    save_paper_figure(fig, FIG / "paper" / "fig1")  # checks, then writes fig1.png + fig1.svg
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import matplotlib.text

PAGE_W = 7.2  # full page width, inches
COL_W = 3.5   # one column, inches
MIN_PT = 8    # smallest text at print size
DPI = 300
LETTER_PT = 11


class FigureCheckError(ValueError):
    """The figure would not read in print: wrong width, text too small, or text cut off."""


def figure(height: float, width: float = PAGE_W) -> matplotlib.figure.Figure:
    """A figure at its final print size, in inches."""
    return plt.figure(figsize=(width, height))


def axes_at(fig, left: float, bottom: float, width: float, height: float):
    """Axes placed in inches from the figure's bottom-left corner."""
    w, h = fig.get_size_inches()
    return fig.add_axes([left / w, bottom / h, width / w, height / h])


def panel_letter(fig, x: float, y: float, letter: str):
    """A bold panel letter at (x, y) inches from the figure's top-left corner."""
    w, h = fig.get_size_inches()
    return fig.text(x / w, 1 - y / h, letter, fontsize=LETTER_PT, fontweight="bold", va="top", ha="left")


def clean_spines(ax, keep=("left", "bottom")) -> None:
    """Hide the axes frame except the sides in `keep`."""
    for side, spine in ax.spines.items():
        spine.set_visible(side in keep)


def _visible_texts(fig):
    return [t for t in fig.findobj(matplotlib.text.Text) if t.get_visible() and t.get_text().strip()]


def check_figure(fig, width: float | None = None, min_pt: float = MIN_PT) -> None:
    """Raise FigureCheckError if the figure will not read in print.

    width=None accepts either print width (PAGE_W or COL_W); pass one to require it.
    Checked at print resolution (DPI), where text extents differ slightly from screen.
    """
    allowed = (PAGE_W, COL_W) if width is None else (width,)
    w, _ = fig.get_size_inches()
    if not any(abs(w - a) < 0.01 for a in allowed):
        raise FigureCheckError(f"figure width {w:.2f} in, expected {' or '.join(str(a) for a in allowed)}")
    screen_dpi = fig.get_dpi()
    fig.set_dpi(DPI)
    try:
        _check_text(fig, min_pt)
    finally:
        fig.set_dpi(screen_dpi)


def _check_text(fig, min_pt: float) -> None:
    fig.canvas.draw()  # tick labels exist only after a draw
    texts = _visible_texts(fig)
    small = [t.get_text() for t in texts if t.get_fontsize() < min_pt]
    if small:
        raise FigureCheckError(f"text below {min_pt} pt: {small[:5]}")
    # Everything drawn (tick labels, legends, titles, figure text) must fit on the
    # page. The tight bbox counts only drawn artists: matplotlib keeps tick labels
    # beyond the axis limits as visible Text objects that it never draws.
    w, h = fig.get_size_inches()
    drawn = fig.get_tightbbox(fig.canvas.get_renderer())
    tol = 1 / DPI
    over = {side: round(v, 2) for side, v in (("left", -drawn.x0), ("bottom", -drawn.y0),
                                               ("right", drawn.x1 - w), ("top", drawn.y1 - h)) if v > tol}
    if over:
        raise FigureCheckError(f"content outside the figure (cut off in print), inches past each edge: {over}")


def save_paper_figure(fig, stem, width: float | None = None, min_pt: float = MIN_PT) -> None:
    """Check the figure, then write <stem>.png (300 dpi) and <stem>.svg at its exact size, and close it.

    Never cropped: bbox_inches="tight" (even set globally in rcParams) would change
    the printed width and so the text size. A dot in the stem is kept ("fig_0.5uM").
    The SVG is byte-reproducible (fixed id salt, no date), so a rerun with the
    same data leaves git clean.
    """
    check_figure(fig, width=width, min_pt=min_pt)
    stem = Path(stem)
    if stem.suffix.lower() in {".png", ".svg"}:  # 'fig1.png' -> fig1.png + fig1.svg
        stem = stem.with_suffix("")
    stem.parent.mkdir(parents=True, exist_ok=True)
    rc = {"svg.hashsalt": "spock-paper-figure", "savefig.bbox": "standard", "savefig.pad_inches": 0}
    with matplotlib.rc_context(rc):
        fig.savefig(stem.parent / f"{stem.name}.png", dpi=DPI)
        fig.savefig(stem.parent / f"{stem.name}.svg", metadata={"Date": None})
    plt.close(fig)
