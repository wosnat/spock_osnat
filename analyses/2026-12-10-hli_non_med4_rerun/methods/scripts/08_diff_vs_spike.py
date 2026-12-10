"""Diff the methods rebuild against the Plan's spike files (experiment classes, marker / chaperone
genes). The hli set diff is written by 02_hli_blocks.py (qc_hli_set_vs_spike.csv).
Output: methods/data/qc_diff_vs_spike.csv
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/methods/scripts/08_diff_vs_spike.py
"""
from pathlib import Path

import pandas as pd

A = Path("analyses/2026-12-10-hli_non_med4_rerun")
D = A / "methods/data"
S = A / "spike/data"
rows = []

ex = pd.read_csv(D / "experiments.csv", encoding="utf-8", keep_default_na=False).set_index("experiment_id")
sp = pd.concat([pd.read_csv(S / "experiment_classes.csv", encoding="utf-8")[["experiment_id", "class"]],
                pd.read_csv(S / "med4_experiments.csv", encoding="utf-8")[["experiment_id", "class"]]])
sp = sp.drop_duplicates("experiment_id").set_index("experiment_id")["class"]
for e in sorted(set(ex.index) | set(sp.index)):
    a = ex["class"].get(e)
    b = sp.get(e)
    if a != b:
        rows.append({"file": "experiments", "key": e, "methods": a, "spike": b})

mk = pd.read_csv(D / "marker_sets.csv", encoding="utf-8")
cg = pd.read_csv(S / "control_genes.csv", encoding="utf-8")
KIND = {"nitrogen": "nitrogen", "iron": "iron", "phosphate": "phosphorus", "DNA_repair": "DNA damage"}
for (mset, org), g in mk.groupby(["marker_set", "organism"]):
    mine = set(g["locus_tag"])
    theirs = set(cg.loc[(cg["organism"] == org) & (cg["kind"] == KIND[mset]), "locus_tag"])
    for t in sorted(mine - theirs):
        rows.append({"file": f"markers {mset} {org}", "key": t, "methods": "present", "spike": "absent"})
    for t in sorted(theirs - mine):
        rows.append({"file": f"markers {mset} {org}", "key": t, "methods": "absent", "spike": "present"})

comp = pd.read_csv(D / "comparison_sets.csv", encoding="utf-8")
ch = comp[comp["set_name"] == "chaperones"]
for org, g in ch.groupby("organism"):
    mine = set(g["locus_tag"])
    sub = cg[cg["organism"] == org]
    theirs = set(sub.loc[sub["kind"] == "chaperones_cyanorak_D4", "locus_tag"]) or set(sub.loc[sub["kind"] == "chaperones_by_name", "locus_tag"])
    if org == "Prochlorococcus MED4":
        m4 = pd.read_csv(S / "med4_control_genes.csv", encoding="utf-8")
        theirs = set(m4.loc[m4["kind"] == "chaperones_cyanorak_D4", "locus_tag"])
    if not theirs:
        rows.append({"file": f"chaperones {org}", "key": "", "methods": len(mine), "spike": "no spike list"})
        continue
    for t in sorted(mine ^ theirs):
        rows.append({"file": f"chaperones {org}", "key": t, "methods": "present" if t in mine else "absent",
                     "spike": "present" if t in theirs else "absent"})

out = pd.DataFrame(rows, columns=["file", "key", "methods", "spike"])
out.to_csv(D / "qc_diff_vs_spike.csv", index=False, encoding="utf-8")
pd.set_option("display.width", 250)
pd.set_option("display.max_colwidth", 100)
print(out.to_string(index=False))
