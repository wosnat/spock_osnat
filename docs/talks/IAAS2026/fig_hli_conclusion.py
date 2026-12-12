"""IAAS 2026 talk: the hli conclusion and how we got it, as the paper's two questions.

  1  Beyond light: does hli rise under other stresses?  one row per kind of stress -> 3 of 6 kinds: many, not all
  2  Is the rise specific to stress?  stress 4 of 8 vs not stress 1 of 6, p = 0.24 -> not shown
  take-home: hli responds to many stresses, but it isn't a clean stress signal.

The 14 stress and not-stress experiments in the 6 strains other than MED4 (the paper's test; MED4 was the
exploratory strain). One square per experiment, coloured like the flower's arrows.

Source (frozen, reviewed re-run on KG 0.1.0-alpha.10; no new statistics):
  analyses/2026-12-10-hli_non_med4_rerun/analysis/data/hli_unit_calls.csv
  (NATL2A extended darkness set aside, as in the paper; with it 4 of 7 kinds, 5 of 9 vs 1 of 6, p = 0.17)
Run from the repo root:
  uv run python -X utf8 docs/talks/IAAS2026/fig_hli_conclusion.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIGS = HERE / "figs"
NM = ROOT / "analyses/2026-12-10-hli_non_med4_rerun/analysis/data"

plt.rcParams.update({"font.family": "Calibri", "svg.fonttype": "none", "mathtext.fontset": "custom",
                     "mathtext.it": "Calibri:italic", "mathtext.rm": "Calibri", "mathtext.bf": "Calibri:bold",
                     "mathtext.bfit": "Calibri:italic:bold"})
COL = {"up": "#D7301F", "down": "#2C7BB6", "not_up": "#D3D9DF"}
INK, MUTED, ACCENT, NAVY = "#1F2328", "#59636E", "#D9711C", "#0B2E4A"
CM = 1 / 2.54

u = pd.read_csv(NM / "hli_unit_calls.csv")
u = u[(u["unit_id"] != "NATL2A_darkness") & ~u["organism"].str.contains("MED4")
      & u["class"].isin(["stress", "not_stress"])].copy()
assert not u["mixed"].any()
ORDER = {"up": 0, "down": 1, "not_up": 2}
KINDS = [("nitrogen", "low N"), ("salt", "salt"), ("plastic", "plastic"),  # names as on the heatmap
         ("iron", "low iron"), ("phosphorus", "low P"), ("DNA_damage", "DNA damage")]
kind_rows = {k: u[u["stress_kind"] == k].assign(o=lambda d: d["unit_call"].map(ORDER)).sort_values("o")
             for k, _ in KINDS}
kind_calls = {k: list(d["unit_call"]) for k, d in kind_rows.items()}
kind_strains = {k: " \u00b7 ".join(d["organism"].str.replace("Prochlorococcus ", "")) for k, d in kind_rows.items()}
assert set(u[u["class"] == "stress"]["stress_kind"]) == set(kind_calls)
n_kinds_up = sum("up" in v for v in kind_calls.values())
stress = sorted(u[u["class"] == "stress"]["unit_call"], key=ORDER.get)
notst = sorted(u[u["class"] == "not_stress"]["unit_call"], key=ORDER.get)
assert (n_kinds_up, len(KINDS)) == (3, 6)
assert (stress.count("up"), len(stress), notst.count("up"), len(notst)) == (4, 8, 1, 6)
assert list(u[(u["class"] == "not_stress") & (u["unit_call"] == "up")]["unit_id"]) == ["MIT9313_N_source"]  # "urea", as on the flower and heatmap

W, H = 32, 13.5
fig = plt.figure(figsize=(W * CM, H * CM))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.set_aspect("equal"); ax.axis("off")
S, GAP = 0.78, 0.1


def squares(x, y, calls):
    for i, c in enumerate(calls):
        ax.add_patch(FancyBboxPatch((x + i * S, y - (S - GAP) / 2), S - GAP, S - GAP,
                                    boxstyle="round,pad=0,rounding_size=0.1", lw=0, fc=COL[c]))


def header(x, num, text):
    ax.add_patch(plt.Circle((x + 0.45, 12.35), 0.45, color=ACCENT))
    ax.text(x + 0.45, 12.33, num, ha="center", va="center", fontsize=18, fontweight="bold", color="white")
    ax.text(x + 1.2, 12.35, text, va="center", fontsize=20, fontweight="bold", color=INK)


def answer(x, y, bold, rest):
    t = ax.text(x, y, bold, va="center", fontsize=20, fontweight="bold", color=NAVY)
    fig.canvas.draw()
    bb = t.get_window_extent().transformed(ax.transData.inverted())
    ax.text(bb.x1 + 0.25, y, rest, va="center", fontsize=18, color=INK)


# ---- 1: beyond light
X1, LX = 0.6, 5.4
header(X1, "1", "Beyond light: does $hli$ rise under other stresses?")
for i, (k, lab) in enumerate(KINDS):
    y = 10.85 - i * 0.98
    ax.text(LX - 0.35, y, lab, ha="right", va="center", fontsize=18, color=INK)
    squares(LX, y, kind_calls[k])
    ax.text(LX + 2 * S + 0.4, y, kind_strains[k], va="center", fontsize=15, color=MUTED)
    if k == "DNA_damage":  # red cells on the heatmap, but the set did not stand out (most genes changed)
        ax.text(LX + 2 * S + 0.4, y - 0.62, "many genes rose; $hli$ no more than the rest", va="center",
                fontsize=14, color=NAVY, style="italic")
answer(X1, 4.25, f"Yes: {n_kinds_up} of {len(KINDS)} kinds.", "Many stresses, not all.")

# ---- 2: specific?
X2, LX2 = 17.2, 21.0
header(X2, "2", "Is the rise specific to stress?")
ys, yn = 10.4, 8.6
ax.text(LX2 - 0.35, ys, "stress", ha="right", va="center", fontsize=18, color=INK)
ax.text(LX2 - 0.35, yn, "not stress", ha="right", va="center", fontsize=18, color=INK)
squares(LX2, ys, stress); squares(LX2, yn, notst)
ax.text(LX2 + 8 * S + 0.2, ys, f"{stress.count('up')} of {len(stress)}", va="center", fontsize=18,
        fontweight="bold", color=INK)
ax.text(LX2 + 8 * S + 0.2, yn, f"{notst.count('up')} of {len(notst)}", va="center", fontsize=18,
        fontweight="bold", color=INK)
bx = LX2 + 8 * S + 2.15
ax.plot([bx - 0.25, bx, bx, bx - 0.25], [ys, ys, yn, yn], color=MUTED, lw=1.5)
ax.text(bx + 0.25, (ys + yn) / 2, "p = 0.24", va="center", fontsize=18, color=INK)
ax.annotate("urea", xy=(LX2 + (S - GAP) / 2, yn - 0.4), xytext=(LX2 + 0.1, yn - 1.35),
            fontsize=15, color=MUTED, style="italic", va="center",
            arrowprops=dict(arrowstyle="-", color=MUTED, lw=1))
answer(X2, 5.8, "Not shown.", "Rose without stress too,")
ax.text(X2, 5.0, "and not in half the stresses.", va="center", fontsize=18, color=INK)

# ---- take-home
ax.plot([0.6, W - 0.6], [3.15, 3.15], color="#D5DADF", lw=1)
ax.text(W / 2, 2.15, "$hli$ responds to many stresses, but it isn't a clean stress signal",
        ha="center", va="center", fontsize=24, fontweight="bold", color=NAVY)
# key
kx, ky = 0.6, 0.75
for c, lab in (("up", "$hli$ rose as a set"), ("down", "fell"), ("not_up", "no more than other genes")):
    ax.add_patch(FancyBboxPatch((kx, ky - 0.28), 0.56, 0.56, boxstyle="round,pad=0,rounding_size=0.08", lw=0,
                                fc=COL[c]))
    t = ax.text(kx + 0.8, ky, lab, va="center", fontsize=15, color=MUTED)
    fig.canvas.draw()
    kx = t.get_window_extent().transformed(ax.transData.inverted()).x1 + 0.7
ax.text(kx, ky, "\u00b7  one square = one experiment  \u00b7  6 strains other than MED4", va="center", fontsize=15,
        color=MUTED)

for ext in ("png", "svg"):
    fig.savefig(FIGS / f"hli_conclusion.{ext}", dpi=300, transparent=(ext == "png"))
print("wrote", FIGS / "hli_conclusion.png")
