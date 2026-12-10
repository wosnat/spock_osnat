# Gaps and friction

Tagged entries: [KG] [explorer] [template] [process]. Release test run (template 0.2.0-alpha.2, explorer 0.1.0-alpha.6, local dev KG 2aef5f4f-dirty).

- [KG] Three Synechococcus (PCC 7002, PCC 7942, UTEX 2973) are not in Cyanorak, so curated hli groups give zero members; hli there only by name/product. PCC 7942 locus tags are H6G84_* (non-reference assembly; cf. explorer ask X9).
- [KG] Psb34 product is spelled "high ligh-induced protein family" in five strains; a phrase search for "high light" misses it (here that is the desired outcome, by luck).
- [KG] 13 bare "chlorophyll a/b-binding protein" genes, mostly RS-only locus tags with annotation_quality 0, sit outside the Cyanorak hli groups in Prochlorococcus; possibly unassigned hli.
- [KG] MIT9301 thermal acclimation experiment has no DE table (table_scope null, gene_count 0).
- [explorer] list_experiments(organism="Prochlorococcus", limit=80) overflowed the MCP output limit (111k chars); summary + jq worked. A compact non-verbose row would help.
- [KG] 8 Cyanorak-annotated hli genes (AS9601, MIT0604, MIT9301, MIT9303, MIT9312, MIT9313) have no eggNOG group at all — same pattern as explorer ask X8 (eggNOG on Cyanorak-sequence genes).
- [KG] Ferrochelatase sits in an eggNOG group whose consensus product is 'high light inducible protein' (PCC 7942, Cyanobacteria level): eggNOG consensus names alone would over-call hli.

