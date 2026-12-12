"""IAAS 2026 talk: the questions slide, shown before the KG graph slide.

Four plain-language questions about hli;
cards 1-3 are biology, card 4 (green) is about trusting the AI. Same order and numbers as the graph
builds (fig_kg_graph.py: kg_graph_1 .. kg_graph_4). No diagrams here: the
graph slide that follows is the "how".
  questions_1 .. _4    build: cards 1..k shown, the rest as empty outlines (same frame, overlays);
                       questions_4 is the full slide
30 x 14 cm, PNG + SVG.
Run from the repo root:
  uv run python -X utf8 docs/talks/IAAS2026/fig_questions.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

FIGS = Path(__file__).resolve().parent / "figs"
CM = 1 / 2.54
W, H = 30, 14

INK, MUTED, DIM = "#1F2328", "#59636E", "#E3E7EB"
TAG = "#1D5FAE"        # link blue, as in the graph's link names
ACCENT = "#D9711C"     # the graph's lit-walk orange: the number badge ties card k to build k
TINT = "#F3F6FA"

plt.rcParams.update({"font.family": "Calibri", "svg.fonttype": "none", "mathtext.fontset": "custom",
                     "mathtext.it": "Calibri:italic", "mathtext.rm": "Calibri", "mathtext.bf": "Calibri:bold:italic"})

# not drawn; text for the slide title if wanted: "Two decades of studies: 38 $Prochlorococcus$ omics papers, 2006\u20132026"   # KG 0.1.0-alpha.10, list_publications(organism="Prochlorococcus")
TRUST = "#1F8A4C"      # deck Prochlorococcus green = the "done right" pillar: card 4 is about the AI, not the biology

# (tag, question, detail, colour); $...$ only to italicise names
CARDS = [
    ("ACROSS CONDITIONS", "When does $\\mathbf{hli}$ rise?",
     "Only in high light, or also under nitrogen,\niron, CO$_2$ limitation? A stress signal?", TAG),
    ("ACROSS STRAINS", "In all $\\mathbf{Prochlorococcus}$?",
     "Do the $hli$ copies in other strains\nrespond the same way?", TAG),
    ("BACK TO THE DATA", "Beyond what the papers say?",
     "Each paper tells its own story. Can we go\nback to its full data and ask ours?", TAG),
    ("GROUNDED", "Is the answer real?",
     "Every number traced to a published table,\nnot made up by the AI.", TRUST),
]
# 2 x 2 grid under a one-line header, card size in cm
CW, CH, GX, GY = 14.3, 5.9, 0.9, 0.8
X0, Y0 = (W - 2 * CW - GX) / 2, (H - 2 * CH - GY) / 2   # grid centred: no header (the slide title carries it)
POS = [(X0, Y0 + CH + GY), (X0 + CW + GX, Y0 + CH + GY), (X0, Y0), (X0 + CW + GX, Y0)]


def draw_card(ax, i, x, y, s=1.0):
    """Card i (0-based) with its lower-left corner at (x, y) cm, scaled by s; fig_kg_graph.py uses it
    to inset the same card, smaller, on graph build i+1."""
    tag, q, detail, col = CARDS[i]
    w, h = CW * s, CH * s
    card = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={0.4 * s}",
                          fc=TINT if col == TAG else "#F0F8F3", ec=col, lw=1.8, zorder=4)
    ax.add_patch(card)
    bar = ax.add_patch(plt.Rectangle((x, y), 0.35 * s, h, fc=col, ec="none", zorder=4))
    bar.set_clip_path(card)   # thick left edge, as in figKG_questions, kept inside the corners
    cx, cy = x + 1.45 * s, y + h - 1.15 * s              # number badge, matches graph build i+1
    ax.add_patch(plt.Circle((cx, cy), 0.62 * s, fc=ACCENT, ec="none", zorder=5))
    ax.text(cx, cy, str(i + 1), ha="center", va="center", fontsize=20 * s, weight="bold", color="white", zorder=6)
    ax.text(x + 2.4 * s, cy + 0.05 * s, tag, ha="left", va="center", fontsize=15 * s, color=col,
            weight="bold", zorder=6)
    ax.text(x + 0.95 * s, y + h - 2.75 * s, q, ha="left", va="center", fontsize=26 * s, weight="bold",
            color=INK, zorder=6)
    ax.text(x + 0.95 * s, y + h - 3.75 * s, detail, ha="left", va="top", fontsize=18 * s, color=MUTED,
            linespacing=1.35, zorder=6)


def draw(name, shown):
    fig = plt.figure(figsize=(W * CM, H * CM))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    for i, (x, y) in enumerate(POS):
        if i >= shown:   # placeholder outline keeps the grid steady between builds
            ax.add_patch(FancyBboxPatch((x, y), CW, CH, boxstyle="round,pad=0,rounding_size=0.4",
                                        fc="white", ec=DIM, lw=1.5, ls=(0, (4, 3))))
        else:
            draw_card(ax, i, x, y)
    for ext in ("png", "svg"):
        fig.savefig(FIGS / f"{name}.{ext}", dpi=250, facecolor="white")
    print("wrote", FIGS / f"{name}.png")
    plt.close(fig)


if __name__ == "__main__":
    for k in range(1, 5):
        draw(f"questions_{k}", k)
