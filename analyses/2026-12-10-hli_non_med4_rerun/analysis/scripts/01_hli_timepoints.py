"""Analysis phase A, step 1: hli set-level test per time point x direction (target strains and MED4).

Same pipeline as methods/scripts/11_comparison_set_calls.py, with the hli set as the gene set:
per organism, one gene_set_enrichment call (background='auto', include_nonsignificant=True) over the
experiments of its units after the marker checks (testable.csv: role target / reference_MED4,
in_unit_after_markers, class != control), plus the NATL2A axenic darkness experiment (sensitivity only).
Raw p only. Testability is the frozen hli-defined one from methods/data/testable.csv.

Also stores the per-cluster DE inputs (changed genes, table background) from de_enrichment_inputs, for
the hand re-tests of the sensitivity checks (03), and cross-checks k / set size / changed / background
and the p-value against a hand hypergeometric from those inputs.

Outputs (analysis/data/):
  hli_timepoints.csv       every kept time point x direction: k, sizes, p, testable
  qc_hli_crosscheck.csv    tool counts vs builder counts, tool p vs hand p
  qc_de_inputs.json        changed genes (and all-genes table backgrounds) per cluster
  qc_01_warnings.txt       every warnings line the KG calls returned
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/analysis/scripts/01_hli_timepoints.py
"""
import json
import sys
from pathlib import Path

import pandas as pd
from multiomics_explorer import GraphConnection, de_enrichment_inputs, gene_set_enrichment

A = Path("analyses/2026-12-10-hli_non_med4_rerun")
M, AN = A / "methods", A / "analysis"
sys.path.insert(0, str(M))
import hli_method as hm  # noqa: E402

D, OUT = M / "data", AN / "data"
OUT.mkdir(parents=True, exist_ok=True)

tt = pd.read_csv(D / "testable.csv", encoding="utf-8", keep_default_na=False)
for c in ("testable", "in_unit_after_markers", "passes_10_gene", "passes_floor"):
    tt[c] = tt[c].map(hm._truthy)
hli = pd.read_csv(D / "hli_set.csv", encoding="utf-8")
fam_of = {"target": "target", "reference_MED4": "MED4"}
use = tt[tt["role"].isin(fam_of) & (tt["class"] != "control")
         & (tt["in_unit_after_markers"] | (tt["class"] == "sensitivity_only"))].copy()
use["family"] = use["role"].map(fam_of)

tps, xc, warns, cache = [], [], [], {}
with GraphConnection() as conn:
    for org, g in use.groupby("organism"):
        ids = sorted(g["experiment_id"].unique())
        hset = sorted(hli.loc[hli["organism"] == org, "locus_tag"])
        res = gene_set_enrichment(organism=org, experiment_ids=ids, gene_sets={"hli": hset},
                                  include_nonsignificant=True, conn=conn)
        warns += [f"{org} gene_set_enrichment: {w}" for w in res.warnings]
        print(f"{org}: gene_set_enrichment experiments={len(ids)} hli={len(hset)} "
              f"total_matching={res.total_matching if hasattr(res, 'total_matching') else 'n/a'} "
              f"rows={len(res.results)}")
        r = res.results[["cluster", "experiment_id", "timepoint", "direction", "term_id", "count", "gene_ratio",
                         "bg_ratio", "pvalue", "p_adjust", "fold_enrichment", "background_mode"]]
        r = r[r.term_id == "hli"].rename(columns={"background_mode": "tool_background_mode",
                                                  "p_adjust": "tool_p_adjust_not_used"})
        inp = de_enrichment_inputs(experiment_ids=ids, organism=org, direction="both", conn=conn)
        print(f"   de_enrichment_inputs clusters={len(inp.gene_sets)} not_found={len(inp.not_found)}")
        hs = set(hset)
        for key, genes in inp.gene_sets.items():
            md = inp.cluster_metadata[key]
            scope = md["table_scope"]
            cache[key] = {"organism": org, "experiment_id": md["experiment_id"], "timepoint": md["timepoint"],
                          "direction": md["direction"], "table_scope": scope, "changed": sorted(genes),
                          "background": sorted(inp.background[key]) if scope in hm.ALL_GENES_SCOPES else None}
        x = g.merge(r, on=["experiment_id", "timepoint", "direction"], how="left", validate="one_to_one")
        x["tool_row"] = x["pvalue"].notna()
        tps.append(x)
        # cross-check on every kept row
        for row in x.itertuples(index=False):
            key = next((k for k, v in cache.items() if v["experiment_id"] == row.experiment_id
                        and v["timepoint"] == row.timepoint and v["direction"] == row.direction), None)
            ch = set(cache[key]["changed"]) if key else set()
            if key and cache[key]["background"] is not None:
                bg = set(cache[key]["background"])
                n_bg, m_set = len(bg), len(hs & bg)
            else:
                n_bg, m_set = row.n_background, len(hs)
            k_b = len(hs & ch)
            p_hand = hm.hypergeom_upper(k_b, m_set, len(ch), n_bg)
            tk = tm = tn = tN = None
            if row.tool_row:
                tk, tn = (int(v) for v in row.gene_ratio.split("/"))
                tm, tN = (int(v) for v in row.bg_ratio.split("/"))
            xc.append({"organism": org, "experiment_id": row.experiment_id, "timepoint": row.timepoint,
                       "direction": row.direction, "cluster_key": key, "tool_row": row.tool_row,
                       "builder_k": k_b, "tool_k": tk, "builder_set_in_bg": m_set, "tool_set_in_bg": tm,
                       "builder_n_changed": len(ch), "tool_n_changed": tn, "testable_csv_n_changed": row.n_changed,
                       "builder_n_background": n_bg, "tool_n_background": tN,
                       "testable_csv_n_background": row.n_background,
                       "testable_csv_n_hli_in_background": row.n_hli_in_background,
                       "p_hand": p_hand, "p_tool": row.pvalue})

