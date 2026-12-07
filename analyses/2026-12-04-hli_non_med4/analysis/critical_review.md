# Critical review — analysis milestone

## Phase A (the prediction-1 test), 2026-12-06

Two fresh agents reviewed in parallel, at the researcher's request:
- a **code reviewer** (scripts 01–04 and `build_reports.py`, against the proposal, M1–M9 and the frozen module);
- a **critic** (data-integrity + interpretation, over `analysis/data/` and `reports/test.html`).

Neither changed a file; `git status` afterwards showed only the usage log.

**Both reproduced the test independently, with no Blockers:**
- all unit calls (target: 8 up, 8 down; MED4: 7 up, 3 down) from `hli_timepoints.csv`, using their own Simes → Simes → BH;
- the family sizes (target 18 / 18, MED4 12 / 11);
- testability for 33 of 33 units;
- the Fisher table [[5,3],[1,5]], p = 0.1212;
- the decision-rule walk, in the proposal's order and with its thresholds;
- checks b–e.

| # | From | Severity | Finding (summary) | Disposition |
|---|---|---|---|---|
| 1 | both | Concern | **Check a (M7) is not a valid test as run.** Only N was swapped to 2,241; the changed genes were not restricted to that list. At MIT9313 iron 53 h, 23 of 41 up genes and 20 of 34 down genes are absent from it. The 2,241-gene list is the nitrogen study's table, not the iron array: the iron array covers later loci, up to PMT_2832. Chitosan and vDOM are RNA-seq, so no array universe applies to them. None of the 4 units is called under the genome background, so the worry M7 addressed (over-calling) does not arise. No call changes under any variant (restricted, iron up p 0.140; union, 0.304). | **Fixed (A2):** check a run restricted (changed genes and hli intersected with the list) for phosphorus only, where the list fits (0 genes off it). State that iron, chitosan and vDOM have no usable array universe in the KG, and that M7 is moot because none of the 4 is called. Log it beside M7. |
| 2 | critic | Concern | **The Fisher result turns on one not-stress unit.** MIT9313 N_source (urea; q 1.6e-9) is the only not-stress unit called up. Without it the table is [[5,3],[0,6]], p = 0.028; with one more stress unit up it is [[6,2],[1,5]], p = 0.051 (both checked). Growth on urea may be mild N limitation. | **Fixed (A3):** fragility block (p 0.028 without N_source; 0.051 with one more stress unit up), labelled exploratory. No reclassification; the frozen design holds. |
| 3 | critic | Concern | **Step 3 passes by one kind** (4 up against a threshold of 3), and two of the up kinds are soft: darkness is mixed, and salt rests on AS9601 at one time point (q 2.9e-4 → 0.027 under the block check). NATL2A plastic rests on PVC at one time point. test.html lacks the caveats the proposal requires ("two chances" for salt and plastic; "the test is weak"; kind and strain inseparable). | **Fixed:** computed "Read with" paragraph under the outcome. |
| 4 | critic | Concern | **NATL2A darkness direction (unverified).** hli is up at 2 time points and down at 1; the control is on a 13:11 light–dark cycle, so the sign may follow the control arm's light phase. Ribosomal proteins are down in the same unit. | **Fixed, unresolved in KG:** the control light state is "not stated in KG" at all 6 time points (design notes say only "13:11 diel"; `qc_natl2a_dark_control_light_state.csv`). The alternative stays open for evaluation. |
| 5 | critic | Note | "Kinds up (4)" lists 5 kind × strain labels. | **Fixed.** |
| 6 | critic | Note | Calls near threshold, none in the reading: MIT9313 low-density coculture down (q 0.047), MED4 coculture 2025 up (0.040), MIT9313 high-density coculture up lost under the block check (0.052). | **Fixed:** `near_threshold` column. |
| 7 | critic | Note | M8 matches the data: ribosomal proteins are down beside nitrogen and darkness, not salt or plastic. | Recorded; goes into the reading at evaluation. |
| 8 | code | Note | 02:73–81 has no NaN guard and uses inner merges that could hide a unit with only down rows (none today; the qc check catches it). | **Fixed.** |
| 9 | code | Note | Down-direction block losses would get the same flag text as up (none today). | **Fixed.** |
| 10 | code | Note | Checks c and d swap all affected units jointly, while b swaps one unit at a time. Identical = amino-acid identity, a proxy for nucleotide identity. MIT9313 has no identical group. | Deferred to the paper Methods at this milestone's close. |
| 11 | code | Note | `build_reports.py:170, 174` hard-code two facts, both true today. `03:59` would overwrite duplicate cache keys silently (none seen). Check a also recomputes testability (0 changes). | **Fixed.** |

