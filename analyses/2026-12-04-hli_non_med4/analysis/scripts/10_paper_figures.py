"""Paper figure set (figures-and-reports.md, "Paper figures"): Fig. 1-3 for paper.md Results,
"hli across stresses (prediction 1)" and "Gene-level description". No KG calls: every value is read from
existing CSV / JSON files; nothing in them is changed.

Inputs:
  analysis/data/hli_unit_calls.csv, hli_up_with_ribosomal.csv, prediction1_reading.json,
  analysis/data/hli_timepoints.csv, gene_scores.csv, breadth_difference.csv,
  methods/data/comparison_set_calls.csv (ribosomal-protein set calls for every target unit)
Outputs (analysis/figures/paper/): fig1, fig2, fig3 (.png + .svg), built with scripts/paper_fig.py.

Colours: up = orange #eb6834, down = blue #2a78d6 (template pair; dataviz validator: all checks pass),
not called = grey #c4c3be (neutral, as in 08_heatmaps.py). Fig. 3 uses no colour category: marker shape and
fill (filled / open) carry identity, in ink.

Run from the repo root:
  uv run python analyses/2026-12-04-hli_non_med4/analysis/scripts/10_paper_figures.py
"""
import json
import math
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT / "scripts"))
from paper_fig import PAGE_W, figure, axes_at, panel_letter, clean_spines, save_paper_figure  # noqa: E402

A = ROOT / "analyses/2026-12-04-hli_non_med4"
D, MD = A / "analysis/data", A / "methods/data"
PF = A / "analysis/figures/paper"
PF.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.linewidth": 0.6,
                     "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.labelsize": 8,
                     "ytick.labelsize": 8, "axes.labelsize": 8, "legend.fontsize": 8})
UP, DOWN, NC, INK, MUTED, RULE = "#eb6834", "#2a78d6", "#c4c3be", "#1f1f1d", "#6b6b66", "#d9d8d3"
FS = 8
Q_LINE = -math.log10(0.05)
CAP = 15.0  # -log10 q axis clipped here; bars beyond it carry their value as text
ALPHA = 0.05


def read(path):
    return pd.read_csv(path, encoding="utf-8")


def truthy(s):
    return s.astype(str).str.strip().str.lower().isin(["true", "1"])


def sci(x):
    """2.0e-37 -> '2.0×10⁻³⁷' (unicode, no math text)."""
    if x >= 0.01:
        return f"{x:.2f}"
    m, e = f"{x:.1e}".split("e")
    sup = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
    return f"{m}×10{str(int(e)).translate(sup)}"


strain_of = lambda o: o.replace("Prochlorococcus ", "")  # noqa: E731

# Plain condition names for unit labels ("strain · condition"); labels only, no values.
CONDITION = {
    "AS9601_salt": "salt acclimation",
    "MIT0604_DNA_damage": "UV and mitomycin C",
    "MIT9312_plastic": "plastic leachate",
    "MIT9313_iron": "iron starvation",
    "MIT9313_nitrogen": "nitrogen deprivation",
    "MIT9313_phosphorus": "phosphate starvation",
    "NATL1A_salt": "low-salinity acclimation",
    "NATL2A_darkness": "extended darkness",
    "NATL2A_plastic": "plastic leachate",
    "MIT9301_freeliving_vs_biofilm": "free-living vs biofilm",
    "MIT9303_chitosan": "chitosan",
    "MIT9313_N_source": "alternative N sources",
    "MIT9313_chitosan": "chitosan",
    "MIT9313_coculture_low_density": "coculture, low density",
    "MIT9313_vDOM": "viral lysis products",
    "MIT9312_elevated_CO2": "elevated CO₂",
    "MIT9313_coculture_high_density": "coculture, high density",
    "MIT9313_iron_readded": "iron re-addition",
    "NATL2A_coculture": "coculture",
    "NATL2A_dark_tolerant_line": "dark-tolerant line",
}
# Stress kinds in the order the paper reads them (up kinds, then not up, then not testable).
KIND_ORDER = ["salt", "darkness", "nitrogen", "plastic", "iron", "phosphorus", "DNA_damage"]
STRAINS = ["AS9601", "MIT9312", "MIT9313", "NATL1A", "NATL2A"]

