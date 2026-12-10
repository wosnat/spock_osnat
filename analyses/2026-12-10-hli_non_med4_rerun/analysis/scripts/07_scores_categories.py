"""Analysis phase B, steps 3-5: gene scores, Prochlorococcus-only vs shared differences (with the genome's own
difference), and gene categories. Described part: no p-values.

Gene score (proposal "Described part"): for each testable stress unit of the strain (testable in either
direction after the marker checks; NATL2A axenic darkness is not a unit and so is left out), the share of the
unit's kept gene-level time points at which the gene is called up; units where the gene is measured at no kept
time point are left out; the score is the mean over the remaining units (each unit weighs the same).
Down-share: the same with down calls. Choice (not settled by the plan): the denominator is the unit's kept time
points at which the gene is measured; the number of genes x units where this differs from all kept time
points is printed.
Strains without a testable stress unit get no score.

Breadth labels: hli genes keep methods/data/hli_set.csv breadth. Genome: every non-hli gene in a Cyanorak
group, labelled with the same rule as methods/scripts/01_hli_set.py (group members over all KG organisms by
genus = first word of organism_name: pro_only = Prochlorococcus members only; shared = Prochlorococcus and other
genera). Genes in no Cyanorak group are left out.

KG calls: run_cypher (locus tags of each strain; no tool lists an organism's genes), gene_homologs
(source cyanorak), genes_by_homolog_group (all organisms), differential_expression_by_gene (all genes, the
strain's testable stress experiments).

Outputs (analysis/data/): gene_scores.csv, breadth_difference.csv, gene_categories.csv,
  qc_gene_scores_per_unit.csv, qc_genome_scores.csv, qc_genome_group_breadth.csv, qc_genome_label_counts.csv,
  qc_07_warnings.txt
Run from the repo root (after 06):
  uv run python analyses/2026-12-10-hli_non_med4_rerun/analysis/scripts/07_scores_categories.py
"""
import sys
from pathlib import Path

import pandas as pd
from multiomics_explorer import (GraphConnection, differential_expression_by_gene, gene_homologs,
                                 genes_by_homolog_group, run_cypher, to_dataframe)

A = Path("analyses/2026-12-10-hli_non_med4_rerun")
M, AN = A / "methods", A / "analysis"
sys.path.insert(0, str(M))
import hli_method as hm  # noqa: E402

D, OUT = M / "data", AN / "data"
hli = pd.read_csv(D / "hli_set.csv", encoding="utf-8", keep_default_na=False)
kindb = pd.read_csv(D / "hli_kind_b.csv", encoding="utf-8", keep_default_na=False)
tu = pd.read_csv(D / "testable_units.csv", encoding="utf-8", keep_default_na=False)
tu["testable_either"] = tu["testable_either"].map(hm._truthy)
gc = pd.read_csv(OUT / "gene_calls.csv", encoding="utf-8", keep_default_na=False)
gc["kept_gene_level"] = gc["kept_gene_level"].map(hm._truthy)
cl = pd.read_csv(OUT / "gene_unit_cells.csv", encoding="utf-8", keep_default_na=False)
tt = pd.read_csv(D / "testable.csv", encoding="utf-8", keep_default_na=False)
tt["testable"] = tt["testable"].map(hm._truthy)

PRO_ROLES = ["target", "reference_MED4"]
stress_units = tu[tu["role"].isin(PRO_ROLES) & (tu["class"] == "stress") & tu["testable_either"]]
STRAINS = sorted(stress_units["organism"].unique())
print("strains with a testable stress unit:", STRAINS)
warns = []


def scores(calls: pd.DataFrame) -> pd.DataFrame:
    """calls: locus_tag, organism, unit_id, call, kept_gene_level. Returns one row per gene."""
    c = calls[calls["unit_id"].isin(stress_units["unit_id"]) & calls["kept_gene_level"]]
    per = c.groupby(["organism", "locus_tag", "unit_id"]).agg(
        n_kept=("call", "size"), n_measured=("call", lambda s: int((s != "not_measured").sum())),
        n_up=("call", lambda s: int((s == "up").sum())), n_down=("call", lambda s: int((s == "down").sum()))).reset_index()
    per = per[per["n_measured"] > 0].copy()
    per["up_share"] = per["n_up"] / per["n_measured"]
    per["down_share"] = per["n_down"] / per["n_measured"]
    g = per.groupby(["organism", "locus_tag"]).agg(
        score=("up_share", "mean"), down_share=("down_share", "mean"), n_stress_units_used=("unit_id", "size"),
        units_used=("unit_id", lambda s: ";".join(sorted(s))),
        n_units_partly_unmeasured=("n_measured", "size")).reset_index()
    part = per[per["n_measured"] < per["n_kept"]].groupby("locus_tag").size()
    g["n_units_partly_unmeasured"] = g["locus_tag"].map(part).fillna(0).astype(int)
    return g, per


