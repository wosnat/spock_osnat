"""Plan step 4: control genes per strain, and the KG's table checks run on them.

Control-validated mode: de_table_qc is passed CONTROL genes only (stress markers,
chaperones), never hli genes of the target strains, because in significant-only
tables whether a gene is listed is its result. MED4 hli genes are passed for the
MED4 light-onset tables only: that is the known-answer control.
No fold-change values are read.

Purpose:
  1. Sort experiments into stress / not stress / unclear / dropped (decision 3.5).
  2. Find control genes by name per strain: stress markers (P, N, Fe, DNA damage)
     and chaperones (Cyanorak D.4 where available, plus names).
  3. de_table_qc per strain on the control genes: caveats, table scope, what a
     missing gene means, genome-wide up/down share, controls reported per table.
Inputs: spike/data/experiments_by_strain.csv (01).
Outputs (spike/data/):
  experiment_classes.csv, control_genes.csv, table_qc.csv, table_qc_by_target.csv,
  med4_light_onset_qc.csv
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/spike/scripts/05_controls_and_table_qc.py
"""
from pathlib import Path

import pandas as pd
from multiomics_explorer import (
    de_table_qc,
    genes_by_homolog_group,
    genes_by_ontology,
    list_experiments,
    resolve_gene,
    to_dataframe,
)

D = Path("analyses/2026-12-10-hli_non_med4_rerun/spike/data")
ex = pd.read_csv(D / "experiments_by_strain.csv", encoding="utf-8")
exps = ex.drop_duplicates("experiment_id")[["organism", "experiment_id", "experiment_name", "treatment_type", "table_scope"]]


def classify(r):
    n, t = r.experiment_name.lower(), r.treatment_type
    if "tss" in t or "temperature" in t or "mitomycin c vs uv" in n:
        return "dropped"
    if "dark-tolerant" in n or "lifestyle" in t or "coculture" in t or "chitosan" in n or "vdom" in n:
        return "not_stress"
    if "nitrite as sole" in n or "urea as sole" in n:
        return "not_stress"
    if "iron rescue" in n or "mutant" in t or "carbon" in t:
        return "unclear"  # iron re-added; regulator mutants; elevated CO2
    if t in ("salt", "darkness", "phosphorus", "nitrogen", "iron", "light", "chemical", "viral", "plastic"):
        return "stress"
    return "unsorted"


exps["class"] = exps.apply(classify, axis=1)
STRESS_KIND = {"salt": "salt", "darkness": "darkness", "phosphorus": "phosphorus", "nitrogen": "nitrogen",
               "iron": "iron", "light": "UV", "chemical": "DNA damage (mitomycin C)", "viral": "phage",
               "plastic": "plastic leachate"}
exps["stress_kind"] = exps.apply(lambda r: STRESS_KIND.get(r.treatment_type, "") if r["class"] == "stress" else "", axis=1)
exps.to_csv(D / "experiment_classes.csv", index=False, encoding="utf-8")
print(exps.groupby(["class"]).size().to_string(), "\n")

MARKERS = {
    "phosphorus": ["pstS", "phoA", "phoX", "sphX", "pstC", "pstA", "pstB", "phoB", "phoR", "ptrA"],
    "nitrogen": ["glnA", "glnB", "amt1", "amtB", "ntcA", "glsF", "pipX", "urtA"],
    "iron": ["isiB", "idiA", "futA", "isiA", "feoB"],
    "DNA damage": ["recA", "lexA", "umuC", "umuD", "recN"],
    "chaperones_by_name": ["dnaK", "dnaJ", "groEL", "groES", "groL", "groS", "clpB", "htpG", "grpE", "hspA"],
}
strains = sorted(exps.loc[exps["class"] != "dropped", "organism"].unique())
ctrl = []
for s in strains:
    for kind, names in MARKERS.items():
        for nm in names:
            r = resolve_gene(identifier=nm, organism=s)
            for x in r["results"]:
                if x["organism_name"] == s:
                    ctrl.append({"organism": s, "kind": kind, "query": nm, "locus_tag": x["locus_tag"],
                                 "gene_name": x.get("gene_name"), "product": x.get("product")})
    try:
        ch = genes_by_ontology(ontology="cyanorak_role", organism=s, term_ids=["cyanorak.role:D.4"],
                               min_gene_set_size=1, limit=None)
        for x in ch["results"]:
            ctrl.append({"organism": s, "kind": "chaperones_cyanorak_D4", "query": "D.4", "locus_tag": x["locus_tag"],
                         "gene_name": x.get("gene_name"), "product": x.get("product")})
    except Exception as e:  # noqa: BLE001 - spike: record and move on
        print(f"D.4 lookup failed for {s}: {e}")
cg = pd.DataFrame(ctrl).drop_duplicates(["organism", "kind", "locus_tag"])
cg.to_csv(D / "control_genes.csv", index=False, encoding="utf-8")
print(cg.groupby(["organism", "kind"])["locus_tag"].nunique().unstack(fill_value=0).to_string(), "\n")

rows, tgt = [], []
for s in strains:
    ids = exps.loc[(exps.organism == s) & (exps["class"] != "dropped"), "experiment_id"].tolist()
    tags = sorted(cg.loc[cg.organism == s, "locus_tag"].unique())
    if not tags or not ids:
        print(f"{s}: no control genes or experiments")
        continue
    q = de_table_qc(locus_tags=tags, experiment_ids=ids, verbose=True, limit=None)
    for x in q["results"]:
        x["organism"] = s
        rows.append(x)
    for b in q.get("by_target", []):
        b["organism"] = s
        tgt.append(b)
qc = pd.DataFrame(rows)
for c in qc.columns:
    if qc[c].map(lambda v: isinstance(v, (list, dict))).any():
        qc[c] = qc[c].map(lambda v: repr(v) if isinstance(v, (list, dict)) else v)
qc.to_csv(D / "table_qc.csv", index=False, encoding="utf-8")
pd.DataFrame(tgt).to_csv(D / "table_qc_by_target.csv", index=False, encoding="utf-8")
print("table_qc columns:", qc.columns.tolist())

# MED4 known-answer control: hli in the light-onset tables (control data, free to see)
med4_hli = to_dataframe(genes_by_homolog_group(
    group_ids=pd.read_csv(D / "hli_groups.csv", encoding="utf-8")["group_id"].tolist(), organisms=["MED4"], limit=None))
lo = to_dataframe(list_experiments(organism="MED4", treatment_type=["light"], publication_dois=["10.1128/JB.01097-06"], limit=None))
q = de_table_qc(locus_tags=sorted(med4_hli["locus_tag"].unique()), experiment_ids=lo["experiment_id"].tolist(), verbose=True, limit=None)
m = pd.DataFrame(q["results"])
for c in m.columns:
    if m[c].map(lambda v: isinstance(v, (list, dict))).any():
        m[c] = m[c].map(lambda v: repr(v) if isinstance(v, (list, dict)) else v)
m.to_csv(D / "med4_light_onset_qc.csv", index=False, encoding="utf-8")
print(f"MED4 hli genes: {med4_hli['locus_tag'].nunique()}; light-onset tables: {len(lo)}")
