"""Analysis phase B, step 6: heatmaps (deliverables 1 and 4). Drawn from analysis/data/gene_unit_cells.csv;
no new KG calls. Saved with scripts/paper_fig.py (7.2 in wide, >= 8 pt, PNG + SVG) in analysis/figures/.

Cell encoding (one cell = one gene x unit, hli_method.unit_cell):
  up = orange #eb6834, down = blue #2a78d6 (template colours; validated pair: all checks pass),
  mixed = split cell (upper-left orange, lower-right blue),
  not changed = grey #c4c3be, not measured = near-white #f7f6f2 with dot texture,
  not testable = dark grey #85847f with diagonal hatch, blank (the strain has no such unit) = no fill, no outline.
  The neutrals are grey by intent (validator chroma/lightness checks do not apply); their normal-vision
  separation passes (min dE 15.6) and each carries a texture or outline as secondary encoding.
Columns: units, grouped stress (by kind) | unclear | not stress. A column is a unit "type" = the unit id without
its strain prefix, so units of the same type in different strains share a column (blank otherwise).
Band (strain heatmaps): unit calls for hli (analysis/data/hli_unit_calls.csv) and the 4 comparison sets
(methods/data/comparison_set_calls.csv): up / down / not called / not testable; marks m = mixed,
* = near threshold (called with 0.01 <= q < 0.05), b = call lost under the block check (hli only).
Synechococcus units have no set calls (described).

Figures (analysis/figures/):
  heatmap_strain_<strain>.png/.svg   every hli gene x unit for one strain, with the call band (deliverable 1)
  heatmap_group_<CK id>.png/.svg     one per ortholog group with >= 5 target genes
  heatmap_small_groups.png/.svg      the smaller groups and the ungrouped hli genes, one panel
Also analysis/data/heatmap_columns.csv (column order and membership) and qc_heatmap_groups.csv.
Run from the repo root (after 06):
  uv run python analyses/2026-12-10-hli_non_med4_rerun/analysis/scripts/08_heatmaps.py
"""
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT / "scripts"))
from paper_fig import PAGE_W, figure, save_paper_figure  # noqa: E402

A = ROOT / "analyses/2026-12-10-hli_non_med4_rerun"
M, AN = A / "methods", A / "analysis"
sys.path.insert(0, str(M))
import hli_method as hm  # noqa: E402

D, OUT, FIG = M / "data", AN / "data", AN / "figures"
FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "svg.hashsalt": "hli", "hatch.linewidth": 0.6})

UP, DOWN, NC, NM, NT, INK, MUTED = "#eb6834", "#2a78d6", "#c4c3be", "#f7f6f2", "#85847f", "#1f1f1d", "#6b6b66"
cl = pd.read_csv(OUT / "gene_unit_cells.csv", encoding="utf-8", keep_default_na=False)
hli = pd.read_csv(D / "hli_set.csv", encoding="utf-8", keep_default_na=False)
tu = pd.read_csv(D / "testable_units.csv", encoding="utf-8", keep_default_na=False)
uc = pd.read_csv(OUT / "hli_unit_calls.csv", encoding="utf-8", keep_default_na=False)
cs = pd.read_csv(D / "comparison_set_calls.csv", encoding="utf-8", keep_default_na=False)
sc = pd.read_csv(OUT / "sensitivity_checks.csv", encoding="utf-8", keep_default_na=False)

STRAIN = lambda o: o.replace("Prochlorococcus ", "").replace("Synechococcus ", "")  # noqa: E731


def utype(unit_id, org):
    s = STRAIN(org).replace(" ", "")
    return unit_id[len(s) + 1:] if unit_id.startswith(s + "_") else unit_id


cl["utype"] = [utype(u, o) for u, o in zip(cl.unit_id, cl.organism)]
KIND_ORDER = ["salt", "darkness", "nitrogen", "iron", "phosphorus", "DNA_damage", "plastic", "CO2_limitation", "more_light"]
CLASS_ORDER = {"stress": 0, "unclear": 1, "not_stress": 2}
cols = cl[["utype", "class", "stress_kind"]].drop_duplicates()
assert not cols.duplicated("utype").any(), cols[cols.duplicated("utype", keep=False)]
cols["k"] = [KIND_ORDER.index(k) if k in KIND_ORDER else 99 for k in cols.stress_kind]
cols["c"] = cols["class"].map(CLASS_ORDER)
cols = cols.sort_values(["c", "k", "utype"]).reset_index(drop=True)
members = cl.groupby("utype")["unit_id"].apply(lambda s: ";".join(sorted(set(s))))
cols["units"] = cols["utype"].map(members)
cols.drop(columns=["k", "c"]).to_csv(OUT / "heatmap_columns.csv", index=False, encoding="utf-8")