Methods milestone (2026-12-06):
- [explorer] `gene_set_enrichment` defaults differ: Python API `include_nonsignificant=True`, MCP `False`. Easy to get only significant rows from one path and all rows from the other.
- [explorer] `to_dataframe(list_experiments)` dropped the nested `timepoints` column on a Synechococcus call (UserWarning); time points had to come from `de_enrichment_inputs`.
- [explorer] For significant-only tables, `background='auto'` uses the organism's KG gene count (MIT9313 2,906) though the MIT9313 array lists 2,241 genes; the "genome" background is larger than any measured universe.
- [explorer] `response_matrix` reads genes absent from a `filtered_subset` table as "not_known"; our module (by the plan's rule) reads them as "not significant". Two readers of one table disagree on 3 marker cells.
- [KG] Apostrophes in publication titles come through as `^` (e.g. "the ocean^s most abundant"), also in references.md.
- [KG] MIT0604 lexA (EW14_1561) has no row in either all-genes DNA-damage table.
- [KG] MIT9313 nitrite and urea (and MED4 urea, cyanate): the KG cannot say whether the two arms share control arrays; design notes are identical but silent.
- [process] kg-coder applied one script patch through a shell heredoc against the no-heredoc rule; the script file is the record.
- [process] The MED4 light-onset control passed at the edge (3 of 4 testable, red light 7 genes changed); a plan's control minimum can bind on testability, not only on the response.

Analysis milestone (2026-12-06):
- [KG] There is no per-platform gene universe for MIT9313 microarrays. The 2,241-gene list we used as "the array" is the nitrogen-deprivation table's gene list. The iron study's table holds genes absent from it (23 of 41 up genes at 53 h; loci up to PMT_2832), so a true array universe for significant-only tables can't be built from the KG.
- [process] The methods friction entry above ("the MIT9313 array lists 2,241 genes") and decision M7 took one table's gene list as the platform's universe; the critic and the researcher accepted it. Both phase-A reviewers caught it when the check ran: the check is invalid for iron, and doesn't apply to RNA-seq (chitosan, vDOM). Cost: one re-run; no call affected.
- [process] Asked by the researcher: separate code review and results review of phase A. Both independently reproduced every unit call; they converged on the same Concern (check a) from different angles.

Evaluation milestone (2026-12-07):
- [gap] The KG does not record the light phase of the control arm at each sampling time for NATL2A extended darkness (Biller et al. 2018). The source paper (provided by the researcher) shows that all three sampled times (36, 40 and 48 h) fall in the controls' light period. A light-phase note in the control description would have resolved the darkness caveat inside the KG.
- [process] Corrected 2026-12-09: this entry first said the KG lacks the study's periodicity table (Table S4A). It does not: the table is loaded as boolean derived metrics on the NATL2A darkness experiments (`periodic_in_coculture_LD` etc.), and `genes_by_boolean_metric` gives 33 of our 43 NATL2A hli genes rhythmic in the cocultured light–dark controls, 10 in extended darkness (evaluation script 11). The Plan never listed the derived metrics attached to the experiments it chose; the paper now takes the number from the KG.
- [process] The "both directions" observation in Results came almost entirely from that one experiment (26 of 27 falls); the exploratory breakdown caught it before the Discussion was written.

## Release readiness — reflection (2026-12-07)

This analysis was the release test run: the first full control-validated analysis, from Plan to an approved evaluation, over four days (2026-12-04 to 2026-12-07; 103 commits: Plan 46, Methods 11, Analysis 26, Evaluation 20).

**Bottom line.** The research method is ready: the controls, the frozen method, the critics and the decisions log produced a result we can defend, including one we had to correct after the results. The package is not ready to release. None of the three versions is a release; Windows was not exercised; and the paper still needed about ten rounds of researcher steering, partly because the skill itself prescribes a Discussion the researcher rejected. Recommendation: one more internal alpha round on a pinned, released version triple, run on Windows, after fixing the release blockers below.

### What worked
- **Control-validated mode, end to end, for the first time.** The positive control (MED4 light) passed; the marker check removed two MIT0604 DNA-damage datasets before any *hli* result was seen; the targets were scored once. When darkness had to be set aside, the planned answer was still reported beside the new one (p = 0.12 planned, 0.18 without darkness), so the decision was transparent.
- **Fresh-context critics.** Three evaluation passes (0 Blockers; 6, 4 and 9 Concerns), plus two independent reviews of analysis phase A that converged on the same flaw. They caught over-claims the main thread wrote: "copy number does not explain" (only "alone"), "strengthened" for evidence from the same study, the dropped dependence on one urea experiment, and a "Table 1" clash.
- **Reproducibility.** Every exploratory recomputation (evaluation scripts 06–10) first reproduces the approved values by assertion; figure reruns are byte-identical; `versions.json` is stamped per milestone.
- **`decisions_log.md`** (A4–A19) carried every late change, including the darkness decision and the title choice.

### Release blockers
| # | Gap | Evidence | Fix |
|---|---|---|---|
| R1 | No released version triple. The explorer installs from `branch = "main"` although the `pyproject.toml` comment says "pinned git tag"; the KG is `0.0.0-dev`, local-dev, `-dirty`, and was rebuilt during the run (2aef5f4f at the Plan, a44993e8 from Methods on). An outside tester cannot reproduce this analysis. | `versions.json` in each milestone; `pyproject.toml` | Tag the explorer and pin the tag; publish a KG release; preflight should fail, not warn, on a dirty or local-dev KG in a release build. |
| R2 | The paper needed heavy steering, and the skill caused part of it. `research-notebook.md` "Discussion" tells Claude to open with a findings table, numbered meanings and a comparison table; the researcher found the result "reads more like a technical report than a discussion". Other rounds: written "for Claude Code, not a reader"; dense sentences; the term "shared"; an "over-complicated" prediction section; paragraphs without a bottom line. This is the second analysis with this friction (hli light stress, item 5: "a dozen rounds"). | Researcher feedback, about 10 rounds over Analysis and Evaluation | `research-notebook.md`: the Discussion is narrative (findings → meaning → open questions → next experiments), with one conceptual figure; findings table, comparison with other studies, MED4 verdicts and caveats go to a Supplementary Discussion. Results: one idea per sentence, reason → action → result for each check, a bottom line closing each paragraph, short sections with detail in the Supplementary Text. Add a "cold reader" pass (a fresh agent reads `paper.md` as a biologist) before the researcher reads it. |
| R3 | Windows was not exercised in this run (Linux). Earlier testers run Windows 11 with Git Bash, where heredoc and encoding failures recurred. | hli light stress item 11; this run on Linux | Run one full analysis on Windows from a fresh clone, following only the README. |

### Should fix before a wider release
| # | Gap | Evidence | Fix |
|---|---|---|---|
| S1 | A design fact outside the KG overturned a planned stress. The controls of NATL2A extended darkness were sampled in their light period, with *hli* cycling daily; this came to light only from the source paper the researcher supplied after the results. | Evaluation [gap] entry above; A-log darkness decision | KG: a light-phase field on time points and the source studies' periodicity tables. Skill: in the Plan, for any experiment that changes light or runs over hours, check what the controls' light schedule was at each sampling time, and ask the researcher if the KG is silent. |
| S2 | Explorer behaviour that can change a result or costs time. Can change a result: `gene_set_enrichment` defaults differ between the Python API (all rows) and MCP (significant only); `background='auto'` uses the organism's full gene count, larger than the measured universe. Friction: `to_dataframe` drops `timepoints`; `list_experiments` overflows the MCP output. | Methods entries above | Explorer fixes, or at least documented defaults in `docs://guide/conventions`. |
| S6 | The plan read genes absent from `filtered_subset` tables as "measured, not changed", treating them like significant-only tables; the explorer's `response_matrix` reads absence from a filtered subset as "not known" (3 control-gene results differed). The explorer's rule, by `table_scope`, is consistent. (Corrected 2026-12-09: first filed as significant-only tables, then as an explorer inconsistency.) | Methods entry above | Skill (Plan step 4): read absence by `table_scope` as the explorer does; word significant-only absence as "not reported as changed" and treat it as not known where the answer depends on it; check against `response_matrix` on the control genes. |
| S3 | The evaluation milestone became the paper-writing milestone (20 commits, three critic passes), echoing the unbounded analysis milestone last time (hli light stress, item 6). | Commit log; critic passes 1–3 | Either a separate "write-up" milestone after evaluation, or a rule that paper rewrites after the evaluation critic get a short delta pass of their own rather than holding the evaluation open. |
| S4 | Rewrites lost or staled content: the urea dependence was dropped in a Discussion rewrite, stale with-darkness numbers survived in tables, two "Table 1"s appeared. The critic caught all of them, but late. | Evaluation critic pass 3 | A numbers check in `build_paper.py`: every number in `paper.md` is listed with the data file it comes from, and the build flags numbers no file supports. |
| S5 | kg-coder changed something it was not asked to (renamed the MIT9313 phosphate condition), the second rule break after the shell heredoc in Methods. | Analysis friction; reverted | `kg-coder.md`: the run-manifest lists every label or text change, and labels are never renamed without an instruction. |

### Later (KG content)
No per-platform gene universe for microarrays; hli genes without eggNOG groups; misspelt products ("high ligh-induced"); apostrophes stored as `^`; Synechococcus strains outside Cyanorak; missing DE tables (MIT9301 thermal; MIT0604 lexA). Details in the entries above.

### Not tested in this run
Windows; a fresh clone following the README; exploratory mode (covered by hli light stress); a researcher new to Spock; the `recipes/` skill (still empty).

### After approval (2026-12-09)
- [KG] The MIT0604 DNA-damage experiments (Hackl et al. 2023) had their expression rows attached to the wrong genes (an author-id bridge that drifted along the genome; 1,888 of 1,964 placeable rows on a neighbour). The marker check removed both experiments, so no result used them, but the stated reason (markers fell) came from other genes. Fixed on a KG branch; with the corrected data the markers rise under mitomycin C. This analysis is to be rerun on the corrected KG (open issue A1 in `docs/release-0.2.0-alpha.3-open-issues.md`).
