"""Task A: KG publications that make statements about hli genes, set beside this analysis's calls.

KG calls (all via the multiomics_explorer Python API):
  - list_publications(verbose=True, limit=None)                     -> abstract / description sentences mentioning hli
  - discussed_by_publication(all DOIs, verbose=True, limit=None)    -> gene-linked prose statements (evidence quotes)
  - list_experiments(experiment_ids=<target-strain experiments>, verbose=True, limit=None)
                                                                    -> hli mentions in experiment text fields
Existing files read: methods/data/hli_set.csv, methods/data/experiments.csv,
  analysis/data/gene_calls.csv, gene_unit_cells.csv, hli_unit_calls.csv, gene_categories.csv, gene_scores.csv.

Writes evaluation/data/literature_comparison.csv  (one row per finding x statement; "no KG statement" rows included)
       evaluation/data/literature_links.csv       (one row per statement x linked gene x relevant unit)
       evaluation/data/literature_kg_calls.csv
       evaluation/data/literature_experiment_text_hits.csv
Run from repo root:
  uv run python -X utf8 analyses/2026-12-10-hli_non_med4_rerun/evaluation/scripts/01_literature.py

Verdicts and their reasons are written by hand below (VERDICTS) after reading the computed columns;
the evidence columns are computed from the files.
"""
import re
from pathlib import Path

import pandas as pd
import multiomics_explorer as me

ROOT = Path("analyses/2026-12-10-hli_non_med4_rerun")
OUT = ROOT / "evaluation" / "data"
OUT.mkdir(parents=True, exist_ok=True)
ANA = ROOT / "analysis" / "data"
MET = ROOT / "methods" / "data"

# hli text pattern; (?![iI]) keeps the HLII ecotype name out
HLI_RE = re.compile(r"\bhli(?![iI])|high[\s-]*light[\s-]*induc|\bHLIP", re.IGNORECASE)

hli = pd.read_csv(MET / "hli_set.csv", encoding="utf-8")
hli_info = hli.set_index("locus_tag")
exps = pd.read_csv(MET / "experiments.csv", encoding="utf-8")
gcalls = pd.read_csv(ANA / "gene_calls.csv", encoding="utf-8")
cells = pd.read_csv(ANA / "gene_unit_cells.csv", encoding="utf-8")
ucalls = pd.read_csv(ANA / "hli_unit_calls.csv", encoding="utf-8")
cats = pd.read_csv(ANA / "gene_categories.csv", encoding="utf-8")
scores = pd.read_csv(ANA / "gene_scores.csv", encoding="utf-8")

kg_calls = []

# ---------------------------------------------------------------- KG pulls
pubs = me.list_publications(verbose=True, limit=None)
kg_calls.append(dict(tool="list_publications", args="verbose=True, limit=None",
                     total_matching=pubs["total_matching"], returned=len(pubs["results"]),
                     truncated=pubs.get("truncated"), warnings=" | ".join(pubs.get("warnings") or [])))
P = pd.DataFrame(pubs["results"])
P["doi_l"] = P.doi.str.lower()
dois = list(P.doi)

disc = me.discussed_by_publication(publication_dois=dois, verbose=True, limit=None)
kg_calls.append(dict(tool="discussed_by_publication",
                     args=f"publication_dois=all {len(dois)} KG DOIs, verbose=True, limit=None",
                     total_matching=disc["total_matching"], returned=len(disc["results"]),
                     truncated=disc.get("truncated"),
                     warnings=" | ".join(disc.get("warnings") or []) +
                     f" not_found={disc['not_found']} not_matched={disc['not_matched']}"))
assert disc["total_matching"] == len(disc["results"]), "discussed_by_publication truncated"
D = pd.DataFrame(disc["results"]).rename(columns={"organism_name": "organism"})  # explorer 0.1.0-alpha.7 renamed the field organism -> organism_name
D["doi_l"] = D.doi.str.lower()
D["evidence"] = D.evidence.fillna("")
D["is_hli_tag"] = D.entity_id.isin(set(hli.locus_tag))
D["text_hli"] = D.evidence.str.contains(HLI_RE) | D.entity_name.fillna("").str.contains(HLI_RE)

