# Decisions log: hli genes in non-MED4 strains

The Plan dialog, step by step. Facts tagged [KG] come from knowledge-graph queries.

## Step 1 — the question and its size

**Facts the step relies on**
- [KG] Transcriptome experiments outside MED4 that change light: NATL2A extended darkness vs normal day–night cycle, alone and with Alteromonas (2 experiments, 3 time points each); NATL2A dark-tolerant vs parent co-culture on a day–night cycle (an evolved line, not a light change); MIT0604 UV shock (UV mainly damages DNA). No Synechococcus transcriptome experiment changes light.
- [KG] Non-light stresses outside MED4: nitrogen, iron, phosphorus (MIT9313); phosphorus (NATL2A); salt (AS9601, NATL1A); CO2 (MIT9312); DNA damage (MIT0604); phage and others in Synechococcus; plastic leachate (MIT9312, NATL2A); coculture (MIT9313, NATL2A, Synechococcus).
- [KG] The local development KG (build 2aef5f4f, uncommitted) is in use; this analysis also tests a new release of the template and tools.

| # | Decision | Decided by | Reason |
|---|---|---|---|
| 1.1 | Question: in strains other than MED4, are hli genes tied to light, or do they respond to other stresses too? | researcher | — |
| 1.2 | Mode: a test — the method is checked first on cases with a known answer, then applied to the question | researcher | — |
| 1.3 | Purpose: a fresh end-to-end run to check the new release; nothing from the earlier MED4 hli analysis's methods is reused | researcher | — |
| 1.5 | Question reworded: are hli genes part of a general stress response, and in which strains and which stresses? Light is one stress among the others | researcher | Light experiments are too few outside MED4 for a light-vs-stress contrast |
| 1.6 | Targets: every strain except MED4 with hli genes and a usable transcriptome experiment. MED4 light-onset experiments serve only as the known-answer check of the method | Claude proposed, researcher agreed | Hli induction at light onset in MED4 is the clearest known answer in the KG |
| 1.4 | Folder name 2026-12-04-hli_non_med4 | Claude proposed, researcher agreed | — |

**Open questions**
- None.

## Step 2 — what the KG holds

**Facts the step relies on**
- [KG] 36 curated Cyanorak ortholog groups are named "high light inducible protein" (4 of them "possible" or "putative").
- [KG] 15 cyanobacterial strains other than MED4 have transcriptome experiments (46 experiments). Twelve are in Cyanorak; three freshwater/coastal Synechococcus (PCC 7002, PCC 7942, UTEX 2973) are not, so the ortholog groups give them no hli genes.
- [KG] Searching gene names and products agrees exactly with the ortholog groups in the twelve Cyanorak strains, adds one gene in MIT0604, and finds 4 / 2 / 6 hli genes in PCC 7002 / PCC 7942 / UTEX 2973.
- [KG] The text search also finds genes that are not counted as hli: ferrochelatase, the Prochlorococcus light-harvesting proteins (Pcb), CP43, iron-stress protein IsiA, and Psb34 (annotated "high ligh-induced protein family", a photosystem II assembly protein). It also finds 13 bare "chlorophyll a/b-binding protein" genes outside the groups, mostly newer annotations without old locus tags; whether they are hli is checked in step 4.
- [KG] hli genes per strain (groups + name/product): AS9601 21, MIT0604 16, MIT9301 16, MIT9303 9, MIT9312 24, MIT9313 9, NATL1A 41, NATL2A 37, CC9311 16, WH7803 9, WH8102 8, WH8109 8, PCC 7002 4, PCC 7942 2, UTEX 2973 6.
- [KG] Stresses by strain: salt (AS9601, NATL1A); extended darkness (NATL2A, alone and with Alteromonas); phosphorus (NATL2A, MIT9313, WH8102); nitrogen deprivation and iron starvation (MIT9313); CO2 (MIT9312, CC9311, WH8102); UV and mitomycin C DNA damage (MIT0604); phage infection (WH7803, WH8102, WH8109); plastic leachate (MIT9312, NATL2A). Other comparisons: coculture with a heterotroph (MIT9313, NATL2A, WH8102, PCC 7002, PCC 7942, UTEX 2973), alternative nitrogen sources, iron re-added, added organic matter (chitosan, viral DOM), free-living vs biofilm, phosphate-regulator mutants, an evolved dark-tolerant line.
- [KG] eggNOG as a third route (groups at the Cyanobacteria level that hold known hli genes or are named hli): in the 12 Cyanorak strains they hold 214 of the 225 known hli genes. Of the 11 missed, 8 have no eggNOG group at all and 3 sit only in a Bacteria-level group. Besides known hli, they hold 5 hypothetical proteins (NATL2A 3, MIT9312 1, PCC 7942 1), 3 bare "chlorophyll a/b-binding protein" genes (NATL2A 1, PCC 7942 2) and one ferrochelatase (PCC 7942).
- [KG] In the three non-Cyanorak strains eggNOG recovers every name/product hli gene (PCC 7002 4/4, UTEX 2973 6/6, PCC 7942 2/2) and adds, in PCC 7942 only, two bare "chlorophyll a/b-binding protein" genes and one hypothetical protein.
- [KG] Structural points: in the three Syn9 phage infection microarrays nearly every host gene goes down over the time course; several tables list only significant genes (CO2 tables hold 12–102 genes; NATL2A phosphorus holds 34); MIT9301's temperature experiment has no differential-expression table; the three non-Cyanorak Synechococcus have coculture experiments only.

