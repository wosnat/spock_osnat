# Paper figure captions

Figures made by `analysis/scripts/10_paper_figures.py` from `analysis/data/` (and `methods/data/comparison_set_calls.csv` for the ribosomal-protein calls, `methods/data/experiments.csv` for the platform). In every figure the target strains come first; MED4, the reference analysed before, is a separate labelled block below them. MED4 has its own correction family and counts toward nothing. NATL2A extended darkness is left out of Figs 1–3, S1 and S2 (its controls were sampled in their light period and their *hli* genes cycle daily; Biller et al. 2018) and shown alone in Fig. S3. Values computed without it are in `evaluation/data/fig_nodark_*.csv` and match `evaluation/data/wd_*.csv`.

In-figure wording: an experiment = a unit in the analysis files (experiments sharing a control count as one); "p" in figure labels is the Benjamini–Hochberg corrected p (the q value in the data files); "other comparisons" = units classed unclear; "strains other than MED4" = the target strains; "gene–experiment pairs" = gene × unit cells.

## Figure 1

**Calls for the *hli* gene set in every target unit and every MED4 unit, and how many stress and not-stress units had *hli* called up.**

**(a)** One row per unit, labelled strain · condition.
- **Target strains:** 19 units in six strains (NATL2A extended darkness left out; see Fig. S3). They are grouped into stress units (7 testable, 1 not testable), not-stress units (6) and unclear units (5). Unclear units were corrected together with the others but enter no reading.
- **MED4 reference:** below a heavy divider, 13 units: stress (9; 8 testable up, constant dark testable down only), not stress (2) and unclear (2). MED4 q values come from MED4's own Benjamini–Hochberg family (12 units testable up, 11 testable down), not from the target family.
- For stress units, the stress kind is given.

Bars show −log10 of the Benjamini–Hochberg corrected unit q value for the *hli* set, signed by direction: up to the right, down to the left.
- Orange and blue bars are called (q < 0.05); grey bars are not called. A unit with q = 1 has no bar.
- Dashed lines mark q = 0.05 on each side. "n.t." marks a direction that was not testable.
- The axis is cut at 15; the one longer bar (NATL2A coculture, down) is printed with its q value.

The right-hand column gives the call for the ribosomal-protein set in the same unit, for target and MED4 units alike: "down" (called down, q < 0.05), "–" (not called down) or "n.t." (not testable down). MIT0604 UV and mitomycin C were removed by the stress-marker check, so that unit has no calls.

**(b)** Units testable in the up direction, split into *hli* called up (orange) and not called up (grey).
- **Target strains, without NATL2A extended darkness:** stress 4 of 7, not stress 1 of 6; one-sided Fisher's exact test p = 0.18 (from `evaluation/data/wd_fisher.csv`).
- **Note under the panel:** the rule set in advance also counted NATL2A extended darkness: 5 of 8, p = 0.12.
- **MED4 reference:** stress 5 of 8, not stress 2 of 2. No test was made, because fewer than 3 not-stress units were testable up; by the pre-specified rule the MED4 reading is "broad response, stress selectivity not testable".

## Figure 2

**The time points under each stress-unit call: the share of *hli* genes changed at each kept time point, in the 7 testable target stress units (NATL2A extended darkness is in Fig. S3) and the 9 MED4 stress units with a testable direction.**

**Layout.** One panel per unit.
- The target block comes first. Its first row holds the 4 units with *hli* called up (salt, nitrogen, plastic leachate × 2) and its second row the 3 not called up.
- The MED4 block follows below a heavy divider. Its first row holds the 5 units called up (two low-N starvations, nitrogen deprivation, iron, CO₂ limitation) and its second row the 4 not called up. MED4 constant dark is testable only down, at one time point (8.5 h), and is marked "up n.t.".
- The panel title gives the unit and its call with the corrected q value. MED4 q values are from MED4's own correction family.

