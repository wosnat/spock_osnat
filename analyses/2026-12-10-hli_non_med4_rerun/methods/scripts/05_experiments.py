"""Methods phase A, deliverable 4: the frozen experiment table, and the shared-control evidence.

Experiment metadata only (list_experiments verbose, de_enrichment_inputs time-point labels and
table scopes). No gene-level calls are read here.

Every transcriptome experiment of the target strains, MED4 and the Synechococcus strains is listed
with the class the proposal gives it (stress / not_stress / unclear / control / dropped /
sensitivity_only), its stress kind, unit, table scope, background rule, kept and dropped time
points, and marker set. The mapping below is written from proposal.md (design table, "MED4 as a
reference", Controls) and decisions 4.2-4.5, 5.17-5.22, 5.28-5.29, 5.40, 5.50.

Units: experiments that share one control are one unit (plastic HDPE+PVC per strain, MIT0604 UV +
mitomycin C). MIT9313 nitrite+urea, MED4 urea+cyanate and WH8102 phoB+phoR, whose shared control the
KG does not confirm, stay one unit each to avoid double counting (researcher decision 2026-12-06;
evidence in qc_shared_controls.csv). The two MIT9313 coculture arms are separate units. NATL2A
axenic darkness has no unit (sensitivity only).

Outputs (methods/data/):
  experiments.csv          one row per experiment
  qc_shared_controls.csv   evidence for every pair the unit rule depends on
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/methods/scripts/05_experiments.py
"""
from pathlib import Path

import pandas as pd
from multiomics_explorer import GraphConnection, de_enrichment_inputs, list_publications

OUT = Path("analyses/2026-12-10-hli_non_med4_rerun/methods/data")
raw = pd.read_csv(OUT / "qc_experiments_raw.csv", encoding="utf-8")
ex = raw.drop_duplicates("experiment_id").set_index("experiment_id")

