# Proposal critical review — pass 1

Reviewer: fresh `proposal-critic` agent, interpretation lens, 2026-12-05. Read: proposal.md, decisions_log.md, spike/data/experiment_classes.csv, qc_summary_by_experiment.csv, hli_group_breadth.csv; publication abstracts via list_publications. No target hli expression data opened. No files written (git status clean after the pass).

Verdict (reviewer): No Blockers. Most important: the Prediction 1 decision rule and its not-stress arm; two not-stress experiments are stress contrasts by their own abstracts, plus the dark-tolerant line's diel-phase confound; MIT9313 dominates; Prediction 2 should be analysed at the level of the four shared ortholog groups with a stratified effect size.

Dispositions are *awaiting the researcher* unless marked otherwise; the suggestion brought to the researcher is given with each.

| # | Severity | Finding (reviewer, condensed verbatim) | Suggestion to researcher | Disposition |
|---|---|---|---|---|
| R1 | Concern | P1 readings overlap (≥half kinds, 80% stress vs 60% not-stress fits both "general" and "moves in nearly everything") and leave a gap (42% vs 44%); no floor on testable kinds; share comparison has no test or margin | Ordered, exhaustive readings; floor of 4 testable kinds; Fisher test on the 2×2 of independent units, else "broad, stress selectivity not shown" | accepted by researcher (decision 5.27); with Simes/BH chain (5.26) |
| R2 | Concern | MIT9313 high-density coculture (inhibitory, stress genes up per 10.1038/ismej.2016.70) and NATL2A coculture (reduced stress, hli depleted per 10.1038/ismej.2016.82) are not neutral; iron re-added went to "unclear" for the same reason | Move both (MIT9313 5×10^6 inoculum only) to unclear | accepted by researcher (decision 5.28) |
| R3 | Concern | NATL2A dark-tolerant line vs parent: stress-selected, phase-shifted, 7 diel time points — not a neutral contrast | Move to unclear | accepted by researcher (decision 5.28) |
| R4 | Concern | Experiments sharing a control are one kind but count separately in per-experiment shares (plastic 4 on 2 control sets; UV + mitomycin C; MIT9313 coculture inocula; nitrite + urea probably) | Count shares per independent control set, on both sides | accepted by researcher (decision 5.29) |
| R5 | Concern | "Kind up if any experiment up": plastic (4) and DNA damage, salt (2) get more chances than nitrogen, iron, phosphorus, darkness (1) | Within-kind Bonferroni (min p × independent units in the kind) before the any-of rule | accepted by researcher (decision 5.30) |
| R6 | Concern | Kind and strain cannot be separated; MIT9313 (9 hli genes) carries 3 of 7 kinds and most not-stress experiments | Name every kind as "kind (strain)"; report the not-stress comparison with and without MIT9313; compute per table the smallest hli count that could reach significance (power floor) before scoring | accepted by researcher (decision 5.31) |
| R7 | Concern | P2: the 24 shared genes are 4 ortholog groups replicated across strains; Pro-only copies are correlated; pooled mean dominated by NATL1A/NATL2A | Primary statistic = per-strain difference averaged over strains (shuffle within strain kept); each shared group reported; effective n of shared = 4 groups stated | accepted by researcher (decision 5.32) |
| R8 | Concern (unverified) | Multi-mapping reads in RNA-seq strains bias against near-identical Pro-only copies; "not measured" handling in the gene score undefined | Not measured excluded from the score; count-once sensitivity extended to identical copies in RNA-seq strains | accepted by researcher (decision 5.33) |
| R9 | Concern | Marker pass criterion undefined; tiny marker sets; no-marker experiments stay in the denominator | Pass = at least half the strain's markers called up at ≥1 kept time point; no-marker experiments only need the 10-gene rule and carry the flag | accepted by researcher (decision 5.34) |
| R10 | Concern | Random sets are calibrated by construction; hli's risk is clustering (tandem near-identical copies); pipeline for the check unstated | Run through the same calling pipeline; add block-structured random sets (runs of adjacent genes matching hli's block sizes) | accepted by researcher (decision 5.35) |
| R11 | Note | MED4 light controls share one dark control; it checks the pipeline, not sensitivity; no rule if fewer than 3 testable | State "fewer than 3 testable → method cannot be checked, stop"; describe as pipeline check | applied in proposal.md (clarification) |
| R12 | Note | UV is a light stress; a UV-only hit makes DNA damage "up" | Report which experiment carried the kind | applied in proposal.md (clarification) |
| R13 | Note | "about 100" Pro-only genes should be 123 | State 123 | applied in proposal.md (correction) |
| R14 | Note | BH family membership and raw-p start not stated; axenic darkness in shares unstated | Family = every kept target experiment incl. unclear and axenic darkness; raw p → Bonferroni → BH; axenic darkness out of the shares | applied in proposal.md (clarification) |
| R15 | Note | Ribosomal "questioned" has no action; "down" handling unstated | Flag "possibly growth-linked"; state that down counts as "not up" | applied in proposal.md (clarification) |
| R16 | Note | P2 alternative explanations: conserved groups may be functionally specialised; Pro-only mixes core and accessory groups | Add caveats; report core-Pro-only and accessory groups separately | applied in proposal.md (caveat + extra breakdown) |

