"""IAAS 2026 talk: the hli "flower" (after multiomics_research kg_n_marker_slides fig6, urtA).

hli genes at the centre, strains as petals, every reviewed strain x condition call at the rim.
Edge colour = how hli moved as a set (red up, blue down, grey not changed); rim outline = what kind of
comparison it is (gold = stress, purple = light onset, the positive control; plain = not stress;
dashed grey = other comparisons that are neither).

Sources (frozen, reviewed re-runs on KG 0.1.0-alpha.10; no new statistics here):
  analyses/2026-12-10-hli_non_med4_rerun/analysis/data/hli_unit_calls.csv       unit calls, all strains
  analyses/2026-12-10-hli_non_med4_rerun/analysis/data/qc_hli_unit_calls_long.csv experiments per unit
  analyses/2026-12-10-hli_light_stress_rerun/analysis/data/hli_tests.csv         MED4 light onset (hli up,
      padj_bh < 0.05; the testable three of Steglich et al. 2006)
NATL2A extended darkness is left out, as in the non-MED4 paper's Fig. 1 (set aside: controls sampled in
their light period). Citations: list_publications (first author, year).
Needs Graphviz (twopi): C:/Program Files/Graphviz/bin.
Run from the repo root:
  uv run python -X utf8 docs/talks/IAAS2026/fig_hli_flower.py
"""
import shutil
import subprocess
from pathlib import Path

import pandas as pd
from multiomics_explorer import GraphConnection, list_publications

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIGS = HERE / "figs"
NM = ROOT / "analyses/2026-12-10-hli_non_med4_rerun/analysis/data"
M4 = ROOT / "analyses/2026-12-10-hli_light_stress_rerun/analysis/data"
TWOPI = shutil.which("twopi") or r"C:\Program Files\Graphviz\bin\twopi.exe"

UP, DOWN, NS, MIXED = "#D7301F", "#2C7BB6", "#BAC1C8", "#9B7FD1"
GOLD, GOLD_FILL = "#E0A800", "#FFD95A"
LIGHT, LIGHT_FILL = "#5A4CB0", "#C9C2F0"
HUB, PETAL = "#1B3A4B", "#2C3E50"

# short condition names for the rim
LABEL = {
    "MED4_N_source": "urea / cyanate\nas N source", "MED4_coculture_2025": "coculture",
    "MED4_CO2_limitation": "low CO\u2082", "MED4_constant_dark": "constant dark",
    "MED4_extended_darkness": "extended dark", "MED4_extended_light": "extended light",
    "MED4_iron": "iron starvation", "MED4_lowN_axenic": "N starvation", "MED4_lowN_coculture": "N starvation,\ncoculture",
    "MED4_nitrogen": "N deprivation", "MED4_salt": "low salinity", "MED4_air_vs_time0": "air vs time 0",
    "MED4_iron_readded": "iron re-added",
    "MIT9301_freeliving_vs_biofilm": "free-living\nvs biofilm", "MIT9303_chitosan": "chitosan",
    "MIT9313_N_source": "urea as N source", "MIT9313_chitosan": "chitosan",
    "MIT9313_coculture_low_density": "coculture,\nlow density", "MIT9313_vDOM": "viral lysate",
    "AS9601_salt": "salt acclimation", "MIT0604_DNA_damage": "DNA damage", "MIT9312_plastic": "plastic leachate",
    "MIT9313_iron": "iron starvation", "MIT9313_nitrogen": "N deprivation", "MIT9313_phosphorus": "P starvation",
    "NATL1A_salt": "low salinity", "NATL2A_plastic": "plastic leachate", "MIT9312_elevated_CO2": "elevated CO\u2082",
    "MIT9313_coculture_high_density": "coculture,\nhigh density", "MIT9313_iron_readded": "iron re-added",
    "NATL2A_coculture": "coculture", "NATL2A_dark_tolerant_line": "dark-tolerant line",
}
SET_ASIDE = {"NATL2A_darkness"}

# ---------------------------------------------------------------- calls
units = pd.read_csv(NM / "hli_unit_calls.csv")
units = units[~units["unit_id"].isin(SET_ASIDE)].copy()
assert set(units["unit_id"]) == set(LABEL), set(units["unit_id"]) ^ set(LABEL)
long = pd.read_csv(NM / "qc_hli_unit_calls_long.csv")
unit_dois = {}
for uid, g in long.groupby("unit_id"):
    ds = {p.split("=")[0].split("_")[0] for s in g["experiment_p"].dropna() for p in s.split(";")}
    unit_dois[uid] = ds
# units testable in neither direction have no experiment_p: fall back to the experiment column of the unit table
for uid, s in zip(units["unit_id"], units["experiment_p_up"]):
    if not unit_dois.get(uid) and isinstance(s, str):
        unit_dois[uid] = {p.split("=")[0].split("_")[0] for p in s.split(";")}

rows = []
for r in units.itertuples():
    call = "mixed" if r.mixed else r.unit_call
    rows.append(dict(unit=r.unit_id, strain=r.organism.replace("Prochlorococcus ", ""), cls=units.at[r.Index, "class"],
                     call=call, dois=unit_dois.get(r.unit_id, set())))