target_eids = list(exps.loc[exps.role == "target", "experiment_id"])
le = me.list_experiments(experiment_ids=target_eids, verbose=True, limit=None)
kg_calls.append(dict(tool="list_experiments", args=f"experiment_ids={len(target_eids)} target-strain experiments, verbose=True, limit=None",
                     total_matching=le["total_matching"], returned=len(le["results"]),
                     truncated=le.get("truncated"),
                     warnings=" | ".join(le.get("warnings") or []) + f" not_found={le.get('not_found')}"))
text_hits = []
for r in le["results"]:
    for fld in ("experiment_name", "treatment", "control", "experimental_context", "design_notes", "data_notes"):
        t = r.get(fld)
        if isinstance(t, str) and HLI_RE.search(t):
            text_hits.append(dict(experiment_id=r["experiment_id"], field=fld, text=t))
pd.DataFrame(text_hits, columns=["experiment_id", "field", "text"]).to_csv(
    OUT / "literature_experiment_text_hits.csv", index=False, encoding="utf-8")
print("experiment text fields mentioning hli:", len(text_hits))

# ---------------------------------------------------------------- statements
# gene-linked statements: rows with hli tags or hli text
# one statement = (doi, quoted sentence): evidence strings differ only in the trailing location note
QUOTE_RE = re.compile(r"“(.*?)”")


def quote_of(ev):
    m = QUOTE_RE.search(ev)
    return m.group(1) if m else ev


D["quote"] = D.evidence.map(quote_of)
stm_rows = D[D.is_hli_tag | D.text_hli]
statements = {}
for (doi, q), g in stm_rows.groupby(["doi", "quote"], sort=False):
    allg = D[(D.doi == doi) & (D.quote == q) & (D.entity_kind == "gene")]
    ev = " / ".join(dict.fromkeys(allg.evidence)) if len(allg) else " / ".join(dict.fromkeys(g.evidence))
    statements[(doi, q)] = dict(doi=doi, field="discusses.evidence", text=ev,
                                 prominence=";".join(sorted(set(allg.prominence))),
                                 linked=list(allg.entity_id), linked_org=list(allg.organism),
                                 linked_names=list(allg.entity_name.fillna("")))
# publication text sentences
for p in P.itertuples():
    for fld in ("abstract", "description"):
        t = getattr(p, fld, None)
        if not isinstance(t, str):
            continue
        for s in re.split(r"(?<=[.;])\s+", t):
            if HLI_RE.search(s):
                statements[(p.doi, s.strip())] = dict(doi=p.doi, field=f"publication.{fld}", text=s.strip(),
                                                      prominence="", linked=[], linked_org=[], linked_names=[])
print("statements found:", len(statements))


def find_stmt(doi, sub):
    hits = [k for k in statements if k[0].lower() == doi.lower() and sub in k[1]]
    assert len(hits) == 1, (doi, sub, hits)
    return hits[0]


def other_hli_linked(doi, exclude):
    g = D[(D.doi_l == doi.lower()) & D.is_hli_tag & ~D.entity_id.isin(exclude)]
    return ";".join(sorted(set(g.entity_id)))


def doi_disc_counts(doi):
    g = D[D.doi_l == doi.lower()]
    p = P[P.doi_l == doi.lower()]
    txt = " ".join(str(p[c].iloc[0]) for c in ("abstract", "description") if c in p and len(p)) if len(p) else ""
    return (f"{doi}: {len(g)} discusses edges, {int(g.is_hli_tag.sum())} to hli locus tags, "
            f"{int(g.text_hli.sum())} with hli text; abstract/description mention hli: {bool(HLI_RE.search(txt))}")


# ---------------------------------------------------------------- our calls
def fmt_p(x):
    return "" if pd.isna(x) else f"{x:.2g}"


