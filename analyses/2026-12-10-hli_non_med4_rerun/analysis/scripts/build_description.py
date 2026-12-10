"""Build analysis/reports/description.html (phase B, the described part; self-contained: figures embedded as
base64 PNG, inline CSS/JS). Words are labels and definitions; numbers are computed from analysis/data/.
Style and table helper copied from build_reports.py (not imported: importing it would rebuild test.html).
Run from the repo root (after 06-09):
  uv run python analyses/2026-12-10-hli_non_med4_rerun/analysis/scripts/build_description.py
"""
import base64
import io
import html
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

AN = Path(__file__).resolve().parents[1]
A = AN.parent
D, REP, FIG, MD = AN / "data", AN / "reports", AN / "figures", A / "methods" / "data"
src = (AN / "scripts" / "build_reports.py").read_text(encoding="utf-8")
ns = {"np": np, "pd": pd, "html": html}
exec(src[src.index("CSS = "):src.index("rd = json.loads")], ns)  # CSS, SORT_JS, fmt, table
CSS, SORT_JS, fmt, table = ns["CSS"], ns["SORT_JS"], ns["fmt"], ns["table"]

bd = pd.read_csv(D / "breadth_difference.csv", encoding="utf-8")
gsc = pd.read_csv(D / "gene_scores.csv", encoding="utf-8", keep_default_na=False)
ct = pd.read_csv(D / "gene_categories.csv", encoding="utf-8", keep_default_na=False)
hli = pd.read_csv(MD / "hli_set.csv", encoding="utf-8", keep_default_na=False)
tu = pd.read_csv(MD / "testable_units.csv", encoding="utf-8", keep_default_na=False)
xk = pd.read_csv(D / "qc_gene_calls_vs_k.csv", encoding="utf-8")
rc = pd.read_csv(D / "qc_random_cells.csv", encoding="utf-8")
hs = pd.read_csv(D / "qc_hand_scores.csv", encoding="utf-8")
idg = pd.read_csv(D / "qc_sens_d_identical_copies.csv", encoding="utf-8")
grp = pd.read_csv(D / "qc_heatmap_groups.csv", encoding="utf-8")
lab = pd.read_csv(D / "qc_genome_label_counts.csv", encoding="utf-8")
figs = (D / "qc_heatmap_figures.txt").read_text(encoding="utf-8").split()


def img(stem):
    """PNG downscaled to 1400 px wide for embedding (the full-size PNG and SVG stay in analysis/figures/)."""
    im = Image.open(FIG / f"{stem}.png")
    w = 1400
    im = im.convert("RGB").resize((w, round(im.height * w / im.width)), Image.LANCZOS).quantize(colors=48)
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    b = base64.b64encode(buf.getvalue()).decode()
    return f'<figure><img src="data:image/png;base64,{b}" alt="{html.escape(stem)}" style="max-width:100%;height:auto"></figure>'


# ---- numbers for the text
score_strains = sorted(gsc.loc[(gsc.family == "target") & (gsc.score != ""), "organism"].str.replace("Prochlorococcus ", "").unique())
six = ["AS9601", "MIT0604", "MIT9312", "MIT9313", "NATL1A", "NATL2A"]
no_score = [s for s in six if s not in score_strains]
h6 = hli[hli.organism.isin([f"Prochlorococcus {s}" for s in score_strains])]
po = h6[h6.breadth == "pro_only"]
natl = int(po.organism.isin(["Prochlorococcus NATL1A", "Prochlorococcus NATL2A"]).sum())
n_shared = h6[h6.breadth == "shared"].groupby("organism").size()
avg = bd[(bd.metric == "score") & bd.strain.str.startswith("average")]
main_avg = avg[(avg.set == "hli") & (avg.comparison == "pro_only minus shared")].iloc[0]
gen_avg = avg[avg.set.str.startswith("genome") & (avg.comparison == "pro_only minus shared")].iloc[0]
units_t = tu[(tu.role == "target") & (tu.testable_either.astype(str) == "True")]
ns_units = units_t[units_t["class"] == "not_stress"]
n_ns_9313 = int((ns_units.organism == "Prochlorococcus MIT9313").sum())
st_units = units_t[units_t["class"] == "stress"]
multi_kinds = sorted(k for k, g in st_units.groupby("stress_kind") if g.organism.nunique() > 1)
syn_p = tu[(tu.role == "synechococcus") & (tu["class"] == "stress")]
copies_multi = h6[(h6.breadth == "pro_only")].copies_in_strain.replace("", "0").astype(int)
n_po_multi = int((copies_multi > 1).sum())
id_in = idg[idg.organism.str.replace("Prochlorococcus ", "").isin(score_strains)]
blocks = h6.groupby("block_id").size()
n_in_block = int(h6.block_id.map(blocks).gt(1).sum())

