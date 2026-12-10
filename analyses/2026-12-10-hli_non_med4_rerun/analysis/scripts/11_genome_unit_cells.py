"""Genome baseline for Fig 3b: gene x unit cells for every gene of the target strains, in the testable target
stress and not-stress units, built with the same rule as the hli cells (06_gene_calls.py) and the genome
scores (07_scores_categories.py):
  - kept time points: methods/data/testable.csv, testable in either direction (as 06 / 07);
  - gene call per time point: hli_method.gene_call on differential_expression_by_gene rows
    (listed / significant / direction from expression_status; absent from a significant-only table =
    measured, not changed; absent from an all-genes table = not measured);
  - gene x unit cell: hli_method.unit_cell over the unit's kept time points (as 06).
Gene universe: every gene of the strain (run_cypher, as 07). The genome baseline is every gene that is not
in the hli set and not a kind-B gene (the exclusion 07 used); unlike 07 it is not restricted to genes in a
Cyanorak group. hli genes are computed too and checked against analysis/data/gene_unit_cells.csv.

Baseline share (as og_stress_summary panel b): (up + mixed) / measured cells (up, down, mixed, not_changed),
pooled over testable target stress units, and over testable target not-stress units; also per strain.

KG calls: run_cypher (locus tags per strain), differential_expression_by_gene (all genes, the strain's units).
Outputs (analysis/data/): genome_unit_cells.csv, og_stress_baseline.csv, qc_11_warnings.txt
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/analysis/scripts/11_genome_unit_cells.py
"""
import sys
from pathlib import Path

import pandas as pd
from multiomics_explorer import GraphConnection, differential_expression_by_gene, run_cypher

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
A = ROOT / "analyses/2026-12-10-hli_non_med4_rerun"
M, AN = A / "methods", A / "analysis"
sys.path.insert(0, str(M))
import hli_method as hm  # noqa: E402

D, OUT = M / "data", AN / "data"
hli = pd.read_csv(D / "hli_set.csv", encoding="utf-8", keep_default_na=False)
kindb = pd.read_csv(D / "hli_kind_b.csv", encoding="utf-8", keep_default_na=False)
tt = pd.read_csv(D / "testable.csv", encoding="utf-8", keep_default_na=False)
tt["testable"] = tt["testable"].map(hm._truthy)
tu = pd.read_csv(D / "testable_units.csv", encoding="utf-8", keep_default_na=False)
tu["testable_either"] = tu["testable_either"].map(hm._truthy)
hcells = pd.read_csv(OUT / "gene_unit_cells.csv", encoding="utf-8", keep_default_na=False)

units = tu[(tu.role == "target") & tu["class"].isin(["stress", "not_stress"]) & tu.testable_either]
print("units:", units.groupby("class").unit_id.apply(list).to_dict())
use = tt[tt.unit_id.isin(units.unit_id)]
kept = use.groupby(["organism", "experiment_id", "timepoint", "table_scope", "unit_id"],
                   as_index=False)["testable"].any().rename(columns={"testable": "kept_gene_level"})
HLI_TAGS = set(hli.locus_tag)
KINDB_TAGS = set(kindb.locus_tag)

