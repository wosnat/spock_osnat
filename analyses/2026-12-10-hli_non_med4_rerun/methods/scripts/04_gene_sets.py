"""Methods phase A, deliverable 3: comparison sets, marker sets, oxidative-stress candidates.

Annotation only — no expression values are read.

Comparison sets (proposal step 6), per strain:
  ribosomal_proteins  cyanorak.role:K.2  (Cyanorak strains)
  photosystem_II      cyanorak.role:J.8  (Cyanorak strains)
  chaperones          cyanorak.role:D.4  (Cyanorak strains); by gene name where Cyanorak is absent
  oxidative_stress    cyanorak.role:D.1.4 (Cyanorak strains; researcher decision 2026-12-06). Every candidate
                      route that was considered stays listed in qc_oxidative_stress_candidates.csv
Marker sets (proposal Controls table), by gene name, exact name match (case-insensitive):
  Name match is case-sensitive and allows a numeric suffix (idiA2, pstS2); "PSTA" (3-phosphoserine
  transaminase) therefore does not match pstA.
  nitrogen   glnA, glnB, amt (amt, amt1, amtB), ntcA, glsF, pipX, urtA   -> MIT9313 nitrogen deprivation
  iron       isiB, idiA                                                 -> MIT9313 iron starvation
  phosphate  pst / pho: pstS, pstC, pstA, pstB, phoA, phoX, phoB, phoR, phoU -> MIT9313 phosphate starvation, WH8102 P stress
  DNA repair recA, lexA, umuC, umuD, recN                               -> MIT0604 UV and mitomycin C
Outputs (methods/data/):
  comparison_sets.csv, marker_sets.csv, qc_marker_name_hits.csv,
  qc_oxidative_stress_candidates.csv, qc_oxidative_stress_examples.csv, qc_gene_set_sizes.csv
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/methods/scripts/04_gene_sets.py
"""
import re
from pathlib import Path

import pandas as pd
from multiomics_explorer import GraphConnection, gene_details, genes_by_ontology, resolve_gene, to_dataframe

OUT = Path("analyses/2026-12-10-hli_non_med4_rerun/methods/data")
hli = pd.read_csv(OUT / "hli_set.csv", encoding="utf-8")
HLI = set(hli["locus_tag"])

CYANORAK = ["Prochlorococcus AS9601", "Prochlorococcus MIT0604", "Prochlorococcus MIT9301",
            "Prochlorococcus MIT9303", "Prochlorococcus MIT9312", "Prochlorococcus MIT9313",
            "Prochlorococcus NATL1A", "Prochlorococcus NATL2A", "Prochlorococcus MED4",
            "Synechococcus CC9311", "Synechococcus WH7803", "Synechococcus WH8102", "Synechococcus WH8109"]
NON_CYANORAK = ["Synechococcus PCC 7002", "Synechococcus elongatus PCC 7942", "Synechococcus elongatus UTEX 2973"]
TARGETS = CYANORAK[:8]
CHAPERONE_NAMES = ["dnaK", "dnaJ", "groEL", "groL", "groES", "groS", "clpB", "htpG", "grpE", "hspA"]

EXP = {  # experiment ids the marker sets apply to (proposal Controls table)
    "mit9313_N": "10.1038/msb4100087_nitrogen_nitrogen_deprivation_mit9313_mit9313_microarray",
    "mit9313_Fe": "10.1038/ismej.2011.49_iron_iron_starvation_mit9313_mit9313_microarray",
    "mit9313_P": "10.1073/pnas.0601301103_phosphorus_phosphate_starvation_mit9313_microarray",
    "wh8102_P": "10.1038/ismej.2009.31_p_stress_wh8102_microarray",
    "mit0604_uv": "10.1016/j.cell.2022.12.006_uv_dna_damage_mit0604",
    "mit0604_mmc": "10.1016/j.cell.2022.12.006_mmc_dna_damage_mit0604",
}
MARKERS = [
    ("nitrogen", "Prochlorococcus MIT9313", ["glnA", "glnB", "amt", "amt1", "amtB", "ntcA", "glsF", "pipX", "urtA"], [EXP["mit9313_N"]]),
    ("iron", "Prochlorococcus MIT9313", ["isiB", "idiA"], [EXP["mit9313_Fe"]]),
    ("phosphate", "Prochlorococcus MIT9313", ["pstS", "pstC", "pstA", "pstB", "phoA", "phoX", "phoB", "phoR", "phoU"], [EXP["mit9313_P"]]),
    ("phosphate", "Synechococcus WH8102", ["pstS", "pstC", "pstA", "pstB", "phoA", "phoX", "phoB", "phoR", "phoU"], [EXP["wh8102_P"]]),
    ("DNA_repair", "Prochlorococcus MIT0604", ["recA", "lexA", "umuC", "umuD", "recN"], [EXP["mit0604_uv"], EXP["mit0604_mmc"]]),
]

