"""IAAS 2026 talk: the semantic graph behind Spock, as a slide build.

One drawing of the KG's main node types and the named links between them (names follow the live
schema, kg_schema on KG 0.1.0-alpha.10, simplified for a slide), then the same drawing with one
walk lit at a time, each a question across papers, using hli as the example:
  kg_graph_0a_core, _0b_strains, _0_all   the graph built up in 3 steps (core walk; + other strains;
                         + function, organism, metabolite), with KG counts
  kg_graph_1_papers      Publication -> Experiment -> Gene: hli across every study of one strain
  kg_graph_2_strains     Gene -> ortholog group -> Gene in other strains -> their experiments
  kg_graph_3_discusses   what the papers say about a gene vs what their data show
  kg_graph_4_grounded    one real 'changes expression of' link, with its values from the paper's table
Question card k (fig_questions.py) goes with build k: written separately as kg_card_1..4
(transparent, 12.1 x 4.2 cm: a compact card, text >= 16 pt) for the bottom-left corner, which the
builds leave free; INSET=True bakes it in.
All builds share one frame (32 x 14 cm), placed on the slide at full size (no scaling), so the
text keeps its point sizes (>= 14 pt) and the builds overlay exactly.
Numbers come from build_deck.py NUMBERS (KG release info; hli re-run papers).
Run from the repo root:
  uv run python -X utf8 docs/talks/IAAS2026/fig_kg_graph.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fig_questions import CARDS, ACCENT, TAG, TINT   # the questions' wording and colours

FIGS = Path(__file__).resolve().parent / "figs"
CM = 1 / 2.54
W, H = 32, 14   # cm; drawing units are cm (slide 33.87 x 19.05, below the title)
DX = 1.0        # nodes were laid out on a 30 cm frame: shift them to the middle of 32

INK, MUTED, DIM = "#1F2328", "#59636E", "#D5DAE0"
LINK = "#1D5FAE"                       # link names (deck Alteromonas blue)
LIT = "#D9711C"                        # the lit walk (deck signal orange)
FILL = {"study": "#FFFFFF", "gene": "#EEDFD3", "group": "#F1EEE8", "org": "#E5F4EA",
        "func": "#ECEAF7", "mol": "#E2F1F3"}
EDGE = {"study": "#1F2328", "gene": "#8C5A33", "group": "#59636E", "org": "#1F8A4C",
        "func": "#5A4CB0", "mol": "#1A7F8E"}

plt.rcParams.update({"font.family": "Calibri", "svg.fonttype": "none", "mathtext.fontset": "custom",
                     "mathtext.it": "Calibri:italic", "mathtext.rm": "Calibri"})   # $hli$ = italic

# node: (x, y, w, h, kind, title, subtitle in build 0, stacked)
NODES = {
    "pub":   (4.6, 11.4, 6.2, 2.1, "study", "Publication", "60 papers", True),
    "exp":   (4.6, 6.4, 6.2, 2.1, "study", "Experiment", "340 experiments", True),
    "gene":  (14.6, 6.4, 5.6, 2.1, "gene", "Gene", "330,531 genes", True),
    "func":  (14.6, 11.4, 5.6, 2.1, "func", "Function", "GO · KEGG · Pfam", False),
    "org":   (14.6, 1.6, 5.6, 2.1, "org", "Organism", "128 organisms", False),
    "og":    (20.5, 9.6, 4.6, 1.9, "group", "Ortholog group", "", False),
    "gene2": (26.6, 6.4, 5.2, 2.1, "gene", "Gene", "in another strain", True),
    "exp2":  (26.6, 11.4, 5.2, 2.1, "study", "Experiment", "on that strain", True),
    "mol":   (23.4, 1.6, 6.0, 2.1, "mol", "Metabolite", "made, moved, measured", False),
}
NODES = {k: (v[0] + DX,) + v[1:] for k, v in NODES.items()}

# edge: (a, b, label, label position 0-1 along the edge, curvature, label offset (dx, dy))
EDGES = {
    "has_exp":  ("pub", "exp", "has experiment", 0.5, 0.0, (-0.25, 0)),
    "changes":  ("exp", "gene", "changes\nexpression of", 0.5, 0.0, (0, 0.85)),
    "discuss":  ("pub", "gene", "discusses", 0.42, -0.25, (0.2, 0.35)),
    "func":     ("gene", "func", "has function", 0.5, 0.0, (0.25, 0)),
    "belongs":  ("gene", "org", "belongs to", 0.5, 0.0, (0.25, 0)),
    "og1":      ("gene", "og", "in ortholog group", 0.55, 0.0, (0.15, -0.55)),
    "og2":      ("gene2", "og", "", 0.5, 0.0, (0, 0)),
    "changes2": ("exp2", "gene2", "changes\nexpression of", 0.5, 0.0, (-0.25, 0)),
    "mol":      ("gene", "mol", "catalyzes · transports", 0.45, 0.0, (0.35, 0.4)),
}

BUILDS = {
    # the intro slide builds the graph up in the order the questions use it; build c = the whole graph
    "kg_graph_0a_core": dict(lit_nodes=None, lit_edges=None, sub={}, show={"pub", "exp", "gene"}),
    "kg_graph_0b_strains": dict(lit_nodes=None, lit_edges=None, sub={},
                                show={"pub", "exp", "gene", "og", "gene2", "exp2"}),
    "kg_graph_0_all": dict(lit_nodes=None, lit_edges=None, sub={}),
    "kg_graph_1_papers": dict(card=1,
        lit_nodes={"pub", "exp", "gene"}, lit_edges={"has_exp", "changes"},
        sub={"pub": "10 papers", "exp": "27 comparisons", "gene": "23 $hli$ genes · this strain"}),
    "kg_graph_2_strains": dict(card=2,
        lit_nodes={"gene", "og", "gene2", "exp2"}, lit_edges={"og1", "og2", "changes2"},
        sub={"gene": "$hli$ · this strain", "og": "$hli$ groups", "gene2": "$hli$ · 6 other strains",
             "exp2": "on those strains"}),
    "kg_graph_3_discusses": dict(card=3,
        lit_nodes={"pub", "exp", "gene"}, lit_edges={"discuss", "has_exp", "changes"},
        sub={"pub": "what the paper says", "exp": "what its data show", "gene": "$hli$"}),
    # one real link: the axenic N-starvation volcano's PMM0689 (differential_expression_by_gene,
    # KG 0.1.0-alpha.10): log2fc 7.72, padj 6.1e-27, rank 2; the table has 1,849 genes
    "kg_graph_4_grounded": dict(card=4,
        lit_nodes={"pub", "exp", "gene"}, lit_edges={"has_exp", "changes"},
        sub={"pub": "Weissberg et al. 2025", "exp": "nitrogen starvation", "gene": "one $hli$ copy"},
        note=("changes", "log$_2$ FC 7.7 · adjusted p 6×10$^{-27}$\nrank 2 of 1,849 genes\nfrom the paper's own table")),
}


def center(n):
    x, y, w, h, *_ = NODES[n]
    return x, y


def border_point(n, toward):
    """Point where the line from node n's centre toward `toward` leaves its box."""
    x, y, w, h, *_ = NODES[n]
    dx, dy = toward[0] - x, toward[1] - y
    sx = (w / 2 + 0.12) / abs(dx) if dx else float("inf")
    sy = (h / 2 + 0.12) / abs(dy) if dy else float("inf")
    s = min(sx, sy)
    return x + dx * s, y + dy * s