# ------------------------------------------------------------------ hli scores
hs, hper = scores(gc)
hset = hli[hli["organism"].isin(STRAINS)]
hs = hset[["locus_tag", "organism", "gene_name", "group_id", "breadth", "copies_in_strain", "core_or_accessory",
           "block_id"]].merge(hs, on=["organism", "locus_tag"], how="left")
n_strain_units = stress_units.groupby("organism").size()
hs["n_testable_stress_units_in_strain"] = hs["organism"].map(n_strain_units)
hs["family"] = hs["organism"].map(lambda o: "MED4 (reference, already seen)" if o.endswith("MED4") else "target")
hs.to_csv(OUT / "gene_scores.csv", index=False, encoding="utf-8")
hper.to_csv(OUT / "qc_gene_scores_per_unit.csv", index=False, encoding="utf-8")
print(f"gene_scores rows {len(hs)}; with a score {int(hs['score'].notna().sum())}; "
      f"gene x unit with some kept time points unmeasured: {int((hper['n_measured'] < hper['n_kept']).sum())}")

# ------------------------------------------------------------------ genome scores (non-hli genes in a Cyanorak group)
gen_rows, grp_rows = [], []
with GraphConnection() as conn:
    for org in STRAINS:
        q = f"MATCH (g:Gene {{organism_name: '{org}'}}) RETURN g.locus_tag AS locus_tag"
        r = run_cypher(query=q, limit=20000, conn=conn)
        warns += [f"{org} run_cypher: {w}" for w in r.get("warnings", [])]
        assert not r.get("truncated") and r["returned"] < 20000, (org, "run_cypher truncated")
        tags = sorted({x["locus_tag"] for x in r["results"]})
        assert len(tags) == r["returned"], (org, "duplicate locus tags from run_cypher")
        print(f"{org}: run_cypher genes returned={r['returned']} truncated={r.get('truncated')}")
        h = gene_homologs(locus_tags=tags, source="cyanorak", limit=None, conn=conn)
        warns += [f"{org} gene_homologs: {w}" for w in h.get("warnings", [])]
        assert h["returned"] == h["total_matching"], (org, "gene_homologs incomplete")
        hd = to_dataframe(h)
        print(f"   gene_homologs cyanorak total_matching={h['total_matching']} returned={h['returned']} "
              f"no_groups={len(h.get('no_groups', []))}")
        multi = hd.groupby("locus_tag")["group_id"].nunique()
        if (multi > 1).any():
            warns.append(f"{org}: {int((multi > 1).sum())} genes in more than one Cyanorak group (first kept)")
        hd = hd.drop_duplicates("locus_tag")
        grp_rows.append(hd[["locus_tag", "organism_name", "group_id"]])
        uids = stress_units.loc[stress_units["organism"] == org, "unit_id"]
        e_rows = tt[tt["unit_id"].isin(uids) & (tt["organism"] == org)]
        kept = e_rows.groupby(["experiment_id", "timepoint", "table_scope", "unit_id"], as_index=False)["testable"].any()
        ids = sorted(kept["experiment_id"].unique())
        d = differential_expression_by_gene(organism=org, experiment_ids=ids, limit=None, conn=conn)
        assert d["returned"] == d["total_matching"]
        warns += [f"{org} differential_expression_by_gene: {w}" for w in d.get("warnings", [])]
        print(f"   differential_expression_by_gene experiments={len(ids)} total_matching={d['total_matching']}")
        de = {(x["locus_tag"], x["experiment_id"], x["timepoint"]): x for x in d["results"]}
        assert len(de) == len(d["results"]), (org, "duplicate (locus_tag, experiment, timepoint) DE rows")
        gl = sorted(set(hd["locus_tag"]))
        for _, k in kept.iterrows():
            for t in gl:
                x = de.get((t, k["experiment_id"], k["timepoint"]))
                st = x["expression_status"] if x else ""
                sig = st.startswith("significant")
                gen_rows.append({"organism": org, "locus_tag": t, "unit_id": k["unit_id"],
                                 "experiment_id": k["experiment_id"], "timepoint": k["timepoint"],
                                 "kept_gene_level": bool(k["testable"]),
                                 "call": hm.gene_call(k["table_scope"], x is not None, sig,
                                                      st.replace("significant_", "") if sig else "")})
    grp = pd.concat(grp_rows, ignore_index=True)
    gids = sorted(grp["group_id"].unique())
    mem = []
    for i in range(0, len(gids), 500):
        r = genes_by_homolog_group(group_ids=gids[i:i + 500], limit=None, conn=conn)
        assert r["returned"] == r["total_matching"], "genes_by_homolog_group incomplete"
        warns += [f"genes_by_homolog_group: {w}" for w in r.get("warnings", [])]
        mem.append(to_dataframe(r))
    mem = pd.concat(mem, ignore_index=True)
    print(f"genes_by_homolog_group: groups {len(gids)}, member rows {len(mem)}")

