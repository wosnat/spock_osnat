"""IAAS 2026 talk: hli heatmap, genes x experiment / time point, all 9 strains on one grid.

Rows: hli ortholog groups (Cyanorak), one row per copy, so copies line up across strains (copy k of a group in
one strain sits on the same row as copy k in another; within a strain copies are in locus-tag order, which is
not a one-to-one orthology). Conserved groups (shared with Synechococcus) at the bottom; genes with no group last.
Columns: strains (MED4 first), then light onset / stress / not stress / other, then experiment, then time point.
Cell: log2 fold change where the study called the gene significant; pale grey = not significant; white =
not measured, or the gene is not in that strain.

Sources (frozen, reviewed re-runs on KG 0.1.0-alpha.10; no new statistics):
  analyses/2026-12-10-hli_non_med4_rerun/analysis/data/gene_calls.csv       gene x experiment x time point
      (units in use; NATL2A extended darkness set aside, as in the paper)
  analyses/2026-12-10-hli_light_stress_rerun/analysis/data/hli_gene_calls.csv  MED4 light onset (Steglich 2006:
      blue 13, white 13, high white 55 vs dark, 45 min)
  analyses/2026-12-10-hli_non_med4_rerun/methods/data/hli_set.csv            ortholog groups, conserved / specific
Run from the repo root:
  uv run python -X utf8 docs/talks/IAAS2026/fig_hli_heatmap.py
"""
import ast
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIGS = HERE / "figs"
NM = ROOT / "analyses/2026-12-10-hli_non_med4_rerun"
M4 = ROOT / "analyses/2026-12-10-hli_light_stress_rerun/analysis/data"

plt.rcParams.update({"font.family": "Calibri", "svg.fonttype": "none", "mathtext.fontset": "custom",
                     "mathtext.it": "Calibri:italic", "mathtext.rm": "Calibri"})
INK, MUTED = "#1F2328", "#59636E"
NS_GREY = np.array([0.91, 0.92, 0.93])
CLS_COL = {"light": "#5A4CB0", "stress": "#E0A800", "not_stress": "#8A949E", "unclear": "#FFFFFF"}
CM = 1 / 2.54
LIM = 5.0
CMAP = LinearSegmentedColormap.from_list("div", ["#1B5E9E", "#6FA8D6", "#F2F2F2", "#F08A6A", "#B2182B"])

# short condition names: the flower's LABEL dict (read, not imported: that script renders on import)
src = (HERE / "fig_hli_flower.py").read_text(encoding="utf-8")
LABEL = next(ast.literal_eval(n.value) for n in ast.parse(src).body
             if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "LABEL")

# ---------------------------------------------------------------- data
g = pd.read_csv(NM / "analysis/data/gene_calls.csv")
g = g[g["organism"].str.contains("Prochlorococcus") & g["unit_in_use"].astype(bool)
      & (g["unit_id"] != "NATL2A_darkness")].copy()
g = g[["locus_tag", "organism", "unit_id", "class", "timepoint", "timepoint_order", "call", "log2fc"]]

lt = pd.read_csv(M4 / "hli_gene_calls.csv")
LIGHT = {"Blue 13 vs dark": "blue light", "White 13 vs dark": "white light", "High white 55 vs dark": "high light"}
lt = lt[lt["label"].isin(LIGHT)].copy()
lt["unit_id"] = "MED4_light_" + lt["label"].map(LIGHT)
lt["organism"], lt["class"] = "Prochlorococcus MED4", "light"
lt["call"] = lt["call"].replace({"ns": "not_changed"})
assert set(lt["call"]) <= {"up", "down", "not_changed"}, set(lt["call"])
for uid, lab in zip(lt["unit_id"].unique(), lt["unit_id"].unique()):
    LABEL.setdefault(uid, uid.replace("MED4_light_", "") + " after dark")
g = pd.concat([g, lt[g.columns]], ignore_index=True)
assert g["unit_id"].nunique() == 35, g["unit_id"].nunique()

hset = pd.read_csv(NM / "methods/data/hli_set.csv")
hset = hset[hset["organism"].str.contains("Prochlorococcus")]
assert len(hset) == 201
g = g.merge(hset[["locus_tag", "group_id", "breadth"]], on="locus_tag", how="left")
assert g["breadth"].notna().all()