# Proposal critical review — pass 2 (delta)

Reviewer: fresh `proposal-critic` agent, interpretation lens, 2026-12-05, over the changes for decisions 5.26–5.36 and R11–R16. Read: proposal.md, decisions_log.md, proposal_critical_review.md, spike/data/og_sizes.csv; explorer docs for gene_set_enrichment. No expression data opened; no files written (git status: only usage/ logs modified, as before the pass).

Verdict (reviewer): three Blockers, each a small text fix — random-set/block calibration read after correction cannot fail (D1); MED4 light conditions collapse into one unit (D2); "not measured" defined two ways (D3). Most important Concern: the gene-level shuffle in prediction 2 ignores the group structure (D4).

| # | Severity | Finding (reviewer, condensed verbatim) | Suggestion to researcher | Disposition |
|---|---|---|---|---|
| D1 | Blocker | Random sets/blocks compared to 5% after BH over ~20 units: per-unit rate ≈ 0.25% under the null, so a too-loose test still stays under 10%; "far above" has no number | Calibrate on unit p before BH (share of random-set units with p < 0.05: expect ≤ 5%, fail > 10%); blocks flagged if > 2× the random-set rate or > 10% | accepted by researcher (decision 5.39) |
| D2 | Blocker | MED4 light conditions share one dark control → one unit under 5.29; "3 of 4 conditions" cannot be read | Known-answer check read per experiment (Simes over time points), BH over the 4 conditions, outside the unit rule | accepted by researcher (decision 5.40) |
| D3 | Blocker | Described part: "not measured = absent from its tables" vs step 4: absence in significant-only tables = not significant | Use the step-4 definition in the described part | applied in proposal.md |
| D4 | Concern | P2 gene-level within-strain shuffle breaks tandem-copy clusters and repeated shared groups → anti-conservative p | Group-level shuffle (22 groups, 4 labelled shared; C(22,4) = 7,315 arrangements) as the reading's p, gene-level as nominal | accepted by researcher (decision 5.41) |
| D5 | Concern | "Testable kind/unit" undefined; power floor has no action; uninterpretable / below-floor / no testable time point could count as "not up" | Unit testable = ≥1 testable time point, marker pass (or no marker), above power floor; kind testable if ≥1 unit is; untestable units out of both Fisher sides | accepted by researcher (decision 5.42) |
| D6 | Concern | Without MIT9313: ~6 stress vs 2 not-stress units (min p 1/28); not-stress side may shrink under the 10-gene rule; 5 of ~7 not-stress units are MIT9313 (9 hli genes, low power); no tie-break | Fewer than 3 testable not-stress units → "stress selectivity not testable"; with-MIT9313 is the headline, without is a robustness label; power floor on both sides | accepted by researcher (decision 5.43) |
| D7 | Concern | P2 gene score per experiment conflicts with units (plastic, UV + mitomycin C double-counted); axenic darkness and uninterpretable experiments unstated | Score per unit, each unit weighing the same; axenic darkness and uninterpretable experiments left out | accepted by researcher (decision 5.44) |
| D8 | Concern | Described part: 11 ungrouped genes in og_sizes.csv include 5 kind-B genes (proposal says 6); smaller groups are 9, not 10 | 6 ungrouped hli genes (+5 kind B in the sensitivity view only); 9 smaller groups | applied in proposal.md |
| D9 | Concern | Agreement summary undefined (metric, pairs, not-measured, unit cell value, mixed calls); "stress-only" in MIT9313 depends on small not-stress tables | Pairs within one strain; cells where both measured; agreement = same call among cells where ≥1 gene called up/down; unit cell up if up at any kept time point, down if only down, "mixed" shown; limit stated | accepted by researcher (decision 5.45) |
| D10 | Note | NATL2A has 2 stress kinds after 5.28, not 3 | "strains with more than one stress kind (MIT9313 3, NATL2A 2)" | applied in proposal.md |
| D11 | Note | Unit and kind families can disagree; MED4 family unstated | State which call each reading uses; MED4 corrected in its own family | applied in proposal.md |
| D12 | Note | Simes needs every time point's raw p: include_nonsignificant=True; tool's p_adjust ignored | State it | applied in proposal.md |
| D13 | Note | Deliverables miss power-floor table, control results, with/without-MIT9313 Fisher, kind-call table | Add them | applied in proposal.md |