checks = []

# ---------------------------------------------------------------- data
uc = read(D / "hli_unit_calls.csv")
uc = uc[uc.family == "target"].copy()
for c in ["called_up", "called_down", "mixed", "testable_up", "testable_down"]:
    uc[c] = truthy(uc[c])
uc["strain"] = uc.organism.map(strain_of)
missing = set(uc.unit_id) - set(CONDITION)
assert not missing, f"no label for units {missing}"
uc["label"] = uc.strain + " · " + uc.unit_id.map(CONDITION)
reading = json.loads((D / "prediction1_reading.json").read_text(encoding="utf-8"))["target"]
fisher = reading["fisher"]

cs = read(MD / "comparison_set_calls.csv")
rib = cs[(cs.family == "target") & (cs.set_name == "ribosomal_proteins")].copy()
for c in ["called_down", "testable_down"]:
    rib[c] = truthy(rib[c])
rib = rib.set_index("unit_id")
ribu = read(D / "hli_up_with_ribosomal.csv")
ribu = ribu[ribu.family == "target"]
for _, r in ribu.iterrows():  # the analysis file and the methods set calls agree on every hli-up unit
    assert bool(truthy(pd.Series([r.ribosomal_called_down]))[0]) == bool(rib.loc[r.unit_id, "called_down"]), r.unit_id
checks.append(f"ribosomal down calls: methods comparison_set_calls agrees with hli_up_with_ribosomal.csv "
              f"on all {len(ribu)} target hli-up units")

# ---------------------------------------------------------------- prediction-1 counts
stress_t = uc[(uc["class"] == "stress") & uc.testable_up]
ns_t = uc[(uc["class"] == "not_stress") & uc.testable_up]
counts = {"stress": (int(stress_t.called_up.sum()), int((~stress_t.called_up).sum())),
          "not_stress": (int(ns_t.called_up.sum()), int((~ns_t.called_up).sum()))}
assert [list(counts["stress"]), list(counts["not_stress"])] == fisher["table"]["values"], (counts, fisher["table"])
assert sorted(stress_t.unit_id) == sorted(fisher["stress_units"])
assert sorted(ns_t.unit_id) == sorted(fisher["not_stress_units"])
checks.append(f"Fig 1b counts derived from hli_unit_calls (testable up) = prediction1_reading.json table "
              f"{fisher['table']['values']}; unit lists match")

# ================================================================= Fig. 1
def kind_rank(k):
    return KIND_ORDER.index(k) if k in KIND_ORDER else len(KIND_ORDER)


blocks = []
st = uc[uc["class"] == "stress"].copy()
st["testable_either"] = st.testable_up | st.testable_down
st["_nt"] = (~st.testable_either).astype(int)
st["_k"] = st.stress_kind.map(kind_rank)
st = st.sort_values(["_nt", "_k", "strain"])
n_st_t, n_st_nt = int(st.testable_either.sum()), int((~st.testable_either).sum())
blocks.append((f"Stress units ({n_st_t} testable, {n_st_nt} not testable)", st))
ns = uc[uc["class"] == "not_stress"].sort_values(["strain", "unit_id"])
blocks.append((f"Not-stress units ({len(ns)})", ns))
un = uc[uc["class"] == "unclear"].sort_values(["strain", "unit_id"])
blocks.append((f"Unclear units ({len(un)}; corrected with the rest, enter no reading)", un))
assert sum(len(b) for _, b in blocks) == len(uc)

ROW = 0.19
n_slots = len(uc) + len(blocks)
ax_h = n_slots * ROW
TOP, LEG = 0.30, 0.48           # space for legend, column headers
B_H = 0.62                      # panel b axes height
fig_h = TOP + LEG + ax_h + 0.50 + 0.40 + B_H + 0.42
fig = figure(fig_h)
AX_L, AX_W = 3.05, 2.95
ax_b0 = fig_h - TOP - LEG - ax_h
ax = axes_at(fig, AX_L, ax_b0, AX_W, ax_h)
ax.set_ylim(n_slots - 0.5, -0.5)
ax.set_xlim(-CAP - 1.0, CAP + 1.0)
W = PAGE_W
fx = lambda inch: inch / W  # noqa: E731  (figure-fraction from inches)
y_in = lambda slot: ax_b0 + ax_h * (1 - (slot + 0.5) / n_slots)  # noqa: E731
LBL_R, KIND_X, RIB_X = 2.30, 2.40, AX_L + AX_W + 0.18