**Fixes applied 2026-12-06** (researcher approved): calls and reading asserted unchanged; `hli_unit_calls.csv` byte-identical.

## Phase B (the described part), 2026-12-06

As in phase A, a fresh **code reviewer** checked scripts 06–09 and `build_description.py`, and a fresh **critic** checked the phase-B data, figures and `description.html` (data-integrity + interpretation). Neither changed a file.

**Both independently recomputed, with 0 mismatches:**
- all 721 gene × unit cells from `gene_calls.csv`;
- every score and down-share (160 genes);
- every strain's breadth difference and the averages (hli 0.310, genome −0.014);
- the gene categories.

The code reviewer also recomputed the MIT9312 genome comparison from the KG, and the Prochlorococcus-only / shared label of all 4,040 Cyanorak groups. Both match. There were no Blockers.

| # | From | Severity | Finding (summary) | Disposition |
|---|---|---|---|---|
| 1 | critic | Concern | The 0.310 average rests mostly on AS9601 (0.647) and MIT9312 (0.600), each one unit with 1–2 time points; 17 of 20 shared-gene scores are 0. Not stated. | **Fixed:** "Read with" line, computed. The critic's count was off: the data give 15 of 20 shared-gene scores at 0, not 17 (`gene_scores.csv`, checked by hand). |
| 2 | critic | Concern | AS9601 and NATL1A categories (NATL1A 40 of 41 silent) rest on one time point of an acclimated low-salinity experiment. | **Fixed.** Correction: only NATL1A is low salinity; AS9601 is salt-acclimated at 5% vs 3.8% (KG names quoted in the report). |
| 3 | critic | Concern | 19 of NATL2A's 32 "up" genes are up only via mixed darkness cells (down at 5 h, up at 13 h). | **Fixed:** NATL2A 19 of 32, all other strains 0; darkness time course shown (1 h: 9 up, 0 down; 5 h: 0 up, 28 down; 13 h: 31 up, 2 down). |
| 4 | critic | Note | hli and genome differences sit on different base rates; the genome figure is not a matched null. | **Fixed.** |
| 5 | code | Concern | The MIT0604 comparison-set band draws the removed unit as "blank" ("no unit") instead of "not testable". | **Fixed.** |
| 6 | both | Note | Smaller fixes: the "b" mark could take down-direction losses; band "mixed" is drawn differently from cell "mixed"; locus tags appear as gene names in labels; the small-groups panel lacks CK ids. | **Fixed.** |
| 7 | code | Note | Fragility: KG-call completeness printed, not asserted; no genome DE duplicate assert; the average row lists NaN strains; hard-coded sentences; no `unit_in_use` in gene_calls; weak 09 sample. All outputs verified complete today. | **Fixed:** asserts pass; 09 now stratified, 8 of 8 cells match; hand scores from raw DE rows match. |
| 8 | code | Note | Score denominator = kept time points where the gene is measured (plan: kept time points). Effect: 0 hli genes, 1 MED4 genome gene. | Recorded; stated in paper Methods |
| 9 | code | Note | The genome label counts are lower than the proposal's by exactly the hli genes (the proposal's figures included them). | **Fixed.** |

**Phase B fixes applied 2026-12-06:** cells, scores, breadth differences and categories asserted unchanged; test.html unchanged.

## Delta pass (paper Methods + Results, notebook, overview), 2026-12-06

A fresh critic (data-integrity + interpretation) checked the new prose against `analysis/data/`. Nearly every number traced exactly. It found no Blockers, 4 Concerns and 5 Notes. All are fixed in wording; no number changed.

| # | Severity | Finding | Disposition |
|---|---|---|---|
| 1 | Concern | The paper said "three unclear units reduced"; the data have four (the NATL2A dark-tolerant line, mixed). The unclear-unit inductions were mentioned only via the block check. | **Fixed:** four listed; both unclear inductions named |
| 2 | Concern | "None of the four approximate units was called" left out MIT9313 iron re-addition (unclear, called down, q 2.9e-4) on an approximate genome-background test | **Fixed:** scoped to the 4 pre-registered units; iron re-addition named as approximate and not re-checkable |
| 3 | Concern | The required "salt and plastic had two chances" statement was missing | **Fixed** |
| 4 | Concern | "19 only through the mixed darkness unit": 27 of 32 NATL2A up genes are up only under darkness (verified: `gene_categories.csv` up_kinds), 19 of them via mixed gene cells | **Fixed** (paper, notebook) |
| 5 | Note | Two proposal limits missing (functional specialisation; cross-hybridisation); "breadth effect" wording; overview lacked the copy-number limit | **Fixed** |
| 6 | Note | "No call lost": the axenic check loses the darkness down call | **Fixed:** "no up call lost"; the down call noted |
| 7 | Note | The overview's fragility figure was not labelled exploratory; "decides" in Surprises was too strong | **Fixed** |
| 8 | Note | The word "weak" was missing | **Fixed** |
| 9 | Note | 5 genes without a Cyanorak group were left out silently | **Fixed** (Methods) |