# MED4 light onset: the positive control (MED4 re-run, set test per experiment)
t = pd.read_csv(M4 / "hli_tests.csv")
t = t[(t["set"] == "hli") & (t["group"] == "light_onset_photoperiod") & (t["direction"] == "up")
      & t["label"].str.endswith("vs dark") & t["testable"].astype(bool)]
for lab, g in t.groupby("label"):
    called = bool((g["padj_bh"] < 0.05).any())
    name = {"Blue 13 vs dark": "blue light", "White 13 vs dark": "white light",
            "High white 55 vs dark": "high light"}[lab]
    rows.append(dict(unit=f"MED4_light_{name}", strain="MED4", cls="light", call="up" if called else "not_up",
                     dois={g["experiment_id"].iloc[0].split("_")[0]}))
    LABEL[f"MED4_light_{name}"] = f"{name}\nafter dark"
assert sum(r["cls"] == "light" for r in rows) == 3

# ---------------------------------------------------------------- citations
all_dois = sorted({d for r in rows for d in r["dois"]})
with GraphConnection() as conn:
    pubs = list_publications(publication_dois=all_dois, limit=200, conn=conn)["results"]
cite = {}
for p in pubs:
    first = p["authors"][0] if isinstance(p["authors"], list) else str(p["authors"]).split(";")[0]
    last = first.split()[-1]
    if "Barreto" in first:
        last = "Barreto Filho"
    cite[p["doi"]] = f"{last} {p['year']}"
assert set(all_dois) <= set(cite), set(all_dois) - set(cite)

n_strains = len({r["strain"] for r in rows})
# hli genes in those strains: the re-run's defined set (methods/data/hli_set.csv)
hset = pd.read_csv(ROOT / "analyses/2026-12-10-hli_non_med4_rerun/methods/data/hli_set.csv")
strains = {f"Prochlorococcus {r['strain']}" for r in rows}
n_genes = int(hset["organism"].isin(strains).sum())
assert n_genes == 201, n_genes
n_cmp = len(rows)
n_pubs = len(all_dois)
print(f"{n_strains} strains, {n_cmp} comparisons, {n_pubs} publications")
print(pd.DataFrame(rows).groupby(["cls", "call"]).size())

# ---------------------------------------------------------------- dot
# sized for a 16:9 slide: the flower is scaled to fit BOX_CM, and every label must land at >= MIN_PT there
BOX_CM = (20.0, 18.0)
MIN_PT = 11  # 35 rim boxes set the circle; 12 pt would need the full 19 cm slide height
F_RIM, F_PETAL, F_HUB = 32, 32, 34
RANKSEP = "0.4 0.6"
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
_CAL = FontProperties(family="Calibri")


def box_size(label, size, pad_x=0.13, pad_y=0.07):
    """Node width/height in inches from the label's real Calibri extent (Graphviz's own estimate runs short)."""
    ls = label.split("\n")
    w = max(TextPath((0, 0), ln, size=size, prop=_CAL).get_extents().width for ln in ls) / 72
    return w + 2 * pad_x, len(ls) * size * 1.18 / 72 + 2 * pad_y


order = ["MED4", "MIT9313", "MIT9303", "MIT9301", "AS9601", "MIT0604", "MIT9312", "NATL1A", "NATL2A"]
cls_order = {"light": 0, "stress": 1, "not_stress": 2, "unclear": 3}
lines = [
    "digraph hli_flower {",
    f"  layout=twopi; root=HUB; ranksep=\"{RANKSEP}\"; overlap=false; splines=true; sep=\"+5\"; esep=\"+3\";",
    "  bgcolor=\"white\"; fontname=\"Calibri\";",
    f"  node [shape=box, style=\"rounded,filled\", fontname=\"Calibri\", fontsize={F_RIM}, color=\"#1b2631\","
    " penwidth=1.2, fixedsize=true];",
    "  edge [arrowsize=0.55];",
    f"  HUB [label=<<B><I>hli</I></B><BR/><FONT POINT-SIZE=\"{F_RIM}\">{n_genes} genes<BR/>{n_strains} strains<BR/>{n_cmp} experiments<BR/>{n_pubs} papers</FONT>>,"
    f" shape=ellipse, fillcolor=\"{HUB}\", fontcolor=\"white\", fontsize={F_HUB}, penwidth=3, width=4.1, height=3.0, fixedsize=true];",
]
for s in order:
    bw, bh = box_size(s, F_PETAL)
    lines.append(f"  \"{s}\" [label=\"{s}\", width={bw:.3f}, height={bh:.3f}, fillcolor=\"{PETAL}\", fontcolor=\"white\", fontsize={F_PETAL}];")
    lines.append(f"  HUB -> \"{s}\" [dir=none, color=\"#34495E\", penwidth=2.2];")
