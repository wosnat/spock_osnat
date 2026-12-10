"""Task E: MED4 genome table for Fig E1 panel d ("all other genes"), built exactly as
analysis/scripts/11_genome_unit_cells.py builds the target-strain table (that file stays untouched):
  - units: MED4 (role reference_MED4) testable stress and not-stress units (unclear excluded), testable_either;
  - kept time points: methods/data/testable.csv, testable in either direction;
  - gene call per time point: hli_method.gene_call on differential_expression_by_gene rows;
  - gene x unit cell: hli_method.unit_cell over the unit's kept time points (as 06);
  - gene universe: every MED4 gene (run_cypher); genome set = not hli, not kind-B.
Check: the MED4 hli genes reproduce the MED4 rows of analysis/data/gene_unit_cells.csv exactly.
Baselines (as og_stress_baseline.csv): up share (up + mixed) and down share (down + mixed) over measured cells
(up, down, mixed, not_changed), stress and not stress; stress also without MED4_constant_dark.

KG calls: run_cypher (MED4 locus tags), differential_expression_by_gene (all genes, MED4 units, limit=None).
Outputs (evaluation/data/): genome_unit_cells_med4.csv, med4_genome_baseline.csv, med4_genome_kg_calls.csv,
  qc_09_warnings.txt
Run from the repo root:
  uv run python -X utf8 analyses/2026-12-10-hli_non_med4_rerun/evaluation/scripts/09_genome_unit_cells_med4.py
"""
import sys
from pathlib import Path

import pandas as pd
from multiomics_explorer import GraphConnection, differential_expression_by_gene, run_cypher

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
A = ROOT / "analyses/2026-12-10-hli_non_med4_rerun"
M, AN, EV = A / "methods", A / "analysis", A / "evaluation"
sys.path.insert(0, str(M))
import hli_method as hm  # noqa: E402

D, OUT = M / "data", EV / "data"
ORG = "Prochlorococcus MED4"
hli = pd.read_csv(D / "hli_set.csv", encoding="utf-8", keep_default_na=False)
kindb = pd.read_csv(D / "hli_kind_b.csv", encoding="utf-8", keep_default_na=False)
tt = pd.read_csv(D / "testable.csv", encoding="utf-8", keep_default_na=False)
tt["testable"] = tt["testable"].map(hm._truthy)
tu = pd.read_csv(D / "testable_units.csv", encoding="utf-8", keep_default_na=False)
tu["testable_either"] = tu["testable_either"].map(hm._truthy)
hcells = pd.read_csv(AN / "data" / "gene_unit_cells.csv", encoding="utf-8", keep_default_na=False)

units = tu[(tu.role == "reference_MED4") & tu["class"].isin(["stress", "not_stress"]) & tu.testable_either]
print("units:", units.groupby("class").unit_id.apply(list).to_dict())
use = tt[tt.unit_id.isin(units.unit_id)]
kept = use.groupby(["organism", "experiment_id", "timepoint", "table_scope", "unit_id"],
                   as_index=False)["testable"].any().rename(columns={"testable": "kept_gene_level"})
assert set(kept.organism) == {ORG}, set(kept.organism)
HLI_TAGS = set(hli.locus_tag)
KINDB_TAGS = set(kindb.locus_tag)