## Delta pass (paper figures 1–3 and their captions), 2026-12-07

A fresh critic (data-integrity + interpretation) checked `10_paper_figures.py`, the three figures, `captions.md` and the paper sentences that cite them. Every value drawn matched the data files: all 20 Fig. 1 units, the ribosomal column, the Fig. 1b table and p, all 15 Fig. 2 time points, and the Fig. 3 means, n and differences. No values are typed into the script. There were no Blockers, 1 Concern and 6 Notes.

| # | Severity | Finding | Disposition |
|---|---|---|---|
| 1 | Concern | Fig. 2: a testable time point with zero hli changed draws no bar (MIT9313 phosphate starvation panel empty), so it reads as missing data | **Fixed:** grey tick at zero; caption sentence |
| 2 | Note | Fig. 2 legend asterisk lacks "uncorrected" | **Fixed** |
| 3 | Note | Fig. 2 shares rest on different n (9 microarray vs 41), so heights are not comparable across panels | **Fixed:** caption names 1/n and platforms |
| 4 | Note | Fig. 3b "−0.014" label crossed by the zero line | **Fixed** |
| 5 | Note | Fig. 3a NATL1A means overlap; stacked genes cannot be counted | **Fixed:** caption |
| 6 | Note | Fig. 3a axis label "share of time points up" is exact only for one-unit strains | Recorded: the caption defines the averaged score |
| 7 | Note | hli / Prochlorococcus upright in figure text | Fixed if clean in mathtext (see commit) |

## Delta pass (MED4 in the paper figures, Fig. 3c ortholog groups, Synechococcus reference), 2026-12-07

A fresh critic checked the additions between b3e5d51 and 82a90d7. It confirmed every MED4 value in Figs 1–3 and the Fig. 3c dot sizes, fills, strain counts, labels and row order. It also recomputed the WH8102 scores independently and verified that the exec approach runs 07's `scores` function unchanged. It found no Blockers, 1 Concern and 7 Notes.

| # | Severity | Finding | Disposition |
|---|---|---|---|
| 1 | Concern | MED4 constant dark (testable down only) enters every MED4 score as a forced up-share 0; label accurate but hides it (MED4 means 0.252/0.104 → 0.289/0.117 without it; difference 0.148 → 0.172). Rule-conformant; target strains unaffected (no down-only unit) | **Fixed:** caption clause with computed values |
| 2 | Note | Fig. 1a MED4 "9 testable" vs Fig. 1b "of 8" | **Fixed:** "9; 8 testable up" |
| 3 | Note | Fig. 3c "no group" row: size is ungrouped genes, count includes MIT0604 | **Fixed:** caption |
| 4 | Note | "strains (of 9)" beside Synechococcus columns | **Fixed:** "*Prochlorococcus* strains (of 9)" |
| 5 | Note | Synechococcus header lacks "counts toward nothing" | **Fixed** |
| 6 | Note | Paper drops that WH8102's 0.5 gene is up early, down late; "phosphate" vs "phosphorus" | **Fixed** (paper, captions) |
| 7 | Note | Scores 0 and ~0.1 hard to tell apart in violet | Recorded: caption gives the scale; the outline keeps 0 visible |
| 8 | Note | Vacuous assert at `10_paper_figures.py:552` (the real check is at 576) | **Fixed:** removed |

## Delta pass (Fig. 3 redesigned: each ortholog group vs stress), 2026-12-07

A fresh critic recomputed `og_stress_summary.csv` from `gene_unit_cells.csv` (240 rows, 0 differences) and checked every number in the new paragraph and caption, the glyphs, and the S1 references. It found no Blockers, 3 Concerns and 4 Notes.