# ---------------------------------------------------------------- rows: group x copy
STRAINS = ["MED4", "MIT9313", "MIT9303", "MIT9301", "AS9601", "MIT0604", "MIT9312", "NATL1A", "NATL2A"]
hset = hset.assign(strain=hset["organism"].str.replace("Prochlorococcus ", ""),
                   gkey=hset["group_id"].fillna("none:" + hset["locus_tag"]))
hset["copy"] = hset.sort_values("locus_tag").groupby(["gkey", "strain"]).cumcount()
gsize = hset.groupby("gkey").agg(n_strains=("strain", "nunique"), breadth=("breadth", "first"),
                                 max_copy=("copy", "max"))
gsize["tier"] = gsize["breadth"].map({"pro_only": 0, "shared": 1, "no_group": 2})
gorder = gsize.sort_values(["tier", "n_strains", "max_copy"], ascending=[True, False, False]).index.tolist()
rows = [(gk, c) for gk in gorder for c in range(gsize.loc[gk, "max_copy"] + 1)]
# no-group genes: pack them per strain into shared rows
nog = [r for r in rows if r[0].startswith("none:")]
rows = [r for r in rows if not r[0].startswith("none:")]
nog_genes = hset[hset["gkey"].str.startswith("none:")].sort_values("locus_tag")
nog_genes = nog_genes.assign(copy=nog_genes.groupby("strain").cumcount())
for c in range(nog_genes["copy"].max() + 1):
    rows.append(("no_group", c))
hset.loc[nog_genes.index, ["gkey", "copy"]] = nog_genes.assign(gkey="no_group")[["gkey", "copy"]].values
row_ix = {r: i for i, r in enumerate(rows)}
hset["row"] = [row_ix[(k, c)] for k, c in zip(hset["gkey"], hset["copy"])]
gene_row = dict(zip(hset["locus_tag"], hset["row"]))
tier_of_row = [gsize.loc[k, "tier"] if k in gsize.index else 2 for k, _ in rows]

# ---------------------------------------------------------------- columns
CLS_ORDER = {"light": 0, "stress": 1, "not_stress": 2, "unclear": 3}
g["strain"] = g["organism"].str.replace("Prochlorococcus ", "")
cols = (g[["strain", "class", "unit_id", "timepoint", "timepoint_order"]].drop_duplicates()
        .assign(co=lambda d: d["class"].map(CLS_ORDER)))
# experiments within a kind ordered by their hli response: mean log2 FC over the experiment's measured cells
# (not significant = 0; significant without a value = +/-LIM, as drawn), highest first
v = np.where(g["call"].isin(["up", "down"]),
             g["log2fc"].fillna(pd.Series(np.where(g["call"] == "up", LIM, -LIM), index=g.index)).clip(-LIM, LIM),
             np.where(g["call"] == "not_changed", 0.0, np.nan))
score = pd.Series(v, index=g.index).groupby(g["unit_id"]).mean()
cols["score"] = cols["unit_id"].map(score)
cols = cols.sort_values(["co", "score", "unit_id", "timepoint_order"], ascending=[True, False, True, True]
                        ).reset_index(drop=True)
# every experiment gets the same width, split among its time points; a gap between strains
UNIT_GAP, STRAIN_GAP = 0.12, 0.6
x, xs, ws = 0.0, [], []
units = cols.drop_duplicates("unit_id")[["strain", "unit_id", "class"]].reset_index(drop=True)
unit_x = {}
for i, r in units.iterrows():
    if i:
        x += STRAIN_GAP if r["class"] != units.loc[i - 1, "class"] else UNIT_GAP
    unit_x[r["unit_id"]] = x
    x += 1.0
NXW = x
ntp = cols.groupby("unit_id").size()
cols["w"] = 1.0 / cols["unit_id"].map(ntp)
cols["x"] = [unit_x[u] + k * w for u, k, w in zip(cols["unit_id"], cols.groupby("unit_id").cumcount(), cols["w"])]
NY = len(rows)
col_xw = {(r.unit_id, r.timepoint): (r.x, r.w) for r in cols.itertuples()}
TIER_GAP = 0.0
row_y = [i + TIER_GAP * t for i, t in enumerate(tier_of_row)]
NYH = row_y[-1] + 1