| # | Decision | Decided by | Reason |
|---|---|---|---|
| 2.1 | hli genes are found by both routes: the curated ortholog groups and the name/product search | researcher | Strains outside Cyanorak have no group members |
| 2.2 | Not counted as hli: ferrochelatase, Pcb light-harvesting proteins, CP43, IsiA, Psb34. Bare "chlorophyll a/b-binding protein" genes outside the groups are checked in step 4 | Claude proposed, researcher agreed | They are relatives in the same protein family with other roles |
| 2.3 | hli set = Cyanorak hli groups, plus name/product hits, plus Cyanobacteria-level eggNOG hli groups, minus the relatives in 2.2. Genes only eggNOG or a bare "chlorophyll a/b-binding" annotation points to are held as candidates, checked in step 4, and added only with the researcher's OK | Claude proposed, researcher agreed | Three routes agree closely; the extras need a look before they count |

## Step 3 — the general approach

**Facts the step relies on**
- [KG] The earlier MED4 analysis (2026-11-16, exploratory) split MED4's 23 hli genes into 15 responders (multi-copy, Prochlorococcus-only ortholog groups) and 8 quiet genes (single-copy; includes the four whose groups extend to Synechococcus/Cyanobium); it listed "does the split hold in other strains?" as a follow-up. That split was found after its results were seen, so it is a hypothesis here, not a result.
- [KG] The explorer ships a gene-set enrichment test (Fisher exact test with Benjamini–Hochberg correction) per strain × experiment × time point × direction, for our own gene sets; it picks the background per table (the listed genes for a full table, otherwise the genome) and a twin test for ontology/pathway categories.

| # | Decision | Decided by | Reason |
|---|---|---|---|
| 3.1 | Main test: is hli over-represented among the genes each study called up (and, separately, down), per experiment and time point — run with the explorer's enrichment tools, not hand-written statistics | researcher (Claude proposed) | Uses each study's own calls, so platforms are not compared on fold-change size; handles genome-wide responses |
| 3.2 | Beside it: each hli gene's and each hli ortholog group's call (up / down / unchanged / not measured) in every experiment | researcher (Claude proposed) | Shows which hli genes respond |
| 3.3 | Fold-change ranking only as a sensitivity check, on tables that list every gene | Claude proposed, researcher agreed | Most tables list only significant genes |
| 3.4 | Checks: MED4 light onset must read hli up; random gene sets of the same size; known stress-specific responders in each stress experiment; a general-stress comparison set such as chaperones | Claude proposed, researcher agreed | Details fixed at the framing step |
| 3.5 | Comparisons sorted into stress (salt, extended darkness, phosphorus, nitrogen deprivation, iron starvation, UV, mitomycin C, phage, plastic leachate), not stress (coculture, nitrite or urea as N source, added chitosan or viral organic matter, free-living vs biofilm, dark-tolerant line) and unclear, reported apart (elevated CO2, iron re-added, phosphate-regulator mutants). Mitomycin C vs UV (treatment vs treatment) left out | Claude proposed, researcher agreed | "General" is judged against the stress group; the unclear group cannot tip the answer |
| 3.6 | Second prediction, stated before any target data are seen: in Prochlorococcus strains other than MED4, hli genes in Prochlorococcus-only ortholog groups go up under stress more often than hli genes in groups shared with Synechococcus/Cyanobium | researcher (Claude proposed) | Tests the MED4 responder / quiet split on strains that analysis never looked at |
| 3.7 | The two groups are defined from annotation alone (ortholog-group breadth; copy number in the genome as a second label). Membership by MED4 cluster is a cross-check only. Synechococcus is described, not tested, because all its hli groups are shared by definition | Claude proposed, researcher agreed | Keeps the run fresh; nothing taken from the earlier analysis's labels |

## Step 4 — can the approach work?

Throwaway checks in spike/ (scripts 04–06). Only annotation and control genes were looked at; no hli result in a target strain was opened.

