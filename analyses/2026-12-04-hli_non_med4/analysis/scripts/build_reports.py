"""Build analysis/reports/test.html from analysis/data/ (self-contained: inline CSS/JS, no network).
Pages are rebuilt from the data, never edited by hand. Words here are labels and definitions only;
interpretation belongs to notebook.md (main thread). Style and table helper copied from
methods/scripts/build_reports.py (not imported: importing it would rebuild the methods page).

Run from the repo root:
  uv run python analyses/2026-12-04-hli_non_med4/analysis/scripts/build_reports.py
"""
import html
import json
from pathlib import Path

import numpy as np
import pandas as pd

AN = Path(__file__).resolve().parents[1]
D, REP = AN / "data", AN / "reports"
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
.banner{border:1px solid var(--ink);padding:6px 10px;display:inline-block;font-weight:600;margin:6px 0}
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


def table(df, tag_cols=("call", "unit_call", "hli_unit_call", "ribosomal_unit_call")):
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


rd = json.loads((D / "prediction1_reading.json").read_text(encoding="utf-8"))
steps = pd.read_csv(D / "prediction1_steps.csv", encoding="utf-8")
kc = pd.read_csv(D / "hli_kind_calls.csv", encoding="utf-8", keep_default_na=False)
uc = pd.read_csv(D / "hli_unit_calls.csv", encoding="utf-8")
ss = pd.read_csv(D / "hli_strain_summary.csv", encoding="utf-8", keep_default_na=False)
sc = pd.read_csv(D / "sensitivity_checks.csv", encoding="utf-8", keep_default_na=False)
m8 = pd.read_csv(D / "hli_up_with_ribosomal.csv", encoding="utf-8")
ft = pd.read_csv(D / "test_table.csv", encoding="utf-8")
xc = pd.read_csv(D / "qc_hli_crosscheck.csv", encoding="utf-8")
hv = pd.read_csv(D / "qc_hand_unit_p.csv", encoding="utf-8")
idg = pd.read_csv(D / "qc_sens_d_identical_copies.csv", encoding="utf-8")
qa = pd.read_csv(D / "qc_sens_a_array_universe.csv", encoding="utf-8")

t = rd["target"]
f = t.get("fisher", {})
fv = f.get("table", {}).get("values", [[None, None], [None, None]])
uc["call"] = uc["unit_call"].replace({"not_up": "not called"})
uc = uc.merge(m8[["family", "unit_id", "ribosomal_called_down"]], on=["family", "unit_id"], how="left")
ucols = ["organism", "class", "stress_kind", "unit_id", "status", "unit_p_up", "bh_q_up", "unit_p_down", "bh_q_down",
         "call", "mixed", "up_at_k_of_n", "down_at_k_of_n", "min_p_experiment_up", "ribosomal_called_down",
         "bh_family_size_up", "bh_family_size_down"]
kcols = ["label", "units", "testable_up", "testable_either", "up", "units_up", "experiment_carrying_up", "unit_q_up",
         "mixed", "units_down", "unit_calls"]
fl = sc[sc["flag"] != ""]
sc_show = sc[["check", "family", "unit_id", "direction", "main_unit_p", "main_q", "main_called", "check_unit_p", "check_q",
              "check_called", "call_lost", "call_gained", "flag", "detail"]]
xc_mis = int((~(xc.k_match & xc.set_match & xc.changed_match & xc.background_match)).sum())
step_rows = "".join(
    f"<tr><td>{html.escape(str(s['step']))}</td><td>{html.escape(str(s['test']))}</td><td class=num>{fmt(s['value'])}</td>"
    f"<td>{fmt(bool(s['met']))}</td><td>{html.escape(str(s['reading_if_met']))}</td></tr>"
    for _, s in steps[steps.family == "target"].iterrows())
med_rows = "".join(
    f"<tr><td>{html.escape(str(s['step']))}</td><td>{html.escape(str(s['test']))}</td><td class=num>{fmt(s['value'])}</td>"
    f"<td>{fmt(bool(s['met']))}</td><td>{html.escape(str(s['reading_if_met']))}</td></tr>"
    for _, s in steps[steps.family != "target"].iterrows())
med = rd["MED4_reference_already_seen"]
STEP_HEAD = "<thead><tr><th>Step</th><th>Test</th><th>Value</th><th>Met</th><th>Reading if met</th></tr></thead>"

