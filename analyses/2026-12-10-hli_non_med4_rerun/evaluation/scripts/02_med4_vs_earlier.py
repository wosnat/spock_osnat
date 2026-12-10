"""Task B: the earlier MED4 analysis (analyses/2026-11-16-hli_light_stress) set beside the non-MED4 results here.

B1  evaluation/data/med4_claims.csv  — each hli conclusion of the earlier analysis, quoted verbatim (the script
    asserts each quote is present in its source file), with the matching non-MED4 evidence from this analysis,
    whether that evidence is independent of the MED4 data, and our MED4 reference call for context. No verdicts.
B2  evaluation/data/med4_split_comparison.csv — the earlier responder / quiet label per MED4 locus tag beside our
    conserved / Prochlorococcus-specific, Pro core / accessory, copies, MED4 gene score and category;
    evaluation/data/med4_split_crosstab.csv — the cross-tabs in long form.
No KG calls: files only.
Run from repo root:
  uv run python -X utf8 analyses/2026-12-10-hli_non_med4_rerun/evaluation/scripts/02_med4_vs_earlier.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path("analyses/2026-12-10-hli_non_med4_rerun")
EARLY = Path("analyses/2026-12-10-hli_light_stress_rerun")
ANA = ROOT / "analysis" / "data"
MET = ROOT / "methods" / "data"
OUT = ROOT / "evaluation" / "data"
OUT.mkdir(parents=True, exist_ok=True)

early_paper = (EARLY / "paper.md").read_text(encoding="utf-8")
early_nb = (EARLY / "evaluation" / "notebook.md").read_text(encoding="utf-8")
# quotes from this analysis's paper are checked against the approved analysis-milestone version (commit b0c8bca),
# since paper.md is being rewritten during evaluation
import subprocess  # noqa: E402
APPROVED = "b0c8bca"
our_paper = subprocess.run(["git", "show", f"{APPROVED}:analyses/2026-12-04-hli_non_med4/paper.md"], capture_output=True,
                           text=True, encoding="utf-8", check=True).stdout
SRC = {"paper.md": early_paper, "evaluation/notebook.md": early_nb}

uc = pd.read_csv(ANA / "hli_unit_calls.csv", encoding="utf-8")
uc = uc[uc.set_name == "hli"]
ogs = pd.read_csv(ANA / "og_stress_summary.csv", encoding="utf-8")
bss = pd.read_csv(ANA / "breadth_stress_summary.csv", encoding="utf-8")
base = pd.read_csv(ANA / "og_stress_baseline.csv", encoding="utf-8")
rib = pd.read_csv(ANA / "hli_up_with_ribosomal.csv", encoding="utf-8")
tps = pd.read_csv(ANA / "hli_timepoints.csv", encoding="utf-8")
gcalls = pd.read_csv(ANA / "gene_calls.csv", encoding="utf-8")
hli = pd.read_csv(MET / "hli_set.csv", encoding="utf-8")
exps = pd.read_csv(MET / "experiments.csv", encoding="utf-8")


def u(unit):
    r = uc[uc.unit_id == unit].iloc[0]
    q = lambda x: "n.t." if pd.isna(x) else f"{x:.2g}"
    return (f"{unit} [{r['class']}]: {r.unit_call} (q_up {q(r.bh_q_up)}, up at {r.up_at_k_of_n} tps; "
            f"q_down {q(r.bh_q_down)}, down at {r.down_at_k_of_n} tps)")


def per_tp(unit, direction="up"):
    """k of n hli genes called up/down per kept time point (gene-level calls)."""
    g = gcalls[(gcalls.unit_id == unit) & gcalls.kept_gene_level & gcalls.unit_in_use]
    parts = []
    for (e, t), gt in g.groupby(["experiment_id", "timepoint"], sort=False):
        n_meas = gt.loc[gt.call != "not_measured", "locus_tag"].nunique()
        parts.append(f"{t}: {int((gt.call == direction).sum())} of {n_meas} measured")
    return "; ".join(parts)


def share(scope, block, strain, breadth, subset, side):
    r = bss[(bss.scope == scope) & (bss.block == block) & (bss.strain == strain) & (bss.breadth == breadth)
            & (bss.subset == subset) & (bss.side == side)].iloc[0]
    up = r.n_up + r.n_mixed
    dn = r.n_down + r.n_mixed
    return f"up {up}/{r.n_cells} ({up / r.n_cells:.0%}), down {dn}/{r.n_cells} ({dn / r.n_cells:.0%})"


def og_row(group, column, panel="a"):
    r = ogs[(ogs.panel == panel) & (ogs.block == "target") & (ogs.group == group) & (ogs.column == column)]
    if not len(r):
        return f"{group} {column}: no cells"
    r = r.iloc[0]
    return f"{group} {column}: up {r.n_up}, down {r.n_down}, mixed {r.n_mixed} of {r.n_cells} ({r.strains})"


def rib_row(unit):
    r = rib[rib.unit_id == unit].iloc[0]
    return f"{unit}: ribosomal {r.ribosomal_unit_call} (q_down {r.ribosomal_q_down:.2g})" if pd.notna(r.ribosomal_q_down) \
        else f"{unit}: ribosomal {r.ribosomal_unit_call}"


def wd_copy_evidence():
    """Copy-number evidence without NATL2A darkness, from evaluation/data/wd_per_strain.csv (rose = up or mixed)."""
    w = pd.read_csv(OUT / "wd_per_strain.csv", encoding="utf-8")
    w = w[w.split == "copy"]
    order = ["Pro-specific, single-copy", "Pro-specific, multi-copy", "conserved"]
    pooled = w.groupby("cls")[["rose", "n"]].sum()
    parts = [f"{c.replace('Pro-specific, ', '')} {pooled.loc[c, 'rose'] / pooled.loc[c, 'n']:.0%} of {pooled.loc[c, 'n']}"
             for c in order]
    per = []
    for st, g in w.groupby("strain"):
        g = g.set_index("cls")
        per.append(st + ": " + ", ".join(f"{c.replace('Pro-specific, ', '')} {g.loc[c, 'rose']}/{g.loc[c, 'n']}"
                                          for c in order if c in g.index))
    return ("Rises under stress without NATL2A darkness (exploratory), pooled: " + ", ".join(parts)
            + ". Per strain: " + "; ".join(per) + ". Copy number and breadth remain confounded on the conserved side "
            "(all conserved genes are single-copy).")


def check_our(s):
    assert s in our_paper, s
    return f'paper.md (approved, {APPROVED}): "{s}"'


base_stress = base[(base.scope == "pooled") & (base.side == "stress")].iloc[0]

# E02 axenic reading (sensitivity check e) and E06 kinds / units / Fisher p (with darkness), from the data files
# (KG alpha.10 rerun: these replaced hard-coded text)
sens = pd.read_csv(ANA / "sensitivity_checks.csv", encoding="utf-8")
_ax = sens[(sens.unit_id == "NATL2A_darkness") & sens.check.str.startswith("e:")].set_index("direction")
assert bool(_ax.loc["up", "check_called"]) and not bool(_ax.loc["down", "check_called"])  # "up ..., no fall"
AXENIC_Q_UP = float(_ax.loc["up", "check_q"])
KIND_WORD = {"salt": "salt", "darkness": "extended darkness", "nitrogen": "nitrogen deprivation", "plastic": "plastic leachate",
             "iron": "iron", "phosphorus": "phosphate", "DNA_damage": "DNA damage"}
UNIT_WORD = {"NATL1A_salt": "low salinity"}  # wording kept from the approved text
kc = pd.read_csv(ANA / "hli_kind_calls.csv", encoding="utf-8")
kc = kc[kc.family == "target"]
st_ = uc[(uc.family == "target") & (uc["class"] == "stress")]
_up_kinds = [k for k in KIND_WORD if k in set(kc[kc.up].stress_kind)]
_up_txt = ", ".join(f"{KIND_WORD[k]} ({', '.join(sorted(st_[(st_.stress_kind == k) & st_.called_up].unit_id.str.split('_').str[0]))})"
                    for k in _up_kinds)
_NOT_ORDER = ["iron", "phosphorus", "salt", "DNA_damage"]  # approved order, then any other kind
_not = st_[st_.testable_up & ~st_.called_up].copy()
_not = _not.assign(_o=_not.stress_kind.map(lambda k: _NOT_ORDER.index(k) if k in _NOT_ORDER else 99)).sort_values(["_o", "unit_id"])
_not_txt = [f"{UNIT_WORD.get(r.unit_id, KIND_WORD[r.stress_kind])} ({r.unit_id.split('_')[0]})" for r in _not.itertuples()]
_untest = sorted(kc[~kc.testable_up].stress_kind)
E06_KINDS = (f"hli up under {len(_up_kinds)} of {kc[kc.testable_up].stress_kind.nunique()} "
             f"testable kinds of stress: {_up_txt}; not " + ", ".join(_not_txt[:-1]) + f" or {_not_txt[-1]}"
             + (f"; not testable: {', '.join(KIND_WORD[k] for k in _untest)}. " if _untest else ". "))
fis = pd.read_csv(OUT / "wd_fisher.csv", encoding="utf-8").set_index("variant").loc["original (check)"]
assert (fis.stress_up, fis.stress_up + fis.stress_not_up) == (int(st_.called_up.sum()), int(st_.testable_up.sum()))
_ns = uc[(uc.family == "target") & (uc["class"] == "not_stress") & uc.testable_up]
assert (fis.not_stress_up, fis.not_stress_up + fis.not_stress_not_up) == (int(_ns.called_up.sum()), len(_ns))
assert sorted(fis.kinds_up.split(";")) == sorted(_up_kinds)
E06_UNITS = (f"Up in {fis.stress_up} of {fis.stress_up + fis.stress_not_up} stress units vs {fis.not_stress_up} of "
             f"{fis.not_stress_up + fis.not_stress_not_up} not-stress units, one-sided Fisher p = {fis.p_one_sided:.2f} "
             "(reading: broad response, stress selectivity not shown). ")
print("E02 axenic q:", f"{AXENIC_Q_UP:.2g}")
print("E06:", E06_KINDS + E06_UNITS)

# ---------------------------------------------------------------- claims
# (claim id, source file, section, verbatim quote, label there, kind, evidence, evidence source,
#  independence, our MED4 reference)
C = []


def add(cid, src, section, quote, label, kind, evidence, ev_source, indep, med4=""):
    assert quote in SRC[src], f"quote not found in {src}: {quote[:60]}"
    C.append(dict(claim_id=cid, claim_verbatim=quote, earlier_file=f"{EARLY.as_posix()}/{src}", earlier_section=section,
                  earlier_label=label, claim_kind=kind, evidence_non_med4=evidence, evidence_source=ev_source,
                  evidence_independence=indep, our_med4_reference=med4))


ANALYSIS_LABEL = "exploratory (the whole earlier analysis is exploratory: Question section)"

add("E01", "paper.md", "Question",
    "The analysis is restricted to MED4 and is exploratory: it reuses published transcriptome experiments, several of which were inspected while the analysis was planned.",
    "applies to all claims", "other",
    "This analysis was framed as a test (prediction, controls and rule fixed before any hli result in the non-MED4 strains was seen). "
    + check_our("The question was framed as a test: the prediction, controls and decision rule were fixed before any *hli* result in these strains was examined."),
    "paper.md (Question)", "n/a (design statement)")

add("E02", "paper.md", "Results: The hli genes are the light-onset responders",
    "In all three light-onset comparisons that could be tested, *hli* genes were strongly over-represented among the induced genes",
    ANALYSIS_LABEL + "; light-onset results seen during planning (Discussion)", "light specificity",
    "No light-onset experiment outside MED4 in the KG (decisions_log step 1). Nearest: NATL2A extended darkness, "
    + u("NATL2A_darkness") + "; hli up per tp " + per_tp("NATL2A_darkness") + "; down per tp " + per_tp("NATL2A_darkness", "down")
    + f". Axenic culture (sensitivity): up (q {AXENIC_Q_UP:.2g}), no fall.",
    "analysis/data/hli_unit_calls.csv; gene_calls.csv; sensitivity_checks.csv (check e)",
    "independent: different strain (NATL2A) and study (Biller et al. 2018); different design (extended darkness, not light onset)",
    "MED4 light onset (control): up in blue, white 13, white 55 (3 of 3 testable; red not testable) — methods/data/control_med4_light_onset.csv")

add("E03", "paper.md", "Results: The hli genes are the light-onset responders",
    "None of the ten reference sets was induced at light onset.",
    ANALYSIS_LABEL, "light specificity", "no matching evidence (no non-MED4 light-onset experiment)", "", "n/a")

# E04 (DCMU lowers three hli) dropped on the KG alpha.10 rerun: the MED4 rerun paper no longer makes this claim
# (it says DCMU changed no hli gene).

add("E05", "paper.md", "Results: The hli genes are the light-onset responders",
    "Constant darkness compared with constant light, with or without phage, produced no set-level *hli* change.",
    ANALYSIS_LABEL, "light specificity",
    "NATL2A extended darkness vs diel control: " + u("NATL2A_darkness") + ". Controls sampled in their light period "
    "on a 13:11 cycle, hli rhythmic (Biller 2018, from the paper).",
    "analysis/data/hli_unit_calls.csv; Biller et al. 2018 (paper text, via the coordinator)",
    "independent: different strain and study; different design (extended darkness vs diel cycle, not constant dark vs constant light)",
    u("MED4_constant_dark") + "; " + u("MED4_extended_darkness") + "; " + u("MED4_extended_light"))

add("E06", "paper.md", "Results: The same genes respond to several stresses applied in the light",
    "*hli* genes were over-represented among induced genes in four of the five stresses",
    ANALYSIS_LABEL, "breadth of conditions",
    E06_KINDS + E06_UNITS
    + check_our("By the rule set in advance, the answer is a broad response whose specificity to stress could not be shown."),
    "analysis/data/hli_kind_calls.csv; hli_unit_calls.csv; prediction1_reading.json; paper.md",
    "independent: different strains (AS9601, MIT9312, MIT9313, NATL1A, NATL2A); 4 of 6 stress kinds from studies not in the MED4 set "
    "(Al-Hosani 2015, Biller 2018, Tetu 2019); nitrogen, iron, phosphate and low salinity from the same studies as MED4 data (Tolonen 2006, Thompson 2011, Martiny 2006, He 2022) in another strain",
    "MED4 reference: up in 5 of 8 testable stress units (CO2 limitation, iron, nitrogen x3) and in 2 of 2 not-stress units — analysis/data/hli_strain_summary.csv")

add("E07", "paper.md", "Results: The same genes respond to several stresses applied in the light",
    "There was no response to low salinity or phage lysate in the light, nor to phage lysate in the dark.",
    ANALYSIS_LABEL, "breadth of conditions",
    "Low salinity: " + u("NATL1A_salt") + "; NATL1A 40 of 41 hli genes unchanged. High salt: " + u("AS9601_salt")
    + "; 11 of 21 hli genes up. Phage lysate: no matching evidence (phage experiments dropped, decision 4.4).",
    "analysis/data/hli_unit_calls.csv; paper.md (Supplementary Text, Genes in each strain)",
    "NATL1A: same study as MED4 low salinity (He et al. 2022), different strain. AS9601: different strain and study (Al-Hosani et al. 2015), opposite salinity change",
    u("MED4_salt"))

add("E08", "paper.md", "Results: The same genes respond to several stresses applied in the light",
    "**Iron starvation:** p 6 × 10⁻⁵;",
    ANALYSIS_LABEL, "condition (iron)",
    u("MIT9313_iron") + "; hli up per tp " + per_tp("MIT9313_iron") + ". Marker genes passed (2 of 2). Approximate test (genome background); no valid array universe in the KG.",
    "analysis/data/hli_unit_calls.csv; gene_calls.csv; sensitivity_checks.csv; methods/data/marker_checks.csv",
    "partly independent: different strain (MIT9313), same study (Thompson et al. 2011) and platform",
    u("MED4_iron"))

add("E09", "paper.md", "Results: The same genes respond to several stresses applied in the light",
    "**Nitrogen limitation:** three experiments (p 3 × 10⁻¹² to 9 × 10⁻³);",
    ANALYSIS_LABEL, "condition (nitrogen)",
    u("MIT9313_nitrogen") + "; hli up per tp " + per_tp("MIT9313_nitrogen") + ". Marker genes 4 of 7 up.",
    "analysis/data/hli_unit_calls.csv; gene_calls.csv; paper.md (Supplementary Text)",
    "partly independent: different strain (MIT9313), same study (Tolonen et al. 2006) and platform as one of the three MED4 experiments",
    u("MED4_nitrogen") + "; " + u("MED4_lowN_axenic") + "; " + u("MED4_lowN_coculture"))

add("E10", "paper.md", "Results: The same genes respond to several stresses applied in the light",
    "**CO2 limitation:** both testable experiments (corrected p 2 × 10⁻¹⁰ and 4 × 10⁻¹⁰);",
    ANALYSIS_LABEL, "condition (CO2)",
    "no matching evidence for CO2 limitation. Nearest: elevated CO2 (800 ppm), class 'unclear': " + u("MIT9312_elevated_CO2"),
    "analysis/data/hli_unit_calls.csv",
    "independent: different strain and studies (Hennon 2018; Barreto Filho 2022); opposite CO2 change",
    u("MED4_CO2_limitation"))

add("E11", "paper.md", "Results: The same genes respond to several stresses applied in the light",
    "**Phage infection:** on the microarray (p 6 × 10⁻¹²).",
    ANALYSIS_LABEL, "condition (phage)",
    "no matching evidence (phage experiments dropped in all strains, decision 4.4)", "decisions_log.md 4.4, 5.17", "n/a",
    "MED4 phage experiments dropped here (decision 5.17)")

add("E12", "paper.md", "Results: The same genes respond to several stresses applied in the light",
    "*hli* genes went down when iron was added back to starved cells (p 9 × 10⁻⁶)",
    ANALYSIS_LABEL, "condition (relief)",
    u("MIT9313_iron_readded") + " (approximate test; class 'unclear', outside the test)",
    "analysis/data/hli_unit_calls.csv; paper.md (Supplementary Text)",
    "partly independent: different strain (MIT9313), same study (Thompson et al. 2011)",
    u("MED4_iron_readded"))

add("E13", "paper.md", "Results: The same genes respond to several stresses applied in the light",
    "They were also induced when urea or cyanate replaced ammonium as the nitrogen source (p 6 × 10⁻¹¹ and 8 × 10⁻¹³).",
    ANALYSIS_LABEL, "breadth of conditions (not-stress)",
    u("MIT9313_N_source") + "; the rise came from urea (nitrite dataset not testable). Without it the stress vs not-stress Fisher test "
    "would give p = 0.028 (computed after the result). " + check_our("Had *hli* not risen with urea, the stress comparison would have given p = 0.028"),
    "analysis/data/hli_unit_calls.csv; paper.md",
    "partly independent: different strain (MIT9313), same study (Tolonen et al. 2006)",
    u("MED4_N_source"))

add("E14", "paper.md", "Results: Which genes carry the response: responders and quiet genes",
    "Two of them, C3 and C4 (15 genes), go up together at light onset and under stress; we call them the *responders*. The other two, C1 and C2 (8 genes), change much less often; we call them the *quiet genes*",
    "exploratory, added after the set-level results had been seen (Results)", "which genes respond",
    "Under stress, non-MED4 strains: Pro-specific " + share("pooled", "target", "all", "pro_only", "all", "stress")
    + "; conserved " + share("pooled", "target", "all", "shared", "all", "stress")
    + f"; all other genes up {base_stress.share_up:.1%} (n = {base_stress.n_cells} cells). Pro core " + share("pooled", "target", "all", "pro_only", "core", "stress")
    + "; Pro accessory " + share("pooled", "target", "all", "pro_only", "accessory", "stress")
    + ". 19 of 22 hli groups rose more often than genes in general, incl. 3 of 4 conserved groups. Per-strain score difference "
    "(Pro-specific minus conserved) 0.31 averaged over 5 strains (genome reference -0.014); AS9601 0.65, MIT9312 0.60, MIT9313 0.15, NATL2A 0.12, NATL1A 0.03. "
    "Shares count a mixed (up and down) cell as both up and down. Descriptive, no p-values.",
    "analysis/data/breadth_stress_summary.csv; og_stress_baseline.csv; og_stress_summary.csv; breadth_difference.csv; paper.md",
    "independent: different strains; studies partly shared with MED4 (Tolonen 2006, Thompson 2011, Martiny 2006, He 2022) and partly not",
    "MED4 reference under stress: Pro-specific " + share("pooled", "MED4", "all", "pro_only", "all", "stress")
    + "; conserved " + share("pooled", "MED4", "all", "shared", "all", "stress") + " (breadth_stress_summary.csv)")

add("E15", "paper.md", "Results: Which genes carry the response (genomic feature)",
    "Fourteen of the 15 responders are multi-copy in MED4; none of the quiet genes is.",
    "exploratory, added after the set-level results had been seen", "which genes respond (copy number)",
    wd_copy_evidence(),
    "evaluation/data/wd_per_strain.csv (08_per_strain_without_darkness.py)",
    "independent: different strains; studies partly shared with MED4",
    "MED4 reference under stress: single-copy up 13/43 (30%), multi-copy 42/101 (42%) (explore_c4_copy_number.csv)")

add("E16", "paper.md", "Results: Which genes carry the response (genomic feature)",
    "All responders belong to ortholog groups found only in *Prochlorococcus*, while the quiet genes include the four whose groups extend to *Synechococcus* and *Cyanobium*.",
    "exploratory, added after the set-level results had been seen", "which genes respond (ortholog breadth)",
    "Conserved groups in non-MED4 strains under stress: " + "; ".join(
        og_row(g, "stress (all kinds)", "b") for g in ["cyanorak:CK_00000050", "cyanorak:CK_00001058", "cyanorak:CK_00001313", "cyanorak:CK_00001414"])
    + ". Pro-specific vs conserved as in E14.",
    "analysis/data/og_stress_summary.csv (panel b)",
    "independent: different strains; studies partly shared with MED4",
    "see med4_split_comparison.csv")

add("E17", "paper.md", "Discussion: Two kinds of hli genes",
    "The four genes shared with *Synechococcus* and *Cyanobium* were rarely induced, but they carry the most down-calls: PMM1482, for example, went down under low CO2, early in nitrogen deprivation and when darkness was extended.",
    "exploratory (Discussion: 'These readings are exploratory')", "which genes respond (conserved genes, direction)",
    "Conserved hli genes, non-MED4 stress cells: " + share("pooled", "target", "all", "shared", "all", "stress")
    + "; Pro-specific " + share("pooled", "target", "all", "pro_only", "all", "stress")
    + ". PMM1482's group: " + og_row("cyanorak:CK_00001058", "darkness") + "; " + og_row("cyanorak:CK_00001058", "nitrogen")
    + "; " + og_row("cyanorak:CK_00001058", "stress (all kinds)", "b"),
    "analysis/data/breadth_stress_summary.csv; og_stress_summary.csv",
    "independent: different strains (NATL2A darkness: different study; MIT9313 nitrogen: same study as MED4 nitrogen, Tolonen 2006)",
    "PMM1482 category 'down only' (gene_categories.csv)")

add("E18", "paper.md", "Discussion: Two kinds of hli genes",
    "Moreover, PMM1390, constitutive under the light shifts, was strongly induced by nitrogen deprivation in another study (Tolonen et al. 2006); it is one of the two genes at the boundary of the groups.",
    "exploratory", "which genes respond (boundary gene)",
    "PMM1390's group CK_00003573 (Pro core) in non-MED4 strains: " + "; ".join(
        og_row("cyanorak:CK_00003573", c) for c in ["nitrogen", "iron", "darkness", "plastic", "salt", "not_stress"]),
    "analysis/data/og_stress_summary.csv (panel a)",
    "partly independent: MIT9313 ortholog PMT0992 in the same study (Tolonen 2006); other strains from other studies",
    "PMM1390 category up; score 0.33")

add("E19", "paper.md", "Discussion: Two kinds of hli genes",
    "Two quiet genes, PMM0064 and PMM0093, rose when either the light or the dark period was extended, which suggests a different, schedule-linked control.",
    "exploratory", "which genes respond (schedule)",
    "Their groups in NATL2A extended darkness: " + og_row("cyanorak:CK_00001313", "darkness") + "; " + og_row("cyanorak:CK_00000050", "darkness")
    + ". No extended-light experiment outside MED4.",
    "analysis/data/og_stress_summary.csv",
    "independent: different strain and study (Biller 2018); different design (extended darkness of 1-13 h vs MED4 schedule extension)",
    "PMM0064, PMM0093 up in MED4_extended_darkness and MED4_extended_light (gene_categories.csv)")

add("E20", "paper.md", "Results: The timing of the response depends on the stress",
    "**Nitrogen deprivation:** no *hli* gene was induced in the first three hours. The response rose to 10 of 17 measured genes by 48 h, after ribosomal-protein genes had already fallen.",
    "exploratory (Results)", "timing",
    "MIT9313 nitrogen deprivation, hli up per tp: " + per_tp("MIT9313_nitrogen")
    + " (3 h not kept at gene level; at 3 h 0 of 9 hli up, hli_timepoints.csv). " + rib_row("MIT9313_nitrogen"),
    "analysis/data/gene_calls.csv; hli_timepoints.csv; hli_up_with_ribosomal.csv",
    "partly independent: different strain, same study (Tolonen 2006) and design", per_tp("MED4_nitrogen"))

add("E21", "paper.md", "Results: The timing of the response depends on the stress",
    "**Iron starvation:** none of 19 measured genes was up at 12 h, and 6 of 19 at 48 h.",
    "exploratory (Results)", "timing",
    "MIT9313 iron starvation, hli up per tp (from hli_timepoints): " + "; ".join(
        f"{r.timepoint}: {int(r.k_hli_changed)} of {int(r.n_hli_in_background)}"
        for r in tps[(tps.unit_id == "MIT9313_iron") & (tps.direction == "up")].itertuples()),
    "analysis/data/hli_timepoints.csv",
    "partly independent: different strain, same study (Thompson 2011)", per_tp("MED4_iron"))

add("E22", "paper.md", "Results: The timing of the response depends on the stress",
    "It is brief when the stress is acute and builds slowly when nutrients run out.",
    "exploratory (Results)", "timing",
    "NATL2A darkness: up " + per_tp("NATL2A_darkness") + " / down " + per_tp("NATL2A_darkness", "down")
    + ". MIT9313 nitrogen: " + per_tp("MIT9313_nitrogen") + ". Plastic leachate (90-120 min, single tps): MIT9312 "
    + per_tp("MIT9312_plastic") + "; NATL2A " + per_tp("NATL2A_plastic") + ". AS9601 salt (acclimated, one tp): " + per_tp("AS9601_salt"),
    "analysis/data/gene_calls.csv",
    "independent for darkness, plastic and salt (different strains and studies); MIT9313 nitrogen same study as MED4 nitrogen", "")

add("E23", "paper.md", "Discussion: Is the response a general stress response unrelated to light?",
    "the rise under nitrogen deprivation after ribosomal-protein genes had fallen fits any programme that starts when growth stops;",
    "[interpretation] in the earlier paper", "growth link",
    "Ribosomal-protein genes beside each hli rise: " + "; ".join(rib_row(x) for x in
        ["MIT9313_nitrogen", "NATL2A_darkness", "AS9601_salt", "MIT9312_plastic", "NATL2A_plastic", "MIT9313_N_source"])
    + ". Ribosomal-protein genes rose in no stress experiment.",
    "analysis/data/hli_up_with_ribosomal.csv; paper.md",
    "independent for darkness, salt, plastic (different strains and studies); MIT9313 nitrogen same study as MED4 nitrogen",
    "; ".join(rib_row(x) for x in ["MED4_nitrogen", "MED4_iron", "MED4_CO2_limitation"]))

add("E24", "paper.md", "Results: Background light level",
    "We therefore do not read background light level as a driver of the *hli* response (Fig. 5).",
    "exploratory (Results)", "light specificity", "no matching evidence (not examined here)", "", "n/a")

add("E25", "paper.md", "Discussion: Do hli genes respond to light?",
    "So *hli* genes clearly respond to a shift into light. Whether their expression also depends on the steady light level remains open.",
    "light onset seen during planning; analysis exploratory", "light specificity",
    "No non-MED4 light-onset or steady light-level experiment. NATL2A extended darkness: " + u("NATL2A_darkness"),
    "analysis/data/hli_unit_calls.csv", "independent: different strain and study; different design", "")

add("E26", "paper.md", "Discussion: Is the response a general stress response unrelated to light?",
    "So the response is broad, but these data cannot show that it is unrelated to light. Every stress that induced the responders was applied in the light.",
    "exploratory", "breadth of conditions / light specificity",
    "Breadth: 4 of 6 kinds of stress raised hli (see E06). A stress applied in darkness: NATL2A extended darkness raised hli at 1 h and 13 h "
    "(up " + per_tp("NATL2A_darkness") + ") and lowered it at 5 h; controls sampled in their light period on a 13:11 cycle, hli rhythmic "
    "(Biller 2018, from the paper). Axenic culture: up, no fall.",
    "analysis/data/hli_unit_calls.csv; gene_calls.csv; Biller et al. 2018 (paper text, via the coordinator)",
    "independent: different strain (NATL2A) and study (Biller 2018)", u("MED4_extended_darkness") + "; " + u("MED4_constant_dark"))

add("E27", "paper.md", "Discussion: Is the response a general stress response unrelated to light?",
    "**The stress line is blurred.** Urea and cyanate, which we classed as non-stress, induced the responders about as strongly as the stresses did (13 of 20 calls).",
    "exploratory", "breadth of conditions (not-stress)",
    u("MIT9313_N_source") + ". The only not-stress unit with hli up (1 of 6). Pro-specific hli genes in not-stress units: "
    + share("pooled", "target", "all", "pro_only", "all", "not stress") + "; conserved " + share("pooled", "target", "all", "shared", "all", "not stress")
    + ". Within MIT9313: Pro-specific up 6 of 15 stress vs 6 of 20 not-stress cells; conserved 2 of 12 vs 1 of 16 (paper.md).",
    "analysis/data/hli_unit_calls.csv; breadth_stress_summary.csv; paper.md",
    "partly independent: different strain, same study (Tolonen 2006)", u("MED4_N_source"))

add("E28", "paper.md", "Discussion: Is the response a general stress response unrelated to light?",
    "**The CO2 contrasts are not simple induction.**",
    "exploratory", "other (design)", "no matching evidence (no non-MED4 CO2-limitation experiment)", "", "n/a")

add("E29", "paper.md", "Discussion: Two kinds of hli genes",
    "The multi-copy *hli* genes, which are clustered in the genome and restricted to *Prochlorococcus*, carry the light and stress response.",
    "exploratory", "which genes respond",
    "See E14, E16. Conserved genes are not silent: 3 of 4 conserved groups rose under stress more often than genes in general; "
    + check_our("so conserved genes are not silent; they respond less often."),
    "analysis/data/og_stress_summary.csv; paper.md",
    "independent: different strains; studies partly shared", "")

add("E30", "evaluation/notebook.md", "Log: source comparison",
    "Independent support for the quiet group: Steglich's 'constitutively expressed' hli genes map in the KG to PMM0064, PMM0093, PMM0471 and PMM1390, all quiet.",
    "evaluation notebook (main-thread reading); the paper later states it is not independent support", "which genes respond",
    "No KG statement about constitutive hli genes in the non-MED4 strains (evaluation/data/literature_comparison.csv, finding 10). "
    "The Steglich statement links 5 MED4 genes in this KG build (adds PMM1317).",
    "evaluation/data/literature_comparison.csv", "n/a", "")

add("E31", "evaluation/notebook.md", "Log: Discussion written",
    "Q2 (broad, but every inducing stress was in the light; the only dark stress (phage lysate) lacks the 0.5 h point, so no test",
    "evaluation notebook", "breadth of conditions / light specificity", "see E06 and E26", "", "", "")

claims = pd.DataFrame(C)
claims.to_csv(OUT / "med4_claims.csv", index=False, encoding="utf-8")
print("med4_claims rows:", len(claims))
print(claims.claim_kind.value_counts().to_string())
nm = claims.evidence_non_med4.str.startswith("no matching evidence")
print("claims with no matching evidence:", int(nm.sum()))

# follow-up line in the earlier paper
fu = [ln for ln in early_paper.splitlines() if "split holds in other" in ln]
print("earlier follow-up line:", fu)

# ---------------------------------------------------------------- B2: the split
grp = pd.read_csv(EARLY / "analysis" / "data" / "paper_table1_gene_groups.csv", encoding="utf-8")
lab = {t: r.group for r in grp.itertuples() for t in r.genes.split()}
clu = pd.read_csv(EARLY / "analysis" / "data" / "explore_D_gene_clusters.csv", encoding="utf-8")
clu_lab = {r.locus_tag: ("responders" if r.cluster in (3, 4) else "quiet") for r in clu.itertuples()}
assert lab == clu_lab, "paper_table1_gene_groups and explore_D_gene_clusters disagree"
med4 = hli[hli.organism == "Prochlorococcus MED4"].copy()
assert set(med4.locus_tag) == set(lab), (set(med4.locus_tag) ^ set(lab))
sc = pd.read_csv(ANA / "gene_scores.csv", encoding="utf-8")
ca = pd.read_csv(ANA / "gene_categories.csv", encoding="utf-8")
m = med4[["locus_tag", "gene_name", "group_id", "breadth", "core_or_accessory", "copies_in_strain", "block_id", "block_size"]].merge(
    sc[["locus_tag", "score", "down_share", "n_stress_units_used"]], on="locus_tag", how="left").merge(
    ca[["locus_tag", "category", "up_kinds", "several_vs_one_stress", "stress_only_vs_also_not_stress"]], on="locus_tag", how="left")
m.insert(1, "earlier_group", m.locus_tag.map(lab))
m.insert(2, "earlier_cluster", m.locus_tag.map(dict(zip(clu.locus_tag, clu.cluster))))
m["breadth_label"] = m.breadth.map({"shared": "conserved", "pro_only": "Pro-specific"})
m["pro_core_accessory"] = m.core_or_accessory.fillna("conserved (n/a)")
m["copy_class"] = m.copies_in_strain.map(lambda c: "single-copy" if c == 1 else "multi-copy")
m = m.sort_values(["earlier_group", "breadth", "locus_tag"])
m.to_csv(OUT / "med4_split_comparison.csv", index=False, encoding="utf-8")

xt = []
for col in ["breadth_label", "pro_core_accessory", "copy_class", "category"]:
    t = pd.crosstab(m.earlier_group, m[col])
    print("\n", t.to_string())
    for g, row in t.iterrows():
        for k, v in row.items():
            xt.append(dict(table=col, earlier_group=g, our_label=k, n_genes=int(v)))
sstat = m.groupby("earlier_group").score.agg(["count", "median", "mean", "min", "max"]).round(3)
print("\n", sstat.to_string())
for g, r in sstat.iterrows():
    for k in ["count", "median", "mean", "min", "max"]:
        xt.append(dict(table="MED4 gene score", earlier_group=g, our_label=k, n_genes=r[k]))
pd.DataFrame(xt).to_csv(OUT / "med4_split_crosstab.csv", index=False, encoding="utf-8")
cons = m[m.breadth == "shared"]
print("\nconserved MED4 genes:", list(cons.locus_tag), "earlier groups:", list(cons.earlier_group),
      "all quiet:", bool((cons.earlier_group == "quiet").all()))
