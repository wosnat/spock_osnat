# hli genes in non-MED4 strains: light or other stresses?

## Abstract

## Question

Are the high-light-inducible (*hli*) genes of *Prochlorococcus* part of a general stress response, and if so in which strains and under which stresses? We ask this in the six *Prochlorococcus* strains other than MED4 that have transcriptome experiments under stress in the knowledge graph (AS9601, MIT0604, MIT9312, MIT9313, NATL1A and NATL2A), treating light as one stress among the others. The question was framed as a test: the prediction, controls and decision rule were fixed before any *hli* result in these strains was examined. A second, descriptive question asks whether *hli* genes in ortholog groups found only in *Prochlorococcus* respond differently from those shared with *Synechococcus*, and whether the genes of one ortholog group behave alike.

## Background

*hli* genes encode small, single-helix proteins related to the chlorophyll a/b-binding family. In the knowledge graph the family is large and uneven across *Prochlorococcus* strains: from 9 genes in MIT9313 and MIT9303 to 41 in NATL1A and NATL2A. Every *Prochlorococcus* strain carries the same four *hli* genes in ortholog groups shared with *Synechococcus*, each as a single copy. The remainder (5 to 37 genes per strain) fall in ortholog groups found only in *Prochlorococcus*, and most of them have a second, often near-identical copy in the same genome, frequently next to it. Such a family could serve a single purpose, protection against excess light, or respond to many kinds of stress, perhaps with the expanded *Prochlorococcus*-only copies carrying the broader response.

An earlier analysis of MED4 in this knowledge graph found *hli* genes induced by light and also under several other stresses, with one group of genes responding and another staying quiet; that split was noticed only after the results were seen. MED4 is therefore used here as a reference, not as evidence. Outside MED4, the knowledge graph holds stress experiments from eight studies covering salt (Al-Hosani et al. 2015; He et al. 2022), extended darkness (Biller et al. 2018), nitrogen deprivation (Tolonen et al. 2006), iron starvation (Thompson et al. 2011), phosphate starvation (Martiny et al. 2006), DNA damage (Hackl et al. 2023) and plastic leachate (Tetu et al. 2019), together with comparisons that are not stresses, such as growth on alternative nitrogen sources (Tolonen et al. 2006), coculture with a heterotrophic bacterium (Aharonovich & Sher 2016), chitosan or viral lysate addition (Capovilla et al. 2023; Fang et al. 2019) and free-living versus biofilm cells (Anjur-Dietrich et al. 2026). Because most stress kinds were measured in a single strain, stress and strain cannot be fully separated, and only one strain has an experiment that changes the light.

## Methods

**Data and versions.** All data were taken from the multiomics knowledge graph through the multiomics-explorer package. They were retrieved from a development build of the multiomics knowledge graph (built 2026-12-05, commit a44993e8-dirty) with multiomics-explorer 0.1.0-alpha.6 (commit ca3c032), using the Spock research template 0.2.0-alpha.2 (commit 82271c9). Only transcriptome experiments (RNA-seq and microarray) were used, with each study's own significance calls as published. Each experiment, its source publication, its role and its kept time points are listed in Supplementary Table S1 (`methods/data/experiments.csv`).

**Pre-specification.** The prediction, gene sets, experiment roles, testability rules, controls and decision rule were fixed in a written plan before any *hli* result in the target strains was examined. After the plan was fixed, and before any *hli* result in the target strains:
- two choices it left open were settled: the oxidative-stress gene set, and treating experiment pairs with an unconfirmed shared control as one unit;
- three rules were made precise:
  - markers are counted by gene name over those measured, set after the marker results were seen;
  - the power floor's definition;
  - correction over the testable light conditions only.
- the agreed marker rule removed one stress kind;
- a sensitivity reading was added for the approximate MIT9313 tests (below), and a description of ribosomal-protein reduction beside each *hli* induction.

None of the clarifications changed an outcome.

**hli genes.** *hli* genes were identified by three routes:
- the 36 curated Cyanorak ortholog groups named "high light inducible protein";
- a search of gene names and products;
- eggNOG ortholog groups at the Cyanobacteria level that contain known *hli* genes.

