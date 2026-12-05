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
