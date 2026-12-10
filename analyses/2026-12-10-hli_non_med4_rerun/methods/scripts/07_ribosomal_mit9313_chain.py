"""Methods phase A, deliverable 6 (real run, non-hli): the enrichment chain for ribosomal proteins
(Cyanorak K.2) in MIT9313 nitrogen deprivation.

gene_set_enrichment (background='auto', every row returned) gives the raw time-point p-values;
the testable flags come from methods/data/testable.csv (set by hli, used for every gene set);
hli_method.unit_chain does Simes over testable time points (experiment p) and over the unit's
experiments (unit p; this unit has one experiment). An independent check recomputes each p from
the row's counts with scipy's hypergeometric (hli_method.hypergeom_upper).
Output: methods/data/qc_ribosomal_mit9313_nitrogen_chain.csv
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/methods/scripts/07_ribosomal_mit9313_chain.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from multiomics_explorer import gene_set_enrichment

M = Path("analyses/2026-12-10-hli_non_med4_rerun/methods")
sys.path.insert(0, str(M))
import hli_method as hm  # noqa: E402

D = M / "data"
E = "10.1038/msb4100087_nitrogen_nitrogen_deprivation_mit9313_mit9313_microarray"
ORG = "Prochlorococcus MIT9313"
comp = pd.read_csv(D / "comparison_sets.csv", encoding="utf-8")
rib = comp.loc[(comp.organism == ORG) & (comp.set_name == "ribosomal_proteins"), "locus_tag"].tolist()
tt = pd.read_csv(D / "testable.csv", encoding="utf-8", keep_default_na=False)
tt = tt[tt.experiment_id == E][["experiment_id", "timepoint", "timepoint_order", "direction", "n_changed",
                                "n_background", "power_floor", "testable"]].copy()
tt["timepoint_order"] = tt["timepoint_order"].astype(int)
tt["testable"] = tt["testable"].map(hm._truthy)  # CSV strings -> bool

res = gene_set_enrichment(organism=ORG, experiment_ids=[E], gene_sets={"ribosomal_proteins": rib},
                          include_nonsignificant=True)
print("warnings:", res.warnings)
print("params:", {k: res.params[k] for k in ("background_mode", "n_clusters_input", "n_clusters_tested")})
r = res.results[["timepoint", "direction", "count", "gene_ratio", "bg_ratio", "pvalue", "p_adjust", "background_mode"]]
df = tt.merge(r, on=["timepoint", "direction"], how="left", validate="one_to_one")
# independent p from the counts: k of M set genes changed, K changed of N
k = df["count"]
M_ = df["bg_ratio"].str.split("/").str[0].astype(float)
K = df["gene_ratio"].str.split("/").str[1].astype(float)
N = df["bg_ratio"].str.split("/").str[1].astype(float)
df["pvalue_scipy"] = [hm.hypergeom_upper(int(a), int(b), int(c), int(d)) if pd.notna(a) else np.nan
                      for a, b, c, d in zip(k, M_, K, N)]
df["n_set_in_background"] = M_
df = df.sort_values(["direction", "timepoint_order"])
print(f"max |tool p - scipy p| = {np.nanmax(np.abs(df.pvalue - df.pvalue_scipy)):.3g}")

out = []
for d, g in df.groupby("direction"):
    rows = [{"experiment_id": E, "timepoint": t, "pvalue": p if pd.notna(p) else 1.0, "testable": te}
            for t, p, te in zip(g.timepoint, g.pvalue, g.testable)]
    ch = hm.unit_chain(rows)
    ps = sorted(ch["experiments"].get(E, {}).get("pvalues", []))
    n = len(ps)
    steps = "; ".join(f"{n}*{p:.3g}/{i} = {n * p / i:.3g}" for i, p in enumerate(ps, 1))
    print(f"\n{d}: testable p sorted {['%.3g' % p for p in ps]}\n  Simes steps: {steps}\n"
          f"  experiment p = {ch['experiments'].get(E, {}).get('p')}  unit p = {ch['unit_p']}")
    g = g.assign(simes_steps=steps, experiment_p=ch["experiments"].get(E, {}).get("p"), unit_p=ch["unit_p"])
    out.append(g)
out = pd.concat(out)
out.to_csv(D / "qc_ribosomal_mit9313_nitrogen_chain.csv", index=False, encoding="utf-8")
pd.set_option("display.width", 250)
print(out.drop(columns=["experiment_id", "simes_steps"]).to_string(index=False))