Relatives with other roles were excluded: ferrochelatase, the *Prochlorococcus* light-harvesting proteins, CP43, IsiA and Psb34. Short genes carrying the chlorophyll a/b-binding domain or the *hli* motif within *hli* gene clusters were added after checks. Six short genes with a weaker motif and no *hli* neighbours were held out for a sensitivity analysis.

The set has 9 to 41 genes per *Prochlorococcus* strain, 259 genes in 16 strains (Supplementary Table S2). Each gene was labelled by:
- its Cyanorak ortholog group;
- the group's breadth: found only in *Prochlorococcus*, or shared with *Synechococcus*/*Cyanobium*;
- its copy number in the strain.

Neighbouring *hli* genes were grouped into blocks: runs of *hli* genes separated by at most three other genes in the genome order, not joined across contigs. The blocks were fixed before any expression data were read.

**Comparison and marker gene sets.** Four comparison sets were taken from Cyanorak functional categories: ribosomal proteins (K.2), photosystem II (J.8), chaperones (D.4) and oxidative stress (D.1.4). Chaperones were taken by gene name in strains outside Cyanorak. Stress-marker sets were defined by exact gene name:
- nitrogen: *glnA*, *glnB*, *amt*, *ntcA*, *glsF*, *pipX*, *urtA*;
- iron: *isiB*, *idiA*;
- phosphate: *pst* and *pho* genes;
- DNA repair: *recA*, *lexA*, *umuC*, *umuD*, *recN*.

**Experiments and units.** Experiments were classed as stress, not stress or unclear, using the knowledge graph's design notes. Experiments that share one control were merged into a single unit. Where the knowledge graph could not confirm whether two experiments from one study shared a control, they were also treated as one unit, so that no comparison is counted twice. Time points were dropped for the reasons set in the plan: an unmatched control, a table filtered to another time point, a sample taken before treatment, or pooled samples.

**Set-level test.** For each experiment, time point and direction (up, down), the over-representation of a gene set among the genes the study called significant was tested with a one-sided Fisher exact test, using the explorer's `gene_set_enrichment`. The background was:
- the genes listed, for tables that list every gene;
- the genome, for tables that list only significant genes. These tests are approximate.

For MIT9313, the genome in the knowledge graph (2,906 genes) is larger than the array that measured it (2,241 genes), which makes the approximate tests anti-conservative. The four MIT9313 target units built from such tables (iron, phosphorus, chitosan and viral dissolved organic matter) were therefore also tested with the array as background, and any call that did not survive is reported.

A time point was testable in a direction if at least 10 genes changed in that direction genome-wide, and if the power floor was no larger than the number of *hli* genes in the background. The power floor is the smallest gene-set size whose members, all changed, would give p < 0.05. In practice the floor never excluded a time point, so testability was set by the 10-gene rule.

Raw time-point p-values were combined by the Simes method over an experiment's testable time points, then over the experiments of a unit. Benjamini–Hochberg correction was applied over all testable target units, separately for each gene set and direction, with MED4 corrected as its own family. A unit was called up or down at corrected p < 0.05. Beside each *hli* induction, we report whether ribosomal proteins were reduced in the same unit, as a description of possible growth slowdown rather than a test.

**Controls.**
- **Positive control (*hli*).** The method had to recover the known induction of *hli* at light onset in MED4 (Steglich et al. 2006): blue, red and two white light intensities against darkness, each read separately, with Benjamini–Hochberg correction over the testable conditions. The pass rule was at least three of four conditions both testable and up.
- **Stress experiments.** Each stress experiment with known marker genes had to show at least half of the measured markers, counted by gene name, up at one or more kept time points (for iron, one of two). Experiments that failed were removed, and the stress counted as not testable rather than not induced.
- **Negative control.** Ribosomal proteins.

**Sensitivity checks.** None of these could change a call; each could only flag one.
- **Gene blocks.** Each block of neighbouring *hli* genes was collapsed to a single gene, and the unit was re-tested with only its own p-value replaced.
- **Kind-B genes.** Six borderline *hli*-like genes were added to the set.
- **Identical copies.** *hli* copies with identical amino-acid sequences that lie in different blocks were counted once. Amino-acid identity was used as a proxy for the nucleotide identity that governs cross-hybridisation and shared reads. In these two checks, all affected units were re-tested together.
- **NATL2A darkness.** The darkness unit was re-read from the axenic experiment.
- **MIT9313 array background.** For the MIT9313 approximate tests, the gene list of the nitrogen-deprivation array (2,241 genes) was used as an alternative background, with the changed genes and the set restricted to it. This was possible only for phosphate starvation. The iron-starvation table contains genes absent from that list, and the chitosan and viral-lysate experiments are RNA-seq; the knowledge graph holds no gene list for those platforms.