| # | Severity | Finding | Disposition |
|---|---|---|---|
| 1 | Concern | Fig. 3b: on tied rows (CK_00001058, CK_00002103, CK_00003573) the filled dot hides the open one, so they look like "no not-stress gene" and the caption is false for them | **Fixed:** ties made visible; caption revised |
| 2 | Concern | For 6 groups (7 on recount: CK_00003510 too) the stress and not-stress sides come from different strains (not-stress = MIT9301 only); 4 of the "11 up more often under stress" are among them | **Fixed:** rows marked in Fig. 3b, `strains_overlap` column, paragraph states it |
| 3 | Concern | No background rate: if stress units simply carry more calls, most groups would look "higher under stress" | **Fixed:** genome (non-hli) stress / not-stress shares drawn as reference lines; per-strain baselines in `og_stress_baseline.csv`; paragraph reads against them |
| 4 | Note | "Seven groups" counts the ungrouped row as a group | **Fixed:** "six groups, and the ungrouped genes" |
| 5 | Note | CK_00002661 "1.00" is 1 of 1 cell, n not given | **Fixed:** n added |
| 6 | Note | "mixed counts as up, as in the gene score" is loose | **Fixed:** caption wording |
| 7 | Note | thin grey "measured, no call" line may fade in print | **Fixed:** heavier line |

## Delta pass (genome baseline, script 11, rewritten Fig. 3 paragraph), 2026-12-07

A fresh critic checked script 11 against 06: same kept time points, call rule and cell rule, and a real assert reproducing all 257 hli cells. It recomputed `og_stress_baseline.csv`, checked every paragraph number, and confirmed the ≠ marks sit on the 7 non-overlapping rows. It found no Blockers, 2 Concerns and 4 Notes.

| # | Severity | Finding | Disposition |
|---|---|---|---|
| 1 | Concern | "4 of the 11" groups with non-overlapping strains should be 5 (CK_00002332, 00002168, 00043616, 00003421, 00003510) | **Fixed:** "5 of the 11 … only 6 of the 11 compare the same strains" |
| 2 | Concern | "About twice as often under stress" comes from the strain mix: 67% of not-stress cells are MIT9313, and within MIT9313 the genome goes the other way (stress 0.020, not stress 0.042) | **Fixed:** sentence replaced with the strain mix and the within-MIT9313 reversal |
| 3 | Note | 0.038 in the paper vs 0.037 in the caption; the true value is 0.0375 | **Fixed:** 0.037 |
| 4 | Note | Pooled line understates the bar for groups in high-share strains. The critic's unit-matched recomputation leaves every count unchanged (19 of 22; 8 of 16) | Recorded; not claimed in the paper (no script in the analysis computes it) |
| 5 | Note | Nothing presented as a test | Verified |
| 6 | Note | Script 11 gene universe = every Gene node, which slightly enlarges denominators in significant-only tables; same rule as 06, documented | Recorded |

## Delta pass (controls Fig. 1, renumbering, Fig. 4c), 2026-12-07

A fresh critic checked every Fig. 1 value (all 70 panel-c cells, every marker colour), the renumbering (fig2/fig3 byte-identical to the old fig1/fig2, and every reference maps N → N+1), the corrected Methods-checks sentences, and all 16 rows of `breadth_stress_summary.csv`. It found no Blockers, 2 Concerns and 3 Notes.

| # | Severity | Finding | Disposition |
|---|---|---|---|
| 1 | Concern | The pooled target stress vs not-stress gap in Fig. 4c is mostly a difference between strains. Within MIT9313, the only strain with both kinds of unit: Pro-only 0.40 vs 0.30, shared 0.17 vs 0.06 | **Fixed:** MIT9313-only rows in Fig. 4c, per-strain rows in the CSV, paragraph and caption say so |
| 2 | Concern | MED4 stress side includes constant dark (up not testable; 23 cells, 0 up), not disclosed for 4c. Without it: Pro-only 0.44, shared 0.19. The MED4 not-stress up cells come mostly from N_source (9/13 vs coculture 2/11) | **Fixed:** disclosed; values without constant dark and per-unit not-stress counts in the CSV and paragraph |
| 3 | Note | Fig. 1a: grey zero ticks drawn on not-testable down directions; grey red-light bar clashes with panel b "not changed" | **Fixed** |
| 4 | Note | "Core and accessory behaved alike" is generous (0.50 vs 0.38) | **Fixed:** wording |
| 5 | Note | Near-overlapping markers in Fig. 4c | **Fixed:** shares printed beside rows |

## Delta pass (paper rewritten for a journal reader), 2026-12-07

