"""Build methods/reports/controls.html from methods/data/ (self-contained: inline CSS/JS, no network).
Pages are rebuilt from the data, never edited by hand. Words here are labels and definitions only;
interpretation belongs to notebook.md (main thread).

Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/methods/scripts/build_reports.py
"""
import html
from pathlib import Path

import numpy as np
import pandas as pd

M = Path(__file__).resolve().parents[1]
D, REP = M / "data", M / "reports"
REP.mkdir(exist_ok=True)

CSS = """
:root{--bg:#fcfcfb;--ink:#1f1f1d;--muted:#6b6b66;--rule:#d9d8d4;--up:#eb6834;--down:#2a78d6;--mid:#f0efec;--card:#ffffff}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#1a1a19;--ink:#ecebe8;--muted:#a3a29d;--rule:#3a3a37;--up:#d95926;--down:#3987e5;--mid:#383835;--card:#222220}}
:root[data-theme="dark"]{--bg:#1a1a19;--ink:#ecebe8;--muted:#a3a29d;--rule:#3a3a37;--up:#d95926;--down:#3987e5;--mid:#383835;--card:#222220}
body{background:var(--bg);color:var(--ink);font:14px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;margin:0 auto;padding:24px 16px;max-width:1400px}
h1{font-size:22px;margin:0 0 4px} h2{font-size:17px;margin:28px 0 8px;border-bottom:1px solid var(--rule);padding-bottom:4px}
p.lead,.note{color:var(--muted)} .note{font-size:12px}
table{border-collapse:collapse;font-size:12px;width:100%;background:var(--card)}
th,td{border-bottom:1px solid var(--rule);padding:3px 6px;text-align:left;vertical-align:top}
th{cursor:pointer;position:sticky;top:0;background:var(--card)} td.num{text-align:right;font-variant-numeric:tabular-nums}
.wrap{overflow-x:auto;max-height:560px;overflow-y:auto;border:1px solid var(--rule)}
.tag{display:inline-block;padding:0 6px;border-radius:3px;font-weight:600}
.tag.up{color:var(--up);border:1px solid var(--up)} .tag.down{color:var(--down);border:1px solid var(--down)}
.tag.fail{border:1px solid var(--ink)} .tag.pass{border:1px solid var(--muted)}
@media print{.wrap{max-height:none;overflow:visible}tr{page-break-inside:avoid}body{background:#fff;color:#000}}
"""
SORT_JS = """
document.querySelectorAll('table.sortable').forEach(tbl=>{tbl.querySelectorAll('th').forEach((th,i)=>{th.addEventListener('click',()=>{
 const b=tbl.tBodies[0];const rows=[...b.rows];const asc=th.dataset.asc!=='1';th.dataset.asc=asc?'1':'0';
 rows.sort((x,y)=>{let a=x.cells[i].dataset.v??x.cells[i].textContent,c=y.cells[i].dataset.v??y.cells[i].textContent;
  const na=parseFloat(a),nc=parseFloat(c);if(!isNaN(na)&&!isNaN(nc))return asc?na-nc:nc-na;return asc?a.localeCompare(c):c.localeCompare(a)});
 rows.forEach(r=>b.appendChild(r))})})});
"""
TAGS = {"up": "up", "down": "down", "pass": "pass", "fail_removed_from_unit": "fail"}


def fmt(v):
    if isinstance(v, (bool, np.bool_)):
        return "yes" if v else "no"
    if isinstance(v, (float, np.floating)):
        if np.isnan(v):
            return ""
        if v != 0 and (abs(v) < 1e-3 or abs(v) >= 1e5):
            return f"{v:.2e}"
        return f"{v:.4g}"
    return "" if v is None else str(v)


def table(df, tag_cols=("call", "marker_status", "unit_call")):
    head = "".join(f"<th>{html.escape(str(c))}</th>" for c in df.columns)
    tagged = [c in tag_cols for c in df.columns]
    body = []
    for r in df.itertuples(index=False):
        cells = []
        for v, tg in zip(r, tagged):
            num = isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, (bool, np.bool_))
            dv = f' data-v="{v}"' if num and not (isinstance(v, float) and np.isnan(v)) else ""
            txt = html.escape(fmt(v))
            if tg and isinstance(v, str) and v in TAGS:
                txt = f'<span class="tag {TAGS[v]}">{txt}</span>'
            cells.append(f'<td{dv}{" class=num" if num else ""}>{txt}</td>')
        body.append("<tr>" + "".join(cells) + "</tr>")
    return f'<div class="wrap"><table class="sortable"><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'


