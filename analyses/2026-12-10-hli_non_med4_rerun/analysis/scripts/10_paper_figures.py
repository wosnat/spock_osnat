"""Paper figure set (figures-and-reports.md, "Paper figures"): Fig. 1-3 for paper.md Results,
"hli across stresses (prediction 1)" and "Gene-level description". No KG calls: every value is read from
existing CSV / JSON files; nothing in them is changed. Target strains first; MED4, the reference analysed
before (own correction family, counts toward nothing), in its own labelled block in every figure.

Inputs:
  analysis/data/hli_unit_calls.csv, hli_up_with_ribosomal.csv, prediction1_reading.json,
  analysis/data/hli_timepoints.csv, gene_scores.csv, breadth_difference.csv, gene_unit_cells.csv,
  methods/data/comparison_set_calls.csv (ribosomal-protein set calls for every unit, target and MED4)
Outputs (analysis/figures/paper/): fig1 (methods checks), fig2 (test), fig3 (time points),
fig4 (ortholog groups), figS1 (.png + .svg), built with scripts/paper_fig.py;
analysis/data/synechococcus_reference_scores.csv, analysis/data/og_stress_summary.csv.

Colours: up = orange #eb6834, down = blue #2a78d6 (template pair; dataviz validator: all checks pass),
not called = grey #c4c3be (neutral, as in 08_heatmaps.py). Fig. 3a/b: no colour category; marker shape and
fill carry identity, in ink. Fig. 3c: sequential violet (matplotlib Purples, from step 0.25 so a score of 0
is still a visible light violet; every dot outlined in ink).

Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/analysis/scripts/10_paper_figures.py
"""
import json
import math
import re
import sys
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, Normalize, to_hex  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT / "scripts"))
from paper_fig import PAGE_W, figure, axes_at, panel_letter, clean_spines, save_paper_figure  # noqa: E402

A = ROOT / "analyses/2026-12-10-hli_non_med4_rerun"
D, MD = A / "analysis/data", A / "methods/data"
PF = A / "analysis/figures/paper"
PF.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.linewidth": 0.6,
                     "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.labelsize": 8,
                     "ytick.labelsize": 8, "axes.labelsize": 8, "legend.fontsize": 8})
UP, DOWN, NC, INK, MUTED, RULE = "#eb6834", "#2a78d6", "#c4c3be", "#1f1f1d", "#6b6b66", "#d9d8d3"
ZERO = "#8e8d88"  # Fig 2: a testable time point with no hli gene changed
FS = 8
Q_LINE = -math.log10(0.05)
CAP = 15.0  # -log10 q axis clipped here; bars beyond it carry their value as text
ALPHA = 0.05
W = PAGE_W
HLI, PRO = r"$\it{hli}$", r"$\it{Prochlorococcus}$"
PRO_SHORT = r"$\it{Pro.}$"
SPEC, CONS = f"{PRO}-specific", "conserved"  # figure words for pro_only / shared
TAG_LABEL = {"shared": "conserved"}  # figure label for the data tag (data files keep "shared")
MED4_HEAD = "MED4 (reference)"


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
    # MED4 reference
    "MED4_N_source": "alternative N sources",
    "MED4_coculture_2025": "coculture",
    "MED4_CO2_limitation": "CO₂ limitation",
    "MED4_constant_dark": "constant dark",
    "MED4_extended_darkness": "extended darkness",
    "MED4_extended_light": "extended light",
    "MED4_iron": "iron starvation",
    "MED4_lowN_axenic": "low-N starvation, axenic",
    "MED4_lowN_coculture": "low-N starvation, coculture",
    "MED4_nitrogen": "nitrogen deprivation",
    "MED4_salt": "low-salinity acclimation",
    "MED4_air_vs_time0": "air vs time 0",
    "MED4_iron_readded": "iron re-addition",
}
# Short experiment labels where one unit holds two experiments at the same time point (labels only).
EXP_LABEL = {"_plastic_hdpe_": "HDPE", "_plastic_pvc_": "PVC",
             "_low_co2_0004_co2_": "low CO₂", "_low_co2_and_no_": "low CO₂\nno O₂"}
# Stress kinds in the order the paper reads them (up kinds, then not up, then not testable).
KIND_ORDER = ["salt", "darkness", "nitrogen", "plastic", "iron", "phosphorus", "CO2_limitation", "more_light",
              "DNA_damage"]
STRAINS = ["AS9601", "MIT0604", "MIT9312", "MIT9313", "NATL1A", "NATL2A"]  # target strains with a gene score (a testable stress unit); MIT0604 added on KG alpha.10 (its DNA-damage unit passes the marker check)
FAMS = ("target", "MED4")


def kind_rank(k):
    return KIND_ORDER.index(k) if k in KIND_ORDER else len(KIND_ORDER)


def kind_name(k):
    return str(k).replace("_", " ").replace("CO2", "CO₂")


checks = []

# ---------------------------------------------------------------- data
ucall = read(D / "hli_unit_calls.csv")
for c in ["called_up", "called_down", "mixed", "testable_up", "testable_down"]:
    ucall[c] = truthy(ucall[c])
ucall["strain"] = ucall.organism.map(strain_of)
ucall["testable_either"] = ucall.testable_up | ucall.testable_down
missing = set(ucall.unit_id) - set(CONDITION)
assert not missing, f"no label for units {missing}"
ucall["label"] = ucall.strain + " · " + ucall.unit_id.map(CONDITION)
assert set(ucall.family) == set(FAMS), set(ucall.family)
UNITS = {f: ucall[ucall.family == f].copy() for f in FAMS}
uc = UNITS["target"]
UIDX = ucall.set_index("unit_id")

RJ = json.loads((D / "prediction1_reading.json").read_text(encoding="utf-8"))
reading = {"target": RJ["target"], "MED4": RJ["MED4_reference_already_seen"]}
fisher = reading["target"]["fisher"]

cs = read(MD / "comparison_set_calls.csv")
rib = cs[cs.set_name == "ribosomal_proteins"].copy()
for c in ["called_down", "testable_down"]:
    rib[c] = truthy(rib[c])
rib = rib.set_index(["family", "unit_id"])
ribu = read(D / "hli_up_with_ribosomal.csv")
for _, r in ribu.iterrows():  # the analysis file and the methods set calls agree on every hli-up unit
    assert bool(truthy(pd.Series([r.ribosomal_called_down]))[0]) == bool(rib.loc[(r.family, r.unit_id), "called_down"]), r.unit_id
checks.append(f"ribosomal down calls: methods comparison_set_calls agrees with hli_up_with_ribosomal.csv on all "
              f"{len(ribu)} hli-up units (target and MED4); MED4 rows in comparison_set_calls: "
              f"{int((rib.index.get_level_values(0) == 'MED4').sum())}")

# ---------------------------------------------------------------- prediction-1 counts
counts = {}
for f in FAMS:
    u = UNITS[f]
    for k in ("stress", "not_stress"):
        t = u[(u["class"] == k) & u.testable_up]
        counts[(f, k)] = (int(t.called_up.sum()), int((~t.called_up).sum()))
assert [list(counts[("target", "stress")]), list(counts[("target", "not_stress")])] == fisher["table"]["values"]
assert sorted(uc[(uc["class"] == "stress") & uc.testable_up].unit_id) == sorted(fisher["stress_units"])
assert sorted(uc[(uc["class"] == "not_stress") & uc.testable_up].unit_id) == sorted(fisher["not_stress_units"])
# Without NATL2A extended darkness (set aside: controls sampled in their light period). Computed here and
# checked against evaluation/data/wd_fisher.csv.
DARK = "NATL2A_darkness"
EV = A / "evaluation/data"
wd = read(EV / "wd_fisher.csv").set_index("variant")
wo = wd.loc["without NATL2A darkness"]
assert [int(wd.loc["original (check)", c]) for c in ("stress_up", "stress_not_up", "not_stress_up", "not_stress_not_up")] \
    == [x for row_ in fisher["table"]["values"] for x in row_]
ucn = uc[uc.unit_id != DARK]
for k in ("stress", "not_stress"):
    t = ucn[(ucn["class"] == k) & ucn.testable_up]
    counts[("target_nodark", k)] = (int(t.called_up.sum()), int((~t.called_up).sum()))
assert counts[("target_nodark", "stress")] == (int(wo.stress_up), int(wo.stress_not_up))
assert counts[("target_nodark", "not_stress")] == (int(wo.not_stress_up), int(wo.not_stress_not_up))
assert sorted(wo.stress_units.split(";")) == sorted(ucn[(ucn["class"] == "stress") & ucn.testable_up].unit_id)
NODARK_STRESS = sorted(wo.stress_units.split(";"))
# MED4: no Fisher test; the reading stops at step 4a (too few not-stress units testable up)
m4 = reading["MED4"]
step4a = [s for s in m4["steps"] if s["step"] == "4a"]
assert len(step4a) == 1 and step4a[0]["met"] and "fisher" not in m4
n_med4_ns = sum(counts[("MED4", "not_stress")])
assert step4a[0]["value"] == n_med4_ns, (step4a, n_med4_ns)
assert m4["reading"] == step4a[0]["reading_if_met"] == "broad response, stress selectivity not testable"
m4_threshold = int(re.search(r"< (\d+)", step4a[0]["test"]).group(1))
checks.append(f"Fig 1b counts from hli_unit_calls (testable up): {counts}; target = prediction1_reading.json "
              f"Fisher table; MED4 step 4a value {step4a[0]['value']} (= not-stress testable up, threshold "
              f"< {m4_threshold}), reading '{m4['reading']}'")

# ================================================================= Fig. 1
# NATL2A extended darkness is left out of Fig 1 (shown in Fig S3); the set-aside drawing stays for reuse
SET_ASIDE = set()
LIGHT_TXT, LIGHT_BAR = "#9c9b96", "#e4e3de"


def unit_block(u):
    st = u[u["class"] == "stress"].copy()
    st["_nt"] = (~st.testable_either).astype(int)
    st["_k"] = st.stress_kind.map(kind_rank)
    st["_aside"] = st.unit_id.isin(SET_ASIDE).astype(int)
    st = st.sort_values(["_nt", "_aside", "_k", "strain", "unit_id"])
    ns = u[u["class"] == "not_stress"].sort_values(["strain", "unit_id"])
    un = u[u["class"] == "unclear"].sort_values(["strain", "unit_id"])
    assert len(st) + len(ns) + len(un) == len(u)
    n_t, n_nt = int(st.testable_either.sum()), int((~st.testable_either).sum())
    n_tu = int(st.testable_up.sum())
    if n_nt:
        st_t = f"Stress experiments ({n_t} testable, {n_nt} not testable)"
    elif n_tu < n_t:
        st_t = f"Stress experiments ({n_t}; {n_tu} testable for a rise)"
    else:
        st_t = f"Stress experiments ({n_t} testable)"
    return [(st_t, st), (f"Not-stress experiments ({len(ns)})", ns), (f"Other comparisons ({len(un)}; neither stress nor not stress)", un)]


# row list: ("H1", text) family heading, ("H2", text) class heading, ("U", row) unit
rows1 = []
tb = unit_block(UNITS["target"][UNITS["target"].unit_id != DARK])
tb[2] = (tb[2][0], tb[2][1])
for t, b in tb:
    rows1.append(("H2", t))
    rows1 += [("U", r) for _, r in b.iterrows()]
rows1.append(("H1", MED4_HEAD))
for t, b in unit_block(UNITS["MED4"]):
    rows1.append(("H2", t))
    rows1 += [("U", r) for _, r in b.iterrows()]
assert sum(1 for k, _ in rows1 if k == "U") == len(ucall) - 1  # all units but NATL2A darkness

ROW = 0.152
n_slots = len(rows1)
ax_h = n_slots * ROW
TOP, LEG = 0.30, 0.52           # space for legend, column headers
B_ROWH = 0.24                   # panel b: inches per bar slot
B_SLOTS = 5                     # target stress, target not-stress, gap, MED4 stress, MED4 not-stress
B_H = B_SLOTS * B_ROWH
b_bot = 0.70
fig_h = TOP + LEG + ax_h + 0.50 + 0.30 + B_H + b_bot
fig = figure(fig_h)
AX_L, AX_W = 3.05, 2.95
ax_b0 = fig_h - TOP - LEG - ax_h
ax = axes_at(fig, AX_L, ax_b0, AX_W, ax_h)
ax.set_ylim(n_slots - 0.5, -0.5)
ax.set_xlim(-CAP - 1.0, CAP + 1.0)
fx = lambda inch: inch / W  # noqa: E731  (figure-fraction from inches)
y_in = lambda slot: ax_b0 + ax_h * (1 - (slot + 0.5) / n_slots)  # noqa: E731
LBL_R, KIND_X, RIB_X = 2.30, 2.40, AX_L + AX_W + 0.18


def hline(slot, lw=0.6, color=MUTED):
    fig.add_artist(Line2D([fx(0.12), fx(W - 0.05)], [y_in(slot - 0.5) / fig_h] * 2, color=color, lw=lw))


clipped = []
for slot, (kind, obj) in enumerate(rows1):
    yy = y_in(slot) / fig_h
    if kind == "H1":
        hline(slot, lw=1.4, color=INK)
        fig.text(fx(0.12), yy, obj, ha="left", va="center", fontsize=FS, fontweight="bold", color=INK, zorder=5,
                 bbox=dict(facecolor="white", edgecolor="none", pad=1.0))
        continue
    if kind == "H2":
        if slot > 0 and rows1[slot - 1][0] != "H1":
            hline(slot)
        fig.text(fx(0.12), yy, obj, ha="left", va="center", fontsize=FS, fontweight="bold", color=INK)
        continue
    r = obj
    aside = r.family == "target" and r.unit_id in SET_ASIDE
    fig.text(fx(LBL_R), yy, r.label + (" †" if aside else ""), ha="right", va="center", fontsize=FS,
             color=LIGHT_TXT if aside else INK)
    if r["class"] == "stress":
        fig.text(fx(KIND_X), yy, kind_name(r.stress_kind), ha="left", va="center", fontsize=FS,
                 color=LIGHT_TXT if aside else MUTED)
    for d, sign, colr in (("up", 1, UP), ("down", -1, DOWN)):
        q = r[f"bh_q_{d}"]
        if not r[f"testable_{d}"] or pd.isna(q):
            ax.text(sign * (Q_LINE + 0.4), slot, "n.t.", ha="left" if sign > 0 else "right", va="center",
                    fontsize=FS, color=MUTED)
            continue
        v = -math.log10(q)
        if aside:  # light grey with a thin outline; corrected p printed inside the bar
            ax.barh(slot, sign * min(v, CAP), height=0.66, facecolor=LIGHT_BAR, edgecolor=LIGHT_TXT, lw=0.5,
                    zorder=3)  # in front of the p = 0.05 lines so its text stays clean
            ax.text(sign * (min(v, CAP) - 0.3), slot, f"p = {sci(q)}", ha="right" if sign > 0 else "left",
                    va="center", fontsize=FS, color=MUTED, zorder=4)
            continue
        ax.barh(slot, sign * min(v, CAP), height=0.66, color=colr if r[f"called_{d}"] else NC, lw=0)
        if v > CAP:
            clipped.append((r.unit_id, d, q))
            ax.text(sign * (CAP - 0.4), slot, f"p = {sci(q)}", ha="left" if sign < 0 else "right",
                    va="center", fontsize=FS, color="white")
    key = (r.family, r.unit_id)
    rr = rib.loc[key] if key in rib.index else None  # untestable unit: no set call row
    if rr is None or not rr.testable_down or pd.isna(rr.bh_q_down):
        txt, mk = "n.t.", None
    elif rr.called_down:
        txt, mk = "down", DOWN
    else:
        txt, mk = "–", None
    fig.text(fx(RIB_X + 0.17), yy, txt, ha="left", va="center", fontsize=FS,
             color=LIGHT_TXT if aside else INK if mk else MUTED)
    if mk:
        fig.add_artist(Line2D([fx(RIB_X + 0.07)], [yy], marker="v", ms=5, color=LIGHT_TXT if aside else mk, lw=0))