**Bars.** Each bar gives the number of *hli* genes changed at that time point as a share of the *hli* genes in the background: up above zero in orange, down below zero in blue.
- n is printed under each panel and differs between strains: 9 to 41 in the target strains, 15 to 23 in MED4. One gene is 1/n of the bar scale, so heights are not comparable across panels with different n.
- **Platforms.**
  - Target: MIT9313 values (nitrogen deprivation, iron starvation, phosphate starvation) are from microarrays; the other four target units (AS9601 and NATL1A salt, MIT9312 and NATL2A plastic leachate) are from RNA-seq.
  - MED4 microarrays: nitrogen deprivation, iron starvation and CO₂ limitation.
  - MED4 RNA-seq: the two low-N starvations, low-salinity acclimation, constant dark, extended darkness and extended light.
- A testable time point with no *hli* gene changed is drawn as a grey tick at zero (e.g. MIT9313 phosphate starvation).
- An asterisk marks a time point and direction with p < 0.05 in the per-time-point *hli* set test (uncorrected).
- "n.t." marks a direction not testable at that time point.

**Time points.** Time points follow the order of each experiment.
- Two-experiment units are shown side by side:
  - the plastic-leachate units: HDPE, 120 min; PVC, 90 min;
  - MED4 CO₂ limitation: low CO₂ with or without O₂, each the maximum across 70 min to 24 h.
- MED4 darkness time points are hours; MED4 low-N time points are days.
- Time points at which neither direction was testable are not shown: MIT9313 iron starvation 28 h; MIT9313 nitrogen deprivation 3 h; MED4 nitrogen deprivation 3 h; MED4 constant dark 1.5, 2.5 and 4.5 h.
- In total 31 time points are shown (12 target, 19 MED4).

## Figure 3

**For each *hli* ortholog group, how often its genes went up or down under each kind of stress and under not-stress conditions, and the same summarised by breadth class.**

The unit of counting is one gene × unit cell: one *hli* gene in one experimental unit, called up, down, mixed (up at one kept time point and down at another) or not changed over the unit's kept time points. Only units testable in at least one direction are used. Cells not measured or not testable are left out. Unclear units are not shown. For the target strains, NATL2A extended darkness is left out throughout (panels a–c and the genome lines).