NM = "no marker check"
NA_ = "not applicable"
MED4_NM = "not specified in proposal (MED4 reference)"
# experiment_id: (class, stress_kind, unit_id, role, drop_timepoints, marker_set, note)
F = {
    # ---------------- target strains
    "10.1016/j.micres.2015.04.006_salt_saltacclimated_5_salt_as9601_rnaseq": ("stress", "salt", "AS9601_salt", "target", [], NM, ""),
    "10.1016/j.cell.2022.12.006_uv_dna_damage_mit0604": ("stress", "DNA_damage", "MIT0604_DNA_damage", "target", [], "DNA_repair", "UV is also light"),
    "10.1016/j.cell.2022.12.006_mmc_dna_damage_mit0604": ("stress", "DNA_damage", "MIT0604_DNA_damage", "target", [], "DNA_repair", ""),
    "10.1016/j.cell.2022.12.006_mmc_vs_uv_mit0604": ("dropped", "", "", "target", [], NA_, "treatment vs treatment (decision 3.5)"),
    "10.1038/s41467-026-77598-7_growth_state_freeliving_planktonic_enrichment_mit9301_rnaseq": ("not_stress", "", "MIT9301_freeliving_vs_biofilm", "target", [], NA_, ""),
    "10.1128/mbio.03425-22_thermal_acclimation_mit9301_rnaseq": ("dropped", "", "", "target", [], NA_, "no differential-expression table"),
    "10.1073/pnas.2213271120_chitosan_addition_mit9303_rnaseq": ("not_stress", "", "MIT9303_chitosan", "target", [], NA_, ""),
    "10.1038/ismej.2017.189_carbon_stress_elevated_co2_800_ppm_mit9312_rnaseq": ("unclear", "elevated_CO2", "MIT9312_elevated_CO2", "target", [], NA_, "same libraries re-analysed in 10.1038/s43705-022-00197-2 (KG design note): one unit"),
    "10.1038/s43705-022-00197-2_carbon_stress_elevated_pco2_800_ppm_mit9312_rnaseq": ("unclear", "elevated_CO2", "MIT9312_elevated_CO2", "target", [], NA_, "re-analysis of the Hennon 2017 libraries (KG design note)"),
    "10.1038/s42003-019-0410-x_plastic_hdpe_plastic_leachate_50_mit9312_rnaseq": ("stress", "plastic", "MIT9312_plastic", "target", [], NM, ""),
    "10.1038/s42003-019-0410-x_plastic_pvc_plastic_leachate_2_mit9312_rnaseq": ("stress", "plastic", "MIT9312_plastic", "target", [], NM, ""),
    "10.1073/pnas.2213271120_chitosan_addition_mit9313_rnaseq": ("not_stress", "", "MIT9313_chitosan", "target", [], NA_, ""),
    "10.1111/1462-2920.14513_viral_viral_dom_vdom_addition_mit9313_rnaseq": ("not_stress", "", "MIT9313_vDOM", "target", [], NA_, ""),
    "10.1038/ismej.2016.70_coculture_alteromonas_hot1a3_mit9313_rnaseq_inoc_05e6": ("not_stress", "", "MIT9313_coculture_low_density", "target", [], NA_, "shares its axenic control with the high-density arm; separate unit by proposal"),
    "10.1038/ismej.2016.70_coculture_alteromonas_hot1a3_mit9313_rnaseq_inoc_5e6": ("unclear", "", "MIT9313_coculture_high_density", "target", [], NA_, "shares its axenic control with the low-density arm; separate unit by proposal"),
    "10.1038/ismej.2011.49_iron_iron_starvation_mit9313_mit9313_microarray": ("stress", "iron", "MIT9313_iron", "target", [], "iron", ""),
    "10.1038/ismej.2011.49_iron_rescue_mit9313_microarray": ("unclear", "", "MIT9313_iron_readded", "target", [], NA_, ""),
    "10.1038/msb4100087_growth_medium_growth_on_nitrite_as_mit9313_microarray": ("not_stress", "", "MIT9313_N_source", "target", [], NA_, "one unit: shared control not confirmed in KG; merged to avoid double counting (researcher decision 2026-12-06)"),
    "10.1038/msb4100087_growth_medium_growth_on_urea_as_mit9313_microarray": ("not_stress", "", "MIT9313_N_source", "target", [], NA_, "one unit: shared control not confirmed in KG; merged to avoid double counting (researcher decision 2026-12-06)"),
    "10.1038/msb4100087_nitrogen_nitrogen_deprivation_mit9313_mit9313_microarray": ("stress", "nitrogen", "MIT9313_nitrogen", "target", ["0h", "24h"], "nitrogen", "0h just after resuspension; 24h compared with a 12h control"),
    "10.1073/pnas.0601301103_phosphorus_phosphate_starvation_mit9313_microarray": ("stress", "phosphorus", "MIT9313_phosphorus", "target", ["0h", "4h", "12h"], "phosphate", "table chosen by 24h significance: 24h only (decision 4.3)"),
    "10.1038/ismej.2014.57_tss_mapping_mit9313": ("dropped", "", "", "target", [], NA_, "TSS map, no expression table"),
    "10.3389/fmicb.2022.1038136_salt_low_salinity_acclimation_28_natl1a_rnaseq": ("stress", "salt", "NATL1A_salt", "target", [], NM, ""),
    "10.1038/ismej.2016.82_coculture_alteromonas_macleodii_mit1002_natl2a_rnaseq": ("unclear", "", "NATL2A_coculture", "target", ["-12h"], NA_, "-12h is before Alteromonas was added"),
    "10.1093/ismeco/ycae131_darkness_darktolerant_coculture_under_1311_natl2a_rnaseq": ("unclear", "", "NATL2A_dark_tolerant_line", "target", [], NA_, ""),
    "10.1128/mSystems.00040-18_darkness_extended_darkness_natl2a_rnaseq_axenic": ("sensitivity_only", "darkness", "", "target", [], NM, "axenic dark libraries lost most transcripts (decision 4.5); read beside the coculture version only"),
    "10.1128/mSystems.00040-18_darkness_extended_darkness_natl2a_rnaseq_coculture": ("stress", "darkness", "NATL2A_darkness", "target", [], NM, "main darkness reading"),
    "10.1111/1462-2920.13104_phosphorus_plimited_natl2a_rnaseq_infected": ("dropped", "", "", "target", [], NA_, "author-picked 34-gene table, hli absent by design (decision 4.2)"),
    "10.1111/1462-2920.13104_phosphorus_plimited_natl2a_rnaseq_uninfected": ("dropped", "", "", "target", [], NA_, "author-picked 34-gene table, hli absent by design (decision 4.2)"),
    "10.1038/s42003-019-0410-x_plastic_hdpe_plastic_leachate_50_natl2a_rnaseq": ("stress", "plastic", "NATL2A_plastic", "target", [], NM, ""),
    "10.1038/s42003-019-0410-x_plastic_pvc_plastic_leachate_2_natl2a_rnaseq": ("stress", "plastic", "NATL2A_plastic", "target", [], NM, ""),
    # ---------------- MED4 (reference, already seen)
    "10.1128/JB.01097-06_light_stress_blue_light_13_umol_med4_microarray": ("control", "light_onset", "MED4_light_blue", "reference_MED4", [], NA_, "known answer; per condition, outside the unit rule (decision 5.40)"),
    "10.1128/JB.01097-06_light_stress_red_light_13_umol_med4_microarray": ("control", "light_onset", "MED4_light_red", "reference_MED4", [], NA_, "known answer; per condition, outside the unit rule (decision 5.40)"),
    "10.1128/JB.01097-06_light_stress_white_light_13_umol_med4_microarray": ("control", "light_onset", "MED4_light_white13", "reference_MED4", [], NA_, "known answer; per condition, outside the unit rule (decision 5.40)"),
    "10.1128/JB.01097-06_light_stress_high_white_light_55_med4_microarray": ("control", "light_onset", "MED4_light_white55", "reference_MED4", [], NA_, "known answer; per condition, outside the unit rule (decision 5.40)"),
    "10.1128/JB.01097-06_light_stress_green_light_13_umol_med4_microarray": ("control", "light_onset_report_beside", "MED4_light_green", "reference_MED4", [], NA_, "reported beside the known answer, not part of the check (decision 5.18)"),
    "10.1128/JB.01097-06_light_stress_dcmu_white_light_13_med4_microarray": ("control", "light_onset_report_beside", "MED4_light_DCMU", "reference_MED4", [], NA_, "reported beside the known answer, not part of the check; control is white light, not dark (decision 5.18)"),
    "10.1038/msb4100087_nitrogen_nitrogen_deprivation_med4_med4_microarray": ("stress", "nitrogen", "MED4_nitrogen", "reference_MED4", ["0h", "24h"], MED4_NM, "same time-point rule as MIT9313 (proposal); the MED4 design notes do not describe the 24h control"),
    "10.1101/2025.11.24.690089_growth_state_pro99lown_nutrient_starvation_med4_rnaseq_axenic": ("stress", "nitrogen", "MED4_lowN_axenic", "reference_MED4", [], MED4_NM, ""),
    "10.1101/2025.11.24.690089_growth_state_pro99lown_nutrient_starvation_med4_rnaseq_coculture": ("stress", "nitrogen", "MED4_lowN_coculture", "reference_MED4", ["days 60+89"], MED4_NM, "days 60+89 pools two time points also present separately"),
    "10.1038/ismej.2011.49_iron_iron_starvation_med4_med4_microarray_light": ("stress", "iron", "MED4_iron", "reference_MED4", [], MED4_NM, "48h compared with a 24h +Fe control (KG design note); kept, proposal lists no drop"),
    "10.1038/ismej.2015.36_carbon_low_co2_0004_co2_med4_microarray": ("stress", "CO2_limitation", "MED4_CO2_limitation", "reference_MED4", [], MED4_NM, "MED4 only; shares the air control with low CO2 + no O2"),
    "10.1038/ismej.2015.36_carbon_low_co2_and_no_med4_microarray": ("stress", "CO2_limitation", "MED4_CO2_limitation", "reference_MED4", [], MED4_NM, "MED4 only; shares the air control with low CO2"),
    "10.3389/fmicb.2022.1038136_salt_low_salinity_acclimation_28_med4_rnaseq": ("stress", "salt", "MED4_salt", "reference_MED4", [], MED4_NM, ""),
    "10.64898/2026.04.15.718746_extended_darkness_med4": ("stress", "darkness", "MED4_extended_darkness", "reference_MED4", [], MED4_NM, ""),
    "10.1371/journal.pone.0165375_light_stress_constant_dark_med4_rnaseq_dark": ("stress", "darkness", "MED4_constant_dark", "reference_MED4", [], MED4_NM, "uninfected cultures"),
    "10.64898/2026.04.15.718746_extended_light_med4": ("stress", "more_light", "MED4_extended_light", "reference_MED4", [], MED4_NM, "MED4 only"),
    "10.1038/msb4100087_growth_medium_growth_on_urea_as_med4_microarray": ("not_stress", "", "MED4_N_source", "reference_MED4", [], NA_, "one unit: shared control not confirmed in KG; merged to avoid double counting (researcher decision 2026-12-06)"),
    "10.1038/msb4100087_growth_medium_growth_on_cyanate_as_med4_microarray": ("not_stress", "", "MED4_N_source", "reference_MED4", [], NA_, "one unit: shared control not confirmed in KG; merged to avoid double counting (researcher decision 2026-12-06)"),
    "10.1101/2025.11.24.690089_coculture_alteromonas_hot1a3_med4_rnaseq": ("not_stress", "", "MED4_coculture_2025", "reference_MED4", ["day 18"], NA_, "day 18 compares a living coculture with a dying axenic culture (decision 5.20)"),
    "10.1038/ismej.2011.49_iron_rescue_med4_microarray": ("unclear", "", "MED4_iron_readded", "reference_MED4", [], NA_, ""),
    "10.1038/ismej.2015.36_carbon_air_0036_co2_21_med4_microarray": ("unclear", "", "MED4_air_vs_time0", "reference_MED4", [], NA_, ""),
    "10.1038/ismej.2017.88_nitrogen_stress_ndepleted_pro99_medium_med4_rnaseq": ("dropped", "", "", "reference_MED4", [], NA_, "top 50% of genes by expression (decision 5.22)"),
    "10.1038/ismej.2016.70_coculture_alteromonas_hot1a3_med4_rnaseq": ("dropped", "", "", "reference_MED4", [], NA_, "comparison direction unclear (decision 5.22)"),
    "10.1038/ismej.2015.36_carbon_ambient_co2_no_o2_med4_microarray": ("dropped", "", "", "reference_MED4", [], NA_, "4 genes in the table (decision 5.22)"),
    "10.1073/pnas.0601301103_phosphorus_phosphate_starvation_med4_microarray": ("dropped", "", "", "reference_MED4", [], NA_, "phosphate table (decision 5.17/5.22)"),
    "10.1371/journal.pone.0165375_light_stress_constant_dark_med4_rnaseq_infected": ("dropped", "", "", "reference_MED4", [], NA_, "phage-infected cultures (proposal keeps the uninfected arm only)"),
    "10.1371/journal.pone.0165375_viral_phage_phm2_lysate_med4_rnaseq_dark": ("dropped", "", "", "reference_MED4", [], NA_, "phage (decision 5.22)"),
    "10.1371/journal.pone.0165375_viral_phage_phm2_lysate_med4_rnaseq_light": ("dropped", "", "", "reference_MED4", [], NA_, "phage (decision 5.22)"),
    "10.1038/nature06130_viral_phage_infected_med4_microarray": ("dropped", "", "", "reference_MED4", [], NA_, "phage (decision 5.22)"),
    "10.1186/1471-2180-14-11_expression_profiling_med4_rnaseq": ("dropped", "", "", "reference_MED4", [], NA_, "no differential-expression table"),
    "10.1038/ismej.2014.57_tss_mapping_med4": ("dropped", "", "", "reference_MED4", [], NA_, "TSS map, no expression table"),
    "10.1186/gb-2010-11-5-r54_rifampicin_rna_decay_med4": ("dropped", "", "", "reference_MED4", [], NA_, "mRNA half-lives, not a contrast"),
    "10.1371/journal.pone.0005135_diel_cycling_med4_microarray": ("dropped", "", "", "reference_MED4", [], NA_, "no differential-expression table"),
    # ---------------- Synechococcus (described in the shared-group heatmaps only)
    "10.1038/ismej.2009.31_p_stress_wh8102_microarray": ("stress", "phosphorus", "WH8102_phosphorus", "synechococcus", [], "phosphate", "late point mixes P stress with growth arrest; described only"),
    "10.1038/ismej.2009.31_phob_synw0947_knockout_wh8102_microarray": ("unclear", "", "WH8102_phoB_phoR_knockouts", "synechococcus", [], NA_, "one unit: shared control not confirmed in KG; merged to avoid double counting (researcher decision 2026-12-06)"),
    "10.1038/ismej.2009.31_phor_synw0948_knockout_wh8102_microarray": ("unclear", "", "WH8102_phoB_phoR_knockouts", "synechococcus", [], NA_, "one unit: shared control not confirmed in KG; merged to avoid double counting (researcher decision 2026-12-06)"),
    "10.1038/ismej.2010.24_ptra_synw1019_knockout_p_stress_wh8102_microarray": ("dropped", "", "", "synechococcus", [], NA_, "author-picked table, hli absent by design (decision 4.2)"),
    "10.1038/s43705-022-00197-2_carbon_stress_elevated_pco2_800_ppm_wh8102_rnaseq": ("unclear", "elevated_CO2", "WH8102_elevated_CO2", "synechococcus", [], NA_, ""),
    "10.1111/j.1462-2920.2009.01997.x_vibrio_coculture_wh8102_microarray": ("not_stress", "", "WH8102_vibrio_coculture", "synechococcus", [], NA_, ""),
    "10.1038/ismej.2015.210_syn9_infection_wh8102": ("dropped", "", "", "synechococcus", [], NA_, "phage (decision 4.4)"),
    "10.1038/ismej.2015.210_syn9_infection_wh7803": ("dropped", "", "", "synechococcus", [], NA_, "phage (decision 4.4)"),
    "10.1002/mbo3.1150_viral_s_sbp1_infection_wh7803_rnaseq": ("dropped", "", "", "synechococcus", [], NA_, "phage (decision 4.4)"),
    "10.1038/ismej.2015.210_syn9_infection_wh8109": ("dropped", "", "", "synechococcus", [], NA_, "phage (decision 4.4)"),
    "10.1038/s43705-022-00197-2_carbon_stress_elevated_pco2_800_ppm_cc9311_rnaseq": ("unclear", "elevated_CO2", "CC9311_elevated_CO2", "synechococcus", [], NA_, ""),
    "10.1038/ismej.2014.69_coculture_hco3_vs_axenic_syn7002_rnaseq": ("not_stress", "", "PCC7002_coculture_vs_axenic", "not_used_non_cyanorak", [], NA_, "strain outside Cyanorak: not used (proposal Known limits)"),
    "10.1038/ismej.2014.69_coculture_lactate_vs_axenic_syn7002_rnaseq": ("not_stress", "", "PCC7002_coculture_vs_axenic", "not_used_non_cyanorak", [], NA_, "strain outside Cyanorak: not used (proposal Known limits)"),
    "10.1038/ismej.2014.69_coculture_hco3_vs_lactate_syn7002_rnaseq": ("not_stress", "", "PCC7002_hco3_vs_lactate", "not_used_non_cyanorak", [], NA_, "strain outside Cyanorak: not used (proposal Known limits)"),
    "10.1038/s42003-024-06098-5_coculture_vs_selongatus_axenic_rnaseq": ("not_stress", "", "PCC7942_coculture", "not_used_non_cyanorak", [], NA_, "strain outside Cyanorak: not used (proposal Known limits)"),
    "10.1186/s13068-022-02163-5_coculture_ecoli_vs_axenic_utex2973_rnaseq": ("not_stress", "", "UTEX2973_coculture", "not_used_non_cyanorak", [], NA_, "strain outside Cyanorak: not used (proposal Known limits)"),
}

