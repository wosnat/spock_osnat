"""IAAS 2026 talk: the semantic graph behind Spock, as a slide build.

One drawing of the KG's main node types and the named links between them (names follow the live
schema, kg_schema on KG 0.1.0-alpha.10, simplified for a slide), then the same drawing with one
walk lit at a time, each a question across papers, using hli as the example:
  kg_graph_0_all         the graph, with KG counts
  kg_graph_1_papers      Publication -> Experiment -> Gene: hli across every study of one strain
  kg_graph_2_strains     Gene -> ortholog group -> Gene in other strains -> their experiments
  kg_graph_3_discusses   what the papers say about a gene vs what their data show
  kg_graph_4_grounded    one real 'changes expression of' link, with its values from the paper's table
Question card k (fig_questions.py) goes with build k: written separately as kg_card_1..4
(transparent, 8.9 x 3.7 cm) for the bottom-left corner, which the builds leave free; INSET=True bakes it in.
All builds share one frame (30 x 14 cm), so they overlay exactly on the slide.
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
from fig_questions import CH as Q_CH, draw_card   # the questions slide's cards, inset per build

FIGS = Path(__file__).resolve().parent / "figs"
CM = 1 / 2.54
W, H = 30, 14   # cm; drawing units are cm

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


Q_SCALE = 0.62   # question card size on the graph slide: 8.9 x 3.7 cm
INSET = False    # True draws card k into build k; False leaves its corner empty and writes the
                 # cards as separate transparent figures (kg_card_1..4) to animate in PowerPoint
CARD_XY = (0.3, 0.3)   # bottom-left corner kept free for the card (cm)


def draw(name, lit_nodes, lit_edges, sub, note=None, card=None):
    fig = plt.figure(figsize=(W * CM, H * CM))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")

    def on(kind, key):
        s = lit_nodes if kind == "n" else lit_edges
        return s is None or key in s

    for key, (a, b, label, t, rad, (ldx, ldy)) in EDGES.items():
        lit = on("e", key)
        hi = lit and lit_edges is not None
        col = LIT if hi else (MUTED if lit else DIM)
        p0, p1 = border_point(a, center(b)), border_point(b, center(a))
        ax.add_patch(FancyArrowPatch(p0, p1, connectionstyle=f"arc3,rad={rad}", arrowstyle="-|>",
                                     mutation_scale=16, lw=3.2 if hi else 1.8, color=col, zorder=1))
        if label:
            lx, ly = p0[0] + (p1[0] - p0[0]) * t + ldx, p0[1] + (p1[1] - p0[1]) * t + ldy
            ha = "left" if ldx > 0 else ("right" if ldx < 0 else "center")
            ax.text(lx, ly, label, ha=ha, va="center", fontsize=14, style="italic",
                    color=(LIT if hi else LINK) if lit else DIM, zorder=3,
                    bbox=dict(fc="white", ec="none", pad=1.5))

    for key, (x, y, w, h, kind, title, sub0, stacked) in NODES.items():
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
        nx, ny = 12.6, ey - 2.45   # under the Gene box, clear of the card corner
        ax.plot([nx - 1.6, ex], [ny + 0.9, ey - 0.15], color=LIT, lw=1.2, ls=(0, (3, 2)), zorder=1)
        ax.text(nx, ny, note[1], ha="center", va="center", fontsize=13, color=INK,
                linespacing=1.3, zorder=3,
                bbox=dict(boxstyle="round,pad=0.4", fc="#FDF1E6", ec=LIT, lw=1.2))

    if INSET and card is not None:
        draw_card(ax, card - 1, *CARD_XY, s=Q_SCALE)

    for ext in ("png", "svg"):
        fig.savefig(FIGS / f"{name}.{ext}", dpi=250, facecolor="white")
    print("wrote", FIGS / f"{name}.png")
    plt.close(fig)


for name, b in BUILDS.items():
    draw(name, **b)

# the cards alone, transparent, at the size they take on the graph slide
cw, ch = 14.3 * Q_SCALE, Q_CH * Q_SCALE
for k in range(1, 5):
    fig = plt.figure(figsize=((cw + 0.3) * CM, (ch + 0.3) * CM))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, cw + 0.3); ax.set_ylim(0, ch + 0.3); ax.axis("off")
    draw_card(ax, k - 1, 0.15, 0.15, s=Q_SCALE)
    for ext in ("png", "svg"):
        fig.savefig(FIGS / f"kg_card_{k}.{ext}", dpi=250, transparent=True)
    print("wrote", FIGS / f"kg_card_{k}.png")
    plt.close(fig)
