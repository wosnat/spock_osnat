"""Plan step 4: per-experiment summary of the table checks on control genes.

Inputs: spike/data/table_qc.csv, experiment_classes.csv, control_genes.csv,
  experiments_by_strain.csv, med4_light_onset_qc.csv (scripts 01, 05).
Outputs: spike/data/qc_summary_by_experiment.csv (printed too) and
  spike/data/qc_marker_coverage.csv (stress tables: own markers listed per time point).
No fold-change values are read; marker presence in a significant-only table is
control data (it is a marker's result, not hli's).
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/spike/scripts/06_summarise_qc.py
"""
import ast
from pathlib import Path

import pandas as pd

D = Path("analyses/2026-12-10-hli_non_med4_rerun/spike/data")
q = pd.read_csv(D / "table_qc.csv", encoding="utf-8")
c = pd.read_csv(D / "experiment_classes.csv", encoding="utf-8")
cg = pd.read_csv(D / "control_genes.csv", encoding="utf-8")
ex = pd.read_csv(D / "experiments_by_strain.csv", encoding="utf-8")
q = q.merge(c[["experiment_id", "class", "stress_kind"]], on="experiment_id", how="left")


def lst(v):
    try:
        return ast.literal_eval(v) if isinstance(v, str) and v.startswith("[") else []
    except (ValueError, SyntaxError):
        return []


# genome-wide share changed per time point, from list_experiments counts
ex["share_up"] = ex["sig_up"] / ex["genes_in_table"]
ex["share_down"] = ex["sig_down"] / ex["genes_in_table"]
KIND_MARKERS = {"phosphorus": "phosphorus", "nitrogen": "nitrogen", "iron": "iron",
                "UV": "DNA damage", "DNA damage (mitomycin C)": "DNA damage"}
cov = []
for _, r in q.iterrows():
    mk = KIND_MARKERS.get(r["stress_kind"]) if isinstance(r["stress_kind"], str) else None
    if not mk:
        continue
    tags = set(cg.loc[(cg.organism == r.organism) & (cg.kind == mk), "locus_tag"])
    missing = set(lst(r["missing_targets"]))
    cov.append({"organism": r.organism, "experiment": r.experiment_name[:60], "timepoint": r.timepoint,
                "table_scope": r.table_scope, "marker_kind": mk, "markers": len(tags),
                "markers_listed": len(tags - missing)})
pd.DataFrame(cov).to_csv(D / "qc_marker_coverage.csv", index=False, encoding="utf-8")

g = q.groupby(["organism", "experiment_id"]).agg(
    cls=("class", "first"), kind=("stress_kind", "first"), name=("experiment_name", "first"),
    scope=("table_scope", "first"), n_tp=("timepoint", "size"),
    caveats=("data_caveats", lambda s: ";".join(sorted({x for v in s for x in lst(v)}))),
    absent=("absent_gene_means", lambda s: ";".join(sorted({str(v) for v in s if pd.notna(v)}))),
    neg_frac_min=("negative_fraction", "min"), neg_frac_max=("negative_fraction", "max"),
    extreme=("extreme_fc_count", "sum"),
    ctrl_total=("targets_total", "max"), ctrl_listed_max=("targets_reported", "max"),
).reset_index()
sh = ex.groupby("experiment_id").agg(max_share_up=("share_up", "max"), max_share_down=("share_down", "max"),
                                     min_sig_up=("sig_up", "min"), min_sig_down=("sig_down", "min"))
g = g.merge(sh, on="experiment_id", how="left")
g["name"] = g["name"].str[:55]
g = g.sort_values(["cls", "kind", "organism"])
g.drop(columns="experiment_id").to_csv(D / "qc_summary_by_experiment.csv", index=False, encoding="utf-8")
pd.set_option("display.width", 260)
pd.set_option("display.max_colwidth", 55)
for col in ["neg_frac_min", "neg_frac_max", "max_share_up", "max_share_down"]:
    g[col] = g[col].round(2)
print(g.drop(columns=["experiment_id", "absent"]).to_string(index=False))
print("\nabsent_gene_means values:", sorted({x for v in g["absent"] for x in v.split(";") if x}))
print("\nmarker coverage in stress tables:")
print(pd.DataFrame(cov).to_string(index=False))
m = pd.read_csv(D / "med4_light_onset_qc.csv", encoding="utf-8")
print("\nMED4 light onset (hli = known-answer control):")
print(m[["experiment_name", "table_scope", "reported_gene_count", "targets_total", "targets_reported", "absent_gene_means"]]
      .assign(experiment_name=lambda d: d.experiment_name.str[:40]).to_string(index=False))