missing = sorted(set(ex.index) - set(F))
extra = sorted(set(F) - set(ex.index))
print(f"experiments in KG: {len(ex)}; mapped: {len(F)}; unmapped: {missing}; mapped but not in KG: {extra}")
assert not missing and not extra

# time points and table scopes as the enrichment input builder sees them
tps = {}
with GraphConnection() as conn:
    for org, g in ex.groupby("organism_name"):
        ids = [e for e in g.index if (g.loc[e, "gene_count"] or 0) > 0]
        if not ids:
            continue
        inp = de_enrichment_inputs(experiment_ids=ids, organism=org, direction="both", conn=conn)
        for k, md in inp.cluster_metadata.items():
            tps.setdefault(md["experiment_id"], {})[md["timepoint"]] = md.get("timepoint_order")
        if inp.not_found or inp.not_matched or inp.no_expression:
            print(org, "not_found", inp.not_found, "not_matched", inp.not_matched, "no_expression", inp.no_expression)
    pubs = list_publications(publication_dois=["10.1038/msb4100087"], verbose=True, limit=None, conn=conn)

rows = []
for e, (cls, kind, unit, role, drop, marker, note) in F.items():
    r = ex.loc[e]
    all_tp = sorted(tps.get(e, {}), key=lambda t: (tps[e][t] is None, tps[e][t] or 0, str(t)))
    bad = [d for d in drop if d not in all_tp]
    assert not bad, f"{e}: drop labels {bad} not among {all_tp}"
    kept = [t for t in all_tp if t not in drop] if cls != "dropped" else []
    scope = r["table_scope"]
    rows.append({
        "organism": r["organism_name"], "experiment_id": e, "name": r["experiment_name"],
        "class": cls, "stress_kind": kind, "unit_id": unit, "role": role,
        "omics_type": r["omics_type"], "table_scope": scope,
        "table_lists": "all genes" if scope == "all_detected_genes" else ("significant genes only" if pd.notna(scope) else "no table"),
        "background_rule": ("listed genes (table)" if scope == "all_detected_genes" else "genome (approximate)") if pd.notna(scope) else "",
        "all_timepoints": ";".join(all_tp), "kept_timepoints": ";".join(kept), "dropped_timepoints": ";".join(drop),
        "n_kept_timepoints": len(kept), "marker_set": marker, "control": r["control"],
        "control_timing": r["control_timing"], "data_caveats": r["data_caveats"] if pd.notna(r["data_caveats"]) else "",
        "note": note,
    })
