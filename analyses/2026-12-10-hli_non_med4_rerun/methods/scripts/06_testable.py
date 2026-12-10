"""Methods phase A, deliverable 5: testability per time point x direction, then per unit.

No hli calls are read. Inputs per test: the table's size or the genome size (background rule),
the number of genes changed genome-wide in that direction, and the number of hli genes in the
background (for an all-genes table: hli genes the table lists; otherwise every hli gene of the
strain). Counts come from de_enrichment_inputs (the explorer's builder for gene_set_enrichment).
The genome size used under background='auto' for tables that list only significant genes is read
from a gene_set_enrichment run with the ribosomal-protein set (bg_ratio denominator), which also
cross-checks every background size and changed count.

Power floor and testable rule: methods/hli_method.py (docstring section 1).
Outputs (methods/data/):
  testable.csv          one row per experiment x kept time point x direction
  testable_units.csv    one row per unit: testable up / down / either (before marker checks)
  qc_testable_crosscheck.csv  builder counts vs gene_set_enrichment counts
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/methods/scripts/06_testable.py
"""
import sys
from pathlib import Path

import pandas as pd
from multiomics_explorer import GraphConnection, de_enrichment_inputs, gene_set_enrichment, list_organisms

M = Path("analyses/2026-12-10-hli_non_med4_rerun/methods")
sys.path.insert(0, str(M))
import hli_method as hm  # noqa: E402

D = M / "data"
ex = pd.read_csv(D / "experiments.csv", encoding="utf-8", keep_default_na=False)
hli = pd.read_csv(D / "hli_set.csv", encoding="utf-8")
comp = pd.read_csv(D / "comparison_sets.csv", encoding="utf-8")
use = ex[(ex["class"] != "dropped") & (ex["role"] != "not_used_non_cyanorak")].copy()

rows, xc, warns = [], [], []
with GraphConnection() as conn:
    orgs = {r["organism_name"]: r for r in list_organisms(limit=None, conn=conn)["results"]}
    for org, g in use.groupby("organism"):
        ids = g["experiment_id"].tolist()
        kept = {e: set(k.split(";")) if k else set() for e, k in zip(g["experiment_id"], g["kept_timepoints"])}
        hli_org = set(hli.loc[hli["organism"] == org, "locus_tag"])
        inp = de_enrichment_inputs(experiment_ids=ids, organism=org, direction="both", conn=conn)
        rib = comp.loc[(comp["organism"] == org) & (comp["set_name"] == "ribosomal_proteins"), "locus_tag"].tolist()
        res = gene_set_enrichment(organism=org, experiment_ids=ids, gene_sets={"ribosomal_proteins": rib},
                                  include_nonsignificant=True, conn=conn)
        warns += [f"{org}: {w}" for w in res.warnings]
        rr = res.results.set_index("cluster")
        org_n = {int(b.split("/")[1]) for b, m in zip(rr["bg_ratio"], rr["background_mode"]) if m == "organism"}
        assert len(org_n) <= 1, (org, org_n)
        genome_n = org_n.pop() if org_n else None
        for key, genes in inp.gene_sets.items():
            md = inp.cluster_metadata[key]
            e, tp, d = md["experiment_id"], md["timepoint"], md["direction"]
            if tp not in kept[e]:
                continue
            scope = md["table_scope"]
            bg = set(inp.background[key])
            if scope == "all_detected_genes":
                n_bg, n_hli_bg, mode = len(bg), len(hli_org & bg), "table_scope"
            else:
                n_bg, n_hli_bg, mode = genome_n, len(hli_org), "organism"
            n_ch = len(genes)
            floor = hm.power_floor(n_bg, n_ch) if n_bg else None
            t = hm.timepoint_testable(n_ch, floor, n_hli_bg)
            rows.append({"organism": org, "experiment_id": e, "timepoint": tp, "timepoint_order": md.get("timepoint_order"),
                         "direction": d, "table_scope": scope, "background_mode": mode, "n_background": n_bg,
                         "n_changed": n_ch, "passes_10_gene": t["passes_10_gene"], "power_floor": floor,
                         "n_hli_in_background": n_hli_bg, "n_hli_in_strain": len(hli_org),
                         "passes_floor": t["passes_floor"], "testable": t["testable"]})
            # cross-check against the enrichment tool's own counts
            if key in rr.index:
                n_fg = int(rr.loc[key, "gene_ratio"].split("/")[1])
                n_bg_tool = int(rr.loc[key, "bg_ratio"].split("/")[1])
                xc.append({"cluster": key, "builder_n_changed": n_ch, "tool_n_changed": n_fg,
                           "builder_n_background": n_bg, "tool_n_background": n_bg_tool,
                           "tool_background_mode": rr.loc[key, "background_mode"], "our_mode": mode})
            else:
                xc.append({"cluster": key, "builder_n_changed": n_ch, "tool_n_changed": None,
                           "builder_n_background": n_bg, "tool_n_background": None,
                           "tool_background_mode": "skipped: " + str(res.why_skipped(key)), "our_mode": mode})
        print(f"{org}: genome size under auto = {genome_n}; list_organisms gene_count = {orgs.get(org, {}).get('gene_count')}")

