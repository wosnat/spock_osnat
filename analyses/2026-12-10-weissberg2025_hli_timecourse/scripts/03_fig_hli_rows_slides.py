"""Slide version of Fig. 1a of the hli non-MED4 re-run: MED4 first (now with its light-onset control), then
the six other strains. Copied from analyses/2026-12-10-hli_non_med4_rerun/analysis/scripts/10_paper_figures.py
(Fig. 1 section: CONDITION, KIND_ORDER, unit_block, the row and bar drawing) and edited for the talk:

  - order: MED4 block first, other strains second (the paper has other strains first);
  - MED4 gains a "Light onset (positive control)" group: the six Steglich et al. 2006 light-shift experiments
    (dark-adapted MED4 moved to light, 45 min), read from methods/data/control_med4_light_onset.csv. Their
    corrected p comes from the control's own BH family (as in the analysis), not from the Fig. 1 families;
  - presentation size: drawn for a 12.1 x 5.7 in area of a 13.33 x 7.5 in slide, Calibri, text >= 14 pt,
    MED4 and the other strains as two side-by-side columns (one column of 42 rows will not fit a slide);
  - dropped for the slide: the "kind of stress" and "ribosomal proteins" columns, and panel b (the stress vs
    not-stress counts; the slide states them in words);
  - two images on the same canvas, so slide 6 -> slide 8 reads as a build:
      figures/slides/hli_rows_med4.png + .svg  MED4 column only
      figures/slides/hli_rows_all.png + .svg   MED4 + six other strains
NATL2A extended darkness is left out, as in Fig. 1 (set aside: the day/night trap).
No KG calls: every value is read from the re-run analysis's CSV files; nothing in them is changed.

Run from the repo root:
  uv run python -X utf8 analyses/2026-12-10-weissberg2025_hli_timecourse/scripts/03_fig_hli_rows_slides.py
"""
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT / "scripts"))
from paper_fig import check_figure, clean_spines  # noqa: E402

NM = ROOT / "analyses/2026-12-10-hli_non_med4_rerun"
D, MD = NM / "analysis/data", NM / "methods/data"
OUT = ROOT / "analyses/2026-12-10-weissberg2025_hli_timecourse/figures/slides"
OUT.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- style (presentation)
SLIDE_W, SLIDE_H = 12.1, 5.7        # inches: the figure area on the slide
FS = 14                             # body text, pt at slide size
FS_HEAD = 18                        # column titles
MIN_PT = 14
plt.rcParams.update({"font.family": "Calibri", "font.size": FS, "axes.linewidth": 0.9,
                     "xtick.major.width": 0.9, "xtick.labelsize": FS, "axes.labelsize": FS,
                     "legend.fontsize": FS})
UP, DOWN, NC, INK, MUTED, RULE = "#eb6834", "#2a78d6", "#c4c3be", "#1f1f1d", "#6b6b66", "#d9d8d3"
CAP = 15.0                          # -log10 q axis clipped here; bars beyond it carry their value as text
Q_LINE = -math.log10(0.05)
HLI = r"$\it{hli}$"
DARK = "NATL2A_darkness"


def read(path):
    return pd.read_csv(path, encoding="utf-8")


def truthy(s):
    return s.astype(str).str.strip().str.lower().isin(["true", "1"])


strain_of = lambda o: o.replace("Prochlorococcus ", "")  # noqa: E731

# ---------------------------------------------------------------- labels (from 10_paper_figures.py)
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
KIND_ORDER = ["salt", "darkness", "nitrogen", "plastic", "iron", "phosphorus", "CO2_limitation", "more_light",
              "DNA_damage"]
# NEW: the light-onset positive control (methods/data/control_med4_light_onset.csv), in the order shown
LIGHT = {
    "MED4_light_blue": "blue light",
    "MED4_light_white13": "white light",
    "MED4_light_white55": "high white light",
    "MED4_light_red": "red light",
    "MED4_light_green": "green light",
    "MED4_light_DCMU": "white light + DCMU",
}