# Proposal critical review — pass 3 (delta)

Reviewer: fresh `proposal-critic` agent, interpretation lens, 2026-12-05, over the text implementing decisions 5.37–5.45 and D3, D8, D10–D13. Read: proposal.md, decisions_log.md, proposal_critical_review.md, og_sizes.csv, hli_group_breadth.csv, hli_breadth_by_strain.csv, genome_breadth_by_strain.csv. No expression data opened; no files written (git status: only usage/ logs modified).

Verdict (reviewer): one Blocker (E1: the multi-copy reference cannot be drawn — without hli the pool is smaller than the draw, with hli the draws are mostly hli); next most important E2 ("in line with the genome" over-claims), E3 (no rule for reversed), E5 (untestable units in the correction families).

| # | Severity | Finding (reviewer, condensed verbatim) | Suggestion to researcher | Disposition |
|---|---|---|---|---|
| E1 | Blocker | Multi-copy Pro-only pools 23/27/52/59 (AS9601, MIT9312, NATL1A, NATL2A) already hold 9/15/31/27 hli genes; without hli they are smaller than the needed draw; with hli the draws are mostly hli | Drop the random draws for this reference; report, per strain, the mean score of the genome's non-hli multi-copy Pro-only genes vs its shared genes as a described number | accepted by researcher (decision 5.46) |
| E2 | Concern | "In line with the genome" claimed whenever hli misses the 95th percentile, though the random spread is wide | Three outcomes: hli-specific / in line with the genome (genome difference > 0 and ≥ half of hli's) / not distinguishable from random genes; genome difference always reported | accepted by researcher (decision 5.47) |
| E3 | Concern | No rule for "reversed" | Reversed: below the 5th percentile → hli-specific (reversed) | applied in proposal.md |
| E4 | Concern | Random genes drawn singly → null too narrow vs hli's tandem copies (bias toward hli-specific); pool, units and counts unstated | Draw whole ortholog groups for the Pro-only side (matching hli's number of Pro-only groups per strain); pool = Cyanorak-group genes, hli excluded; same testable units; hli's scored-gene counts | accepted by researcher (decision 5.48) |
| E5 | Concern | Do untestable units stay in Simes/BH? Power-floor comparison undefined | Untestable units removed before Simes and both BH; kind BH over testable kinds; time point above floor if floor ≤ hli genes in its background; unit testable if ≥ 1 time point passes the 10-gene rule and the floor | applied in proposal.md |
| E6 | Concern | Calibration pooled or per strain unstated; block flag too sensitive if random rate ≈ 1% | Per strain and direction, testable units only, fail if any strain > 10%; blocks flagged above max(2× random rate, 5%) or above 10% | applied in proposal.md |
| E7 | Concern | Without-MIT9313 label has three states, two named; BH re-run unstated | "holds" / "does not hold" / "not testable without MIT9313"; uses the headline's corrected unit calls with MIT9313 removed afterwards | applied in proposal.md |
| E8 | Concern | Agreement pooling, units, MED4 line, "mixed" in categories, "not measured" scope unstated | Per strain then averaged over strains; all heatmap columns; MED4 its own line; mixed counts as up for "active"; not measured = not measured in all testable stress units | applied in proposal.md |
| E9 | Note | Unit-cell rules overlap | Order: mixed, up, down, not changed, not measured; partly measured units use measured time points | applied in proposal.md |
| E10 | Note | 1,545 is MED4; targets' minimum shared is 1,554 | Fix | applied in proposal.md |
| E11 | Note | 6th kind-B gene is MIT9303's (P9303_RS14740); p-value bullet fused; kept-time-point wording; strain-drop rule for the observed statistic; MED4 missing from references text | Fix wording; MED4 named in references and deliverable 4 | applied in proposal.md |