lim = [
    f"Strains with scores: {', '.join(score_strains)} ({len(score_strains)} of the 6 strains with stress experiments; "
    f"{', '.join(no_score) or 'none'} has no testable stress unit). The average over strains weighs each of these {len(score_strains)} the same.",
    f"The shared side is {int(n_shared.min())}–{int(n_shared.max())} genes per strain in {h6.loc[h6.breadth == 'shared', 'group_id'].nunique()} groups, "
    f"effectively {h6.loc[h6.breadth == 'shared', 'group_id'].nunique()} observations. NATL1A and NATL2A hold {natl} of the {len(po)} "
    f"Prochlorococcus-only genes in the scored strains.",
    f"Breadth and copy number cannot be separated: {n_po_multi} of {len(po)} Prochlorococcus-only genes in the scored strains have another copy "
    f"in the same group in their strain; "
    + (f"every shared gene is single-copy in these strains." if (h6.loc[h6.breadth == 'shared', 'copies_in_strain'].astype(str) == '1').all()
       else f"{int((h6.loc[h6.breadth == 'shared', 'copies_in_strain'].astype(str) != '1').sum())} shared genes have another copy in their group."),
    "Conserved groups may be functionally specialised rather than less stress-linked.",
    f"Only {' and '.join(multi_kinds)} were measured in more than one target strain"
    + ("; " + "; ".join(f"{k} also in Synechococcus {o.replace('Synechococcus ', '')} (described)" for o, k in
                          zip(syn_p.organism, syn_p.stress_kind)) + "." if len(syn_p) else "."),
    f"Copies of one group in one strain are often near-identical and adjacent: {n_in_block} of {len(h6)} hli genes in the scored strains sit in "
    f"an hli block of 2 or more; {len(id_in)} groups of identical amino-acid sequence in different blocks hold {int(id_in.n_genes.sum())} genes. "
    "Cross-hybridisation, shared reads and co-transcription can make them look alike.",
    f"Not-stress data: {len(ns_units)} testable not-stress units in the target strains, {n_ns_9313} of them MIT9313; "
    "\"stress only\" in MIT9313 partly reflects its small significant-only not-stress tables.",
]
LIM = "<ul>" + "".join(f"<li>{html.escape(x)}</li>" for x in lim) + "</ul>"

# ---- review fixes 1-5: evidence lines, every number from the data
gcl = pd.read_csv(D / "gene_calls.csv", encoding="utf-8", keep_default_na=False)
ex = pd.read_csv(MD / "experiments.csv", encoding="utf-8", keep_default_na=False)
st_all = tu[tu.role.isin(["target", "reference_MED4"]) & (tu["class"] == "stress") & (tu.testable_either.astype(str) == "True")]
kept_u = (gcl[(gcl.kept_gene_level.astype(str) == "True") & (gcl.unit_in_use.astype(str) == "True")]
          .drop_duplicates(["unit_id", "experiment_id", "timepoint"]).groupby("unit_id").size())
ev = {}
for org, g in st_all.groupby("organism"):
    ev[org.replace("Prochlorococcus ", "")] = [(u, k, int(kept_u.get(u, 0))) for u, k in zip(g.unit_id, g.stress_kind)]
def _unit_lab(s_, u, k, v):
    dup = sum(1 for _, kk, _ in v if kk == k) > 1  # a kind with several units: name the unit
    return u.replace(s_ + "_", "") if dup else k


ev_txt = "; ".join(f"{s_}: " + ", ".join(f"{_unit_lab(s_, u, k, v)} {n} time point{'s' if n != 1 else ''}" for u, k, n in v)
                   for s_, v in sorted(ev.items()))
per = bd[(bd.metric == "score") & (bd.set == "hli") & (bd.comparison == "pro_only minus shared") & (bd.family == "target")
         & ~bd.strain.str.startswith("average")].sort_values("difference", ascending=False)
top = per.head(2)
drv = "; ".join(f"{r.strain} {r.difference:.3f} (" + ", ".join(f"{k}, {n} time point{'s' if n != 1 else ''}" for _, k, n in ev[r.strain]) + ")"
                for r in top.itertuples())
rest = ", ".join(f"{r.strain} {r.difference:.3f}" for r in per.iloc[2:].itertuples())
shs = gsc[(gsc.family == "target") & (gsc.breadth == "shared") & (gsc.score != "")]
n_sh0 = int((shs.score.astype(float) == 0).sum())
EV1 = [f"Evidence behind the scores (testable stress units and kept time points per strain): {ev_txt}.",
       f"The average of {main_avg['difference']:.3f} is driven by {drv}; the other strains: {rest}.",
       f"{n_sh0} of {len(shs)} shared-gene scores in the target strains are 0."]
