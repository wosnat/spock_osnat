"""Task D (exploratory re-reading, not a rule change): key results recomputed with NATL2A extended darkness
(unit NATL2A_darkness) treated as not interpretable. Files only; no KG calls. Approved files are read, never written.

1. Decision-rule walk without NATL2A_darkness (kinds testable / up / half threshold; one-sided Fisher as in
   analysis/scripts/02_hli_unit_calls.py: units testable in the up direction, stress vs not stress, hli up vs not,
   scipy.stats.fisher_exact(alternative='greater')). The original p = 0.121 is reproduced first.
   Variant: also drop NATL2A_dark_tolerant_line (class 'unclear').
2. hli-up stress units without darkness, with the ribosomal-protein down call (hli_up_with_ribosomal.csv).
3. Ortholog-group stress shares without darkness (og_stress_summary.csv panel b rules: testable units, measured
   cells up/down/mixed/not_changed; mixed counts toward up), against the genome stress rate without darkness
   (genome_unit_cells.csv, gene_set == 'genome').
4. Fig 3c rows without darkness (pooled target strains, stress side).
5. Per-strain gene scores (Fig S2) without darkness: the `scores` function of analysis/scripts/07_scores_categories.py,
   executed from its source (as 10_paper_figures.py does for Synechococcus) with stress_units = the target testable
   stress units minus NATL2A_darkness.
Outputs: evaluation/data/wd_rule_walk.csv, wd_fisher.csv, wd_ribosomal.csv, wd_group_shares.csv,
  wd_conserved_groups.csv, wd_fig3c_rows.csv, wd_scores_difference.csv, wd_gene_scores.csv
Run from repo root:
  uv run python -X utf8 analyses/2026-12-10-hli_non_med4_rerun/evaluation/scripts/06_without_darkness.py
"""
import ast
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import fisher_exact

A = Path("analyses/2026-12-10-hli_non_med4_rerun")
AD, MD, OUT = A / "analysis" / "data", A / "methods" / "data", A / "evaluation" / "data"
DARK = "NATL2A_darkness"
DTL = "NATL2A_dark_tolerant_line"
CALLED = ["up", "down", "mixed", "not_changed"]


def truthy(s):
    return s.astype(str).str.strip().str.lower().isin(["true", "1"])


uc = pd.read_csv(AD / "hli_unit_calls.csv", encoding="utf-8")
uc = uc[(uc.set_name == "hli") & (uc.family == "target")].copy()
for c in ("testable_up", "testable_down", "called_up"):
    uc[c] = truthy(uc[c])
p1 = json.loads((AD / "prediction1_reading.json").read_text(encoding="utf-8"))["target"]


# ---------------------------------------------------------------- 1. rule walk
def tab(df):
    a = int(((df["class"] == "stress") & df.called_up).sum())
    b = int(((df["class"] == "stress") & ~df.called_up).sum())
    c = int(((df["class"] == "not_stress") & df.called_up).sum())
    d = int(((df["class"] == "not_stress") & ~df.called_up).sum())
    return [[a, b], [c, d]]