**(a)** Groups by condition, one row per *hli* Cyanorak group (22 groups) plus one row for *hli* genes without a group.
- **Rows:** in the order of Fig. S2c, first the 4 conserved groups (also in *Synechococcus*/*Cyanobium*), then the *Prochlorococcus*-specific groups (core, then accessory, by the number of *Prochlorococcus* strains carrying the group). Each row is tagged conserved, core or accessory (core and accessory: *Prochlorococcus* core and accessory groups).
- **Columns, target strains:**
  - the 5 stress kinds left once NATL2A darkness is set aside (salt, nitrogen, iron, phosphorus, plastic leachate), pooling the target stress units of each kind;
  - after a divider, one column pooling the 6 not-stress units (MIT9301 free-living vs biofilm; MIT9303 chitosan; MIT9313 alternative N sources, chitosan, low-density coculture and viral lysis products).
- **Columns, reference only:** after a heavy divider, the MED4 reference with its stress kinds (salt, darkness, nitrogen, iron, CO₂ limitation, more light) and its 2 not-stress units pooled. MED4 darkness includes constant dark, which was testable down only. After a second heavy divider, *Synechococcus* WH8102 phosphorus stress, which has genes only in the conserved groups.
- **Cell glyph:** an orange bar above a grey line gives the share of the cells in that row and column called up; a blue bar below it gives the share called down. Mixed cells count toward both. A share of 1 fills the half-row.
  - A grey line with no bar means cells were measured and none was called.
  - A blank cell means no gene of the group was measured there.
- **n:** each cell rests on 1 to 10 gene × unit cells in the target block (216 in total), 1 to 9 in MED4 (212) and 1 in WH8102 (4). The counts per cell (n_cells, n_up, n_down, n_mixed, n_not_changed) are in `evaluation/data/fig_nodark_og_summary.csv`; they are too small to print at 8 pt.

**(b)** Target strains only, on the same rows: the share of the group's gene × unit cells called up in testable stress units (small filled dot, all five kinds pooled) and in testable not-stress units (larger open ring, drawn behind the dot). A mixed cell counts as up in panel b (it has at least one up time point).
- Where the two shares are equal or close, the dot sits inside or against the ring (equal: CK_00001058, CK_00002103). A row with a dot and no ring has no gene of the group in a not-stress unit.
- "≠" marks rows where the stress and not-stress values come from different strains: the group's not-stress cells are all from MIT9301, and its stress cells from other strains (7 groups).
- **Genome baseline:** two vertical lines give the same share for all non-*hli* genes of the target strains in the same units: solid for stress units without NATL2A darkness (0.058; 16,161 gene × unit cells) and dashed for not-stress units (0.037; 15,273 cells). These cells were built with the same call rule as the *hli* cells; kind-B genes are left out. Values, also per strain, are in `evaluation/data/fig_nodark_genome_baseline.csv`.
- n per marker is in `evaluation/data/fig_nodark_og_summary.csv` (panel b rows), with a `strains_overlap` column. Not-stress n is 1 or 2 for 7 of the 9 *Prochlorococcus* accessory groups that have a not-stress value.
- No p-values were computed for this figure; it is descriptive.

**(c) *Prochlorococcus*-specific vs conserved.** The same share as in panel b (up plus mixed, over measured gene × unit cells in testable units), pooled over all *hli* genes of each breadth class. Ungrouped genes are left out.
- **Markers:** filled dot = stress units, larger open ring = not-stress units, as in panel b. Each row also prints the two shares (stress / not stress) and n (cells) for each side.
- **Three blocks, divided:**
  - **Target strains, pooled (without NATL2A darkness):** *Prochlorococcus*-specific 0.30 (n = 122) under stress and 0.19 (n = 37) under not stress; its core sub-row 0.44 (39) and 0.21 (19); its accessory sub-row 0.24 (83) and 0.17 (18); conserved 0.11 (28) and 0.12 (24).
  - **MIT9313 only:** the one target strain with both stress and not-stress units. *Prochlorococcus*-specific 0.40 (6 of 15) and 0.30 (6 of 20); conserved 0.17 (2 of 12) and 0.06 (1 of 16).
  - **MED4 reference:** *Prochlorococcus*-specific 0.38 (144) and 0.46 (24); conserved 0.17 (36) and 0 (8).
- **Different strains on the two sides:** the pooled target stress side comes mostly from AS9601, MIT9312, NATL1A and NATL2A. The not-stress side comes only from MIT9301, MIT9303 and MIT9313. The pooled contrast is therefore mostly between strains; the MIT9313 rows compare the same strain.
- **MED4 constant dark:** MED4 stress includes constant dark under the either-direction rule, although up was not testable there. It adds 19 *Prochlorococcus*-specific and 4 conserved cells, none of them up. Without it, MED4 stress is 0.44 (55 of 125) for *Prochlorococcus*-specific and 0.19 (6 of 32) for conserved.
- **MED4 not stress, per unit:** *Prochlorococcus*-specific is 9 of 13 under alternative N sources and 2 of 11 in coculture.
- **Genome lines:** vertical lines give the non-*hli* genome shares for the same cells (solid stress, dashed not stress): pooled target strains without NATL2A darkness, 0.058 and 0.037; MIT9313, 0.020 and 0.042. No genome baseline was computed for MED4.
- **Data:** values, per-strain rows, MED4 without constant dark and MED4 per-unit rows are in `evaluation/data/fig_nodark_breadth_stress.csv` (column `scope`). MED4 core and accessory sub-rows are in the file, not drawn. Descriptive only; no p-values.

**Kinds and strains.** Kinds are largely tied to single strains. Of the 5 kinds shown for the target strains, 3 come from one strain each: nitrogen, iron and phosphorus from MIT9313. Salt (AS9601, NATL1A) and plastic leachate (MIT9312, NATL2A) each come from two strains. A column therefore mostly reflects one strain's experiment, and a group present in only some strains can have no gene in a column.

**Reference only.** MED4 and *Synechococcus* WH8102 are shown as references only and count toward nothing.

## Figure 4

**Conceptual summary: which conditions raised *hli*, which part of the family carried the rise, and how the result reads.** Draft; a schematic, not a chart. The numbers on it are read from the data files.

- **Conditions (left).** Stresses that raised *hli* (corrected p < 0.05) are in orange boxes, 3 of the 5 kinds of stress:
  - salt, shown as one box because it is one kind in two strains: AS9601 up, NATL1A (low salinity) not, marked "1 of 2 strains";
  - nitrogen deprivation (MIT9313);
  - plastic leachate (MIT9312, NATL2A).
- **Stresses that did not raise *hli*** are in grey boxes: iron and phosphate starvation (MIT9313).
- **Nitrogen deprivation** alone carries the note "with slower growth (ribosomal genes down)", because among the rises the ribosomal-protein set was called down only there.
- **Growth on urea (MIT9313)** is a not-stress condition that also raised *hli*.
- **Light onset**, the known *hli* inducer, was tested only as the positive control in MED4 (dashed box); there is no interpretable light experiment outside MED4.
- **Arrows.** Orange lines join the stresses that raised *hli*. A thick arrow leads into the *Prochlorococcus*-specific box and a thin one into the conserved box. The width only suggests the difference between the two parts; it is not scaled to a value. Urea has its own dashed orange arrow into the *Prochlorococcus*-specific box, labelled "not stress", kept apart from the stress flow.
- ***hli* gene family (middle).** Two boxes with stylised genes.
  - *Prochlorococcus*-specific *hli* (many genes, multi- and single-copy) rose in 30% of gene–experiment pairs.
  - Conserved *hli* (4 single-copy genes, also in *Synechococcus*/*Cyanobium*) rose in 11%.
  - The grey bar gives all other genes in the same experiments, 5.8%.
  - All three bars are stress experiments only: the share of gene–experiment pairs called up (up, or up and down) in the stress experiments of the strains other than MED4. The urea rise is not in them.