**Gene-level description.** Each *hli* gene was called up, down or not changed at every kept time point. A gene absent from a table listing every gene was treated as not measured; absent from a table listing only significant genes, it was treated as measured and not changed. Each gene × unit cell was summarised as mixed, up, down, not changed, not measured or not testable.

A gene's score was the share of time points at which it was called up in each testable stress unit, averaged over units with equal weight. Kept time points at which the gene was unmeasured were left out of the share; this affected no *hli* gene. Axenic darkness was excluded. A down-share was computed the same way.

Prochlorococcus-only and shared genes were compared within each strain, leaving out the 5 genes without a Cyanorak group, and the strain differences were averaged with equal weight. The same score was computed for every non-*hli* gene in a Cyanorak group, labelled the same way, to give the genome's own difference. No p-values were computed for this part.

The statistics module (`methods/hli_method.py`) was tested on synthetic inputs with hand-computed answers. Its gene-level calls and one enrichment result were checked against values obtained independently through separate knowledge-graph queries.

## Results

### Methods checks

**Positive control.** *hli* was over-represented among induced genes after 45 min of blue light (13 of 23 genes; corrected p = 5.1 × 10⁻¹⁴), white light at 13 µmol photons m⁻² s⁻¹ (11 of 23; 8.6 × 10⁻¹¹) and white light at 55 µmol photons m⁻² s⁻¹ (12 of 23; 8.8 × 10⁻¹¹). Red light induced only 7 genes (2 of them *hli*) and could not be tested. With three of four conditions testable and all three up, the control passed at the minimum the plan required. This is a check of the pipeline on a strong, known response, not an estimate of its sensitivity in the target strains, which have fewer *hli* genes and mostly non-light stresses.

**Stress markers.** Marker genes (counted by name, over those measured) were induced in MIT9313 nitrogen deprivation (4 of 7), iron starvation (2 of 2) and phosphate starvation (6 of 6), and in WH8102 phosphate stress (7 of 7). In MIT0604, one of four measured DNA-repair markers was induced after UV (*umuD*) and one after mitomycin C (*recN*); *lexA* was not measured; *recA* was reduced after UV (log2 fold change −1.34). Both experiments were therefore removed. Six of the seven stress kinds, from 8 units in five strains, remained testable, against 6 not-stress units.

**Negative control.** Ribosomal proteins were induced in none of the 8 testable stress units. They were reduced under MIT9313 nitrogen and phosphate starvation and under NATL2A extended darkness (Supplementary Table S3). Because they were induced nowhere, the planned flag for a growth-linked *hli* signal could not fire. Of the other comparison sets, chaperones and oxidative-stress genes were induced in none of the 8 stress units, and photosystem II genes were reduced under salt, plastic leachate and MIT9313 nitrogen deprivation but induced under NATL2A extended darkness.

### *hli* across stresses (prediction 1)

Of the seven stress kinds, six were testable, in 8 units across five target strains. *hli* was induced in at least one unit of four kinds (Supplementary Table S4):
- salt, in AS9601 (corrected p = 2.9 × 10⁻⁴) but not NATL1A;
- extended darkness, in NATL2A (1.2 × 10⁻¹³; also reduced, 1.6 × 10⁻⁹);
- nitrogen deprivation, in MIT9313 (3.1 × 10⁻⁸);
- plastic leachate, in MIT9312 (2.9 × 10⁻⁹) and NATL2A (1.2 × 10⁻³).

It was not induced under MIT9313 iron or phosphate starvation. Four of six testable kinds is at least half, so the reading moved to the comparison with not-stress units. *hli* was induced in 5 of 8 stress units and in 1 of 6 not-stress units: MIT9313 growth on alternative nitrogen sources, carried by urea (1.6 × 10⁻⁹). The one-sided Fisher test gave p = 0.12, so by the pre-specified rule the reading is **a broad response, with stress selectivity not shown** (Fig. 1).