OX_CANDIDATES = [  # (candidate_id, ontology, term_ids, label)
    ("cyanorak_D.1.4", "cyanorak_role", ["cyanorak.role:D.1.4"], "Cyanorak: Adaptation/acclimation ... > Oxidative stress"),
    ("tigr_96", "tigr_role", ["tigr.role:96"], "TIGR role: Cellular processes / Detoxification"),
    ("go_0006979", "go_bp", ["go:0006979"], "GO BP: response to oxidative stress (and descendants)"),
    ("go_0034599", "go_bp", ["go:0034599"], "GO BP: cellular response to oxidative stress (and descendants)"),
    ("go_0000302", "go_bp", ["go:0000302"], "GO BP: response to reactive oxygen species (and descendants)"),
    ("go_0016209", "go_mf", ["go:0016209"], "GO MF: antioxidant activity (and descendants)"),
    ("go_0004601", "go_mf", ["go:0004601"], "GO MF: peroxidase activity (and descendants)"),
    ("kegg_antioxidant_KOs", "kegg",
     ["kegg.orthology:K03782", "kegg.orthology:K00518", "kegg.orthology:K04564", "kegg.orthology:K04565",
      "kegg.orthology:K03781", "kegg.orthology:K11065", "kegg.orthology:K00432", "kegg.orthology:K03386",
      "kegg.orthology:K03564", "kegg.orthology:K04063", "kegg.orthology:K03387", "kegg.orthology:K00428"],
     "KEGG KOs: catalase(-peroxidase), superoxide dismutases, peroxiredoxins, glutathione/cyt c peroxidase"),
]
OX_NAMES = ["katG", "katE", "sodA", "sodB", "sodN", "ahpC", "ahpF", "bcp", "prxQ", "tpx", "gpx", "btuE", "osmC"]
LOG = []


def log(m):
    print(m)
    LOG.append(str(m))


def by_names(names, organism, conn, tag):
    out, raw = [], []
    for nm in names:
        r = resolve_gene(identifier=nm, organism=organism, limit=None, conn=conn)
        for x in r["results"]:
            if x["organism_name"] != organism:
                continue
            # case-sensitive: 'PSTA' (3-phosphoserine transaminase) must not match 'pstA';
            # a numbered paralog name (idiA2, pstS2) counts as the same name
            exact = bool(re.fullmatch(re.escape(nm) + r"\d*", str(x.get("gene_name") or "")))
            raw.append({"use": tag, "organism": organism, "query": nm, "locus_tag": x["locus_tag"],
                        "gene_name": x.get("gene_name"), "product": x.get("product"), "exact_name_match": exact})
            if exact:
                out.append({"organism": organism, "query": nm, "locus_tag": x["locus_tag"],
                            "gene_name": x.get("gene_name"), "product": x.get("product")})
    return out, raw


def by_terms(onto, term_ids, organism, conn):
    r = genes_by_ontology(ontology=onto, term_ids=term_ids, organism=organism, min_gene_set_size=0,
                          max_gene_set_size=100000, limit=None, conn=conn)
    df = to_dataframe(r)
    if r.get("warnings"):
        log(f"  warnings {onto} {term_ids[:2]} {organism}: {r['warnings']}")
    if df.empty:
        return df
    return df[df["organism_name"] == organism]


comp, raw_hits = [], []
with GraphConnection() as conn:
    for s in CYANORAK:
        for set_name, term in [("ribosomal_proteins", "cyanorak.role:K.2"), ("photosystem_II", "cyanorak.role:J.8"),
                               ("chaperones", "cyanorak.role:D.4"),
                               ("oxidative_stress", "cyanorak.role:D.1.4")]:
            df = by_terms("cyanorak_role", [term], s, conn)
            for x in df.drop_duplicates("locus_tag").itertuples():
                comp.append({"set_name": set_name, "organism": s, "locus_tag": x.locus_tag,
                             "gene_name": getattr(x, "gene_name", None), "product": getattr(x, "product", None),
                             "source": term})
    for s in NON_CYANORAK:
        hits, raw = by_names(CHAPERONE_NAMES, s, conn, "chaperones_by_name")
        raw_hits += raw
        for x in hits:
            comp.append({"set_name": "chaperones", "organism": s, "locus_tag": x["locus_tag"],
                         "gene_name": x["gene_name"], "product": x["product"], "source": "gene_name:" + x["query"]})

    mk = []
    for mset, s, names, exps in MARKERS:
        hits, raw = by_names(names, s, conn, "marker_" + mset)
        raw_hits += raw
        for x in hits:
            mk.append({"marker_set": mset, "organism": s, "locus_tag": x["locus_tag"], "gene_name": x["gene_name"],
                       "product": x["product"], "query_name": x["query"], "applies_to_experiments": ";".join(exps)})

    # oxidative-stress candidates
    ox_rows, ox_genes = [], []
    for cid, onto, terms, label in OX_CANDIDATES:
        for s in CYANORAK:
            df = by_terms(onto, terms, s, conn)
            tags = sorted(set(df["locus_tag"])) if not df.empty else []
            ox_rows.append({"candidate_id": cid, "route": onto, "term_ids": ";".join(terms), "label": label,
                            "organism": s, "n_genes": len(tags), "n_hli_in_set": len(set(tags) & HLI)})
            for x in (df.drop_duplicates("locus_tag").itertuples() if not df.empty else []):
                ox_genes.append({"candidate_id": cid, "organism": s, "locus_tag": x.locus_tag,
                                 "gene_name": getattr(x, "gene_name", None), "product": getattr(x, "product", None)})
    for s in CYANORAK:
        hits, raw = by_names(OX_NAMES, s, conn, "oxidative_by_name")
        tags = sorted({x["locus_tag"] for x in hits})
        ox_rows.append({"candidate_id": "gene_names", "route": "gene_name", "term_ids": ";".join(OX_NAMES),
                        "label": "Gene names: " + ", ".join(OX_NAMES), "organism": s, "n_genes": len(tags),
                        "n_hli_in_set": len(set(tags) & HLI)})
        for x in hits:
            ox_genes.append({"candidate_id": "gene_names", "organism": s, "locus_tag": x["locus_tag"],
                             "gene_name": x["gene_name"], "product": x["product"]})