# ---------------------------------------------------------------- layout (cm), sized for a slide with a title
W, H = 32, 15.5
MIN_PT = 12                               # every label except the strain names (10 pt)
L, R, TOP, BOT = 0.3, 1.5, 4.3, 1.75       # margins
SX = (W - L - R) / NXW                    # cm per experiment
RH = (H - TOP - BOT) / NYH                # cm per row
X = lambda x: L + x * SX
Y = lambda y: H - TOP - y * RH
FADE = {"unclear"}                        # kinds not part of the argument, drawn faded
SHORT = {  # heatmap-only short names (the kind is given by the bracket below)
    "MED4_light_high light": "high light", "MED4_light_blue light": "blue light",
    "MED4_light_white light": "white light",
    "MED4_lowN_axenic": "low N", "MED4_lowN_coculture": "low N, coculture", "MED4_nitrogen": "low N",
    "MIT9313_nitrogen": "low N", "AS9601_salt": "salt", "MED4_salt": "low salt", "NATL1A_salt": "low salt",
    "MIT9312_plastic": "plastic", "NATL2A_plastic": "plastic", "MED4_iron": "low iron", "MIT9313_iron": "low iron",
    "MIT9313_phosphorus": "low P", "MED4_CO2_limitation": "low CO\u2082", "MED4_constant_dark": "constant dark",
    "MED4_extended_darkness": "extended dark", "MED4_extended_light": "extended light",
    "MIT0604_DNA_damage": "DNA damage",
    "MIT9313_N_source": "urea", "MED4_N_source": "urea / cyanate", "MED4_coculture_2025": "coculture",
    "MIT9313_vDOM": "viral lysate", "MIT9313_chitosan": "chitosan", "MIT9303_chitosan": "chitosan",
    "MIT9301_freeliving_vs_biofilm": "biofilm", "MIT9313_coculture_low_density": "coculture, low",
    "MIT9313_coculture_high_density": "coculture, high", "NATL2A_dark_tolerant_line": "dark-tolerant",
    "MIT9312_elevated_CO2": "high CO\u2082", "NATL2A_coculture": "coculture", "MED4_iron_readded": "iron added",
    "MIT9313_iron_readded": "iron added", "MED4_air_vs_time0": "air vs t0",
}
NOTE = {"light": "the known response", "stress": "rises under many stresses, not all",
        "not_stress": "… and without stress"}
NAVY = "#0B2E4A"

# ---------------------------------------------------------------- cells
from matplotlib.collections import PatchCollection
norm = TwoSlopeNorm(vmin=-LIM, vcenter=0, vmax=LIM)
cls_of = dict(zip(cols["unit_id"], cols["class"]))
rects, fcs, n_sig = [], [], 0
for r in g.itertuples():
    yy = row_y[gene_row[r.locus_tag]]
    xx, ww = col_xw[(r.unit_id, r.timepoint)]
    if r.call in ("up", "down"):
        v = r.log2fc if pd.notna(r.log2fc) else (LIM if r.call == "up" else -LIM)
        fc = list(CMAP(norm(np.clip(v, -LIM, LIM)))); n_sig += 1
    elif r.call == "not_changed":
        fc = [*NS_GREY, 1.0]
    else:
        continue
    if cls_of[r.unit_id] in FADE:
        fc[3] = 0.35
    rects.append(Rectangle((X(xx), Y(yy + 0.94)), ww * SX, 0.88 * RH)); fcs.append(fc)
print(f"{NY} rows x {len(cols)} columns ({cols['unit_id'].nunique()} experiments); {n_sig} significant cells")
print(f"cell {SX:.2f} cm per experiment, {RH * 10:.2f} mm per row")

fig = plt.figure(figsize=(W * CM, H * CM))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
ax.add_collection(PatchCollection(rects, facecolors=fcs, edgecolors="none"))
sizes = []


def txt(*a, size, **k):
    sizes.append(size)
    return ax.text(*a, fontsize=size, **k)


# top: the kind of each group and what it shows, then the experiment labels (diagonal), then the class strip
CLS_NAME = {"light": "light onset", "stress": "stress", "not_stress": "not stress", "unclear": "other"}
for cls, d in units.groupby("class", sort=False):
    x0, x1 = X(unit_x[d["unit_id"].iloc[0]]), X(unit_x[d["unit_id"].iloc[-1]] + 1.0)
    fade = cls in FADE
    wide = x1 - x0 > 6
    xt, ha = ((x0 + x1) / 2, "center") if wide else (x0 + 0.05, "left")
    txt(xt, H - 0.4, CLS_NAME[cls], size=16, ha=ha, va="center", fontweight="bold", color=MUTED if fade else INK)
    if cls in NOTE:
        txt(xt, H - 1.0, NOTE[cls], size=15, ha=ha, va="center", color=NAVY, style="italic")
    ax.plot([x0 + 0.05, x1 - 0.05], [H - 1.4, H - 1.4], color=MUTED if fade else INK, lw=1.4)