for r in sorted(rows, key=lambda r: (order.index(r["strain"]), cls_order[r["cls"]], r["unit"])):
    lab = LABEL[r["unit"]].replace("\n", "\\n")  # citations dropped at slide size
    bw, bh = box_size(LABEL[r["unit"]], F_RIM)
    style = {"stress": f"fillcolor=\"{GOLD_FILL}\", color=\"{GOLD}\", penwidth=3.5",
             "light": f"fillcolor=\"{LIGHT_FILL}\", color=\"{LIGHT}\", penwidth=3.5",
             "not_stress": "fillcolor=\"#F4F6F7\"",
             "unclear": "fillcolor=\"#FFFFFF\", style=\"rounded,filled,dashed\", color=\"#8A949E\""}[r["cls"]]
    lines.append(f"  \"{r['unit']}\" [label=\"{lab}\", width={bw:.3f}, height={bh:.3f}, fontcolor=\"#2c3e50\", {style}];")
    ecol, pw = {"up": (UP, 7.0), "down": (DOWN, 7.0), "mixed": (MIXED, 5.5), "not_up": (NS, 3.0)}[r["call"]]
    lines.append(f"  \"{r['strain']}\" -> \"{r['unit']}\" [color=\"{ecol}\", penwidth={pw}];")
lines.append("}")
dot = FIGS / "hli_flower.dot"
dot.write_text("\n".join(lines), encoding="utf-8")
import re
subprocess.run([TWOPI, "-Tsvg", str(dot), "-o", str(FIGS / "hli_flower.svg")], check=True)
svg = (FIGS / "hli_flower.svg").read_text(encoding="utf-8")
w_pt, h_pt = (float(v) for v in re.search(r'width="([\d.]+)pt" height="([\d.]+)pt"', svg).groups())
scale = min(BOX_CM[0] / (w_pt / 72 * 2.54), BOX_CM[1] / (h_pt / 72 * 2.54))
w_cm, h_cm = w_pt / 72 * 2.54 * scale, h_pt / 72 * 2.54 * scale
eff = min(F_RIM, F_PETAL) * scale
print(f"natural {w_pt / 72 * 2.54:.1f} x {h_pt / 72 * 2.54:.1f} cm -> {w_cm:.1f} x {h_cm:.1f} cm; smallest text {eff:.1f} pt")
assert eff >= MIN_PT, f"labels would be {eff:.1f} pt on the slide"
# SVG: declare the slide size (viewBox keeps the drawing); PNG: 300 dpi at that size
svg = re.sub(r'width="[\d.]+pt" height="[\d.]+pt"', f'width="{w_cm:.2f}cm" height="{h_cm:.2f}cm"', svg, count=1)
(FIGS / "hli_flower.svg").write_text(svg, encoding="utf-8")
subprocess.run([TWOPI, "-Tpng", f"-Gdpi={300 * scale:.1f}", str(dot), "-o", str(FIGS / "hli_flower.png")], check=True)
from PIL import Image
im = Image.open(FIGS / "hli_flower.png"); im.load(); im.save(FIGS / "hli_flower.png", dpi=(300, 300))
print("wrote", FIGS / "hli_flower.png", im.size)

# ---------------------------------------------------------------- legend (separate figure, to place on the slide)
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch

plt.rcParams.update({"font.family": "Calibri", "svg.fonttype": "none", "mathtext.fontset": "custom",
                     "mathtext.it": "Calibri:italic", "mathtext.rm": "Calibri"})
ITEMS = [("line", UP, "$hli$ up"), ("line", DOWN, "$hli$ down"), ("line", MIXED, "mixed"),
         ("line", NS, "not changed"),
         ("box", (GOLD_FILL, GOLD, "-"), "stress"), ("box", (LIGHT_FILL, LIGHT, "-"), "light onset (control)"),
         ("box", ("#F4F6F7", "#1b2631", "-"), "not stress"), ("box", ("#FFFFFF", "#8A949E", "--"), "other")]
for name, ncol in (("hli_flower_legend_col", 2), ("hli_flower_legend_row", 4)):
    nrow = -(-len(ITEMS) // ncol)
    colw = 5.6
    order_ = ITEMS if ncol == 4 else [ITEMS[i] for i in (0, 4, 1, 5, 2, 6, 3, 7)]
    fig = plt.figure(figsize=(ncol * colw / 2.54, nrow * 0.9 / 2.54))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, ncol * colw); ax.set_ylim(0, nrow * 0.9); ax.axis("off")
    for i, (kind, sty, lab) in enumerate(order_):
        c, rr = i % ncol, i // ncol
        x, y = c * colw + 0.15, nrow * 0.9 - 0.45 - rr * 0.9
        if kind == "line":
            ax.add_line(Line2D([x, x + 0.9], [y, y], color=sty, lw=5, solid_capstyle="butt"))
        else:
            fc, ec, ls = sty
            ax.add_patch(FancyBboxPatch((x + 0.1, y - 0.22), 0.7, 0.44, boxstyle="round,pad=0,rounding_size=0.1",
                                        fc=fc, ec=ec, lw=2.5 if ec in (GOLD, LIGHT) else 1.2, ls=ls))
        ax.text(x + 1.15, y, lab, va="center", fontsize=14, color="#1F2328")
    for ext in ("png", "svg"):
        fig.savefig(FIGS / f"{name}.{ext}", dpi=300, transparent=(ext == "png"))
    plt.close(fig)
print("wrote legends")
