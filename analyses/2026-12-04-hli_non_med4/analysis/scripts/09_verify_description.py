"""Analysis phase B, verification.
1. 5 random gene x unit cells (seed 7; testable units, target / MED4 / Synechococcus) re-derived from a fresh
   differential_expression_by_gene call (raw rows, not gene_calls.csv), with the cell rule written out here
   (not hli_method.unit_cell).
2. Scores of 3 genes recomputed by hand from gene_calls.csv (one each in NATL2A, MIT9313, AS9601: the first
   gene by locus tag with a score > 0).
Outputs (analysis/data/): qc_random_cells.csv, qc_hand_scores.csv
Run from the repo root (after 07):
  uv run python analyses/2026-12-04-hli_non_med4/analysis/scripts/09_verify_description.py
"""
import sys
from pathlib import Path

import pandas as pd
from multiomics_explorer import GraphConnection, differential_expression_by_gene

A = Path("analyses/2026-12-04-hli_non_med4")
M, AN = A / "methods", A / "analysis"
sys.path.insert(0, str(M))
import hli_method as hm  # noqa: E402

D, OUT = M / "data", AN / "data"
cl = pd.read_csv(OUT / "gene_unit_cells.csv", encoding="utf-8", keep_default_na=False)
gc = pd.read_csv(OUT / "gene_calls.csv", encoding="utf-8", keep_default_na=False)
gs = pd.read_csv(OUT / "gene_scores.csv", encoding="utf-8")
tt = pd.read_csv(D / "testable.csv", encoding="utf-8", keep_default_na=False)
tt["testable"] = tt["testable"].map(hm._truthy)
ALL = {"all_detected_genes"}

pick = cl[cl.unit_testable_either.map(hm._truthy)].sample(5, random_state=7)
rows = []
with GraphConnection() as conn:
    for _, c in pick.iterrows():
        t = tt[tt.unit_id == c["unit_id"]]
        kept = t.groupby(["experiment_id", "timepoint", "table_scope"], as_index=False)["testable"].any()
        kept = kept[kept["testable"]]
        r = differential_expression_by_gene(organism=c["organism"], locus_tags=[c["locus_tag"]],
                                            experiment_ids=sorted(kept.experiment_id.unique()), limit=None, conn=conn)
        de = {(x["experiment_id"], x["timepoint"]): x for x in r["results"]}
        calls, raw = [], []
        for _, k in kept.iterrows():
            x = de.get((k.experiment_id, k.timepoint))
            if x is None:
                call = "not_measured" if k.table_scope in ALL else "not_changed"
                raw.append(f"{k.timepoint}: absent ({k.table_scope})")
            else:
                st = x["expression_status"]
                call = st.replace("significant_", "") if st.startswith("significant") else "not_changed"
                raw.append(f"{k.timepoint}: {st} log2fc={x['log2fc']} padj={x['padj']}")
            calls.append(call)
        m = [x for x in calls if x != "not_measured"]
        hand = ("not_measured" if not m else "mixed" if ("up" in m and "down" in m) else
                "up" if "up" in m else "down" if "down" in m else "not_changed")
        rows.append({"locus_tag": c["locus_tag"], "organism": c["organism"], "unit_id": c["unit_id"],
                     "cell_file": c["cell"], "cell_hand": hand, "match": hand == c["cell"],
                     "de_total_matching": r["total_matching"], "raw_rows": " | ".join(raw)})
rc = pd.DataFrame(rows)
rc.to_csv(OUT / "qc_random_cells.csv", index=False, encoding="utf-8")
pd.set_option("display.width", 250)
pd.set_option("display.max_colwidth", 200)
print(rc.to_string(index=False))

# hand scores
su = gs.dropna(subset=["score"])
hs = []
for org in ["Prochlorococcus NATL2A", "Prochlorococcus MIT9313", "Prochlorococcus AS9601"]:
    g = su[(su.organism == org) & (su.score > 0)].sort_values("locus_tag").iloc[0]
    units = g["units_used"].split(";")
    parts, shares, dshares = [], [], []
    for u in units:
        x = gc[(gc.locus_tag == g.locus_tag) & (gc.unit_id == u) & gc.kept_gene_level.map(hm._truthy)]
        meas = x[x.call != "not_measured"]
        n_up, n_dn, n = int((meas.call == "up").sum()), int((meas.call == "down").sum()), len(meas)
        shares.append(n_up / n)
        dshares.append(n_dn / n)
        parts.append(f"{u}: up {n_up}/{n}, down {n_dn}/{n}")
    hs.append({"locus_tag": g.locus_tag, "organism": org, "per_unit": "; ".join(parts),
               "score_hand": sum(shares) / len(shares), "score_file": g.score,
               "down_share_hand": sum(dshares) / len(dshares), "down_share_file": g.down_share})
hs = pd.DataFrame(hs)
hs.to_csv(OUT / "qc_hand_scores.csv", index=False, encoding="utf-8")
print(hs.to_string(index=False))