# breadth: same rule as methods/scripts/01_hli_set.py
mem["genus"] = mem["organism_name"].str.split().str[0]
br = mem.groupby(["group_id", "genus"])["organism_name"].nunique().unstack(fill_value=0)


def breadth(row):
    pro = row.get("Prochlorococcus", 0)
    other = row.drop("Prochlorococcus", errors="ignore").sum()
    if pro > 0 and other == 0:
        return "pro_only"
    if pro > 0:
        return "shared"
    return "syn_only"


br["breadth"] = br.apply(breadth, axis=1)
br.to_csv(OUT / "qc_genome_group_breadth.csv", encoding="utf-8")
# consistency with the hli labels
hb = hli[hli["group_id"].isin(br.index)].drop_duplicates("group_id").set_index("group_id")["breadth"]
dis = (br.loc[hb.index, "breadth"] != hb)
print(f"hli groups relabelled by this rule: {int(dis.sum())} of {len(hb)} disagree with hli_set.csv")
lab = grp.rename(columns={"organism_name": "organism"}).copy()
lab["breadth"] = lab["group_id"].map(br["breadth"])
lab = lab[~lab["locus_tag"].isin(set(hli["locus_tag"]) | set(kindb["locus_tag"]))]
labc = lab.groupby(["organism", "breadth"]).size().unstack(fill_value=0)
labc.to_csv(OUT / "qc_genome_label_counts.csv", encoding="utf-8")
print("genome non-hli genes in a Cyanorak group, labelled (before scoring):\n" + labc.to_string())
gcalls = pd.DataFrame(gen_rows)
gsc, _ = scores(gcalls)
gsc = gsc.merge(grp.rename(columns={"organism_name": "organism"}), on=["organism", "locus_tag"], how="left")
gsc["breadth"] = gsc["group_id"].map(br["breadth"])
excl = set(hli["locus_tag"]) | set(kindb["locus_tag"])
gsc["is_hli_or_kindB"] = gsc["locus_tag"].isin(excl)
gsc.to_csv(OUT / "qc_genome_scores.csv", index=False, encoding="utf-8")
gen = gsc[~gsc["is_hli_or_kindB"]]
print(f"genome genes scored (non-hli, in a Cyanorak group): {len(gen)}; by breadth:\n"
      f"{gen.groupby(['organism', 'breadth']).size().unstack(fill_value=0).to_string()}")

# ------------------------------------------------------------------ breadth differences
rows = []
for metric in ("score", "down_share"):
    for org in STRAINS:
        fam = "MED4 (reference, already seen)" if org.endswith("MED4") else "target"
        h = hs[(hs.organism == org) & hs[metric].notna()]
        po, sh = h[h.breadth == "pro_only"], h[h.breadth == "shared"]
        base = {"metric": metric, "family": fam, "strain": org.replace("Prochlorococcus ", "")}
        def add(comp, a, b, set_):
            rows.append({**base, "set": set_, "comparison": comp, "n_a": len(a), "mean_a": a[metric].mean() if len(a) else None,
                         "n_b": len(b), "mean_b": b[metric].mean() if len(b) else None,
                         "difference": (a[metric].mean() - b[metric].mean()) if len(a) and len(b) else None})
        add("pro_only minus shared", po, sh, "hli")
        add("pro_only core minus shared", po[po.core_or_accessory == "core"], sh, "hli")
        add("pro_only accessory minus shared", po[po.core_or_accessory == "accessory"], sh, "hli")
        for gid in sorted(hli.loc[hli.breadth == "shared", "group_id"].unique()):
            add(f"pro_only minus shared group {gid}", po, sh[sh.group_id == gid], "hli")
        g_ = gen[(gen.organism == org) & gen[metric].notna()]
        add("pro_only minus shared", g_[g_.breadth == "pro_only"], g_[g_.breadth == "shared"], "genome (non-hli genes in a Cyanorak group)")