lo = pd.read_csv(D / "control_med4_light_onset.csv", encoding="utf-8")
mc = pd.read_csv(D / "marker_checks.csv", encoding="utf-8")
mg = pd.read_csv(D / "marker_gene_calls.csv", encoding="utf-8")
tu = pd.read_csv(D / "testable_units.csv", encoding="utf-8", keep_default_na=False)
cc = pd.read_csv(D / "comparison_set_calls.csv", encoding="utf-8")
rb = pd.read_csv(D / "qc_ribosomal_negative_control.csv", encoding="utf-8")
hc = pd.read_csv(D / "qc_hli_counts.csv", encoding="utf-8")
bs = pd.read_csv(D / "hli_blocks_summary.csv", encoding="utf-8")
gs = pd.read_csv(D / "qc_gene_set_sizes.csv", encoding="utf-8")

verdict = lo["verdict"].iloc[0]
n_t, n_u = int(lo["verdict_testable_up"].iloc[0]), int(lo["verdict_called_up"].iloc[0])
lo_show = lo[["unit_id", "in_check", "direction", "timepoint", "k_hli_changed", "n_hli_in_background", "n_changed",
              "n_background", "power_floor", "testable", "pvalue", "condition_p_simes", "bh_family_size", "bh_q", "called"]].copy()
lo_show["call"] = np.where(lo_show["called"], lo_show["direction"], "")
mk_show = mc[mc["marker_status"].isin(["pass", "fail_removed_from_unit"])][
    ["organism", "experiment_id", "unit_id", "marker_set", "kept_timepoints", "n_names", "n_names_measured",
     "names_not_measured", "n_names_up", "n_needed", "marker_status", "names_up",
     "n_names_up_without_fragments", "pass_without_fragments", "with_without_disagree",
     "n_up_per_copy", "n_markers_per_copy", "pass_per_copy"]]
mg_show = mg[["organism", "experiment_id", "marker_set", "locus_tag", "gene_name", "timepoint", "table_scope",
              "expression_status", "log2fc", "padj", "call", "response_matrix_call", "pseudogene_fragment"]]
tu_show = tu[tu["role"].isin(["target", "reference_MED4"])][
    ["role", "organism", "class", "stress_kind", "unit_id", "marker_status", "experiments_removed_by_markers",
     "n_timepoints_kept", "n_testable_up", "n_testable_down", "testable_up", "testable_down", "testable_either"]]
cc["call"] = cc["unit_call"].replace({"not_up": "not called"})
cc_show = cc[["family", "set_name", "organism", "class", "stress_kind", "unit_id", "unit_p_up", "bh_q_up",
              "unit_p_down", "bh_q_down", "call", "mixed", "up_at_k_of_n", "down_at_k_of_n", "bh_family_size_up",
              "bh_family_size_down"]]
rbr = rb.iloc[0]
_tt = pd.read_csv(D / "testable.csv", encoding="utf-8")
FLOOR_MAX = int(_tt["power_floor"].max())
assert not ((~_tt["passes_floor"]) & _tt["passes_10_gene"]).any(), "reading rule (a) no longer holds"