for xv in (Q_LINE, -Q_LINE):
    ax.axvline(xv, color=INK, lw=0.6, ls=(0, (3, 2)))
ax.axvline(0, color=INK, lw=0.6)
ticks = [-15, -10, -5, 0, 5, 10, 15]
ax.set_xticks(ticks)
ax.set_xticklabels([f"≥{abs(t)}" if abs(t) == CAP else str(abs(t)) for t in ticks])
ax.set_yticks([])
clean_spines(ax, keep=("bottom",))
ax.set_xlabel("−log₁₀ corrected p (down ← | → up)")
ax.text(Q_LINE + 0.3, -0.62, "p = 0.05", ha="left", va="bottom", fontsize=FS, color=MUTED)
hy = (ax_b0 + ax_h + 0.22) / fig_h
fig.text(fx(KIND_X), hy, "kind of stress", ha="left", va="bottom", fontsize=FS, color=INK)
fig.text(fx(RIB_X), hy, "ribosomal\nproteins", ha="left", va="bottom", fontsize=FS, color=INK, linespacing=1.0)
fig.text(fx(AX_L + AX_W / 2), hy, f"{HLI} genes as a set", ha="center", va="bottom", fontsize=FS, color=INK)
fig.text(fx(0.12), hy, "Strains other than MED4", ha="left", va="bottom", fontsize=FS, fontweight="bold", color=INK)
panel_letter(fig, 0.02, 0.05, "a")
leg = [Patch(color=UP, label="up, called (corrected p < 0.05)"), Patch(color=DOWN, label="down, called"),
       Patch(color=NC, label="not called")]
fig.legend(handles=leg, loc="upper right", bbox_to_anchor=(1 - fx(0.05), 1 - 0.04 / fig_h), ncol=3,
           frameon=False, handlelength=1.2, columnspacing=1.2, borderaxespad=0)
# "or experiment removed" only if some Fig. 1 row lost an experiment to a failed marker check (KG alpha.10 rerun: none)
_fig1_units = {o.unit_id for k_, o in rows1 if k_ == "U"}
_mk1 = read(MD / "marker_checks.csv")
_removed = _mk1[_mk1.marker_status.astype(str).str.startswith("fail") & _mk1.unit_id.isin(_fig1_units)]
NT_REASON = "too few genes changed" + (", or experiment removed" if len(_removed) else "")
if not len(_removed):  # then every n.t. in Fig. 1 comes from a unit that is tested but not testable in that direction
    assert (ucall[ucall.unit_id.isin(_fig1_units)].status == "tested").all()
checks.append(f"Fig 1 n.t. legend: experiments removed from Fig. 1 rows = {sorted(_removed.experiment_id)}")
fig.text(fx(0.12), 1 - 0.26 / fig_h, f"n.t. = not testable ({NT_REASON})", ha="left", va="top", fontsize=FS,
         color=MUTED)

# panel b
axb = axes_at(fig, AX_L, b_bot, AX_W * 0.62, B_H)
slots_b = [(0, "target_nodark", "stress"), (1, "target_nodark", "not_stress"), (3, "MED4", "stress"), (4, "MED4", "not_stress")]
y_b = lambda s: (b_bot + B_H * (1 - (s + 0.5) / B_SLOTS)) / fig_h  # noqa: E731
for s, f, k in slots_b:
    upn, notn = counts[(f, k)]
    axb.barh(s, upn, height=0.62, color=UP, lw=0)
    axb.barh(s, notn, left=upn, height=0.62, color=NC, lw=0)
    axb.text(upn + notn + 0.15, s, f"{upn} of {upn + notn} up", ha="left", va="center", fontsize=FS, color=INK)
    lab = "Stress experiments" if k == "stress" else "Not-stress experiments"
    fig.text(fx(LBL_R), y_b(s), lab, ha="right", va="center", fontsize=FS, color=INK)
fig.text(fx(0.12), y_b(-0.75), "Strains other than MED4", ha="left", va="center", fontsize=FS, fontweight="bold", color=INK)
fig.text(fx(0.12), y_b(2.3), "MED4 (reference)", ha="left", va="center", fontsize=FS, fontweight="bold", color=INK)
fig.add_artist(Line2D([fx(0.12), fx(W - 0.05)], [y_b(1.75)] * 2, color=INK, lw=1.4))
axb.set_ylim(B_SLOTS - 0.5, -0.5)
axb.set_yticks([])
nmax = max(sum(counts[(f_, k_)]) for _, f_, k_ in slots_b)
axb.set_xlim(0, nmax)
axb.set_xticks(range(0, nmax + 1, 2))
axb.set_xlabel("experiments testable for a rise")
clean_spines(axb, keep=("bottom",))
TXT_X = fx(AX_L + AX_W * 0.62 + 0.75)
fig.text(TXT_X, y_b(0.5), f"one-sided Fisher's\nexact test\np = {wo.p_one_sided:.2f}", ha="left",
         va="center", fontsize=FS, color=INK)
fig.text(TXT_X, y_b(3.5), f"not tested:\n{n_med4_ns} not-stress experiments\n(fewer than {m4_threshold})", ha="left",
         va="center", fontsize=FS, color=INK)
fig.legend(handles=[Patch(color=UP, label=f"{HLI} up"), Patch(color=NC, label=f"{HLI} not up")],
           loc="lower left", bbox_to_anchor=(fx(AX_L), (b_bot + B_H + 0.06) / fig_h), ncol=2, frameon=False,
           handlelength=1.2, borderaxespad=0)
panel_letter(fig, 0.02, fig_h - (b_bot + B_H + 0.32), "b")
su_, sn_ = counts[("target", "stress")]
fig.text(fx(0.12), 0.05 / fig_h, f"The rule set in advance also counted NATL2A extended darkness: {su_} of "
         f"{su_ + sn_}, p = {fisher['p_one_sided']:.2f}", ha="left", va="bottom", fontsize=FS, color=MUTED)
checks.append(f"Fig 1b without darkness (= wd_fisher.csv): {counts[('target_nodark', 'stress')]} vs "
              f"{counts[('target_nodark', 'not_stress')]}, p = {wo.p_one_sided}; planned {su_}/{su_ + sn_}, "
              f"p = {fisher['p_one_sided']}")
save_paper_figure(fig, PF / "fig1")  # the test
checks.append(f"Fig 1: {len(ucall)} unit rows ({len(uc)} target, {len(UNITS['MED4'])} MED4); bars clipped at "
              f"{CAP}: {clipped}")

# ================================================================= Fig. 2
tp = read(D / "hli_timepoints.csv")
tp = tp[truthy(tp.in_unit_after_markers)].copy()
tp["testable"] = truthy(tp.testable)
tp["fam"] = np.where(tp.family == "target", "target", "MED4")
key = ["fam", "unit_id", "experiment_id", "timepoint"]
kept_all = tp.groupby(key, as_index=False).agg(kept=("testable", "any"), order=("timepoint_order", "first"))
dropped_all = kept_all[~kept_all.kept]
kept_all = kept_all[kept_all.kept]
tps = tp[tp["class"] == "stress"]


def fig2_units(f):
    u = UNITS[f]
    u = u[(u["class"] == "stress") & u.testable_either & ~((u.family == "target") & (u.unit_id == DARK))].copy()
    u["grp"] = (~u.called_up).astype(int)
    u["k"] = u.stress_kind.map(kind_rank)
    return u.sort_values(["grp", "k", "strain", "unit_id"])


units2 = {f: fig2_units(f) for f in FAMS}
assert sorted(units2["target"].unit_id) == NODARK_STRESS
assert list(units2["target"][units2["target"].called_up].stress_kind) == ["salt", "nitrogen", "plastic", "plastic"]
for f in FAMS:
    assert set(units2[f].unit_id) <= set(kept_all.unit_id)


def short_tp(exp, t):
    t = str(t)
    m = re.match(r"^(\d+(?:\.\d+)?)\s*(h|min)\b", t)
    if m:
        lab = f"{m.group(1)} {m.group(2)}"
    elif re.match(r"^day \d+$", t):
        lab = t.replace(" ", "\n")
    elif t.startswith("max across"):
        lab = ""
    else:
        lab = t
    tag = [v for k, v in EXP_LABEL.items() if k in exp]
    return "\n".join([x for x in (tag[0] if tag else "", lab) if x])


n_by_unit, n_zero_ticks, platform = {}, [], {}
OMICS = read(MD / "experiments.csv").set_index("experiment_id").omics_type.str.replace("RNASEQ", "RNA-seq").str.lower().str.replace("rna-seq", "RNA-seq").to_dict()
NCOL = 5
LEFT, GAP = 0.62, 0.14
PW = (W - LEFT - 0.05 - (NCOL - 1) * GAP) / NCOL
PH = 0.92
TOP2, HEAD2, TITLE2, XLAB2 = 0.28, 0.26, 0.62, 0.40
PITCH = TITLE2 + PH + XLAB2
grid = []  # (family, row in family, col, unit)
row_count = {}
for f in FAMS:
    u = units2[f]
    r_i = 0
    for g in (0, 1):  # up units on one row, the rest on the next
        part = u[u.grp == g]
        for i, (_, uu) in enumerate(part.iterrows()):
            rr, cc = divmod(i, NCOL)
            grid.append((f, r_i + rr, cc, uu))
        r_i += max(1, math.ceil(len(part) / NCOL))
    row_count[f] = r_i
fig2_h = TOP2 + sum(HEAD2 + row_count[f] * PITCH for f in FAMS) + 0.04
fig = figure(fig2_h)
block_top = {"target": fig2_h - TOP2}
block_top["MED4"] = block_top["target"] - HEAD2 - row_count["target"] * PITCH
def draw_tp(a, f, u, cc):
    """One time-point panel (Fig 2 and Fig S3a)."""
    k = kept_all[(kept_all.fam == f) & (kept_all.unit_id == u.unit_id)].sort_values(["order", "experiment_id"])
    ns_ = set()
    plats = {OMICS[e] for e in k.experiment_id}
    platform[u.unit_id] = "/".join(sorted(plats))
    for j, (_, kk) in enumerate(k.iterrows()):
        rows = tps[(tps.unit_id == u.unit_id) & (tps.experiment_id == kk.experiment_id) & (tps.timepoint == kk.timepoint)]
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
            fr = r.k_hli_changed / n
            if r.k_hli_changed == 0:  # testable, nothing changed: a grey tick at zero, not an empty slot
                a.bar(j, sign * 0.03, width=0.55, color=ZERO, lw=0)
                n_zero_ticks.append((u.unit_id, kk.timepoint, d))
            else:
                a.bar(j, sign * fr, width=0.55, color=colr, lw=0)
            if r.pvalue < ALPHA:
                a.text(j, sign * (fr + 0.03), "*", ha="center", va="bottom" if sign > 0 else "top",
                       fontsize=11, color=INK, fontweight="bold")
    assert len(ns_) == 1, (u.unit_id, ns_)
    n_by_unit[u.unit_id] = ns_.pop()
    a.axhline(0, color=INK, lw=0.6)
    a.text(0.98, 0.02, f"n = {n_by_unit[u.unit_id]}", transform=a.transAxes, ha="right", va="bottom",
           fontsize=FS, color=MUTED)
    a.set_ylim(-1.28, 1.05)  # room under -1 for the n label
    pad = (max(len(k), 2) - len(k)) / 2  # same bar width in panels of 1-2 time points; a lone bar is centred
    a.set_xlim(-0.6 - pad, len(k) - 0.4 + pad)
    a.set_xticks(range(len(k)))
    a.set_xticklabels([short_tp(kk.experiment_id, kk.timepoint) for _, kk in k.iterrows()], linespacing=1.0)
    a.tick_params(axis="x", length=0)
    a.set_yticks([-1, -0.5, 0, 0.5, 1])
    for yv in (-0.5, 0.5, -1, 1):
        a.axhline(yv, color=RULE, lw=0.5, zorder=0)
    if cc == 0:
        a.set_yticklabels(["1", "0.5", "0", "0.5", "1"])
        a.set_ylabel(f"share of {HLI} genes" + "\n← down | up →", linespacing=1.1)
    else:
        a.set_yticklabels([])
    clean_spines(a, keep=("left",))
    if u.mixed:
        call = f"up, p = {sci(u.bh_q_up)}\ndown, p = {sci(u.bh_q_down)}"
    elif u.called_up:
        call = f"up, p = {sci(u.bh_q_up)}"
    elif u.called_down:
        call = f"down, p = {sci(u.bh_q_down)}"
    else:
        call = "not called"
    if not u.testable_up:
        call += ";\nrise not testable"
    a.set_title(textwrap.fill(f"{u.strain} · {CONDITION[u.unit_id]}", 21) + f"\n{call}", fontsize=FS,
                color=INK, loc="left", linespacing=1.15, pad=4)
for f, rr, cc, u in grid:
    x0 = LEFT + cc * (PW + GAP)
    y0 = block_top[f] - HEAD2 - rr * PITCH - TITLE2 - PH
    a = axes_at(fig, x0, y0, PW, PH)
    draw_tp(a, f, u, cc)
for f, txt in (("target", "Strains other than MED4: stress experiments"), ("MED4", MED4_HEAD + ": stress experiments")):
    yh = block_top[f] - 0.04
    fig.text(0.07 / W, yh / fig2_h, txt, ha="left", va="top", fontsize=FS, fontweight="bold", color=INK)
    if f == "MED4":
        fig.add_artist(Line2D([0.07 / W, 1 - 0.05 / W], [(block_top[f] + 0.02) / fig2_h] * 2, color=INK, lw=1.4))
fig.text(0.07 / W, 1 - 0.04 / fig2_h, "n.t. = not testable (too few genes changed)", ha="left", va="top",
         fontsize=FS, color=MUTED)
fig.legend(handles=[Patch(color=UP, label="up"), Patch(color=DOWN, label="down"),
                    Line2D([], [], marker="$*$", color=INK, lw=0, ms=7, label="time point p < 0.05 (uncorrected)")],
           loc="upper right", bbox_to_anchor=(1 - 0.05 / W, 1 - 0.04 / fig2_h), ncol=3, frameon=False,
           handlelength=1.2, columnspacing=1.2, borderaxespad=0)
save_paper_figure(fig, PF / "fig2")  # time points
kept2 = kept_all[kept_all.unit_id.isin(pd.concat([units2[f] for f in FAMS]).unit_id)]
drop2 = dropped_all[dropped_all.unit_id.isin(pd.concat([units2[f] for f in FAMS]).unit_id)]
checks.append(f"Fig 2 ({fig2_h:.2f} in tall): units {[list(units2[f].unit_id) for f in FAMS]}; {len(kept2)} kept "
              f"time points; n per unit {n_by_unit}; time points dropped (neither direction testable): "
              f"{[(r.unit_id, r.timepoint) for _, r in drop2.iterrows()]}; zero ticks {n_zero_ticks}; "
              f"platform per unit {platform}")