def kind_rank(k):
    return KIND_ORDER.index(k) if k in KIND_ORDER else len(KIND_ORDER)


# ---------------------------------------------------------------- data
ucall = read(D / "hli_unit_calls.csv")
for c in ["called_up", "called_down", "mixed", "testable_up", "testable_down"]:
    ucall[c] = truthy(ucall[c])
ucall["strain"] = ucall.organism.map(strain_of)
ucall["testable_either"] = ucall.testable_up | ucall.testable_down
missing = set(ucall.unit_id) - set(CONDITION)
assert not missing, f"no label for units {missing}"
# EDIT: MED4 rows drop the "MED4 · " prefix (the column is titled MED4)
ucall["label"] = ucall.apply(lambda r: CONDITION[r.unit_id] if r.family == "MED4"
                             else f"{r.strain} · {CONDITION[r.unit_id]}", axis=1)
UNITS = {f: ucall[ucall.family == f].copy() for f in ("target", "MED4")}

# NEW: light-onset control -> the same columns as hli_unit_calls (one row per unit, up and down side by side)
lc = read(MD / "control_med4_light_onset.csv")
lc["testable"], lc["called"] = truthy(lc.testable), truthy(lc.called)
assert set(lc.unit_id) == set(LIGHT), set(lc.unit_id) ^ set(LIGHT)
light = []
for uid, name in LIGHT.items():
    u_, d_ = (lc[(lc.unit_id == uid) & (lc.direction == k)].iloc[0] for k in ("up", "down"))
    light.append(dict(family="MED4", unit_id=uid, label=name, bh_q_up=u_.bh_q, bh_q_down=d_.bh_q,
                      testable_up=bool(u_.testable), testable_down=bool(d_.testable),
                      called_up=bool(u_.called), called_down=bool(d_.called)))
light = pd.DataFrame(light)
light["testable_either"] = light.testable_up | light.testable_down


def unit_block(u):
    st = u[u["class"] == "stress"].copy()
    st["_nt"] = (~st.testable_either).astype(int)
    st["_k"] = st.stress_kind.map(kind_rank)
    st = st.sort_values(["_nt", "_k", "strain", "unit_id"])
    ns = u[u["class"] == "not_stress"].sort_values(["strain", "unit_id"])
    un = u[u["class"] == "unclear"].sort_values(["strain", "unit_id"])
    assert len(st) + len(ns) + len(un) == len(u)
    return [(f"Stress ({len(st)})", st), (f"Not stress ({len(ns)})", ns), (f"Other comparisons ({len(un)})", un)]


def rows_of(blocks):
    rows = []
    for t, b in blocks:
        rows.append(("H2", t))
        rows += [("U", r) for _, r in b.iterrows()]
    return rows


# EDIT: MED4 first, with the light-onset group on top; then the other strains
COLUMNS = {
    "MED4": rows_of([(f"Light onset · positive control ({len(light)})", light)] + unit_block(UNITS["MED4"])),
    "Six other strains": rows_of(unit_block(UNITS["target"][UNITS["target"].unit_id != DARK])),
}
assert sum(k == "U" for k, _ in COLUMNS["MED4"]) == len(light) + len(UNITS["MED4"])
assert sum(k == "U" for k, _ in COLUMNS["Six other strains"]) == len(UNITS["target"]) - 1

# ---------------------------------------------------------------- layout (inches on the slide)
TOP, BOT = 0.45, 0.95               # column titles; axis + axis label, then one legend row
n_slots = max(len(r) for r in COLUMNS.values())
ROW = (SLIDE_H - TOP - BOT) / n_slots
COL_X = {"MED4": 0.0, "Six other strains": 6.15}
LBL_R, AX_DX, AX_W = 3.05, 3.15, 2.6  # label right edge, bar-axes left, bar-axes width (from the column's x)


