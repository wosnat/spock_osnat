"""Evaluation figures. figE1: the Task C exploration (both directions, core vs accessory, copy number, MED4).
figE2: the earlier MED4 conclusions against this study (from evaluation/data/med4_verdicts.csv).

All values from evaluation/data/explore_*.csv (written by 03_explore_both_directions.py).
Colours: orange #eb6834 = up, blue #2a78d6 = down; the lighter tint of each marks gene-experiment pairs that
were both up and down (mixed), which count toward both shares; grey = reference.
Run from repo root:
  uv run python -X utf8 analyses/2026-12-04-hli_non_med4/evaluation/scripts/04_figures.py
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

REPO = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(REPO / "scripts"))
from paper_fig import figure, axes_at, panel_letter, clean_spines, save_paper_figure  # noqa: E402

ROOT = Path("analyses/2026-12-04-hli_non_med4")
DATA = ROOT / "evaluation" / "data"
FIG = ROOT / "evaluation" / "figures"

UP, DOWN = "#eb6834", "#2a78d6"
UP_L, DOWN_L = "#f5b89f", "#9fc2ee"  # lighter tints: mixed (both up and down) pairs
GREY, INK, INK2, GRID = "#9a9a9a", "#222222", "#555555", "#e3e3e3"
plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.edgecolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.labelcolor": INK})

c1 = pd.read_csv(DATA / "explore_c1_summary.csv", encoding="utf-8")
c2 = pd.read_csv(DATA / "explore_c2_hli_vs_genome.csv", encoding="utf-8")
c3 = pd.read_csv(DATA / "explore_c3_core_accessory.csv", encoding="utf-8")
c4 = pd.read_csv(DATA / "explore_c4_copy_number.csv", encoding="utf-8")
PRO = "$Prochlorococcus$"


def counts_from(r):
    """(up_only, mixed, down_only, n) as shares of n."""
    n = r["n"]
    return r["up_only"] / n, r["mixed"] / n, r["down_only"] / n, int(n)


def diverging(ax, rows, xmax, bar_h=0.62):
    """rows: list of (label, up_only_share, mixed_share, down_only_share, n) top to bottom; None = spacer."""
    y = 0
    ticks, labels = [], []
    for row in rows:
        if row is None:
            y -= 0.5
            continue
        lab, u, m, d, n = row
        # up: solid up-only from 0, then the mixed tint; down mirrors to the left
        ax.barh(y, u, height=bar_h, color=UP, linewidth=0)
        ax.barh(y, m, left=u, height=bar_h, color=UP_L, linewidth=0)
        ax.barh(y, -d, height=bar_h, color=DOWN, linewidth=0)
        ax.barh(y, -m, left=-d, height=bar_h, color=DOWN_L, linewidth=0)
        ax.text(xmax * 1.02, y, f"n = {n}", va="center", ha="left", fontsize=8, color=INK2)
        ticks.append(y)
        labels.append(lab)
        y -= 1
    ax.set_yticks(ticks, labels)
    ax.tick_params(axis="y", length=0)
    ax.axvline(0, color=INK2, lw=0.8)
    ax.set_xlim(-xmax, xmax)
    ax.set_ylim(y + 0.4, 0.6)
    ax.xaxis.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    tk = [t for t in (-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1) if abs(t) <= xmax + 1e-9]
    ax.set_xticks(tk, [f"{abs(t):.0%}" for t in tk])
    clean_spines(ax, keep=("bottom",))


H = 9.0
fig = figure(H)


def AX(left, top, w, h):
    """Axes placed by their top edge, in inches from the top of the figure."""
    return axes_at(fig, left, H - top - h, w, h)


def TXT(x, top, s, **kw):
    return fig.text(x / 7.2, 1 - top / H, s, va="top", **kw)


# ---------------------------------------------------------------- (a) both directions, strains other than MED4
ax = AX(1.45, 0.6, 2.2, 2.3)
rows = []
for variant, gscope in [("all stress experiments", "pooled"), ("without NATL2A darkness", "pooled without NATL2A darkness")]:
    sub = c1[(c1.family == "target") & (c1.variant == variant)].set_index("breadth")
    g = c2[(c2.scope == gscope) & (c2.set == "genome (non-hli)")].iloc[0]
    rows.append((f"{PRO}-\nspecific hli", *counts_from(sub.loc["Pro-specific"])))
    rows.append(("conserved hli", *counts_from(sub.loc["conserved"])))
    rows.append(("all other genes", *counts_from(g)))
    rows.append(None)
rows = rows[:-1]
diverging(ax, rows, 0.5)
ax.set_xlabel("share of gene–experiment pairs that fell (left) or rose (right)")
ax.text(-0.5, 0.95, "All stress experiments", fontsize=8, fontweight="bold", color=INK, va="bottom", transform=ax.transData)
ax.text(-0.5, -2.85, "Without NATL2A extended darkness", fontsize=8, fontweight="bold", color=INK, va="bottom", bbox=dict(fc="white", ec="none", pad=1), transform=ax.transData)
panel_letter(fig, 0.05, 0.1, "a")
TXT(0.3, 0.13, "Strains other than MED4, under stress", fontsize=9, color=INK)

# ---------------------------------------------------------------- (d) MED4 reference
axd = AX(5.8, 0.7, 0.7, 0.9)
sub = c1[(c1.family == "MED4") & (c1.variant == "all stress experiments")].set_index("breadth")
diverging(axd, [(f"{PRO}-\nspecific hli", *counts_from(sub.loc["Pro-specific"])),
                ("conserved hli", *counts_from(sub.loc["conserved"]))], 0.5)
axd.set_xticks([-0.5, 0, 0.5], ["50%", "0", "50%"])
panel_letter(fig, 4.4, 0.1, "d")
TXT(4.65, 0.13, "MED4 (reference), under stress", fontsize=9, color=INK)
TXT(4.65, 1.95, "No MED4 value for all other genes:\nthe genome table covers the\nother strains only.",
         fontsize=8, color=INK2)

# legend for (a), (c), (d)
handles = [Patch(color=UP, label="rose"), Patch(color=UP_L, label="rose and fell\n(counted in both)"),
           Patch(color=DOWN, label="fell")]
fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(4.65 / 7.2, 1 - 2.6 / H), frameon=False,
           fontsize=8, handlelength=1.2, borderaxespad=0)

# ---------------------------------------------------------------- (b) core vs accessory within strain
axb = AX(1.5, 4.65, 1.6, 3.25)
strains = ["AS9601", "MIT9312", "MIT9313", "NATL1A", "NATL2A"]
t = c3[c3.family == "target"]
row_names = strains + ["pooled, each strain\nweighs the same", "pooled, all pairs"]
row_keys = strains + ["equal strain weight (5 strains with n>0)", "pooled (all cells)"]
groups = [("Pro core", dict(marker="o", color=UP, mfc=UP, ms=6.5), -0.22),
          ("Pro accessory", dict(marker="o", color=UP, mfc="white", mew=1.4, ms=6.5), 0.0),
          ("conserved", dict(marker="D", color=GREY, mfc=GREY, ms=5), 0.22)]
for i, (nm, key) in enumerate(zip(row_names, row_keys)):
    y = -i if i < 5 else -i - 0.5
    ns = []
    for g, style, dy in groups:
        r = t[(t.strain == key) & (t.group == g)]
        if len(r) and r.n.iloc[0] > 0:
            axb.plot([r.up_share.iloc[0]], [y + dy], ls="none", **style)
            ns.append(str(int(r.n.iloc[0])))
        else:
            ns.append("–")
    axb.text(1.04, y, " / ".join(ns), va="center", ha="left", fontsize=8, color=INK2)
yt = [-i if i < 5 else -i - 0.5 for i in range(len(row_names))]
axb.set_yticks(yt, row_names)
axb.tick_params(axis="y", length=0)
axb.axhline(-5.0, color=GRID, lw=0.8)
axb.set_xlim(-0.03, 1.0)
axb.set_ylim(min(yt) - 0.6, 0.6)
axb.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0", "25%", "50%", "75%", "100%"])
axb.xaxis.grid(True, color=GRID, lw=0.6)
axb.set_axisbelow(True)
clean_spines(axb, keep=("bottom",))
axb.set_xlabel("share of gene–experiment pairs\nthat rose under stress")
axb.text(1.04, 0.75, "n (core / accessory /\nconserved)", fontsize=8, color=INK2, va="bottom", ha="left")
leg = [Line2D([], [], ls="none", marker="o", color=UP, mfc=UP, ms=6.5, label=f"{PRO} core"),
       Line2D([], [], ls="none", marker="o", color=UP, mfc="white", mew=1.4, ms=6.5, label=f"{PRO} accessory"),
       Line2D([], [], ls="none", marker="D", color=GREY, mfc=GREY, ms=5, label="conserved")]
fig.legend(handles=leg, loc="lower left", bbox_to_anchor=(0.3 / 7.2, 0.05 / H), frameon=False, fontsize=8, ncol=3,
           handletextpad=0.3, borderaxespad=0, columnspacing=0.8)
panel_letter(fig, 0.05, 3.6, "b")
TXT(0.3, 3.63, "Core vs accessory, strain by strain", fontsize=9, color=INK)

# ---------------------------------------------------------------- (c) copy number, Prochlorococcus-specific
axc = AX(5.3, 4.65, 1.1, 3.25)
t4 = c4[c4.family == "target"]
rows = []
for key, lab in [("pooled (all cells)", "pooled"), ("AS9601", "AS9601"), ("MIT9312", "MIT9312"),
                 ("NATL1A", "NATL1A"), ("NATL2A", "NATL2A")]:
    for cc, short in [("single-copy", "single"), ("multi-copy", "multi")]:
        r = t4[(t4.strain == key) & (t4.group == cc)].iloc[0]
        if r.n > 0:
            rows.append((f"{lab}, {short}-copy", *counts_from(r)))
    rows.append(None)
rows = rows[:-1]
diverging(axc, rows, 1.0)
axc.set_xticks([-1, 0, 1], ["100%", "0", "100%"])
axc.set_xticks([-0.5, 0.5], minor=True)
axc.xaxis.grid(True, which="minor", color=GRID, lw=0.6)
axc.set_xlabel("fell (left) or rose (right)")
panel_letter(fig, 3.65, 3.6, "c")
TXT(3.9, 3.63, f"Copy number, {PRO}-specific hli", fontsize=9, color=INK)
TXT(3.9, 3.9, "MIT9313 has no multi-copy genes\n(15 single-copy pairs, not shown)", fontsize=8, color=INK2)

save_paper_figure(fig, FIG / "figE1")
print("wrote", FIG / "figE1.png", FIG / "figE1.svg")

# ================================================================ figE2: the earlier MED4 conclusions
# Rows: med4_verdicts.csv rows with show_in_figure == True, in file order, grouped into sections.
# Verdict chips: dataviz reference categorical hues that are not orange or blue (green, violet, magenta),
# validated with dataviz scripts/validate_palette.js --pairs all (all checks pass; magenta < 3:1 contrast,
# relieved by the visible word); "can't tell" is a neutral grey (#5e5e5e; CVD and normal-vision separation pass,
# chroma floor fails by design).
import textwrap  # noqa: E402

from matplotlib.patches import FancyBboxPatch  # noqa: E402

VERDICT_COL = {"strengthened": ("#008a17", "white"), "extended": ("#6a4ce2", "white"),
               "weakened": ("#ee7fac", INK), "can't tell": ("#5e5e5e", "white")}
SECTIONS = [("breadth and stress specificity", ["E06", "E27", "E13"]),
            ("single conditions", ["E09", "E20", "E08", "E12", "E07"]),
            ("light and growth", ["E26", "E23", "E22"]),
            ("which genes respond", ["E14", "E15", "E16", "E17"])]

ver = pd.read_csv(DATA / "med4_verdicts.csv", encoding="utf-8")
show = ver[ver.show_in_figure.astype(str).str.lower() == "true"].reset_index(drop=True)
order = [c for _, ids in SECTIONS for c in ids]
assert list(show.claim_id) == order, (list(show.claim_id), order)
assert set(show.verdict) <= set(VERDICT_COL), set(show.verdict)
show = show.set_index("claim_id")

# column x positions (inches from the left) and wrap widths (characters)
X_CLAIM, X_MED4, X_NON, X_VER, X_IND = 0.1, 2.2, 3.4, 4.7, 5.75
W_CLAIM, W_IND = 30, 21
ROW_H, SEC_H, HEAD_H = 0.36, 0.3, 0.45
n_rows = len(show)
H2 = HEAD_H + n_rows * ROW_H + len(SECTIONS) * SEC_H + 0.12
fig2 = figure(H2)


def T(x, y, s, **kw):
    """Text at (x, y) inches, y from the top."""
    kw.setdefault("fontsize", 8)
    kw.setdefault("va", "center")
    return fig2.text(x / 7.2, 1 - y / H2, s, **kw)


def hline(y, color=GRID, lw=0.6):
    fig2.add_artist(Line2D([0.1 / 7.2, 7.1 / 7.2], [1 - y / H2] * 2, color=color, lw=lw))


y = 0.22
for x, lab in [(X_CLAIM, "earlier MED4 conclusion"), (X_MED4, "MED4 (earlier)"),
               (X_NON, "other strains\n(this study)"), (X_VER, "verdict"), (X_IND, "independence")]:
    T(x, y, lab, fontweight="bold", color=INK)
y = HEAD_H
hline(y, color=INK2, lw=0.8)
for sec, ids in SECTIONS:
    T(X_CLAIM, y + SEC_H * 0.55, sec, color=INK2, fontstyle="italic")
    y += SEC_H
    for cid in ids:
        r = show.loc[cid]
        yc = y + ROW_H / 2
        claim = "\n".join(textwrap.wrap(r.short_claim, W_CLAIM)).replace("Prochlorococcus", "$Prochlorococcus$")
        T(X_CLAIM + 0.12, yc, claim, color=INK)
        T(X_MED4, yc, r.med4_short, color=INK)
        T(X_NON, yc, r.non_med4_short, color=INK)
        fc, tc = VERDICT_COL[r.verdict]
        chip_w, chip_h = 0.95, 0.2
        fig2.add_artist(FancyBboxPatch(((X_VER) / 7.2, (1 - (yc + chip_h / 2) / H2)), chip_w / 7.2, chip_h / H2,
                                       boxstyle="round,pad=0,rounding_size=0.012", transform=fig2.transFigure,
                                       fc=fc, ec="none", mutation_aspect=7.2 / H2))
        T(X_VER + chip_w / 2, yc, r.verdict, color=tc, ha="center", fontweight="bold")
        T(X_IND, yc, "\n".join(textwrap.wrap(r.independence_short, W_IND)), color=INK2)
        y += ROW_H
    hline(y)

save_paper_figure(fig2, FIG / "figE2")
print("wrote", FIG / "figE2.png", FIG / "figE2.svg")