# ================================================================= Fig. 3
gs_all = read(D / "gene_scores.csv")
gs_all["strain"] = gs_all.organism.map(strain_of)
gs_all["fam"] = np.where(gs_all.family == "target", "target", "MED4")
gs = gs_all[gs_all.breadth.isin(["pro_only", "shared"])].copy()
STR3 = STRAINS + ["MED4"]
assert sorted(gs[gs.fam == "target"].strain.unique()) == sorted(STRAINS)
assert list(gs[gs.fam == "MED4"].strain.unique()) == ["MED4"]
bd = read(D / "breadth_difference.csv")
bd = bd[(bd.metric == "score") & (bd.comparison == "pro_only minus shared")]
hli_bd = bd[bd.set == "hli"].set_index("strain")
gen_bd = bd[bd.set.str.startswith("genome")].set_index("strain")
avg_key = [s for s in hli_bd.index if s.startswith("average")]
assert len(avg_key) == 1
AVG = avg_key[0]
assert "MED4" not in str(hli_bd.loc[AVG, "strains"]).split(";")
assert sorted(str(hli_bd.loc[AVG, "strains"]).split(";")) == sorted(STRAINS)
means = gs.groupby(["strain", "breadth"]).score.agg(["mean", "size"]).unstack()
for s in STR3:
    h = hli_bd.loc[s]
    assert np.isclose(means.loc[s, ("mean", "pro_only")], h.mean_a) and np.isclose(means.loc[s, ("mean", "shared")], h.mean_b), s
    assert int(means.loc[s, ("size", "pro_only")]) == int(h.n_a) and int(means.loc[s, ("size", "shared")]) == int(h.n_b), s
    assert np.isclose(h.mean_a - h.mean_b, h.difference), s
assert np.isclose(hli_bd.loc[STRAINS, "difference"].mean(), hli_bd.loc[AVG, "difference"])
assert np.isclose(gen_bd.loc[STRAINS, "difference"].mean(), gen_bd.loc[AVG, "difference"])
# MED4 constant dark enters the score under the either-direction rule although up is not testable there.
# Recompute the MED4 means without it from the per-unit shares written by 07 (qc_gene_scores_per_unit.csv).
pu = read(D / "qc_gene_scores_per_unit.csv")
pu_m = pu[pu.organism == "Prochlorococcus MED4"]
assert not UIDX.loc["MED4_constant_dark", "testable_up"]
cd = pu_m[pu_m.unit_id == "MED4_constant_dark"]
assert len(cd) == gs_all[gs_all.fam == "MED4"].shape[0] and (cd.up_share == 0).all()
m4g = gs[gs.fam == "MED4"][["locus_tag", "breadth", "score"]]
full = pu_m.groupby("locus_tag").up_share.mean()
assert np.allclose(m4g.set_index("locus_tag").score, full.reindex(m4g.locus_tag).to_numpy())  # 07 score reproduced
wo_m4 = pu_m[pu_m.unit_id != "MED4_constant_dark"].groupby("locus_tag").up_share.mean()
m4g = m4g.assign(score_wo=m4g.locus_tag.map(wo_m4))
M4_WO = {b: float(m4g[m4g.breadth == b].score_wo.mean()) for b in ("pro_only", "shared")}
M4_WO["difference"] = M4_WO["pro_only"] - M4_WO["shared"]
# values stated by the reviewer, checked against the recomputation (rounded to 3 decimals)
assert {k: round(v, 3) for k, v in M4_WO.items()} == {"pro_only": 0.289, "shared": 0.117, "difference": 0.172}, M4_WO
checks.append(f"MED4 means without constant dark (constant dark up-share 0 for all {len(cd)} MED4 genes): {M4_WO}")
checks.append("Fig 3: per-strain means and n from gene_scores.csv = breadth_difference.csv (hli) for the 5 target "
              "strains and MED4; the file's average lists the 5 target strains only (MED4 excluded) and equals the "
              "mean of their differences, for hli and genome")

# ---- target scores without NATL2A extended darkness (07's `scores`, units = testable target stress units - DARK)
import ast  # noqa: E402
src7 = (A / "analysis/scripts/07_scores_categories.py").read_text(encoding="utf-8")
fn7 = next(n for n in ast.parse(src7).body if isinstance(n, ast.FunctionDef) and n.name == "scores")
tu_all = read(MD / "testable_units.csv")
tu_all["testable_either"] = truthy(tu_all.testable_either)
st_units_t = tu_all[(tu_all.role == "target") & (tu_all["class"] == "stress") & tu_all.testable_either]
ns_nd = {"pd": pd, "stress_units": st_units_t[st_units_t.unit_id != DARK]}
exec(compile(ast.Module(body=[fn7], type_ignores=[]), "07_scores_categories.py:scores", "exec"), ns_nd)
gcalls_all = read(D / "gene_calls.csv")
gcalls_all["kept_gene_level"] = truthy(gcalls_all.kept_gene_level)
sc_nd, _ = ns_nd["scores"](gcalls_all[gcalls_all.role == "target"])
sc_nd = sc_nd.set_index("locus_tag")
wdg = read(EV / "wd_gene_scores.csv").set_index("locus_tag")
assert set(wdg.index) == set(sc_nd.index) and np.allclose(wdg.score, sc_nd.loc[wdg.index, "score"])
tmask = gs_all.fam == "target"
gs_all.loc[tmask, "score"] = gs_all.loc[tmask, "locus_tag"].map(sc_nd.score)
gs_all.loc[tmask, "units_used"] = gs_all.loc[tmask, "locus_tag"].map(sc_nd.units_used)
assert gs_all.loc[tmask, "score"].notna().all()
gs = gs_all[gs_all.breadth.isin(["pro_only", "shared"])].copy()
means = gs.groupby(["strain", "breadth"]).score.agg(["mean", "size"]).unstack()
wsd = read(EV / "wd_scores_difference.csv")
wsd = wsd[wsd.variant == "without darkness"].set_index("strain")

# genome scores from genome_unit_cells.csv (same per-gene score: mean over stress units of n_up / n_measured);
# breadth labels and the gene set (non-hli, non-kind-B, in a Cyanorak group) from qc_genome_scores.csv
gcl = read(D / "genome_unit_cells.csv")
gcl = gcl[(gcl["class"] == "stress") & (gcl.n_measured > 0)]
gq = read(D / "qc_genome_scores.csv")
gq = gq[~truthy(gq.is_hli_or_kindB) & gq.breadth.isin(["pro_only", "shared"]) & (gq.organism != "Prochlorococcus MED4")]


def genome_scores(drop=None):
    c_ = gcl if drop is None else gcl[gcl.unit_id != drop]
    sh_ = (c_.n_up / c_.n_measured).groupby([c_.organism, c_.locus_tag]).mean().rename("score").reset_index()
    return gq[["organism", "locus_tag", "breadth"]].merge(sh_, on=["organism", "locus_tag"], how="inner")


g_with = genome_scores()
chk_ = gq.merge(g_with, on=["organism", "locus_tag"], suffixes=("", "_new"))
assert len(chk_) == len(gq) and np.allclose(chk_.score, chk_.score_new), "genome_unit_cells do not reproduce 07 scores"
g_nd = genome_scores(DARK)
for s_ in STRAINS:  # with darkness, the recomputed genome difference equals breadth_difference.csv
    d_ = g_with[g_with.organism.map(strain_of) == s_]
    assert np.isclose(d_[d_.breadth == "pro_only"].score.mean() - d_[d_.breadth == "shared"].score.mean(),
                      read(D / "breadth_difference.csv").query("metric == 'score' and comparison == 'pro_only minus shared' "
                                                               "and set.str.startswith('genome') and strain == @s_").difference.item()), s_
rows_sd = []
for set_, df_ in (("hli", gs[gs.fam == "target"]), ("genome", g_nd.assign(strain=g_nd.organism.map(strain_of)))):
    for s_ in STRAINS:
        d_ = df_[df_.strain == s_]
        a_, b_ = d_[d_.breadth == "pro_only"].score, d_[d_.breadth == "shared"].score
        rows_sd.append(dict(set=set_, strain=s_, n_pro=len(a_), mean_pro=a_.mean(), n_conserved=len(b_),
                            mean_conserved=b_.mean(), difference=a_.mean() - b_.mean()))
sd = pd.DataFrame(rows_sd)
for set_ in ("hli", "genome"):
    rows_sd.append(dict(set=set_, strain=f"average over {len(STRAINS)} strains (equal weight)",
                        difference=sd[sd.set == set_].difference.mean()))
sd = pd.DataFrame(rows_sd)
for _, r_ in sd[(sd.set == "hli") & sd.strain.isin(STRAINS)].iterrows():
    w_ = wsd.loc[r_.strain]
    assert (r_.n_pro, r_.n_conserved) == (int(w_.n_pro), int(w_.n_conserved)) and np.isclose(r_.difference, w_.difference)
assert np.isclose(sd[(sd.set == "hli") & ~sd.strain.isin(STRAINS)].difference.item(),
                  wsd.loc[f"average over {len(STRAINS)} strains (equal weight)", "difference"])
sd.to_csv(EV / "fig_nodark_scores_difference.csv", index=False, encoding="utf-8")
sd = read(EV / "fig_nodark_scores_difference.csv")
# replace the target values used by Fig S2a/b; MED4 stays from breadth_difference.csv
for set_, tbl in (("hli", hli_bd), ("genome", gen_bd)):
    for _, r_ in sd[sd.set == set_].iterrows():
        key_ = AVG if r_.strain.startswith("average") else r_.strain
        tbl.loc[key_, "difference"] = r_.difference
checks.append("Fig S2 without darkness (fig_nodark_scores_difference.csv):\n  " + "\n  ".join(
    f"{r_.set} {r_.strain}: {r_.difference:.4f}" for _, r_ in sd.iterrows()))

ann = {}
for s in STR3:
    fam = "MED4" if s == "MED4" else "target"
    used = sorted(set(";".join(gs[gs.strain == s].units_used.unique()).split(";")))
    nkept = int(kept_all[(kept_all.fam == fam) & kept_all.unit_id.isin(used)].shape[0])
    kinds = sorted({str(UIDX.loc[x, "stress_kind"]) for x in used}, key=kind_rank)
    ann[s] = (", ".join(kind_name(k) for k in kinds), nkept, len(used))

# ---- Synechococcus reference scores (panel c only). The score function is taken from 07_scores_categories.py
# (its source, not a copy): 07 runs KG queries at import, so only the `scores` definition is executed here.
import ast  # noqa: E402
src7 = (A / "analysis/scripts/07_scores_categories.py").read_text(encoding="utf-8")
fn = next(n for n in ast.parse(src7).body if isinstance(n, ast.FunctionDef) and n.name == "scores")
tu_all = read(MD / "testable_units.csv")
tu_all["testable_either"] = truthy(tu_all.testable_either)
syn_units = tu_all[(tu_all.role == "synechococcus") & (tu_all["class"] == "stress") & tu_all.testable_either]
ns7 = {"pd": pd, "stress_units": syn_units}
exec(compile(ast.Module(body=[fn], type_ignores=[]), "07_scores_categories.py:scores", "exec"), ns7)
gcalls = read(D / "gene_calls.csv")
gcalls["kept_gene_level"] = truthy(gcalls.kept_gene_level)
syn_calls = gcalls[gcalls.organism.str.startswith("Synechococcus")]
syn_sc, syn_per = ns7["scores"](syn_calls)
cells_all = read(D / "gene_unit_cells.csv")
syn_cells = cells_all[cells_all.organism.str.startswith("Synechococcus")]
SYN = sorted(syn_cells.organism.map(lambda o: o.replace("Synechococcus ", "")).unique(), key=lambda x: x != "WH8102")
# the calls used agree with gene_unit_cells (n_up / n_down per gene x unit)
chk = syn_per.merge(syn_cells[["locus_tag", "unit_id", "n_up", "n_down", "n_measured", "cell"]], on=["locus_tag", "unit_id"],
                    suffixes=("", "_cells"))
assert len(chk) == len(syn_per) and (chk.n_up == chk.n_up_cells).all() and (chk.n_down == chk.n_down_cells).all() \
    and (chk.n_measured == chk.n_measured_cells).all(), chk
expected = {"SYNW0616": ("down", 0.0), "SYNW2180": ("mixed", 0.5), "SYNW0330": ("not_changed", 0.0),
            "SYNW1833": ("not_changed", 0.0)}  # stated by the researcher, checked here
for t, (cl_, sc_) in expected.items():
    assert chk.loc[chk.locus_tag == t, "cell"].item() == cl_, t
    assert np.isclose(syn_sc.loc[syn_sc.locus_tag == t, "score"].item(), sc_), t
syn_genes = syn_cells.drop_duplicates("locus_tag")[["locus_tag", "organism", "group_id", "copies_in_strain"]]
syn_out = syn_genes.merge(syn_sc[["locus_tag", "score", "units_used"]], on="locus_tag", how="left")
syn_out = syn_out.rename(columns={"copies_in_strain": "copies"}).sort_values(["organism", "group_id", "locus_tag"])
syn = read(D / "synechococcus_reference_scores.csv")  # approved file, read only; the figure reads it
assert syn[["locus_tag", "copies"]].equals(syn_out[["locus_tag", "copies"]].reset_index(drop=True)) and \
    np.allclose(syn.score.fillna(-1), syn_out.score.fillna(-1).to_numpy())
syn["strain"] = syn.organism.str.replace("Synechococcus ", "", regex=False)
assert syn[syn.strain != "WH8102"].score.isna().all()
checks.append(f"Synechococcus scores (07 `scores` on gene_calls, units {list(syn_units.unit_id)}): "
              f"{syn[['locus_tag', 'strain', 'group_id', 'copies', 'score']].to_dict('records')}; calls match "
              f"gene_unit_cells; expected WH8102 cells and scores confirmed")

# ---- layout: a and b on top (rows aligned), c full width below
ROW3 = 0.47
SLOT = {s: i for i, s in enumerate(STRAINS)}
SLOT[AVG] = len(STRAINS)
SLOT["MED4"] = len(STRAINS) + 1
N3 = len(SLOT)
# panel c sizes
gcell = read(D / "gene_unit_cells.csv")
gcell = gcell[gcell.organism.str.startswith("Prochlorococcus")].drop_duplicates("locus_tag").copy()
N_PRO = gcell.organism.nunique()
gcell["gkey"] = gcell.group_id.fillna("no group")
carry = gcell.groupby("gkey").agg(n_strains=("organism", "nunique"), n_genes=("locus_tag", "size"),
                                  coa=("core_or_accessory", lambda x: ";".join(sorted(set(x.dropna())))),
                                  breadth=("breadth", "first"))
gs_all["gkey"] = gs_all.group_id.fillna("no group")
assert set(gs_all.gkey) <= set(carry.index)
groups_sh = carry[(carry.breadth == "shared") & (carry.index != "no group")]
groups_po = carry[(carry.breadth == "pro_only") & (carry.index != "no group")]
assert len(groups_sh) + len(groups_po) == gs_all.group_id.nunique()
assert set(syn.group_id) <= set(groups_sh.index), set(syn.group_id)  # Synechococcus genes only in shared groups
order_c = lambda df: df.sort_values(["n_strains", "n_genes"], ascending=False).index.tolist()  # noqa: E731
sec_c = [(f"conserved (also in {r'$\it{Synechococcus}$'}/{r'$\it{Cyanobium}$'})", order_c(groups_sh)),
         (SPEC, order_c(groups_po)), ("no Cyanorak group", ["no group"])]
rows_c = []
for t, gl in sec_c:
    rows_c.append(("H", t))
    rows_c += [("G", g) for g in gl]