def walk(drop, label):
    u = uc[~uc.unit_id.isin(drop)]
    st = u[(u["class"] == "stress") & u.testable_up]
    kinds_test = sorted(st.stress_kind.unique())
    kinds_up = sorted(st[st.called_up].stress_kind.unique())
    t_up = u[u["class"].isin(["stress", "not_stress"]) & u.testable_up]
    t = tab(t_up)
    orr, p = fisher_exact(t, alternative="greater")
    n_ns = int((t_up["class"] == "not_stress").sum())
    steps = [("1", "kinds testable < 4 (of 7 planned)", len(kinds_test), len(kinds_test) < 4),
             ("2", "no kind up", len(kinds_up), len(kinds_up) == 0),
             ("3", f"kinds up < half of testable kinds ({len(kinds_test)}/2 = {len(kinds_test) / 2})", len(kinds_up),
              len(kinds_up) < len(kinds_test) / 2),
             ("4a", "not-stress units testable (up) < 3", n_ns, n_ns < 3),
             ("4b", "one-sided Fisher p < 0.05", p, p < 0.05)]
    reading = None
    for s, _, _, met in steps:
        if met:
            reading = {"1": "too little data", "2": "not induced", "3": "stress-specific",
                       "4a": "broad response, stress selectivity not testable", "4b": "general stress response"}[s]
            break
    reading = reading or "broad response, stress selectivity not shown"
    rows = [dict(variant=label, step=s, test=tx, value=v, met=m) for s, tx, v, m in steps]
    rows.append(dict(variant=label, step="reading", test="", value=reading, met=""))
    fish = dict(variant=label, stress_up=t[0][0], stress_not_up=t[0][1], not_stress_up=t[1][0],
                not_stress_not_up=t[1][1], odds_ratio=orr, p_one_sided=p,
                kinds_testable=";".join(kinds_test), kinds_up=";".join(kinds_up),
                stress_units=";".join(sorted(t_up.loc[t_up["class"] == "stress", "unit_id"])),
                not_stress_units=";".join(sorted(t_up.loc[t_up["class"] == "not_stress", "unit_id"])))
    return rows, fish


r0, f0 = walk([], "original (check)")
assert f0["p_one_sided"] == p1["fisher"]["p_one_sided"], (f0["p_one_sided"], p1["fisher"]["p_one_sided"])
assert [[f0["stress_up"], f0["stress_not_up"]], [f0["not_stress_up"], f0["not_stress_not_up"]]] == p1["fisher"]["table"]["values"]
r1, f1 = walk([DARK], "without NATL2A darkness")
r2, f2 = walk([DARK, DTL], "without NATL2A darkness and the dark-tolerant line")
f2["same_as_without_darkness"] = all(f1[k] == f2[k] for k in ("stress_up", "stress_not_up", "not_stress_up", "not_stress_not_up"))
pd.DataFrame(r0 + r1 + r2).to_csv(OUT / "wd_rule_walk.csv", index=False, encoding="utf-8")
fisher = pd.DataFrame([f0, f1, f2])
fisher.to_csv(OUT / "wd_fisher.csv", index=False, encoding="utf-8")

# ---------------------------------------------------------------- 2. ribosomal coincidence
rib = pd.read_csv(AD / "hli_up_with_ribosomal.csv", encoding="utf-8")
rib = rib[(rib.family == "target") & (rib["class"] == "stress") & (rib.unit_id != DARK)]
rib = rib[["unit_id", "stress_kind", "hli_unit_call", "hli_q_up", "ribosomal_unit_call", "ribosomal_called_down", "ribosomal_q_down"]]
rib.to_csv(OUT / "wd_ribosomal.csv", index=False, encoding="utf-8")

# ---------------------------------------------------------------- 3. group shares (panel b rules)
gu = pd.read_csv(AD / "gene_unit_cells.csv", encoding="utf-8")
gu = gu[truthy(gu.unit_testable_either) & gu["class"].isin(["stress", "not_stress"]) & gu.cell.isin(CALLED)
        & (gu.role == "target")].copy()
gu["gkey"] = gu.group_id.fillna("no group")


def tally(df):
    n = len(df)
    up, dn, mx = (int((df.cell == k).sum()) for k in ("up", "down", "mixed"))
    return dict(n_cells=n, n_up=up, n_down=dn, n_mixed=mx, share_up=(up + mx) / n if n else np.nan,
                share_down=(dn + mx) / n if n else np.nan)