slot = 0
clipped = []
for bi, (title, b) in enumerate(blocks):
    fig.text(fx(0.12), y_in(slot) / fig_h, title, ha="left", va="center", fontsize=FS, fontweight="bold", color=INK)
    if bi > 0:
        ax.axhline(slot - 0.5, color=MUTED, lw=0.6, clip_on=False)
        fig.add_artist(Line2D([fx(0.12), fx(W - 0.05)], [y_in(slot - 0.5) / fig_h] * 2, color=MUTED, lw=0.6))
    slot += 1
    for _, r in b.iterrows():
        yy = y_in(slot) / fig_h
        fig.text(fx(LBL_R), yy, r.label, ha="right", va="center", fontsize=FS, color=INK)
        if r["class"] == "stress":
            fig.text(fx(KIND_X), yy, str(r.stress_kind).replace("_", " "), ha="left", va="center",
                     fontsize=FS, color=MUTED)
        for d, sign, colr in (("up", 1, UP), ("down", -1, DOWN)):
            q = r[f"bh_q_{d}"]
            if not r[f"testable_{d}"] or pd.isna(q):
                ax.text(sign * (Q_LINE + 0.4), slot, "n.t.", ha="left" if sign > 0 else "right", va="center",
                        fontsize=FS, color=MUTED)
                continue
            v = -math.log10(q)
            vv = min(v, CAP)
            ax.barh(slot, sign * vv, height=0.62, color=colr if r[f"called_{d}"] else NC, lw=0)
            if v > CAP:
                clipped.append((r.unit_id, d, q))
                ax.text(sign * (CAP - 0.4), slot, f"q = {sci(q)}", ha="left" if sign < 0 else "right",
                        va="center", fontsize=FS, color="white")
        # ribosomal proteins, same unit
        rr = rib.loc[r.unit_id] if r.unit_id in rib.index else None  # untestable unit: no set call row
        if rr is None or not rr.testable_down or pd.isna(rr.bh_q_down):
            txt, mk = "n.t.", None
        elif rr.called_down:
            txt, mk = "down", DOWN
        else:
            txt, mk = "–", None
        fig.text(fx(RIB_X + 0.17), yy, txt, ha="left", va="center", fontsize=FS,
                 color=INK if mk else MUTED)
        if mk:
            fig.add_artist(Line2D([fx(RIB_X + 0.07)], [yy], marker="v", ms=5, color=mk, lw=0))
        slot += 1

for xv in (Q_LINE, -Q_LINE):
    ax.axvline(xv, color=INK, lw=0.6, ls=(0, (3, 2)))
ax.axvline(0, color=INK, lw=0.6)
ticks = [-15, -10, -5, 0, 5, 10, 15]
ax.set_xticks(ticks)
ax.set_xticklabels([f"≥{abs(t)}" if abs(t) == CAP else str(abs(t)) for t in ticks])
ax.set_yticks([])
clean_spines(ax, keep=("bottom",))
ax.set_xlabel("−log₁₀ BH-corrected q (down ← | → up)")
ax.text(Q_LINE + 0.3, -0.62, "q = 0.05", ha="left", va="bottom", fontsize=FS, color=MUTED)
# column headers
hy = (ax_b0 + ax_h + 0.22) / fig_h
fig.text(fx(KIND_X), hy, "stress kind", ha="left", va="bottom", fontsize=FS, color=INK)
fig.text(fx(RIB_X), hy, "ribosomal\nproteins", ha="left", va="bottom", fontsize=FS, color=INK, linespacing=1.0)
fig.text(fx(AX_L + AX_W / 2), hy, r"$\it{hli}$ set, unit call", ha="center", va="bottom", fontsize=FS, color=INK)
panel_letter(fig, 0.02, 0.05, "a")
leg = [Patch(color=UP, label="up, called (q < 0.05)"), Patch(color=DOWN, label="down, called"),
       Patch(color=NC, label="not called"), ]