![Fig. 1. Calls for the hli gene set in every target unit and every MED4 unit, and how many stress and not-stress units had hli called up. (a) One row per unit, labelled strain · condition. - Target strains: 20 units in six strains. They are grouped into stress units (8 testable, 1 not testable), not-stress units (6) and unclear units (5). Unclear units were corrected together with the others but enter no reading. - MED4 reference: below a heavy divider, 13 units: stress (9; 8 testable up, constant dark testable down only), not stress (2) and unclear (2). MED4 q values come from MED4's own Benjamini–Hochberg family (12 units testable up, 11 testable down), not from the target family. - For stress units, the stress kind is given. Bars show −log10 of the Benjamini–Hochberg corrected unit q value for the hli set, signed by direction: up to the right, down to the left. - Orange and blue bars are called (q < 0.05); grey bars are not called. A unit with q = 1 has no bar. - Dashed lines mark q = 0.05 on each side. "n.t." marks a direction that was not testable. - The axis is cut at 15; the one longer bar (NATL2A coculture, down) is printed with its q value. The right-hand column gives the call for the ribosomal-protein set in the same unit, for target and MED4 units alike: "down" (called down, q < 0.05), "–" (not called down) or "n.t." (not testable down). MIT0604 UV and mitomycin C were removed by the stress-marker check, so that unit has no calls. (b) Units testable in the up direction, split into hli called up (orange) and not called up (grey). - Target strains: stress 5 of 8, not stress 1 of 6. The one-sided Fisher's exact test on this 2 × 2 table gave p = 0.12. - MED4 reference: stress 5 of 8, not stress 2 of 2. No test was made, because fewer than 3 not-stress units were testable up; by the pre-specified rule the MED4 reading is "broad response, stress selectivity not testable".](analysis/figures/paper/fig1.png)

The margins are narrow on both sides:
- **The kind count.** Four kinds against a threshold of three, and salt and plastic each had two units, so two chances to count as up. The darkness unit was mixed: up after 1 h and 13 h of darkness, down after 5 h (Fig. 2). The salt call rests on one time point in one of two strains.
- **The not-stress side.** Without the urea unit, the Fisher test would give p = 0.028; with one more stress unit induced, p = 0.051. These figures are exploratory and not part of the rule.
- **Strain and kind.** Five of the seven kinds were measured in a single strain, so kind and strain cannot be separated. The test is weak: it has few units (8 against 6, 4 of the not-stress units in MIT9313).