**Facts the step relies on**
- [KG] hli set (core): 226 genes in 15 strains. In every Prochlorococcus strain exactly 4 hli genes sit in groups shared with Synechococcus/Cyanobium; the rest (5 in MIT9303 and MIT9313, up to 37 in NATL1A; 140 in all) are in Prochlorococcus-only groups. All 32 shared genes are single-copy; 88 of the 140 Prochlorococcus-only genes have another copy in the same group. Group breadth and copy number therefore cannot be separated, as in MED4.
- [KG] Candidates outside the core: 16 genes. Five carry the chlorophyll a/b-binding domain and sit in an eggNOG hli group or carry the hli-type domain (PCC 7942: 3; NATL2A: 1; PCC 7002: 1). Ten are 33–37 amino acids with no domain call (four "hypothetical protein" in an eggNOG hli group, six bare "chlorophyll a/b-binding protein" with newer locus tags). A PCC 7942 "ferrochelatase" of 54 amino acids in an eggNOG hli group stays excluded.
- [KG] The 10 short candidates fall into two kinds. (A) Four 35-amino-acid "hypothetical proteins" (MIT9312 1, NATL2A 3), near-identical to each other, in an eggNOG hli group, each within three genes of a core hli gene. (B) Six 33–37-amino-acid "chlorophyll a/b-binding proteins" with newer locus tags only (MIT9303, MIT9313, NATL1A 2, NATL2A 2), in two sequence types shared across strain pairs, with no eggNOG group and no hli gene nearby.
- [interpretation] Kind A carries a close match to the conserved hli motif (E-x-x-N-G-x-x-A-M-x-G-F) and sits in hli gene blocks; kind B carries a looser E-x-x-H-G-R-x-A-M match. A looks like hli; B is uncertain.
- [KG] The chlorophyll a/b-binding domain (Pfam PF00504) is almost hli-specific: in each of the 15 strains, every gene carrying it is an hli gene or a candidate, except one ferrochelatase of 386–391 amino acids (the enzyme with an hli-like tail). It is not a complete marker: 165 of the 226 core hli genes carry it (all in Synechococcus; 8 of 9 to 19 of 37 in Prochlorococcus). The Pcb light-harvesting proteins do not carry it.
- [KG] PCC 7942 has, besides its full-length ferrochelatase, a 54-amino-acid gene annotated "ferrochelatase" that carries both hli-type domains — hli-sized. With it and its 3 domain-carrying candidates, PCC 7942 would have 6 hli genes, as UTEX 2973 (the same species) has.
- [KG] Control genes found by name in every strain: chaperones (8–14 per strain; Cyanorak chaperone category in Cyanorak strains), DNA-repair genes (recA, lexA, umuC/D, recN), phosphate (pst/pho), nitrogen (glnA, glnB, amt, ntcA, glsF, pipX, urtA) and iron (isiB / idiA / isiA) markers. The stress-specific markers are listed in their own stress tables: DNA damage 4 of 5 (MIT0604), nitrogen 7 of 7 (MIT9313), iron 2 of 2 (MIT9313), phosphate 6 of 10 (MIT9313), 11 of 12 early / 1 of 12 late (WH8102).
- [KG] Table checks on the control genes and genome-wide counts:
  - Syn9 phage microarrays (WH7803, WH8102, WH8109): at most 14 genes called up at any time point and up to 85–92% of the genome down. Up tests are mostly impossible; down tests sit in a genome-wide collapse.
  - NATL2A phosphorus (both): the table holds 34 genes picked by the authors as phosphorus-related, so hli is absent by design — cannot be tested.
  - MIT9313 phosphate: the table lists genes significant at 24 h (176), reported at every time point; only 24 h can be read fairly.
  - Plastic leachate (MIT9312, NATL2A): the tables list genes significant for either leachate.
  - NATL2A axenic extended darkness: the dark libraries lose most transcripts (889–1834 of 2198 genes detected at 40–48 h); the KG flags fold changes inflated at low counts. The coculture version has no such caveat.
  - Several small tables: MIT9313 iron starvation (97 genes; 3–9 up at some time points), CO2 tables (12–102 genes), MIT9303 chitosan (25), NATL2A coculture (0 up at some time points).
  - MED4 light onset (the known-answer check): 13 of MED4's 23 hli genes are in the table, which lists genes significant in any of the six light conditions.

| # | Decision | Decided by | Reason |
|---|---|---|---|
| 4.1 | Add to the hli set: the 5 candidates carrying the chlorophyll a/b-binding domain, the 54-amino-acid PCC 7942 "ferrochelatase", and the 4 kind-A short genes. Kind B (6 genes) stays out, with a sensitivity re-run that includes it | Claude proposed, researcher agreed | Domain, eggNOG group, motif and hli gene blocks support them; kind B is uncertain |
| 4.2 | Drop NATL2A phosphorus (both) and the WH8102 ptrA mutant table | Claude proposed, researcher agreed | hli absent by design (author-picked subsets) |
| 4.3 | MIT9313 phosphate: read only the 24 h time point | Claude proposed, researcher agreed | The table was chosen by 24 h significance |
| 4.4 | Drop all phage experiments (Syn9 in WH7803, WH8102, WH8109; S-SBP1 in WH7803) | researcher | Almost no genes go up and 85–92% of the genome goes down: they cannot inform the question |
| 4.5 | NATL2A extended darkness: the coculture experiment is the main reading; the axenic one is reported with its caveat | Claude proposed, researcher agreed | Axenic dark libraries lost most transcripts |

## Step 5 — framing

**Facts the step relies on**
- [KG] Design notes: MIT9312 and NATL2A plastic leachate — PVC and HDPE share one set of control libraries (not independent). MIT0604 UV and mitomycin C — untreated parallel controls, harvest time not stated. MIT9313 nitrogen deprivation — 24 h deprived is compared with a 12 h control (24 h control arrays failed); 0 h is just after resuspension. WH8102 phosphorus — both stress points compared with one mid-log reference; late stress is when growth has largely stopped. AS9601 salt — arms matched by growth state on different days. NATL2A extended darkness — dark and light arms split from the same bottles, sampled together. NATL2A coculture — the −12 h point is before Alteromonas was added. CO2 tables (unclear group) — their "adjusted" p-values are unadjusted.
- [KG] Cyanorak categories available in the Cyanorak strains: ribosomal proteins (K.2), photosystem II (J.8), oxidative stress (D.1.4), chaperones (D.4).