body = f"""
<h1>Methods controls</h1>
<p class="lead">hli analysis outside MED4 — methods milestone. Tables built from <code>methods/data/</code>; reviewed (critic pass 1, 2026-12-06; see <code>methods/critical_review.md</code>).</p>

<h2>Reading rules</h2>
<ul>
<li><b>Power floor.</b> The floor is 1 whenever fewer than 5% of the background changed in that direction (one changed hli gene then
already gives p = K/N &lt; 0.05); its largest value here is {FLOOR_MAX} and no time point passes the 10-gene rule yet fails the floor, so in practice
the 10-gene rule decides which time points are testable.</li>
<li><b>Absent genes.</b> A gene absent from a table that lists only significant (or filtered) genes is read as "not significant" (plan step 5);
absent from an all-genes table it is "not measured". The explorer's <code>response_matrix</code> reads absence from a filtered table as
"not known"; 3 MIT9313 phosphate marker cells (PMT0508, PMT_0996, PMT_0997 at 24 h) differ for this reason.</li>
<li><b>"Up at k of n time points"</b> counts the unit's testable time points with raw time-point p &lt; 0.05.</li>
</ul>

<h2>MED4 light-onset known-answer control</h2>
<p>hli set (MED4, 23 genes) per light condition vs darkness; raw time-point p from gene_set_enrichment; Simes over testable
time points; Benjamini–Hochberg over the testable conditions of blue, red, white 13 and white 55, per direction; called at q &lt; 0.05.
Rule: at least 3 conditions testable and at least 3 called up. Green and DCMU are shown beside, outside the correction and the rule.</p>
<p><b>Result: {html.escape(verdict)}</b> — testable (up): {n_t} of 4; called up: {n_u}.</p>
{table(lo_show)}
<p class="note">k = hli genes changed in that direction; testable = at least 10 genes changed genome-wide and power floor ≤ hli genes in the background.
These tables list genes significant in any light condition; background = genome (approximate).</p>

<h2>Stress-marker checks</h2>
<p>Markers are counted by gene name (copies of one name count once; a name is up if any copy is up at one or more kept time points).
Pass: at least half of the names measured at one or more kept time points are up (iron: 1 of 2); unmeasured names are listed. The earlier
per-copy count is shown for comparison. A failing experiment is removed from its unit. MIT9313 phosphate is also computed without the two phoR fragments the KG calls likely pseudogenes; the call uses the frozen set.</p>
{table(mk_show)}
<h3>Marker calls per time point</h3>
{table(mg_show)}
<p class="note">call = module rule; response_matrix_call = the explorer's response_matrix cell, as an independent read.</p>

<h2>Testable units after marker checks</h2>
<p>Testable in a direction = at least one remaining experiment has a testable time point in that direction (set by hli, used for every gene set).</p>
{table(tu_show)}

<h2>Comparison-set calls</h2>
<p>Ribosomal proteins (Cyanorak K.2), chaperones (D.4), oxidative stress (D.1.4), photosystem II (J.8). Simes chain per unit; BH per gene set and
direction over every testable unit of the family (target strains; MED4 separately). "up at k of n" = testable time points with raw p &lt; 0.05.</p>
<p><b>Ribosomal proteins, target stress units:</b> {int(rbr['n_stress_units'])} units, {int(rbr['n_testable_up'])} testable up,
{int(rbr['n_called_up'])} called up; {int(rbr['n_called_down'])} called down ({html.escape(str(rbr['units_called_down']))}).</p>
{table(cc_show)}
<h3>Comparison sets against the plan's expectations (8 testable target stress units)</h3>
<div class="wrap"><table><thead><tr><th>Set</th><th>Expected (plan)</th><th>Observed</th><th>Met?</th></tr></thead><tbody>
<tr><td>Chaperones</td><td>up under some stresses</td><td>up in 0 stress units (only up call: NATL2A dark-tolerant line, unclear)</td><td>not met</td></tr>
<tr><td>Oxidative stress (D.1.4)</td><td>up under some stresses</td><td>no call in any unit, either direction</td><td>not met</td></tr>
<tr><td>Photosystem II</td><td>down in darkness and under nutrient stress</td><td>down: salt, plastic, MIT9313 nitrogen; <b>up</b> in NATL2A darkness; no call in MIT9313 iron or phosphorus</td><td>partly met</td></tr>
</tbody></table></div>
<p class="note">Ribosomal proteins are up in no unit, so the planned growth-linked flag cannot fire; at analysis each hli up call is shown beside whether ribosomal proteins are down in the same unit (decision M8).</p>

<h2>hli set</h2>
{table(hc)}
<h3>hli blocks (at most 3 other genes between neighbouring hli genes)</h3>
{table(bs)}

<h2>Gene-set sizes per strain</h2>
{table(gs)}
"""
page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Methods controls</title>
<meta name="description" content="MED4 light-onset control, stress-marker checks, testable units, comparison-set calls, hli set and block summary, gene-set sizes.">
<style>{CSS}</style></head><body>{body}<script>{SORT_JS}</script></body></html>"""
(REP / "controls.html").write_text(page, encoding="utf-8")
print("wrote", REP / "controls.html", len(page), "bytes")