![Fig. 2. The time points under each stress-unit call: the share of hli genes changed at each kept time point, in the 8 testable target stress units and the 9 MED4 stress units with a testable direction. Layout. One panel per unit. - The target block comes first. Its first row holds the 5 units with hli called up (salt, darkness, nitrogen, plastic leachate × 2) and its second row the 3 not called up. - The MED4 block follows below a heavy divider. Its first row holds the 5 units called up (two low-N starvations, nitrogen deprivation, iron, CO₂ limitation) and its second row the 4 not called up. MED4 constant dark is testable only down, at one time point (8.5 h), and is marked "up n.t.". - The panel title gives the unit and its call with the corrected q value. NATL2A extended darkness was called both up and down; MED4 q values are from MED4's own correction family. Bars. Each bar gives the number of hli genes changed at that time point as a share of the hli genes in the background: up above zero in orange, down below zero in blue. - n is printed under each panel and differs between strains: 9 to 41 in the target strains, 15 to 23 in MED4. One gene is 1/n of the bar scale, so heights are not comparable across panels with different n. - Platforms. - Target: MIT9313 values (nitrogen deprivation, iron starvation, phosphate starvation) are from microarrays; the other five target units (AS9601, MIT9312, NATL1A, NATL2A) are from RNA-seq. - MED4 microarrays: nitrogen deprivation, iron starvation and CO₂ limitation. - MED4 RNA-seq: the two low-N starvations, low-salinity acclimation, constant dark, extended darkness and extended light. - A testable time point with no hli gene changed is drawn as a grey tick at zero (e.g. MIT9313 phosphate starvation). - An asterisk marks a time point and direction with p < 0.05 in the per-time-point hli set test (uncorrected). - "n.t." marks a direction not testable at that time point. Time points. Time points follow the order of each experiment. - Two-experiment units are shown side by side: - the plastic-leachate units: HDPE, 120 min; PVC, 90 min; - MED4 CO₂ limitation: low CO₂ with or without O₂, each the maximum across 70 min to 24 h. - Darkness time points are hours into extended darkness; MED4 low-N time points are days. - Time points at which neither direction was testable are not shown: MIT9313 iron starvation 28 h; MIT9313 nitrogen deprivation 3 h; MED4 nitrogen deprivation 3 h; MED4 constant dark 1.5, 2.5 and 4.5 h. - In total 34 time points are shown (15 target, 19 MED4).](analysis/figures/paper/fig2.png)

Among unclear units, which are corrected with the rest but enter no reading, *hli* was induced in MIT9313 high-density coculture (9.7 × 10⁻⁴) and the NATL2A dark-tolerant line (3.5 × 10⁻³). It was reduced in four: MIT9312 elevated CO₂, MIT9313 iron re-addition (an approximate test), NATL2A coculture (2.0 × 10⁻³⁷) and the NATL2A dark-tolerant line (5.1 × 10⁻⁶, so mixed). It was also reduced in one not-stress unit (MIT9313 low-density coculture, 0.047). Ribosomal proteins were reduced in the same unit as an *hli* induction under MIT9313 nitrogen deprivation and NATL2A darkness, but not under salt or plastic leachate (Fig. 1a, right column).

MED4, analysed with the same rules as a reference that does not count, showed *hli* induced in five of its stress units (CO₂ limitation, iron, nitrogen and both low-N starvations) and in two not-stress units. With only two testable not-stress units, its reading is a broad response with stress selectivity not testable (Fig. 1, MED4 block; Fig. 2, lower panels).

**Sensitivity checks.** No up call in the reading was lost:
- **Gene blocks.** Collapsing blocks removed one induction, MIT9313 high-density coculture (an unclear unit; corrected p 9.7 × 10⁻⁴ → 0.052). The AS9601 salt call weakened to 0.027 but held.
- **Kind-B genes and identical copies.** Neither changed any call.
- **NATL2A darkness.** Read from the axenic experiment, the darkness unit was induced (4.2 × 10⁻¹⁴) but not reduced, so the darkness reduction did not hold there.
- **MIT9313 approximate tests.** None of the four pre-registered units was called under the genome background, so over-calling could not affect the reading. Phosphate starvation stayed uncalled on the array background. One other approximate MIT9313 test does carry a call, the reduction under iron re-addition (unclear, outside the reading), and it could not be re-checked.
- **NATL2A control light state.** The knowledge graph does not record whether the diel control was in light or dark at each sampled time, so the mixed darkness pattern cannot be checked against it.

### Gene-level description

Across the five scored strains, Prochlorococcus-only *hli* genes scored higher than shared ones: the mean difference was 0.31, against −0.014 for all other Cyanorak-grouped genes (Fig. 3; Supplementary Table S5). This average is driven by two strains that each have one stress unit with one or two time points: AS9601 (difference 0.65; salt, one time point) and MIT9312 (0.60; plastic, two). The other strains differed less: MIT9313 0.15, NATL2A 0.12 and NATL1A 0.03.

![Fig. 3. Gene scores of Prochlorococcus-only and shared hli genes in each strain, the difference between them set against the same difference for the rest of the genome, and the hli ortholog groups strain by strain. (a) Mean gene scores. For each of the five target strains with a testable stress unit, and for MED4 below a divider: - Encoding: the filled circle is the mean gene score of Prochlorococcus-only hli genes, the open circle the mean of shared hli genes. Small grey points are single genes, with vertical jitter: Prochlorococcus-only genes above the row, shared genes below it. - Score: the share of kept time points at which the gene was called up in each testable stress unit of its strain, averaged over those units with equal weight. - Genes (Prochlorococcus-only, shared): AS9601 17, 4; MIT9312 20, 4; MIT9313 5, 4; NATL1A 37, 4; NATL2A 33, 4; MED4 19, 4. Genes without a Cyanorak group are left out. - Annotation: under each strain name, the stress kinds of its units and the number of kept time points. MED4 has 9 stress units of 6 kinds (salt, darkness, nitrogen, iron, CO₂ limitation, more light) and 19 time points. - Overlaps: in NATL1A the two means overlap (0.027 and 0); single genes with the same score overlap. - MED4 constant dark: MED4 constant dark is included under the either-direction rule although up was not testable there; it contributes an up-share of 0 to every MED4 gene (without it the MED4 means are 0.289 and 0.117, difference 0.172). (b) Difference in mean score. The difference (Prochlorococcus-only − shared) for hli genes (filled circle) and for all other genes in a Cyanorak group in the same strain (genome, open triangle). - Shown per target strain, as the average over the five target strains with equal weight, and for MED4 below a divider. - The averages are printed (hli 0.31, genome −0.014). MED4 is not included in the 5-strain average. - In NATL1A the two markers overlap (hli 0.027, genome 0.021). - No p-values were computed for this figure. (c) The hli Cyanorak ortholog groups. One row per group (22 groups), plus one row for hli genes without a Cyanorak group. - Row order: - first the 4 groups shared with Synechococcus/Cyanobium; - then the Prochlorococcus-only groups, ordered by the number of the 9 Prochlorococcus strains in this analysis that carry the group, then by gene count; - then the ungrouped genes. - Columns: - the five target strains; - MED4 after a divider; - after a second divider, Synechococcus WH8102 and CC9311. - Dots: - Size: dot area is proportional to the number of copies of the group in that strain (1 to 7). - Fill: the mean gene score of those copies, on a sequential violet scale from 0 (lightest) to 1. Every dot is outlined so that a score of 0 stays visible. - Blank: the strain has no gene in the group. - Right-hand columns: the number of the 9 Prochlorococcus strains in this analysis carrying the group (including MIT0604, MIT9301 and MIT9303, which have no scores), and the core or accessory label where the data give one ("–" where they give none). - "no group" row: dot size is the number of ungrouped hli genes in the strain. Its Prochlorococcus strains count (3 of 9) includes MIT0604, which has no score. - Synechococcus (reference): shown as a reference that counts toward nothing, and only for the 4 shared groups, the only ones in which its genes are in the data. Its Synechococcus/Cyanobium-only hli groups were not followed in this analysis. - WH8102: scored with the same score definition on its one stress unit, phosphorus stress (one microarray experiment, 2 time points): 0.5 for its CK_00000050 gene (up at one time point, down at the other) and 0 for its other three genes. The scores are in `analysis/data/synechococcus_reference_scores.csv`. - CC9311: has no stress experiment (only elevated CO₂, an unclear unit), so its dots are drawn as open outlines sized by copy number, with no score: 5 copies in CK_00000050 and 1 in each other shared group.](analysis/figures/paper/fig3.png)

Within each strain the shared side is four single-copy genes, and 15 of these 20 scored 0; the highest was 0.5 (MIT9312, CK_00001313). Fig. 3c shows the scores by ortholog group, with MED4 and two Synechococcus strains as references. In MED4, 3 of the 4 shared genes scored above 0 (at most 0.19). In Synechococcus WH8102, scored from its one phosphorus-stress experiment (2 time points), one shared gene scored 0.5 (up at the early time point, down at the late one) and three scored 0; CC9311 has no stress experiment and is shown by copy number only. Prochlorococcus-only genes are mostly multi-copy and often adjacent, so breadth cannot be separated from copy number. Conserved groups may also be functionally specialised rather than less stress-linked, and near-identical adjacent copies can look alike through cross-hybridisation or shared reads. The genome difference shows the sign and size of the breadth difference for genes in general on a lower base rate; it is not a matched null.

By category:
- **NATL2A.** 32 of 41 genes were induced in at least one stress unit. 27 of them were induced only under darkness, and for 19 of these the gene itself was mixed, up and down at different time points.
- **NATL1A.** 40 of 41 genes were silent at the single time point of its low-salinity experiment.
- **MIT9312 and MIT9313.** MIT9312 had 18 of 25 genes induced and MIT9313 7 of 9.
- **AS9601.** 11 of 21 genes were induced at its single salt time point.

## Discussion

## References

<!-- generated by scripts/build_references.py; copy into paper.md References -->

Data sources (publication metadata from the knowledge graph):

- Dikla Aharonovich, Daniel Sher (2016). Transcriptional response of Prochlorococcus to co-culture with a marine Alteromonas: differences between strains and the involvement of putative infochemicals. *The ISME Journal*. https://doi.org/10.1038/ismej.2016.70
- Sumaya Al-Hosani, Mai M. Oudah, Andreas Henschel, Lina F. Yousef (2015). Global transcriptome analysis of salt acclimated Prochlorococcus AS9601. *Microbiological Research*. https://doi.org/10.1016/j.micres.2015.04.006
- Maya I. Anjur-Dietrich, Katelyn G. Jones, James I. Mullet, Nhi Vo, Kurt G. Castro, Sierra M. Parker, Sallie W. Chisholm (2026). Biofilm formation and dynamics in the marine cyanobacterium Prochlorococcus. *Nature Communications*. https://doi.org/10.1038/s41467-026-77598-7
- Sarah C Bagby, Sallie W Chisholm (2015). Response of Prochlorococcus to varying CO2:O2 ratios. *ISME Journal*. https://doi.org/10.1038/ismej.2015.36
- Marcelo Malisano Barreto Filho, Zhiying Lu, Melissa Walker, J. Jeffrey Morris (2022). Community context and pCO 2 impact the transcriptome of the “helper” bacterium Alteromonas in co-culture with picocyanobacteria. *ISME Communications*. https://doi.org/10.1038/s43705-022-00197-2
- Steven J Biller, Allison Coe, Sallie W Chisholm (2016). Torn apart and reunited: impact of a heterotroph on the transcriptome of Prochlorococcus. *The ISME Journal*. https://doi.org/10.1038/ismej.2016.82
- Steven J. Biller, Allison Coe, Sara E. Roggensack, Sallie W. Chisholm (2018). Heterotroph interactions alter Prochlorococcus transcriptome dynamics during extended periods of darkness. *mSystems*. https://doi.org/10.1128/mSystems.00040-18
- Giovanna Capovilla, Rogier Braakman, Gregory P. Fournier, Thomas Hackl, Julia Schwartzman, Xinda Lu, Alexis Yelton, Krista Longnecker, Melissa C. Kido-Soule, Elaina Thomas, Gretchen Swarr, Alessandro Mongero, Jack G. Payette, Kurt G. Castro, Jacob R. Waldbauer, Elizabeth B. Kujawinska, Otto X. Cordero, Sallie W. Chisholm (2023). Chitin utilization by marine picocyanobacteria and the evolution of a planktonic lifestyle. *Proceedings of the National Academy of Sciences*. https://doi.org/10.1073/pnas.2213271120
- Allison Coe, Rogier Braakman, Steven J. Biller, Aldo Arellano, Christina Bliem, Nhi N. Vo, Konnor von Emster, Elaina Thomas, Michelle DeMers, Claudia Steglich, Jef Huisman, Sallie W. Chisholm (2024). Emergence of metabolic coupling to the heterotroph Alteromonas promotes dark survival in Prochlorococcus. *ISME Communications*. https://doi.org/10.1093/ismeco/ycae131
- Xiaoting Fang, Yaxin Liu, Yao Zhao, Yue Chen, Riyue Liu, Qi-Long Qin, Gang Li, Yu-Zhong Zhang, Wan Chan, Wolfgang R. Hess, Qinglu Zeng (2019). Transcriptomic responses of the marine cyanobacterium Prochlorococcus to viral lysis products. *Environmental Microbiology*. https://doi.org/10.1111/1462-2920.14513
- Thomas Hackl, Raphaël Laurenceau, Markus J. Ankenbrand, Christina Bliem, Zev Cariani, Elaina Thomas, Keven D. Dooley, Aldo A. Arellano, Shane L. Hogle, Paul Berube, Gabriel E. Leventhal, Elaine Luo, John M. Eppley, Ahmed A. Zayed, John Beaulaurier, Ramunas Stepanauskas, Matthew B. Sullivan, Edward F. DeLong, Steven J. Biller, Sallie W. Chisholm (2023). Novel integrative elements and genomic plasticity in ocean ecosystems. *Cell*. https://doi.org/10.1016/j.cell.2022.12.006
- Xiayu He, Huan Liu, Lijuan Long, Junde Dong, Sijun Huang (2022). Acclimation and stress response of Prochlorococcus to low salinity. *Frontiers in Microbiology*. https://doi.org/10.3389/fmicb.2022.1038136
- Gwenn MM Hennon, J Jeffrey Morris, Sheean T Haley, Erik R Zinser, Alexander R Durrant, Elizabeth Entwistle, Terje Dokland, Sonya T Dyhrman (2018). The impact of elevated CO 2 on Prochlorococcus and microbial interactions with ‘helper’ bacterium Alteromonas. *The ISME Journal*. https://doi.org/10.1038/ismej.2017.189
- Zachary Johnson, Natalie C. Sadler, Marci R. Garcia, Xiaolu Li, Jordan Rozum, Lindsey Anderson, Tong Zhang, Song Feng, Wei-Jun Qian, Margaret S. Cheung, Pavlo Bohutskyi (2026). Extreme genome reduction selectively retains modular regulatory architecture in Prochlorococcus MED4: conserved transcriptional modules reveal core physiological regulatory programs. *bioRxiv*. https://doi.org/10.64898/2026.04.15.718746
- Adam C. Martiny, Maureen L. Coleman, Sallie W. Chisholm (2006). Phosphate acquisition genes in Prochlorococcus ecotypes: Evidence for genome-wide adaptation. *PNAS*. https://doi.org/10.1073/pnas.0601301103
- Claudia Steglich, Matthias Futschik, Trent Rector, Robert Steen, Sallie W. Chisholm (2006). Genome-Wide Analysis of Light Sensing in Prochlorococcus. *Journal of Bacteriology*. https://doi.org/10.1128/JB.01097-06
- Vera Tai, Ian T. Paulsen, Katherine Phillippy, D. Aaron Johnson, Brian Palenik (2009). Whole-genome microarray analyses of Synechococcus–Vibrio interaction. *Environmental Microbiology*. https://doi.org/10.1111/j.1462-2920.2009.01997.x
- Sasha G Tetu, Bianca Brahamsha, Daniel A Johnson, Vera Tai, Katherine Phillippy, Brian Palenik, Ian T Paulsen (2009). Microarray analysis of phosphate regulation in the marine cyanobacterium Synechococcus sp. WH8102. *The ISME Journal*. https://doi.org/10.1038/ismej.2009.31
- Sasha G. Tetu, Indrani Sarker, Verena Schrameyer, Russell Pickford, Liam D.H. Elbourne, Lisa R. Moore, Ian T. Paulsen (2019). Plastic leachates impair growth and oxygen production in Prochlorococcus, the ocean^s most abundant photosynthetic bacteria. *Communications Biology*. https://doi.org/10.1038/s42003-019-0410-x
- Anne W Thompson, Katherine Huang, Mak A Saito, Sallie W Chisholm (2011). Transcriptome response of high- and low-light-adapted Prochlorococcus strains to changing iron availability. *The ISME Journal*. https://doi.org/10.1038/ismej.2011.49
- Luke R. Thompson, Qinglu Zeng, Sallie W. Chisholm (2016). Gene Expression Patterns during Light and Dark Infection of Prochlorococcus by Cyanophage. *PLOS ONE*. https://doi.org/10.1371/journal.pone.0165375
- Andrew C Tolonen, John Aach, Debbie Lindell, Zackary I Johnson, Trent Rector, Robert Steen, George M Church, Sallie W Chisholm (2006). Global gene expression of Prochlorococcus ecotypes in response to changes in nitrogen availability. *Molecular Systems Biology*. https://doi.org/10.1038/msb4100087
- Osnat Weissberg, Dikla Aharonovich, Daniel Sher (2025). Transcriptomic and Proteomic Analysis Reveals Nitrogen Recycling as a Core Mechanism for Prochlorococcus Prolonged Survival. *bioRxiv*. https://doi.org/10.1101/2025.11.24.690089

## Supplementary information

- Table S1. Experiments, roles, units and kept time points (`methods/data/experiments.csv`).
- Table S2. *hli* genes with ortholog group, breadth, copy number and block (`methods/data/hli_set.csv`).
- Table S3. Comparison-set calls per unit (`methods/data/comparison_set_calls.csv`).

- **Supplementary Table S4.** *hli* unit calls, every test with its background and flags (`analysis/data/test_table.csv`, `hli_unit_calls.csv`).
- **Supplementary Table S5.** Gene scores, categories and the Prochlorococcus-only vs shared difference with the genome's (`analysis/data/gene_scores.csv`, `gene_categories.csv`, `breadth_difference.csv`).
