# Proposal: hli genes outside MED4 — part of a general stress response?

**Mode:** control-validated (a test). The method must give the known answer on the controls before the target strains are read; the method is then frozen and the targets are scored once.
**Purpose:** a standalone result for the researcher, and a fresh end-to-end run to check a new release of the template and tools. Nothing from the methods of the earlier MED4 hli analysis (2026-11-16) is reused.
**Whose hypothesis:** prediction 1 is the general idea that hli genes take part in a broad stress response; prediction 2 is a pattern the earlier MED4 analysis found after seeing its results (exploratory there), tested here on strains it never looked at.
**Status:** all five Plan steps agreed (see `decisions_log.md`); review pass 1 (R1–R16) settled in decisions 5.26–5.35 and the clarifications below; a described part on gene categories and ortholog groups added (5.36); delta review pass 2 (D1–D13) settled in decisions 5.38–5.45; prediction-2 references added; delta review pass 3 (E1–E11) settled in decisions 5.46–5.48 and the clarifications; delta review pass 4 (F1–F11, no Blockers) settled in decision 5.49 and the clarifications.

## Question

In *Prochlorococcus* strains other than MED4 (with *Synechococcus* described alongside), are the high-light-inducible (hli) genes part of a general stress response, and in which strains and which stresses? Light is treated as one stress among the others: outside MED4 only one strain (NATL2A) has an experiment that changes the light, and only as extended darkness.

## Predictions

1. **hli as a set responds to stress in general.** In Prochlorococcus strains other than MED4, the hli set is over-represented among the genes induced under many kinds of stress, not one or two, and it is induced less often in comparisons that are not stresses.
2. **Prochlorococcus-only hli genes respond more than shared ones.** In Prochlorococcus strains other than MED4, hli genes in ortholog groups found only in Prochlorococcus go up under stress more often than hli genes in groups shared with Synechococcus/Cyanobium.

## What the KG holds

### hli genes

The hli set is built from three routes that agree closely: the 36 curated Cyanorak ortholog groups named "high light inducible protein" (4 of them "possible/putative"), a search of gene names and products, and eggNOG ortholog groups at the Cyanobacteria level that hold known hli genes or are named hli. Excluded: relatives of the same protein family with other roles — ferrochelatase (the ~390-amino-acid enzyme with an hli-like tail), the Prochlorococcus light-harvesting proteins, CP43, IsiA and Psb34. Added after checks: five genes carrying the chlorophyll a/b-binding domain in an eggNOG hli group or with the hli-type domain; a 54-amino-acid PCC 7942 gene annotated "ferrochelatase" that carries both hli-type domains; four 35-amino-acid genes with a close hli motif that sit inside hli gene blocks (MIT9312 1, NATL2A 3). Six further short genes with a looser motif and no hli neighbours ("kind B") stay out and are tried only as a sensitivity check.

| Strain | hli genes | Prochlorococcus-only groups | Shared groups |
|---|---|---|---|
| NATL2A | 41 | 33 (+4 not in a Cyanorak group) | 4 |
| NATL1A | 41 | 37 | 4 |
| MIT9312 | 25 | 20 (+1) | 4 |
| AS9601 | 21 | 17 | 4 |
| MIT0604 | 16 | 11 (+1) | 4 |
| MIT9301 | 16 | 12 | 4 |
| MIT9313 | 9 | 5 | 4 |
| MIT9303 | 9 | 5 | 4 |
| CC9311 | 16 | 8 Synechococcus/Cyanobium-only | 8 shared with Prochlorococcus |
| WH7803 / WH8102 / WH8109 | 9 / 8 / 8 | 5 / 4 / 4 Synechococcus/Cyanobium-only | 4 / 4 / 4 shared with Prochlorococcus |
| PCC 7002 / PCC 7942 / UTEX 2973 | 5 / 6 / 6 | — | not in Cyanorak |
| *MED4 (reference)* | *23* | *19* | *4* |