def set_call(unit):
    u = ucalls[(ucalls.unit_id == unit) & (ucalls.set_name == "hli")]
    if not len(u):
        return f"{unit}: no set-level row"
    r = u.iloc[0]
    return (f"{unit} [{r['class']}]: {r.unit_call} (q_up={fmt_p(r.bh_q_up)}, up at {r.up_at_k_of_n} tps; "
            f"q_down={fmt_p(r.bh_q_down)}, down at {r.down_at_k_of_n} tps; mixed={r.mixed})")


def tp_counts(unit):
    g = gcalls[(gcalls.unit_id == unit) & gcalls.kept_gene_level & gcalls.unit_in_use]
    parts = []
    for (eid, tp), gt in g.groupby(["experiment_id", "timepoint"], sort=False):
        vc = gt.call.value_counts()
        short = eid.split("_", 1)[1][:45]
        parts.append(f"{short} {tp}: up {vc.get('up', 0)}/down {vc.get('down', 0)} of {gt.locus_tag.nunique()}")
    return "; ".join(parts)


def gene_unit_detail(tag, unit):
    g = gcalls[(gcalls.locus_tag == tag) & (gcalls.unit_id == unit)].sort_values(["experiment_id", "timepoint_order"])
    tps = []
    for r in g.itertuples():
        lfc = "" if pd.isna(r.log2fc) else f" log2fc={r.log2fc:.2f}"
        kept = "" if r.kept_gene_level else " [tp not kept]"
        listed = "" if r.listed else " [not in table]"
        tps.append(f"{r.experiment_id.split('_', 1)[1][:40]} {r.timepoint}={r.call}{lfc}{listed}{kept}")
    c = cells[(cells.locus_tag == tag) & (cells.unit_id == unit)]
    cell = (f"{c.cell.iloc[0]} (up {c.n_up.iloc[0]}, down {c.n_down.iloc[0]} of {c.n_measured.iloc[0]} measured tps)"
            if len(c) else "no unit cell")
    return cell, "; ".join(tps)


def breadth(tag):
    if tag not in hli_info.index:
        return "not in hli set"
    r = hli_info.loc[tag]
    b = {"shared": "conserved", "pro_only": "Pro-specific"}.get(r.breadth, r.breadth)
    if r.breadth == "pro_only":
        b += f" ({'Pro core' if r.core_or_accessory == 'core' else 'Pro accessory'})"
    return f"{b}; {r.group_id}; copies={r.copies_in_strain}"


def gene_category(tag):
    c = cats[cats.locus_tag == tag]
    s = scores[scores.locus_tag == tag]
    if not len(c):
        return "no category row"
    return (f"category={c.category.iloc[0]}; up_kinds={c.up_kinds.iloc[0] if pd.notna(c.up_kinds.iloc[0]) else ''}; "
            f"stress score={s.score.iloc[0]:.2f}" if len(s) else f"category={c.category.iloc[0]}")