- **Reading (right).** Three short statements:
  - a broad response to several stresses;
  - specificity to stress not shown (the urea rise; one-sided Fisher p = 0.18);
  - a rise carried mainly by *Prochlorococcus*-specific genes, which copy number alone does not explain (descriptive).
- **Scope (footnote).** Strains other than MED4. NATL2A extended darkness was set aside after the results (Fig. S3).
- **Sources.**
  - 30% and 11%: `evaluation/data/fig_nodark_breadth_stress.csv`, equal to `wd_fig3c_rows.csv`.
  - 5.8%: `fig_nodark_genome_baseline.csv`.
  - p = 0.18: `wd_fisher.csv`.
  - 3 of 5 kinds: the stress experiments in `analysis/data/hli_unit_calls.csv`, without darkness.
  - The condition groups are checked against `hli_unit_calls.csv` and `hli_up_with_ribosomal.csv`.

## Figure S1

**The three methods checks: the positive control, the stress-marker checks, and the comparison gene sets in the target units.**

**(a) Positive control.** MED4, 45 min of light after dark (microarray), four conditions: blue light, white light at 13 µmol photons m⁻² s⁻¹, white light at 55 µmol photons m⁻² s⁻¹ and red light.
- **Bars:** the share of the 23 MED4 *hli* genes in the background that were changed. Up is orange above zero, down is blue below zero. A grey tick at zero is a testable direction with no *hli* gene changed. Testability is read per direction: a direction that is not testable and has no change is left blank (white 13 down, red down).
- **Labels:** each condition carries its corrected q value for the up direction (Benjamini–Hochberg over the testable conditions).
- **Red light:** not testable, because only 7 genes were induced in total, 2 of them *hli*. Its up bar is drawn as a hatched outline, labelled not testable.
- **Rule and result:** the pre-specified rule required at least 3 testable conditions and at least 3 of them up. 3 of the 4 conditions were testable and all 3 were up, so the control passed.
- **Not shown:** DCMU and green light were reported beside the check and are not part of it.
- **Source:** `methods/data/control_med4_light_onset.csv`.