# Proposal critical review — pass 4 (delta)

Reviewer: fresh `proposal-critic` agent, interpretation lens, 2026-12-05, over the text implementing 5.46–5.48 and E3, E5–E11. Read: proposal.md, decisions_log.md 5.26–5.48, genome_breadth_by_strain.csv, hli_breadth_by_strain.csv, og_sizes.csv. No expression data opened; no files written (git status: only usage/ logs modified).

Verdict (reviewer): no Blockers; changes faithful to 5.46–5.48; four Concerns to fix before freezing (F1 whole-group draws cannot match gene counts; F2 genome difference includes hli; F3 whose power floor sets testable units for other sets; F4 kept time points have no direction).

| # | Severity | Finding (reviewer, condensed verbatim) | Suggestion to researcher | Disposition |
|---|---|---|---|---|
| F1 | Concern | hli's 37 NATL1A Pro-only genes sit in 12 groups; non-hli Pro-only groups are almost all single-copy, so 12 drawn groups give ~12–14 genes; gene counts cannot follow hli's | Match the group count, not the gene count; report drawn gene counts; gene-weighted mean in both; caveat that the null lacks copy correlation | applied in proposal.md (decision 5.49); awaiting researcher confirmation |
| F2 | Concern | Genome difference includes hli genes while the random pool excludes them | Compute the genome difference with hli excluded | applied in proposal.md (decision 5.49) |
| F3 | Concern | Power floor written for hli only; comparison and random sets' testable units unstated | hli's testable units used for every set | applied in proposal.md (decision 5.49) |
| F4 | Concern | Kept time points have no direction; units with no kept time point become "not measured"; testable-for-down undefined; untestable units as heatmap columns unstated | Kept if either direction passes; "not testable" cell; down defined like up; untestable units keep their column | applied in proposal.md |
| F5 | Note | Genome difference reporting when "no evidence either way" | Reported in every case | applied |
| F6 | Note | Replicates per strain or averaged unstated | Each replicate draws in every strain and is averaged like hli's statistic | applied |
| F7 | Note | "Single-copy" ambiguous | Single-copy in that strain | applied |
| F8 | Note | Multi-copy number: small pools; shared side unstated | Counts beside it; shared side = all non-hli shared genes | applied |
| F9 | Note | Without-MIT9313 is always "not testable" | "will read"; Deliverable 3 reworded | applied |
| F10 | Note | Strain with no testable stress unit | Drops out of prediction 2; genes shown "no testable stress unit" | applied |
| F11 | Note | Random-set rate 5–10% has no outcome | Pass with a flag | applied |