rows, warns, calls_log = [], [], []
with GraphConnection() as conn:
    q = f"MATCH (g:Gene {{organism_name: '{ORG}'}}) RETURN g.locus_tag AS locus_tag"
    r = run_cypher(query=q, limit=20000, conn=conn)
    warns += [f"run_cypher: {w}" for w in r.get("warnings", [])]
    assert not r.get("truncated") and r["returned"] < 20000
    tags = sorted({x["locus_tag"] for x in r["results"]})
    assert len(tags) == r["returned"]
    calls_log.append(dict(tool="run_cypher", args=f"MATCH (g:Gene {{organism_name: '{ORG}'}}) RETURN g.locus_tag, limit=20000",
                          total_matching=r.get("total_matching"), returned=r["returned"], truncated=r.get("truncated"),
                          warnings=" | ".join(r.get("warnings", []))))
    ids = sorted(kept.experiment_id.unique())
    d = differential_expression_by_gene(organism=ORG, experiment_ids=ids, limit=None, conn=conn)
    assert d["returned"] == d["total_matching"]
    warns += [f"differential_expression_by_gene: {w}" for w in d.get("warnings", [])]
    calls_log.append(dict(tool="differential_expression_by_gene", args=f"organism={ORG}, experiment_ids={len(ids)} ({'; '.join(ids)}), limit=None",
                          total_matching=d["total_matching"], returned=d["returned"], truncated=d.get("truncated"),
                          warnings=" | ".join(d.get("warnings", []))))
    print(f"run_cypher genes returned={r['returned']} truncated={r.get('truncated')}; "
          f"differential_expression_by_gene experiments={len(ids)} total_matching={d['total_matching']} returned={d['returned']}")
    de = {}
    for x in d["results"]:
        k = (x["locus_tag"], x["experiment_id"], x["timepoint"])
        assert k not in de, k
        de[k] = x
    for uid, gu in kept.groupby("unit_id"):
        for tag in tags:
            calls, keep = [], []
            for _, t in gu.iterrows():
                x = de.get((tag, t.experiment_id, t.timepoint))
                st = x["expression_status"] if x else ""
                sig = st.startswith("significant")
                calls.append(hm.gene_call(t.table_scope, x is not None, sig, st.replace("significant_", "") if sig else ""))
                keep.append(bool(t.kept_gene_level))
            cell = hm.unit_cell(calls, True, kept=keep)
            kc = [c for c, k_ in zip(calls, keep) if k_]
            rows.append({"locus_tag": tag, "organism": ORG, "unit_id": uid, "cell": cell,
                         "n_kept_timepoints": len(kc), "n_measured": sum(c != "not_measured" for c in kc),
                         "n_up": kc.count("up"), "n_down": kc.count("down"),
                         "gene_set": "hli" if tag in HLI_TAGS else "kind_B" if tag in KINDB_TAGS else "genome"})
cells = pd.DataFrame(rows).merge(units[["unit_id", "class", "stress_kind"]], on="unit_id", how="left")
cells.to_csv(OUT / "genome_unit_cells_med4.csv", index=False, encoding="utf-8")
pd.DataFrame(calls_log).to_csv(OUT / "med4_genome_kg_calls.csv", index=False, encoding="utf-8")
print(f"genome_unit_cells_med4 rows {len(cells)}:\n{cells.groupby(['gene_set', 'class', 'cell']).size().to_string()}")

# check: the MED4 hli genes reproduce gene_unit_cells.csv cell for cell (cell, n_up, n_down, n_measured)
h_new = cells[cells.gene_set == "hli"].set_index(["locus_tag", "unit_id"])
h_old = hcells[(hcells.organism == ORG) & hcells.unit_id.isin(units.unit_id)].set_index(["locus_tag", "unit_id"])
assert set(h_new.index) == set(h_old.index), (len(h_new), len(h_old))
for col in ("cell", "n_up", "n_down", "n_measured"):
    a = h_new[col].reindex(h_old.index).astype(str)
    b = h_old[col].astype(str)
    assert (a == b).all(), (col, b[a != b])
print(f"hli check: {len(h_old)} MED4 gene x unit cells reproduce gene_unit_cells.csv exactly")

CALLED = ["up", "down", "mixed", "not_changed"]


def tally(df, **key):
    df = df[df.cell.isin(CALLED)]
    n_up, n_dn, n_mx = int((df.cell == "up").sum()), int((df.cell == "down").sum()), int((df.cell == "mixed").sum())
    n = len(df)
    return dict(**key, n_cells=n, n_up=n_up, n_down=n_dn, n_mixed=n_mx,
                share_up=(n_up + n_mx) / n if n else None, share_down=(n_dn + n_mx) / n if n else None,
                n_genes=df.locus_tag.nunique(), n_units=df.unit_id.nunique(), units=";".join(sorted(df.unit_id.unique())))


gen = cells[cells.gene_set == "genome"]
base = [tally(gen[gen["class"] == "stress"], scope="all stress units", side="stress"),
        tally(gen[(gen["class"] == "stress") & (gen.unit_id != "MED4_constant_dark")],
              scope="stress units without MED4_constant_dark", side="stress"),
        tally(gen[gen["class"] == "not_stress"], scope="all not-stress units", side="not stress")]
for uid, d_ in gen.groupby("unit_id"):
    base.append(tally(d_, scope=f"unit {uid}", side=d_["class"].iloc[0].replace("_", " ")))
base = pd.DataFrame(base)
base.to_csv(OUT / "med4_genome_baseline.csv", index=False, encoding="utf-8")
pd.set_option("display.width", 250, "display.max_colwidth", 60)
print(base.drop(columns=["units"]).round(4).to_string(index=False))
(OUT / "qc_09_warnings.txt").write_text("\n".join(sorted(set(warns))) + "\n", encoding="utf-8")
print(f"warnings ({len(set(warns))} distinct)")
for w in sorted(set(warns)):
    print("  ", w[:400])