gen_t = bd[(bd.metric == "score") & bd.set.str.startswith("genome") & (bd.comparison == "pro_only minus shared") & (bd.family == "target")
           & ~bd.strain.str.startswith("average")]
EV4 = (f"The genome difference shows the sign and size of the breadth effect for genes in general; it is not a matched null, and the hli and "
       f"genome means sit on different base rates: across the target strains the hli means are {per.mean_a.min():.3f}–{per.mean_a.max():.3f} "
       f"(Prochlorococcus-only) and {per.mean_b.min():.3f}–{per.mean_b.max():.3f} (shared); the genome means are "
       f"{gen_t.mean_a.min():.3f}–{gen_t.mean_a.max():.3f} and {gen_t.mean_b.min():.3f}–{gen_t.mean_b.max():.3f}.")
EV1 += [EV4]
EV1_HTML = "<ul>" + "".join(f"<li>{html.escape(x)}</li>" for x in EV1) + "</ul>"
# fix 2: strains whose categories rest on a single time point
single = [s_ for s_, v in ev.items() if sum(n for _, _, n in v) == 1]
exn = ex.set_index("experiment_id")["name"]
sg = []
for s_ in sorted(single):
    u = ev[s_][0][0]
    e = gcl.loc[gcl.unit_id == u, "experiment_id"].iloc[0]
    tpl = gcl.loc[gcl.unit_id == u, "timepoint"].iloc[0]
    sg.append(f"{s_} categories rest on one time point ({tpl}) of one experiment: \"{exn.get(e, e)}\" ({e}).")
# fix 3: up only through mixed cells; NATL2A darkness time course
mx = []
for (fam, org), g in ct[ct.category == "up"].groupby(["family", "organism"]):
    only_mixed = sum(1 for c in g.cells if "=up" not in c and "=mixed" in c)
    mx.append(f"{org.replace('Prochlorococcus ', '')} {only_mixed} of {len(g)}")
dk = gcl[(gcl.unit_id == "NATL2A_darkness") & (gcl.kept_gene_level.astype(str) == "True")]
dk_t = dk.groupby(["timepoint_order", "timepoint"]).agg(up=("call", lambda c: int((c == "up").sum())),
                                                         down=("call", lambda c: int((c == "down").sum())),
                                                         n=("locus_tag", "nunique")).reset_index()
dk_txt = "; ".join(f"{r.timepoint}: {r.up} up, {r.down} down (of {r.n})" for r in dk_t.itertuples())
CAT_NOTES = sg + [f"\"Up\" genes that are up only through a mixed cell (no unit with a plain up cell): {', '.join(mx)}.",
                  f"NATL2A darkness, hli genes per kept time point: {dk_txt}."]
CAT_HTML = "<ul>" + "".join(f"<li>{html.escape(x)}</li>" for x in CAT_NOTES) + "</ul>"
LAB_NOTE = ("Counts exclude hli and kind-B genes; the per-strain counts quoted in the proposal included hli genes.")

bd_show = bd[["metric", "family", "strain", "set", "comparison", "n_a", "mean_a", "n_b", "mean_b", "difference", "n_strains"]]
main_cmp = ["pro_only minus shared", "pro_only core minus shared", "pro_only accessory minus shared"]
t_main = bd_show[(bd_show.metric == "score") & bd_show.comparison.isin(main_cmp)]
t_groups = bd_show[(bd_show.metric == "score") & bd_show.comparison.str.contains("group")]
t_down = bd_show[(bd_show.metric == "down_share")]
cat_counts = ct.groupby(["family", "organism", "category"]).size().unstack(fill_value=0).reset_index()
sub = ct[ct.category == "up"].groupby(["family", "organism", "several_vs_one_stress", "stress_only_vs_also_not_stress"]
                                      ).size().reset_index(name="n_genes")
gsc_show = gsc[["family", "organism", "locus_tag", "gene_name", "group_id", "breadth", "copies_in_strain", "core_or_accessory",
                "score", "down_share", "n_stress_units_used", "units_used"]]
ct_show = ct[["family", "organism", "locus_tag", "gene_name", "group_id", "breadth", "category", "several_vs_one_stress",
              "stress_only_vs_also_not_stress", "up_kinds", "cells"]]
strain_figs = [f for f in figs if f.startswith("heatmap_strain_")]
group_figs = [f for f in figs if f.startswith("heatmap_group_")]