INSET = False    # True draws card k into build k; False leaves its corner empty and writes the
                 # cards as separate transparent figures (kg_card_1..4) to animate in PowerPoint
CARD_XY = (0.2, 0.2)   # bottom-left corner kept free for the card (cm)
CCW, CCH = 11.8, 3.9   # compact card size (cm): it must stay readable at the back of the room
# compact cards: no tag line, the detail rewrapped for the narrower card
DETAIL = [
    "Only in high light, or also under\nnitrogen, iron or CO$_2$ limitation?",
    "Do the $hli$ copies in other strains\nrespond the same way?",
    "Each paper tells its own story. Can we\ngo back to its full data and ask ours?",
    "Every number traced to a published\ntable, not made up by the AI.",
]


def draw_card(ax, i, x, y):
    """Compact question card i (0-based), lower-left corner at (x, y) cm; returns its text artists."""
    _, q, _, col = CARDS[i]
    card = FancyBboxPatch((x, y), CCW, CCH, boxstyle="round,pad=0,rounding_size=0.35",
                          fc=TINT if col == TAG else "#F0F8F3", ec=col, lw=1.8, zorder=4)
    ax.add_patch(card)
    bar = ax.add_patch(plt.Rectangle((x, y), 0.3, CCH, fc=col, ec="none", zorder=4))
    bar.set_clip_path(card)
    cx, cy = x + 1.05, y + CCH - 0.9
    ax.add_patch(plt.Circle((cx, cy), 0.5, fc=ACCENT, ec="none", zorder=5))
    arts = [ax.text(cx, cy, str(i + 1), ha="center", va="center", fontsize=18, weight="bold",
                    color="white", zorder=6),
            ax.text(x + 1.8, cy, q, ha="left", va="center", fontsize=22, weight="bold", color=INK,
                    zorder=6),
            ax.text(x + 0.7, cy - 0.8, DETAIL[i], ha="left", va="top", fontsize=16, color=MUTED,
                    linespacing=1.25, zorder=6)]
    return card, arts