# ---------------------------------------------------------------- findings
FINDINGS = [
    dict(fid=1, finding="AS9601 salt: hli up", strain="AS9601", units=["AS9601_salt"]),
    dict(fid=2, finding="NATL1A low salinity: hli not up", strain="NATL1A", units=["NATL1A_salt"]),
    dict(fid=3, finding="NATL2A extended darkness: hli up and down (coculture main; axenic sensitivity: up, no fall)",
         strain="NATL2A", units=["NATL2A_darkness"],
         extra_eids=["10.1128/mSystems.00040-18_darkness_extended_darkness_natl2a_rnaseq_axenic",
                     "10.1093/ismeco/ycae131_darkness_darktolerant_coculture_under_1311_natl2a_rnaseq"]),
    dict(fid=4, finding="MIT9313 nitrogen deprivation: hli up", strain="MIT9313", units=["MIT9313_nitrogen"]),
    dict(fid=5, finding="MIT9313 iron starvation: hli not up", strain="MIT9313", units=["MIT9313_iron", "MIT9313_iron_readded"]),
    dict(fid=6, finding="MIT9313 phosphate starvation: hli not up", strain="MIT9313", units=["MIT9313_phosphorus"]),
    dict(fid=7, finding="MIT9312 and NATL2A plastic leachate: hli up", strain="MIT9312;NATL2A",
         units=["MIT9312_plastic", "NATL2A_plastic"]),
    dict(fid=8, finding="MIT9313 alternative N sources (urea, nitrite): hli up (from urea)", strain="MIT9313",
         units=["MIT9313_N_source"]),
    dict(fid=9, finding="MIT9313 / NATL2A coculture with a heterotroph", strain="MIT9313;NATL2A",
         units=["MIT9313_coculture_low_density", "MIT9313_coculture_high_density", "NATL2A_coculture"]),
    dict(fid=10, finding="Prochlorococcus-specific vs conserved: does any KG publication say which hli genes respond?",
         strain="all", units=[]),
]
unit_eids = exps.dropna(subset=["unit_id"]).groupby("unit_id").experiment_id.apply(list).to_dict()


def source_dois(f):
    eids = [e for u in f["units"] for e in unit_eids.get(u, [])] + f.get("extra_eids", [])
    out = []
    for e in eids:
        d = e.split("_", 1)[0]
        if d not in out:
            out.append(d)
    return out


# Statements assigned to findings, with relation and hand-written verdicts.
# key: (finding id, doi, evidence/sentence substring)
VERDICTS = [
    (1, "10.1016/j.micres.2015.04.006", "Many of the highly expressed genes",
     "consistency", "agrees",
     "Statement is in the abstract after 'Transcript abundance were higher for genes...'; no gene linked by the KG. "
     "Our set call on the same RNA-seq table: up; 11 of 21 hli genes up. Agreement assumes 'highly expressed' means "
     "higher in salt-acclimated than control cells; the quote alone does not say."),
    (4, "10.1038/msb4100087", "MIT9313 hli5, hli7, hli1) were among the most upregulated genes in the genome during N stress",
     "consistency", "agrees",
     "Same microarray data. Linked gene PMT1314 (conserved group CK_00001414) up at 2 of 3 kept tps; set-level up. "
     "'Among the most upregulated' is a rank claim; we hold only the source log2FC, not the genome rank."),
    (4, "10.1038/msb4100087", "In MIT9313, hli5 and hli7 genes were by far the most upregulated",
     "consistency", "agrees",
     "Same microarray data. Linked gene PMT_0990 up at 3 of 3 kept tps. The quote does not name the condition "
     "(N stress or N source); listed under both findings 4 and 8. Rank not checked."),
    (8, "10.1038/msb4100087", "In MIT9313, hli5 and hli7 genes were by far the most upregulated",
     "consistency", "agrees",
     "Same microarray data. Linked gene PMT_0990 significantly up in the source tables on urea (log2FC 7.15) and "
     "nitrite (4.88; nitrite time point not kept in our gene-level counts). The quote does not name the condition; "
     "listed under both findings 4 and 8."),
    (8, "10.1038/msb4100087", "hli5 and hli7 were highly upregulated on nitrite and urea",
     "consistency", "agrees",
     "Same microarray data. Linked gene PMT0992 significantly up in the source tables on nitrite (log2FC 3.55) and "
     "urea (6.54). Set level: unit up; the nitrite dataset was not testable at set level, so its time point is not "
     "kept in our gene-level counts and set-level agreement rests on urea."),
    (5, "10.1038/ismej.2011.49", "differentially expressed in both strains is the hli gene",
     "consistency", "can't tell",
     "Quote gives no direction and no comparison. MIT9313 PMT_1154 not significant at 16, 28, 53 h of iron starvation "
     "(not in table at 28 h) and down after iron was re-added (rescue, class 'unclear'). Agrees if the statement refers "
     "to the rescue comparison, disagrees if to starvation. MED4 PMM1404 is linked to the same quote (MED4 reference)."),
    (9, "10.1038/ismej.2016.82", "Early changes indicated reduced stress",
     "consistency", "agrees",
     "Abstract: hli transcripts depleted early in coculture. Our NATL2A_coculture set call: down at 4 of 4 tested tps "
     "(q 2.0e-37); class 'unclear', outside the test. No gene linked by the KG to this sentence."),
    (9, "10.1038/ismej.2016.82", "12 encoded members of the high light inducible",
     "consistency", "can't tell",
     "Quote gives no direction; KG links 1 of the 12 genes (PMN2A_0886, Pro accessory). That gene was up at 24 h and "
     "48 h (log2FC 0.41, 0.44), against the set-level fall; 32 of 41 hli genes were down at 24 h and at 48 h."),
]