comp = pd.DataFrame(comp).drop_duplicates(["set_name", "organism", "locus_tag"])
comp["is_hli"] = comp["locus_tag"].isin(HLI)
comp.to_csv(OUT / "comparison_sets.csv", index=False, encoding="utf-8")
mk = pd.DataFrame(mk).drop_duplicates(["marker_set", "organism", "locus_tag"])
mk["note"] = mk["product"].map(lambda p: "fragment, likely pseudogene (KG product)"
                               if re.search(r"pseudogene|fragment", str(p), re.I) else "")
mk.to_csv(OUT / "marker_sets.csv", index=False, encoding="utf-8")
pd.DataFrame(raw_hits).to_csv(OUT / "qc_marker_name_hits.csv", index=False, encoding="utf-8")

sizes = comp.groupby(["organism", "set_name"]).size().unstack(fill_value=0)
sizes["hli_in_any_comparison_set"] = comp[comp["is_hli"]].groupby("organism").size().reindex(sizes.index).fillna(0).astype(int)
sizes.to_csv(OUT / "qc_gene_set_sizes.csv", encoding="utf-8")
pd.set_option("display.width", 250)
log("comparison set sizes:\n" + sizes.to_string())
log("\nmarker sets:\n" + mk[["marker_set", "organism", "locus_tag", "gene_name", "query_name"]].to_string(index=False))
log("\nmarker names not found (exact):")
for mset, s, names, exps in MARKERS:
    got = set(mk.loc[(mk.marker_set == mset) & (mk.organism == s), "query_name"])
    log(f"  {mset} {s}: missing {sorted(set(names) - got)}")

ox = pd.DataFrame(ox_rows)
oxg = pd.DataFrame(ox_genes).drop_duplicates(["candidate_id", "organism", "locus_tag"])
# overlap of each candidate with Cyanorak D.1.4, per strain
d14 = oxg[oxg["candidate_id"] == "cyanorak_D.1.4"].groupby("organism")["locus_tag"].apply(set)
ox["n_shared_with_cyanorak_D.1.4"] = [len(set(oxg.loc[(oxg.candidate_id == c) & (oxg.organism == o), "locus_tag"]) & d14.get(o, set()))
                                      for c, o in zip(ox["candidate_id"], ox["organism"])]
wide = ox.pivot_table(index=["candidate_id", "route", "label", "term_ids"], columns="organism", values="n_genes").reset_index()
ox.to_csv(OUT / "qc_oxidative_stress_candidates.csv", index=False, encoding="utf-8")
wide.to_csv(OUT / "qc_oxidative_stress_candidates_wide.csv", index=False, encoding="utf-8")

# 10 example genes per candidate: target strains first, distinct products, deterministic order
ex = []
for cid, g in oxg.groupby("candidate_id"):
    g = g.assign(target=g["organism"].isin(TARGETS)).sort_values(["target", "organism", "locus_tag"], ascending=[False, True, True])
    g = g.drop_duplicates("product").head(10)
    ex.append(g.drop(columns="target"))
ex = pd.concat(ex)
ex["is_hli"] = ex["locus_tag"].isin(HLI)
ex.to_csv(OUT / "qc_oxidative_stress_examples.csv", index=False, encoding="utf-8")
log("\noxidative-stress candidates (genes per strain):\n" + wide.drop(columns=["term_ids"]).to_string(index=False))
log("\nhli genes inside a candidate (per strain, summed): " + ox.groupby("candidate_id")["n_hli_in_set"].sum().to_string())
(OUT / "qc_04_gene_sets_log.txt").write_text("\n".join(LOG) + "\n", encoding="utf-8")