fig.legend(handles=leg, loc="upper right", bbox_to_anchor=(1 - fx(0.05), 1 - 0.04 / fig_h), ncol=3,
           frameon=False, handlelength=1.2, columnspacing=1.2, borderaxespad=0)
fig.text(fx(0.30), 1 - 0.06 / fig_h, "n.t. = direction not testable", ha="left", va="top", fontsize=FS,
         color=MUTED)

# panel b
b_bot = 0.42
axb = axes_at(fig, AX_L, b_bot, AX_W * 0.62, B_H)
rows_b = [("stress", "Stress units"), ("not_stress", "Not-stress units")]
for i, (k, lab) in enumerate(rows_b):
    upn, notn = counts[k]
    axb.barh(i, upn, height=0.55, color=UP, lw=0)
    axb.barh(i, notn, left=upn, height=0.55, color=NC, lw=0)
    axb.text(upn + notn + 0.15, i, f"{upn} of {upn + notn} up", ha="left", va="center", fontsize=FS, color=INK)
    fig.text(fx(LBL_R), (b_bot + B_H * (1 - (i + 0.5) / 2)) / fig_h, lab + " (testable up)", ha="right",
             va="center", fontsize=FS, color=INK)
axb.set_ylim(1.5, -0.5)
axb.set_yticks([])
nmax = max(sum(v) for v in counts.values())
axb.set_xlim(0, nmax)
axb.set_xticks(range(0, nmax + 1, 2))
axb.set_xlabel("units")
clean_spines(axb, keep=("bottom",))
fig.text(fx(AX_L + AX_W * 0.62 + 0.75), (b_bot + B_H / 2) / fig_h,
         f"one-sided Fisher's\nexact test\np = {fisher['p_one_sided']:.2f}", ha="left", va="center",
         fontsize=FS, color=INK)
fig.legend(handles=[Patch(color=UP, label=r"$\it{hli}$ up"), Patch(color=NC, label=r"$\it{hli}$ not up")],
           loc="lower left", bbox_to_anchor=(fx(AX_L), (b_bot + B_H + 0.06) / fig_h), ncol=2, frameon=False,
           handlelength=1.2, borderaxespad=0)
panel_letter(fig, 0.02, fig_h - (b_bot + B_H + 0.32), "b")
save_paper_figure(fig, PF / "fig1")
checks.append(f"Fig 1 saved; bars clipped at {CAP}: {clipped}")

# ================================================================= Fig. 2
tp = read(D / "hli_timepoints.csv")
tp = tp[(tp.family == "target") & (tp["class"] == "stress") & truthy(tp.in_unit_after_markers)].copy()
tp["testable"] = truthy(tp.testable)
key = ["unit_id", "experiment_id", "timepoint"]
kept = tp.groupby(key, as_index=False).agg(kept=("testable", "any"), order=("timepoint_order", "first"))
dropped = kept[~kept.kept]
kept = kept[kept.kept]
units2 = st[st.testable_up | st.testable_down].copy()
assert sorted(units2.unit_id) == sorted(fisher["stress_units"])
assert set(kept.unit_id) == set(units2.unit_id)
up_order = ["salt", "darkness", "nitrogen", "plastic"]
units2["grp"] = (~units2.called_up).astype(int)
units2["k"] = units2.stress_kind.map(lambda k: up_order.index(k) if k in up_order else kind_rank(k) + 10)
units2 = units2.sort_values(["grp", "k", "strain"])
assert list(units2[units2.called_up].stress_kind) == ["salt", "darkness", "nitrogen", "plastic", "plastic"]


def short_tp(exp, t):
    t = str(t)
    m = re.match(r"^(\d+)\s*(h|min)\b", t)
    lab = f"{m.group(1)} {m.group(2)}" if m else t
    mat = re.search(r"_plastic_(hdpe|pvc)_", exp)
    return f"{mat.group(1).upper()}\n{lab}" if mat else lab