**(b) Stress markers.** One row per experiment of the target stress units (NATL2A extended darkness left out; it had no marker set), plus WH8102 phosphorus stress below a divider as a reference.
- **Markers:** each marker gene is counted by name. A coloured square before the name gives its call over the kept time points: up (orange), down (blue), not changed (grey) or not measured (open).
- **"up":** the number of names called up, out of those measured. "result" is the check's pass or fail.
- **Pass thresholds** (from the file): nitrogen 4 names, iron 1, phosphate 3, DNA repair 2, WH8102 phosphate 4.
- **MIT0604:** both experiments (UV and mitomycin C) failed and were removed from the unit.
- **No marker set:** the salt and plastic-leachate experiments had none planned.
- **Not shown:** NATL2A extended darkness (coculture and axenic; see Fig. S3).
- **Source:** `methods/data/marker_checks.csv` and `marker_gene_calls.csv`.

**(c) Comparison sets.** The unit call of each comparison gene set in the 7 testable target stress units (NATL2A extended darkness left out) (grouped by kind, labelled strain · condition) and, after a divider, the 6 not-stress units.
- **Rows:** *hli* (the test, from `analysis/data/hli_unit_calls.csv`) first for reference, then ribosomal proteins (the negative control), chaperones, oxidative-stress genes and photosystem II genes.
- **Calls:** each cell gives one word with a coloured bar: up (orange), down (blue) or both (called up and down, half orange and half blue). "–" means not called in either direction; "n.t." means not testable in either direction.
- **Correction:** calls are at a corrected q < 0.05, with the same Simes and Benjamini–Hochberg chain as the *hli* test, run separately for each set.
- **Source:** `methods/data/comparison_set_calls.csv`.

## Figure S2

**Gene scores of *Prochlorococcus*-specific and conserved *hli* genes in each strain, the difference between them set against the same difference for the rest of the genome, and the *hli* ortholog groups strain by strain.**