A fresh critic, using the interpretation and reader lens, checked every number in the rewritten text against the data files and the earlier reviewed text: no number was wrong. It found no Blockers, 6 Concerns and 9 Notes, all about wording strength, dropped caveats or rule wording.

| # | Severity | Finding | Disposition |
|---|---|---|---|
| 1 | Concern | Results 3 heading ("carry the response; shared rarely respond") gives a verdict on the descriptive part and partly contradicts the numbers (shared 0.16 vs genome 0.078; 3 of 4 shared groups above baseline). Pro-only genes also fell more often (0.17 vs 0.09) | **Fixed:** heading "Prochlorococcus-only hli genes changed more often than shared ones (descriptive)". Both directions are stated, and so is the planned-as-description status. The heading changes the agreed storyline wording, so the researcher was told |
| 2 | Concern | "19 of 22 above genes in general" lost its qualifiers: the pooled baseline is dominated by MIT9313 (0.020), and many groups rest on few pairs | **Fixed:** qualifiers restored in Results. The critic's strain-weighted baseline (0.105 / 0.085, not in a file) is not cited |
| 3 | Concern | "No rise was lost" contradicts the Supplementary Text (high-density coculture lost) | **Fixed:** "no rise in a stress or not-stress experiment" |
| 4 | Concern | "two do not [coincide with slower growth]" is too strong: MIT9312 plastic ribosomal fall at q = 0.077 (checked), and the source paper reports impaired growth | **Fixed:** "do not show it in ribosomal proteins", with the 0.077 value |
| 5 | Concern | Methods missing the kind-level rule and the two-chances caveat; the "not testable" branch was merged into "not shown" | **Fixed:** rule written in full, in proposal order |
| 6 | Concern | "Experiment" used both for a combined comparison and for a single dataset | **Fixed:** "dataset" = single published comparison, "experiment" = combined |
| 7 | Note | Background lost its knowledge-graph scope | **Fixed** |
| 8 | Note | "None of these changed an outcome" reads as contradicting the marker removal | **Fixed:** "the result" |
| 9 | Note | Verification sentence implied a human reviewer | **Fixed:** "independent, automated review" |
| 10 | Note | "single sample" | **Fixed:** "single time point" |
| 11 | Note | HDPE / PVC not named | **Fixed** |
| 12 | Note | "most widespread core groups" was wrong (all 3 are in 9 strains) | **Fixed:** "with the most stress pairs" |
| 13 | Note | MED4 "9 of 13" ambiguous | **Fixed:** "9 of the 11 rises" |
| 14 | Note | MED4 paragraph omits the fall under extended light | **Fixed:** added (q 4.3 × 10⁻⁹) |
| 15 | Note | Reader items: S1c "mixed"; Fig. 1 n.t. legend; "Other comparisons" header ambiguous; "dirty" commit; uncited references; "without the urea experiment" is actually the call reversed (0.028; removal gives 0.044) | **Fixed:** figure labels; commit hash dropped; references header added; wording changed to "had hli not risen in the urea dataset" |

## Delta pass (plain-language rewrite of the paper), 2026-12-07

A fresh critic compared every number in the old and new text. The only changes are proportions now written as percentages, and every qualifier survived. It checked the new explanatory sentences against the data, the proposal and the decisions log. It found no Blockers, 2 Concerns and 9 Notes.

| # | Severity | Finding | Disposition |
|---|---|---|---|
| 1 | Concern | "To separate the two, we looked at ribosomal-protein genes, which fall when growth slows" overclaims: stress itself slows growth; "often" dropped | **Fixed:** "to look for a sign of slower growth … often fall … cannot separate the two" |
| 2 | Concern | Methods gave coculture as a not-stress example, but MIT9313 high-density and NATL2A coculture are in the neither class | **Fixed:** examples per class matched to experiments.csv |
| 3 | Note | MIT0604 "did not show markers rising" inexact (1 of 4 each) | **Fixed:** "fewer than half" |
| 4 | Note | Short Methods dropped combining over datasets | **Fixed** |
| 5 | Note | "fewer than three not-stress experiments" lost "testable" | **Fixed** |
| 6 | Note | "as many" should be "at least as many" | **Fixed** |
| 7 | Note | Fourth light condition not explained in Results | **Fixed:** red light named |
| 8 | Note | "often co-regulated" stronger than the plan | **Fixed:** "may be switched on together" |
| 9 | Note | "minimum-power rule" named but not linked | **Fixed** |
| 10 | Note | HDPE / PVC undefined | **Fixed** |
| 11 | Note | Commit hashes for explorer and template dropped | **Fixed:** restored |
