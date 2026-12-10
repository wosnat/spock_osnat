"""Methods phase A, deliverable 1: the frozen hli set, rebuilt from the KG.

Annotation only — no expression values are read.

Routes (decisions 2.3, 4.1; proposal "hli genes"):
  1. Cyanorak ortholog groups whose consensus product is "high light inducible protein"
     (search_homolog_groups, source='cyanorak'), members via genes_by_homolog_group.
  2. Gene name / product search (genes_by_function) per strain.
  3. Cyanobacteria-level eggNOG groups that hold a known hli gene or are named hli.
Relatives excluded by product (ferrochelatase, light-harvesting Pcb, CP43, iron-stress IsiA,
Psb34 "ligh-induced"). Genes reached only by eggNOG or a bare "chlorophyll a/b-binding
protein" product are candidates; decision 4.1 resolved them by locus tag (lists below).

Strains: the 8 target Prochlorococcus strains, MED4, and the 7 Synechococcus strains with
transcriptome experiments.

Labels per gene:
  breadth          pro_only  — its Cyanorak hli group has members only in Prochlorococcus
                   shared    — the group has Prochlorococcus and non-Prochlorococcus members
                   syn_only  — the group has no Prochlorococcus member (Synechococcus/Cyanobium-only)
                   no_group  — not in a Cyanorak hli group
  copies_in_strain number of genes of that Cyanorak group in that strain
  core_or_accessory  for pro_only groups: 'core' if the group has a member in all six stress
                   strains (AS9601, NATL1A, NATL2A, MIT9313, MIT0604, MIT9312), else 'accessory'
Outputs (methods/data/):
  hli_set.csv              main set (kind-B excluded)
  hli_kind_b.csv           the six kind-B genes (sensitivity check only)
  qc_hli_candidates.csv    every non-core gene the routes found and what happened to it
  qc_hli_group_breadth.csv per Cyanorak hli group: organisms with members, by genus
  qc_hli_counts.csv        per strain counts vs proposal.md
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/methods/scripts/01_hli_set.py
"""
import re
from pathlib import Path

import pandas as pd
from multiomics_explorer import (
    GraphConnection,
    gene_details,
    gene_homologs,
    gene_ontology_terms,
    genes_by_function,
    genes_by_homolog_group,
    search_homolog_groups,
    to_dataframe,
)

OUT = Path("analyses/2026-12-10-hli_non_med4_rerun/methods/data")
LOG = []


def log(msg):
    print(msg)
    LOG.append(str(msg))


TARGETS = ["Prochlorococcus AS9601", "Prochlorococcus MIT0604", "Prochlorococcus MIT9301",
           "Prochlorococcus MIT9303", "Prochlorococcus MIT9312", "Prochlorococcus MIT9313",
           "Prochlorococcus NATL1A", "Prochlorococcus NATL2A"]
MED4 = ["Prochlorococcus MED4"]
SYN = ["Synechococcus CC9311", "Synechococcus WH7803", "Synechococcus WH8102", "Synechococcus WH8109",
       "Synechococcus PCC 7002", "Synechococcus elongatus PCC 7942", "Synechococcus elongatus UTEX 2973"]
STRAINS = TARGETS + MED4 + SYN
STRESS6 = ["Prochlorococcus AS9601", "Prochlorococcus NATL1A", "Prochlorococcus NATL2A",
           "Prochlorococcus MIT9313", "Prochlorococcus MIT0604", "Prochlorococcus MIT9312"]

# Decision 4.1 (researcher agreed), by locus tag:
ADD_DOMAIN = {  # carry the chlorophyll a/b-binding domain, in an eggNOG hli group or with the hli-type domain
    "H6G84_06585", "H6G84_08325", "H6G84_08630", "PMN2A_RS05980", "SYNPCC7002_A0186"}
ADD_FERRO54 = {"H6G84_04195"}  # PCC 7942 54-aa "ferrochelatase" carrying both hli-type domains
KIND_A = {"PMT9312_1479", "PMN2A_0420", "PMN2A_0576", "PMN2A_0941"}  # 35-aa, close hli motif, in hli blocks
KIND_B = {"P9303_RS14740", "AKG35_RS13795", "NATL1_RS10295", "NATL1_RS11140",
          "PMN2A_RS11095", "PMN2A_RS11105"}  # looser motif, no hli neighbours: sensitivity only