def check_card(fig, card, arts):
    """Every text line of the card stays inside it."""
    r = fig.canvas.get_renderer()
    box = card.get_window_extent(r)
    for a in arts:
        e = a.get_window_extent(r)
        assert box.x0 < e.x0 and e.x1 < box.x1 - 4 and box.y0 + 4 < e.y0 and e.y1 < box.y1, a.get_text()


UNDER_NOTE = {"belongs", "mol"}   # dim link names the callout covers: not drawn on that build


def draw(name, lit_nodes, lit_edges, sub, note=None, card=None, show=None):
    """show: nodes drawn at all (None = every node); an edge is drawn when both its ends are."""
    shown = set(NODES) if show is None else show
    fig = plt.figure(figsize=(W * CM, H * CM))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")

    def on(kind, key):
        s = lit_nodes if kind == "n" else lit_edges
        return s is None or key in s

    for key, (a, b, label, t, rad, (ldx, ldy)) in EDGES.items():
        if not {a, b} <= shown:
            continue
        lit = on("e", key)
        hi = lit and lit_edges is not None
        col = LIT if hi else (MUTED if lit else DIM)
        p0, p1 = border_point(a, center(b)), border_point(b, center(a))
        ax.add_patch(FancyArrowPatch(p0, p1, connectionstyle=f"arc3,rad={rad}", arrowstyle="-|>",
                                     mutation_scale=16, lw=3.2 if hi else 1.8, color=col, zorder=1))
        if label and not (note and key in UNDER_NOTE):
            lx, ly = p0[0] + (p1[0] - p0[0]) * t + ldx, p0[1] + (p1[1] - p0[1]) * t + ldy
            ha = "left" if ldx > 0 else ("right" if ldx < 0 else "center")
            ax.text(lx, ly, label, ha=ha, va="center", fontsize=14, style="italic",
                    color=(LIT if hi else LINK) if lit else DIM, zorder=3,
                    bbox=dict(fc="white", ec="none", pad=1.5))

    for key, (x, y, w, h, kind, title, sub0, stacked) in NODES.items():
        if key not in shown:
            continue
        lit = on("n", key)
        hi = lit and lit_nodes is not None
        ec = (LIT if hi else EDGE[kind]) if lit else DIM
        fc = FILL[kind] if lit else "#FAFBFC"
        tc, sc = (INK, MUTED) if lit else (DIM, DIM)
        if stacked:   # cards behind: there are many of these
            for k in (2, 1):
                ax.add_patch(FancyBboxPatch((x - w / 2 + 0.18 * k, y - h / 2 + 0.18 * k), w, h,
                                            boxstyle="round,pad=0,rounding_size=0.35", fc=fc, ec=ec,
                                            lw=1.4, zorder=2))
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.35",
                                    fc=fc, ec=ec, lw=3.0 if hi else 1.8, zorder=2))
        s = sub.get(key, sub0)
        ax.text(x, y + (0.32 if s else 0), title, ha="center", va="center", fontsize=19,
                weight="bold", color=tc, zorder=3)
        if s:
            # italics come from $...$ in the subtitle itself
            ax.text(x, y - 0.45, s, ha="center", va="center", fontsize=15,
                    color=LIT if hi and key in sub else sc, zorder=3)

    if note:   # callout bottom-left, with a leader to the middle of its edge
        a, b = EDGES[note[0]][:2]
        ex = (border_point(a, center(b))[0] + border_point(b, center(a))[0]) / 2
        ey = center(a)[1]
        nx, ny = center("gene")[0] + 0.9, ey - 2.5   # over the dim Gene links, clear of the card
        ax.plot([nx - 3.3, ex], [ny + 0.9, ey - 0.15], color=LIT, lw=1.2, ls=(0, (3, 2)), zorder=1)
        ax.text(nx, ny, note[1], ha="center", va="center", fontsize=14, color=INK,
                linespacing=1.3, zorder=3,
                bbox=dict(boxstyle="round,pad=0.4", fc="#FDF1E6", ec=LIT, lw=1.2))

    if INSET and card is not None:
        check_card(fig, *draw_card(ax, card - 1, *CARD_XY))

    for ext in ("png", "svg"):
        fig.savefig(FIGS / f"{name}.{ext}", dpi=250, facecolor="white")
    print("wrote", FIGS / f"{name}.png")
    plt.close(fig)


for name, b in BUILDS.items():
    draw(name, **b)

# the cards alone, transparent, at the size they take on the graph slide
for k in range(1, 5):
    fig = plt.figure(figsize=((CCW + 0.3) * CM, (CCH + 0.3) * CM))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, CCW + 0.3); ax.set_ylim(0, CCH + 0.3); ax.axis("off")
    check_card(fig, *draw_card(ax, k - 1, 0.15, 0.15))
    for ext in ("png", "svg"):
        fig.savefig(FIGS / f"kg_card_{k}.{ext}", dpi=250, transparent=True)
    print("wrote", FIGS / f"kg_card_{k}.png")
    plt.close(fig)