**Prediction 1 — hli as a set responds to stress in general**

| # | Decision | Decided by | Reason |
|---|---|---|---|
| 5.1 | Test: the explorer's enrichment tool, per strain, all kept experiments and time points, up and down separately; whole genome as background where a table lists only significant genes (labelled approximate) | Claude proposed, researcher agreed | Decision 3.1 |
| 5.2 | Fewer than 10 genes changed genome-wide in a direction at a time point → "not testable"; the hli genes' calls are shown instead | Claude proposed, researcher agreed | A handful of changed genes cannot show over-representation |
| 5.3 | Time points: one call per experiment and direction — smallest time-point p-value × number of testable time points (within-experiment Bonferroni); then Benjamini–Hochberg over all experiments × directions of all strains, separately for each gene set; call at corrected p < 0.05. "Up at k of n time points" shown beside it | Claude proposed, researcher agreed | Experiments with many time points get no extra chances |
| 5.4 | Time points dropped: NATL2A coculture −12 h (before Alteromonas was added); MIT9313 nitrogen 0 h (just after resuspension) and 24 h (compared with a 12 h control) | Claude proposed, researcher agreed | Not the treatment contrast |
| 5.5 | Known-answer control: MED4 light onset (blue, red, white 13, white 55) — hli up in at least 3 of the 4 testable conditions, or the method is blind and nothing else is read | Claude proposed, researcher agreed | Decision 1.6 |
| 5.6 | Stress-marker controls: nitrogen, iron, phosphate and DNA-repair markers must go up in their own experiments; otherwise that experiment's hli reading is "uninterpretable". Salt, darkness and plastic carry "no marker check" | Claude proposed, researcher agreed | An experiment that misses its own markers cannot say anything about hli |
| 5.7 | Random gene sets: 200 per strain, hli-sized, same background; expected up in about 5% of tests; above 10% means the test is too loose | Claude proposed, researcher agreed | Calibration |
| 5.8 | Negative control: ribosomal proteins — expected not up under stress (down where growth slows, unchanged otherwise). If they come out up under stress as often as hli, the reading is questioned. Expectation from general knowledge, not a KG known answer | Claude proposed, researcher agreed | Separates stress from growth effects |
| 5.9 | Comparison sets, run the same way: chaperones, oxidative stress, photosystem II (expected down in darkness and nutrient stress) | Claude proposed, researcher agreed | Puts hli beside classic stress sets and beside photosynthesis |
| 5.10 | Readings: "general stress response" = hli up in at least half of the testable stress kinds and up in a smaller share of not-stress comparisons; "moves in nearly everything" = up in at least half of stress kinds and at least half of not-stress comparisons; "stress-specific" = up in fewer than half (named); "not induced" = up in none. Seven stress kinds: salt, darkness, nitrogen, iron, phosphorus, DNA damage (UV + mitomycin C), plastic; a kind is "up" if hli is up in at least one of its experiments. Per-strain results shown | Claude proposed, researcher agreed | — |

**Prediction 2 — Prochlorococcus-only vs shared hli groups**

| # | Decision | Decided by | Reason |
|---|---|---|---|
| 5.11 | Strains: the six Prochlorococcus strains with stress experiments (AS9601, NATL1A, NATL2A, MIT9313, MIT0604, MIT9312) | Claude proposed, researcher agreed | MIT9301 and MIT9303 have no stress experiment |
| 5.12 | Gene score: per stress experiment, the share of kept time points at which the study called the gene up; averaged over the gene's stress experiments | Claude proposed, researcher agreed | Each experiment weighs the same |
| 5.13 | Statistic: mean score of Prochlorococcus-only genes minus mean score of shared genes; p from 10,000 shuffles of the group labels within each strain, one-sided | Claude proposed, researcher agreed | Respects strain differences in overall response |
| 5.14 | Readings: "supported" = difference > 0 and p < 0.05; "reversed" = shared genes higher with p < 0.05 the other way; otherwise "no evidence either way", reported with the size of the difference. Caveats: group and copy number cannot be separated; on MIT9313 microarrays identical copies may share a probe, so a sensitivity re-run counts identical copies once | Claude proposed, researcher agreed | — |
| 5.15 | Design comparability as recorded in the facts above; plastic and DNA damage each count once as a stress kind | Claude proposed, researcher agreed | Shared control samples |

**MED4 as a reference**

