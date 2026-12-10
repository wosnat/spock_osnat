"""Analysis phase B, step 1-2: gene-level hli calls at every kept time point, and gene x unit cells.

Genes: every hli gene (methods/data/hli_set.csv) of the target Prochlorococcus strains (incl. MIT9301,
MIT9303), MED4, and the Synechococcus genes of the 4 shared ortholog groups.
Experiments: every experiment of the strain in methods/data/testable.csv except the MED4 light-onset control
class (not units). NATL2A axenic darkness (sensitivity only) is in gene_calls.csv but in no unit cell.
Kept time point for gene-level use (proposal step 5): kept by the proposal (in testable.csv) AND testable in
either direction for hli. Calls: hli_method.gene_call on differential_expression_by_gene rows
(listed / significant / direction from expression_status); call_detail separates "not significant (absent
from a significant-only table; counts as measured)" from a listed, non-significant row.
Unit cell: hli_method.unit_cell over the unit's kept time points; unit testable (either direction) from
methods/data/testable_units.csv (after marker checks); "blank" is assigned in the heatmap/score scripts
(a strain without such a unit), not here.

Cross-check: for every testable time point x direction in analysis/data/hli_timepoints.csv, the number of
hli genes called in that direction equals k_hli_changed.

Column unit_in_use: False for MIT0604 DNA-damage rows (removed by the marker check) and NATL2A axenic darkness.
Outputs (analysis/data/): gene_calls.csv, gene_unit_cells.csv, qc_gene_calls_vs_k.csv, qc_06_warnings.txt
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/analysis/scripts/06_gene_calls.py
"""
import sys
from pathlib import Path

import pandas as pd
from multiomics_explorer import GraphConnection, differential_expression_by_gene

A = Path("analyses/2026-12-10-hli_non_med4_rerun")
M, AN = A / "methods", A / "analysis"
sys.path.insert(0, str(M))
import hli_method as hm  # noqa: E402

D, OUT = M / "data", AN / "data"
hli = pd.read_csv(D / "hli_set.csv", encoding="utf-8", keep_default_na=False)
tt = pd.read_csv(D / "testable.csv", encoding="utf-8", keep_default_na=False)
tt["testable"] = tt["testable"].map(hm._truthy)
tu = pd.read_csv(D / "testable_units.csv", encoding="utf-8", keep_default_na=False)
for c in ("testable_up", "testable_down", "testable_either"):
    tu[c] = tu[c].map(hm._truthy)
ex = pd.read_csv(D / "experiments.csv", encoding="utf-8", keep_default_na=False)
tp_hli = pd.read_csv(OUT / "hli_timepoints.csv", encoding="utf-8", keep_default_na=False)

SHARED = sorted(hli.loc[hli["breadth"] == "shared", "group_id"].unique())
pro = hli[hli["organism"].str.startswith("Prochlorococcus")]
syn = hli[hli["organism"].str.startswith("Synechococcus") & hli["group_id"].isin(SHARED)]
genes = pd.concat([pro, syn], ignore_index=True)
print(f"genes: Prochlorococcus {len(pro)}, Synechococcus in the shared groups {len(syn)} ({syn['organism'].nunique()} strains); "
      f"shared groups {SHARED}")

use = tt[tt["class"] != "control"]
# kept time points (gene level): testable in either direction
kept = use.groupby(["organism", "experiment_id", "timepoint", "timepoint_order", "table_scope", "class",
                    "stress_kind", "unit_id", "role", "marker_status"], as_index=False)["testable"].any()
kept = kept.rename(columns={"testable": "kept_gene_level"})

rows, warns = [], []
with GraphConnection() as conn:
    for org, g in kept.groupby("organism"):
        tags = sorted(genes.loc[genes["organism"] == org, "locus_tag"])
        if not tags:
            continue
        ids = sorted(g["experiment_id"].unique())
        r = differential_expression_by_gene(organism=org, locus_tags=tags, experiment_ids=ids, limit=None, conn=conn)
        assert r["returned"] == r["total_matching"], org
        warns += [f"{org}: {w}" for w in r.get("warnings", [])]
        print(f"{org}: differential_expression_by_gene genes={len(tags)} experiments={len(ids)} "
              f"total_matching={r['total_matching']} returned={r['returned']}")
        de = {}
        for x in r["results"]:
            k = (x["locus_tag"], x["experiment_id"], x["timepoint"])
            assert k not in de, f"duplicate DE row {k}"
            de[k] = x
        for _, t in g.iterrows():
            for tag in tags:
                x = de.get((tag, t["experiment_id"], t["timepoint"]))
                status = x["expression_status"] if x else ""
                sig = status.startswith("significant")
                direction = status.replace("significant_", "") if sig else ""
                call = hm.gene_call(t["table_scope"], x is not None, sig, direction)
                if x is None and call == "not_changed":
                    detail = "not significant (absent from a significant-only table; counts as measured)"
                elif x is None:
                    detail = "not measured (absent from an all-genes table)"
                else:
                    detail = call
                rows.append({"locus_tag": tag, "organism": org, "experiment_id": t["experiment_id"],
                             "timepoint": t["timepoint"], "timepoint_order": t["timepoint_order"],
                             "table_scope": t["table_scope"], "class": t["class"], "stress_kind": t["stress_kind"],
                             "unit_id": t["unit_id"], "role": t["role"], "marker_status": t["marker_status"],
                             "kept_gene_level": t["kept_gene_level"], "listed": x is not None,
                             "expression_status": status, "log2fc": x["log2fc"] if x else None,
                             "padj": x["padj"] if x else None, "call": call, "call_detail": detail})