ROWC = 0.150
C_H = len(rows_c) * ROWC
C_BOT = 0.12
C_TOP = C_BOT + C_H
AB_BOT = C_TOP + 1.58          # a/b axes bottom (room for c's column headers and a/b x-labels)
AB_TOP = AB_BOT + ROW3 * N3
fig3_h = AB_TOP + 0.42
LEG_Y = (AB_TOP + 0.10) / fig3_h
fig = figure(fig3_h)
LA, WA = 1.62, 2.00
LB, WB = LA + WA + 1.40, 2.05
axa = axes_at(fig, LA, AB_BOT, WA, ROW3 * N3)
axb = axes_at(fig, LB, AB_BOT, WB, ROW3 * N3)
rng = np.random.default_rng(7)
for s in STR3:
    i = SLOT[s]
    po, sh = means.loc[s, ("mean", "pro_only")], means.loc[s, ("mean", "shared")]
    for b, off in (("pro_only", -0.17), ("shared", 0.17)):
        g = gs[(gs.strain == s) & (gs.breadth == b)].score.to_numpy()
        axa.scatter(g, i + off + rng.uniform(-0.07, 0.07, len(g)), s=7, color=MUTED, alpha=0.55, lw=0, zorder=1)
    axa.plot([sh, po], [i, i], color=INK, lw=1.0, zorder=2)
    axa.scatter([po], [i], s=40, color=INK, zorder=3, lw=0)
    axa.scatter([sh], [i], s=40, facecolor="white", edgecolor=INK, lw=1.2, zorder=3)
    nk = ann[s][1]
    kinds = ann[s][0] if s != "MED4" else f"{ann[s][2]} stress experiments,\n{len(ann[s][0].split(', '))} kinds of stress"
    name = "MED4 (reference)" if s == "MED4" else s
    axa.text(-0.06, i, f"{name}\n{kinds}\n{nk} time point{'s' if nk != 1 else ''}",
             transform=axa.get_yaxis_transform(), ha="right", va="center", fontsize=FS, color=INK, linespacing=1.1)
for a_ in (axa, axb):
    a_.axhline(SLOT["MED4"] - 0.5, color=INK, lw=1.4, xmin=-0.02, clip_on=False)
axb.axhline(SLOT[AVG] - 0.5, color=MUTED, lw=0.6)
axa.set_ylim(N3 - 0.5, -0.5)
axa.set_xlim(-0.04, 1.04)
axa.set_yticks([])
axa.set_xticks([0, 0.25, 0.5, 0.75, 1])
axa.set_xticklabels(["0", "0.25", "0.5", "0.75", "1"])
axa.set_xlabel("gene score (share of time points up)")
for xv in (0.25, 0.5, 0.75, 1):
    axa.axvline(xv, color=RULE, lw=0.5, zorder=0)
clean_spines(axa, keep=("bottom",))
axa.legend(handles=[Line2D([], [], marker="o", color=INK, lw=0, ms=6, label=f"{SPEC} mean"),
                    Line2D([], [], marker="o", markerfacecolor="white", markeredgecolor=INK, lw=0, ms=6,
                           label="conserved mean"),
                    Line2D([], [], marker="o", color=MUTED, alpha=0.55, lw=0, ms=3, label="one gene")],
           loc="lower left", bbox_to_anchor=(0.22 / W, LEG_Y), bbox_transform=fig.transFigure, ncol=3,
           frameon=False, handlelength=0.8, columnspacing=0.5, handletextpad=0.3, borderaxespad=0)

labs = {s: s for s in STRAINS}
labs[AVG] = f"{len(STRAINS)}-strain average"
labs["MED4"] = "MED4 (reference)"
for s in STRAINS + [AVG, "MED4"]:
    i = SLOT[s]
    h, g = hli_bd.loc[s, "difference"], gen_bd.loc[s, "difference"]
    axb.plot([g, h], [i, i], color=RULE, lw=1.0, zorder=1)
    axb.scatter([h], [i], s=40, color=INK, zorder=3, lw=0)
    axb.scatter([g], [i], s=40, marker="^", facecolor="white", edgecolor=INK, lw=1.1, zorder=3)
    if s == AVG:
        axb.text(h + 0.035, i, f"{h:.2f}", ha="left", va="center", fontsize=FS, color=INK)
        axb.text(g - 0.035, i, f"{g:.3f}".replace("-", "−"), ha="right", va="center", fontsize=FS, color=INK)
axb.axvline(0, color=INK, lw=0.6)
axb.set_ylim(N3 - 0.5, -0.5)
order_b = sorted(SLOT, key=SLOT.get)
axb.set_yticks([SLOT[s] for s in order_b])
axb.set_yticklabels([labs[s] for s in order_b])
axb.tick_params(axis="y", length=0)
axb.set_xlim(-0.27, 0.75)
axb.set_xticks([-0.2, 0, 0.2, 0.4, 0.6])
axb.set_xticklabels(["−0.2", "0", "0.2", "0.4", "0.6"])
axb.set_xlabel("difference in mean score\n" + f"({SPEC} − conserved)", linespacing=1.1)
clean_spines(axb, keep=("bottom",))
axb.legend(handles=[Line2D([], [], marker="o", color=INK, lw=0, ms=6, label=f"{HLI} genes"),
                    Line2D([], [], marker="^", markerfacecolor="white", markeredgecolor=INK, lw=0, ms=6,
                           label=f"genome (non-{HLI})")],
           loc="lower left", bbox_to_anchor=((LB - 0.90) / W, LEG_Y), bbox_transform=fig.transFigure, ncol=2,
           frameon=False, handlelength=0.8, columnspacing=0.8, handletextpad=0.3, borderaxespad=0)
panel_letter(fig, 0.02, 0.05, "a")
panel_letter(fig, LB - 1.05, 0.05, "b")

# ---- panel c: dot matrix, hli Cyanorak groups x strains
cell = gs_all.groupby(["gkey", "strain"]).agg(n=("locus_tag", "size"), copies=("copies_in_strain", "max"),
                                                score=("score", "mean")).reset_index()
grp_cells = cell[cell.gkey != "no group"]
assert (grp_cells.n == grp_cells.copies).all(), grp_cells[grp_cells.n != grp_cells.copies]
per_strain = cell.groupby("strain").n.sum()
gs_count = gs_all.groupby("strain").size()
assert per_strain.sort_index().equals(gs_count.sort_index()), (per_strain, gs_count)
checks.append(f"Fig 3c: dot counts per strain = hli genes per strain in gene_scores.csv {per_strain.to_dict()}; "
              f"grouped dot counts = copies_in_strain; {N_PRO} Prochlorococcus strains in gene_unit_cells")
COLX = {s: i for i, s in enumerate(STRAINS)}
COLX["MED4"] = len(STRAINS) + 0.6
for j, s_ in enumerate(SYN):
    COLX[s_] = COLX["MED4"] + 1.2 + j
CM_L, CM_STEP = 1.55, 0.33
CM_STEP = CM_STEP * (max(COLX.values()) + 1 - (len(STRAINS) - 5)) / (max(COLX.values()) + 1)  # rerun: keep panel c at its approved (5-strain) width when STRAINS grows
CM_W = CM_STEP * (max(COLX.values()) + 1)
axc = axes_at(fig, CM_L, C_BOT, CM_W, C_H)
axc.set_xlim(-0.5, max(COLX.values()) + 0.5)
axc.set_ylim(len(rows_c) - 0.5, -0.5)
axc.axis("off")
cmap = LinearSegmentedColormap.from_list("purples_from_025", plt.get_cmap("Purples")(np.linspace(0.25, 1, 256)))
norm = Normalize(0, 1)
SIZE = 11.0  # marker area (pt^2) per copy
cy = lambda slot: C_BOT + C_H * (1 - (slot + 0.5) / len(rows_c))  # noqa: E731
ANN_X1, ANN_X2 = CM_L + CM_W + 0.05, CM_L + CM_W + 1.05
for slot, (kd, obj) in enumerate(rows_c):
    yy = cy(slot) / fig3_h
    if kd == "H":
        fig.text(0.12 / W, yy, obj, ha="left", va="center", fontsize=FS, fontweight="bold", color=INK)
        if slot > 0:
            fig.add_artist(Line2D([0.12 / W, (ANN_X2 + 0.58) / W], [(cy(slot) + ROWC / 2) / fig3_h] * 2,
                                  color=MUTED, lw=0.6))
        continue
    fig.text((CM_L - 0.05) / W, yy, obj.replace("cyanorak:", ""), ha="right", va="center", fontsize=FS, color=INK)
    c = cell[cell.gkey == obj]
    for _, cc_ in c.iterrows():
        axc.scatter([COLX[cc_.strain]], [slot], s=SIZE * cc_.n, color=cmap(norm(cc_.score)), edgecolor=INK,
                    lw=0.5, zorder=3, clip_on=False)
    for _, sg in syn[syn.group_id == obj].groupby("strain"):
        n_ = len(sg)
        assert (sg.copies == n_).all(), (obj, sg)
        if sg.score.notna().all():
            axc.scatter([COLX[sg.strain.iloc[0]]], [slot], s=SIZE * n_, color=cmap(norm(sg.score.mean())),
                        edgecolor=INK, lw=0.5, zorder=3, clip_on=False)
        else:  # no stress experiment: copy number only
            axc.scatter([COLX[sg.strain.iloc[0]]], [slot], s=SIZE * n_, facecolor="white", edgecolor=INK,
                        lw=0.8, zorder=3, clip_on=False)
    cr = carry.loc[obj]
    fig.text(ANN_X1 / W, yy, f"{int(cr.n_strains)}", ha="left", va="center", fontsize=FS, color=INK)
    fig.text(ANN_X2 / W, yy, cr.coa if cr.coa else "–", ha="left", va="center", fontsize=FS,
             color=INK if cr.coa else MUTED)
for s, x in COLX.items():
    axc.text(x - 0.15, -0.75, s, ha="left", va="bottom", fontsize=FS, color=INK, rotation=45,
             rotation_mode="anchor")
axc.axvline((COLX["MED4"] + len(STRAINS) - 1) / 2, color=INK, lw=1.4, ymax=1.02, clip_on=False)
axc.axvline((COLX["MED4"] + COLX[SYN[0]]) / 2, color=INK, lw=1.4, ymax=1.02, clip_on=False)
axc.text(COLX[SYN[0]] + 0.55, -4.4, r"$\it{Synechococcus}$" + "\n(reference)", ha="left", va="bottom",
         fontsize=FS, color=INK, linespacing=1.1)
axc.text(COLX["MED4"] - 0.4, -4.4, "MED4\n(reference)", ha="left", va="bottom", fontsize=FS, color=INK,
         linespacing=1.1)
axc.text(-0.4, -4.4, "strains other than MED4", ha="left", va="bottom", fontsize=FS, color=INK)
fig.text(ANN_X1 / W, (C_TOP + 0.05) / fig3_h, PRO + f"\nstrains (of {N_PRO})", ha="left", va="bottom", fontsize=FS,
         color=INK, linespacing=1.0)
fig.text(ANN_X2 / W, (C_TOP + 0.05) / fig3_h, "core /\naccessory", ha="left", va="bottom", fontsize=FS,
         color=INK, linespacing=1.0)
panel_letter(fig, 0.02, fig3_h - C_TOP - 0.40, "c")
# colour bar and size key, right of the annotations
cax = axes_at(fig, ANN_X2 + 0.66, C_BOT + C_H - 1.75, 0.12, 1.5)
cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax)
cb.set_ticks([0, 0.5, 1])
cb.outline.set_linewidth(0.5)
cb.set_label("mean gene score\n(share of time points up)", fontsize=FS, linespacing=1.1)
cmax = int(cell.n.max())
size_vals = sorted({1, 2, 4, cmax})
sk = axes_at(fig, ANN_X2 + 0.68, C_BOT + 0.05, 0.75, 0.22 * (len(size_vals) + 2) + 0.40)
sk.axis("off")
sk.set_xlim(0, 1)
sk.set_ylim(len(size_vals) + 1.8, -1.6)
sk.text(0, -1.1, "copies\nin strain", ha="left", va="center", fontsize=FS, color=INK, linespacing=1.0)
for j, v in enumerate(size_vals):
    sk.scatter([0.15], [j], s=SIZE * v, color=NC, edgecolor=INK, lw=0.5, clip_on=False)
    sk.text(0.45, j, str(v), ha="left", va="center", fontsize=FS, color=INK)
sk.scatter([0.15], [len(size_vals) + 0.6], s=SIZE, facecolor="white", edgecolor=INK, lw=0.8, clip_on=False)
sk.text(0.35, len(size_vals) + 0.6, "no stress\nexperiment", ha="left", va="center", fontsize=FS, color=INK,
        linespacing=1.0)
save_paper_figure(fig, PF / "figS2")  # gene scores (supplementary)
lightest = to_hex(cmap(0.0))
checks.append(f"Fig S1 ({fig3_h:.2f} in tall) annotations (kinds, kept time points, units): {ann}; panel c rows "
              f"{[o for k, o in rows_c if k == 'G']}; lightest violet (score 0) {lightest}; max copies {cmax}")

# ================================================================= Fig. 3 (new): ortholog group x condition
# Source: gene_unit_cells.csv (one row per gene x unit). A cell counts when the unit is testable (either
# direction) and the gene's cell is measured: up / down / mixed / not_changed. not_measured and not_testable
# are left out. Mixed counts toward up and toward down in panel a, toward up in panel b (as the gene score).
CALLED = ["up", "down", "mixed", "not_changed"]
gu = read(D / "gene_unit_cells.csv")
gu = gu[truthy(gu.unit_testable_either) & gu["class"].isin(["stress", "not_stress"])].copy()
gu["gkey"] = gu.group_id.fillna("no group")
gu["kind"] = np.where(gu["class"] == "stress", gu.stress_kind.astype(str), "not_stress")
gu = gu[gu.cell.isin(CALLED)]
gu = gu[~((gu.role == "target") & (gu.unit_id == DARK))]  # NATL2A extended darkness left out (Fig S3)
BLOCKS = {  # block -> (row filter, column order)
    "target": (gu.role == "target", ["salt", "nitrogen", "iron", "phosphorus", "plastic", "DNA_damage", "not_stress"]),
    "MED4": (gu.role == "reference_MED4", ["salt", "darkness", "nitrogen", "iron", "CO2_limitation", "more_light",
                                            "not_stress"]),
    "WH8102": ((gu.role == "synechococcus") & (gu.organism == "Synechococcus WH8102") & (gu["class"] == "stress"),
               ["phosphorus"]),
}
# the columns cover every kind present in each block (nothing dropped silently)
for b, (m, cols) in BLOCKS.items():
    assert set(gu[m].kind) == set(cols), (b, set(gu[m].kind), cols)
assert set(gu[BLOCKS["WH8102"][0]].unit_id) == {"WH8102_phosphorus"}


def tally(df):
    n_up, n_dn, n_mx = int((df.cell == "up").sum()), int((df.cell == "down").sum()), int((df.cell == "mixed").sum())
    n = len(df)
    return dict(n_cells=n, n_up=n_up, n_down=n_dn, n_mixed=n_mx, n_not_changed=n - n_up - n_dn - n_mx,
                share_up=(n_up + n_mx) / n if n else np.nan, share_down=(n_dn + n_mx) / n if n else np.nan,
                n_units=df.unit_id.nunique(), n_genes=df.locus_tag.nunique(), strains=";".join(sorted(
                    df.organism.str.split(" ").str[1].unique())))


TAG = {g: ("–" if g == "no group" else "shared" if carry.loc[g, "breadth"] == "shared" else carry.loc[g, "coa"])
       for g in carry.index}
GROUPS3 = [o for k, o in rows_c if k == "G"]
rows_og = []
for b, (m, cols) in BLOCKS.items():
    sub = gu[m]
    for g in GROUPS3:
        for col in cols:
            d = sub[(sub.gkey == g) & (sub.kind == col)]
            if len(d):
                rows_og.append(dict(panel="a", block=b, group=g, tag=TAG[g], column=col, **tally(d)))
    # reconcile: every counted cell of the block lands in exactly one column
    assert sum(r["n_cells"] for r in rows_og if r["panel"] == "a" and r["block"] == b) == len(sub), b