HLI_PRODUCT = re.compile(r"high[ -]light[ -]inducible|one-helix", re.I)
HLI_NAME = re.compile(r"^(hli[A-Za-z0-9]*|scp[B-E]|ohp)$", re.I)
CAB_PRODUCT = re.compile(r"^chlorophyll a/b[ -]binding( protein)?$", re.I)
RELATIVE = re.compile(r"ferrochelatase|light harvesting|light-harvesting|CP43|iron stress|ligh-induced", re.I)
QUERY = ('"high light inducible" OR "high-light-inducible" OR "high light-inducible" OR hli* '
         'OR "chlorophyll a/b binding" OR "chlorophyll a/b-binding" OR "one-helix"')

with GraphConnection() as conn:
    # Route 1: Cyanorak hli groups
    r = search_homolog_groups(search_text='"high light inducible protein"', source="cyanorak", limit=None, conn=conn)
    log(f"search_homolog_groups cyanorak: total_matching={r['total_matching']} returned={r['returned']} warnings={r.get('warnings')}")
    groups = to_dataframe(r)
    groups = groups[groups["consensus_product"].str.contains("high light inducible protein", case=False, na=False)]
    n_poss = groups["consensus_product"].str.contains("possible|putative", case=False).sum()
    log(f"Cyanorak hli groups: {len(groups)} (possible/putative: {n_poss})")
    gids = sorted(groups["group_id"])

    # all members of these groups in every KG organism (for breadth)
    r = genes_by_homolog_group(group_ids=gids, limit=None, conn=conn)
    log(f"genes_by_homolog_group all organisms: total_matching={r['total_matching']} returned={r['returned']} warnings={r.get('warnings')}")
    allm = to_dataframe(r)
    grp = allm[allm["organism_name"].isin(STRAINS)].copy()
    missing_strains = sorted(set(STRAINS) - set(allm["organism_name"]))
    log(f"strains with no Cyanorak hli member: {missing_strains}")

    # Route 2: name / product
    hits = []
    for s in STRAINS:
        r = genes_by_function(search_text=QUERY, organism=s, limit=None, conn=conn)
        df = to_dataframe(r)
        log(f"genes_by_function {s}: total_matching={r['total_matching']} returned={r['returned']} warnings={r.get('warnings')}")
        if df.empty:
            continue
        hits.append(df[df["organism_name"] == s])
    hits = pd.concat(hits, ignore_index=True)

    def cls(row):
        name, prod = str(row.get("gene_name") or ""), str(row.get("product") or "")
        if HLI_PRODUCT.search(prod) or HLI_NAME.match(name):
            return "hli_by_name_or_product"
        if CAB_PRODUCT.match(prod):
            return "bare_cab"
        return "other"
    hits["class"] = hits.apply(cls, axis=1)

    known = set(grp["locus_tag"]) | set(hits.loc[hits["class"] == "hli_by_name_or_product", "locus_tag"])

    # Route 3: eggNOG Cyanobacteria-level groups of known hli, plus groups named hli
    r = gene_homologs(locus_tags=sorted(known), source="eggnog", taxonomic_level="Cyanobacteria", limit=None, conn=conn)
    log(f"gene_homologs eggnog Cyanobacteria: total_matching={r['total_matching']} returned={r['returned']} warnings={r.get('warnings')}")
    h = to_dataframe(r)
    r = search_homolog_groups(search_text='"high light inducible" OR hli*', source="eggnog",
                              taxonomic_level="Cyanobacteria", limit=None, conn=conn)
    log(f"search_homolog_groups eggnog Cyanobacteria: total_matching={r['total_matching']} returned={r['returned']}")
    s = to_dataframe(r)
    s = s[s["consensus_product"].str.contains("high light inducible", case=False, na=False)
          | s["consensus_gene_name"].fillna("").str.match(r"^hli")]
    egg_ids = sorted(set(h["group_id"]) | set(s["group_id"]))
    log(f"eggNOG Cyanobacteria hli groups: {len(egg_ids)} ({len(set(h['group_id']))} from members, {len(set(s['group_id']))} named)")
    r = genes_by_homolog_group(group_ids=egg_ids, organisms=STRAINS, limit=None, conn=conn)
    log(f"genes_by_homolog_group eggnog members: total_matching={r['total_matching']} returned={r['returned']}")
    egg = to_dataframe(r)
    egg = egg[egg["organism_name"].isin(STRAINS)]

    # assemble
    genes = {}

    def add(tag, org, route):
        genes.setdefault(tag, {"organism": org, "routes": set()})["routes"].add(route)
    for x in grp.itertuples():
        add(x.locus_tag, x.organism_name, "cyanorak")
    for x in hits[hits["class"] == "hli_by_name_or_product"].itertuples():
        add(x.locus_tag, x.organism_name, "name_product")
    for x in egg.itertuples():
        add(x.locus_tag, x.organism_name, "eggnog")
    for x in hits[hits["class"] == "bare_cab"].itertuples():
        add(x.locus_tag, x.organism_name, "bare_cab")

    tags = sorted(genes)
    r = gene_details(locus_tags=tags, limit=None, conn=conn)
    log(f"gene_details: total_matching={r['total_matching']} returned={r['returned']}")
    det = to_dataframe(r).set_index("locus_tag")
    r = gene_ontology_terms(locus_tags=tags, ontology="pfam", limit=None, conn=conn)
    pf = to_dataframe(r)
    pfam = pf.groupby("locus_tag")["term_id"].apply(lambda v: ";".join(sorted(set(v))))

