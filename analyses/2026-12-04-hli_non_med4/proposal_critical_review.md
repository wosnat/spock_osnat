# Proposal critical review — pass 1

Reviewer: fresh `proposal-critic` agent, interpretation lens, 2026-12-05. Read: proposal.md, decisions_log.md, spike/data/experiment_classes.csv, qc_summary_by_experiment.csv, hli_group_breadth.csv; publication abstracts via list_publications. No target hli expression data opened. No files written (git status clean after the pass).

Verdict (reviewer): No Blockers. Most important: the Prediction 1 decision rule and its not-stress arm; two not-stress experiments are stress contrasts by their own abstracts, plus the dark-tolerant line's diel-phase confound; MIT9313 dominates; Prediction 2 should be analysed at the level of the four shared ortholog groups with a stratified effect size.

Dispositions are *awaiting the researcher* unless marked otherwise; the suggestion brought to the researcher is given with each.

| # | Severity | Finding (reviewer, condensed verbatim) | Suggestion to researcher | Disposition |
|---|---|---|---|---|
| R1 | Concern | P1 readings overlap (≥half kinds, 80% stress vs 60% not-stress fits both "general" and "moves in nearly everything") and leave a gap (42% vs 44%); no floor on testable kinds; share comparison has no test or margin | Ordered, exhaustive readings; floor of 4 testable kinds; Fisher test on the 2×2 of independent units, else "broad, stress selectivity not shown" | awaiting researcher |
| R2 | Concern | MIT9313 high-density coculture (inhibitory, stress genes up per 10.1038/ismej.2016.70) and NATL2A coculture (reduced stress, hli depleted per 10.1038/ismej.2016.82) are not neutral; iron re-added went to "unclear" for the same reason | Move both (MIT9313 5×10^6 inoculum only) to unclear | awaiting researcher |
| R3 | Concern | NATL2A dark-tolerant line vs parent: stress-selected, phase-shifted, 7 diel time points — not a neutral contrast | Move to unclear | awaiting researcher |
| R4 | Concern | Experiments sharing a control are one kind but count separately in per-experiment shares (plastic 4 on 2 control sets; UV + mitomycin C; MIT9313 coculture inocula; nitrite + urea probably) | Count shares per independent control set, on both sides | awaiting researcher |
| R5 | Concern | "Kind up if any experiment up": plastic (4) and DNA damage, salt (2) get more chances than nitrogen, iron, phosphorus, darkness (1) | Within-kind Bonferroni (min p × independent units in the kind) before the any-of rule | awaiting researcher |
| R6 | Concern | Kind and strain cannot be separated; MIT9313 (9 hli genes) carries 3 of 7 kinds and most not-stress experiments | Name every kind as "kind (strain)"; report the not-stress comparison with and without MIT9313; compute per table the smallest hli count that could reach significance (power floor) before scoring | awaiting researcher |
| R7 | Concern | P2: the 24 shared genes are 4 ortholog groups replicated across strains; Pro-only copies are correlated; pooled mean dominated by NATL1A/NATL2A | Primary statistic = per-strain difference averaged over strains (shuffle within strain kept); each shared group reported; effective n of shared = 4 groups stated | awaiting researcher |
| R8 | Concern (unverified) | Multi-mapping reads in RNA-seq strains bias against near-identical Pro-only copies; "not measured" handling in the gene score undefined | Not measured excluded from the score; count-once sensitivity extended to identical copies in RNA-seq strains | awaiting researcher |
| R9 | Concern | Marker pass criterion undefined; tiny marker sets; no-marker experiments stay in the denominator | Pass = at least half the strain's markers called up at ≥1 kept time point; no-marker experiments only need the 10-gene rule and carry the flag | awaiting researcher |
| R10 | Concern | Random sets are calibrated by construction; hli's risk is clustering (tandem near-identical copies); pipeline for the check unstated | Run through the same calling pipeline; add block-structured random sets (runs of adjacent genes matching hli's block sizes) | awaiting researcher |
| R11 | Note | MED4 light controls share one dark control; it checks the pipeline, not sensitivity; no rule if fewer than 3 testable | State "fewer than 3 testable → method cannot be checked, stop"; describe as pipeline check | to apply (clarification) |
| R12 | Note | UV is a light stress; a UV-only hit makes DNA damage "up" | Report which experiment carried the kind | to apply (clarification) |
| R13 | Note | "about 100" Pro-only genes should be 123 | State 123 | to apply (correction) |
| R14 | Note | BH family membership and raw-p start not stated; axenic darkness in shares unstated | Family = every kept target experiment incl. unclear and axenic darkness; raw p → Bonferroni → BH; axenic darkness out of the shares | to apply (clarification) |
| R15 | Note | Ribosomal "questioned" has no action; "down" handling unstated | Flag "possibly growth-linked"; state that down counts as "not up" | to apply (clarification) |
| R16 | Note | P2 alternative explanations: conserved groups may be functionally specialised; Pro-only mixes core and accessory groups | Add caveats; report core-Pro-only and accessory groups separately | to apply (caveat + extra breakdown) |