def stmt_record(f, key, relation, verdict, reason):
    s = statements[key]
    linked = s["linked"]
    hli_linked = [t for t in linked if t in set(hli.locus_tag)]
    gene_calls_txt, mags = [], []
    for t in hli_linked:
        org = hli_info.loc[t, "organism"]
        units = [u for u in f["units"] if ucalls.loc[ucalls.unit_id == u, "organism"].eq(org).any()]
        if not units:
            gene_calls_txt.append(f"{t}: {gene_category(t)} (no unit of this finding in {org})")
            continue
        for u in units:
            cell, detail = gene_unit_detail(t, u)
            gene_calls_txt.append(f"{t} [{breadth(t)}] {u}: {cell}")
            mags.append(f"{t} {u}: {detail}")
    return dict(
        finding_id=f["fid"], finding=f["finding"], strain=f["strain"], our_units=";".join(f["units"]),
        data_source_dois=";".join(source_dois(f)),
        statement_doi=s["doi"], statement_field=s["field"], statement_text=s["text"], kg_prominence=s["prominence"],
        linked_locus_tags=";".join(linked) if linked else "none (statement not linked to genes)",
        linked_hli_breadth=" | ".join(f"{t}: {breadth(t)}" for t in linked),
        other_hli_tags_linked_by_same_doi=other_hli_linked(s["doi"], linked),
        source_magnitude="KG holds no magnitude in the statement; source-table log2FC: " + (" || ".join(mags) if mags else "n/a"),
        our_gene_calls=" | ".join(gene_calls_txt) if gene_calls_txt else "n/a (no gene linked)",
        our_set_call=" | ".join(set_call(u) for u in f["units"]),
        hli_genes_per_tp=" | ".join(f"{u}: {tp_counts(u)}" for u in f["units"]),
        relation=relation, verdict=verdict, verdict_reason=reason)


rows = []
used = set()
for f in FINDINGS[:-1]:
    vs = [v for v in VERDICTS if v[0] == f["fid"]]
    for fid, doi, sub, rel, ver, why in vs:
        key = find_stmt(doi, sub)
        used.add(key)
        rows.append(stmt_record(f, key, rel, ver, why))
    if not vs:
        srcs = source_dois(f)
        rows.append(dict(
            finding_id=f["fid"], finding=f["finding"], strain=f["strain"], our_units=";".join(f["units"]),
            data_source_dois=";".join(srcs), statement_doi=";".join(srcs), statement_field="none",
            statement_text="no KG statement", kg_prominence="",
            linked_locus_tags="none", linked_hli_breadth="", other_hli_tags_linked_by_same_doi="",
            source_magnitude="n/a", our_gene_calls="n/a",
            our_set_call=" | ".join(set_call(u) for u in f["units"]),
            hli_genes_per_tp=" | ".join(f"{u}: {tp_counts(u)}" for u in f["units"]),
            relation="n/a", verdict="no KG statement",
            verdict_reason="Checked: " + " || ".join(doi_disc_counts(d) for d in srcs)))
    else:
        # record the coverage check for source DOIs that hold no statement for this finding
        for d in source_dois(f):
            if not any(r["statement_doi"].lower() == d.lower() and r["finding_id"] == f["fid"] for r in rows):
                rows.append(dict(
                    finding_id=f["fid"], finding=f["finding"], strain=f["strain"], our_units=";".join(f["units"]),
                    data_source_dois=";".join(source_dois(f)), statement_doi=d, statement_field="none",
                    statement_text="no KG statement", kg_prominence="", linked_locus_tags="none",
                    linked_hli_breadth="", other_hli_tags_linked_by_same_doi="", source_magnitude="n/a",
                    our_gene_calls="n/a", our_set_call=" | ".join(set_call(u) for u in f["units"]),
                    hli_genes_per_tp="", relation="n/a", verdict="no KG statement",
                    verdict_reason="Checked: " + doi_disc_counts(d)))