# ---------------------------------------------------------------- band calls
_b = sc[sc.check.str.startswith("b:") & (sc.call_lost.astype(str) == "True") & (sc.direction == "up")]
blk_lost = set(zip(_b["unit_id"], _b["direction"]))  # "b" mark: up-direction block losses only
ALL_UNITS = set(tu["unit_id"])
SETS = [("hli", "hli"), ("ribosomal_proteins", "ribosomal"), ("chaperones", "chaperones"),
        ("oxidative_stress", "oxid. stress"), ("photosystem_II", "PSII")]


def band_call(df, unit, is_hli):
    r = df[df.unit_id == unit]
    if r.empty:
        # a unit that exists but has no call row (e.g. removed by the marker check) is not testable
        return ("not_testable", "") if unit in ALL_UNITS else (None, "")
    r = r.iloc[0]
    tu_, td = hm._truthy(r["testable_up"]), hm._truthy(r["testable_down"])
    cu, cd = hm._truthy(r["called_up"]), hm._truthy(r["called_down"])
    if not (tu_ or td):
        return "not_testable", ""
    call = ("mixed" if cd else "up") if cu else ("down" if cd else "not_changed")
    marks = ""
    if cu and cd:
        marks += "m"
    for d, c in (("up", cu), ("down", cd)):
        q = r[f"bh_q_{d}"]
        if c and q != "" and 0.01 <= float(q) < 0.05:
            marks += "*"
        if c and is_hli and (unit, d) in blk_lost:
            marks += "b"
    return call, marks


def draw_cell(ax, x, y, cell, w=1.0, h=1.0, y_down=True):
    """y_down: the axes' y grows downward (the grid); False in the legend. Mixed = orange upper-left."""
    if cell in ("blank", None):
        return
    if cell == "mixed":
        top, bot = (y, y + h) if y_down else (y + h, y)
        ax.add_patch(Polygon([(x, top), (x + w, top), (x, bot)], closed=True, fc=UP, ec="white", lw=0.8))
        ax.add_patch(Polygon([(x + w, top), (x + w, bot), (x, bot)], closed=True, fc=DOWN, ec="white", lw=0.8))
        return
    fc = {"up": UP, "down": DOWN, "not_changed": NC, "not_measured": NM, "not_testable": NT}[cell]
    hatch = {"not_measured": "...", "not_testable": "////"}.get(cell)
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec="white" if cell in ("up", "down", "not_changed") else MUTED,
                           lw=0.8 if cell in ("up", "down", "not_changed") else 0.4, hatch=hatch))


def legend(fig, y_in):
    W, H = fig.get_size_inches()
    items = [("up", "up"), ("down", "down"), ("mixed", "mixed"), ("not_changed", "not changed"),
             ("not_measured", "not measured"), ("not_testable", "not testable"), ("blank", "blank: no unit")]
    ax = fig.add_axes([0.1 / W, y_in / H, (W - 0.2) / W, 0.22 / H])
    ax.set_xlim(0, W - 0.2)
    ax.set_ylim(0, 1)
    ax.axis("off")
    x = 0
    for c, lab in items:
        if c == "blank":
            ax.add_patch(Rectangle((x, 0.1), 0.18, 0.8, fc="none", ec=MUTED, lw=0.4, ls=(0, (1, 1.5))))
        else:
            draw_cell(ax, x, 0.1, c, 0.18, 0.8, y_down=False)
        ax.text(x + 0.24, 0.5, lab, va="center", fontsize=8)
        x += 0.36 + 0.056 * len(lab)


