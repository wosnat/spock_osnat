"""Evaluation figures. figE1: the Task C exploration (both directions, core vs accessory, copy number, MED4).
figE2: the earlier MED4 conclusions against this study (from evaluation/data/med4_verdicts.csv).

All values from evaluation/data/explore_*.csv (written by 03_explore_both_directions.py).
Colours: orange #eb6834 = up, blue #2a78d6 = down; the lighter tint of each marks gene-experiment pairs that
were both up and down (mixed), which count toward both shares; grey = reference.
Run from repo root:
  uv run python -X utf8 analyses/2026-12-10-hli_non_med4_rerun/evaluation/scripts/04_figures.py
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

ROOT = Path("analyses/2026-12-10-hli_non_med4_rerun")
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


H = 9.3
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
# "all other genes" for MED4: evaluation/data/med4_genome_baseline.csv (09_genome_unit_cells_med4.py), all MED4
# stress units, as the hli rows (which include MED4 constant darkness)
axd = AX(5.8, 0.7, 0.7, 1.3)
sub = c1[(c1.family == "MED4") & (c1.variant == "all stress experiments")].set_index("breadth")
mg = pd.read_csv(DATA / "med4_genome_baseline.csv", encoding="utf-8").set_index("scope").loc["all stress units"]
mg = {"n": mg.n_cells, "up_only": mg.n_up, "mixed": mg.n_mixed, "down_only": mg.n_down}
diverging(axd, [(f"{PRO}-\nspecific hli", *counts_from(sub.loc["Pro-specific"])),
                ("conserved hli", *counts_from(sub.loc["conserved"])),
                ("all other genes", *counts_from(mg))], 0.5)
axd.set_xticks([-0.5, 0, 0.5], ["50%", "0", "50%"])
panel_letter(fig, 4.4, 0.1, "d")
TXT(4.65, 0.13, "MED4 (reference), under stress", fontsize=9, color=INK)

# legend for (a), (c), (d)
handles = [Patch(color=UP, label="rose"), Patch(color=UP_L, label="rose and fell\n(counted in both)"),
           Patch(color=DOWN, label="fell")]
fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(4.65 / 7.2, 1 - 2.6 / H), frameon=False,
           fontsize=8, handlelength=1.2, borderaxespad=0)

# ---------------------------------------------------------------- (b), (c): without NATL2A darkness
# Source: evaluation/data/wd_per_strain.csv (08_per_strain_without_darkness.py): per strain and class, pairs that rose
# (up or mixed) and measured pairs n, in the testable target stress experiments minus NATL2A darkness; genes in a
# Cyanorak group. Rises only: without darkness falls are rare (see the note under panel c, from wd_fig3c_rows.csv).
wps = pd.read_csv(DATA / "wd_per_strain.csv", encoding="utf-8")
f3w = pd.read_csv(DATA / "wd_fig3c_rows.csv", encoding="utf-8")
f3w = f3w[f3w.variant == "without darkness"].set_index("row")
STRAINS_B = ["AS9601", "MIT0604", "MIT9312", "MIT9313", "NATL1A", "NATL2A"]  # MIT0604 added on the KG alpha.10 rerun (its DNA-damage unit is now a testable stress unit)
ROW_LAB = {s: s for s in STRAINS_B}
ROW_LAB["NATL2A"] = "NATL2A\n(plastic only)"


def dot_panel(ax, split, groups, n_head):
    """groups: list of (cls in wd_per_strain, marker style, y offset). Rows: strains, then two pooled rows."""
    w = wps[wps.split == split]
    rows = [(ROW_LAB[s], w[w.strain == s]) for s in STRAINS_B]
    yt, names = [], []
    for i, (nm, d) in enumerate(rows + [("pooled, each strain\nweighs the same", None), ("pooled, all pairs", None)]):
        y = -i if i < len(rows) else -i - 0.5
        yt.append(y)
        names.append(nm)
        ns = []
        for cls, style, dy in groups:
            if d is not None:
                r = d[d.cls == cls]
                share, n = (r.rose.item() / r.n.item(), int(r.n.item())) if len(r) and r.n.item() > 0 else (None, None)
            elif i == len(rows):  # equal strain weight: mean of per-strain shares over strains with n > 0
                g = w[(w.cls == cls) & (w.n > 0)]
                share, n = (g.rose / g.n).mean(), int(g.n.sum())
            else:  # all pairs
                g = w[w.cls == cls]
                share, n = g.rose.sum() / g.n.sum(), int(g.n.sum())
            if share is None:
                ns.append("–")
                continue
            ax.plot([share], [y + dy], ls="none", **style)
            ns.append(str(n))
        ax.text(1.1, y, " / ".join(ns), va="center", ha="left", fontsize=8, color=INK2)
    ax.set_yticks(yt, names)
    ax.tick_params(axis="y", length=0)
    ax.axhline(-len(rows), color=GRID, lw=0.8)
    ax.set_xlim(-0.04, 1.04)
    ax.set_ylim(min(yt) - 0.6, 0.6)
    ax.set_xticks([0, 0.5, 1], ["0", "50%", "100%"])
    ax.set_xticks([0.25, 0.75], minor=True)
    ax.xaxis.grid(True, which="minor", color=GRID, lw=0.6)
    ax.xaxis.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    clean_spines(ax, keep=("bottom",))
    ax.set_xlabel("share of gene–experiment pairs\nthat rose under stress")
    ax.text(1.1, 0.75, n_head, fontsize=8, color=INK2, va="bottom", ha="left")


CONS = ("conserved", dict(marker="D", color=GREY, mfc=GREY, ms=5), 0.22)
GB = [("Pro core", dict(marker="o", color=UP, mfc=UP, ms=6.5), -0.22),
      ("Pro accessory", dict(marker="o", color=UP, mfc="white", mew=1.4, ms=6.5), 0.0), CONS]
GC = [("Pro-specific, single-copy", dict(marker="s", color=UP, mfc=UP, ms=6), -0.22),
      ("Pro-specific, multi-copy", dict(marker="s", color=UP, mfc="white", mew=1.4, ms=6), 0.0), CONS]
assert set(wps.loc[wps.split == "core", "cls"]) == {g[0] for g in GB}
assert set(wps.loc[wps.split == "copy", "cls"]) == {g[0] for g in GC}

axb = AX(1.45, 4.65, 1.35, 3.25)
dot_panel(axb, "core", GB, "n (core / accessory /\nconserved)")
panel_letter(fig, 0.05, 3.6, "b")
TXT(0.3, 3.63, "Core vs accessory, without NATL2A darkness", fontsize=9, color=INK)

axc = AX(4.8, 4.65, 1.15, 3.25)
dot_panel(axc, "copy", GC, "n (single /\nmulti / conserved)")
panel_letter(fig, 3.65, 3.6, "c")
TXT(3.9, 3.63, "Copy number, without NATL2A darkness", fontsize=9, color=INK)
ps, cs = f3w.loc["Prochlorococcus-specific"], f3w.loc["conserved"]
TXT(3.9, 3.88, f"Rises only. Without darkness, {int(ps.n_down + ps.n_mixed)} of {int(ps.n_cells)}\n{PRO}-specific "
              f"and {int(cs.n_down + cs.n_mixed)} of {int(cs.n_cells)} conserved\npairs fell. "
              "MIT9313 has no multi-copy genes.", fontsize=8, color=INK2)

leg = [Line2D([], [], ls="none", marker="o", color=UP, mfc=UP, ms=6.5, label=f"{PRO} core"),
       Line2D([], [], ls="none", marker="o", color=UP, mfc="white", mew=1.4, ms=6.5, label=f"{PRO} accessory"),
       Line2D([], [], ls="none", marker="s", color=UP, mfc=UP, ms=6, label=f"{PRO}-specific, single-copy"),
       Line2D([], [], ls="none", marker="s", color=UP, mfc="white", mew=1.4, ms=6, label=f"{PRO}-specific, multi-copy"),
       Line2D([], [], ls="none", marker="D", color=GREY, mfc=GREY, ms=5, label="conserved")]
fig.legend(handles=leg, loc="lower left", bbox_to_anchor=(0.3 / 7.2, 0.05 / H), frameon=False, fontsize=8, ncol=2,
           handletextpad=0.3, borderaxespad=0, columnspacing=0.8)

save_paper_figure(fig, FIG / "figE1")
print("wrote", FIG / "figE1.png", FIG / "figE1.svg")

# ================================================================ figE2: the earlier MED4 conclusions
# Rows: med4_verdicts.csv rows with show_in_figure == True, in file order, grouped into sections.
# Verdict chips: dataviz reference categorical hues that are not orange or blue (green, yellow, violet, magenta),
# validated with dataviz scripts/validate_palette.js "#008a17,#f2a600,#6a4ce2,#ee7fac" --pairs all (all checks pass;
# yellow and magenta < 3:1 contrast, relieved by the visible word, dark text on both). Rejected: red #ec4647
# (ΔE 6.9 from the up-orange #eb6834), aqua #00b894 (CVD ΔE 4.4 from magenta). "can't tell" is a neutral grey
# (#5e5e5e; with the four hues, CVD ΔE >= 12.0 and normal-vision ΔE >= 19.2 pass; chroma floor fails by design).
import textwrap  # noqa: E402

from matplotlib.patches import FancyBboxPatch  # noqa: E402

VERDICT_COL = {"strengthened": ("#008a17", "white"), "consistent": ("#f2a600", INK), "extended": ("#6a4ce2", "white"),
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
X_CLAIM, X_MED4, X_NON, X_VER, X_IND = 0.1, 2.2, 3.4, 4.78, 5.82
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