tg = gu[BLOCKS["target"][0]]
for g in GROUPS3:
    for col, d in (("stress (all kinds)", tg[(tg.gkey == g) & (tg["class"] == "stress")]),
                   ("not stress", tg[(tg.gkey == g) & (tg["class"] == "not_stress")])):
        if len(d):
            rows_og.append(dict(panel="b", block="target", group=g, tag=TAG[g], column=col, **tally(d)))
og = pd.DataFrame(rows_og)
# panel b: do the strains behind the stress and the not-stress side overlap?
og["strains_overlap"] = pd.Series(pd.NA, index=og.index, dtype="boolean")
for g in GROUPS3:
    sb_ = og[(og.panel == "b") & (og.group == g)]
    if set(sb_.column) == {"stress (all kinds)", "not stress"}:
        ss = [set(sb_.loc[sb_.column == c, "strains"].item().split(";")) for c in ("stress (all kinds)", "not stress")]
        og.loc[sb_.index, "strains_overlap"] = bool(ss[0] & ss[1])
pa_t = og[(og.panel == "a") & (og.block == "target")]
pb = og[og.panel == "b"]
for g in GROUPS3:  # panel b stress n = sum of the stress-kind columns of panel a; not stress = the panel-a column
    st_cols = pa_t[(pa_t.group == g) & (pa_t.column != "not_stress")]
    sb = pb[(pb.group == g) & (pb.column == "stress (all kinds)")]
    if len(sb):
        assert sb.n_cells.item() == st_cols.n_cells.sum() and sb.n_up.item() == st_cols.n_up.sum() \
            and sb.n_mixed.item() == st_cols.n_mixed.sum(), g
# totals reconcile with gene_unit_cells.csv (testable stress + not-stress units, measured cells)
src = read(D / "gene_unit_cells.csv")
src = src[truthy(src.unit_testable_either) & src["class"].isin(["stress", "not_stress"]) & src.cell.isin(CALLED)
          & ~((src.role == "target") & (src.unit_id == DARK))]
n_src_target = int((src.role == "target").sum())
assert og[(og.panel == "a") & (og.block == "target")].n_cells.sum() == n_src_target
assert pb.n_cells.sum() == n_src_target
# group shares without darkness = evaluation/data/wd_group_shares.csv
wgs = read(EV / "wd_group_shares.csv").set_index("group")
for g in GROUPS3:
    sb = pb[(pb.group == g) & (pb.column == "stress (all kinds)")]
    w_ = wgs.loc[g]
    assert (sb.n_cells.item(), sb.n_up.item(), sb.n_mixed.item()) == (int(w_.n_without), int(w_.up_without),
                                                                      int(w_.mixed_without)), g
og.to_csv(EV / "fig_nodark_og_summary.csv", index=False, encoding="utf-8")
og = read(EV / "fig_nodark_og_summary.csv")  # the figure reads the file
checks.append(f"og_stress_summary.csv: {len(og)} rows; target cells {n_src_target} reconcile with gene_unit_cells; "
              f"MED4 cells {int(og[(og.panel == 'a') & (og.block == 'MED4')].n_cells.sum())}, WH8102 cells "
              f"{int(og[(og.panel == 'a') & (og.block == 'WH8102')].n_cells.sum())}")
# strains behind each target stress kind (for the caption)
kind_strains = tg[tg["class"] == "stress"].groupby("kind").organism.apply(
    lambda x: sorted(x.str.split(" ").str[1].unique())).to_dict()
checks.append(f"target stress kinds and their strains: {kind_strains}")

# ---- layout
COLNAME = {"salt": "salt", "darkness": "darkness", "nitrogen": "nitrogen", "iron": "iron",
           "phosphorus": "phosphorus", "plastic": "plastic", "not_stress": "not stress",
           "CO2_limitation": "CO₂ limitation", "more_light": "more light", "DNA_damage": "DNA damage"}  # DNA damage: column added on the KG alpha.10 rerun
XPOS = {}
x = 0.0
for b, (m, cols) in BLOCKS.items():
    for col in cols:
        if col == "not_stress":
            x += 0.5
        XPOS[(b, col)] = x
        x += 1
    x += 0.7
XMAX = max(XPOS.values())
ROW4 = 0.19
rows4 = rows_c
N4 = len(rows4)
TOP4 = 0.46 + 0.98            # legend strip + block labels + rotated column labels
# panel c (breadth x stress summary) sits under panels a and b
# rows: ("H", heading) or (block, breadth, subset); blocks: target pooled, MIT9313 alone, MED4 pooled
BS_ROWS = [("H", "Strains other than MED4, pooled"), ("target", "pro_only", None), ("target", "pro_only", "core"),
           ("target", "pro_only", "accessory"), ("target", "shared", None),
           ("H", "MIT9313 only (stress and not-stress experiments)"), ("MIT9313", "pro_only", None), ("MIT9313", "shared", None),
           ("H", "MED4 (reference)"), ("MED4", "pro_only", None), ("MED4", "shared", None)]
C4_ROW = 0.16
C4_H = len(BS_ROWS) * C4_ROW + 0.34
C4_BOT = 0.55
BOT4 = C4_BOT + C4_H + 0.78
fig4_h = TOP4 + N4 * ROW4 + BOT4
fig = figure(fig4_h)
M_L, UNIT = 1.80, 0.215
M_W = UNIT * (XMAX + 1)
axm = axes_at(fig, M_L, BOT4, M_W, N4 * ROW4)
axm.set_xlim(-0.5, XMAX + 0.5)
axm.set_ylim(N4 - 0.5, -0.5)
axm.axis("off")
HALF = 0.42  # bar half-height (row units) for a share of 1
BW = 0.55
for slot, (kd, obj) in enumerate(rows4):
    yy = (BOT4 + N4 * ROW4 * (1 - (slot + 0.5) / N4)) / fig4_h
    if kd == "H":
        fig.text(0.10 / W, yy, obj, ha="left", va="center", fontsize=FS, fontweight="bold", color=INK)
        if slot > 0:
            axm.axhline(slot - 0.5, color=MUTED, lw=0.6, xmin=-0.35, xmax=1.0, clip_on=False)
        continue
    fig.text((M_L - 0.72) / W, yy, obj.replace("cyanorak:", ""), ha="right", va="center", fontsize=FS, color=INK)
    fig.text((M_L - 0.67) / W, yy, TAG_LABEL.get(TAG[obj], TAG[obj]), ha="left", va="center", fontsize=FS,
             color=INK if TAG[obj] != "–" else MUTED)
    for _, r in og[(og.panel == "a") & (og.group == obj)].iterrows():
        xc = XPOS[(r.block, r.column)]
        axm.plot([xc - 0.4, xc + 0.4], [slot, slot], color=MUTED, lw=0.8, zorder=1)
        if r.share_up > 0:
            axm.bar(xc, -r.share_up * HALF, bottom=slot, width=BW, color=UP, lw=0, zorder=2)
        if r.share_down > 0:
            axm.bar(xc, r.share_down * HALF, bottom=slot, width=BW, color=DOWN, lw=0, zorder=2)
# dividers between blocks and before not-stress columns
for b, (m, cols) in BLOCKS.items():
    if "not_stress" in cols:
        xd = XPOS[(b, "not_stress")] - 0.75
        axm.axvline(xd, color=MUTED, lw=0.6, ymin=0, ymax=1.0)
xs = [XPOS[("target", "not_stress")] + 0.85, XPOS[("MED4", "not_stress")] + 0.85]
for xd in xs:
    axm.axvline(xd, color=INK, lw=1.4, ymin=0, ymax=1.0)
for (b, col), xc in XPOS.items():
    axm.text(xc - 0.2, -0.75, COLNAME[col], ha="left", va="bottom", fontsize=FS, color=INK, rotation=45,
             rotation_mode="anchor")
BLK_Y = -0.5 - 0.70 / ROW4
axm.text(XPOS[("target", "salt")] - 0.4, BLK_Y, "Strains other\nthan MED4", ha="left", va="bottom", fontsize=FS,
         fontweight="bold", color=INK)
axm.text(XPOS[("MED4", "salt")] - 0.4, BLK_Y, "MED4\n(reference)", ha="left", va="bottom", fontsize=FS,
         fontweight="bold", color=INK, linespacing=1.05)
axm.text(XPOS[("WH8102", "phosphorus")] - 0.4, BLK_Y, r"$\it{Syn.}$ WH8102" + "\n(reference)", ha="left",
         va="bottom", fontsize=FS, fontweight="bold", color=INK, linespacing=1.05)
panel_letter(fig, 0.02, 0.05, "a")

# panel b
B_L = M_L + M_W + 0.30
B_W = W - B_L - 0.30
axq = axes_at(fig, B_L, BOT4, B_W, N4 * ROW4)
no_overlap = []
# genome baseline without NATL2A darkness, from genome_unit_cells.csv (same cell rule)
gbc = read(D / "genome_unit_cells.csv")
gbc = gbc[(gbc.gene_set == "genome") & gbc.cell.isin(CALLED) & (gbc.unit_id != DARK)]
gb_rows = []
for side, cls in (("stress", "stress"), ("not stress", "not_stress")):
    d_ = gbc[gbc["class"] == cls]
    gb_rows.append(dict(scope="pooled", strain="all target strains", side=side, **tally(d_)))
    for org_, e_ in d_.groupby("organism"):
        gb_rows.append(dict(scope="per strain", strain=strain_of(org_), side=side, **tally(e_)))
gbl = pd.DataFrame(gb_rows).drop(columns=["strains"])
assert np.isclose(gbl[(gbl.scope == "pooled") & (gbl.side == "stress")].share_up.item(), wgs.genome_rate_without.iloc[0])
gbl.to_csv(EV / "fig_nodark_genome_baseline.csv", index=False, encoding="utf-8")
gbl = read(EV / "fig_nodark_genome_baseline.csv")
bl = gbl[gbl.scope == "pooled"].set_index("side").share_up
for side, ls in (("stress", "-"), ("not stress", (0, (3, 2)))):
    axq.axvline(bl[side], color=MUTED, lw=0.8, ls=ls, zorder=0.5)
axq.set_ylim(N4 - 0.5, -0.5)
axq.set_xlim(-0.08, 1.07)  # room for the larger not-stress ring at 0 and 1
for slot, (kd, obj) in enumerate(rows4):
    if kd == "H":
        if slot > 0:
            axq.axhline(slot - 0.5, color=MUTED, lw=0.6)
        continue
    st_ = pb[(pb.group == obj) & (pb.column == "stress (all kinds)")]
    ns_ = pb[(pb.group == obj) & (pb.column == "not stress")]
    xs_ = [v.share_up.item() for v in (st_, ns_) if len(v)]
    if len(xs_) == 2:
        axq.plot(xs_, [slot, slot], color=RULE, lw=1.0, zorder=1)
    if len(ns_):
        axq.scatter([ns_.share_up.item()], [slot], s=62, facecolor="white", edgecolor=INK, lw=1.0, zorder=3)
    if len(st_):  # smaller filled dot in front: a tie shows as a dot inside the ring
        axq.scatter([st_.share_up.item()], [slot], s=16, color=INK, lw=0, zorder=4)
    if len(ns_) and not bool(ns_.strains_overlap.item()):
        axq.text(1.11, slot, "≠", ha="left", va="center", fontsize=FS, color=INK, clip_on=False)
        no_overlap.append(obj.replace("cyanorak:", ""))
for xv in (0.25, 0.5, 0.75, 1):
    axq.axvline(xv, color=RULE, lw=0.5, zorder=0)
axq.set_yticks([])
axq.set_xticks([0, 0.5, 1])
axq.set_xticklabels(["0", "0.5", "1"])
axq.set_xlabel("share of genes up\n(gene–experiment pairs)", linespacing=1.1)
clean_spines(axq, keep=("bottom",))
fig.text((B_L + 0.16) / W, (BOT4 + N4 * ROW4 + 0.06) / fig4_h, "stress vs\nnot stress", ha="left", va="bottom",
         fontsize=FS, fontweight="bold", color=INK, linespacing=1.05)
panel_letter(fig, B_L - 0.08, TOP4 - 0.30, "b")
fig.legend(handles=[Patch(color=UP, label="share up"), Patch(color=DOWN, label="share down"),
                    Line2D([], [], marker="o", color=INK, lw=0, ms=3.5, label=f"{HLI}, stress"),
                    Line2D([], [], marker="o", markerfacecolor="white", markeredgecolor=INK, lw=0, ms=7,
                           label=f"{HLI}, not stress"),
                    Line2D([], [], color=MUTED, lw=0.8, label=f"all non-{HLI} genes, stress"),
                    Line2D([], [], color=MUTED, lw=0.8, ls=(0, (3, 2)), label=f"all non-{HLI} genes, not stress")],
           loc="upper right", bbox_to_anchor=(1 - 0.05 / W, 1 - 0.04 / fig4_h), ncol=3, frameon=False,
           handlelength=1.0, columnspacing=1.0, handletextpad=0.4, borderaxespad=0)
# ---- panel c: Prochlorococcus-only vs shared, stress vs not stress (same cell rule as panel b)
gg = gu[gu.group_id.notna() & gu.breadth.isin(["pro_only", "shared"])]
gg = gg.assign(strain=gg.organism.str.split(" ").str[1])


def bsel(role, breadth, subset=None, cls=None, strain=None, unit=None, drop_unit=None):
    d_ = gg[(gg.role == role) & (gg.breadth == breadth)]
    if subset:
        d_ = d_[d_.core_or_accessory == subset]
    if cls:
        d_ = d_[d_["class"] == cls]
    if strain:
        d_ = d_[d_.strain == strain]
    if unit:
        d_ = d_[d_.unit_id == unit]
    if drop_unit:
        d_ = d_[d_.unit_id != drop_unit]
    return d_


SIDES = (("stress", "stress"), ("not stress", "not_stress"))
SUBS = (("pro_only", None), ("pro_only", "core"), ("pro_only", "accessory"), ("shared", None))
bs_rows = []
for role, block in (("target", "target"), ("reference_MED4", "MED4")):
    for br_, sub_ in SUBS:
        for side, cls in SIDES:
            bs_rows.append(dict(scope="pooled", block=block, strain="all", breadth=br_, subset=sub_ or "all", side=side,
                                **tally(bsel(role, br_, sub_, cls))))
for st_ in sorted(gg[gg.role == "target"].strain.unique()):
    for br_, sub_ in SUBS:
        for side, cls in SIDES:
            d_ = bsel("target", br_, sub_, cls, strain=st_)
            if len(d_):
                bs_rows.append(dict(scope="per strain", block="target", strain=st_, breadth=br_, subset=sub_ or "all",
                                    side=side, **tally(d_)))
CD = "MED4_constant_dark"
for br_, sub_ in SUBS:
    bs_rows.append(dict(scope="MED4 without constant dark", block="MED4", strain="MED4", breadth=br_,
                        subset=sub_ or "all", side="stress", **tally(bsel("reference_MED4", br_, sub_, "stress", drop_unit=CD))))
    bs_rows.append(dict(scope="MED4 constant dark only", block="MED4", strain="MED4", breadth=br_, subset=sub_ or "all",
                        side="stress", **tally(bsel("reference_MED4", br_, sub_, "stress", unit=CD))))
    for u_ in sorted(gg[(gg.role == "reference_MED4") & (gg["class"] == "not_stress")].unit_id.unique()):
        bs_rows.append(dict(scope=f"MED4 per unit: {u_}", block="MED4", strain="MED4", breadth=br_, subset=sub_ or "all",
                            side="not stress", **tally(bsel("reference_MED4", br_, sub_, "not_stress", unit=u_))))
bs = pd.DataFrame(bs_rows)
# reconcile: target pooled = per-group sums in og_stress_summary.csv (panel b); per-strain rows sum to pooled
pbs = og[og.panel == "b"].copy()
pbs["side"] = np.where(pbs.column == "not stress", "not stress", "stress")
TAGSETS = {("pro_only", "all"): {"core", "accessory"}, ("pro_only", "core"): {"core"},
           ("pro_only", "accessory"): {"accessory"}, ("shared", "all"): {"shared"}}
