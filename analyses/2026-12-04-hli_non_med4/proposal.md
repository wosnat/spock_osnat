# Proposal: hli genes outside MED4 — part of a general stress response?

**Mode:** control-validated (a test). The method must give the known answer on the controls before the target strains are read; the method is then frozen and the targets are scored once.
**Purpose:** a standalone result for the researcher, and a fresh end-to-end run to check a new release of the template and tools. Nothing from the methods of the earlier MED4 hli analysis (2026-11-16) is reused.
**Whose hypothesis:** prediction 1 is the general idea that hli genes take part in a broad stress response, and is the one test. Prediction 2 is a pattern the earlier MED4 analysis found after seeing its results (exploratory there); here it is described, not tested, because the shared side is only 4 ortholog groups.
**Status:** all five Plan steps agreed; four review passes settled (`proposal_critical_review.md`); simplified at the researcher's request (decision 5.50) — one test, the rest described; review passes 5 and 6 settled (5.51 and clarifications; pass 6: no Blockers, no design change).

## Question

In *Prochlorococcus* strains other than MED4 (with *Synechococcus* described alongside), are the high-light-inducible (hli) genes part of a general stress response, and in which strains and which stresses? Light is treated as one stress among the others: outside MED4 only one strain (NATL2A) has an experiment that changes the light, and only as extended darkness.

## Predictions

1. **hli as a set responds to stress in general.** In Prochlorococcus strains other than MED4, the hli set is over-represented among the genes induced under many kinds of stress, not one or two, and it is induced less often in comparisons that are not stresses.
2. **Prochlorococcus-only hli genes respond more than shared ones** (described, not tested). In Prochlorococcus strains other than MED4, hli genes in ortholog groups found only in Prochlorococcus go up under stress more often than hli genes in groups shared with Synechococcus/Cyanobium.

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

Target strains: the Prochlorococcus strains other than MED4. Six have stress experiments (AS9601, NATL1A, NATL2A, MIT9313, MIT0604, MIT9312); MIT9301 and MIT9303 add not-stress experiments only. **Units:** experiments that share one control count as one unit (plastic HDPE + PVC per strain; MIT0604 UV + mitomycin C; MIT9313 nitrite + urea if they share the ammonium control, checked in methods; the two MIT9313 coculture arms share their axenic control but now sit on different sides). Seven stress kinds: salt, darkness, nitrogen, iron, phosphorus (MIT9313 only), DNA damage, plastic. Synechococcus rows in the table feed only the shared-group heatmaps (see below).

## Approach

1. **Set-level test.** For each strain, experiment, kept time point and direction (up, down), the explorer's gene-set enrichment tool asks whether hli genes are over-represented among the genes the study called significant (Fisher exact test), run with every row returned. Background: the genes listed, for a table that lists every gene; the whole genome, for a table that lists only significant genes (those tests are labelled approximate).
2. **Testable.**
   - A time point is testable in a direction if at least 10 genes genome-wide changed in that direction, and the power floor — the smallest number of hli genes that could reach significance, computed from the table size and genome-wide counts only — is no larger than the number of hli genes in its background.
   - An experiment that fails its marker check is removed from its unit. A unit (experiments sharing one control) is testable in a direction if any remaining experiment has a testable time point in that direction. A kind is testable if at least one of its units is. The two MIT9313 coculture arms are separate units (one not stress, one unclear); NATL2A axenic darkness is not a unit and is read only in the sensitivity check.
   - The testable units are set by hli and used for every gene set. Untestable units are removed before any combining or correction and leave every count; they stay as heatmap columns marked "not testable".