body = f"""
<h1>Described part: hli genes across units</h1>
<p class="lead">hli analysis outside MED4 — analysis milestone, phase B (described, not tested; no p-values). <b>Not yet reviewed.</b>
Built from <code>analysis/data/</code>. MED4 is a reference, already seen; Synechococcus rows are described only.</p>

<h2>Reading rules</h2>
<ul>
<li>Gene call per kept time point (proposal step 5): up / down from the study's significance call; listed and not significant = not changed;
absent from an all-genes table = not measured; absent from a table listing only significant genes = not significant, counts as measured
(shown as not changed). Kept time point = kept by the plan and testable for hli in either direction.</li>
<li>Cell (gene × unit), in order: not testable (unit not testable in either direction, incl. units removed by the marker check);
not measured (measured at no kept time point); mixed (up at one, down at another); up; down; not changed. Blank: the strain has no such unit.</li>
<li>Gene score: per testable stress unit, the share of kept time points (where the gene is measured) with an up call; mean over units,
each unit weighing the same; units where the gene is not measured left out; NATL2A axenic darkness is not a unit. Down-share: the same for down calls.</li>
<li>Columns are unit types (the unit name without its strain); units of the same type in different strains share a column.</li>
</ul>

<h2>Heatmaps per strain (every hli gene × unit, with the unit-call band)</h2>
<p class="note">Band: unit calls for hli and the four comparison sets (phase A and methods); m = mixed, * = near threshold (called with 0.01 ≤ q &lt; 0.05),
b = call lost under the block check. Row label: locus tag, gene name, breadth label, copies in its group in the strain. Lines separate ortholog groups.</p>
{''.join(img(f) for f in strain_figs)}

<h2>Heatmaps per ortholog group</h2>
<p>{int((grp.panel == 'own heatmap').sum())} groups have at least 5 genes in the six strains with stress experiments
({int(((grp.panel == 'own heatmap') & (grp.breadth == 'pro_only')).sum())} Prochlorococcus-only, {int(((grp.panel == 'own heatmap') & (grp.breadth == 'shared')).sum())} shared);
{int((grp.panel != 'own heatmap').sum())} smaller groups and the ungrouped hli genes share one panel. Rows: the group's genes by strain, then MIT9301, MIT9303,
MED4 [ref] and, for the shared groups, Synechococcus [described].</p>
{table(grp)}
{''.join(img(f) for f in group_figs)}
{img('heatmap_small_groups')}

<h2>Prochlorococcus-only vs shared (prediction 2, described)</h2>
<p>Mean gene score of Prochlorococcus-only hli genes minus that of shared hli genes, per strain and averaged over strains (each strain weighs the same);
the genome's own difference uses every non-hli gene in a Cyanorak group, labelled by the same rule as the hli genes. Genes in no Cyanorak group are left out.
Average over the target strains: hli {main_avg['difference']:.3f} ({int(main_avg['n_strains'])} strains); genome {gen_avg['difference']:.3f}.</p>
<h3>Read with</h3>
{EV1_HTML}
{LIM}
<h3>Score differences: all Prochlorococcus-only, core, accessory</h3>
{table(t_main)}
<h3>Each shared group on its own</h3>
{table(t_groups)}
<h3>Down-share differences</h3>
{table(t_down)}
<h3>Genome genes labelled (non-hli, in a Cyanorak group)</h3>
<p class="note">{html.escape(LAB_NOTE)}</p>
{table(lab)}

<h2>Gene categories</h2>
<p>Over the strain's testable stress units: not measured (in all), silent (measured, never up, down or mixed), up (up or mixed in at least one),
down only. Up genes split into several-stress vs one-stress where the strain has more than one testable stress kind, and stress-only vs also up
without stress in MIT9313 and MED4. Strains without a testable stress unit get no category.</p>
<h3>Read with</h3>
{CAT_HTML}
{table(cat_counts)}
{table(sub)}
{table(ct_show)}

<h2>Gene scores</h2>
{table(gsc_show)}

<h2>Checks</h2>
<ul>
<li>hli genes called up / down per testable time point against k in hli_timepoints.csv: {len(xk)} time points, {int((~xk['match']).sum())} mismatches.</li>
<li>{len(rc)} random cells (2 per value: {', '.join(sorted(rc.stratum.unique()))}) re-derived from fresh DE rows: {int(rc['match'].sum())} of {len(rc)} match.</li>
<li>3 gene scores recomputed by hand from raw DE rows: largest difference {float((hs.score_hand - hs.score_file).abs().max()):.2g}.</li>
</ul>
{table(rc)}
{table(hs)}
"""
page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>hli gene description</title>
<meta name="description" content="Described part (no p-values): hli gene x unit heatmaps per strain and per ortholog group, Prochlorococcus-only vs shared scores with the genome's own difference, gene categories, gene scores. Not yet reviewed.">
<style>{CSS}</style></head><body>{body}<script>{SORT_JS}</script></body></html>"""
(REP / "description.html").write_text(page, encoding="utf-8")
print("wrote", REP / "description.html", len(page), "bytes")
for x in lim:
    print("-", x)