gc = pd.DataFrame(rows)
gc = gc.merge(genes[["locus_tag", "gene_name", "group_id", "breadth", "copies_in_strain", "core_or_accessory",
                     "block_id"]], on="locus_tag", how="left", validate="many_to_one")
# unit_in_use: False for experiments outside every unit (removed by the marker check; NATL2A axenic darkness)
gc["unit_in_use"] = ~((gc["marker_status"] == "fail_removed_from_unit") | (gc["class"] == "sensitivity_only"))
gc = gc.sort_values(["organism", "locus_tag", "unit_id", "experiment_id", "timepoint_order"])
gc.to_csv(OUT / "gene_calls.csv", index=False, encoding="utf-8")
print(f"gene_calls rows {len(gc)}; genes {gc.locus_tag.nunique()}; calls:\n{gc['call_detail'].value_counts().to_string()}")

# every target hli gene present
tgt = set(hli.loc[hli["role"] == "target", "locus_tag"])
miss = sorted(tgt - set(gc["locus_tag"]))
print(f"target hli genes {len(tgt)}; missing from gene_calls: {miss}")
assert not miss

# cross-check against k
xc = []
for _, r in tp_hli.iterrows():
    if not hm._truthy(r["testable"]):
        continue
    sub = gc[(gc.experiment_id == r["experiment_id"]) & (gc.timepoint == r["timepoint"])]
    n = int((sub["call"] == r["direction"]).sum())
    xc.append({"organism": r["organism"], "unit_id": r["unit_id"], "experiment_id": r["experiment_id"],
               "timepoint": r["timepoint"], "direction": r["direction"], "k_hli_timepoints": int(r["k_hli_changed"]),
               "n_gene_calls": n, "n_genes_in_rows": sub["locus_tag"].nunique(), "match": n == int(r["k_hli_changed"])})
xc = pd.DataFrame(xc)
xc.to_csv(OUT / "qc_gene_calls_vs_k.csv", index=False, encoding="utf-8")
print(f"cross-check vs k: {len(xc)} testable time points, mismatches {int((~xc['match']).sum())}")

# gene x unit cells
units = tu[tu["role"].isin(["target", "reference_MED4", "synechococcus"]) & (tu["class"] != "control")]
cells = []
for _, u in units.iterrows():
    org = u["organism"]
    g = gc[(gc.unit_id == u["unit_id"])]
    for tag in sorted(genes.loc[genes["organism"] == org, "locus_tag"]):
        gg = g[g.locus_tag == tag]
        cell = hm.unit_cell(gg["call"].tolist(), u["testable_either"], kept=gg["kept_gene_level"].tolist())
        kk = gg[gg["kept_gene_level"]]
        cells.append({"locus_tag": tag, "organism": org, "unit_id": u["unit_id"], "role": u["role"],
                      "class": u["class"], "stress_kind": u["stress_kind"], "unit_testable_either": u["testable_either"],
                      "marker_status": u["marker_status"], "cell": cell,
                      "n_kept_timepoints": len(kk), "n_measured": int((kk["call"] != "not_measured").sum()),
                      "n_up": int((kk["call"] == "up").sum()), "n_down": int((kk["call"] == "down").sum())})
cl = pd.DataFrame(cells).merge(genes[["locus_tag", "gene_name", "group_id", "breadth", "copies_in_strain",
                                      "core_or_accessory", "block_id"]], on="locus_tag", how="left")
cl.to_csv(OUT / "gene_unit_cells.csv", index=False, encoding="utf-8")
print(f"gene_unit_cells rows {len(cl)}:\n{cl.groupby(['role', 'cell']).size().to_string()}")
(OUT / "qc_06_warnings.txt").write_text("\n".join(sorted(set(warns))) + "\n", encoding="utf-8")
print(f"warnings ({len(set(warns))} distinct)")
for w in sorted(set(warns)):
    print("  ", w[:300])
