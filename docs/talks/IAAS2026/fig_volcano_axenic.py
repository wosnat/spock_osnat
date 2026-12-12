"""IAAS 2026 talk, "omics is hard" slide: volcano plot of Weissberg et al. 2025 axenic MED4 RNA-seq.

Experiment (KG 0.1.0-alpha.10): MED4 alone, PRO99-lowN starvation, day 14 vs day 7 of the same series.
Colour = the KG's gene_category (largest 7 categories named, the rest "Other").
Two versions, 14 x 12 cm, same axes, for a slide build (no legend, no title):
  figs/volcano_axenic_categories.png/.svg   colored by category
  figs/volcano_axenic_hli.png/.svg          same, categories faded, the MED4 hli genes enlarged and outlined in their category color
Legends as separate figures, one column (_col) or three (_row):
  figs/volcano_legend_{col,row}.png/.svg, figs/volcano_legend_hli_{col,row}.png/.svg
MED4 hli locus tags are from the frozen re-run:
  analyses/2026-12-10-hli_non_med4_rerun/analysis/data/gene_categories.csv
Run from the repo root:
  uv run python -X utf8 docs/talks/IAAS2026/fig_volcano_axenic.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from multiomics_explorer import GraphConnection, differential_expression_by_gene, gene_overview

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIGS = HERE / "figs"
CACHE = FIGS / "volcano_axenic_rows.csv"

EID = "10.1101/2025.11.24.690089_growth_state_pro99lown_nutrient_starvation_med4_rnaseq_axenic"
CATS = ROOT / "analyses/2026-12-10-hli_non_med4_rerun/analysis/data/gene_categories.csv"
N_NAMED = 8

# dataviz reference categorical palette, fixed order; "Other" is neutral grey
SLOTS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
OTHER = "#b8bec6"
INK, MUTED = "#1F2328", "#59636E"
HLI_EDGE = "#0B2E4A"   # deck ocean navy: border on the hli dots, which keep their category color


def fetch() -> pd.DataFrame:
    rows = []
    with GraphConnection() as conn:
        off = 0
        while True:
            r = differential_expression_by_gene(experiment_ids=[EID], organism="MED4",
                                                limit=5000, offset=off, conn=conn)
            rows += r["results"]
            off += len(r["results"])
            if not r["results"] or not r.get("truncated"):
                break
        de = pd.DataFrame(rows)
        tags = sorted(de["locus_tag"].unique())
        cat = {}
        for i in range(0, len(tags), 500):
            o = gene_overview(locus_tags=tags[i:i + 500], limit=500, conn=conn)
            cat.update({g["locus_tag"]: g["gene_category"] for g in o["results"]})
    de["gene_category"] = de["locus_tag"].map(cat).fillna("Unknown")
    de = de[["locus_tag", "gene_name", "product", "gene_category", "log2fc", "padj", "expression_status"]]
    de.to_csv(CACHE, index=False, encoding="utf-8")
    return de


de = pd.read_csv(CACHE) if CACHE.exists() else fetch()
assert de["locus_tag"].is_unique, "one row per gene expected"
print(f"{len(de)} genes; status counts:\n{de['expression_status'].value_counts()}")
print(de["gene_category"].value_counts().to_string())

cats = pd.read_csv(CATS, encoding="utf-8")
cats = cats[cats["organism"] == "Prochlorococcus MED4"]
hli = dict(zip(cats["locus_tag"], cats["breadth"]))
de["hli"] = de["locus_tag"].map(hli)
print(f"hli in table: {de['hli'].notna().sum()} of {len(hli)}")

de = de[de["padj"].notna() & de["log2fc"].notna()].copy()
de["y"] = -np.log10(de["padj"].clip(lower=1e-300))
de["sig"] = de["expression_status"].isin(["significant_up", "significant_down"])

# named categories: largest by gene count, excluding the uninformative buckets
skip = {"Unknown", "Unknown function", "Hypothetical", "Other"}
order = [c for c in de["gene_category"].value_counts().index if c not in skip][:N_NAMED]
color = {c: SLOTS[i] for i, c in enumerate(order)}
de["col"] = de["gene_category"].map(color).fillna(OTHER)
de["named"] = de["gene_category"].isin(order)

XLIM = np.ceil(de["log2fc"].abs().max())
YMAX = de["y"].max() * 1.05
CM = 1 / 2.54
SIZE = (14 * CM, 12 * CM)   # the slide box, 14 x 12 cm

plt.rcParams.update({"font.family": "Calibri", "font.size": 13, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "svg.fonttype": "none"})


def base(ax, alpha):
    # "Other" first so the named categories sit on top
    for named in (False, True):
        d = de[de["named"] == named]
        ax.scatter(d["log2fc"], d["y"], s=np.where(d["sig"], 22, 10), c=d["col"],
                   alpha=np.where(d["sig"], alpha, alpha * 0.45), linewidths=0, rasterized=True)
    ax.axvline(0, color=MUTED, lw=0.8, zorder=0)
    ax.set_xlim(-XLIM, XLIM); ax.set_ylim(0, YMAX)
    ax.set_xticks([-10, -5, 0, 5, 10])
    ax.set_xlabel("log$_2$ fold change", fontsize=15)
    ax.set_ylabel("$-$log$_{10}$ adjusted p", fontsize=15)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def save(fig, name, tight=False):
    for ext in ("png", "svg"):
        kw = dict(bbox_inches="tight", pad_inches=0.05) if tight else {}
        fig.savefig(FIGS / f"{name}.{ext}", dpi=300, facecolor="white", **kw)
    print("wrote", FIGS / f"{name}.png")


def volcano(name, alpha, with_hli):
    # fixed size and fixed axes position, so the two versions overlay exactly on the slide
    fig = plt.figure(figsize=SIZE)
    ax = fig.add_axes([0.13, 0.13, 0.84, 0.85])
    base(ax, alpha)
    if with_hli:
        d = de[de["hli"].notna()]
        ax.scatter(d["log2fc"], d["y"], s=95, c=d["col"], edgecolors=HLI_EDGE, linewidths=1.6, zorder=5)
    save(fig, name)
    plt.close(fig)


# short legend labels for the slide (the KG's gene_category names are long)
SHORT = {"Stress response and adaptation": "Stress response", "Coenzyme metabolism": "Coenzymes",
         "Amino acid metabolism": "Amino acids", "Carbohydrate metabolism": "Carbohydrates",
         "Cell wall and membrane": "Cell wall", "Replication and repair": "DNA repair"}
MAX_W_CM = 14


def legend_fig(name, with_hli, ncol):
    h = [plt.Line2D([], [], ls="", marker="o", ms=8, mfc=color[c], mec="none", label=SHORT.get(c, c))
         for c in order]
    h.append(plt.Line2D([], [], ls="", marker="o", ms=8, mfc=OTHER, mec="none", label="Other / unknown"))
    if with_hli:
        hc = color.get("Stress response and adaptation", OTHER)
        h.append(plt.Line2D([], [], ls="", marker="o", ms=10, mfc=hc, mec=HLI_EDGE, mew=1.6, label="hli"))
    fig = plt.figure(figsize=(1, 1))
    leg = fig.legend(handles=h, loc="center", ncol=ncol, frameon=False, fontsize=13, labelcolor=INK,
                     handletextpad=0.3, columnspacing=1.5, labelspacing=0.4)
    if with_hli:
        leg.get_texts()[-1].set_fontstyle("italic")
    fig.canvas.draw()
    w_cm = leg.get_window_extent().width / fig.dpi * 2.54
    print(f"{name}: {ncol} columns, {w_cm:.1f} cm wide")
    if ncol > 1:
        assert w_cm <= MAX_W_CM, f"{name} is {w_cm:.1f} cm, wider than the {MAX_W_CM} cm plot"
    save(fig, name, tight=True)
    plt.close(fig)


volcano("volcano_axenic_categories", 0.85, with_hli=False)
volcano("volcano_axenic_hli", 0.5, with_hli=True)   # categories faded, hli enlarged in their own color
for ncol, tag in ((1, "col"), (3, "row")):
    legend_fig(f"volcano_legend_{tag}", False, ncol)
    legend_fig(f"volcano_legend_hli_{tag}", True, ncol)