def draw(fig, name):
    x0, rows = COL_X[name], COLUMNS[name]
    fx = lambda inch: inch / SLIDE_W  # noqa: E731
    ax_h = n_slots * ROW               # same height in both columns, so the x axes line up
    ax_b0 = SLIDE_H - TOP - ax_h
    ax = fig.add_axes([fx(x0 + AX_DX), ax_b0 / SLIDE_H, fx(AX_W), ax_h / SLIDE_H])
    ax.set_ylim(n_slots - 0.5, -0.5)
    ax.set_xlim(-CAP - 1.0, CAP + 1.0)
    y_fig = lambda slot: (ax_b0 + ax_h * (1 - (slot + 0.5) / n_slots)) / SLIDE_H  # noqa: E731
    fig.text(fx(x0 + 0.05), (SLIDE_H - 0.2) / SLIDE_H, name, ha="left", va="center", fontsize=FS_HEAD,
             fontweight="bold", color=INK)
    for slot, (kind, r) in enumerate(rows):
        yy = y_fig(slot)
        if kind == "H2":
            if slot > 0:
                yl = y_fig(slot - 0.5)
                fig.add_artist(Line2D([fx(x0 + 0.05), fx(x0 + AX_DX + AX_W)], [yl] * 2, color=RULE, lw=0.9))
            fig.text(fx(x0 + 0.05), yy, r, ha="left", va="center", fontsize=FS, fontweight="bold", color=INK)
            continue
        fig.text(fx(x0 + LBL_R), yy, r.label, ha="right", va="center", fontsize=FS, color=INK)
        for d, sign, colr in (("up", 1, UP), ("down", -1, DOWN)):
            q = r[f"bh_q_{d}"]
            if not r[f"testable_{d}"] or pd.isna(q):
                ax.text(sign * (Q_LINE + 0.5), slot, "n.t.", ha="left" if sign > 0 else "right", va="center",
                        fontsize=FS, color=MUTED)
                continue
            v = -math.log10(q)
            # EDIT: no p text inside clipped bars (does not fit at slide size); the >=15 tick marks the clip
            ax.barh(slot, sign * min(v, CAP), height=0.66, color=colr if r[f"called_{d}"] else NC, lw=0)
    for xv in (Q_LINE, -Q_LINE):
        ax.axvline(xv, color=INK, lw=0.8, ls=(0, (3, 2)))
    ax.axvline(0, color=INK, lw=0.8)
    ticks = [-15, -10, -5, 0, 5, 10, 15]
    ax.set_xticks(ticks)
    ax.set_xticklabels([f"≥{abs(t)}" if abs(t) == CAP else str(abs(t)) for t in ticks])
    ax.set_yticks([])
    clean_spines(ax, keep=("bottom",))
    ax.set_xlabel("−log₁₀ corrected p  (down ← | → up)", color=INK)


def make(names, out):
    fig = plt.figure(figsize=(SLIDE_W, SLIDE_H), dpi=200)
    for n in names:
        draw(fig, n)
    leg = [Patch(color=UP, label=f"{HLI} up"), Patch(color=DOWN, label=f"{HLI} down"),
           Patch(color=NC, label="not called"),
           Line2D([], [], color=INK, lw=0.8, ls=(0, (3, 2)), label="corrected p = 0.05"),
           Line2D([], [], lw=0, label="n.t. = not testable (too few genes changed)")]
    fig.legend(handles=leg, loc="lower left", bbox_to_anchor=(0.05 / SLIDE_W, 0.0), ncol=5, frameon=False,
               handlelength=1.2, handletextpad=0.5, columnspacing=1.4, borderaxespad=0)
    check_figure(fig, width=SLIDE_W, min_pt=MIN_PT)   # nothing cut off, no text under 14 pt
    fig.savefig(out, dpi=200, facecolor="white")        # fixed canvas: both images line up on the slide
    fig.savefig(out.with_suffix(".svg"), facecolor="white")
    plt.close(fig)
    print("wrote", out, "+ .svg")


make(["MED4"], OUT / "hli_rows_med4.png")
make(["MED4", "Six other strains"], OUT / "hli_rows_all.png")