# Proposal critical review — pass 5 (simplified proposal, decision 5.50)

Reviewer: fresh `proposal-critic` agent, interpretation lens, 2026-12-06, over Approach to the end plus the header. Read: proposal.md, decisions_log.md, proposal_critical_review.md, og_sizes.csv, hli_group_breadth.csv. No expression data opened; no files written (git status: only usage/ logs modified).

Verdict (reviewer): no Blockers; the simplified test is valid; counts match; no leftovers of dropped parts; earlier Blockers stay closed or were dropped knowingly. Main weakness: the random-block control (G1) — its 10% cut has no clear meaning given operon co-induction, and it does not ask whether hli's own call rests on one block. Dropping plain random sets leaves no validity gap.

| # | Severity | Finding (reviewer, condensed verbatim) | Suggestion to researcher | Disposition |
|---|---|---|---|---|
| G1 | Concern | Random adjacent blocks: rate reflects operon co-induction and how much of the genome changed, not calibration; wrong contrast for "does hli's call rest on one block"; per unit or pooled unclear | Drop random blocks; instead re-run hli's unit p with each adjacent hli block counted as one gene (and with the top-contributing block removed); flag "could be a single gene block" if a unit's call is lost; folds into the count-once sensitivity check | accepted by researcher (decision 5.51) |
| G2 | Concern | Marker failure in a two-experiment unit (MIT0604) gives two answers; unit testability per direction unstated | Failed experiment removed from its unit; unit testable in a direction if any remaining experiment has a testable time point in that direction | applied in proposal.md |
| G3 | Note | Coculture arms' unit status and axenic darkness's place unstated | Arms are separate units; axenic darkness is not a unit, read only in the sensitivity check | applied in proposal.md |
| G4 | Note | "5 of them MIT9313" | "4–5 of them MIT9313" | applied in proposal.md |
| G5 | Note | Nothing rules out a verdict on prediction 2 | "No verdict on prediction 2; numbers reported, not judged against a threshold" | applied in proposal.md |
| G6 | Note | Ribosomal "as often" undefined | "called up in at least as many testable stress units as hli" | applied in proposal.md |
| G7 | Note | Synechococcus testability rules unstated | Synechococcus cells show gene calls with the same testability rules; no calls, no correction | applied in proposal.md |

# Proposal critical review — pass 6 (delta, decision 5.51 and G2–G7)

Reviewer: fresh `proposal-critic` agent, interpretation lens, 2026-12-06. Read: proposal.md, decisions_log.md, proposal_critical_review.md; one gene_neighbors call on MED4 PMM0001 (not hli). No expression data opened; no files written.

Verdict (reviewer): no Blockers; 5.51 applied consistently, nothing left over from dropped parts; ribosomal proteins plus the block check suffice as negative controls ("validity does not need more"); H1, H2, H4 each need one sentence.

| # | Severity | Finding (reviewer, condensed verbatim) | Suggestion | Disposition |
|---|---|---|---|---|
| H1 | Concern | Block check: "call lost" against what threshold; which time points the re-run uses | Re-run steps 1–3 on the same time points; lost if the new p, swapped in with other units unchanged, fails BH | applied in proposal.md |
| H2 | Concern | How blocks collapse in counts and background; significant-only tables | Only hli blocks collapsed; block in background if any member is; up if any member up; genome background with blocks as one gene | applied in proposal.md |
| H3 | Note | Direction and scope of the block check | Up only; mixed included; MED4 light control not checked | applied |
| H4 | Concern | Per-direction unit testability not carried to gene-level use | Unit testable in either direction counts for gene-level use | applied |
| H5 | Note | "Mixed" wording suggests time-point level | Both unit-level calls | applied |
| H6 | Note | MIT9301/MIT9303 genes would default to "not measured" | No category for strains with no testable stress unit | applied |
| H7 | Note | Block rule computable; RNA genes and contig/origin unstated | Gene order as the tool returns; no joining across contigs or origin; block file written before data | applied |