Every Prochlorococcus strain has exactly four hli genes in groups shared with Synechococcus/Cyanobium, all single-copy; the marine Synechococcus carry the same four conserved groups (single-copy except one group with five copies in CC9311) plus their own Synechococcus/Cyanobium-only groups; most Prochlorococcus-only genes have a second copy in the same group. Group breadth and copy number cannot be separated in these data.

### Experiments

Transcriptome experiments only (RNA-seq and microarray); each study's own significance calls are used as published. Phage infection experiments are dropped (almost no genes go up and 85–92% of the genome goes down), as are tables that hold an author-picked gene list leaving hli out by design (NATL2A phosphorus, WH8102 ptrA mutant) and experiments without a usable expression table (MIT9301 temperature, MIT9313 TSS map, MIT0604 mitomycin C vs UV).

**Design comparability — one row per experiment** (from the KG's design notes unless marked)

| Strain | Experiment | Role | Compared against | Platform / table | What it can and cannot show |
|---|---|---|---|---|---|
| AS9601 | 5% salt vs 3.8% | stress: salt | acclimated control, both exponential, sampled on different days | RNA-seq, all genes | a steady-state salt response; no marker check |
| NATL1A | 28 vs 34 psu | stress: salt | normal-salinity control (matching not detailed) | RNA-seq, all genes | low-salinity acclimation; no marker check |
| NATL2A | extended darkness, in coculture with Alteromonas | stress: darkness (main reading) | light–dark cycle arm split from the same bottles, sampled together | RNA-seq, genes significant at any time (3 time points) | darkness response; no marker check |
| NATL2A | extended darkness, axenic | stress: darkness (caveated) | as above | RNA-seq, as above; KG caveat: dark libraries lost most transcripts | read beside the coculture version only |
| MIT9313 | nitrogen deprivation | stress: nitrogen | N-replete, sampled in parallel; 0 h (just after resuspension) and 24 h (compared with a 12 h control) dropped | microarray, all genes (3, 6, 12, 48 h kept) | nitrogen markers available |
| MIT9313 | iron starvation | stress: iron | iron-replete control | microarray, genes significant at any time (97 genes, 3 time points) | small table; iron markers available |
| MIT9313 | phosphate starvation | stress: phosphorus | P-replete control | microarray, genes significant at 24 h → 24 h only | phosphate markers available |
| WH8102 | early and late phosphate stress | stress: phosphorus | one mid-log P-replete reference for both points | microarray, significant genes only | late point mixes phosphorus stress with growth arrest |
| MIT0604 | UV shock (+1 h) | stress: DNA damage | untreated parallel cultures (harvest time not stated) | RNA-seq, all genes | DNA-repair markers; UV is also light |
| MIT0604 | mitomycin C (2 h) | stress: DNA damage | untreated parallel cultures; probably the same controls as UV | RNA-seq, all genes | counts with UV as one kind |
| MIT9312, NATL2A | HDPE and PVC plastic leachate | stress: plastic | one shared no-leachate control per strain | RNA-seq, genes significant for either leachate | HDPE and PVC are not independent; one kind |
| MIT9313 | nitrite or urea as sole N source | not stress | ammonium, both acclimated in exponential growth | microarray, all genes | — |
| MIT9313 | coculture with Alteromonas, low-density inoculum | not stress | axenic | RNA-seq, all genes; KG caveat: fold changes inflated at low counts | — |
| MIT9313 | coculture with Alteromonas, high-density (5×10^6) inoculum | unclear | axenic (shared with the low-density arm) | as above | its paper reports growth inhibition and stress genes up; reported apart |
| MIT9313, MIT9303 | chitosan addition | not stress | untreated | RNA-seq, significant genes only; same caveat | small tables (25, 73 genes) |
| MIT9313 | viral organic matter (cell-free lysate) | not stress | growth medium | RNA-seq, genes significant at any time (9 time points) | — |
| MIT9301 | free-living vs biofilm | not stress | biofilm | RNA-seq, significant genes only; same caveat | — |
| NATL2A | coculture with Alteromonas | unclear | axenic bottles from the same starter, sampled together; −12 h (before Alteromonas was added) dropped | RNA-seq, genes significant at any time | its paper reports reduced stress (hli down); reported apart |
| NATL2A | dark-tolerant line vs parent, light–dark cycle | unclear | parental coculture | RNA-seq, genes significant at any time (7 time points) | a stress-selected, phase-shifted line; reported apart |
| WH8102 | coculture with *Vibrio* | not stress | monoculture | microarray, significant genes only | — |
| PCC 7002 | coculture (bicarbonate, lactate) vs axenic; bicarbonate vs lactate coculture | not stress | successive steady states of one chemostat | RNA-seq, significant genes only | — |
| PCC 7942, UTEX 2973 | coculture with a sucrose-consuming heterotroph | not stress | axenic | RNA-seq (all genes / significant only) | — |
| MIT9312, CC9311, WH8102 | elevated CO2 (800 vs 400 ppm) | unclear | acclimated ambient-CO2 cultures | RNA-seq, significant genes only; KG: "adjusted" p-values are unadjusted | a mild future-ocean level, not limitation; reported apart |
| MIT9313 | iron re-added | unclear | the same cultures before re-addition | microarray | relief from stress; reported apart |
| WH8102 | phoB, phoR knockouts | unclear | wild type, P-replete | microarray, significant genes only | a genetic change; reported apart |

Target strains: the Prochlorococcus strains other than MED4. Six have stress experiments (AS9601, NATL1A, NATL2A, MIT9313, MIT0604, MIT9312); MIT9301 and MIT9303 add not-stress experiments only. **Units:** experiments that share one control count as one unit (plastic HDPE + PVC per strain; MIT0604 UV + mitomycin C; MIT9313 nitrite + urea if they share the ammonium control, checked in methods; the two MIT9313 coculture arms share their axenic control but now sit on different sides). Seven stress kinds: salt, darkness, nitrogen, iron, phosphorus (MIT9313 only), DNA damage, plastic. Synechococcus is a described column (see below); its only stress experiment, WH8102 phosphorus, does not count toward the predictions.

## Approach

1. **Set-level test.** For each strain, experiment, kept time point and direction (up, down), the explorer's gene-set enrichment tool asks whether hli genes are over-represented among the genes the study called significant (Fisher exact test). Background: the genes listed, for a table that lists every gene; the whole genome, for a table that lists only significant genes (those tests are labelled approximate).
2. **Too few changes.** If fewer than 10 genes genome-wide changed in a direction at a time point, that test is "not testable" and the hli genes' own calls are shown instead.
3. **Combining and correcting** (per gene set and direction; decision 5.26). Start from the raw time-point p-values of the enrichment tool (run with every row returned, not only significant ones), not its own adjusted ones.
   - Experiment p: Simes over the experiment's testable time points.
   - Unit p: Simes over the experiments that share one control.
   - **Unit calls:** Benjamini–Hochberg over every kept target unit — stress, not stress and unclear, including axenic darkness — separately for each gene set and direction. A unit is "up" at corrected p < 0.05.
   - **Kind calls:** Simes over a kind's units (kind p), then Benjamini–Hochberg over the testable kinds (at most 7). A kind is "up" at corrected p < 0.05.
   - Unit and kind calls are separate families and can disagree (a kind up with no single unit up, or the reverse). Readings 1–3 of prediction 1 use kind calls; reading 4 uses unit calls.
   - MED4 is corrected in its own family, the same way; Synechococcus too.
   - "Up at k of n time points" is shown beside each call.
   - **Power floor** (decision 5.31): before scoring, for each table, the smallest number of hli genes that could reach significance is computed from the table size and genome-wide counts only, so "not up" can be told from "could not be detected".
   - **Testable** (decisions 5.42, E5): a time point is above the power floor if the floor is no larger than the number of hli genes in its background. A unit is testable for "up" if at least one of its time points passes both the 10-gene rule and the floor, and it passed its marker check (or has no marker). A kind is testable if at least one of its units is. Untestable units, and their p-values, are removed before the Simes steps and before both Benjamini–Hochberg families; they leave every count and both sides of the Fisher test. Testable for "down" is defined the same way with the down direction. A time point is "kept" for gene-level calls if either direction passes; a unit with no kept time point is shown as "not testable" (not "not measured") and stays a heatmap column. The testable units are set by hli and used for every gene set — comparison sets, random sets and random blocks — so all sets are compared over the same units. A strain with no testable stress unit drops out of prediction 2, and its genes are shown as "no testable stress unit".
4. **Gene level.** Each hli gene's call (up / down / unchanged / not measured) in every experiment and time point, and per hli ortholog group across strains. A gene missing from a table is "not measured" or "not significant" according to what absence means in that table. A set or gene called down counts as "not up" in every reading; down calls are shown.
5. **Comparison sets**, tested exactly like hli: chaperones, oxidative-stress genes, photosystem II, ribosomal proteins (Cyanorak categories in the Cyanorak strains; chaperones by gene name where Cyanorak is absent).
6. **Sensitivity checks** (do not change a call): hli set with the six kind-B genes added; identical hli copies counted once, on the MIT9313 microarrays and in the RNA-seq strains (where reads shared between near-identical copies may be lost); NATL2A darkness read from the axenic experiment; fold-change ranking of hli within the tables that list every gene.

## Controls

| Control | Kind | Expected result | If it fails |
|---|---|---|---|
| MED4 light onset: blue, red, white 13 and white 55 µmol photons m⁻² s⁻¹ vs dark (one study, shared dark control) | positive, known answer; checks the pipeline, not sensitivity across studies | read per condition, outside the unit rule (decision 5.40): experiment p (Simes over time points), BH over the 4 conditions; hli up in at least 3 of the 4; fewer than 3 testable → the method cannot be checked and nothing else is read | the method is blind: nothing else is read |
| Stress markers in their own experiments: nitrogen (glnA, glnB, amt, ntcA, glsF, pipX, urtA) in MIT9313 nitrogen; iron (isiB / idiA) in MIT9313 iron; phosphate (pst / pho) in MIT9313 and WH8102 phosphorus; DNA repair (recA, lexA, umuC/D, recN) in MIT0604 UV and mitomycin C | positive, per experiment | at least half of the experiment's markers called up at one or more kept time points (iron: 1 of 2) | that experiment's hli reading is "uninterpretable", not "no" |
| Salt, darkness and plastic experiments | — | no marker exists | need only the 10-gene rule; flagged "no marker check" |
| Random gene sets: 200 per strain, the size of that strain's hli set, drawn from the same background, through the same chain | negative, calibration, judged **before** correction (decision 5.39), per strain and direction, over testable units only | unit p < 0.05 in at most 5% of random-set units | 5–10% in a strain: pass with a flag; any strain above 10%: the test is too loose and the calls are not read until resolved |
| Random blocks of adjacent genes, sized like the strain's hli gene blocks, same chain | negative, clustering, judged as above | unit p < 0.05 at about the random-set rate | above the larger of 2× the random-set rate and 5%, or above 10%: hli calls flagged as possibly a block artefact (tandem copies moving together) |
| Ribosomal proteins | negative | not up under stress (down where growth slows, unchanged otherwise) — an expectation from general knowledge, not a KG known answer | if up under stress as often as hli, the hli reading carries the flag "possibly growth-linked" |
| Chaperones, oxidative stress | comparison | up under some stresses | — |
| Photosystem II | comparison | down in darkness and under nutrient stress | — |

## Decision rules

**Prediction 1** (target Prochlorococcus strains only; MED4 and Synechococcus do not count). Readings in order (decision 5.27):
1. Fewer than 4 of the 7 kinds testable → **"too little data"**.
2. No kind up → **"not induced"**.
3. Up in fewer than half of the testable kinds → **"stress-specific"**, the kinds named.
4. Otherwise, if fewer than 3 not-stress units are testable → **"broad response, stress selectivity not testable"**. Otherwise a one-sided Fisher test on testable units with hli up, stress vs not stress (2×2 of independent units): p < 0.05 → **"general stress response"**; otherwise → **"broad response, stress selectivity not shown"**. With about 9 stress and 6–7 not-stress units this test is weak, and that is stated up front.
- Every kind is named "kind (strain)": kind and strain cannot be separated. The reading with MIT9313 is the headline (decision 5.43); reading 4 without MIT9313 (which carries 3 of the 7 kinds, 5 of about 7 not-stress units, and only 9 hli genes) is a robustness label — "holds", "does not hold" or "not testable without MIT9313". It uses the headline's corrected unit calls, with MIT9313 units removed afterwards (no re-correction). Without MIT9313 only about 2 not-stress units remain, so it will read "not testable", and that is expected.
- For DNA damage, the experiment that carried the call (UV, which is also light, or mitomycin C) is named.
- Unclear units (and axenic darkness) are in the correction family but in no share or reading. Per-strain results are shown for every strain.

**Prediction 2** (six Prochlorococcus strains with stress experiments: AS9601, NATL1A, NATL2A, MIT9313, MIT0604, MIT9312; 24 shared vs 123 Prochlorococcus-only genes):
- **Gene score** (decision 5.44): for each testable stress unit, the share of its kept time points (pooled over the unit's experiments) at which the study called the gene up; averaged over the gene's stress units, each unit weighing the same. Axenic darkness and uninterpretable experiments are left out. "Not measured" (as defined in Approach step 4) is left out of the score, not counted as not up.
- **Statistic** (decision 5.32): within each strain, mean score of Prochlorococcus-only genes minus mean score of shared genes; the six strain differences averaged, each strain weighing the same (NATL1A and NATL2A hold 70 of the 123 Prochlorococcus-only genes). A strain whose genes on one side are all "not measured" drops out of the average, in the observed statistic as in every shuffle.
- **p-value** (decision 5.41): from shuffling the "shared" label over whole ortholog groups — the 22 Cyanorak hli groups with genes in the six strains, 4 of them shared; every arrangement (C(22,4) = 7,315) is computed, each group's genes moving together; strains left without a "shared" or a "Prochlorococcus-only" gene in an arrangement drop out of that arrangement's average. One-sided. The gene-level within-strain shuffle (10,000) is reported beside it as nominal and likely too optimistic.
- The shared side is 4 ortholog groups seen in six strains — effectively 4 observations, stated with the result; each shared group is shown on its own.
- **"Supported":** difference > 0 and group-shuffle p < 0.05. **"Reversed":** shared genes higher, p < 0.05 the other way. **Otherwise "no evidence either way"**, reported with the size of the difference.
- **References** (decisions 5.38, 5.46–5.48), the genome's and the multi-copy differences are reported in every case; the outcomes below are read only if "supported" or "reversed". MED4 gets the same references as a reference column:
  - *Genome reference:* every gene in the strain gets the same label (Cyanorak group Prochlorococcus-only vs shared with Synechococcus/Cyanobium; 372–727 Prochlorococcus-only and 1,554–2,106 shared genes per target strain) and the same score over the same testable stress units hli uses; the same averaged per-strain difference is computed with hli genes excluded (decision 5.49), as in the random pool. hli's difference is set against 1,000 random sets drawn within each strain from genes in Cyanorak groups, hli excluded: the Prochlorococcus-only side as whole Prochlorococcus-only ortholog groups, as many groups as hli has with at least one scored gene in that strain (decision 5.49: the group count is matched, the gene count is not — drawn gene counts are reported; unscored genes in a drawn group are dropped); the shared side as 4 genes from shared groups that are single-copy in that strain. The Prochlorococcus-only mean is gene-weighted in hli and in the random sets alike. Each replicate draws in every strain and is averaged as hli's statistic, with the same drop-out rule. Caveat: few non-hli Prochlorococcus-only groups have several copies, so the random sets mostly lack hli's copy-to-copy correlation; matching the group count gives them about as many independent groups as hli has. Outcomes (decision 5.47):
    - hli's difference above the 95th percentile of the random sets → **"hli-specific"**;
    - otherwise, if the genome's own difference is above 0 and at least half of hli's → **"in line with the genome"**;
    - otherwise → **"not distinguishable from random genes"**.
    - If "reversed": the same with the lower tail (below the 5th percentile → "hli-specific (reversed)"; the genome's difference below 0 and at least half of hli's in size → "in line with the genome").
  - *Multi-copy reference* (decision 5.46): no random draws. Per strain, one described number: the mean score of the genome's non-hli multi-copy Prochlorococcus-only genes minus the mean score of all its non-hli shared genes, with the gene and group counts beside it (small in AS9601 and MIT9312), shown beside hli's difference. It shows whether multi-copy Prochlorococcus-only genes in general score like hli's; no reading of its own.
- Genes not in a Cyanorak group (6: NATL2A 4, MIT9312 1, MIT0604 1) are left out of this comparison, and of the reference pools.
- Also shown: Prochlorococcus-only groups split into core (in all six strains: 3 groups, 37 genes) and accessory (15 groups, 86 genes).
- Caveats stated with the result: group breadth and copy number cannot be separated; the conserved shared groups may be functionally specialised rather than less stress-linked.

## Described part: gene categories and ortholog groups (not tested)

Decided before any target data are seen (decision 5.36), shown with no p-values:
- **Gene categories.** Each hli gene is "not measured" (as defined in Approach step 4: absent from a table that lists every gene, or missing for a reason the table records; absence from a table that lists only significant genes means "not significant" and the gene counts as measured), "silent" (measured, up in none of its strain's testable stress units) or "active" (up or mixed in at least one). A gene is "not measured" only if it is not measured in all of its strain's testable stress units. Active genes are further split into several-stress vs one-stress (MIT9313 and NATL2A only, the strains with more than one stress kind: MIT9313 3, NATL2A 2) and stress-only vs also up without stress (MIT9313 only). MED4 gets all three splits (decision 5.37).
- **One heatmap per hli ortholog group** for the 13 groups with at least 5 target genes (9 Prochlorococcus-only, the 4 shared); the 9 smaller groups and the 6 hli genes without a Cyanorak group share one panel (the 5 kind-B genes in these strains, and MIT9303's kind-B gene P9303_RS14740, appear only in the sensitivity view). Rows: the group's genes by strain, then MIT9301 and MIT9303 (not-stress rows), MED4, and Synechococcus for the shared groups. Columns: units in stress (by kind) / unclear / not-stress blocks. Cells: the study's call — up, down, not changed, not measured; blank where the strain has no such experiment.
- **Unit cell** (decision 5.45), rules applied in this order over the unit's kept time points where the gene is measured: "mixed" if up at one and down at another (shown as its own value); else "up" if up at any; else "down" if down at any; else "not changed"; "not measured" if measured at none.
- **Agreement**, under each heatmap: for pairs of genes in the same strain, over every heatmap column (stress, unclear and not-stress units) where both are measured and at least one is up, down or mixed, the share where both have the same cell value — pooled over a strain's pair × unit cells, then averaged over strains. Shown for pairs within the group and, beside it, for pairs of the group's genes with hli genes of other groups in the same strain. MED4 has its own line. Strains with one gene in the group give no within-group pairs.
- Limits stated beside it: only salt, phosphorus and plastic were measured in more than one strain; copies of one group in one strain are often near-identical and adjacent (cross-hybridisation, shared reads, co-transcription can make them look alike); not-stress data come almost only from MIT9313, which has one gene in most groups; "stress-only" in MIT9313 partly reflects the small size of its significant-only not-stress tables.

## MED4 as a reference

MED4 runs through exactly the same rules, as a reference column in both predictions. It does not count toward either: its results were seen in the earlier analysis, and the responder / quiet split was found in it. It is labelled "reference, already seen" everywhere. Its comparison with the earlier analysis is a check of the new stack. MED4 experiments: light onset (the known answer; green and DCMU reported beside it); stress — nitrogen deprivation (microarray, same time-point rule), low-N starvation axenic and in coculture (the pooled "days 60+89" dropped as a duplicate), iron starvation, CO2 limitation with and without O2, low salinity, extended darkness, constant dark vs light (uninfected), extended light; not stress — urea, cyanate, coculture vs axenic day 11; unclear — iron re-added, air vs time 0; dropped — phage (3), phosphate (34-gene table), the top-50%-by-expression N-depleted table, coculture vs Pro99 2016 (direction unclear), ambient CO2 without O2 (4 genes), coculture day 18 (living vs dying culture). CO2 limitation and extended light exist only in MED4 and are marked so.

## Synechococcus as a described column

Synechococcus runs through the same rules and appears in the same figures, labelled "described, not tested"; it counts toward neither prediction. Its data: one stress experiment (WH8102 phosphorus, early and late), unclear experiments (elevated CO2 in CC9311 and WH8102; phoB and phoR knockouts) and not-stress cocultures (WH8102, PCC 7002, PCC 7942, UTEX 2973). For prediction 2 it shows the mirror split: hli genes in Synechococcus/Cyanobium-only groups vs those in groups shared with Prochlorococcus. Phage experiments stay dropped, also at the gene level. Comparison sets for the three strains outside Cyanorak: chaperones by gene name only.

## Run order

1. **Methods:** build the hli set and the comparison, marker and random sets per strain as data files; label each hli gene (breadth, copy number); freeze the experiment list and time points; run the controls (MED4 light onset, markers, random sets, ribosomal proteins). Controls must pass before step 2.
2. **Analysis:** score the target strains once, both predictions; MED4 reference beside them; sensitivity checks.
3. **Evaluation:** readings against the decision rules; comparison with the studies in the KG that discuss hli; MED4 reference against the earlier analysis.

## Deliverables

1. Heatmap: every hli gene × experiment and time point, per strain, grouped stress / not stress / unclear, with each gene's breadth and copy label; a band above with the set-level calls for hli and the comparison sets.
2. Table of every test with its background, flags (approximate, not testable, below power floor, uninterpretable, no marker check), unit calls and kind calls; the power-floor table; control results (MED4 light onset per condition, markers, random sets, random blocks, ribosomal proteins).
3. Summary per stress kind × strain: the reading for prediction 1, with the Fisher test (with MIT9313) and the without-MIT9313 label.
4. Prediction 2: gene scores by group and per strain, the averaged per-strain difference with the group-shuffle and gene-shuffle results, each shared group, core vs accessory Prochlorococcus-only groups, the genome reference (with the genome's own difference) and the multi-copy numbers; MED4 beside them.
5. Described part: gene categories and one heatmap per ortholog group with its agreement line (MED4 included).
6. MED4 reference vs the earlier MED4 analysis.

## Known limits

- Outside MED4 the only light change is darkness in one low-light strain; "light" cannot be weighed against the other stresses.
- Synechococcus has one usable stress experiment (WH8102 phosphorus), so it is described, not tested; the three strains outside Cyanorak have only coculture experiments.
- Stress kind and strain cannot be separated: most kinds were measured in one strain, and MIT9313 carries three.
- Several tables list only significant genes; their tests treat the genome as background and are approximate.
- All stresses were applied in the light; a stress-induced hli rise cannot be separated from a light-use imbalance the stress causes.
- Pro-only groups may differ from the shared ones for reasons other than stress response (functional specialisation, copy number, platform effects on near-identical copies).
- Almost all of these data are published; the result tests the predictions on data not looked at for this question, not new experiments.