for _, r in bs[(bs.scope == "pooled") & (bs.block == "target")].iterrows():
    ref = pbs[pbs.tag.isin(TAGSETS[(r.breadth, r.subset)]) & (pbs.side == r.side)]
    assert (int(ref.n_cells.sum()), int(ref.n_up.sum()), int(ref.n_mixed.sum())) == (r.n_cells, r.n_up, r.n_mixed), r
    per = bs[(bs.scope == "per strain") & (bs.breadth == r.breadth) & (bs.subset == r.subset) & (bs.side == r.side)]
    assert (per.n_cells.sum(), per.n_up.sum(), per.n_mixed.sum()) == (r.n_cells, r.n_up, r.n_mixed), r
med_pool = bs[(bs.scope == "pooled") & (bs.block == "MED4")].set_index(["breadth", "subset", "side"])
for _, r in bs[bs.scope == "MED4 without constant dark"].iterrows():
    cd_ = bs[(bs.scope == "MED4 constant dark only") & (bs.breadth == r.breadth) & (bs.subset == r.subset)].iloc[0]
    assert r.n_cells + cd_.n_cells == med_pool.loc[(r.breadth, r.subset, "stress"), "n_cells"]
for (br_, sub_), g_ in bs[bs.scope.str.startswith("MED4 per unit")].groupby(["breadth", "subset"]):
    assert g_.n_cells.sum() == med_pool.loc[(br_, sub_, "not stress"), "n_cells"]
assert bs[(bs.scope == "pooled") & (bs.block == "MED4") & (bs.subset == "all")].n_cells.sum() == \
    og[(og.panel == "a") & (og.block == "MED4")].n_cells.sum()
w3c = read(EV / "wd_fig3c_rows.csv")
w3c = w3c[w3c.variant == "without darkness"].set_index("row")
for row_, (br_, sub_) in {"Prochlorococcus-specific": ("pro_only", "all"), "Prochlorococcus core": ("pro_only", "core"),
                          "Prochlorococcus accessory": ("pro_only", "accessory"), "conserved": ("shared", "all")}.items():
    r_ = bs[(bs.scope == "pooled") & (bs.block == "target") & (bs.breadth == br_) & (bs.subset == sub_) &
            (bs.side == "stress")].iloc[0]
    assert (r_.n_cells, r_.n_up, r_.n_mixed) == (int(w3c.loc[row_, "n_cells"]), int(w3c.loc[row_, "n_up"]),
                                                 int(w3c.loc[row_, "n_mixed"])), row_
bs.to_csv(EV / "fig_nodark_breadth_stress.csv", index=False, encoding="utf-8")
bs = read(EV / "fig_nodark_breadth_stress.csv")
bs["subset"] = bs.subset.fillna("all")


def bs_get(block, br_, sub_):
    if block == "MIT9313":
        q_ = bs[(bs.scope == "per strain") & (bs.strain == "MIT9313")]
    else:
        q_ = bs[(bs.scope == "pooled") & (bs.block == block)]
    return q_[(q_.breadth == br_) & (q_.subset == (sub_ or "all"))].set_index("side")


blf = gbl
GLINE = {"target": blf[blf.scope == "pooled"].set_index("side").share_up,
         "MIT9313": blf[(blf.scope == "per strain") & (blf.strain == "MIT9313")].set_index("side").share_up}
C4_L, C4_W = B_L, B_W  # same x scale and width as panel b
NR = len(BS_ROWS)
axs = axes_at(fig, C4_L, C4_BOT, C4_W, NR * C4_ROW)
axs.set_ylim(NR - 0.5, -0.5)
axs.set_xlim(-0.08, 1.07)
for xv in (0.25, 0.5, 0.75, 1):
    axs.axvline(xv, color=RULE, lw=0.5, zorder=0)
NAME = {"pro_only": SPEC, "shared": CONS}
X_LAB, X_SH, X_NS, X_NN = C4_L - 1.62, C4_L - 1.55, C4_L - 0.82, C4_L - 0.42
blocks_y = {}
for i, row in enumerate(BS_ROWS):
    yy = (C4_BOT + NR * C4_ROW * (1 - (i + 0.5) / NR)) / fig4_h
    if row[0] == "H":
        fig.text(0.30 / W, yy, row[1], ha="left", va="center", fontsize=FS, fontweight="bold", color=INK)
        if i > 0:
            axs.axhline(i - 0.5, color=INK, lw=1.4, xmin=-4.2, clip_on=False)
        continue
    block, br_, sub_ = row
    blocks_y.setdefault(block, []).append(i)
    sel = bs_get(block, br_, sub_)
    st_v, ns_v = sel.loc["stress"], sel.loc["not stress"]
    if ns_v.n_cells and st_v.n_cells:
        axs.plot([st_v.share_up, ns_v.share_up], [i, i], color=RULE, lw=1.0, zorder=1)
    if ns_v.n_cells:
        axs.scatter([ns_v.share_up], [i], s=62, facecolor="white", edgecolor=INK, lw=1.0, zorder=3)
    if st_v.n_cells:
        axs.scatter([st_v.share_up], [i], s=16, color=INK, lw=0, zorder=4)
    lab = NAME[br_] if not sub_ else f"{PRO_SHORT} {sub_}"
    fig.text(X_LAB / W, yy, lab, ha="right", va="center", fontsize=FS, color=INK if not sub_ else MUTED)
    fig.text(X_SH / W, yy, f"{st_v.share_up:.2f} / {ns_v.share_up:.2f}", ha="left", va="center", fontsize=FS,
             color=INK)
    fig.text(X_NS / W, yy, f"{int(st_v.n_cells)}", ha="left", va="center", fontsize=FS, color=INK)
    fig.text(X_NN / W, yy, f"{int(ns_v.n_cells)}", ha="left", va="center", fontsize=FS, color=INK)
for block, ys in blocks_y.items():  # genome lines where a baseline exists (target pooled, MIT9313)
    if block in GLINE:
        for side, ls in (("stress", "-"), ("not stress", (0, (3, 2)))):
            axs.plot([GLINE[block][side]] * 2, [min(ys) - 0.5, max(ys) + 0.5], color=MUTED, lw=0.8, ls=ls, zorder=0.5)
hy4 = (C4_BOT + NR * C4_ROW + 0.04) / fig4_h
fig.text(X_SH / W, hy4, "share up\nstress / not", ha="left", va="bottom", fontsize=FS, color=MUTED, linespacing=1.0)
fig.text(X_NS / W, hy4, "n\nstress", ha="left", va="bottom", fontsize=FS, color=MUTED, linespacing=1.0)
fig.text(X_NN / W, hy4, "n not\nstress", ha="left", va="bottom", fontsize=FS, color=MUTED, linespacing=1.0)
fig.text(0.30 / W, hy4 + 0.30 / fig4_h, f"{SPEC} vs conserved {HLI} genes, stress vs not stress", ha="left",
         va="bottom", fontsize=FS, fontweight="bold", color=INK)
axs.set_yticks([])
axs.set_xticks([0, 0.5, 1])
axs.set_xticklabels(["0", "0.5", "1"])
axs.set_xlabel("share of genes up\n(gene–experiment pairs)", linespacing=1.1)
clean_spines(axs, keep=("bottom",))
panel_letter(fig, 0.02, fig4_h - hy4 * fig4_h - 0.42, "c")
save_paper_figure(fig, PF / "fig3")  # ortholog groups and breadth
checks.append("fig_nodark_breadth_stress.csv:\n  " + "\n  ".join(
    f"{r.scope} | {r.block} {r.strain} {r.breadth} {r.subset} {r.side}: "
    + (f"{r.share_up:.3f} ({r.n_up + r.n_mixed}/{r.n_cells})" if r.n_cells else "no cells") for _, r in bs.iterrows()))
cmp_rows = []
for g in GROUPS3:
    st_ = pb[(pb.group == g) & (pb.column == "stress (all kinds)")]
    ns_ = pb[(pb.group == g) & (pb.column == "not stress")]
    cmp_rows.append((g.replace("cyanorak:", ""), TAG[g],
                     f"{st_.share_up.item():.2f} (n={int(st_.n_cells.item())})" if len(st_) else "–",
                     f"{ns_.share_up.item():.2f} (n={int(ns_.n_cells.item())})" if len(ns_) else "–",
                     ("higher under stress" if len(st_) and len(ns_) and st_.share_up.item() > ns_.share_up.item()
                      else "not higher" if len(st_) and len(ns_) else "no comparison")))
checks.append(f"Fig 4 panel b: genome baseline (pooled) {bl.to_dict()}; rows marked as no strain overlap: {no_overlap}")
checks.append(f"Fig 4 ({fig4_h:.2f} in tall) panel b, group: stress up share vs not-stress up share:\n  "
              + "\n  ".join(" | ".join(r) for r in cmp_rows))

# ================================================================= Fig. 1: the methods checks (controls)
from matplotlib.patches import Rectangle  # noqa: E402
ctl = read(MD / "control_med4_light_onset.csv")
ctl = ctl[truthy(ctl.in_check)].copy()
ctl["testable"] = truthy(ctl.testable)
ctl["called"] = truthy(ctl.called)
COND_ORDER = ["MED4_light_blue", "MED4_light_white13", "MED4_light_white55", "MED4_light_red"]
assert sorted(ctl.unit_id.unique()) == sorted(COND_ORDER)
COND_LABEL = {"MED4_light_blue": "blue", "MED4_light_white13": "white 13", "MED4_light_white55": "white 55",
              "MED4_light_red": "red"}
v_test, v_up, verdict = (ctl.verdict_testable_up.unique(), ctl.verdict_called_up.unique(), ctl.verdict.unique())
assert len(v_test) == len(v_up) == len(verdict) == 1
v_test, v_up, verdict = int(v_test[0]), int(v_up[0]), str(verdict[0])
up_rows = ctl[ctl.direction == "up"].set_index("unit_id")
assert v_test == int(up_rows.testable.sum()) and v_up == int((up_rows.testable & up_rows.called).sum())
n_cond = len(COND_ORDER)

mk = read(MD / "marker_checks.csv")
mgc = read(MD / "marker_gene_calls.csv")
mk_rows = mk[((mk.role == "target") & (mk["class"] == "stress")) | (mk.marker_status.isin(["pass", "fail_removed_from_unit"]) & (mk.role == "synechococcus"))].copy()
mk_rows = mk_rows[mk_rows.unit_id.notna() & (mk_rows.unit_id != DARK)]  # no unit: NATL2A axenic darkness; DARK: Fig S3


def marker_calls(exp, kept_tps):
    g = mgc[(mgc.experiment_id == exp) & mgc.timepoint.isin(kept_tps)]
    out = {}
    for name in dict.fromkeys(g.marker_name):  # file order
        c = set(g[g.marker_name == name].call)
        if c <= {"not_measured"}:
            out[name] = "not_measured"
        elif "up" in c and "down" in c:
            out[name] = "mixed"
        elif "up" in c:
            out[name] = "up"
        elif "down" in c:
            out[name] = "down"
        else:
            out[name] = "not_changed"
    return out


MK = []
for _, r in mk_rows.iterrows():
    d = dict(exp=r.experiment_id, unit=r.unit_id, org=strain_of(r.organism).replace("Synechococcus ", ""),
             role=r.role, status=r.marker_status, set_=r.marker_set, calls={})
    if r.marker_status in ("pass", "fail_removed_from_unit"):
        d["calls"] = marker_calls(r.experiment_id, str(r.kept_timepoints).split(";"))
        ups = sorted(k for k, v in d["calls"].items() if v in ("up", "mixed"))
        meas = [k for k, v in d["calls"].items() if v != "not_measured"]
        assert ups == sorted(str(r.names_up).split(";")), (r.experiment_id, ups, r.names_up)
        assert len(meas) == int(r.n_names_measured) and len(d["calls"]) == int(r.n_names), r.experiment_id
        assert len(ups) == int(r.n_names_up)
        d.update(k=len(ups), n=len(meas), passed=bool(r["pass"]))
    MK.append(d)


def mk_label(d):
    if d["unit"] == "MIT0604_DNA_damage":
        return "MIT0604 · " + ("UV" if "_uv_" in d["exp"] else "mitomycin C") + (" (removed)" if d["status"].startswith("fail") else "")  # "(removed)" only when the marker check failed
    tag = [v for k_, v in EXP_LABEL.items() if k_ in d["exp"]]
    base = f"{d['org']} · {CONDITION.get(d['unit'], d['unit'])}" if d["unit"] in CONDITION else \
        f"{d['org']} · phosphorus stress"
    return base + (f" ({tag[0]})" if tag else "")


def mk_order(d):
    grp = 0 if d["status"] == "pass" and d["role"] == "target" else 1 if d["status"].startswith("fail") else \
        2 if d["role"] == "target" else 3
    kind = UIDX.loc[d["unit"], "stress_kind"] if d["unit"] in UIDX.index else "phosphorus"
    return (grp, kind_rank(kind), d["org"], d["exp"])


MK = sorted(MK, key=mk_order)
c_units = list(units2["target"].sort_values(["k", "strain"]).unit_id) if False else None
# panel c columns: the 8 testable target stress units in the test figure's order, then the 6 not-stress units
st_rows = [o for k_, o in rows1 if k_ == "U" and o.family == "target" and o["class"] == "stress" and o.testable_either]
ns_rows = [o for k_, o in rows1 if k_ == "U" and o.family == "target" and o["class"] == "not_stress"]
assert sorted(o.unit_id for o in st_rows) == NODARK_STRESS and len(ns_rows) == len(fisher["not_stress_units"])
C_COLS = [o.unit_id for o in st_rows] + [o.unit_id for o in ns_rows]
C_SETS = [("hli", f"{HLI} (the test)"), ("ribosomal_proteins", "ribosomal proteins\n(negative control)"),
          ("chaperones", "chaperones"), ("oxidative_stress", "oxidative stress"), ("photosystem_II", "photosystem II")]
csx = cs[cs.family == "target"].copy()
for c_ in ["called_up", "called_down", "mixed", "testable_up", "testable_down"]:
    csx[c_] = truthy(csx[c_])
hl = UNITS["target"].assign(set_name="hli")
allsets = pd.concat([csx, hl[csx.columns.intersection(hl.columns)]], ignore_index=True).set_index(["set_name", "unit_id"])
assert set(s_ for s_, _ in C_SETS) <= set(allsets.index.get_level_values(0))


def word(r):
    if not r.testable_up and not r.testable_down:
        return "n.t."
    if r.called_up and r.called_down:
        return "both"
    if r.called_up:
        return "up"
    if r.called_down:
        return "down"
    return "–"


# ---- layout
TOPL = 0.34
A_H, A_LBL = 1.05, 0.55
B_ROW = 0.205
C_ROW = 0.27
C_LBL = 1.55
fig_h1 = TOPL + 0.30 + A_H + A_LBL + 0.30 + 0.20 + len(MK) * B_ROW + 0.25 + 0.15 + C_LBL + len(C_SETS) * C_ROW + 0.10
fig = figure(fig_h1)
y = fig_h1 - TOPL - 0.30
# panel a
A_L, A_W = 0.75, 4.2
axc_ = axes_at(fig, A_L, y - A_H, A_W, A_H)
for j, uid in enumerate(COND_ORDER):
    for d_, sign, colr in (("up", 1, UP), ("down", -1, DOWN)):
        r = ctl[(ctl.unit_id == uid) & (ctl.direction == d_)].iloc[0]
        f = r.k_hli_changed / r.n_hli_in_background
        tst = bool(r.testable)  # testability per direction
        if not tst:  # not testable: outlined, hatched bar if anything changed; nothing otherwise
            if r.k_hli_changed > 0:
                axc_.bar(j, sign * f, width=0.5, facecolor="white", edgecolor=INK, lw=0.6, hatch="////")
        elif r.k_hli_changed == 0:
            axc_.bar(j, sign * 0.03, width=0.5, color=ZERO, lw=0)
        else:
            axc_.bar(j, sign * f, width=0.5, color=colr, lw=0)
    ru = up_rows.loc[uid]
    sub = (f"p = {sci(ru.bh_q)}" if ru.testable else
           f"not testable\n({int(ru.n_changed)} genes up,\n{int(ru.k_hli_changed)} {HLI})")
    axc_.text(j, -1.22, f"{COND_LABEL[uid]}\n{sub}", ha="center", va="top", fontsize=FS, color=INK, linespacing=1.05)