out = pd.DataFrame(rows).sort_values(["role", "organism", "class", "unit_id", "experiment_id"])
out.to_csv(OUT / "experiments.csv", index=False, encoding="utf-8")
pd.set_option("display.width", 250)
print(out.groupby(["role", "class"]).size().to_string())
print(out[out["class"] != "dropped"][["organism", "class", "stress_kind", "unit_id", "table_scope", "kept_timepoints", "dropped_timepoints"]].to_string(index=False))

# shared-control evidence
PAIRS = [
    ("MIT9313 nitrite vs urea (ammonium control)", "10.1038/msb4100087_growth_medium_growth_on_nitrite_as_mit9313_microarray", "10.1038/msb4100087_growth_medium_growth_on_urea_as_mit9313_microarray"),
    ("MIT9313 nitrite vs N deprivation", "10.1038/msb4100087_growth_medium_growth_on_nitrite_as_mit9313_microarray", "10.1038/msb4100087_nitrogen_nitrogen_deprivation_mit9313_mit9313_microarray"),
    ("MED4 urea vs cyanate (ammonium control)", "10.1038/msb4100087_growth_medium_growth_on_urea_as_med4_microarray", "10.1038/msb4100087_growth_medium_growth_on_cyanate_as_med4_microarray"),
    ("MIT0604 UV vs mitomycin C", "10.1016/j.cell.2022.12.006_uv_dna_damage_mit0604", "10.1016/j.cell.2022.12.006_mmc_dna_damage_mit0604"),
    ("MIT9312 HDPE vs PVC", "10.1038/s42003-019-0410-x_plastic_hdpe_plastic_leachate_50_mit9312_rnaseq", "10.1038/s42003-019-0410-x_plastic_pvc_plastic_leachate_2_mit9312_rnaseq"),
    ("NATL2A HDPE vs PVC", "10.1038/s42003-019-0410-x_plastic_hdpe_plastic_leachate_50_natl2a_rnaseq", "10.1038/s42003-019-0410-x_plastic_pvc_plastic_leachate_2_natl2a_rnaseq"),
    ("MIT9313 coculture low vs high density", "10.1038/ismej.2016.70_coculture_alteromonas_hot1a3_mit9313_rnaseq_inoc_05e6", "10.1038/ismej.2016.70_coculture_alteromonas_hot1a3_mit9313_rnaseq_inoc_5e6"),
    ("MIT9312 elevated CO2, two papers", "10.1038/ismej.2017.189_carbon_stress_elevated_co2_800_ppm_mit9312_rnaseq", "10.1038/s43705-022-00197-2_carbon_stress_elevated_pco2_800_ppm_mit9312_rnaseq"),
    ("MED4 low CO2 vs low CO2 + no O2", "10.1038/ismej.2015.36_carbon_low_co2_0004_co2_med4_microarray", "10.1038/ismej.2015.36_carbon_low_co2_and_no_med4_microarray"),
    ("WH8102 phoB vs phoR knockouts", "10.1038/ismej.2009.31_phob_synw0947_knockout_wh8102_microarray", "10.1038/ismej.2009.31_phor_synw0948_knockout_wh8102_microarray"),
    ("NATL2A darkness axenic vs coculture", "10.1128/mSystems.00040-18_darkness_extended_darkness_natl2a_rnaseq_axenic", "10.1128/mSystems.00040-18_darkness_extended_darkness_natl2a_rnaseq_coculture"),
]
ev = []
for label, a, b in PAIRS:
    ra, rb = ex.loc[a], ex.loc[b]
    ev.append({"pair": label, "experiment_a": a, "experiment_b": b,
               "same_publication": ra["publication_doi"] == rb["publication_doi"],
               "control_a": ra["control"], "control_b": rb["control"],
               "same_control_text": ra["control"] == rb["control"],
               "control_timing_a": ra["control_timing"], "control_timing_b": rb["control_timing"],
               "design_notes_a": ra["design_notes"], "design_notes_b": rb["design_notes"],
               "experimental_context_a": ra["experimental_context"], "experimental_context_b": rb["experimental_context"],
               "unit_a": F[a][2], "unit_b": F[b][2]})
pub = pubs["results"][0] if pubs["results"] else {}
ev.append({"pair": "publication 10.1038/msb4100087 (list_publications verbose)", "experiment_a": "", "experiment_b": "",
           "same_publication": "", "control_a": "", "control_b": "", "same_control_text": "",
           "control_timing_a": "", "control_timing_b": "",
           "design_notes_a": str({k: pub.get(k) for k in ("title", "abstract", "description", "experiment_count") if k in pub})[:3000],
           "design_notes_b": "", "experimental_context_a": "", "experimental_context_b": "", "unit_a": "", "unit_b": ""})
pd.DataFrame(ev).to_csv(OUT / "qc_shared_controls.csv", index=False, encoding="utf-8")
print("\npublication keys:", sorted(pub.keys()))
for x in ev[:3]:
    print(x["pair"], "| same pub", x["same_publication"], "| same control text", x["same_control_text"])