# Finding 10: every gene-linked hli statement in the KG, with the breadth of its genes.
F10 = {  # evidence substring -> (verdict, reason); default "can't tell"
    "were constitutively expressed under all experimental conditions":
        ("agrees",
         "MED4 light shifts. Of the 5 genes called constitutive, 3 are conserved (PMM0064, PMM0093, PMM0471) and 2 "
         "Pro-specific single-copy (PMM1317, PMM1390). The 4th conserved gene (PMM1482) is in Steglich's 'modest to "
         "minor' list. No conserved gene is in the lists of light-responsive genes. Different strain and condition "
         "from our non-MED4 pattern."),
    "only modest to minor changes were detectable":
        ("can't tell",
         "MED4 light shifts. Mixed: 1 conserved (PMM1482) and 4 Pro-specific genes; the statement does not separate "
         "the two groups."),
    "The same expression pattern was apparent for hli4":
        ("can't tell",
         "MED4 light shifts. All 4 linked genes are Pro-specific; the quote gives no direction ('same expression pattern')."),
    "high-light inducible genes (hli5,6,7,11,14,17,19)":
        ("agrees",
         "MED4 phage infection in light. All 7 linked genes are Pro-specific; no conserved gene is named among the "
         "enriched hli transcripts. Different strain and condition."),
    "MED4 hli10 was the first and most highly upregulated":
        ("can't tell", "MED4 N stress; names one Pro-specific single-copy gene (PMM1390); no contrast with conserved genes."),
    "MIT9313 hli5, hli7, hli1) were among the most upregulated genes in the genome during N stress":
        ("can't tell",
         "MIT9313 N stress (data used here). Linked gene PMT1314 is conserved (CK_00001414) and is named among the "
         "most upregulated genes; up at 2 of 3 kept tps in our calls. The statement does not contrast the groups."),
    "Expression of both single copy (hli20) and multi-copy (hli10) genes co-varied":
        ("can't tell", "MED4 diel cycle; contrasts copy number, says both kinds co-varied with Pcellmax. Not a stress comparison."),
}
f10 = FINDINGS[-1]
for key, s in statements.items():
    if s["field"] != "discusses.evidence":
        continue
    hli_linked = [t for t in s["linked"] if t in set(hli.locus_tag)]
    if not hli_linked:
        continue
    match = [k for k in F10 if k in s["text"]]
    ver, why = F10[match[0]] if match else (
        "can't tell", "Statement does not say which hli genes respond and which do not, or does not contrast conserved with Pro-specific genes.")
    orgs = sorted(set(hli_info.loc[hli_linked, "organism"]))
    target_strain = any("MED4" not in o and "Prochlorococcus" in o for o in orgs)
    data_used = any(hli_info.loc[t, "role"] == "target" for t in hli_linked)
    rel = ("consistency" if target_strain and s["doi"].lower() in
           {d.lower() for f in FINDINGS[:-1] for d in source_dois(f)} else
           "independent (MED4 study; MED4 data enter only as the reference)" if all("MED4" in o for o in orgs) else
           "independent (strain/study not in the target result)")
    comp = pd.Series([breadth(t).split(";")[0] for t in hli_linked]).value_counts().to_dict()
    rows.append(dict(
        finding_id=10, finding=f10["finding"], strain=";".join(orgs), our_units="",
        data_source_dois="", statement_doi=s["doi"], statement_field=s["field"], statement_text=s["text"],
        kg_prominence=s["prominence"], linked_locus_tags=";".join(s["linked"]),
        linked_hli_breadth=" | ".join(f"{t}: {breadth(t)}" for t in s["linked"]) + f" || counts: {comp}",
        other_hli_tags_linked_by_same_doi=other_hli_linked(s["doi"], s["linked"]),
        source_magnitude="KG holds no magnitude in the statement",
        our_gene_calls=" | ".join(f"{t}: {gene_category(t)}" for t in hli_linked),
        our_set_call="n/a (gene-level question)", hli_genes_per_tp="",
        relation=rel, verdict=ver, verdict_reason=why))