n_med4 = int(ctl.n_hli_in_background.unique()[0])
axc_.axhline(0, color=INK, lw=0.6)
axc_.set_ylim(-1.05, 1.05)
axc_.set_xlim(-0.6, n_cond - 0.4)
axc_.set_xticks([])
axc_.set_yticks([-1, -0.5, 0, 0.5, 1])
axc_.set_yticklabels(["1", "0.5", "0", "0.5", "1"])
for yv in (-0.5, 0.5, -1, 1):
    axc_.axhline(yv, color=RULE, lw=0.5, zorder=0)
axc_.set_ylabel(f"share of {HLI} genes" + "\n← down | up →", linespacing=1.1)
clean_spines(axc_, keep=("left",))
axc_.text(n_cond - 0.45, 0.98, f"n = {n_med4}", ha="right", va="top", fontsize=FS, color=MUTED)
fig.text((A_L) / W, (y + 0.08) / fig_h1, "Positive control: MED4, 45 min light after dark", ha="left", va="bottom",
         fontsize=FS, fontweight="bold", color=INK)
fig.text((A_L + A_W + 0.35) / W, (y - A_H / 2) / fig_h1,
         f"testable: {v_test} of {n_cond}\nup: {v_up} of {v_test}\nrule: at least 3 testable\nand at least 3 up\n"
         f"result: {verdict}", ha="left", va="center", fontsize=FS, color=INK, linespacing=1.15)
panel_letter(fig, 0.02, TOPL + 0.02, "a")
y = y - A_H - A_LBL - 0.30
# panel b
panel_letter(fig, 0.02, fig_h1 - y - 0.05, "b")
fig.text(0.30 / W, y / fig_h1, "Stress markers (per experiment)", ha="left", va="bottom", fontsize=FS,
         fontweight="bold", color=INK)
LB_R, KX, ST_X, MK_X, MK_STEP = 2.55, 2.63, 3.30, 3.85, 0.46
y -= 0.10
fig.text(KX / W, y / fig_h1, "up", ha="left", va="top", fontsize=FS, color=MUTED)
fig.text(ST_X / W, y / fig_h1, "result", ha="left", va="top", fontsize=FS, color=MUTED)
fig.text(MK_X / W, y / fig_h1, "marker genes (by name)", ha="left", va="top", fontsize=FS, color=MUTED)
y -= 0.20
GLY = {"up": UP, "down": DOWN, "not_changed": NC}
prev = None
for d in MK:
    grp = mk_order(d)[0]
    if prev is not None and grp != prev and grp == 3:
        fig.add_artist(Line2D([0.30 / W, 1 - 0.05 / W], [(y + B_ROW * 0.15) / fig_h1] * 2, color=INK, lw=1.4))
        y -= 0.06
    prev = grp
    yy = (y - B_ROW / 2) / fig_h1
    lab = mk_label(d) + (" (reference)" if d["role"] == "synechococcus" else "")
    fig.text(LB_R / W, yy, lab, ha="right", va="center", fontsize=FS, color=INK)
    if d["calls"]:
        fig.text(KX / W, yy, f"{d['k']} of {d['n']}", ha="left", va="center", fontsize=FS, color=INK)
        res = "pass" if d["passed"] else "fail"
        fig.text(ST_X / W, yy, res, ha="left", va="center", fontsize=FS, color=INK)
        for i, (name, call) in enumerate(d["calls"].items()):
            x0 = MK_X if i == 0 else x_next
            gw, gh = 0.085, 0.085
            box_y = y - B_ROW / 2 - gh / 2
            if call == "mixed":
                fig.add_artist(Rectangle((x0 / W, box_y / fig_h1), gw / 2 / W, gh / fig_h1, color=UP, lw=0))
                fig.add_artist(Rectangle(((x0 + gw / 2) / W, box_y / fig_h1), gw / 2 / W, gh / fig_h1, color=DOWN, lw=0))
            elif call == "not_measured":
                fig.add_artist(Rectangle((x0 / W, box_y / fig_h1), gw / W, gh / fig_h1, facecolor="white",
                                         edgecolor=INK, lw=0.6))
            else:
                fig.add_artist(Rectangle((x0 / W, box_y / fig_h1), gw / W, gh / fig_h1, color=GLY[call], lw=0))
            t_ = fig.text((x0 + gw + 0.03) / W, yy, name, ha="left", va="center", fontsize=FS, color=INK,
                          style="italic")
            # next marker starts after this name's measured width (no overlap whatever the name length)
            x_next = x0 + gw + 0.03 + t_.get_window_extent(fig.canvas.get_renderer()).width / fig.dpi + 0.07
    else:
        fig.text(ST_X / W, yy, "no marker set", ha="left", va="center", fontsize=FS, color=MUTED)
    y -= B_ROW
y -= 0.25
# panel c
panel_letter(fig, 0.02, fig_h1 - y - 0.05, "c")
fig.text(0.30 / W, y / fig_h1, "Comparison gene sets in strains other than MED4 (call per experiment)", ha="left", va="bottom",
         fontsize=FS, fontweight="bold", color=INK)
y -= 0.15
CC_L, CC_STEP = 1.75, 0.37
XC = {u: i + (0.6 if i >= len(st_rows) else 0) for i, u in enumerate(C_COLS)}
top_c = y - 0.12
for u, xi in XC.items():
    xc = CC_L + xi * CC_STEP + CC_STEP / 2
    fig.text((xc + 0.05) / W, (top_c - len(C_SETS) * C_ROW - 0.06) / fig_h1, UIDX.loc[u, "label"], ha="right",
             va="top", fontsize=FS, color=INK, rotation=40, rotation_mode="anchor")
for xd, lw_ in ((CC_L + (len(st_rows) + 0.3) * CC_STEP, 1.4),):
    fig.add_artist(Line2D([xd / W] * 2, [(top_c - len(C_SETS) * C_ROW) / fig_h1, (top_c + 0.02) / fig_h1],
                          color=INK, lw=lw_))
fig.text((CC_L + len(st_rows) * CC_STEP / 2) / W, (y - 0.02) / fig_h1, "testable stress experiments", ha="center",
         va="top", fontsize=FS, color=MUTED)
fig.text((CC_L + (len(st_rows) + 0.6 + len(ns_rows) / 2) * CC_STEP) / W, (y - 0.02) / fig_h1,
         "not-stress experiments", ha="center", va="top", fontsize=FS, color=MUTED)
calls_c = {}
for i, (sname, slab) in enumerate(C_SETS):
    yc = top_c - (i + 0.5) * C_ROW
    fig.text((CC_L - 0.08) / W, yc / fig_h1, slab, ha="right", va="center", fontsize=FS, color=INK, linespacing=1.0)
    if i == 0:
        fig.add_artist(Line2D([0.30 / W, (CC_L + (len(C_COLS) + 0.6) * CC_STEP) / W],
                              [(top_c - C_ROW) / fig_h1] * 2, color=MUTED, lw=0.6))
    for u, xi in XC.items():
        r = allsets.loc[(sname, u)]
        w_ = word(r)
        calls_c[(sname, u)] = w_
        xc = CC_L + xi * CC_STEP + CC_STEP / 2
        fig.text(xc / W, (yc + 0.035) / fig_h1, w_, ha="center", va="center", fontsize=FS,
                 color=INK if w_ not in ("–", "n.t.") else MUTED)
        bw, bh = 0.24, 0.035
        by = (yc - 0.095) / fig_h1
        if w_ == "both":
            fig.add_artist(Rectangle(((xc - bw / 2) / W, by), bw / 2 / W, bh / fig_h1, color=UP, lw=0))
            fig.add_artist(Rectangle((xc / W, by), bw / 2 / W, bh / fig_h1, color=DOWN, lw=0))
        elif w_ in ("up", "down"):
            fig.add_artist(Rectangle(((xc - bw / 2) / W, by), bw / W, bh / fig_h1, color=UP if w_ == "up" else DOWN,
                                     lw=0))
fig.legend(handles=[Patch(color=UP, label="up"), Patch(color=DOWN, label="down"),
                    Patch(color=NC, label="not changed"),
                    Patch(facecolor="white", edgecolor=INK, lw=0.6, label="not measured"),
                    Patch(facecolor="white", edgecolor=INK, lw=0.6, hatch="////", label="not testable")],
           loc="upper right", bbox_to_anchor=(1 - 0.05 / W, 1 - 0.04 / fig_h1), ncol=5, frameon=False,
           handlelength=1.0, columnspacing=1.0, handletextpad=0.4, borderaxespad=0)
save_paper_figure(fig, PF / "figS1")  # the methods checks (supplementary)
checks.append(f"Fig 1 (controls, {fig_h1:.2f} in tall): positive control testable {v_test} of {n_cond}, up {v_up}, "
              f"verdict {verdict}; up q {up_rows.bh_q.to_dict()}; red up n_changed {int(up_rows.loc['MED4_light_red', 'n_changed'])}, "
              f"hli {int(up_rows.loc['MED4_light_red', 'k_hli_changed'])}; markers "
              + "; ".join(f"{mk_label(d)}: {d['status']} {d.get('k', '')}/{d.get('n', '')} {d['calls']}" for d in MK)
              + f"; comparison-set calls {calls_c}")

# ================================================================= Fig. S3: NATL2A extended darkness, set aside
ud = UNITS["target"].set_index("unit_id").loc[DARK]
ud = ud.copy()
ud["unit_id"] = DARK
sens = read(D / "sensitivity_checks.csv")
sens = sens[(sens.unit_id == DARK) & sens.check.str.startswith("e:")].set_index("direction")
assert np.isclose(sens.loc["up", "main_q"], ud.bh_q_up) and np.isclose(sens.loc["down", "main_q"], ud.bh_q_down)
S3_NOTE = ("Controls on a 13:11 light:dark cycle were sampled in their light period (1, 5 and 13 h after expected "
           "sunrise);\n" f"{HLI} genes in the controls follow a daily rhythm (Biller et al. 2018).\n"
           "p in the panel a header and in panel b is the corrected p.")
s3_h = 0.64 + 0.66 + 1.30 + 0.86
fig = figure(s3_h)
fig.text(0.10 / W, 1 - 0.06 / s3_h, S3_NOTE, ha="left", va="top", fontsize=FS, color=INK, linespacing=1.2)
ya = 0.80
a = axes_at(fig, 0.62, ya, 1.75, 1.30)
draw_tp(a, "target", ud, 0)
panel_letter(fig, 0.02, 0.52, "a")
# panel b: the hli set call, coculture experiment (planned) and the axenic re-read (sensitivity check)
B3_L, B3_W = 4.45, 2.55
ab = axes_at(fig, B3_L, ya + 0.35, B3_W, 0.80)
rows_s3 = [("with the heterotroph (planned)", ud.bh_q_up, ud.called_up, ud.bh_q_down, ud.called_down),
           ("without the heterotroph", sens.loc["up", "check_q"], truthy(pd.Series([sens.loc["up", "check_called"]]))[0],
            sens.loc["down", "check_q"], truthy(pd.Series([sens.loc["down", "check_called"]]))[0])]
for i, (lab, qu, cu, qd, cdn) in enumerate(rows_s3):
    for q, called, sign, colr in ((qu, cu, 1, UP), (qd, cdn, -1, DOWN)):
        v = -math.log10(q)
        if v > 0:
            ab.barh(i, sign * min(v, CAP), height=0.55, color=colr if called else NC, lw=0)
        if v > 6:  # long bar: value inside, at its end
            ab.text(sign * (min(v, CAP) - 0.4), i, f"p = {sci(q)}", ha="right" if sign > 0 else "left", va="center",
                    fontsize=FS, color="white")
        else:
            ab.text(sign * (max(min(v, CAP), Q_LINE) + 0.4), i, f"p = {sci(q)}", ha="left" if sign > 0 else "right",
                    va="center", fontsize=FS, color=INK)
    fig.text((B3_L - 0.05) / W, (ya + 0.35 + 0.80 * (1 - (i + 0.5) / 2)) / s3_h, lab, ha="right", va="center",
             fontsize=FS, color=INK)
for xv in (Q_LINE, -Q_LINE):
    ab.axvline(xv, color=INK, lw=0.6, ls=(0, (3, 2)))
ab.axvline(0, color=INK, lw=0.6)
ab.set_ylim(1.5, -0.5)
ab.set_xlim(-CAP - 1.0, CAP + 1.0)
ab.set_xticks([-15, -10, -5, 0, 5, 10, 15])
ab.set_xticklabels([f"≥{abs(t)}" if abs(t) == CAP else str(abs(t)) for t in [-15, -10, -5, 0, 5, 10, 15]])
ab.set_yticks([])
clean_spines(ab, keep=("bottom",))
ab.set_xlabel("−log₁₀ corrected p (down ← | → up)")
fig.text((B3_L - 1.15) / W, (ya + 0.35 + 0.80 + 0.12) / s3_h, f"{HLI} genes as a set, NATL2A extended darkness",
         ha="left", va="bottom", fontsize=FS, fontweight="bold", color=INK)
panel_letter(fig, B3_L - 1.40, s3_h - (ya + 0.35 + 0.80 + 0.30), "b")
fig.legend(handles=[Patch(color=UP, label="up"), Patch(color=DOWN, label="down"), Patch(color=NC, label="not called"),
                    Line2D([], [], marker="$*$", color=INK, lw=0, ms=7, label="time point p < 0.05 (uncorrected)"),
                    Line2D([], [], color=ZERO, lw=2.5, label=f"grey tick = tested, no {HLI} gene changed")],
           loc="lower right", bbox_to_anchor=(1 - 0.05 / W, 0.04 / s3_h), ncol=3, frameon=False,
           handlelength=1.0, columnspacing=1.0, handletextpad=0.4, borderaxespad=0)
save_paper_figure(fig, PF / "figS3")  # NATL2A extended darkness, set aside
checks.append(f"Fig S3: coculture up {ud.bh_q_up:.3g}, down {ud.bh_q_down:.3g}; axenic up "
              f"{sens.loc['up', 'check_q']:.3g} ({sens.loc['up', 'check_called']}), down "
              f"{sens.loc['down', 'check_q']:.3g} ({sens.loc['down', 'check_called']})")