n_by_unit = {}
n_zero_ticks = []
ZERO = "#8e8d88"
platform = {}
PW, PH, GAP, LEFT = 1.45, 1.30, 0.20, 0.62
TOP2, TITLE2, XLAB2 = 0.28, 0.58, 0.40   # legend strip, panel-title space, tick-label space
PITCH = TITLE2 + PH + XLAB2
fig2_h = TOP2 + 2 * PITCH + 0.02
fig = figure(fig2_h)
for i, (_, u) in enumerate(units2.iterrows()):
    rr, cc = divmod(i, 4)
    x0 = LEFT + cc * (PW + GAP)
    y0 = fig2_h - TOP2 - rr * PITCH - TITLE2 - PH
    a = axes_at(fig, x0, y0, PW, PH)
    k = kept[kept.unit_id == u.unit_id].sort_values(["order", "experiment_id"])
    ns_ = set()
    plats = {"microarray" if "microarray" in e else "RNA-seq" if "rnaseq" in e else "?" for e in k.experiment_id}
    assert "?" not in plats, u.unit_id
    platform[u.unit_id] = "/".join(sorted(plats))
    for j, (_, kk) in enumerate(k.iterrows()):
        rows = tp[(tp.unit_id == u.unit_id) & (tp.experiment_id == kk.experiment_id) & (tp.timepoint == kk.timepoint)]
        for d, sign, colr in (("up", 1, UP), ("down", -1, DOWN)):
            r = rows[rows.direction == d]
            assert len(r) == 1, (u.unit_id, kk.timepoint, d)
            r = r.iloc[0]
            if not r.testable:
                a.text(j, sign * 0.06, "n.t.", ha="center", va="bottom" if sign > 0 else "top", fontsize=FS,
                       color=MUTED)
                continue
            n = int(r.n_hli_in_background)
            ns_.add(n)
            f = r.k_hli_changed / n
            if r.k_hli_changed == 0:  # testable, nothing changed: a grey tick at zero, not an empty slot
                a.bar(j, sign * 0.03, width=0.55, color=ZERO, lw=0)
                n_zero_ticks.append((u.unit_id, kk.timepoint, d))
            else:
                a.bar(j, sign * f, width=0.55, color=colr, lw=0)
            if r.pvalue < ALPHA:
                a.text(j, sign * (f + 0.03), "*", ha="center", va="bottom" if sign > 0 else "top",
                       fontsize=11, color=INK, fontweight="bold")
    assert len(ns_) == 1, (u.unit_id, ns_)
    n_by_unit[u.unit_id] = ns_.pop()
    a.axhline(0, color=INK, lw=0.6)
    a.text(0.98, 0.02, f"n = {n_by_unit[u.unit_id]}", transform=a.transAxes, ha="right", va="bottom",
           fontsize=FS, color=MUTED)
    a.set_ylim(-1.05, 1.05)
    pad = (max(len(k), 2) - len(k)) / 2  # same bar width in every panel; a lone bar is centred
    a.set_xlim(-0.6 - pad, len(k) - 0.4 + pad)
    a.set_xticks(range(len(k)))
    a.set_xticklabels([short_tp(kk.experiment_id, kk.timepoint) for _, kk in k.iterrows()], linespacing=1.0)
    a.tick_params(axis="x", length=0)
    a.set_yticks([-1, -0.5, 0, 0.5, 1])
    for yv in (-0.5, 0.5, -1, 1):
        a.axhline(yv, color=RULE, lw=0.5, zorder=0)
    if cc == 0:
        a.set_yticklabels(["1", "0.5", "0", "0.5", "1"])
        a.set_ylabel(r"share of $\it{hli}$ genes" + "\n← down | up →", linespacing=1.1)
    else:
        a.set_yticklabels([])
    clean_spines(a, keep=("left",))
    if u.mixed:
        call = f"up, q = {sci(u.bh_q_up)}\ndown, q = {sci(u.bh_q_down)}"
    elif u.called_up:
        call = f"up, q = {sci(u.bh_q_up)}"
    elif u.called_down:
        call = f"down, q = {sci(u.bh_q_down)}"
    else:
        call = "not called"
    a.set_title((f"{u.strain} · {CONDITION[u.unit_id]}" if len(CONDITION[u.unit_id]) <= 16
                 else f"{u.strain} · {CONDITION[u.unit_id].replace(' ', chr(10), 1)}") + f"\n{call}", fontsize=FS,
                color=INK, loc="left", linespacing=1.15, pad=4)