def heatmap(rows, colsel, title, stem, band_rows=None, row_label_w=2.6, note=""):
    """rows: list of dicts (label, locus_tag, organism, sep_before). colsel: column dataframe slice."""
    n_r, n_c = len(rows), len(colsel)
    nb = len(band_rows) if band_rows else 0
    cw = min(0.32, (PAGE_W - row_label_w - 0.3) / max(n_c, 1))
    rh = 0.16
    top_h = 2.0  # column labels + group brackets
    H = 0.35 + 0.35 + (n_r + nb + (0.6 if nb else 0)) * rh + top_h + 0.35
    fig = figure(H)
    W = PAGE_W
    grid_h = (n_r + nb + (0.6 if nb else 0)) * rh
    ax = fig.add_axes([row_label_w / W, 0.7 / H, n_c * cw / W, grid_h / H])
    ax.set_xlim(0, n_c)
    ax.set_ylim(n_r + nb + (0.6 if nb else 0), 0)
    ax.axis("off")
    cellmap = {(r.locus_tag, r.utype): r.cell for r in cl.itertuples()}
    y = 0
    if band_rows:
        for lab, df, is_hli, org in band_rows:
            ax.text(-0.15, y + 0.5, lab, ha="right", va="center", fontsize=8, color=INK)
            for j, c in enumerate(colsel.itertuples()):
                u = next((uu for uu in c.units.split(";") if uu.startswith(STRAIN(org).replace(" ", "") + "_")), None)
                call, marks = band_call(df, u, is_hli) if (u is not None and df is not None) else ("blank", "")
                if call is None:
                    call = "blank"
                draw_cell(ax, j + 0.05, y + 0.05, call, 0.9, 0.9)
                if marks:
                    ax.text(j + 0.5, y + 0.55, marks, ha="center", va="center", fontsize=8,
                            color="white" if call in ("up", "down", "mixed") else INK, fontweight="bold")
            y += 1
        y += 0.6
    for r in rows:
        if r.get("header"):
            if y > 0:
                ax.plot([-row_label_w / cw * 0.85, n_c], [y, y], color=MUTED, lw=0.5, clip_on=False)
            ax.text(-0.15, y + 0.5, r["label"], ha="right", va="center", fontsize=8, fontweight="bold", color=INK)
            y += 1
            continue
        ax.text(-0.15, y + 0.5, r["label"], ha="right", va="center", fontsize=8, color=r.get("color", INK))
        for j, c in enumerate(colsel.itertuples()):
            draw_cell(ax, j + 0.05, y + 0.05, cellmap.get((r["locus_tag"], c.utype), "blank"), 0.9, 0.9)
        if r.get("sep_before") and y > 0:
            ax.plot([-row_label_w / cw * 0.85, n_c], [y, y], color=MUTED, lw=0.5, clip_on=False)
        y += 1
    # column labels and class brackets
    axt = fig.add_axes([row_label_w / W, (0.7 + grid_h) / H, n_c * cw / W, top_h / H])
    axt.set_xlim(0, n_c)
    axt.set_ylim(0, top_h)
    axt.axis("off")
    for j, c in enumerate(colsel.itertuples()):
        axt.text(j + 0.5, 0.05, c.utype.replace("_", " "), rotation=90, ha="center", va="bottom", fontsize=8)
    for cls_, g in colsel.reset_index(drop=True).groupby("class", sort=False):
        a, b = g.index.min(), g.index.max() + 1
        axt.plot([a + 0.1, b - 0.1], [top_h - 0.28, top_h - 0.28], color=INK, lw=0.8)
        axt.text((a + b) / 2, top_h - 0.22, cls_.replace("_", " "), ha="center", va="bottom", fontsize=8)
    fig.text(0.1 / W, 1 - 0.08 / H, title, ha="left", va="top", fontsize=9, fontweight="bold")
    if note:
        fig.text(0.1 / W, 1 - 0.28 / H, note, ha="left", va="top", fontsize=8, color=MUTED)
    legend(fig, 0.12)
    save_paper_figure(fig, FIG / stem)
    plt.close(fig)


LOCUS_LIKE = re.compile(r"^[A-Za-z0-9]+_[A-Z]{0,2}\d+$")  # a gene_name that is itself a locus tag (PMN2A_RS05105)


def label(r, with_strain=False):
    name = f" {r['gene_name']}" if r["gene_name"] and not LOCUS_LIKE.match(r["gene_name"]) else ""
    br = {"pro_only": "Pro-only", "shared": "shared", "no_group": "no group", "syn_only": "Syn-only"}[r["breadth"]]
    cp = f" x{r['copies_in_strain']}" if r["copies_in_strain"] not in ("", "nan") else ""
    s = f"{STRAIN(r['organism'])}  " if with_strain else ""
    return f"{s}{r['locus_tag']}{name} | {br}{cp}"


# ---------------------------------------------------------------- per-strain heatmaps (deliverable 1)
ORDER = ["AS9601", "MIT0604", "MIT9312", "MIT9313", "NATL1A", "NATL2A", "MIT9301", "MIT9303", "MED4"]
figs = []
for s in ORDER:
    org = f"Prochlorococcus {s}"
    h = hli[hli.organism == org].sort_values(["breadth", "group_id", "locus_tag"])
    used = set(cl.loc[cl.organism == org, "utype"])
    colsel = cols[cols.utype.isin(used)]
    fam = "MED4" if s == "MED4" else "target"
    band = [(lab, uc[uc.family == fam] if key == "hli" else cs[(cs.family == fam) & (cs.set_name == key)],
             key == "hli", org) for key, lab in SETS]
    rows, prev = [], None
    for _, r in h.iterrows():
        rows.append({"label": label(r), "locus_tag": r["locus_tag"], "sep_before": prev is not None and r["group_id"] != prev})
        prev = r["group_id"]
    t = f"hli genes x units, {s}" + (" (reference, already seen)" if s == "MED4" else "")
    heatmap(rows, colsel, t, f"heatmap_strain_{s}", band_rows=band,
            note="band: unit calls; split cell + m = mixed, * = 0.01 <= q < 0.05, b = up call lost under block check")
    figs.append(f"heatmap_strain_{s}")