for uid, d in cols.groupby("unit_id", sort=False):
    cls = d["class"].iloc[0]
    fade = cls in FADE
    x0 = X(unit_x[uid])
    ax.add_patch(Rectangle((x0, Y(0) + 0.12), SX, 0.3, lw=0.8, alpha=0.5 if fade else 1,
                           fc=CLS_COL[cls], ec="#8A949E" if cls == "unclear" else CLS_COL[cls]))
    txt(x0 + SX * 0.35, Y(0) + 0.55, SHORT.get(uid, LABEL[uid].replace("\n", " ")), size=12, rotation=45,
        rotation_mode="anchor", ha="left", va="bottom", color=MUTED if fade else INK)
# bottom: strain under each experiment
yb = Y(NYH) - 0.15
for r in units.itertuples():
    ax.text(X(unit_x[r.unit_id]) + SX / 2, yb, r.strain, fontsize=10, rotation=90, ha="center", va="top",
            color="#9AA3AC" if r._3 in FADE else MUTED)
assert min(sizes) >= MIN_PT, min(sizes)
for ext in ("png", "svg"):
    fig.savefig(FIGS / f"hli_heatmap.{ext}", dpi=300, transparent=(ext == "png"))
print("wrote", FIGS / "hli_heatmap.png", f"({W} x {H} cm, text >= {min(sizes)} pt)")

# ---------------------------------------------------------------- legend, a separate figure
def legend(LW, LH=1.0):
    global lf, la
    lf = plt.figure(figsize=(LW * CM, LH * CM))
    la = lf.add_axes([0, 0, 1, 1]); la.set_xlim(0, LW); la.set_ylim(0, LH); la.axis("off")
    x, y = 0.1, LH / 2
    for cls, lab in (("light", "light onset"), ("stress", "stress"), ("not_stress", "not stress"), ("unclear", "other")):
        la.add_patch(Rectangle((x, y - 0.15), 0.55, 0.3, fc=CLS_COL[cls],
                               ec="#8A949E" if cls == "unclear" else CLS_COL[cls], lw=0.8))
        t = la.text(x + 0.7, y, lab, fontsize=12, color=MUTED, va="center")
        lf.canvas.draw(); x = t.get_window_extent().transformed(la.transData.inverted()).x1 + 0.6
    x += 0.3
    t = la.text(x, y, "log$_2$ FC", fontsize=12, color=MUTED, va="center")
    lf.canvas.draw(); x = t.get_window_extent().transformed(la.transData.inverted()).x1 + 0.3
    cax = lf.add_axes([x / LW, (y - 0.02) / LH, 3.2 / LW, 0.22 / LH])
    cb = lf.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=CMAP), cax=cax, orientation="horizontal", ticks=[-LIM, 0, LIM])
    cb.ax.set_xticklabels([f"−{LIM:g}", "0", f"+{LIM:g}"], fontsize=11, color=MUTED)
    cb.ax.tick_params(length=2, color=MUTED, pad=1); cb.outline.set_visible(False)
    x += 3.8
    la.add_patch(Rectangle((x, y - 0.15), 0.55, 0.3, fc=NS_GREY, lw=0))
    t = la.text(x + 0.7, y, "not significant", fontsize=12, color=MUTED, va="center")
    lf.canvas.draw(); x = t.get_window_extent().transformed(la.transData.inverted()).x1 + 0.6
    t = la.text(x, y, "one row = one $hli$ gene", fontsize=12, color=MUTED, va="center")
    lf.canvas.draw(); x_end = t.get_window_extent().transformed(la.transData.inverted()).x1
    return x_end


end = legend(34)
plt.close(lf)
legend(end + 0.15)
for ext in ("png", "svg"):
    lf.savefig(FIGS / f"hli_heatmap_legend.{ext}", dpi=300, transparent=(ext == "png"))
print("wrote", FIGS / "hli_heatmap_legend.png")