fig.legend(handles=[Patch(color=UP, label="up"), Patch(color=DOWN, label="down"),
                    Line2D([], [], marker="$*$", color=INK, lw=0, ms=7, label="time point p < 0.05 (uncorrected)")],
           loc="upper right", bbox_to_anchor=(1 - 0.05 / PAGE_W, 1 - 0.04 / fig2_h), ncol=3, frameon=False,
           handlelength=1.2, columnspacing=1.2, borderaxespad=0)
save_paper_figure(fig, PF / "fig2")
checks.append(f"Fig 2: {len(units2)} units, {len(kept)} kept time points; n per unit {n_by_unit}; "
              f"time points dropped (neither direction testable): "
              f"{[(r.unit_id, r.timepoint) for _, r in dropped.iterrows()]}; zero ticks {n_zero_ticks}; "
              f"platform per unit {platform}")

# ================================================================= Fig. 3
gs = read(D / "gene_scores.csv")
gs = gs[(gs.family == "target") & gs.breadth.isin(["pro_only", "shared"])].copy()
gs["strain"] = gs.organism.map(strain_of)
assert sorted(gs.strain.unique()) == sorted(STRAINS)
bd = read(D / "breadth_difference.csv")
bd = bd[(bd.metric == "score") & (bd.family == "target") & (bd.comparison == "pro_only minus shared")]
hli_bd = bd[bd.set == "hli"].set_index("strain")
gen_bd = bd[bd.set.str.startswith("genome")].set_index("strain")
avg_key = [s for s in hli_bd.index if s.startswith("average")]
assert len(avg_key) == 1
AVG = avg_key[0]
means = gs.groupby(["strain", "breadth"]).score.agg(["mean", "size"]).unstack()
for s in STRAINS:
    h = hli_bd.loc[s]
    assert np.isclose(means.loc[s, ("mean", "pro_only")], h.mean_a) and np.isclose(means.loc[s, ("mean", "shared")], h.mean_b), s
    assert int(means.loc[s, ("size", "pro_only")]) == int(h.n_a) and int(means.loc[s, ("size", "shared")]) == int(h.n_b), s
    assert np.isclose(h.mean_a - h.mean_b, h.difference), s
assert np.isclose(hli_bd.loc[STRAINS, "difference"].mean(), hli_bd.loc[AVG, "difference"])
assert np.isclose(gen_bd.loc[STRAINS, "difference"].mean(), gen_bd.loc[AVG, "difference"])
checks.append("Fig 3: per-strain means and n from gene_scores.csv = breadth_difference.csv (hli); strain "
              "differences average to the file's 5-strain average for hli and genome")

# stress units and kept time points per strain (from gene_scores units_used and hli_timepoints)
ann = {}
for s in STRAINS:
    used = sorted(set(";".join(gs[gs.strain == s].units_used.unique()).split(";")))
    nkept = int(kept[kept.unit_id.isin(used)].shape[0])
    kinds = [str(uc.set_index("unit_id").loc[x, "stress_kind"]) for x in used]
    kinds = sorted(kinds, key=kind_rank)
    ann[s] = (", ".join(k.replace("_", " ") for k in kinds), nkept)

ROW3 = 0.50
BOT3 = 0.54
TOP_AX = BOT3 + ROW3 * 6          # both panels share this top; strain rows line up
fig3_h = TOP_AX + 0.42
LEG_Y = (TOP_AX + 0.10) / fig3_h    # legends: one row, above the plots, same height in both panels
fig = figure(fig3_h)
LA, WA = 1.62, 2.00
LB, WB = LA + WA + 1.40, 2.05
axa = axes_at(fig, LA, BOT3 + ROW3, WA, ROW3 * 5)
axb = axes_at(fig, LB, BOT3, WB, ROW3 * 6)
rng = np.random.default_rng(7)
for i, s in enumerate(STRAINS):
    po, sh = means.loc[s, ("mean", "pro_only")], means.loc[s, ("mean", "shared")]
    for b, off in (("pro_only", -0.17), ("shared", 0.17)):
        g = gs[(gs.strain == s) & (gs.breadth == b)].score.to_numpy()
        axa.scatter(g, i + off + rng.uniform(-0.07, 0.07, len(g)), s=7, color=MUTED, alpha=0.55, lw=0, zorder=1)
    axa.plot([sh, po], [i, i], color=INK, lw=1.0, zorder=2)
    axa.scatter([po], [i], s=40, color=INK, zorder=3, lw=0)
    axa.scatter([sh], [i], s=40, facecolor="white", edgecolor=INK, lw=1.2, zorder=3)
    nk = ann[s][1]
    axa.text(-0.06, i, f"{s}\n{ann[s][0]}\n{nk} time point{'s' if nk != 1 else ''}", transform=axa.get_yaxis_transform(),
             ha="right", va="center", fontsize=FS, color=INK, linespacing=1.1)