bd = pd.DataFrame(rows)
avg = (bd[bd.family == "target"].groupby(["metric", "set", "comparison"])
       .agg(difference=("difference", "mean"), n_strains=("difference", "count"),
            strains=("strain", lambda s: ";".join(s[bd.loc[s.index, "difference"].notna()]))).reset_index())
avg["family"] = "target"
avg["strain"] = "average over target strains with scores (each strain weighs the same)"
bd = pd.concat([bd, avg], ignore_index=True)
bd.to_csv(OUT / "breadth_difference.csv", index=False, encoding="utf-8")
pd.set_option("display.width", 250)
print(bd[(bd.metric == "score") & bd.comparison.isin(["pro_only minus shared", "pro_only core minus shared",
                                                       "pro_only accessory minus shared"])]
      [["family", "strain", "set", "comparison", "n_a", "mean_a", "n_b", "mean_b", "difference"]].to_string(index=False))

# ------------------------------------------------------------------ gene categories
SEVERAL_STRAINS = None  # derived: strains whose testable stress units cover more than one stress kind
NOT_STRESS_SPLIT = ["Prochlorococcus MIT9313", "Prochlorococcus MED4"]  # named in the proposal ("enough not-stress units")
kinds_per = stress_units.groupby("organism")["stress_kind"].nunique()
several = sorted(kinds_per[kinds_per > 1].index)
print("strains with more than one testable stress kind:", several)
ns_units = tu[tu["role"].isin(PRO_ROLES) & (tu["class"] == "not_stress") & tu["testable_either"]]
cat = []
for org in STRAINS:
    su = stress_units[stress_units.organism == org]
    for tag in sorted(hli.loc[hli.organism == org, "locus_tag"]):
        c = cl[(cl.locus_tag == tag) & cl.unit_id.isin(su.unit_id)]
        assert len(c) == len(su), (tag, len(c), len(su))
        cells = c["cell"].tolist()
        if all(x == "not_measured" for x in cells):
            k = "not measured"
        elif any(x in ("up", "mixed") for x in cells):
            k = "up"
        elif any(x == "down" for x in cells):
            k = "down only"
        else:
            k = "silent"
        up_kinds = sorted(c.loc[c.cell.isin(["up", "mixed"]), "stress_kind"].unique())
        row = {"locus_tag": tag, "organism": org, "category": k, "n_testable_stress_units": len(su),
               "cells": ";".join(f"{u}={x}" for u, x in zip(c.unit_id, c.cell)), "up_kinds": ";".join(up_kinds),
               "several_vs_one_stress": "", "stress_only_vs_also_not_stress": ""}
        if k == "up" and org in several:
            row["several_vs_one_stress"] = "several stresses" if len(up_kinds) > 1 else "one stress"
        if k == "up" and org in NOT_STRESS_SPLIT:
            n = cl[(cl.locus_tag == tag) & cl.unit_id.isin(ns_units.unit_id)]
            upn = n.loc[n.cell.isin(["up", "mixed"]), "unit_id"].tolist()
            row["stress_only_vs_also_not_stress"] = "also up without stress" if upn else "stress only"
            row["not_stress_units_up"] = ";".join(upn)
            row["n_testable_not_stress_units"] = len(n)
        cat.append(row)
ct = pd.DataFrame(cat).merge(hli[["locus_tag", "gene_name", "group_id", "breadth", "copies_in_strain",
                                  "core_or_accessory"]], on="locus_tag", how="left")
ct["family"] = ct["organism"].map(lambda o: "MED4 (reference, already seen)" if o.endswith("MED4") else "target")
ct.to_csv(OUT / "gene_categories.csv", index=False, encoding="utf-8")
print(ct.groupby(["organism", "category"]).size().unstack(fill_value=0).to_string())
print(ct[ct.category == "up"].groupby(["organism", "several_vs_one_stress", "stress_only_vs_also_not_stress"]).size().to_string())
(OUT / "qc_07_warnings.txt").write_text("\n".join(sorted(set(warns))) + "\n", encoding="utf-8")
for w in sorted(set(warns)):
    print("  ", w[:300])