| # | Decision | Decided by | Reason |
|---|---|---|---|
| 5.16 | MED4 is run through exactly the same rules (hli set routes, stress sort, table rules, time-point rule, controls) as a reference column in both predictions. It does not count toward either prediction: its results were seen in the earlier analysis and the responder / quiet split was found in it. Labelled "reference, already seen" | researcher (Claude proposed the guardrails) | One framing for all strains; a check of the new stack against the earlier MED4 analysis |
| 5.17 | MED4 follows the same exclusions: phage experiments dropped; its phosphate table (34 genes significant at 48 h) dropped. The light-onset experiments remain the known-answer check | Claude proposed, researcher agreed | Same rules, no exceptions |

**MED4 reference — what the checks found (spike script 09)**
- [KG] MED4 hli set by the same three routes: 23 genes (20 by all three routes; PMM0064, PMM0815, PMM1396 have no Cyanobacteria-level eggNOG hli group). 19 in Prochlorococcus-only groups (14 multi-copy), 4 shared (single-copy). No candidates.
- [KG] MED4 CO2 experiments are CO2 *limitation* (0.004% vs air), unlike the elevated CO2 (800 ppm) of the other strains; gas-shocked and air bottles were split from one culture and sampled in parallel.
- [KG] MED4 N-depleted RNA-seq table holds the top 50% of genes by expression (a gene's absence means low expression, not "not changed").
- [KG] MED4 coculture vs Pro99 (2016) carries three KG caveats, including "comparison direction unclear"; 562 of 1714 genes have zero reads in one arm.
- [KG] MED4 coculture vs axenic (2025): day 11 compares two exponential cultures; day 18 compares a living coculture with a dying axenic culture from a separate run.
- [KG] MED4 low-N starvation series (2025) compare each culture with itself in exponential growth; "days 60+89" pools two time points that are also present separately.
- [KG] Ambient CO2 without O2 vs air: 4 genes in the table.

**MED4 sort**

| # | Decision | Decided by | Reason |
|---|---|---|---|
| 5.18 | Known answer: blue, red, white 13, white 55 light onset. Green light and DCMU + light reported beside it, not part of the check | Claude proposed, researcher agreed | Green is a weak-light control; DCMU is not a light onset |
| 5.19 | Stress: nitrogen deprivation (microarray, same time-point rule as MIT9313), low-N starvation axenic and coculture (pooled "days 60+89" dropped as a duplicate); iron starvation; CO2 limitation (with and without O2) as its own kind; low salinity; extended darkness; constant dark vs light (uninfected); extended light as a "more light" kind | Claude proposed, researcher agreed | Same rules as the other strains |
| 5.20 | Not stress: urea, cyanate, coculture vs axenic day 11 only | Claude proposed, researcher agreed | Day 18 compares a living with a dying culture |
| 5.21 | Unclear: iron re-added; air vs time 0 | Claude proposed, researcher agreed | Relief / handling |
| 5.22 | Dropped: N-depleted top-50% table, coculture vs Pro99 (2016), ambient CO2 without O2 (4 genes), phosphate (34 genes), phage (3), and coculture day 18 | Claude proposed, researcher agreed | Table cannot be tested fairly, or direction unclear |

**Synechococcus**
- [KG] Seen from Synechococcus, the hli genes split: in WH8102, WH8109 and WH7803, 4 genes sit in groups shared with Prochlorococcus (single-copy; the same conserved groups as the Prochlorococcus "shared" genes) and 4–5 in Synechococcus/Cyanobium-only groups; CC9311 has 8 and 8 (one shared group with 5 copies). PCC 7002, PCC 7942 and UTEX 2973 are not in Cyanorak.
- [KG] Synechococcus stress experiments after the drops: WH8102 phosphorus only (2 time points). 16 Synechococcus proteomics experiments exist, mostly carbon and cell-compartment comparisons.

| # | Decision | Decided by | Reason |
|---|---|---|---|
| 5.23 | Synechococcus is a described column in both predictions, run through the same rules and shown in the same figures, including the mirror split for prediction 2 (Synechococcus/Cyanobium-only vs shared with Prochlorococcus). Labelled "described, not tested"; it does not count toward either prediction. WH8102 phosphorus is therefore removed from the stress kinds of prediction 1 | researcher (Claude proposed) | One stress experiment in one strain cannot show "general"; 4 vs 4 genes has no power |
| 5.24 | No gene-level phage view | researcher | Keep the phage drop as decided |
| 5.25 | Sharpened while writing the proposal: in the "general stress response" reading, the not-stress comparison is per experiment on both sides — the share of testable not-stress experiments with hli up must be smaller than the share of testable stress experiments with hli up (5.10 said "comparisons" without fixing the unit) | Claude proposed; superseded by 5.27 | The two shares must be counted in the same unit |

**After the proposal review (pass 1)**

| # | Decision | Decided by | Reason |
|---|---|---|---|
| 5.26 | Combining and correcting: per gene set and direction, raw time-point p-values from the enrichment tool → Simes over an experiment's testable time points (experiment p) → Simes over experiments sharing one control (unit p) → Benjamini–Hochberg over all target units (stress, not stress, unclear) for unit calls; Simes over a kind's units (kind p) → Benjamini–Hochberg over the 7 kinds for kind calls. Replaces 5.3 (Bonferroni over time points; BH over experiments) | researcher (Claude proposed) | Simes rewards a steady response and stays valid for correlated time points; each call is corrected once |
| 5.27 | Prediction 1 readings, in order: fewer than 4 of 7 kinds testable → "too little data"; no kind up → "not induced"; up in fewer than half the testable kinds → "stress-specific" (kinds named as kind (strain)); otherwise a one-sided Fisher test on units with hli up, stress vs not stress: p < 0.05 → "general stress response", else "broad response, stress selectivity not shown". The test is weak with about 9 vs 7 units and this is stated up front. Replaces 5.10 and 5.25 | researcher (Claude proposed; reviewer finding R1) | The earlier readings overlapped and left gaps |
| 5.28 | Moved to "unclear": MIT9313 coculture with the high-density (5×10^6) Alteromonas inoculum, NATL2A coculture with Alteromonas, NATL2A dark-tolerant line vs parent. Not stress now: MIT9313 nitrite, urea, low-density coculture, chitosan, viral organic matter; MIT9303 chitosan; MIT9301 free-living vs biofilm | researcher (reviewer R2, R3) | Their own papers report growth inhibition, reduced stress (hli down) and a stress-selected, phase-shifted line — not neutral contrasts |
| 5.29 | Units: experiments that share one control count as one unit (plastic HDPE + PVC per strain; MIT0604 UV + mitomycin C; nitrite + urea if they share the ammonium control — checked in methods) | researcher (reviewer R4) | Not independent |
| 5.30 | Kinds are combined over their units with Simes before the kind call (5.26) | researcher (reviewer R5) | Kinds with more units get no extra chances |
| 5.31 | Every kind is named "kind (strain)"; step 3 is reported with and without MIT9313; before scoring, the smallest number of hli genes that could reach significance is computed for each table (from table sizes and genome-wide counts only), so a "no" can be told from "could not detect" | researcher (reviewer R6) | Kind and strain cannot be separated; MIT9313 has 9 hli genes |
| 5.32 | Prediction 2 statistic: Prochlorococcus-only minus shared mean score within each strain, averaged over the six strains (shuffle within strain unchanged); each of the 4 shared groups reported on its own; "the shared side is effectively 4 observations" stated. Replaces the pooled statistic | researcher (reviewer R7; overview graphic) | NATL1A + NATL2A hold 70 of 123 Pro-only genes; strain-wide differences would otherwise pose as a breadth effect |
| 5.33 | Prediction 2 gene score leaves out "not measured" (a gene absent from a table does not count as not up); the count-identical-copies-once sensitivity check also runs in the RNA-seq strains | researcher (reviewer R8) | Multi-mapping reads may hide near-identical copies |
| 5.34 | Marker pass: at least half of the experiment's markers called up at one or more kept time points (iron: 1 of 2); experiments without markers need only the 10-gene rule and carry a flag | researcher (reviewer R9) | The pass rule was undefined |
| 5.35 | Chance check: random gene sets run through the same Simes/BH chain, plus random blocks of adjacent genes sized like the hli blocks; adjacency blocks called up far above 5% → flagged as a possible block artefact | researcher (reviewer R10) | Plain random sets are calibrated by construction; hli's risk is tandem copies |
| 5.36 | Added, described not tested: (a) each gene sorted as not measured / silent / active; active genes as several-stress vs one-stress (MIT9313, NATL2A only) and stress-only vs also-without-stress (MIT9313 only); (b) one heatmap per hli ortholog group, gene rows by strain, experiment columns in stress / unclear / not-stress blocks, with an OG-level pattern read by eye and a within- vs between-group agreement summary; known limits stated (few shared stress kinds across strains; near-identical and adjacent copies; not-stress data mostly MIT9313). MED4 shown beside under the same rules | researcher (Claude proposed) | Researcher asked whether genes of one ortholog group behave alike and how genes split into silent/active and general/stress-related |
| 5.37 | MED4 runs as the reference (shown, not counted, corrected in its own family) through the ortholog-group work too: per-group heatmaps and agreement summary, gene categories (all three splits — MED4 has several stress kinds and not-stress experiments), and the prediction-2 genome and multi-copy references (MED4: 417 Pro-only incl. 33 multi-copy, 1,545 shared) if the researcher adopts them | researcher | One framing for all strains; MED4's earlier responder/quiet split can be set against the new categories |
| 5.38 | Prediction 2 references, read only if "supported" or "reversed": genome reference (every gene labelled Pro-only vs shared by Cyanorak group, same score and per-strain difference; hli vs 1,000 matched random sets per strain → "hli-specific" above the 95th percentile, else "in line with the genome"); multi-copy reference (Pro-only side from multi-copy genes only), described | researcher (Claude proposed) | Researcher asked whether to compare with reference groups; Pro-only genes in general may respond more |
| 5.39 | Random sets and random blocks judged before correction: unit p < 0.05 in ≤ 5% of random-set units (fail > 10%); blocks flagged if > 2× the random-set rate or > 10% | researcher (reviewer D1) | After BH the control could not fail |
| 5.40 | MED4 light-onset control read per condition outside the unit rule: experiment p (Simes), BH over the 4 conditions | researcher (reviewer D2) | The 4 conditions share one dark control and would collapse into one unit |
| 5.41 | Prediction 2 p-value from a whole-group shuffle (22 groups, 4 shared, all 7,315 arrangements); gene-level shuffle reported as nominal | researcher (reviewer D4) | Gene-level shuffling ignores copies moving together |
| 5.42 | Testable unit = ≥ 1 testable time point, marker pass (or no marker), above the power floor; testable kind = ≥ 1 testable unit; untestable units leave every count | researcher (reviewer D5) | Undetectable units could otherwise count as "not up" |
| 5.43 | Reading 4: fewer than 3 testable not-stress units → "broad response, stress selectivity not testable"; the with-MIT9313 reading is the headline, without-MIT9313 a robustness label | researcher (reviewer D6) | Not-stress side is thin and mostly MIT9313 |
| 5.44 | Prediction 2 gene score per testable stress unit, each unit weighing the same; axenic darkness and uninterpretable experiments left out | researcher (reviewer D7) | Shared-control experiments were double-counted |
| 5.45 | Described part fixed before data: unit cell up / down / mixed / not changed / not measured; agreement = same cell value over units where both genes are measured and at least one moved, pairs within one strain, within-group vs with other hli groups | researcher (reviewer D9) | The agreement summary was undefined |
| 5.46 | Multi-copy reference: no random draws; per strain, the genome's non-hli multi-copy Pro-only genes' mean score minus its shared genes' mean score, shown beside hli's difference, described | researcher (reviewer E1) | Pools too small without hli, mostly hli with it |
| 5.47 | Genome reference outcomes: "hli-specific" (above the 95th percentile) / "in line with the genome" (genome difference > 0 and ≥ half of hli's) / "not distinguishable from random genes"; lower tail for "reversed"; genome difference always reported | researcher (reviewer E2, E3) | Missing the 95th percentile alone does not show genes in general share the split |
| 5.48 | Genome-reference random sets draw whole Pro-only ortholog groups (as many as hli has per strain) and 4 genes from single-copy shared groups; pool = Cyanorak-group genes, hli excluded; same testable units | researcher (reviewer E4) | Single-gene draws give too narrow a null vs hli's tandem copies |
| 5.49 | Genome reference: random Pro-only side matches hli's number of scored groups per strain, not its gene count (drawn gene counts reported); genome difference computed with hli excluded; testable units set by hli for every gene set | Claude proposed (reviewer F1–F3); awaiting researcher on the group-count match | Non-hli Pro-only groups are almost all single-copy, so gene counts cannot be matched by whole groups; hli must not be compared with itself |
| 5.50 | Simplified (researcher asked whether the proposal was over-complicated): one test (prediction 1) with one correction (BH over units); a kind is up if any of its testable units is up (kind-level Simes/BH dropped; salt and plastic have two chances, stated); without-MIT9313 label dropped; prediction 2 described, not tested (per-strain Pro-only minus shared, each shared group, core vs accessory, the genome's own non-hli difference; group shuffle, random draws, outcomes and multi-copy reference dropped); plain random sets dropped, random adjacent blocks kept as the negative control (flag above 10% before correction); fold-change ranking dropped; agreement number dropped (heatmaps read by eye); Synechococcus only as rows in the shared-group heatmaps. Kept: MED4 light per condition, markers, ribosomal proteins, chaperones, oxidative stress, photosystem II, power floor, testable units, shared-control units, kind-B and count-once checks, MED4 reference. Supersedes 5.30, 5.38, 5.41, 5.43 (MIT9313 part), 5.45 (agreement), 5.46–5.49 | researcher (Claude proposed; researcher kept oxidative stress and photosystem II) | Review rounds had added patches on thin tests; the data support one test, the rest is better described |
| 5.51 | Directions: gene categories are not measured / silent / up (up or mixed somewhere) / down only; prediction-2 score stays up-share with each gene's down-share shown beside it; set-level units called both up and down count as up and are flagged "mixed". Random adjacent-block control dropped; replaced by a block check on hli itself (block = hli genes with at most 3 other genes between neighbours; unit re-tested with each block as one gene; call lost → flag "could be a single gene block") | researcher (Claude proposed; reviewer G1; researcher asked about up/down/mixed) | Down-only genes were called "silent"; random blocks measured operon co-induction, not whether hli's call rests on one block |
| — | **Plan approved** (2026-12-06), proposal as in proposal.md after review pass 6 | researcher | — |

### Run — methods milestone (decisions taken after Plan approval; no hli result in the target strains seen)

| # | Decision | Who | Why |
|---|---|---|---|
| M1 | Oxidative-stress comparison set = Cyanorak D.1.4 "Oxidative stress" (24–29 genes per Prochlorococcus strain), chosen from 9 candidate routes | researcher (Claude recommended), 2026-12-06 | Same source as the other comparison sets; large enough to test (enzyme-only sets have 6–7 genes) |
| M2 | MIT9313 nitrite + urea stay one unit although the shared ammonium control is not confirmed (same paper, control text, timing and design notes; KG silent on shared arrays); same for MED4 urea + cyanate and WH8102 phoB + phoR. Resolves the "checked in methods" condition of 5.29 | researcher (Claude recommended), 2026-12-06 | If the control is shared, splitting counts one comparison twice; merging costs at most one not-stress unit; for targets it costs nothing, since the partner experiment (9 up, 5 down) is not testable (critic note 12) |
| M3 | Marker rule made precise: markers counted by gene name (a name is up if any copy is up); denominator = names measured at ≥ 1 kept time point; unmeasured names reported. Outcome unchanged (MIT0604 UV, mitomycin C 1 of 4 → fail; MIT9313 phosphate passes with or without the phoR fragments) | Claude (code review Concern 3), 2026-12-06 | The plan's "half of the experiment's markers" did not say whether copies or unmeasured genes count |
| M4 | MIT0604 UV and mitomycin C removed by the agreed marker rule; DNA damage not testable; 6 of 7 stress kinds remain | by rule (5.34), 2026-12-06 | recA down after UV, umuC down after mitomycin C; values confirmed by independent KG calls; sign convention checked (integrases EW14_0719 +9.34 under mitomycin C); mitomycin C changes 86% of genes (861 up, 871 down of 2,003) |
| M5 | Power floor implemented as the smallest m such that m genes all changed give one-sided hypergeometric p < 0.05 | Claude, 2026-12-06 | The plan's wording ("smallest number of hli genes that could reach significance, from table size and genome-wide counts only") |
| M6 | MED4 light onset: Benjamini–Hochberg over the testable conditions only (3; red untestable), as plan step 2 does for units; calls unchanged (largest q 8.75e-11) | Claude (critic note 8), 2026-12-06 | The Controls table said "over the 4 conditions" |
| M7 | Pre-registered sensitivity reading: the 4 MIT9313 target units built from significant-only tables (iron, phosphorus, chitosan, viral organic matter) are re-run with the MIT9313 array universe (2,241 genes) as background instead of the KG genome (2,906); any call that does not survive is flagged beside the headline. The headline test is unchanged | researcher (Claude recommended; critic Concern 1), 2026-12-06 | The genome background is ~30% larger than the array, so those approximate tests are anti-conservative (p possibly ~2× too small); could decide the iron and phosphorus kind calls. Set before any target hli result was opened |
| M8 | At analysis, beside each hli up call, show whether ribosomal proteins are called down in the same unit; a description, not a test | researcher (Claude recommended; critic Concern 2), 2026-12-06 | The planned growth-linked flag (ribosomal up at least as often as hli) cannot fire: ribosomal proteins are up in 0 units; growth slowdown shows as ribosomal down |
| M9 | Power floor kept as defined in M5, although it never decided testability in practice | researcher, 2026-12-06 | Matches the plan's definition |
| — | **Methods approved** (2026-12-06) | researcher | — |

### Run — analysis milestone

| # | Decision | Who | Why |
|---|---|---|---|
| A1 | Phase A (the test) committed before phase B (the description), 51a829f | researcher (Claude suggested), 2026-12-06 | Fix the test's answer before any gene-level exploration |
| A2 | M7 corrected after the phase A reviews: the array-universe check runs restricted (changed genes and hli intersected with the list) and for MIT9313 phosphorus only. Iron, chitosan and vDOM are reported as having no valid array universe in the KG. M7's concern did not arise, since none of the 4 units is called under the genome background | researcher (Claude recommended; code review + critic Concern 1), 2026-12-06 | The 2,241-gene list is the nitrogen table, not the iron array; chitosan and vDOM are RNA-seq; as run, the check swapped N without restricting K. No call changes under any variant |
| A3 | MIT9313 N_source (urea) stays not-stress; the Fisher result's dependence on it (p 0.028 without it) is reported as exploratory, not part of the rule | researcher (Claude recommended; critic Concern 2), 2026-12-06 | Classes were frozen in the plan; growth on urea as mild N limitation is an alternative reading |
| A4 | Paper figures 1–3 (one per Results claim). MED4 added to all three as a separate reference block (own correction family, no Fisher test, excluded from the 5-strain average). Fig. 3c added: one row per hli Cyanorak group, dot size = copies, fill = mean gene score | researcher asked (figures, MED4, an OG panel), Claude designed the panels, 2026-12-07 | Paper-level display of the reviewed results; no value or call changes |
| A5 | Synechococcus shown as reference only in Fig. 3c: WH8102 scored from its one phosphorus stress unit (2 time points), CC9311 by copy number only (no stress unit); only the 4 shared groups, since Synechococcus-only hli groups were not followed. Counts toward nothing | researcher, 2026-12-07 (Claude suggested) | Puts the shared genes in Synechococcus beside the same groups in Prochlorococcus; extends the plan's "heatmaps only" to one descriptive panel |
| A6 | Fig. 3 redesigned to answer "is each ortholog group related to stress?": per group, the share of gene × unit cells up / down in each stress kind and in not-stress units (target strains; MED4 and WH8102 as reference columns), plus stress-up vs not-stress-up share per group. Described, no p-values. The earlier breadth figure (Prochlorococcus-only vs shared, genome difference, group dot matrix) moves to Fig. S1 | researcher (found Fig. 3 confusing; asked per OG vs stress), Claude designed, 2026-12-07 | The researcher's question is per group and per stress; the breadth difference stays as the planned description in S1 |