tp = pd.concat(tps, ignore_index=True)
tp["k_hli_changed"] = tp["count"].fillna(0).astype(int)
tp["n_hli_in_background_tool"] = [int(b.split("/")[0]) if isinstance(b, str) else None for b in tp["bg_ratio"]]
tp["pvalue"] = tp["pvalue"].fillna(1.0)
tp["approximate"] = tp["background_mode"] == "organism"
cols = ["family", "role", "organism", "class", "stress_kind", "unit_id", "experiment_id", "timepoint",
        "timepoint_order", "direction", "table_scope", "background_mode", "tool_background_mode", "approximate",
        "n_background", "n_changed", "n_hli_in_background", "n_hli_in_background_tool", "n_hli_in_strain",
        "k_hli_changed", "gene_ratio", "bg_ratio", "pvalue", "fold_enrichment", "tool_p_adjust_not_used",
        "passes_10_gene", "power_floor", "passes_floor", "testable", "marker_status", "in_unit_after_markers",
        "tool_row"]
tp = tp[cols].sort_values(["family", "class", "organism", "unit_id", "experiment_id", "timepoint_order", "direction"])
tp.to_csv(OUT / "hli_timepoints.csv", index=False, encoding="utf-8")

x = pd.DataFrame(xc)
x["k_match"] = x["tool_k"].isna() | (x["builder_k"] == x["tool_k"])
x["set_match"] = x["tool_set_in_bg"].isna() | (x["builder_set_in_bg"] == x["tool_set_in_bg"])
x["changed_match"] = (x["builder_n_changed"] == x["testable_csv_n_changed"]) & (
    x["tool_n_changed"].isna() | (x["builder_n_changed"] == x["tool_n_changed"]))
x["background_match"] = (x["builder_n_background"] == x["testable_csv_n_background"]) & (
    x["tool_n_background"].isna() | (x["builder_n_background"] == x["tool_n_background"]))
x["set_vs_testable_csv_match"] = x["builder_set_in_bg"] == x["testable_csv_n_hli_in_background"]
x["p_absdiff"] = (x["p_hand"] - x["p_tool"]).abs()
x.to_csv(OUT / "qc_hli_crosscheck.csv", index=False, encoding="utf-8")
print(f"\ncrosscheck rows {len(x)}; no tool row {int((~x.tool_row).sum())}; k mismatches {int((~x.k_match).sum())}; "
      f"set mismatches {int((~x.set_match).sum())}; changed mismatches {int((~x.changed_match).sum())}; "
      f"background mismatches {int((~x.background_match).sum())}; set vs testable.csv mismatches "
      f"{int((~x.set_vs_testable_csv_match).sum())}; max |p_hand - p_tool| {x['p_absdiff'].max():.3g}")
(OUT / "qc_de_inputs.json").write_text(json.dumps(cache), encoding="utf-8")
(OUT / "qc_01_warnings.txt").write_text("\n".join(sorted(set(warns))) + "\n", encoding="utf-8")
print(f"hli_timepoints rows {len(tp)}; testable {int(tp.testable.sum())}")
print(f"warnings ({len(set(warns))} distinct):")
for w in sorted(set(warns)):
    print("  ", w[:400])
