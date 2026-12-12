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
NEATO = shutil.which("neato") or r"C:\Program Files\Graphviz\bin\neato.exe"

UP, DOWN, NS, MIXED = "#D7301F", "#2C7BB6", "#BAC1C8", "#9B7FD1"
GOLD, GOLD_FILL = "#E0A800", "#FFD95A"
LIGHT, LIGHT_FILL = "#5A4CB0", "#C9C2F0"
HUB, PETAL = "#1B3A4B", "#2C3E50"

# short condition names, shared by the flower, the heatmap and the conclusion figures
LABEL = {
    "MED4_lowN_axenic": "low N", "MED4_lowN_coculture": "low N,\ncoculture", "MED4_nitrogen": "low N",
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
    LABEL[f"MED4_light_{name}"] = name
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
BOX_CM = (30.0, 16.0)  # landscape: MED4 on the left, the other strains on the right; leaves room for a slide title
MIN_PT = 12
F_RIM, F_PETAL, F_HUB = 32, 32, 34
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
_CAL = FontProperties(family="Calibri")


def box_size(label, size, pad_x=0.13, pad_y=0.05):
    """Node width/height in inches from the label's real Calibri extent (Graphviz's own estimate runs short)."""
    ls = label.split("\n")
    w = max(TextPath((0, 0), ln, size=size, prop=_CAL).get_extents().width for ln in ls) / 72
    return w + 2 * pad_x, len(ls) * size * 1.18 / 72 + 2 * pad_y


order = ["MED4", "MIT9303", "MIT9301", "AS9601", "MIT0604", "MIT9312", "NATL1A", "NATL2A", "MIT9313"]
cls_order = {"light": 0, "stress": 1, "not_stress": 2, "unclear": 3}
rows_sorted = sorted(rows, key=lambda r: (order.index(r["strain"]), cls_order[r["cls"]], r["unit"]))

# ---- positions (inches; hub at the origin). Graphviz only draws them (neato -n2).
HUB_W, HUB_H = 4.1, 3.0
GAP, GAP_CLS = 0.08, 0.22  # side fans: vertical gaps within a class / between classes
PETAL_X = 4.1            # MED4 and MIT9313 petal centres sit at -+PETAL_X
FAN_A, FAN_B = 1.6, 3.6  # side fans: inner edge FAN_A..FAN_A+FAN_B out from the petal (an arc, so the fan is radial)
ROW_GAP_STRAIN = 0.45  # top/bottom arcs: extra gap between strains
import math
ARC_PET, ARC_EXP = (4.6, 2.9), (8.0, 5.5)  # top/bottom: ellipse half-axes (x, y) for petals / experiments  # top/bottom rows: |y| of the strain petals and of their experiments
RIGHT_SPREAD = 0.9  # right fan's height, as a share of the left's
LEFT, RIGHT = "MED4", "MIT9313"  # the two strains with the most experiments: the side fans
TOP = ["AS9601", "MIT9312", "NATL2A"]
BOTTOM = ["MIT9303", "MIT9301", "MIT0604", "NATL1A"]
assert sorted([LEFT, RIGHT] + TOP + BOTTOM) == sorted(order)
size = {r["unit"]: box_size(LABEL[r["unit"]], F_RIM) for r in rows}
psize = {s_: box_size(s_, F_PETAL) for s_ in order}
pos = {"MED4": (-PETAL_X, 0.0), "MIT9313": (PETAL_X, 0.0)}


def fan(strain, side, height=None):
    """Side fan: the strain's experiments stacked top to bottom, inner edges on an arc about the petal.
    With `height`, the gaps are widened evenly so the stack is that tall. Returns the stack's height."""
    rs = [r for r in rows_sorted if r["strain"] == strain]
    gaps_ = [GAP_CLS if r["cls"] != q["cls"] else GAP for q, r in zip(rs, rs[1:])]
    natural = sum(size[r["unit"]][1] for r in rs) + sum(gaps_)
    extra = max(0.0, (height - natural) / len(gaps_)) if height else 0.0
    ys, y = [], 0.0
    for i, r in enumerate(rs):
        if i:
            y -= gaps_[i - 1] + extra
        y -= size[r["unit"]][1] / 2
        ys.append(y)
        y -= size[r["unit"]][1] / 2
    total = -y
    ys = [v + total / 2 for v in ys]
    ymax = max(abs(v) for v in ys) * 1.06
    for r, y in zip(rs, ys):
        inner = PETAL_X + psize[strain][0] / 2 + FAN_A + FAN_B * (1 - (y / ymax) ** 2) ** 0.5
        pos[r["unit"]] = (side * (inner + size[r["unit"]][0] / 2), y)
    return total


def _clash(p1, s1, p2, s2, pad):
    return abs(p1[0] - p2[0]) < (s1[0] + s2[0]) / 2 + pad and abs(p1[1] - p2[1]) < (s1[1] + s2[1]) / 2 + pad


def arc(items, ax, ay, mid, step):
    """Boxes left to right along the ellipse (ax cos t, ay sin t) about the hub, each at the first angle that
    clears the one before (items: (key, (w, h), extra gap before)); the run is centred on angle `mid`."""
    def place(t0):
        out, t = [], t0
        for i, (k, sz, g) in enumerate(items):
            while True:
                c = (ax * math.cos(t), ay * math.sin(t))
                if not out or not _clash(c, sz, out[-1][1], items[i - 1][1], 0.12 + g):
                    break
                t += step
            out.append((k, c, t))
        return out
    lo, hi = 0.0, math.pi  # how far before `mid` the run starts
    for _ in range(40):
        a_ = (lo + hi) / 2
        out = place(mid - a_ * (1 if step > 0 else -1))
        b_ = (out[-1][2] - mid) * (1 if step > 0 else -1)
        lo, hi = (a_, hi) if b_ > a_ else (lo, a_)
    for k, c, _ in place(mid - (lo + hi) / 2 * (1 if step > 0 else -1)):
        pos[k] = c


def row(strains, side):
    """Top (side=+1) or bottom (-1): the petals on an inner arc about the hub, their experiments on an outer one."""
    rs = [r for s_ in strains for r in rows_sorted if r["strain"] == s_]
    items = [(r["unit"], size[r["unit"]], (ROW_GAP_STRAIN if i and r["strain"] != rs[i - 1]["strain"] else 0))
             for i, r in enumerate(rs)]
    mid, step = (math.pi / 2, -0.002) if side > 0 else (1.5 * math.pi, 0.002)  # left to right
    arc(items, *ARC_EXP, mid, step)
    arc([(s_, psize[s_], 0.2) for s_ in strains], *ARC_PET, mid, step)


h_left = fan(LEFT, -1)
fan(RIGHT, 1, height=RIGHT_SPREAD * h_left)  # spread the smaller fan so the two sides balance
row(TOP, 1)
row(BOTTOM, -1)
# which sides an edge leaves / enters by: hub -> petal enters the side facing the hub; petal -> experiment
# leaves and enters on the outward-facing sides
SIDE = {LEFT: ("w", "e"), RIGHT: ("e", "w"), **{s_: ("n", "s") for s_ in TOP}, **{s_: ("s", "n") for s_ in BOTTOM}}
HUB_PORT = {s_: SIDE[s_][1] for s_ in order}


_sz = lambda k: size[k] if k in size else psize[k]
_keys = list(size) + order
for i, k1 in enumerate(_keys):
    for k2 in _keys[i + 1:]:
        assert not _clash(pos[k1], _sz(k1), pos[k2], _sz(k2), 0.05), f"boxes overlap: {k1} / {k2}"
assert all(not _clash((0, 0), (HUB_W, HUB_H), pos[k], _sz(k), 0.05) for k in _keys), "a box overlaps the hub"
def _port(k, side):
    (x, y), (w, h) = pos[k], _sz(k)
    return {"n": (x, y + h / 2), "s": (x, y - h / 2), "e": (x + w / 2, y), "w": (x - w / 2, y)}[side]


# no petal -> experiment edge may pass through any other box (sampled along the straight line)
for r in rows:
    (x1, y1), (x2, y2) = (_port(r["strain"], SIDE[r["strain"]][0]), _port(r["unit"], SIDE[r["strain"]][1]))
    for t in [i / 60 for i in range(61)]:
        px, py = x1 + t * (x2 - x1), y1 + t * (y2 - y1)
        for k in _keys:
            if k not in (r["strain"], r["unit"]):
                assert not _clash((px, py), (0, 0), pos[k], _sz(k), 0.0), f"edge {r['strain']}->{r['unit']} crosses {k}"

lines = [
    "digraph hli_flower {",
    "  splines=false; bgcolor=\"white\"; fontname=\"Calibri\"; outputorder=edgesfirst;",
    f"  node [shape=box, style=\"rounded,filled\", fontname=\"Calibri\", fontsize={F_RIM}, color=\"#1b2631\","
    " penwidth=1.2, fixedsize=true];",
    "  edge [arrowsize=0.55];",
    f"  HUB [pos=\"0,0!\", label=<<B><I>hli</I></B><BR/><FONT POINT-SIZE=\"{F_RIM}\">{n_genes} genes<BR/>{n_strains} strains<BR/>{n_cmp} experiments<BR/>{n_pubs} papers</FONT>>,"
    f" shape=ellipse, fillcolor=\"{HUB}\", fontcolor=\"white\", fontsize={F_HUB}, penwidth=3, width={HUB_W}, height={HUB_H}, fixedsize=true];",
]


def P(name):
    x, y = pos[name]
    return f"pos=\"{x * 72:.1f},{y * 72:.1f}!\""


for s in order:
    bw, bh = box_size(s, F_PETAL)
    lines.append(f"  \"{s}\" [{P(s)}, label=\"{s}\", width={bw:.3f}, height={bh:.3f}, fillcolor=\"{PETAL}\", fontcolor=\"white\", fontsize={F_PETAL}];")
    hp = HUB_PORT[s]  # end on the side facing the hub
    lines.append(f"  HUB -> \"{s}\" [headport={hp}, dir=none, color=\"#34495E\", penwidth=2.2];")
for r in rows_sorted:
    lab = LABEL[r["unit"]].replace("\n", "\\n")  # citations dropped at slide size
    bw, bh = size[r["unit"]]
    style = {"stress": f"fillcolor=\"{GOLD_FILL}\", color=\"{GOLD}\", penwidth=3.5",
             "light": f"fillcolor=\"{LIGHT_FILL}\", color=\"{LIGHT}\", penwidth=3.5",
             "not_stress": "fillcolor=\"#F4F6F7\"",
             "unclear": "fillcolor=\"#FFFFFF\", style=\"rounded,filled,dashed\", color=\"#8A949E\""}[r["cls"]]
    lines.append(f"  \"{r['unit']}\" [{P(r['unit'])}, label=\"{lab}\", width={bw:.3f}, height={bh:.3f}, fontcolor=\"#2c3e50\", {style}];")
    ecol, pw = {"up": (UP, 7.0), "down": (DOWN, 7.0), "mixed": (MIXED, 5.5), "not_up": (NS, 3.0)}[r["call"]]
    tp, hp = SIDE[r["strain"]]  # leave the petal and enter the box on the facing sides
    lines.append(f"  \"{r['strain']}\" -> \"{r['unit']}\" [tailport={tp}, headport={hp}, color=\"{ecol}\", penwidth={pw}];")
lines.append("}")
dot = FIGS / "hli_flower.dot"
dot.write_text("\n".join(lines), encoding="utf-8")
import re
subprocess.run([NEATO, "-n2", "-Tsvg", str(dot), "-o", str(FIGS / "hli_flower.svg")], check=True)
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
subprocess.run([NEATO, "-n2", "-Tpng", f"-Gdpi={300 * scale:.1f}", str(dot), "-o", str(FIGS / "hli_flower.png")], check=True)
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