# ================================================================= Fig. 4: conceptual summary (schematic)
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon as MPolygon  # noqa: E402
# numbers read from the data
bsn = read(EV / "fig_nodark_breadth_stress.csv")
bsn["subset"] = bsn.subset.fillna("all")
sel_ = bsn[(bsn.scope == "pooled") & (bsn.block == "target") & (bsn.side == "stress") & (bsn.subset == "all")]
SH_SPEC = float(sel_[sel_.breadth == "pro_only"].share_up.item())
SH_CONS = float(sel_[sel_.breadth == "shared"].share_up.item())
gbn = read(EV / "fig_nodark_genome_baseline.csv")
SH_GEN = float(gbn[(gbn.scope == "pooled") & (gbn.side == "stress")].share_up.item())
P_ND = float(read(EV / "wd_fisher.csv").set_index("variant").loc["without NATL2A darkness", "p_one_sided"])
w3c_ = read(EV / "wd_fig3c_rows.csv").set_index(["row", "variant"])
assert np.isclose(SH_SPEC, w3c_.loc[("Prochlorococcus-specific", "without darkness"), "share_up"])
assert np.isclose(SH_CONS, w3c_.loc[("conserved", "without darkness"), "share_up"])
# the grouping of conditions agrees with the unit calls; urea carries the not-stress rise; ribosomal down only
# beside nitrogen deprivation among the rises; the MED4 light control passed
# Units and kinds are derived from the unit calls (KG alpha.10 rerun); the drawn labels are checked against them below.
cu_ = uc.set_index("unit_id")
RAISED = [u_ for u_ in NODARK_STRESS if cu_.loc[u_, "called_up"]]
NOT_RAISED = [u_ for u_ in NODARK_STRESS if not cu_.loc[u_, "called_up"]]
assert cu_.loc["MIT9313_N_source", "called_up"]
assert sorted(RAISED + NOT_RAISED) == NODARK_STRESS
assert [x["unit_id"] for x in fisher["fragility"]["not_stress_units_called_up"]] == ["MIT9313_N_source"]
assert "urea" in fisher["fragility"]["not_stress_units_called_up"][0]["experiment_carrying_up"]
rib_up = ribu[(ribu.family == "target") & ribu.unit_id.isin(RAISED)]
RIB_DOWN = sorted(rib_up[truthy(rib_up.ribosomal_called_down)].unit_id)  # raised units with ribosomal genes down
assert verdict == "pass"
# the planned count (with NATL2A darkness), checked against the decision-rule file (not drawn)
assert (reading["target"]["n_kinds_up"], reading["target"]["n_kinds_testable_up"]) == \
    (len(uc[(uc["class"] == "stress") & uc.testable_up & uc.called_up].stress_kind.unique()),
     len(uc[(uc["class"] == "stress") & uc.testable_up].stress_kind.unique()))
cons_copies = gs_all[(gs_all.fam == "target") & (gs_all.breadth == "shared")].copies_in_strain
assert (cons_copies == 1).all()
n_cons_groups = gs_all[(gs_all.fam == "target") & (gs_all.breadth == "shared")].group_id.nunique()


def pct(x):
    return f"{x * 100:.0f}%" if x >= 0.095 else f"{x * 100:.1f}%"


_kinds_up_nd = set(uc[uc.unit_id.isin(RAISED)].stress_kind)
_n_not_boxes = sum(UIDX.loc[u_, "stress_kind"] not in _kinds_up_nd for u_ in NOT_RAISED)
# note under a not-raised unit whose genome-wide share up (stress, per strain) is above 0.5
_gbs = gbn[(gbn.scope == "per strain") & (gbn.side == "stress")].set_index("strain").share_up
MOST_CHANGED = sorted(u_ for u_ in NOT_RAISED if _gbs[UIDX.loc[u_, "strain"]] > 0.5)
assert MOST_CHANGED == ["MIT0604_DNA_damage"], MOST_CHANGED
F4_H = 4.70 + 0.24 * max(0, _n_not_boxes - 2) + 0.30 * len(MOST_CHANGED)  # approved height held 2 "did not" boxes;
# one box height per extra box, plus one note height per "most genes changed" note
fig = figure(F4_H)
ax4 = axes_at(fig, 0, 0, W, F4_H)
ax4.set_xlim(0, W)
ax4.set_ylim(0, F4_H)
ax4.axis("off")


def box(x, y, w, h, edge=MUTED, fill="white", lw=0.9, ls="-"):
    ax4.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.05", facecolor=fill,
                                 edgecolor=edge, lw=lw, ls=ls))


def gene(x, y, w=0.17, h=0.10, fill="white"):
    ax4.add_patch(MPolygon([(x, y), (x + w * 0.7, y), (x + w, y + h / 2), (x + w * 0.7, y + h), (x, y + h)],
                           closed=True, facecolor=fill, edgecolor=INK, lw=0.6))


def txt(x, y, s_, **kw):
    kw.setdefault("fontsize", FS)
    kw.setdefault("color", INK)
    kw.setdefault("va", "center")
    ax4.text(x, y, s_, **kw)


# column headers
TOPY = F4_H - 0.18
for x_, t_ in ((0.10, "Conditions"), (2.80, f"{HLI} gene family"), (5.40, "Reading")):
    txt(x_, TOPY, t_, fontweight="bold", va="top")
# ---- column 1: conditions
C1X, C1W, BH = 0.10, 2.20, 0.24
rows_c1 = []  # (y centre, kind)
y = TOPY - 0.42
# kinds of stress raised (salt counts once: AS9601 up, NATL1A not)
st_nd = uc[uc.unit_id.isin(NODARK_STRESS)]
KINDS_ALL = sorted(st_nd.stress_kind.unique())
KINDS_UP = sorted(st_nd[st_nd.called_up].stress_kind.unique())
# condition boxes built from the unit calls (KG alpha.10 rerun); drawing order as before: salt, nitrogen, plastic,
# then any other raised kind
F4_KIND_ORDER = ["salt", "nitrogen", "plastic"]
F4_NOT_SHORT = {"NATL1A_salt": "low salinity"}  # short wording kept from the approved figure


def f4_raised_label(kind):
    ku = st_nd[st_nd.stress_kind == kind]
    up_, not_ = ku[ku.called_up], ku[~ku.called_up]
    conds = set(up_.unit_id.map(CONDITION))
    head = conds.pop() if len(conds) == 1 and not len(not_) else kind
    lab_ = f"{head} · {', '.join(up_.strain)}"
    if len(not_):
        lab_ += " up;\n" + "; ".join(f"{r.strain} ({F4_NOT_SHORT.get(r.unit_id, CONDITION[r.unit_id])}) not"
                                    for r in not_.itertuples())
    return lab_, len(up_), len(ku), list(up_.unit_id)


f4_kinds = sorted(KINDS_UP, key=lambda k: (F4_KIND_ORDER.index(k) if k in F4_KIND_ORDER else 99, k))
txt(C1X, y, f"Stresses that raised {HLI} ({len(KINDS_UP)} of {len(KINDS_ALL)} kinds)", color=MUTED, va="bottom")
y -= 0.06
drawn_raised, drawn_rib = [], []
for kind in f4_kinds:
    lab, n_up_, n_k_, units_ = f4_raised_label(kind)
    drawn_raised += units_
    hh_ = BH - 0.04 + (0.17 if "\n" in lab else 0)
    y -= hh_ + 0.04
    box(C1X, y, C1W, hh_, edge=UP, lw=1.2)
    txt(C1X + 0.08, y + hh_ / 2, lab, linespacing=1.05)
    if n_k_ > 1 and n_up_ < n_k_:
        txt(C1X + C1W - 0.06, y + hh_ / 2, f"{n_up_} of {n_k_}\nstrains", ha="right", color=MUTED, style="italic",
            linespacing=1.0)
    rows_c1.append((y + hh_ / 2, "raised"))
    if any(u_ in RIB_DOWN for u_ in units_):
        drawn_rib += [u_ for u_ in units_ if u_ in RIB_DOWN]
        y -= 0.30
        txt(C1X + 0.16, y + 0.16, "with slower growth\n(ribosomal genes down)", color=MUTED, style="italic",
            linespacing=1.05)
assert sorted(drawn_raised) == sorted(RAISED) and sorted(drawn_rib) == RIB_DOWN
y -= 0.30
txt(C1X, y, f"Not stress, also raised {HLI}", color=MUTED, va="bottom")
y -= 0.06 + BH
box(C1X, y, C1W, BH - 0.04, edge=UP, lw=1.2)
txt(C1X + 0.08, y + (BH - 0.04) / 2, "growth on urea · MIT9313")
y_urea = y + (BH - 0.04) / 2  # own dashed arrow (not stress), not merged into the stress flow
y -= 0.30
txt(C1X, y, "Stresses that did not", color=MUTED, va="bottom")
y -= 0.06
# kinds with no raised unit, one box per unit (salt's NATL1A sits in the salt box above)
NOT_KIND_UNITS = st_nd[~st_nd.called_up & ~st_nd.stress_kind.isin(KINDS_UP)]
F4_NOT_ORDER = ["MIT9313_iron", "MIT9313_phosphorus"]  # approved order first, then any other unit
NOT_KIND_UNITS = sorted(NOT_KIND_UNITS.itertuples(), key=lambda r: (F4_NOT_ORDER.index(r.unit_id)
                                                                     if r.unit_id in F4_NOT_ORDER else 99, r.unit_id))
assert sorted([r.unit_id for r in NOT_KIND_UNITS] + [u_ for u_ in NOT_RAISED if UIDX.loc[u_, "stress_kind"] in KINDS_UP]) \
    == sorted(NOT_RAISED)
drawn_most = []
for r_, lab in [(r, f"{CONDITION[r.unit_id]} · {r.strain}") for r in NOT_KIND_UNITS]:
    y -= BH
    box(C1X, y, C1W, BH - 0.04, edge=NC, lw=0.9)
    txt(C1X + 0.08, y + (BH - 0.04) / 2, lab, color=MUTED)
    if r_.unit_id in MOST_CHANGED:
        drawn_most += [r_.unit_id]
        y -= 0.30
        txt(C1X + 0.16, y + 0.16, f"most genes changed; {HLI}\nnot over-represented", color=MUTED, style="italic",
            linespacing=1.05)
assert drawn_most == MOST_CHANGED
y -= 0.30
txt(C1X, y, "Light (MED4 only)", color=MUTED, va="bottom")
y -= 0.06 + BH
box(C1X, y, C1W, BH - 0.04, edge=MUTED, lw=0.9, ls=(0, (3, 2)))
txt(C1X + 0.08, y + (BH - 0.04) / 2, f"light onset · known {HLI} inducer", color=MUTED)
y -= 0.24
txt(C1X + 0.08, y, "control only; no interpretable light\nexperiment outside MED4", color=MUTED, style="italic",
    fontsize=FS, linespacing=1.05)
Y_FOOT = 0.10
# ---- column 2: the hli family
C2X, C2W = 2.80, 2.35
NODE = (2.62, None)
# Prochlorococcus-specific box
ps_top, ps_h = TOPY - 0.40, 1.25
box(C2X, ps_top - ps_h, C2W, ps_h, edge=INK, lw=0.9)
txt(C2X + 0.08, ps_top - 0.15, f"{PRO}-specific {HLI}", fontweight="bold")
txt(C2X + 0.08, ps_top - 0.36, "many genes; multi- and single-copy", color=MUTED)
gx, gy = C2X + 0.10, ps_top - 0.62
for i_, gap_ in enumerate([0, 0, 0, 0.10, 0, 0.10, 0, 0, 0.10]):
    gx += gap_
    gene(gx, gy)
    gx += 0.19
# share bar
def share_bar(x, y, frac, colr, label):
    L = 0.90
    ax4.add_patch(FancyBboxPatch((x, y), L, 0.09, boxstyle="square,pad=0", facecolor=RULE, edgecolor="none"))
    ax4.add_patch(FancyBboxPatch((x, y), L * frac, 0.09, boxstyle="square,pad=0", facecolor=colr, edgecolor="none"))
    txt(x + L + 0.08, y + 0.045, label)


share_bar(C2X + 0.10, ps_top - 1.05, SH_SPEC, UP, f"rose in {pct(SH_SPEC)} of cases")
ps_mid = ps_top - ps_h / 2
# conserved box
cs_top, cs_h = ps_top - ps_h - 0.25, 1.22
box(C2X, cs_top - cs_h, C2W, cs_h, edge=INK, lw=0.9)
txt(C2X + 0.08, cs_top - 0.15, f"conserved {HLI}", fontweight="bold")
txt(C2X + 0.08, cs_top - 0.36, f"{n_cons_groups} single-copy genes, also in", color=MUTED)
txt(C2X + 0.08, cs_top - 0.53, r"$\it{Synechococcus}$/$\it{Cyanobium}$", color=MUTED)
gx = C2X + 0.10
for i_ in range(n_cons_groups):
    gene(gx, cs_top - 0.78)
    gx += 0.29
share_bar(C2X + 0.10, cs_top - 1.07, SH_CONS, UP, pct(SH_CONS))
cs_mid = cs_top - cs_h / 2
# genome reference
gn_y = cs_top - cs_h - 0.36
txt(C2X + 0.08, gn_y + 0.17, "all other genes", color=MUTED)
share_bar(C2X + 0.10, gn_y - 0.05, SH_GEN, MUTED, pct(SH_GEN))
txt(C2X + 0.08, gn_y - 0.28, "share of gene–experiment pairs up\n(stress experiments)", color=MUTED, fontsize=FS)
# ---- arrows: raised conditions -> node -> thick into Prochlorococcus-specific, thin into conserved
node_x, node_y = 2.52, (ps_mid + cs_mid) / 2 + 0.25
for y_, k_ in rows_c1:
    ax4.add_patch(FancyArrowPatch((C1X + C1W, y_), (node_x, node_y), arrowstyle="-", color=UP, lw=1.0,
                                  connectionstyle="arc3,rad=0", shrinkA=0, shrinkB=0))
ax4.add_patch(FancyArrowPatch((node_x, node_y), (C2X, ps_mid), arrowstyle="-|>,head_length=3.5,head_width=2.5",
                              color=UP, lw=5.0, mutation_scale=2.2, shrinkA=0, shrinkB=1))
ax4.add_patch(FancyArrowPatch((node_x, node_y), (C2X, cs_mid), arrowstyle="-|>,head_length=4,head_width=2.5",
                              color=UP, lw=1.2, mutation_scale=2.2, shrinkA=0, shrinkB=1))
ax4.add_patch(FancyArrowPatch((C1X + C1W, y_urea), (C2X, ps_top - ps_h + 0.18),
                              arrowstyle="-|>,head_length=4,head_width=2.5", color=UP, lw=1.2, ls=(0, (4, 2)),
                              mutation_scale=2.2, shrinkA=0, shrinkB=1))
txt(C1X + C1W + 0.02, y_urea + 0.24, "not stress", color=UP, ha="right", style="italic")
# ---- column 3: the reading
C3X, C3W = 5.40, 1.72
READ = [("Broad response to\nseveral stresses", ps_top),
        (f"Specificity to stress\nnot shown\n(p = {P_ND:.2f})", ps_top - 0.75),
        (f"Carried mainly by\n{PRO}-specific\ngenes; copy number alone\ndoes not explain it\n(descriptive)", cs_top - 0.10)]
for t_, ytop in READ:
    nl = t_.count("\n") + 1
    hh = 0.14 + 0.155 * nl
    box(C3X, ytop - hh, C3W, hh, edge="none", fill="#f1f0ec")
    txt(C3X + 0.08, ytop - hh / 2, t_, linespacing=1.15)
# footnote
txt(0.10, Y_FOOT, "Strains other than MED4; NATL2A extended darkness set aside after the results (Supplementary Fig. S3).",
    color=MUTED, va="bottom")
save_paper_figure(fig, PF / "fig4")  # conceptual summary
checks.append(f"Fig 4 schematic: Pro-specific {SH_SPEC:.4f}, conserved {SH_CONS:.4f}, genome {SH_GEN:.4f}, "
              f"p (without darkness) {P_ND:.4f}; conserved groups {n_cons_groups}; "
              f"kinds up {len(KINDS_UP)} of {len(KINDS_ALL)} ({', '.join(f4_kinds)}); raised units {sorted(RAISED)}; "
              f"not-raised kind boxes {[r.unit_id for r in NOT_KIND_UNITS]}; ribosomal-down {RIB_DOWN}")

for c in checks:
    print("CHECK:", c)
