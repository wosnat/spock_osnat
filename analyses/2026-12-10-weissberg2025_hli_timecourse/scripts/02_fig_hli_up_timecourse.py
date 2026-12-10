"""Figure: % of MED4 genes significantly up over time, axenic and coculture, Weissberg et al. 2025 RNA-seq.

Reads data/hli_up_timecourse.csv (written by 01_extract_hli_up.py); no numbers typed in here.
Two panels, because the two series have different baselines and so are not one line:
  a  axenic    day 14 vs day 7  (the only axenic RNA comparison in the KG)
  b  coculture days 18-89 vs day 11
Both reference days are exponential growth; the figure says so in a note under the legend.
Three groups per panel: Prochlorococcus-specific hli, conserved hli, all genes.
Encoding follows the hli paper figures (analyses/2026-12-10-hli_non_med4_rerun, 10_paper_figures.py):
  Prochlorococcus-specific = filled dark circle, conserved = hollow dark circle (dashed line here, so the
  two dark lines stay apart where they meet), background genes = muted gray. Shape and fill carry identity,
  not hue, so no categorical palette is needed.

Output: figures/fig_hli_up_timecourse.png + .svg (one column, 3.5 in)
Run from the repo root:
  uv run python -X utf8 analyses/2026-12-10-weissberg2025_hli_timecourse/scripts/02_fig_hli_up_timecourse.py
"""
import sys
from pathlib import Path

import pandas as pd
from matplotlib.lines import Line2D

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT / "scripts"))
from paper_fig import COL_W, figure, axes_at, panel_letter, clean_spines, save_paper_figure  # noqa: E402

A = ROOT / "analyses/2026-12-10-weissberg2025_hli_timecourse"
FIG = A / "figures"
FIG.mkdir(parents=True, exist_ok=True)
tab = pd.read_csv(A / "data/hli_up_timecourse.csv", encoding="utf-8")

# hli paper palette (10_paper_figures.py): INK, MUTED, RULE
INK, MUTED, RULE = "#1f1f1d", "#8e8d88", "#d9d8d3"
GROUPS = ["Prochlorococcus-only hli", "conserved hli", "all genes"]  # group names as in the data CSV
PRO, HLI = r"$\it{Prochlorococcus}$", r"$\it{hli}$"
LEGEND = {GROUPS[0]: f"{PRO}-specific {HLI}", GROUPS[1]: f"conserved {HLI}", GROUPS[2]: "all genes"}
END = {GROUPS[0]: r"$\it{Pro}$.-specific", GROUPS[1]: "conserved", GROUPS[2]: "all genes"}
STYLE = {
    GROUPS[0]: dict(color=INK, ls="-", lw=1.6, marker="o", ms=5.5, mfc=INK, mec=INK, mew=1.2),
    GROUPS[1]: dict(color=INK, ls=(0, (3, 1.5)), lw=1.2, marker="o", ms=5.5, mfc="white", mec=INK, mew=1.2),
    GROUPS[2]: dict(color=MUTED, ls="-", lw=1.4, marker="o", ms=3.5, mfc=MUTED, mec=MUTED, mew=0),
}
n = tab.groupby("group")["n_measured"].max()

FH = 3.9
fig = figure(FH, COL_W)
AB, AH = 1.45, 2.0                      # axes bottom, height (in)
axa = axes_at(fig, 0.5, AB, 0.42, AH)
axb = axes_at(fig, 1.12, AB, 1.4, AH)
ymax = max(100, tab.pct_up.max() * 1.05)

for ax, cond in [(axa, "axenic"), (axb, "coculture")]:
    for grp in reversed(GROUPS):       # gray behind, Prochlorococcus-specific on top
        d = tab[(tab.condition == cond) & (tab.group == grp)].sort_values("day")
        ax.plot(d.day, d.pct_up, zorder=3, clip_on=False, **STYLE[grp])
    ax.set_ylim(0, ymax)
    ax.set_xticks(sorted(tab[tab.condition == cond].day.unique()))
    ax.tick_params(labelsize=8, colors=INK)
    ax.grid(axis="y", color=RULE, lw=0.5)
    ax.set_axisbelow(True)
    clean_spines(ax)

axa.set_xlim(13, 15)
axa.set_ylabel("% of genes significantly up", fontsize=8, color=INK)
axa.set_title("axenic", fontsize=8, color=INK)
axb.set_title("coculture", fontsize=8, color=INK)
axb.set_yticklabels([])
axb.set_xlim(14, 93)
fig.text((0.5 + 2.52) / 2 / COL_W, (AB - 0.38) / FH, "day", ha="center", fontsize=8, color=INK)

# direct labels at the coculture line ends, nudged apart where they would touch
ends = tab[tab.condition == "coculture"].sort_values("day").groupby("group").tail(1).set_index("group")
y = {g: ends.loc[g, "pct_up"] for g in GROUPS}
order = sorted(GROUPS, key=lambda g: y[g])
for lo, hi in zip(order, order[1:]):
    if y[hi] - y[lo] < 7:
        y[hi] = y[lo] + 7
for g in GROUPS:
    axb.annotate(END[g], (ends.loc[g, "day"], ends.loc[g, "pct_up"]), xytext=(axb.get_xlim()[1] + 2, y[g]),
                 textcoords="data", va="center", fontsize=8, color=INK, annotation_clip=False)

# legend at the bottom, then the baseline note
handles = [Line2D([], [], label=f"{LEGEND[g]} (n = {n[g]:,})", **STYLE[g]) for g in GROUPS]
fig.legend(handles=handles, fontsize=8, frameon=False, loc="upper left", ncol=1, handlelength=2.4,
           bbox_to_anchor=(0.04 / COL_W, (AB - 0.5) / FH), borderaxespad=0, labelcolor=INK)
fig.text(0.06 / COL_W, 0.04 / FH, "Each time point vs exponential growth\n(axenic: day 7; coculture: day 11)",
         fontsize=8, color="#59636E", ha="left", va="bottom", wrap=False)

panel_letter(fig, 0.05, 0.08, "a")
panel_letter(fig, 0.95, 0.08, "b")
save_paper_figure(fig, FIG / "fig_hli_up_timecourse")
print("wrote", FIG / "fig_hli_up_timecourse.png")