rows = []
for t, g in genes.items():
    d = det.loc[t] if t in det.index else {}
    prod = str(d.get("product", "") or "")
    seq = d.get("sequence")
    rows.append({"locus_tag": t, "organism": g["organism"], "routes": "+".join(sorted(g["routes"])),
                 "gene_name": d.get("gene_name"), "product": prod,
                 "aa_length": len(seq) if isinstance(seq, str) else None, "pfam": pfam.get(t, "")})
allg = pd.DataFrame(rows)


def status(r):
    routes = set(r.routes.split("+"))
    if r.locus_tag in ADD_FERRO54:
        return "added_decision_4.1_ferrochelatase54"
    if RELATIVE.search(r["product"]):
        return "relative_excluded"
    if routes & {"cyanorak", "name_product"}:
        return "core"
    if "high light inducible" in r["product"].lower():
        return "core"
    if r.locus_tag in ADD_DOMAIN:
        return "added_decision_4.1_domain"
    if r.locus_tag in KIND_A:
        return "added_decision_4.1_kind_A"
    if r.locus_tag in KIND_B:
        return "kind_B_sensitivity_only"
    return "candidate_unresolved"


allg["status"] = allg.apply(status, axis=1)
named = ADD_DOMAIN | ADD_FERRO54 | KIND_A | KIND_B
found_named = set(allg["locus_tag"]) & named
log(f"decision-4.1 named genes found by the routes: {len(found_named)} of {len(named)}; "
    f"missing: {sorted(named - found_named)}")
cand = allg[allg["status"] != "core"].sort_values(["organism", "locus_tag"])
cand.to_csv(OUT / "qc_hli_candidates.csv", index=False, encoding="utf-8")
log("non-core genes:\n" + cand[["organism", "locus_tag", "routes", "product", "aa_length", "status"]].to_string(index=False))

# breadth per Cyanorak group, over all KG organisms
allm["genus"] = allm["organism_name"].str.split().str[0]
br = allm.groupby(["group_id", "genus"])["organism_name"].nunique().unstack(fill_value=0)


def breadth(row):
    pro = row.get("Prochlorococcus", 0)
    other = row.drop("Prochlorococcus", errors="ignore").sum()
    if pro > 0 and other == 0:
        return "pro_only"
    if pro > 0:
        return "shared"
    return "syn_only"


br["breadth"] = br.apply(breadth, axis=1)
present6 = grp[grp["organism_name"].isin(STRESS6)].groupby("group_id")["organism_name"].nunique()
br["n_stress6_strains"] = present6.reindex(br.index).fillna(0).astype(int)
br = br.join(groups.set_index("group_id")[["consensus_product"]])
br.to_csv(OUT / "qc_hli_group_breadth.csv", encoding="utf-8")