rows, warns = [], []
with GraphConnection() as conn:
    for org, g in kept.groupby("organism"):
        q = f"MATCH (g:Gene {{organism_name: '{org}'}}) RETURN g.locus_tag AS locus_tag"
        r = run_cypher(query=q, limit=20000, conn=conn)
        warns += [f"{org} run_cypher: {w}" for w in r.get("warnings", [])]
        assert not r.get("truncated") and r["returned"] < 20000, org
        tags = sorted({x["locus_tag"] for x in r["results"]})
        assert len(tags) == r["returned"], org
        ids = sorted(g.experiment_id.unique())
        d = differential_expression_by_gene(organism=org, experiment_ids=ids, limit=None, conn=conn)
        assert d["returned"] == d["total_matching"], org
        warns += [f"{org} differential_expression_by_gene: {w}" for w in d.get("warnings", [])]
        print(f"{org}: run_cypher genes returned={r['returned']} truncated={r.get('truncated')}; "
              f"differential_expression_by_gene experiments={len(ids)} total_matching={d['total_matching']} "
              f"returned={d['returned']}")
        de = {}
        for x in d["results"]:
            k = (x["locus_tag"], x["experiment_id"], x["timepoint"])
            assert k not in de, k
            de[k] = x
        for uid, gu in g.groupby("unit_id"):
            for tag in tags:
                calls, keep = [], []
                for _, t in gu.iterrows():
                    x = de.get((tag, t.experiment_id, t.timepoint))
                    st = x["expression_status"] if x else ""
                    sig = st.startswith("significant")
                    calls.append(hm.gene_call(t.table_scope, x is not None, sig,
                                              st.replace("significant_", "") if sig else ""))
                    keep.append(bool(t.kept_gene_level))
                cell = hm.unit_cell(calls, True, kept=keep)
                kc = [c for c, k_ in zip(calls, keep) if k_]
                rows.append({"locus_tag": tag, "organism": org, "unit_id": uid, "cell": cell,
                             "n_kept_timepoints": len(kc), "n_measured": sum(c != "not_measured" for c in kc),
                             "n_up": kc.count("up"), "n_down": kc.count("down"),
                             "gene_set": "hli" if tag in HLI_TAGS else "kind_B" if tag in KINDB_TAGS else "genome"})
cells = pd.DataFrame(rows).merge(units[["unit_id", "class", "stress_kind"]], on="unit_id", how="left")
cells.to_csv(OUT / "genome_unit_cells.csv", index=False, encoding="utf-8")
print(f"genome_unit_cells rows {len(cells)}:\n{cells.groupby(['gene_set', 'class', 'cell']).size().to_string()}")

# check: the hli genes reproduce gene_unit_cells.csv cell for cell
h_new = cells[cells.gene_set == "hli"].set_index(["locus_tag", "unit_id"]).cell
h_old = hcells[hcells.unit_id.isin(units.unit_id)].set_index(["locus_tag", "unit_id"]).cell
assert set(h_new.index) == set(h_old.index), (len(h_new), len(h_old))
mism = (h_new.reindex(h_old.index) != h_old)
assert not mism.any(), h_old[mism]
print(f"hli check: {len(h_old)} gene x unit cells reproduce gene_unit_cells.csv exactly")

CALLED = ["up", "down", "mixed", "not_changed"]


def tally(df, **key):
    df = df[df.cell.isin(CALLED)]
    n_up, n_dn, n_mx = int((df.cell == "up").sum()), int((df.cell == "down").sum()), int((df.cell == "mixed").sum())
    return dict(**key, n_cells=len(df), n_up=n_up, n_down=n_dn, n_mixed=n_mx,
                share_up=(n_up + n_mx) / len(df) if len(df) else None, n_genes=df.locus_tag.nunique(),
                n_units=df.unit_id.nunique())


gen = cells[cells.gene_set == "genome"]
base = []
for side, cls in (("stress", "stress"), ("not stress", "not_stress")):
    base.append(tally(gen[gen["class"] == cls], scope="pooled", strain="all target strains", side=side))
    for org, d_ in gen[gen["class"] == cls].groupby("organism"):
        base.append(tally(d_, scope="per strain", strain=org.replace("Prochlorococcus ", ""), side=side))
base = pd.DataFrame(base)
base.to_csv(OUT / "og_stress_baseline.csv", index=False, encoding="utf-8")
print(base.to_string(index=False))
(OUT / "qc_11_warnings.txt").write_text("\n".join(sorted(set(warns))) + "\n", encoding="utf-8")
print(f"warnings ({len(set(warns))} distinct)")
for w in sorted(set(warns)):
    print("  ", w[:300])