3. **Combining and correcting** (per gene set and direction). From the raw time-point p-values (not the tool's adjusted ones): Simes over an experiment's testable time points, then Simes over the experiments of a unit, gives the unit p. Benjamini–Hochberg over every testable target unit — stress, not stress and unclear — gives the unit call: "up" at corrected p < 0.05. This is the only correction. MED4 is corrected in its own family the same way. "Up at k of n time points" is shown beside each call.
4. **Kind call.** A stress kind is "up" if at least one of its testable units is called up. Salt and plastic have two units each (in different strains) and so two chances; this is stated with the result.
5. **Gene level.** Each hli gene's call (up / down / unchanged / not measured) at every kept time point. A gene absent from a table that lists every gene is "not measured"; absent from a table that lists only significant genes, it is "not significant" and counts as measured. A time point is kept for gene-level calls if either direction is testable; for gene-level use (scores, categories, heatmap cells) a unit counts as testable if it is testable in either direction. Down counts as "not up" in every reading; down calls are shown.
6. **Comparison sets**, tested exactly like hli: chaperones, oxidative-stress genes, photosystem II, ribosomal proteins (Cyanorak categories in the Cyanorak strains; chaperones by gene name where Cyanorak is absent).
7. **Block check** (decision 5.51): hli copies often sit side by side and may be switched on together. An hli **block** is a run of hli genes with at most 3 other genes between neighbours, by the gene order the explorer's gene-neighbour tool returns (all gene types it lists; no joining across contigs or across the origin); the block file is written in methods, before any data are read. For every unit called up (mixed units included; up direction only; the MED4 light-onset control is not block-checked), hli's test is re-run with each hli block counted as one gene — this also counts near-identical neighbouring copies once. Only hli blocks are collapsed; all other genes stay as they are. A block is in the background if any member is (in tables that list only significant genes, the background is the genome with each hli block counted as one gene) and is up if any member is up. The re-run repeats steps 1–3 for that unit on the same testable time points; the call is lost if the unit's new p, put in place of its original p with all other units unchanged, is no longer below 0.05 after Benjamini–Hochberg. A lost call carries the flag "could be a single gene block"; the flag does not change the call.
8. **Sensitivity checks** (do not change a call): hli set with the six kind-B genes added; identical hli copies that are not neighbours counted once, on the MIT9313 microarrays and in the RNA-seq strains (where reads shared between near-identical copies may be lost); NATL2A darkness read from the axenic experiment.

## Controls

| Control | Kind | Expected result | If it fails |
|---|---|---|---|
| MED4 light onset: blue, red, white 13 and white 55 µmol photons m⁻² s⁻¹ vs dark (one study, shared dark control) | positive, known answer; checks the pipeline | read per condition, outside the unit rule: Simes over time points, Benjamini–Hochberg over the 4 conditions; hli up in at least 3 of the 4 | fewer than 3 testable, or fewer than 3 up: the method cannot be trusted and nothing else is read |
| Stress markers in their own experiments: nitrogen (glnA, glnB, amt, ntcA, glsF, pipX, urtA) in MIT9313 nitrogen; iron (isiB / idiA) in MIT9313 iron; phosphate (pst / pho) in MIT9313 and WH8102 phosphorus; DNA repair (recA, lexA, umuC/D, recN) in MIT0604 UV and mitomycin C | positive, per experiment | at least half of the experiment's markers called up at one or more kept time points (iron: 1 of 2) | that experiment is removed from its unit ("uninterpretable"), not read as "no" |
| Salt, darkness and plastic experiments | — | no marker exists | flagged "no marker check" |
| Ribosomal proteins | negative | not up under stress (down where growth slows) — an expectation from general knowledge, not a KG known answer | if called up in at least as many testable stress units as hli, the hli reading carries the flag "possibly growth-linked" |
| Chaperones, oxidative stress | comparison | up under some stresses | — |
| Photosystem II | comparison | down in darkness and under nutrient stress | — |

## Decision rule (prediction 1 — the test)

Target Prochlorococcus strains only; MED4 and Synechococcus do not count. Readings, in order:
1. Fewer than 4 of the 7 kinds testable → **"too little data"**.
2. No kind up → **"not induced"**.
3. Up in fewer than half of the testable kinds → **"stress-specific"**, the kinds named.
4. Otherwise, if fewer than 3 not-stress units are testable → **"broad response, stress selectivity not testable"**. Otherwise a one-sided Fisher test on testable units with hli up, stress vs not stress: p < 0.05 → **"general stress response"**; otherwise → **"broad response, stress selectivity not shown"**. With about 9 stress and 6–7 not-stress units, 4–5 of them MIT9313, the test is weak; this is stated up front.

- Every kind is named "kind (strain)": kind and strain cannot be separated.
- For DNA damage, the experiment that carried the call (UV, which is also light, or mitomycin C) is named.
- A unit with both a unit-level up call and a unit-level down call counts as up and is listed with the flag "mixed".
- Unclear units are in the correction but in no reading. Per-strain results are shown for every strain.

## Described part (not tested): breadth, ortholog groups, gene categories

Fixed before any target data are seen; shown with no p-values.

**Gene score.** For each testable stress unit, the share of the unit's kept time points at which the study called the gene up; averaged over the gene's testable stress units, each unit weighing the same. Not-measured units are left out; axenic darkness is left out. A strain with no testable stress unit has no scores. Each gene's down-share (the same, for down calls) is shown beside its score (decision 5.51).

**Prochlorococcus-only vs shared (prediction 2, described).** No verdict on prediction 2 is given; the numbers are reported, not judged against a threshold. In the six strains with stress experiments (24 shared genes in 4 groups, 123 Prochlorococcus-only genes in 18 groups):
- per strain, the mean score of Prochlorococcus-only genes minus that of shared genes, and the average of the strain differences (each strain weighing the same; NATL1A and NATL2A hold 70 of the 123 Prochlorococcus-only genes);
- each of the 4 shared groups on its own; Prochlorococcus-only groups split into core (in all six strains: 3 groups, 37 genes) and accessory (15 groups, 86 genes);
- the genome's own difference per strain: the same score for every non-hli gene in a Cyanorak group, labelled the same way (372–727 Prochlorococcus-only and 1,554–2,106 shared genes per strain), so hli's difference can be read against genes in general.
- Genes not in a Cyanorak group (6 hli genes: NATL2A 4, MIT9312 1, MIT0604 1) are left out.
- Read with: the shared side is effectively 4 observations; breadth and copy number cannot be separated; conserved groups may be functionally specialised rather than less stress-linked.

**One heatmap per hli ortholog group** for the 13 groups with at least 5 target genes (9 Prochlorococcus-only, the 4 shared); the 9 smaller groups and the 6 ungrouped hli genes share one panel. Rows: the group's genes by strain, then MIT9301 and MIT9303 (not-stress rows), MED4, and Synechococcus for the 4 shared groups. Columns: units in stress (by kind) / unclear / not-stress blocks. Each cell is one unit, by these rules in order over its kept time points where the gene is measured: "mixed" if up at one and down at another; else "up" if up at any; else "down" if down at any; else "not changed"; "not measured" if measured at none; "not testable" for untestable units; blank where the strain has no such experiment. Whether a group's genes behave alike is read by eye.

**Gene categories** (decision 5.51). Strains with no testable stress unit (MIT9301, MIT9303) get no category. Each hli gene is "not measured" (in all of its strain's testable stress units); "silent" (measured, never up, down or mixed); "up" (up or mixed in at least one); or "down only" (down in at least one, never up or mixed). "Up" genes are also split into several-stress vs one-stress where a strain has more than one stress kind (MIT9313, NATL2A, MED4), and stress-only vs also up without stress where there are enough not-stress units (MIT9313, MED4).

Limits stated beside this part: only salt, phosphorus and plastic were measured in more than one strain; copies of one group in one strain are often near-identical and adjacent (cross-hybridisation, shared reads, co-transcription can make them look alike); not-stress data come almost only from MIT9313, which has one gene in most groups, and "stress-only" there partly reflects its small significant-only not-stress tables.

## MED4 as a reference

MED4 runs through exactly the same rules, as a reference beside the target strains in the test and in the described part. It does not count: its results were seen in the earlier analysis, and the responder / quiet split was found in it. It is labelled "reference, already seen" everywhere. Its comparison with the earlier analysis is a check of the new stack. MED4 experiments: light onset (the known answer; green and DCMU reported beside it); stress — nitrogen deprivation (microarray, same time-point rule), low-N starvation axenic and in coculture (the pooled "days 60+89" dropped as a duplicate), iron starvation, CO2 limitation with and without O2, low salinity, extended darkness, constant dark vs light (uninfected), extended light; not stress — urea, cyanate, coculture vs axenic day 11; unclear — iron re-added, air vs time 0; dropped — phage (3), phosphate (34-gene table), the top-50%-by-expression N-depleted table, coculture vs Pro99 2016 (direction unclear), ambient CO2 without O2 (4 genes), coculture day 18 (living vs dying culture). CO2 limitation and extended light exist only in MED4 and are marked so.

## Synechococcus

Synechococcus appears only as rows in the heatmaps of the 4 shared ortholog groups, using its experiments in the design table (WH8102 phosphorus; CO2 and phoB/phoR as unclear; cocultures as not stress), labelled "described". Its cells follow the same testability rules and show gene calls only (no set calls, no correction). It counts toward nothing. Phage experiments stay dropped.

## Run order

1. **Methods:** build the hli set and the comparison and marker sets and the hli blocks per strain as data files; label each hli gene (breadth, copy number, group); freeze the experiment list, units and time points; compute the power floor; run the controls (MED4 light onset, markers, ribosomal proteins). Controls must pass before step 2.
2. **Analysis:** score the target strains once (prediction 1); the described part; MED4 beside them; sensitivity checks.
3. **Evaluation:** the reading against the decision rule; comparison with the studies in the KG that discuss hli; MED4 against the earlier analysis.

## Deliverables

1. Heatmap: every hli gene × unit, per strain, grouped stress / not stress / unclear, with each gene's breadth and copy label; a band above with the unit calls for hli and the comparison sets.
2. Table of every test with its background, flags (approximate, not testable, uninterpretable, no marker check, mixed, could be a single gene block) and unit calls; the power-floor table; the control results; the block check.
3. Summary per stress kind × strain and the prediction-1 reading with its Fisher test.
4. Described part: Prochlorococcus-only vs shared scores with the genome's own difference; one heatmap per ortholog group; gene categories (MED4 included).
5. MED4 reference vs the earlier MED4 analysis.

## Known limits

- Outside MED4 the only light change is darkness in one low-light strain; "light" cannot be weighed against the other stresses.
- Stress kind and strain cannot be separated: most kinds were measured in one strain, and MIT9313 carries three; the stress vs not-stress comparison rests mostly on MIT9313.
- Several tables list only significant genes; their tests treat the genome as background and are approximate.
- All stresses were applied in the light; a stress-induced hli rise cannot be separated from a light-use imbalance the stress causes.
- Synechococcus has one usable stress experiment, so it is only shown; the three strains outside Cyanorak have only coculture experiments and are not used.
- Almost all of these data are published; the result tests the prediction on data not looked at for this question, not new experiments.