tt = pd.DataFrame(rows)
tt = tt.merge(ex[["experiment_id", "class", "stress_kind", "unit_id", "role", "marker_set"]], on="experiment_id",
              how="left", validate="many_to_one")
tt = tt.sort_values(["role", "organism", "unit_id", "experiment_id", "timepoint_order", "direction"])
tt.to_csv(D / "testable.csv", index=False, encoding="utf-8")
x = pd.DataFrame(xc)
x["changed_match"] = (x["tool_n_changed"].isna()) | (x["builder_n_changed"] == x["tool_n_changed"])
x["background_match"] = (x["tool_n_background"].isna()) | (x["builder_n_background"] == x["tool_n_background"])
x["mode_match"] = x["tool_background_mode"].str.startswith("skipped") | (x["tool_background_mode"] == x["our_mode"])
x.to_csv(D / "qc_testable_crosscheck.csv", index=False, encoding="utf-8")
print(f"cross-check rows {len(x)}; changed mismatches {int((~x.changed_match).sum())}; "
      f"background mismatches {int((~x.background_match).sum())}; mode mismatches {int((~x.mode_match).sum())}; "
      f"skipped by tool {int(x.tool_n_changed.isna().sum())}")

# unit level (before marker checks): testable in a direction if any experiment has a testable time point
u = tt[tt["unit_id"] != ""].groupby(["role", "organism", "class", "stress_kind", "unit_id"])
units = u.apply(lambda g: pd.Series({
    "experiments": ";".join(sorted(g["experiment_id"].unique())),
    "n_timepoints_kept": g[["experiment_id", "timepoint"]].drop_duplicates().shape[0],
    "n_testable_up": int(g.loc[g.direction == "up", "testable"].sum()),
    "n_testable_down": int(g.loc[g.direction == "down", "testable"].sum()),
}), include_groups=False).reset_index()
units["testable_up"] = units["n_testable_up"] > 0
units["testable_down"] = units["n_testable_down"] > 0
units["testable_either"] = units["testable_up"] | units["testable_down"]
units.to_csv(D / "testable_units.csv", index=False, encoding="utf-8")
pd.set_option("display.width", 250)
print(units.drop(columns=["experiments"]).to_string(index=False))
sens = tt[tt["class"] == "sensitivity_only"]
print("\nsensitivity-only (NATL2A axenic darkness):")
print(sens[["timepoint", "direction", "n_background", "n_changed", "power_floor", "n_hli_in_background", "testable"]].to_string(index=False))
(D / "qc_06_warnings.txt").write_text("\n".join(warns) + "\n", encoding="utf-8")
print(f"\nwarnings lines: {len(warns)}")
for w in sorted(set(warns)):
    print("  ", w)