# ---------------------------------------------------------------- ortholog-group heatmaps (deliverable 4)
# "target genes" counted in the six strains with stress experiments (the proposal's 22 groups = 18 + 4 are counted
# there); MIT9301 / MIT9303 genes are rows but not counted. Choice reported in the manifest.
SIX = [f"Prochlorococcus {s}" for s in ["AS9601", "MIT0604", "MIT9312", "MIT9313", "NATL1A", "NATL2A"]]
tgt = hli[(hli.role == "target") & hli.organism.isin(SIX)]
tgt_all = hli[hli.role == "target"]
gsize_all = tgt_all[tgt_all.group_id != ""].groupby("group_id").size()
gsize = tgt[tgt.group_id != ""].groupby("group_id").size()
big = sorted(gsize[gsize >= 5].index)
small = sorted(gsize[gsize < 5].index)
ungrouped = tgt[tgt.group_id == ""]
pd.DataFrame([{"group_id": g, "n_genes_six_stress_strains": int(gsize[g]),
               "n_target_genes_incl_MIT9301_MIT9303": int(gsize_all.get(g, 0)), "breadth": hli.loc[hli.group_id == g, "breadth"].iloc[0],
               "panel": "own heatmap" if g in big else "small-groups panel"} for g in gsize.index]
             ).sort_values(["panel", "group_id"]).to_csv(OUT / "qc_heatmap_groups.csv", index=False, encoding="utf-8")
print(f"groups with >= 5 target genes: {len(big)}; smaller groups: {len(small)}; ungrouped target genes: {len(ungrouped)}")
ROW_STRAINS = ["AS9601", "MIT0604", "MIT9312", "MIT9313", "NATL1A", "NATL2A", "MIT9301", "MIT9303", "MED4"]


def group_rows(gids, include_ungrouped=False, headers=False):
    sel = hli[hli.group_id.isin(gids) | (include_ungrouped & (hli.group_id == "") & hli.organism.str.startswith("Prochlorococcus"))]
    sel = sel[sel.organism.str.startswith("Prochlorococcus") | (sel.breadth == "shared")]
    rows, prev = [], None
    pro_order = {f"Prochlorococcus {s}": i for i, s in enumerate(ROW_STRAINS)}
    sel = sel.assign(o=sel.organism.map(lambda o: pro_order.get(o, 100)), gg=sel.group_id.replace("", "zz"))
    for _, r in sel.sort_values(["gg", "o", "organism", "locus_tag"]).iterrows():
        lab = label(r, with_strain=True)
        if r["organism"].endswith("MED4"):
            lab += " [ref]"
        elif r["organism"].startswith("Synechococcus"):
            lab += " [described]"
        key = (r["gg"], r["organism"])
        if headers and (prev is None or key[0] != prev[0]):
            rows.append({"header": True, "label": r["group_id"].split(":")[-1] if r["group_id"] else "no Cyanorak group",
                         "locus_tag": None})
        rows.append({"label": lab, "locus_tag": r["locus_tag"], "sep_before": (not headers) and prev is not None and key[0] != prev[0],
                     "color": MUTED if r["organism"].startswith("Synechococcus") or r["organism"].endswith("MED4") else INK})
        prev = key
    used = set(cl.loc[cl.locus_tag.isin([r["locus_tag"] for r in rows if r["locus_tag"]]), "utype"])
    return rows, cols[cols.utype.isin(used)]


for g in big:
    rows, colsel = group_rows([g])
    br = hli.loc[hli.group_id == g, "breadth"].iloc[0]
    stem = f"heatmap_group_{g.split(':')[-1]}"
    heatmap(rows, colsel, f"Ortholog group {g.split(':')[-1]} ({'shared' if br == 'shared' else 'Prochlorococcus-only'}), "
            f"{int(gsize[g])} genes in the six stress strains", stem, row_label_w=3.5,
            note="[ref] = MED4, reference, already seen; [described] = Synechococcus, described only")
    figs.append(stem)
rows, colsel = group_rows(small, include_ungrouped=True, headers=True)
heatmap(rows, colsel, f"{len(small)} smaller ortholog groups and {len(ungrouped)} ungrouped hli genes", "heatmap_small_groups",
        row_label_w=3.5, note="[ref] = MED4, reference, already seen")
figs.append("heatmap_small_groups")
(OUT / "qc_heatmap_figures.txt").write_text("\n".join(figs) + "\n", encoding="utf-8")
print(f"figures: {len(figs)}")
