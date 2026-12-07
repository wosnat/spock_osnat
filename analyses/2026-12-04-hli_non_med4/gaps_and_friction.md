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
- [gap] The KG does not record the light phase of the control arm at each sampling time for NATL2A extended darkness (Biller et al. 2018), and does not carry the study's 24-h periodicity table (Table S4A). The source paper (provided by the researcher) shows that all three sampled times (36, 40 and 48 h) fall in the controls' light period, and that 37 of 38 hli genes cycle daily in cocultured light–dark controls. A light-phase field on time points, plus the periodicity table, would have resolved the darkness caveat inside the KG.
- [process] The "both directions" observation in Results came almost entirely from that one experiment (26 of 27 falls); the exploratory breakdown caught it before the Discussion was written.