**(a) Mean gene scores.** For each of the five target strains with a testable stress unit, and for MED4 below a divider:
- **Encoding:** the filled circle is the mean gene score of *Prochlorococcus*-specific *hli* genes, the open circle the mean of conserved *hli* genes. Small grey points are single genes, with vertical jitter: *Prochlorococcus*-specific genes above the row, conserved genes below it.
- **Score:** the share of kept time points at which the gene was called up in each testable stress unit of its strain, averaged over those units with equal weight (07's score function). For the target strains NATL2A extended darkness is left out, so NATL2A is scored on plastic leachate only (2 time points).
- **Genes (*Prochlorococcus*-specific, conserved):** AS9601 17, 4; MIT9312 20, 4; MIT9313 5, 4; NATL1A 37, 4; NATL2A 33, 4; MED4 19, 4. Genes without a Cyanorak group are left out.
- **Annotation:** under each strain name, the stress kinds of its units and the number of kept time points. MED4 has 9 stress units of 6 kinds (salt, darkness, nitrogen, iron, CO₂ limitation, more light) and 19 time points.
- **Overlaps:** in NATL1A the two means overlap (0.027 and 0); single genes with the same score overlap.
- **MED4 constant dark:** MED4 constant dark is included under the either-direction rule although up was not testable there; it contributes an up-share of 0 to every MED4 gene (without it the MED4 means are 0.289 and 0.117, difference 0.172).

**(b) Difference in mean score.** The difference (*Prochlorococcus*-specific − conserved) for *hli* genes (filled circle) and for all other genes in a Cyanorak group in the same strain (genome, open triangle).
- Shown per target strain, as the average over the five target strains with equal weight, and for MED4 below a divider.
- Target values are without NATL2A darkness, for *hli* and for the genome; the genome scores were recomputed from `analysis/data/genome_unit_cells.csv` with the same per-gene score (which reproduces 07's genome scores and differences when darkness is kept). Values are in `evaluation/data/fig_nodark_scores_difference.csv`.
- The averages are printed (*hli* 0.30, genome −0.020). MED4 is not included in the 5-strain average.
- In NATL1A the two markers overlap (*hli* 0.027, genome 0.021).
- No p-values were computed for this figure.

**(c) The *hli* Cyanorak ortholog groups.** One row per group (22 groups), plus one row for *hli* genes without a Cyanorak group.
- **Row order:**
  - first the 4 conserved groups (also in *Synechococcus*/*Cyanobium*);
  - then the *Prochlorococcus*-specific groups, ordered by the number of the 9 *Prochlorococcus* strains in this analysis that carry the group, then by gene count;
  - then the ungrouped genes.
- **Columns:**
  - the five target strains;
  - MED4 after a divider;
  - after a second divider, *Synechococcus* WH8102 and CC9311.
- **Dots:**
  - **Size:** dot area is proportional to the number of copies of the group in that strain (1 to 7).
  - **Fill:** the mean gene score of those copies, on a sequential violet scale from 0 (lightest) to 1. Every dot is outlined so that a score of 0 stays visible.
  - **Blank:** the strain has no gene in the group.
- **Right-hand columns:** the number of the 9 *Prochlorococcus* strains in this analysis carrying the group (including MIT0604, MIT9301 and MIT9303, which have no scores), and the core or accessory label where the data give one ("–" where they give none).
- **"no group" row:** dot size is the number of ungrouped *hli* genes in the strain. Its *Prochlorococcus* strains count (3 of 9) includes MIT0604, which has no score.
- ***Synechococcus* (reference):** shown as a reference that counts toward nothing, and only for the 4 conserved groups, the only ones in which its genes are in the data. Its *Synechococcus*/*Cyanobium*-only *hli* groups were not followed in this analysis.
  - **WH8102:** scored with the same score definition on its one stress unit, phosphorus stress (one microarray experiment, 2 time points): 0.5 for its CK_00000050 gene (up at one time point, down at the other) and 0 for its other three genes. The scores are in `analysis/data/synechococcus_reference_scores.csv`.
  - **CC9311:** has no stress experiment (only elevated CO₂, an unclear unit), so its dots are drawn as open outlines sized by copy number, with no score: 5 copies in CK_00000050 and 1 in each other conserved group.

## Figure S3

**NATL2A extended darkness, set aside: the time points under its *hli* call and the call itself.**

A note at the top gives the reason it is set aside: controls on a 13:11 light:dark cycle were sampled in their light period (1, 5 and 13 h after expected sunrise), and *hli* genes in the controls follow a daily rhythm (Biller et al. 2018). A response to darkness can therefore not be told apart from the controls' daily cycle.

**(a) Time points**, drawn as in Fig. 2.
- With the heterotroph (coculture experiment), 1, 5 and 13 h into extended darkness (n = 41 *hli* genes in the background).
- Each bar is the share of *hli* genes up (orange, above zero) or down (blue, below zero). A grey tick at zero means the direction was tested and no *hli* gene changed. An asterisk marks p < 0.05 at that time point (uncorrected). The p values in the panel header are corrected p.

**(b) The *hli* set call**, drawn as in Fig. 1a: −log10 corrected p for up (right) and down (left), with dashed lines at p = 0.05.
- **With the heterotroph (planned; coculture experiment):** up 1.2 × 10⁻¹³, down 1.6 × 10⁻⁹.
- **Without the heterotroph (axenic experiment, re-read as a sensitivity check):** up 4.2 × 10⁻¹⁴; down not called (p = 1).
- **Source:** `analysis/data/hli_unit_calls.csv` and `analysis/data/sensitivity_checks.csv`.
