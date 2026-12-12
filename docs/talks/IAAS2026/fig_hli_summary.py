"""IAAS 2026 talk: the hli take-home in one graphic (replaces the conclusion + MED4 strip pair).

All 9 strains pooled, one square per experiment, coloured like the flower's arrows:
  light onset (MED4, the known response)  3 of 3
  stress                                  9 of 17
  not stress                              3 of 8
-> hli rises under many stresses, not only light, but also without stress: not a stress marker.
Is the rise specific to stress? One-sided Fisher's exact test on exactly the squares shown, all strains
pooled: 9/17 vs 3/8, p = 0.39 (computed here; a talk-only number, not in the reviewed re-runs). The paper's
reviewed test is the 6 strains other than MED4 (MED4 was the exploratory strain): 4/8 vs 1/6, p = 0.24.
The 7 "other" experiments (neither stress nor not stress) are not counted.

Sources (frozen, reviewed re-runs on KG 0.1.0-alpha.10; the only new number is the pooled p above):
  analyses/2026-12-10-hli_non_med4_rerun/analysis/data/hli_unit_calls.csv   (NATL2A extended darkness set aside)
  analyses/2026-12-10-hli_light_stress_rerun/analysis/data/hli_tests.csv    MED4 light onset
Run from the repo root:
  uv run python -X utf8 docs/talks/IAAS2026/fig_hli_summary.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch
from scipy.stats import fisher_exact

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIGS = HERE / "figs"
NM = ROOT / "analyses/2026-12-10-hli_non_med4_rerun/analysis/data"
M4 = ROOT / "analyses/2026-12-10-hli_light_stress_rerun/analysis/data"

plt.rcParams.update({"font.family": "Calibri", "svg.fonttype": "none", "mathtext.fontset": "custom",
                     "mathtext.it": "Calibri:italic", "mathtext.rm": "Calibri", "mathtext.bf": "Calibri:bold",
                     "mathtext.bfit": "Calibri:italic:bold"})
COL = {"up": "#D7301F", "down": "#2C7BB6", "not_up": "#D3D9DF"}
CHIP = {"light": ("#C9C2F0", "#5A4CB0", "-"), "stress": ("#FFD95A", "#E0A800", "-"),
        "not_stress": ("#F4F6F7", "#1B2631", "-")}  # fill, outline: as the flower's boxes
INK, MUTED, NAVY = "#1F2328", "#59636E", "#0B2E4A"
CM = 1 / 2.54
ORDER = {"up": 0, "down": 1, "not_up": 2}

# ---------------------------------------------------------------- calls
u = pd.read_csv(NM / "hli_unit_calls.csv")
u = u[u["unit_id"] != "NATL2A_darkness"]
assert len(u) == 32
calls = {c: sorted(u[u["class"] == c]["unit_call"], key=ORDER.get) for c in ("stress", "not_stress")}
assert not u[u["class"].isin(["stress", "not_stress"])]["mixed"].any()
t = pd.read_csv(M4 / "hli_tests.csv")
t = t[(t["set"] == "hli") & (t["group"] == "light_onset_photoperiod") & (t["direction"] == "up")
      & t["label"].str.endswith("vs dark") & t["testable"].astype(bool)]
calls["light"] = sorted(("up" if (g["padj_bh"] < 0.05).any() else "not_up" for _, g in t.groupby("label")),
                        key=ORDER.get)
n_other = int((~u["class"].isin(["stress", "not_stress"])).sum())
tally = {c: (v.count("up"), len(v)) for c, v in calls.items()}
assert tally == {"light": (3, 3), "stress": (9, 17), "not_stress": (3, 8)} and n_other == 7, (tally, n_other)
# is the rise specific to stress? one-sided Fisher's exact test on exactly the squares shown (all 9 strains pooled;
# a talk-only number: the paper tests the 6 strains other than MED4, p = 0.24)
(a, n), (b, m) = tally["stress"], tally["not_stress"]
p_fisher = fisher_exact([[a, n - a], [b, m - b]], alternative="greater")[1]
assert round(p_fisher, 2) == 0.39, p_fisher

# ---------------------------------------------------------------- figure
ROWS = [("light", "light onset", "the known response, in MED4"),
        ("stress", "stress", "many stresses, not all"),
        ("not_stress", "not stress", "rose without stress too")]
S, GAP = 1.0, 0.13    # square pitch and gap, cm
PER_LINE = 9          # squares per line: stress wraps onto two
ROW_GAP = 0.7
CHIP_X, CHIP_W, SQ_X = 0.6, 3.9, 5.0
n_lines = {c: -(-len(calls[c]) // PER_LINE) for c, _, _ in ROWS}
W = 32
H = 4.3 + sum(n_lines.values()) * S + ROW_GAP * (len(ROWS) - 1) + 0.5
fig = plt.figure(figsize=(W * CM, H * CM))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.set_aspect("equal"); ax.axis("off")

# builds, for a step-by-step reveal on the slide: every artist is tagged with the step it first appears in
#   1 light onset   2 + stress   3 + not stress   4 + the test   5 + the conclusion
STAGE = {}
_seen = set()


def tag(step):
    """Tag every artist added since the last call with `step`."""
    for a in ax.get_children():
        if a not in _seen:
            STAGE[a] = step
            _seen.add(a)


_seen.update(ax.get_children())  # axis spines etc.: always there (and hidden)

COUNT_X = SQ_X + PER_LINE * S + 0.45
counts, top = [], H - 0.5
for c, name, note in ROWS:
    h = n_lines[c] * S
    y = top - h / 2   # row centre
    fc, ec, ls = CHIP[c]
    ax.add_patch(FancyBboxPatch((CHIP_X, y - 0.45), CHIP_W, 0.9, boxstyle="round,pad=0,rounding_size=0.18",
                                fc=fc, ec=ec, lw=2.2, ls=ls))
    ax.text(CHIP_X + CHIP_W / 2, y, name, ha="center", va="center", fontsize=18, color="#2C3E50")
    for j, call in enumerate(calls[c]):
        line, k = divmod(j, PER_LINE)
        ax.add_patch(FancyBboxPatch((SQ_X + k * S, top - (line + 1) * S + GAP / 2), S - GAP, S - GAP,
                                    boxstyle="round,pad=0,rounding_size=0.1", lw=0, fc=COL[call]))
    up, n = tally[c]
    counts.append((ax.text(COUNT_X, y, f"{up} of {n}", va="center", fontsize=22, fontweight="bold", color=INK),
                   y, note))
    top -= h + ROW_GAP
    tag(len(counts))
fig.canvas.draw()
count_r = max(t_.get_window_extent().transformed(ax.transData.inverted()).x1 for t_, _, _ in counts)
# bracket joining the stress and not-stress counts, with the test's p
ys_, yn_ = counts[1][1], counts[2][1]
bx = count_r + 0.55
ax.plot([bx - 0.25, bx, bx, bx - 0.25], [ys_, ys_, yn_, yn_], color=MUTED, lw=1.5)
tp = ax.text(bx + 0.3, (ys_ + yn_) / 2, f"p = {p_fisher:.2f}", va="center", fontsize=18, color=INK)
tag(4)
fig.canvas.draw()
NOTE_X = tp.get_window_extent().transformed(ax.transData.inverted()).x1 + 0.9
for step, (_, y, note) in enumerate(counts, 1):
    ax.text(NOTE_X, y, note, va="center", fontsize=17, color=NAVY, style="italic")
    tag(step)
ax.text(CHIP_X, 0.55, "one square = one experiment, all 9 strains  \u00b7  "
        f"the {n_other} experiments that are neither stress nor not stress are left out",
        va="center", fontsize=15, color=MUTED)
tag(1)

# take-home
ax.plot([0.6, W - 0.6], [3.7, 3.7], color="#D5DADF", lw=1)
ax.text(W / 2, 2.75, "$hli$ responds to many stresses, but it isn't a stress marker",
        ha="center", va="center", fontsize=24, fontweight="bold", color=NAVY)
tag(5)
# key, laid out by measured text width
kx, ky = 0.6, 1.4
for c, lab in (("up", "$hli$ rose as a set"), ("down", "fell"), ("not_up", "no more than other genes")):
    ax.add_patch(FancyBboxPatch((kx, ky - 0.28), 0.56, 0.56, boxstyle="round,pad=0,rounding_size=0.08", lw=0,
                                fc=COL[c]))
    tx = ax.text(kx + 0.8, ky, lab, va="center", fontsize=15, color=MUTED)
    fig.canvas.draw()
    kx = tx.get_window_extent().transformed(ax.transData.inverted()).x1 + 0.7
tag(1)
ax.text(kx, ky, "\u00b7  p: one-sided Fisher's exact test, stress vs not stress", va="center", fontsize=15,
        color=MUTED)
tag(4)
fig.canvas.draw()
right = max(t_.get_window_extent().transformed(ax.transData.inverted()).x1 for t_ in ax.texts)
assert right <= W - 0.3, f"text runs off the right: {right:.1f} cm"

for ext in ("png", "svg"):
    fig.savefig(FIGS / f"hli_summary.{ext}", dpi=300, transparent=(ext == "png"))
print("wrote", FIGS / "hli_summary.png", tally)
# the builds: same canvas, so they stack exactly (one slide each, or overlaid with Appear)
assert set(STAGE.values()) == {1, 2, 3, 4, 5}
for k in range(1, 6):
    for a, st in STAGE.items():
        a.set_visible(st <= k)
    for ext in ("png", "svg"):
        fig.savefig(FIGS / f"hli_summary_build{k}.{ext}", dpi=300, transparent=(ext == "png"))
print("wrote builds 1-5:", FIGS / "hli_summary_build{1..5}.png")