body = f"""
<h1>Prediction 1: the hli test</h1>
<p class="lead">hli analysis outside MED4 — analysis milestone, phase A. <b>Not yet reviewed.</b> Tables built from
<code>analysis/data/</code> with the method frozen at the methods approval (hli_method.py, testable.csv). MED4 is a reference, already seen,
and does not count.</p>

<h2>Decision rule, step by step (target Prochlorococcus strains)</h2>
<p class="banner">Mechanical outcome: {html.escape(str(t['reading']))} (step {t['step_reached']} reached)</p>
<div class="wrap"><table>{STEP_HEAD}<tbody>{step_rows}</tbody></table></div>
<ul>
<li>Kinds testable ({t['n_kinds_testable_up']} of {t.get('n_kinds_planned', 7)}; kind testable = at least one unit testable in the up direction;
either direction: {t['n_kinds_testable_either']}): {html.escape(', '.join(t['kinds_testable_named']))}. Not testable: {html.escape(', '.join(t['kinds_not_testable']))}.</li>
<li>Kinds up ({t['n_kinds_up']}): {html.escape(', '.join(t['kinds_up_named']))}. Mixed: {html.escape(', '.join(t['mixed_named']) or 'none')}.</li>
<li>Testable, not up: {html.escape(', '.join(t['kinds_testable_not_up_named']))}.</li>
</ul>
<h3>Fisher test (one-sided, stress more often up), units testable in the up direction</h3>
<div class="wrap" style="max-width:520px"><table><thead><tr><th></th><th>hli up</th><th>hli not up</th></tr></thead><tbody>
<tr><td>stress units</td><td class=num>{fv[0][0]}</td><td class=num>{fv[0][1]}</td></tr>
<tr><td>not-stress units</td><td class=num>{fv[1][0]}</td><td class=num>{fv[1][1]}</td></tr></tbody></table></div>
<p>p (one-sided) = {fmt(f.get('p_one_sided'))}; odds ratio = {fmt(f.get('odds_ratio'))}. Same table with units testable in either direction:
{html.escape(str(f.get('either_direction_table')))}, p = {fmt(f.get('either_direction_p'))}.
Stress units: {html.escape(', '.join(f.get('stress_units', [])))}. Not-stress units: {html.escape(', '.join(f.get('not_stress_units', [])))}.</p>
<p class="note">Unclear units are in the Benjamini–Hochberg correction but in no reading. Every kind is named "kind (strain)".</p>

<h3>MED4 (reference, already seen): the same steps</h3>
<p>Outcome: {html.escape(str(med['reading']))} (step {med['step_reached']}). Kinds testable {med['n_kinds_testable_up']} of
{med['n_kinds_in_family']}; up: {html.escape(', '.join(med['kinds_up_named']))}.</p>
<div class="wrap"><table>{STEP_HEAD}<tbody>{med_rows}</tbody></table></div>

<h2>Stress kind × strain</h2>
<h3>Target strains</h3>
{table(kc[kc.family == "target"][kcols])}
<h3>MED4 (reference, already seen)</h3>
{table(kc[kc.family == "MED4"][kcols])}

<h2>Per-strain summary</h2>
{table(ss)}

<h2>Unit calls</h2>
<p>Simes over an experiment's testable time points, Simes over the unit's experiments, Benjamini–Hochberg per direction over every testable unit of
the family; called at q &lt; 0.05. "up at k of n" = testable time points with raw p &lt; 0.05. ribosomal_called_down: the ribosomal-protein set
called down in the same unit (shown for hli up calls; decision M8; description only).</p>
<h3>Target strains</h3>
{table(uc[uc.family == "target"][ucols])}
<h3>MED4 (reference, already seen)</h3>
{table(uc[uc.family == "MED4"][ucols])}

<h2>hli up calls beside ribosomal proteins (M8)</h2>
{table(m8.drop(columns=["organism"]))}

<h2>Sensitivity checks (none changes a call)</h2>
<p><b>Flags raised: {len(fl)}.</b> {html.escape('; '.join(f"{r.unit_id} {r.direction}: {r.flag} ({r.check})" for r in fl.itertuples()))}</p>
<ul>
<li><b>a, M7 array universe:</b> MIT9313 target units with tables listing only significant genes, background N = MIT9313 nitrogen microarray table
({int(qa['N'].iloc[0])} genes) instead of the genome; k, M, K kept; power floor recomputed. Testable time points changed:
{int((qa['testable_genome'] != qa['testable_array']).sum())}. Changed genes absent from that gene list, per time point: max
{int(qa['changed_not_on_array'].max())} (MIT9313 iron 53 h up: 23 of 41).</li>
<li><b>b, block check:</b> hli blocks counted as one gene; this unit's p swapped in, others unchanged, BH redone. Down calls shown too (outside the plan).</li>
<li><b>c, kind-B:</b> the strain's kind-B genes added to hli; family re-tested and BH redone.</li>
<li><b>d, identical non-neighbour copies:</b> {len(idg)} groups of identical amino-acid sequence in different blocks
({int(idg['n_genes'].sum())} genes); each group counted as one gene; family re-tested and BH redone. No identical group has two members in one block.</li>
<li><b>e, NATL2A axenic darkness:</b> its unit p put in place of the coculture darkness p, BH redone.</li>
</ul>
{table(sc_show)}
<h3>Identical-copy groups (check d)</h3>
{table(idg)}

<h2>Every hli test with background and flags</h2>
{table(ft)}

<h2>Checks</h2>
<ul>
<li>hli counts per time point (k, set size in background, genes changed, background size) against gene_set_enrichment's own counts:
{len(xc)} rows, {xc_mis} mismatches; largest |hand p − tool p| = {fmt(xc['p_absdiff'].max())}.</li>
<li>Three unit p-values recomputed by hand (scipy hypergeom + a separate Simes): largest relative difference {fmt(hv['rel_diff'].max())}.</li>
</ul>
{table(hv)}
"""
page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Prediction 1 test</title>
<meta name="description" content="hli set-level test in the target strains: decision-rule walk-through, kind x strain calls, unit calls (MED4 beside), sensitivity flags, ribosomal-down column, every test with flags. Not yet reviewed.">
<style>{CSS}</style></head><body>{body}<script>{SORT_JS}</script></body></html>"""
(REP / "test.html").write_text(page, encoding="utf-8")
print("wrote", REP / "test.html", len(page), "bytes")