og = pd.read_csv(AD / "og_stress_summary.csv", encoding="utf-8")
ogb = og[(og.panel == "b") & (og.column == "stress (all kinds)")].set_index("group")
gen = pd.read_csv(AD / "genome_unit_cells.csv", encoding="utf-8")
gen = gen[(gen.gene_set == "genome") & (gen["class"] == "stress") & gen.cell.isin(CALLED)]
g_all, g_wd = tally(gen), tally(gen[gen.unit_id != DARK])
base = pd.read_csv(AD / "og_stress_baseline.csv", encoding="utf-8")
b0 = base[(base.scope == "pooled") & (base.side == "stress")].iloc[0]
assert g_all["n_cells"] == b0.n_cells and np.isclose(g_all["share_up"], b0.share_up)
rows = []
for g, d in gu[gu["class"] == "stress"].groupby("gkey"):
    a = tally(d)
    w = tally(d[d.unit_id != DARK])
    # with-darkness tally reproduces the approved panel b
    assert a["n_cells"] == ogb.loc[g, "n_cells"] and a["n_up"] == ogb.loc[g, "n_up"], g
    rows.append(dict(group=g, tag=ogb.loc[g, "tag"], n_with=a["n_cells"], share_up_with=a["share_up"],
                     n_without=w["n_cells"], up_without=w["n_up"], mixed_without=w["n_mixed"],
                     share_up_without=w["share_up"], above_genome_with=a["share_up"] > g_all["share_up"],
                     above_genome_without=(w["share_up"] > g_wd["share_up"]) if w["n_cells"] else None))
gs = pd.DataFrame(rows)
gs["genome_rate_with"] = g_all["share_up"]
gs["genome_rate_without"] = g_wd["share_up"]
gs.to_csv(OUT / "wd_group_shares.csv", index=False, encoding="utf-8")
cons = []
for g in sorted(gu.loc[gu.breadth == "shared", "gkey"].unique()):
    d = gu[(gu.gkey == g) & (gu["class"] == "stress")]
    for lab, dd in (("with darkness", d), ("without darkness", d[d.unit_id != DARK])):
        cons.append(dict(group=g, variant=lab, **tally(dd)))
pd.DataFrame(cons).to_csv(OUT / "wd_conserved_groups.csv", index=False, encoding="utf-8")

# ---------------------------------------------------------------- 4. Fig 3c rows
st = gu[gu["class"] == "stress"]
f3 = []
for lab, m in (("Prochlorococcus-specific", st.breadth == "pro_only"),
               ("Prochlorococcus core", (st.breadth == "pro_only") & (st.core_or_accessory == "core")),
               ("Prochlorococcus accessory", (st.breadth == "pro_only") & (st.core_or_accessory == "accessory")),
               ("conserved", st.breadth == "shared")):
    for var, dd in (("with darkness", st[m]), ("without darkness", st[m & (st.unit_id != DARK)])):
        f3.append(dict(row=lab, variant=var, **tally(dd)))
f3 = pd.DataFrame(f3)
bss = pd.read_csv(AD / "breadth_stress_summary.csv", encoding="utf-8")
chk = bss[(bss.scope == "pooled") & (bss.block == "target") & (bss.side == "stress") & (bss.breadth == "pro_only") & (bss.subset == "all")].iloc[0]
assert f3.loc[(f3.row == "Prochlorococcus-specific") & (f3.variant == "with darkness"), "n_cells"].item() == chk.n_cells
f3.to_csv(OUT / "wd_fig3c_rows.csv", index=False, encoding="utf-8")

# ---------------------------------------------------------------- 5. gene scores
src7 = (A / "analysis" / "scripts" / "07_scores_categories.py").read_text(encoding="utf-8")
fn = next(n for n in ast.parse(src7).body if isinstance(n, ast.FunctionDef) and n.name == "scores")
tu = pd.read_csv(MD / "testable_units.csv", encoding="utf-8", keep_default_na=False)
tu["testable_either"] = truthy(tu.testable_either)
su_all = tu[(tu.role == "target") & (tu["class"] == "stress") & tu.testable_either]
gc = pd.read_csv(AD / "gene_calls.csv", encoding="utf-8", keep_default_na=False)
gc["kept_gene_level"] = truthy(gc.kept_gene_level)
hli = pd.read_csv(MD / "hli_set.csv", encoding="utf-8", keep_default_na=False)


