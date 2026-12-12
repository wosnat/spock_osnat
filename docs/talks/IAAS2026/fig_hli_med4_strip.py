"""IAAS 2026 talk: MED4 strip, to sit under hli_conclusion on the same slide (same width, same squares).

MED4 is where the question started (the earlier, exploratory analysis), so the paper's test uses the other six
strains; this strip shows MED4 alongside: light onset (positive control), stress, not stress.

Sources (frozen, reviewed re-runs on KG 0.1.0-alpha.10; no new statistics):
  analyses/2026-12-10-hli_non_med4_rerun/analysis/data/hli_unit_calls.csv   MED4 stress / not-stress calls
  analyses/2026-12-10-hli_light_stress_rerun/analysis/data/hli_tests.csv    MED4 light onset
Run from the repo root:
  uv run python -X utf8 docs/talks/IAAS2026/fig_hli_med4_strip.py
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
COL = {"up": "#D7301F", "down": "#2C7BB6", "not_up": "#D3D9DF"}
INK, MUTED, NAVY = "#1F2328", "#59636E", "#0B2E4A"
CM = 1 / 2.54
ORDER = {"up": 0, "down": 1, "not_up": 2}

u = pd.read_csv(NM / "hli_unit_calls.csv")
u = u[u["organism"].str.contains("MED4")]
assert not u["mixed"].any()
stress = sorted(u[u["class"] == "stress"]["unit_call"], key=ORDER.get)
notst = sorted(u[u["class"] == "not_stress"]["unit_call"], key=ORDER.get)
t = pd.read_csv(M4 / "hli_tests.csv")
t = t[(t["set"] == "hli") & (t["group"] == "light_onset_photoperiod") & (t["direction"] == "up")
      & t["label"].str.endswith("vs dark") & t["testable"].astype(bool)]
light = ["up" if (g["padj_bh"] < 0.05).any() else "not_up" for _, g in t.groupby("label")]
assert [(x.count("up"), len(x)) for x in (light, stress, notst)] == [(3, 3), (5, 9), (2, 2)]

W, H = 32, 3.4
fig = plt.figure(figsize=(W * CM, H * CM))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.set_aspect("equal"); ax.axis("off")
S, GAP = 0.78, 0.1
y = 2.15
ax.text(0.6, y, "MED4", va="center", fontsize=22, fontweight="bold", color=NAVY)
ax.text(0.6, y - 1.05, "where we started", va="center", fontsize=15, color=MUTED, style="italic")


def group(x, lab, calls, note=None):
    t = ax.text(x, y, lab, va="center", fontsize=18, color=INK)
    fig.canvas.draw()
    x = t.get_window_extent().transformed(ax.transData.inverted()).x1 + 0.35
    for i, c in enumerate(calls):
        ax.add_patch(FancyBboxPatch((x + i * S, y - (S - GAP) / 2), S - GAP, S - GAP,
                                    boxstyle="round,pad=0,rounding_size=0.1", lw=0, fc=COL[c]))
    x0 = x
    x += len(calls) * S + 0.15
    ax.text(x, y, f"{calls.count('up')} of {len(calls)}", va="center", fontsize=18, fontweight="bold", color=INK)
    if note:
        ax.text(x0, y - 1.05, note, va="center", fontsize=15, color=MUTED, style="italic")
    return x + 2.0


x = group(5.0, "light onset", light, "positive control")
x = group(x + 0.9, "stress", stress)
x = group(x + 0.9, "not stress", notst, "too few to test")

for ext in ("png", "svg"):
    fig.savefig(FIGS / f"hli_med4_strip.{ext}", dpi=300, transparent=(ext == "png"))
print("wrote", FIGS / "hli_med4_strip.png")