out = pd.DataFrame(rows)
out.to_csv(OUT / "literature_comparison.csv", index=False, encoding="utf-8")

# ---------------------------------------------------------------- links table
links = []
for r in out.itertuples():
    tags = [t for t in str(r.linked_locus_tags).split(";") if t in set(hli.locus_tag)]
    for t in tags:
        org = hli_info.loc[t, "organism"]
        units = [u for u in str(r.our_units).split(";") if u and ucalls.loc[ucalls.unit_id == u, "organism"].eq(org).any()]
        if not units:  # finding 10, or a gene outside this finding's strains: one summary row
            links.append(dict(
                finding_id=r.finding_id, statement_doi=r.statement_doi, statement_text=r.statement_text,
                locus_tag=t, organism=org, gene_name=hli_info.loc[t, "gene_name"], group_id=hli_info.loc[t, "group_id"],
                breadth={"shared": "conserved", "pro_only": "Pro-specific"}.get(hli_info.loc[t, "breadth"], hli_info.loc[t, "breadth"]),
                core_or_accessory=hli_info.loc[t, "core_or_accessory"], unit_id="(all units; gene category)",
                unit_class="", cell=gene_category(t), n_up=None, n_down=None, n_measured=None,
                timepoint_calls_log2fc="", verdict=r.verdict))
        for u in units:
            c = cells[(cells.locus_tag == t) & (cells.unit_id == u)]
            _, detail = gene_unit_detail(t, u)
            links.append(dict(
                finding_id=r.finding_id, statement_doi=r.statement_doi, statement_text=r.statement_text,
                locus_tag=t, organism=org, gene_name=hli_info.loc[t, "gene_name"],
                group_id=hli_info.loc[t, "group_id"],
                breadth={"shared": "conserved", "pro_only": "Pro-specific"}.get(hli_info.loc[t, "breadth"], hli_info.loc[t, "breadth"]),
                core_or_accessory=hli_info.loc[t, "core_or_accessory"], unit_id=u,
                unit_class=c["class"].iloc[0] if len(c) else "", cell=c.cell.iloc[0] if len(c) else "no unit cell",
                n_up=c.n_up.iloc[0] if len(c) else None, n_down=c.n_down.iloc[0] if len(c) else None,
                n_measured=c.n_measured.iloc[0] if len(c) else None,
                timepoint_calls_log2fc=detail, verdict=r.verdict))
L = pd.DataFrame(links)
L.to_csv(OUT / "literature_links.csv", index=False, encoding="utf-8")
pd.DataFrame(kg_calls).to_csv(OUT / "literature_kg_calls.csv", index=False, encoding="utf-8")

print(pd.DataFrame(kg_calls).to_string(index=False))
print("literature_comparison rows:", len(out), "| literature_links rows:", len(L))
print(out.groupby(["finding_id", "verdict"]).size().unstack(fill_value=0).to_string())
unassigned = [k for k in statements if k not in used and statements[k]["field"] != "discusses.evidence"]
print("publication-text statements not assigned to a finding:")
for k in unassigned:
    print("  ", k[0], "|", k[1][:160])