keep = allg["status"].isin(["core", "added_decision_4.1_domain", "added_decision_4.1_ferrochelatase54",
                            "added_decision_4.1_kind_A"])
hs = allg[keep].copy()
kb = allg[allg["status"] == "kind_B_sensitivity_only"].copy()

g2 = grp[["locus_tag", "group_id"]].drop_duplicates()
dup = g2["locus_tag"].duplicated().sum()
log(f"genes in more than one Cyanorak hli group: {dup}")
g2 = g2.drop_duplicates("locus_tag")
cp = grp.groupby(["organism_name", "group_id"])["locus_tag"].nunique()


def label(df):
    df = df.merge(g2, on="locus_tag", how="left", validate="one_to_one")
    df["breadth"] = df["group_id"].map(br["breadth"]).fillna("no_group")
    df["copies_in_strain"] = [cp.get((o, g)) if pd.notna(g) else pd.NA for o, g in zip(df["organism"], df["group_id"])]
    df["copies_in_strain"] = df["copies_in_strain"].astype("Int64")
    n6 = df["group_id"].map(br["n_stress6_strains"])
    df["core_or_accessory"] = ""
    pro = df["breadth"] == "pro_only"
    df.loc[pro & (n6 == 6), "core_or_accessory"] = "core"
    df.loc[pro & (n6 < 6), "core_or_accessory"] = "accessory"
    df["group_id"] = df["group_id"].fillna("")
    df["role"] = df["organism"].map(lambda o: "target" if o in TARGETS else ("reference_MED4" if o in MED4 else "synechococcus"))
    return df


hs = label(hs)
hs["kind_b"] = False
kb = label(kb)
kb["kind_b"] = True
cols = ["locus_tag", "organism", "role", "group_id", "breadth", "copies_in_strain", "core_or_accessory",
        "kind_b", "status", "routes", "gene_name", "product", "aa_length", "pfam"]
hs = hs[cols].sort_values(["organism", "locus_tag"])
kb = kb[cols].sort_values(["organism", "locus_tag"])
hs.to_csv(OUT / "hli_set_noblocks.csv", index=False, encoding="utf-8")  # block_id added by 02_hli_blocks.py
kb.to_csv(OUT / "hli_kind_b.csv", index=False, encoding="utf-8")

# count checks vs proposal.md
EXPECTED = {"Prochlorococcus NATL2A": 41, "Prochlorococcus NATL1A": 41, "Prochlorococcus MIT9312": 25,
            "Prochlorococcus AS9601": 21, "Prochlorococcus MIT0604": 16, "Prochlorococcus MIT9301": 16,
            "Prochlorococcus MIT9313": 9, "Prochlorococcus MIT9303": 9, "Prochlorococcus MED4": 23,
            "Synechococcus CC9311": 16, "Synechococcus WH7803": 9, "Synechococcus WH8102": 8,
            "Synechococcus WH8109": 8, "Synechococcus PCC 7002": 5, "Synechococcus elongatus PCC 7942": 6,
            "Synechococcus elongatus UTEX 2973": 6}
cnt = hs.pivot_table(index="organism", columns="breadth", values="locus_tag", aggfunc="count", fill_value=0)
cnt["total"] = cnt.sum(axis=1)
cnt["expected_total"] = cnt.index.map(EXPECTED)
cnt["match"] = cnt["total"] == cnt["expected_total"]
cnt["kind_b"] = kb.groupby("organism").size().reindex(cnt.index).fillna(0).astype(int)
cnt.to_csv(OUT / "qc_hli_counts.csv", encoding="utf-8")
log("\nper-strain counts:\n" + cnt.to_string())

six = hs[hs["organism"].isin(STRESS6)]
for b in ["shared", "pro_only", "no_group"]:
    sub = six[six["breadth"] == b]
    log(f"six stress strains, {b}: {len(sub)} genes in {sub['group_id'].replace('', pd.NA).nunique()} groups")
for c in ["core", "accessory"]:
    sub = six[six["core_or_accessory"] == c]
    log(f"six stress strains, pro_only {c}: {len(sub)} genes in {sub['group_id'].nunique()} groups")
(OUT / "qc_01_hli_set_log.txt").write_text("\n".join(LOG) + "\n", encoding="utf-8")
