"""IAAS 2026 talk: is hli up-regulation specific to stress? (after kg_n_marker_slides fig8, N specificity).

All 35 experiments of the flower (fig_hli_flower.py), one square each, coloured like the flower's arrows
(red hli up, blue down, purple mixed, grey not changed), in a grid of comparison kind x strain group.
A frame marks the 14 the paper's test uses: stress vs not stress in the 6 strains other than MED4
(one-sided Fisher's exact test, p = 0.24; MED4 was the exploratory strain, shown for reference).

Sources (frozen, reviewed re-runs on KG 0.1.0-alpha.10; no new statistics):
  analyses/2026-12-10-hli_non_med4_rerun/analysis/data/hli_unit_calls.csv
      (NATL2A extended darkness set aside, as in the paper's Fig. 1b; with it 5 of 9 vs 1 of 6, p = 0.17)
  analyses/2026-12-10-hli_light_stress_rerun/analysis/data/hli_tests.csv   MED4 light onset
Run from the repo root:
  uv run python -X utf8 docs/talks/IAAS2026/fig_hli_specificity.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIGS = HERE / "figs"
NM = ROOT / "analyses/2026-12-10-hli_non_med4_rerun/analysis/data"
M4 = ROOT / "analyses/2026-12-10-hli_light_stress_rerun/analysis/data"

plt.rcParams.update({"font.family": "Calibri", "svg.fonttype": "none", "mathtext.fontset": "custom",
                     "mathtext.it": "Calibri:italic", "mathtext.rm": "Calibri", "mathtext.bf": "Calibri:bold"})
COL = {"up": "#D7301F", "down": "#2C7BB6", "mixed": "#9B7FD1", "not_up": "#D3D9DF"}
INK, MUTED, FRAME = "#1F2328", "#59636E", "#1F2328"
CM = 1 / 2.54

# ---------------------------------------------------------------- calls
u = pd.read_csv(NM / "hli_unit_calls.csv")
u = u[u["unit_id"] != "NATL2A_darkness"].copy()
u["med4"] = u["organism"].str.contains("MED4")
u["call"] = ["mixed" if m else c for m, c in zip(u["mixed"], u["unit_call"])]
t = pd.read_csv(M4 / "hli_tests.csv")
t = t[(t["set"] == "hli") & (t["group"] == "light_onset_photoperiod") & (t["direction"] == "up")
      & t["label"].str.endswith("vs dark") & t["testable"].astype(bool)]
light = ["up" if (g["padj_bh"] < 0.05).any() else "not_up" for _, g in t.groupby("label")]

ORDER = {"up": 0, "mixed": 1, "down": 2, "not_up": 3}
ROWS = [("light onset", "light"), ("stress", "stress"), ("not stress", "not_stress"), ("other", "unclear")]


def cell(cls, med4):
    calls = light if (cls == "light" and med4) else ([] if cls == "light" else
                                                     list(u[(u["class"] == cls) & (u["med4"] == med4)]["call"]))
    return sorted(calls, key=ORDER.get)


GRID = {(cls, m): cell(cls, m) for _, cls in ROWS for m in (True, False)}
assert sum(len(v) for v in GRID.values()) == 35
assert [(GRID[("stress", False)].count("up"), len(GRID[("stress", False)])),
        (GRID[("not_stress", False)].count("up"), len(GRID[("not_stress", False)]))] == [(4, 8), (1, 6)]

# ---------------------------------------------------------------- figure
W, H = 29, 11.5
fig = plt.figure(figsize=(W * CM, H * CM))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.set_aspect("equal"); ax.axis("off")

S, GAP = 0.78, 0.1
XC = {True: 5.6, False: 16.0}          # column starts
YR = [8.5, 6.9, 5.3, 3.7]               # row centres
ax.text(XC[True], 10.1, "MED4", fontsize=20, fontweight="bold", color=INK, va="center")
ax.text(XC[False], 10.1, "6 other strains", fontsize=20, fontweight="bold", color=INK, va="center")
for (lab, cls), y in zip(ROWS, YR):
    other = cls == "unclear"
    ax.text(XC[True] - 0.5, y, lab, ha="right", va="center", fontsize=20, color=MUTED if other else INK)
    for m in (True, False):
        calls = GRID[(cls, m)]
        for i, c in enumerate(calls):
            ax.add_patch(FancyBboxPatch((XC[m] + i * S, y - (S - GAP) / 2), S - GAP, S - GAP,
                                        boxstyle="round,pad=0,rounding_size=0.1", lw=0, fc=COL[c]))
        if calls and not other:
            ax.text(XC[m] + len(calls) * S + 0.2, y, f"{calls.count('up')} of {len(calls)}", ha="left",
                    va="center", fontsize=18, color=INK)
# the test: frame around the other strains' stress and not-stress cells
fx0, fx1 = XC[False] - 0.3, XC[False] + 8 * S + 2.0
fy0, fy1 = YR[2] - 0.65, YR[1] + 0.65
ax.add_patch(FancyBboxPatch((fx0, fy0), fx1 - fx0, fy1 - fy0, boxstyle="round,pad=0,rounding_size=0.2",
                            fc="none", ec=FRAME, lw=1.8, ls=(0, (4, 3))))
ax.text(fx1 + 0.35, (fy0 + fy1) / 2 + 0.33, "p = 0.24", ha="left", va="center", fontsize=20, color=INK)
ax.text(fx1 + 0.35, (fy0 + fy1) / 2 - 0.37, "not significant", ha="left", va="center", fontsize=16,
        color=MUTED)
ax.text(XC[True] + 2 * S + 1.9, YR[2], "too few to test", ha="left", va="center", fontsize=15, color=MUTED,
        style="italic")
ax.text(XC[True] + 3 * S + 1.9, YR[0], "positive control", ha="left", va="center", fontsize=15, color=MUTED,
        style="italic")
# key
ky, kx = 1.6, XC[True]
for c, lab in (("up", "$hli$ up"), ("down", "$hli$ down"), ("mixed", "mixed"), ("not_up", "not changed")):
    ax.add_patch(FancyBboxPatch((kx, ky - 0.3), 0.6, 0.6, boxstyle="round,pad=0,rounding_size=0.08", lw=0,
                                fc=COL[c]))
    ax.text(kx + 0.85, ky, lab, va="center", fontsize=16, color=MUTED)
    kx += 0.85 + {"up": 2.4, "down": 2.9, "mixed": 2.1, "not_up": 3.2}[c]
ax.text(kx + 0.3, ky, "one square = one experiment", va="center", fontsize=16, color=MUTED)

for ext in ("png", "svg"):
    fig.savefig(FIGS / f"hli_specificity.{ext}", dpi=300, transparent=(ext == "png"))
print("wrote", FIGS / "hli_specificity.png")