axa.set_ylim(len(STRAINS) - 0.5, -0.5)
axa.set_xlim(-0.04, 1.04)
axa.set_yticks([])
axa.set_xticks([0, 0.25, 0.5, 0.75, 1])
axa.set_xticklabels(["0", "0.25", "0.5", "0.75", "1"])
axa.set_xlabel("gene score (share of time points up)")
for xv in (0.25, 0.5, 0.75, 1):
    axa.axvline(xv, color=RULE, lw=0.5, zorder=0)
clean_spines(axa, keep=("bottom",))
axa.legend(handles=[Line2D([], [], marker="o", color=INK, lw=0, ms=6, label=r"$\it{Prochlorococcus}$-only mean"),
                    Line2D([], [], marker="o", markerfacecolor="white", markeredgecolor=INK, lw=0, ms=6,
                           label="shared mean"),
                    Line2D([], [], marker="o", color=MUTED, alpha=0.55, lw=0, ms=3, label="one gene")],
           loc="lower left", bbox_to_anchor=(0.30 / PAGE_W, LEG_Y), bbox_transform=fig.transFigure, ncol=3, frameon=False, handlelength=0.8,
           columnspacing=0.8, handletextpad=0.3, borderaxespad=0)

labs = STRAINS + ["5-strain average"]
for i, s in enumerate(STRAINS + [AVG]):
    h, g = hli_bd.loc[s, "difference"], gen_bd.loc[s, "difference"]
    axb.plot([g, h], [i, i], color=RULE, lw=1.0, zorder=1)
    axb.scatter([h], [i], s=40, color=INK, zorder=3, lw=0)
    axb.scatter([g], [i], s=40, marker="^", facecolor="white", edgecolor=INK, lw=1.1, zorder=3)
    if s == AVG:
        axb.text(h, i + 0.22, f"{h:.2f}", ha="center", va="top", fontsize=FS, color=INK)
        axb.text(g - 0.02, i + 0.22, f"{g:.3f}".replace("-", "−"), ha="right", va="top", fontsize=FS, color=INK)
axb.axhline(len(STRAINS) - 0.5, color=MUTED, lw=0.6)
axb.axvline(0, color=INK, lw=0.6)
axb.set_ylim(len(labs) - 0.5, -0.5)
axb.set_yticks(range(len(labs)))
axb.set_yticklabels(labs)
axb.tick_params(axis="y", length=0)
axb.set_xlim(-0.2, 0.75)
axb.set_xticks([-0.2, 0, 0.2, 0.4, 0.6])
axb.set_xticklabels(["−0.2", "0", "0.2", "0.4", "0.6"])
axb.set_xlabel("difference in mean score\n" + r"($\it{Prochlorococcus}$-only − shared)", linespacing=1.1)
clean_spines(axb, keep=("bottom",))
axb.legend(handles=[Line2D([], [], marker="o", color=INK, lw=0, ms=6, label=r"$\it{hli}$ genes"),
                    Line2D([], [], marker="^", markerfacecolor="white", markeredgecolor=INK, lw=0, ms=6,
                           label=r"genome (non-$\it{hli}$)")],
           loc="lower left", bbox_to_anchor=((LB - 0.90) / PAGE_W, LEG_Y), bbox_transform=fig.transFigure, ncol=2, frameon=False,
           handlelength=0.8, columnspacing=0.8, handletextpad=0.3, borderaxespad=0)
panel_letter(fig, 0.02, 0.05, "a")
panel_letter(fig, LB - 1.05, 0.05, "b")
save_paper_figure(fig, PF / "fig3")
checks.append(f"Fig 3 annotations (kinds, kept time points): {ann}")

for c in checks:
    print("CHECK:", c)