def run_scores(units):
    ns = {"pd": pd, "stress_units": units}
    exec(compile(ast.Module(body=[fn], type_ignores=[]), "07_scores_categories.py:scores", "exec"), ns)
    sc, _ = ns["scores"](gc[gc.role == "target"])
    return sc.merge(hli[["locus_tag", "breadth", "core_or_accessory"]], on="locus_tag", how="left")


sc_all = run_scores(su_all)
sc_wd = run_scores(su_all[su_all.unit_id != DARK])
# with all units the function reproduces the approved gene_scores.csv
appr = pd.read_csv(AD / "gene_scores.csv", encoding="utf-8")
m = appr[appr.family == "target"].merge(sc_all[["locus_tag", "score"]], on="locus_tag", suffixes=("", "_re"))
assert np.allclose(m.score.fillna(-1), m.score_re.fillna(-1)), "score function does not reproduce gene_scores.csv"
sc_wd.to_csv(OUT / "wd_gene_scores.csv", index=False, encoding="utf-8")
drows = []
for var, sc in (("with darkness", sc_all), ("without darkness", sc_wd)):
    for org in sorted(sc.organism.unique()):
        h = sc[(sc.organism == org) & sc.score.notna()]
        po, sh = h[h.breadth == "pro_only"], h[h.breadth == "shared"]
        drows.append(dict(variant=var, strain=org.replace("Prochlorococcus ", ""), n_pro=len(po), mean_pro=po.score.mean(),
                          n_conserved=len(sh), mean_conserved=sh.score.mean(), difference=po.score.mean() - sh.score.mean(),
                          units=";".join(sorted(set(";".join(h.units_used).split(";"))))))
dd = pd.DataFrame(drows)
avg = dd.groupby("variant").difference.agg(["mean", "count"]).reset_index()
for r in avg.itertuples():
    dd = pd.concat([dd, pd.DataFrame([dict(variant=r.variant, strain=f"average over {r.count} strains (equal weight)",
                                           difference=r.mean)])], ignore_index=True)
bd = pd.read_csv(AD / "breadth_difference.csv", encoding="utf-8")
ref = bd[(bd.metric == "score") & (bd.set == "hli") & (bd.comparison == "pro_only minus shared") & (bd.family == "target")]
for r in ref.itertuples():
    mine = dd[(dd.variant == "with darkness") & (dd.strain == r.strain)]
    if len(mine):
        assert np.isclose(mine.difference.item(), r.difference), r.strain
dd.to_csv(OUT / "wd_scores_difference.csv", index=False, encoding="utf-8")

# ---------------------------------------------------------------- print
pd.set_option("display.width", 250, "display.max_colwidth", 90, "display.max_rows", 200)
print("1. rule walk\n", pd.DataFrame(r0 + r1 + r2).to_string(index=False))
print("\n   Fisher\n", fisher.drop(columns=["stress_units", "not_stress_units"]).to_string(index=False))
print("\n2. ribosomal\n", rib.to_string(index=False))
print(f"\n3. genome stress rate: with {g_all['share_up']:.4f} (n {g_all['n_cells']}), without {g_wd['share_up']:.4f} (n {g_wd['n_cells']})")
print(gs.round(3).to_string(index=False))
print("groups above genome (with / without):", int(gs.above_genome_with.sum()), "/", int(gs.above_genome_without.fillna(False).sum()),
      "of", len(gs))
print("not above without darkness:", list(gs.loc[gs.above_genome_without != True, "group"]))  # noqa: E712
print("\n   conserved groups\n", pd.DataFrame(cons).round(3).to_string(index=False))
print("\n4. Fig 3c rows\n", f3.round(3).to_string(index=False))
print("\n5. score differences\n", dd.round(3).drop(columns=["units"]).to_string(index=False))
