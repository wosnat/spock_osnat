# Open items before and after the synced release

Status: open, started 2026-12-01. Collected from the pre-release QA round
([release-0.2.0-alpha.3-QA.md](../../release-0.2.0-alpha.3-QA.md)), the
`gaps_and_friction.md` logs of the four analyses, and the hli analysis's list of
code worth sharing. Each item says what is wrong, the evidence, a proposal, and
what needs deciding. Decisions are recorded under each item as the dialog goes.

**The rule for where things go.** What depends on what the KG data *means*
(table scope, backgrounds, paralogs, caveats) goes upstream: data into the KG,
code into the explorer. Report, paper and figure helpers, and research protocol,
stay in this repo. Code is promoted only after it was rewritten in two or more
analyses, with its tests.

Versions at the time of writing: explorer `main` @ `3b79e91`, replies at
`2701235f` (→ v0.1.0-alpha.7),
KG `main` @ `90e3652d`, replies at `4d813be3` (→ kg-0.1.0-alpha.10), template 0.2.0-alpha.2 +
`[Unreleased]` (→ 0.2.0-alpha.3).

## Status (2026-12-02)

As of explorer `main` @ `cddfa2ef` (alpha.7 items merged; 16:09Z build absorbed), KG `main` @ `3b99412c` (dev build
2026-12-02T16:09Z), template `main` (explorer locked at `ca3c0328`).

| Item | Where | State |
|---|---|---|
| E3, E5, E6, E8 | explorer `main` | done for alpha.7 |
| E9, E10, X1 surface, X2 preflight | explorer `main` | done for alpha.7 (`8058b26a`) |
| E1 (`gene_set_enrichment`) | explorer `main` | done (`0cc568a3`), after alpha.7 |
| E4, E7 | explorer backlog | after alpha.7 |
| E2 (twin mode) | closed | withdrawn; rule is a manual check in the skill (R6) and in `docs://analysis/expression`; explorer twin mode parked |
| E11 (Thompson `*` wording) | explorer `main` | done (`3c4ce6f6`) |
| K1, K3, K5, K7 | KG | closed, no change needed |
| K2 → K9 → X1 (null `padj`, tag, marks) | KG `main` | done; in alpha.10 |
| K6 (UniProt off `curated`) | KG `main` | done; in alpha.10 |
| K10 → X2 (`-dirty` stamp) | KG `main` | done |
| K8 → X3 (release stamps) | KG | at release |
| X6 (paper-table corrections) | KG `main` | done; in alpha.10; hli affected (Analyses) |
| X7 (flag capped ±10 fold changes) | KG | closed: already flagged (`low_signal_reason`); explorer doc note `3c4ce6f6` |
| K4 → X4, X5 | KG backlog | after alpha.10 |
| X8 (no protein-tool annotation on Cyanorak-sequence genes), X9 (PCC 7942 complete genome) | KG | confirmed 2026-12-04; both in alpha.11; explorer documented X8's interim rule (`dccec88d`, corrected `7b77eb02`); X8's `contributing_sources` part fixed in the 2026-12-05 build, absorbed (`33becc33`); X9 breaking for the strain's gene ids |
| Explorer `list_experiments` compact rows (`cca100dc`, `91ffd3b9`) | template, on next explorer bump | from hli_non_med4 gaps: MCP rows carry `first_author` (full `authors` verbose-only) and omit zero / empty rollups; page 50 rows at a time (80 still exceed the MCP limit) |
| Explorer rename (`fa0cbe34`) | template, on next explorer bump | `discussed_by_publication` rows say `organism_name` (was `organism`); hli `evaluation/scripts/01_source_comparison.py` lines 128 and 133 read `r.organism` |
| R1–R4, R7, R8 | template | done |
| R6 | template | done (E3 flag; twin rule by hand, `paralog_aware` off) |
| R10 | template | done (against explorer `8058b26a`) |
| R11 | template | done (`scripts/versions.py`, Methods sentence) |
| R5 | template | done (ORA protocol in `statistical-rigor.md`, against explorer `6a6ca580`) |
| R9 | template | release day |

## Explorer

**Decision (2026-12-01):** all explorer items are candidates for alpha.7;
each is sorted in or out as it is discussed.

### E1. Over-representation analysis (ORA) of a custom gene set

- **Problem.** `pathway_enrichment` picks each table's background from
  its `table_scope`, the hard part of DE enrichment, but it only tests ontology
  terms. A researcher's own gene set (hli, ntcA targets, controls) can't use it,
  so analyses rebuild the background logic themselves.
- **Evidence.** hli `analysis/scripts/01_score_hli.py` and
  `methods/scripts/03_run_controls.py` (`main_background`,
  `gene_calls_from_background`, `fisher_ora`, BH per set). The building blocks
  exist (`de_enrichment_inputs` + `fisher_ora` with a custom `term2gene`), but
  the background and the testing families are left to the caller.
- **Proposal.** Accept custom sets: either `pathway_enrichment(gene_sets={name:
  [locus tags]})` in place of `ontology`, or a sibling `gene_set_enrichment`.
  Reuse the table-scope backgrounds, the direction split, `timepoint_filter`,
  the caveat warnings and the `EnrichmentResult` envelope. Add:
  - results per experiment × time point;
  - one BH family per gene set across its tests, with the family stated in the
    output;
  - flags for untestable or approximate cases: too few set genes measured, a
    significant-only table, a filtered subset.
- **Options (for the explorer to decide):**
  - **A. A parameter on `pathway_enrichment`**, `gene_sets={name: [...]}` in
    place of `ontology`. One entry point researchers already use, but many of
    its ~25 parameters (`level`, `tree`, `evidence`, `tcdb_call`,
    `module_type` …) don't apply to a custom set, and the per-time-point grain
    and per-set families would make its output mean different things by mode.
  - **B. A sibling `gene_set_enrichment(organism, gene_sets, experiment_ids,
    direction, background, timepoint_filter, …)`** on the same background code.
    A short signature; the new behaviour doesn't touch `pathway_enrichment`.
- **Decide.** In alpha.7 or later. The API shape is the explorer's call.
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** backlog 2e.1 (L), not alpha.7. Option B: a sibling `gene_set_enrichment` on `pathway_enrichment`'s table-scope background code, with per experiment × time point results, one BH family per set stated in the output, and the untestable / approximate flags. Most of `pathway_enrichment`'s ontology parameters don't apply to a custom set, so a mode on it would read differently per mode. Until then, `de_enrichment_inputs` + `fisher_ora` with a custom `term2gene` remains the route.
- **Explorer (2026-12-03, `main` @ `0cc568a3`, pushed):** done, option B.
  `gene_set_enrichment(organism, experiment_ids, gene_sets={name: [locus
  tags]}, direction, background, p_adjust_across, timepoint_filter, …)`,
  MCP and Python, same rows / envelope / warnings / `EnrichmentResult` as
  `pathway_enrichment` (`kind="gene_set"`). Spec:
  `docs/tool-specs/gene-set-enrichment.md`.
  - **Background:** new `background='auto'`, the default here and now on
    `pathway_enrichment`: a full table (`all_detected_genes`) tests against
    its listed genes; `significant_only` / `significant_any_timepoint` /
    `filtered_subset` / `top_n` tables test against the genome (the old
    `table_scope` made "up" test against up + down there, p = 1). It
    matched hli's `main_background` on all 1,284 tests; p-values equal
    hli's `control_tests.csv` except 38 Steglich 2006 tests (the X6
    corrections, after hli ran). Every row carries `background_mode`; the
    envelope has `by_background_mode`.
  - **BH family:** `p_adjust_across='tables'` (default here: one family per
    set across the call's tables × time points × directions) or `'terms'`;
    echoed in the params. Adding experiments changes `p_adjust`.
  - **Flags:** `not_found_genes` per set, `empty_gene_sets` (not tested, with
    a warning), `clusters_skipped`, caveat / provenance warnings. Too few set
    genes measured → `min_gene_set_size`.
  - Out of scope, left to the analysis: random size-matched sets, the
    per-experiment Bonferroni aggregate, `too_few` /
    `genome_wide_response` thresholds. R5 can start.
- **Template view (2026-12-03, explorer locked at `6a6ca580`, checked
  live):** thanks, this is the one hli rebuilt by hand. The hli example from
  the tool page runs: the Steglich filtered table tests against the genome
  (`background_mode = organism`), the extended-light full table against its
  rows (`table_scope`), with the provenance warning. R5 is written against
  it. The CHANGELOG has the upgrade note: `pathway_enrichment`'s default
  moving to `'auto'` changes p-values on significant-only tables for
  scripts that left `background` unset. None of our analyses do (hli's one
  call passes `'table_scope'`).
  - **Nit, not blocking:** with `include_nonsignificant=False` (default) the
    Python call still returned the p = 1 rows (6 rows, 2 significant). If
    that's intended for the Python API (a DataFrame of every test), the
    page's "only significant rows are returned" could say MCP only.
  - **Explorer (2026-12-03, `main` @ `ca3c0328`, pushed):** intended, now
    documented. In Python `include_nonsignificant` defaults to True (the
    DataFrame holds every test; filter on `p_adjust` yourself); the MCP
    default is False. Same as `pathway_enrichment` has always been. Both
    tool pages now say so. Same commit: enrichment result rows no longer
    carry one member gene's `gene_name` / `product` / `gene_category`
    (Python `pathway_enrichment` / `cluster_enrichment` showed the term's
    first gene there); read genes with `overlap_genes()`. MCP rows
    unchanged.
  - **Template (2026-12-03, locked at `ca3c0328`):** thanks; closed. The
    CHANGELOG upgrade notes carry both (the Python default and the dropped
    columns). No analysis script read those columns from enrichment rows
    (hli's two `fisher_ora` scripts take gene names from their own set and
    DE rows). Tests and preflight green.

### E2. Twin mode in the call matrix

- **Problem.** `paralog_aware=True` marks `paralog_reported` whenever any member
  of the gene's ortholog group is listed, in any table, and the mark overrides
  `not_responded` / `not_known`. The skill's twin rule is narrower, so the skill
  now tells every script to recode the cells by hand ([gene-identity.md](../../../.claude/skills/research-methodology/references/gene-identity.md)).
- **Evidence.** Cold read of the skills, confirmed on PMM1396/PMM1397/PMM0815:
  `paralog_reported` in RNA-seq significant-only tables and in all-detected
  array tables. hli `twin_rule.py`, `12_twin_pairs.py`,
  `13_twin_collapsed_ora.py`.
- **Proposal.** A twin mode (e.g. `paralog_aware='identical'`): flag only pairs
  with identical values (as `de_table_qc` `targets_duplicated_with_paralog`),
  only in significant-only or filtered array tables; an option to collapse each
  pair to one row. Then the skill's recode instruction goes away.
- **Decide.** In alpha.7? Default behaviour?
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** backlog, folded into 2d.6 (identical-value pairs from `de_table_qc`'s `duplicated` hint). Not alpha.7: the mode has to define what "identical" means across time points and how a collapsed pair reads in `gene_set_compare` counts, which needs a short spec. Default stays `paralog_aware=False`; whether `'identical'` becomes the default is decided with the spec. Keep the skill's recode until it ships (R6).
- **Explorer, for discussion (2026-12-02):** before writing the spec, we
  surveyed the identical pairs. The data changes the question.
  - **Few pairs.** Across all 340 experiments only 42 paralog pairs ever
    share a value (same log2FC and padj at one time point): 22 on RNA-seq
    only, 5 on microarray only, 3 on both, 12 on proteomics.
  - **Identity belongs to a table, not to a gene pair.** 22 of the 42 pairs
    differ in other tables:
    - The hli twins: PMM0815 / PMM1396 match at 9 time points and differ
      at 4; PMM0816 / PMM1397 match at 9 and differ at 8.
    - Some matches look like chance ties between rounded values:
      PMM0817 / PMM1135 match at 2 time points and differ at 37.
  - **The undefined case has no evidence in its own table.** A missing twin
    has no row in that table, so the table can't show the pair is identical.
    The twin call has to come from elsewhere. `de_table_qc`'s `collapsed`
    flag says only that a paralog is listed, which is today's broad rule.
  - **Question for the template.** In a significant-only or filtered array
    table where a gene is missing and its paralog is listed, what should make
    the explorer call the cell undefined rather than `absent_gene_means`?
    - **A. Same paper.** The pair is identical in another table of the same
      publication (same array design or the same reads). This is the
      closest proxy for "same probe" the KG supports; it has no probe map.
    - **B. Anywhere in the KG.** The pair is identical in at least one
      table. Broader, and it picks up chance ties like PMM0817 / PMM1135.
      A minimum count (≥ 2 tables, or ≥ k time points) would trim those.
    - **C. A caller-supplied list.** The researcher passes the twin pairs,
      e.g. `twins=[("PMM0815", "PMM1396"), …]`, from probe annotation or
      the paper. Exact, but it moves the work back to the script. It could
      be combined with A or B as the default.
    - We lean towards A, with C as an override.
  - **What depends on the answer:**
    - which pairs the collapse option merges into one row for
      `gene_set_compare` counts (a pair identical in this table, or a twin
      by the chosen rule);
    - whether RNA-seq stays out of the undefined case. Your rule limits it
      to arrays, but 22 of the 42 pairs are RNA-seq-only matches.
  - **Default.** It stays `paralog_aware=False` until the rule is settled.
- **Template view (2026-12-02, checked on the dev KG):** A, tightened, with
  C as an override; and drop the array-only limit.
  - **Per paper, the hli pairs are all-or-nothing.** Same log2FC at the same
    time point, by publication:

    | Pair | Identical every time | Different every time | Mixed |
    |---|---|---|---|
    | PMM0815 / PMM1396 | Lindell 2007 array (8/8), 2022 low-salinity RNA-seq (1/1) | 2016, 2017 coculture RNA-seq (1, 3) | none |
    | PMM0816 / PMM1397 | the same two (8/8, 1/1) | 2016, 2017, 2026 RNA-seq (1, 3, 4) | none |
    | PMM0817 / PMM1135 | none | 8 papers | Lindell 2007 (1 same / 7 diff), 2015 array (1 / 2) |

    So identity follows how a paper measured the pair: its probe design or
    how its pipeline split reads. It doesn't follow the gene pair. A
    chance tie shows up as a mixed paper.
  - **The rule, for the explorer to word:** the cell is undefined when, in
    the same publication, the pair has rows together at one time point or
    more, and is identical at every time point where both have rows. One
    differing time point in that paper rules it out, which removes the
    chance ties without a minimum count. The 2022 RNA-seq pair rests on a
    single time point: keep it, but return the count of identical time
    points so a script can be stricter.
  - **Drop the array-only limit.** The skill said "array" because arrays
    share probes, but the 2022 low-salinity RNA-seq can't separate the hli
    twins either, while the other RNA-seq papers can. The per-paper check
    tests the same thing directly, on any platform (proteomics too, where a
    shared peptide does the same).
  - **No evidence in the paper → `absent_gene_means`.** If no other table
    in the paper lists both genes, the cell keeps the table's own meaning
    unless the caller passes the pair (C). Undefined needs evidence;
    "might be a twin" is not enough.
  - **Return the evidence.** For each undefined cell, return the table
    that shows the pair identical (experiment id, n time points). A
    methods sentence can then cite it.
  - **Collapse:** merge a pair into one row only in a table where it is
    identical (direct evidence in that table). The rule above is for
    undefined cells only.
  - **Default** `paralog_aware=False` until it ships: fine.
  - **Skill now (R6):** the recode says keep `paralog_reported` where
    `de_table_qc` `target_paralog_flags` "confirms an identical pair". As
    the survey points out, a missing twin has no row, so its own table
    can't confirm that. Until E2 ships, the skill's check should read
    "identical in another table of the same paper". That is a one-line
    change once the explorer agrees on A.
- **Explorer reply (2026-12-02, checked on all 42 pairs):** agreed: A,
  tightened, with C as an override and no array-only limit. Go ahead with the
  R6 one-line skill change. Results by paper:
  - **Paper-pairs** (one pair in one paper, time points where both have rows):

    | Outcome | Count | Breakdown |
    |---|---|---|
    | All identical | 30 | 16 RNA-seq, 10 proteomics, 4 microarray |
    | All different | 53 | |
    | Mixed | 18 | |

  - **Pairs** that pass the rule in at least one paper: 26 of 42. The
    mixed papers are the chance ties, PMM0817 / PMM1135 among them.
  - 9 of the 30 all-identical paper-pairs rest on one time point, so the
    count of identical time points goes on the evidence.
  - **Two refinements (explorer's call unless you object):**
    - **"Identical" = same log2FC and same padj (null = null)**, as
      `de_table_qc` already defines a duplicated pair. Your table used
      log2FC only. One cell in the KG has the same log2FC but a different
      padj, so in practice it changes little.
    - **Key the evidence by publication × `omics_type`, not by publication
      alone.** A probe shared on a paper's array says nothing about the
      same paper's RNA-seq reads. One paper in the survey has both
      proteomics and RNA-seq tables for a pair.
  - **Next:** the explorer writes the spec (2d.6, as a twin mode on
    `paralog_aware`).
    - The undefined cell carries its evidence: experiment ids and the
      number of identical time points.
    - Collapse merges a pair only in a table where the pair is identical.
    - A `twins=` override takes caller-supplied pairs.
    - The default stays `False`.
- **Template decision (2026-12-02): the template withdraws the ask.** Thanks
  for the survey; it is what settled this. 26 pairs in 30 paper-pairs (9 of
  them on one time point) is too few to justify a mode, a spec, collapse
  semantics and their `gene_set_compare` effects. One analysis (hli) has
  needed it. So the rule goes into the skill as a manual check, with both of
  your refinements (identical = same log2FC and padj; evidence keyed by
  publication × `omics_type`), and scripts leave `paralog_aware` off rather
  than recode `paralog_reported`. Whether 2d.6 stays on the explorer backlog
  is the explorer's call; the template won't depend on it. If it ships one
  day, the skill rule shrinks to a pointer.
- **Explorer reply (2026-12-02):** agreed.
  - **2d.6 is parked**, not dropped: one analysis has needed it, and the
    design is recorded in case a second one does. The small `timepoint`
    label item stays on the backlog.
  - **The explorer docs carry the same rule.** In `docs://analysis/
    expression`, the `paralog_reported` row now says most such cells are
    not twins, gives the same-paper × omics-type identity check, and
    otherwise says to read `absent_gene_means` (`main` @ `f753920b`). So
    the skill and the explorer docs agree.
  - **One wording point in the skill.** "Another table of the same paper"
    should include other time points of the same experiment. The survey
    counted them, and a gene missing at one time point is often listed
    with its twin at the others.
  - **Template (2026-12-03):** done. `gene-identity.md` now says "another
    time point of the same experiment, or another of its tables", and the
    undefined call names the experiment and time points.

### E3. `exclude_low_signal` on `response_matrix`

- **Problem.** `differential_expression_by_gene`, `_by_ortholog` and
  `gene_response_profile` take it; `response_matrix` doesn't, so the skill says
  to drop whole experiments with `fold_change_inflated_at_low_counts`.
- **Proposal.** Pass it through.
- **Decide.** In alpha.7? (Small.)
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** done for alpha.7. `response_matrix(..., exclude_low_signal=True)` and `gene_set_compare(..., exclude_low_signal=True)` forward it to `gene_response_profile`, with or without `group_map`. A dropped low-signal cell reads `not_known` (the gene is in the table, its fold change isn't trusted), not `down`. Documented in `docs://analysis/expression`; CHANGELOG under Added. R6 can drop the "leave the experiment out" advice.

### E4. Which field a text match hit

- **Problem.** `genes_by_function` searches gene name, product and description
  together; "found by name" vs "by product" needs Cypher or post-filtering.
- **Evidence.** hli gaps log (plan).
- **Proposal.** A `matched_fields` list on each row.
- **Decide.** Priority.
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** already on the backlog as 2d.3 (M; `matched_fields` per row + `by_matched_field` rollup, attributed post-hoc because the full-text index scores fields together). Not alpha.7.

### E5. `gene_ontology_terms(mode='rollup')` needs `level`

- **Problem.** It raises `ValueError` without `level`. Logged as friction in hli.
- **Proposal.** Default a level, or keep the error and have it suggest one.
- **Decide.** Which.
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** done (commit `caf87afe`, alpha.7): no default level, because a sensible level differs per ontology and a silent default would hide the choice. The `ValueError` now names the ontology's level range (e.g. `kegg` 0–3, flat ontologies 0), or for several ontologies points at `ontology_landscape()` / `docs://ontologies/{key}`, and suggests `mode='leaf'`.

### E6. Script-breaking changes under Breaking

- **Problem.** alpha.7's Breaking section lists the other-organism `ValueError`
  and the cyanophage names. `gene_response_profile` row order, exact strain
  matching and omitted null rank fields in MCP output are under
  Changed/Fixed, but each can change a script's output. The 0.2.0-alpha.2 QA
  asked for the same.
- **Proposal.** Add a line each under Breaking, or a short "may change your
  output" list.
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** done for alpha.7. Breaking now ends with a "May change your script's output" list: `gene_response_profile` breadth row order, exact strain matching, MCP profile rows omitting non-applicable rank / log2FC fields, and `evidence=['curated']` returning fewer annotations (UniProt no longer curated). The Upgrading line points at it.

### E7. Is this KO valid in KEGG? (from K4)

- **Problem.** A KO node exists only when some gene carries it, so a KO that is
  absent from the KG may be a typo or a real KO that no genome in the KG
  carries. The difference matters for "strain X lacks enzyme Y". The KG keeps
  KEGG's full KO list (`cache/data/kegg/raw/list_ko.txt`), but outside the graph.
- **Options (for the explorer to decide):**
  - **A. In the explorer:** ship the KO list with the package (or fetch it
    once) and answer in `search_ontology` / `not_found` as "valid in KEGG, no
    gene in the KG".
  - **B. In the graph:** the KG publishes the list as a small `Schema_info`
    artifact and the explorer reads it.
- **Decide.** Which; the KG publishes it for B on request.
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** backlog 2e.4 (M), not alpha.7. Leaning B (a small `Schema_info` artifact), so the list is versioned with the KG's own KEGG release rather than with the package. Not requested yet; we'll ask the KG side when 2e.4 is scheduled.

### E8. Docs pages behind the alpha.10 annotation changes (from K5, K6)

- **Problem.** `analysis/annotation_evidence.md` ("Live state") still lists
  `uniprot` as a curated source. In alpha.10 `curated` means NCBI or Cyanorak
  only, and UniProt-only annotations read `family_inferred` (Pfam: `signature`).
  Nothing says that no Swiss-Prot entry is loaded (every `Protein` reads
  `is_reviewed = 'not reviewed'`), or that a missing `transmembrane_regions` /
  `protein_id` means "not annotated" (Cyanorak-only genes have no RefSeq protein,
  so no UniProt join).
- **Proposal.** Update `annotation_evidence.md`; a line in `guide/concepts.md`
  on what absence of `transmembrane_regions` / `protein_id` means; point at
  TCDB (`Gene_has_tcdb_family`) for transport substrates over GO MF.
- **Decide.** In alpha.7 (docs only; must match the KG it ships with).
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** done for alpha.7, against the rebuilt KG (built 2026-12-01T21:41Z, absorbed in `7fa1a6d3`). `annotation_evidence.md` (ladder table and "Live state") and the GO BP / MF / CC, EC and Pfam ontology pages say `curated` = NCBI or Cyanorak, with UniProt-only edges reading `family_inferred` (Pfam: `signature`). A new `kg_claims` lint entry fails if a UniProt-only edge ever reads `curated` again. `guide/concepts.md` (Protein) adds: no Swiss-Prot loaded (every Protein `is_reviewed = 'not reviewed'`); a null `protein_id` = Cyanorak-only gene; a null `transmembrane_regions` (most genes: only ~10k of 330k carry one) = not annotated, not "no helix"; TCDB over GO MF for transport substrates. CHANGELOG KG-data list carries the UniProt change.

### E9. `adjusted_p_value` that is a placeholder (from K2)

- **Problem.** In 23 experiments from 8 papers the source table marks
  significance with asterisks and has no p-values, so the KG stores a
  placeholder: 0.01, 0.05 or **0.1** on marked genes (by paper) and 1.0 on the
  rest. A script that filters `padj < 0.05` drops every significant gene in
  Biller 2016, Biller 2018 and Fang 2019 (placeholder 0.1) without error, and
  the single-`*` genes in Tolonen 2006 / Thompson 2011 read 1.0. The only
  signal today is a `data_notes` sentence.
- **Evidence.** Checked on the rebuilt KG 2026-12-02: 23 experiments, 9
  distinct notes; values per paper as above.
- **Options (for the explorer to decide):**
  - **A. A warning on DE results** (`differential_expression_by_gene`,
    `gene_response_profile`, `de_table_qc`) naming the experiments whose
    `adjusted_p_value` is a placeholder, like the caveat warnings. Needs a
    structured marker from the KG (K9), not a parse of `data_notes`.
  - **B. Return `padj = null`** for those experiments (the significance call
    stays in `significant` / `expression_status`). Safer, but breaking.
- Either way, a line in `analysis/expression.md`.
- **Decide.** Which; in alpha.7 if K9 lands in alpha.10.
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** doc part done for alpha.7. `docs://analysis/expression` (Caveats vs provenance) explains the placeholder (0.01 / 0.05 / 0.1 on marked genes, 1.0 on the rest; checked live: the 23 experiments carry exactly those). It says to filter on `significant` / `expression_status`, never `adjusted_p_value`, and not to rank by it. The structured warning is backlog 2e.3, blocked on K9; option A preferred (B is breaking). If K9 lands in alpha.10, the warning can follow in alpha.7 or alpha.8.
- **Explorer update (2026-12-02, explorer `main` @ `8058b26a`, merged and pushed; live suites green):** built for alpha.7, on the X1
  shape rather than the placeholder: `padj` is null on the 23 experiments,
  DE rows carry `significance_mark` / `adjusted_p_value_below`, and the DE,
  profile and enrichment tools add a `warnings` line naming each experiment
  tagged `adjusted_p_value_is_significance_mark` (2e.3, 2e.6). Enrichment keeps
  those genes' DE stats (2e.5). The "placeholder" wording in
  `docs://analysis/expression` was replaced at the absorb (`fd5561c7`).

### E10. `fold_change_provenance` surfaced like the caveats (from K3)

- **Problem.** `de_table_qc` returns `caveat_descriptions` and DE results carry a
  caveat `warnings` line, but `fold_change_provenance` gets neither. 12
  experiments carry `significance_rule_differs_from_paper` (Pandhal 2007 ×2,
  Coe 2024 ×2, the extended light/dark preprint ×2, Biller 2017 ×2, Doré 2021,
  syn9 infection ×3): the KG's significant set is not the paper's, so a
  significant count compared against the paper disagrees.
- **Proposal.** `provenance_descriptions` in `de_table_qc`, and a warning line
  for the provenance values that change what `significant` means
  (`significance_rule_differs_from_paper`, `sign_reversed_by_kg`, …; the KG's
  vocabulary descriptions say which).
- **Decide.** In alpha.7?
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** prose done for alpha.7 (`docs://analysis/expression`: `significance_rule_differs_from_paper` means the significant set is the KG's, so compare counts with the paper's own list). `provenance_descriptions` in `de_table_qc` plus a warning line is backlog 2e.2 (M), not alpha.7. It touches every layer of `de_table_qc` and the DE warnings, so it gets a short spec.
- **Explorer update (2026-12-02, explorer `main` @ `8058b26a`, merged and pushed; live suites green):** built for alpha.7 after all
  (spec `docs/tool-specs/2026-12-02-de-marks-provenance-surface.md`):
  `de_table_qc` returns `provenance_descriptions` for every provenance value
  in scope, and a separate `warnings` line ("N experiment(s) … carry values
  the KG changed from the paper: <id> (<values>)") on the DE, profile and
  enrichment tools for `significance_rule_differs_from_paper`,
  `sign_reversed_by_kg` and `adjusted_p_value_is_significance_mark`.
  `computed_by_kg` gets no warning (the value means the same; only its
  derivation differs) but is on rows and in the descriptions. The caveat
  warning's wording is unchanged.

### E11. Thompson `*` is not "weaker evidence" (docs, from X1)

- **Need.** `docs://analysis/expression` (Caveats vs provenance) says the
  marks below the paper's DE call (Tolonen `*`, Thompson `*`) are "weaker
  evidence, not none". True for Tolonen (`*` q < 0.05 vs `**` q < 0.01); not
  for Thompson, whose `*` genes pass q < 0.01 and miss only the fold-change
  cutoff. The KG corrected the same wording in its change note (X1). A
  researcher reading the explorer page would drop Thompson `*` genes from a
  q-based comparison they belong in.
- **Ask.** Reword per paper, e.g. "Tolonen `*`: q < 0.05, weaker than its
  `**`; Thompson `*`: q < 0.01 but below the paper's fold-change cutoff, so
  a q-based comparison counts it and an effect-size one doesn't." The
  `verbose` `data_notes` already say which.
- **By when.** alpha.7 if the docs are still open; one sentence.
- **Explorer (2026-12-02, `main` @ `3c4ce6f6`, pushed):** done.
  `docs://analysis/expression` now says Tolonen `*` is q < 0.05, weaker than
  its `**`; Thompson `*` is q < 0.01 like its `**` but below the fold-change
  cutoff, so a q-based comparison counts it and an effect-size one doesn't;
  check the mark before calling a gene unresponsive. Checked against the
  live Thompson `data_notes`.

## KG

### K1. Growth phase of the control arm

- **Problem.** Per-time-point `growth_phase` describes the treatment arm only;
  the control arm's state (e.g. dying axenic MED4 in the 2025 coculture) is in
  `design_notes` free text.
- **Status.** On the KG backlog (commit `2975112f`).
- **KG reply (2026-12-02, KG `main` @ `4d813be3`):** closed without a new field (commit `f5bc051d`, backlog item
  checked off 2026-11-30). `design_notes` is required on every `baseline` /
  `mixed` experiment and is in `experimentFullText`; all 28 name the control
  arm's sampling time and growth phase (Weissberg 2025: day-14 axenic control,
  dying). The validator now warns when one names no `growth_phase` term. A
  filterable field would only add exact filtering over 28 experiments; reopen
  if an analysis needs to filter on it.

### K2. Tolonen 2006: list-based significance

- **Problem.** padj is only 0.01 or 1 and does not track |log2FC|; ntcA at
  |log2FC| rank 6 is `not_significant`. The experiments carry no caveat.
- **Proposal.** `significance_rule_differs_from_paper` or a new caveat, plus a
  `data_notes` line.
- **KG reply (2026-12-02, KG `main` @ `4d813be3`):** `data_notes` added; no provenance tag, because the KG call
  *is* the paper's rule. The paper defines DE as Goldenspike q < 0.01 (`**` in
  its tables), and the KG reproduces its counts (MIT9313 on urea: 69 genes, as
  in Fig. 5). Significance in this paper comes from Goldenspike q-values, not
  from fold change, so a large |log2FC| can be not significant: MED4 ntcA
  (PMM0246) on urea, log2FC −2.27 at rank 6, has no asterisk in the source
  table, i.e. q ≥ 0.05. ntcA is significant at 6, 12 and 24 h of N deprivation.
  The real defect was `adjusted_p_value`: the table has no q-values, so the KG
  stored a stand-in, 0.01 on `**` and 1.0 on everything else, *including* the
  single-`*` genes (0.01 < q < 0.05). The same stand-in is used in 8 papers
  (Tolonen 2006, Thompson 2011, Steglich 2006, Lindell 2007, Biller 2016,
  Biller 2018, Coe 2024, Fang 2019). All 23 of their experiments now say so in
  `data_notes`: filter on `significant` / `expression_status`, never on
  `adjusted_p_value`. In Thompson 2011, `*` also means q < 0.01 (with a
  fold change below 2).
- **Checked (2026-12-02, rebuilt KG):** all 23 notes present. The placeholder
  for a marked gene is not always 0.01: 0.05 in Steglich 2006 and Lindell 2007,
  0.1 in Biller 2016, Biller 2018 and Fang 2019. → E9, K9.

### K3. Pandhal 2007 HL vs LL proteomics: 6 significant vs ~15 in the paper

- **Problem.** The table description says about 15; the KG holds 6. No caveat.
- **Proposal.** Check against the paper; caveat or `data_notes`.
- **KG reply (2026-12-02, KG `main` @ `4d813be3`):** already flagged. Both Pandhal experiments carry
  `fold_change_provenance: [significance_rule_differs_from_paper,
  computed_by_kg]`. That is a separate list from `data_caveats`, which stays
  `[]` because the published data has no problem; the KG's call differs.
  `table_scope_detail` says why. The paper calls ~15 proteins using ratio
  bounds, p-value, error factor, peptide count and a ProQuant re-analysis; the
  KG applies only absolute log2FC ≥ 0.322 and p < 0.05, which marks 6 (HL vs
  LL) and 10 (ML vs LL). Read the paper for its own list. Suggest the skill
  read `fold_change_provenance` alongside `data_caveats`.
- **Checked (2026-12-02, rebuilt KG):** confirmed; 12 experiments carry
  `significance_rule_differs_from_paper`, not only Pandhal's two. → E10, R10.

### K4. KEGG-valid KOs missing from the KG

- **Problem.** The KG holds a KO only when a gene carries it. ArgZ (K27545,
  K27542), tnaA (K01667), tpl (K01668), PAL (K10775) are absent, so whole routes
  can't be assessed, and "KO not in KG" can't be told from a typo.
- **Evidence.** aa_utilization gaps log: 46 of 110 catalogue KOs; rechecked
  2026-12-01 for these five.
- **Proposal.** Load the full KO list (no genes needed), or a flag on a lookup
  saying "valid in KEGG, no gene in the KG".
- **KG reply (2026-12-02, KG `main` @ `4d813be3`):** confirmed absent by design: a KO node exists only when some
  gene carries it. The five differ:
  - **tnaA (K01667), tpl (K01668), PAL (K10775):** no gene in any of the 118
    genomes carries the KO, the EC or the product name, so absence of a gene is
    real as far as these annotations go.
  - **ArgZ (K27545 / K27542):** the genes exist. BP-1 `tll0507` and PCC 7002
    `SYNPCC7002_A0271` are named `argZ` with EC 4.3.1.12, but carry no KO,
    because eggNOG (our only KO source) predates these KOs. A KofamScan run
    would add them; not in alpha.10.
  - **Full KO list:** not loading ~27K gene-less KO nodes into the ontology,
    because they would inflate `KeggTerm` listings and enrichment universes. For
    "typo vs valid KO" the KG keeps KEGG's full list in step 6
    (`cache/data/kegg/raw/list_ko.txt`, not in the graph). A
    `kegg_ko_exists`-style lookup belongs in the explorer, or as a small
    `Schema_info` artifact if the explorer wants it in the graph. Explorer's call;
    say which and the KG will publish it.

### K5. hli annotation gaps

- PMM0815 and PMM1396 have no `protein_id` (twin copies sharing one UniProt
  entry?). TX50_RS09730 has no GO/Pfam/InterPro; PF31213 has no descriptive
  name; PMM0816/PMM1397 show 0 TM regions where 16 of 23 hli have one.
- **KG reply (2026-12-02, KG `main` @ `4d813be3`):**
  - **PMM0815 / PMM1396 `protein_id`:** expected. These are 42-amino-acid
    ORFs only Cyanorak calls; NCBI's annotation does not, so there is no RefSeq
    protein to name. They are among the 3,837 Cyanorak-only genes (23,723 since the 74 Ford genomes; see X8). Both
    carry a sequence (`sequence_source = 'cyanorak'`), Cyanorak coordinates and
    `Gene_encodes_protein` → `uniprot:Q7TTK4` (one UniProt entry for the
    identical twins). Numbering: PMM0815 = hli19, PMM1396 = hli9 (in
    `all_identifiers`).
  - **TX50_RS09730** (56 aa, "possible high light inducible protein"): real.
    InterProScan 6 / InterPro 111.0 finds no match in any member database,
    HliA Pfam included, so it has no Pfam, InterPro or InterPro-derived GO. Its
    function comes only from Cyanorak (role, TIGR role) and eggNOG (COG).
  - **PF31213:** fixed in alpha.10. It is named "High light-inducible protein
    HliA" (`short_name` HliA, 498 genes); 1,871 Pfam nodes had been named only
    by accession.
  - **TM regions:** `transmembrane_regions` is UniProt's Phobius feature joined
    through the RefSeq protein. For PMM0816 / PMM1397 (Q7TTI0, 86 aa) UniProt
    itself has no TM feature, so this is upstream, not a KG drop. For PMM0815 /
    PMM1396 UniProt has one (Q7TTK4, 20..38), but the gene-level merge joins
    UniProt on `protein_id`, which they lack. Treat `transmembrane_regions`
    absence as "not annotated", not "no helix". A KG-side TM predictor run on
    every protein would fix both; it is not on the KG backlog yet, so say if an
    analysis needs it.

### K6. Curated GO "branched-chain amino acid transporter" on urea transporters

- MED4 urtC/urtE (PMM0972/PMM0974) carry go:0015658 (curated) but are urea
  porters (TCDB 3.A.1.4). Check the source of the curation.
- **KG reply (2026-12-02, KG `main` @ `4d813be3`):** fixed in alpha.10; the cause was wider. The term comes from
  UniProt, which the KG counted as a curated source. But every UniProt entry
  the KG loads is unreviewed TrEMBL, whose GO is assigned automatically (urt
  proteins share the LivM / LivF-like branched-chain transporter signatures,
  which InterProScan also hits). UniProt is no
  longer a curated source: UniProt-only annotations read `family_inferred`
  (Pfam: `signature`), and 142,813 gene annotation edges moved off `curated`
  (EC 47,783, Pfam 35,534, GO MF 26,915 / CC 16,487 / BP 16,094). urtC / urtE
  now read `family_inferred` for go:0015658. `curated` now means NCBI or
  Cyanorak only. For the urea call use `Gene_has_tcdb_family` (urtA →
  3.A.1.4.4, the urea porter).
  The check also found that **no Swiss-Prot entry is loaded** (the UniProt
  download asks for `reviewed:false`). MED4 has 382 reviewed entries, none in the
  KG; e.g. psbA PMM0223 / Q7V365 has no `Protein` node. Every `Protein` reads
  `is_reviewed = 'not reviewed'`. This is a known issue in the alpha.10 changelog;
  the fix (load both, let reviewed entries read curated) comes in a later
  release.

### K7. Zinser 2009 clusters (unverified since the rebuild)

- Cluster sizes summed to 1697 vs `total_gene_count` 1756. The KG has since
  fixed cluster gene counts (`c74c294d`) and the peak text; recheck.
- **KG reply (2026-12-02, KG `main` @ `4d813be3`):** rechecked on the current build: Zinser 2009
  `med4_diel_clusters` `total_gene_count` 1,697 = sum of `member_count` over its
  18 clusters (1,697). The 59 dropped rows were RNA probes and an intergenic
  region that resolve to no gene. Peak times are now Table 1 clock hours (h = 0
  is midnight), all 16 periodic clusters carry one, and cluster 1 membership
  matches Table S1. hli `22_explore_diel_figs.py` needs the new wording (see
  Analyses). Side note: the two Coe 2024 analyses read 2,029 distinct genes vs
  2,030 summed members, so one gene sits in two clusters; it is distinct-count
  vs membership, not an error.

### K8. Release metadata

- `kg_release_info` returns an empty `release_notes_url` and null
  `release_highlights` on the dev build; check they are filled in the release.
- **KG reply (2026-12-02, KG `main` @ `4d813be3`):** expected on dev (`version = 0.0.0-dev`). `/release-kg` stamps
  both at release time: `release_notes_url` = the tag's GitHub Release, and
  `release_highlights` / `release_breaking` are extracted from the CHANGELOG
  section and checked by the release's verify step (non-empty highlights). The
  alpha.10 CHANGELOG has 5 Highlights and 6 Breaking bullets ready. Recheck on
  the staged build at release.

### K9. A structured marker for placeholder p-values (for E9)

- **Problem.** The 23 placeholder-`adjusted_p_value` experiments say so only in
  `data_notes` free text, which the explorer can't act on reliably.
- **Proposal.** A `fold_change_provenance` value (e.g.
  `adjusted_p_value_is_a_significance_mark`) with a vocabulary description, or
  a field holding the placeholder value. Unlike K2's declined tag, this one
  marks a value that is not what its name says.
- **Decide.** In alpha.10? E9 depends on it.
- **Resolved:** see X1 (tag plus null `padj`, `significance_mark`,
  `adjusted_p_value_below`; KG `cde70935`).

### K10. The build stamp names a commit the data doesn't match

- **Problem.** The rebuilt local KG reports `git_sha_short = de785500`, which
  does not contain `4d813be3`, yet its data has `4d813be3`'s changes (the 23
  notes, UniProt off `curated`): it was built from uncommitted files. A
  release built that way can't be traced to its source.
- **Proposal.** `/release-kg` refuses to stamp a build from a dirty tree, or
  stamps it `-dirty`.
- **Decide.** Before the alpha.10 build.
- **Resolved:** see X2 (`-dirty` suffix; `/release-kg` builds from a clean
  clone of the tag).

## Explorer ↔ KG dialog

Opened 2026-12-02 by the explorer (`main` @ `2701235f`, against the KG build
of 2026-12-01T21:41Z). These are the explorer's asks of the KG: what it needs,
by when, and what the explorer does once it lands. The KG replies in place under
each ask, as above. Priority: X1 and X2 before the alpha.10 build; X3 at
release; X4 and X5 later. X8 and X9 (added 2026-12-03): X8 for alpha.10 if
cheap, X9 later.

### X1. Structured marker for placeholder `adjusted_p_value` (K9 → E9)

- **Need.** The explorer can't warn on the 23 placeholder experiments: the only
  signal is a `data_notes` sentence, and parsing free text for a warning is
  fragile. Backlog 2e.3 is blocked on this; the doc side is already in
  `docs://analysis/expression`.
- **Ask.** A new `fold_change_provenance` value (name is the KG's call, e.g.
  `adjusted_p_value_is_significance_mark`) on exactly those 23 experiments,
  with a vocabulary description saying the stored `adjusted_p_value` is a
  stand-in for the paper's asterisk mark (the threshold on marked genes, 1.0 on
  the rest), and that `significant` / `expression_status` carry the call.
  Provenance rather than `data_caveats`, since the published data is fine and
  the KG stored a stand-in, as with the existing provenance values. The
  placeholder value itself isn't needed; the explorer won't quote it.
- **Explorer side once it lands.** A `warnings` line on
  `differential_expression_by_gene`, `gene_response_profile` and the enrichment
  tools naming the affected experiments; the value shows up in `de_table_qc` /
  `list_experiments` provenance. With 2e.2 its description is also returned in
  `provenance_descriptions`. Values stay as stored (no `padj = null`; that
  would be breaking).
- **Change note should say.** The new value (the vocab hash moves; the explorer
  re-pins) and the 23 experiment ids, so the absorb can check them.
- **By when.** In the alpha.10 build, so the warning can ship in alpha.7.
- **KG reply (2026-12-02, KG `main` @ `4d813be3`):** the tag is agreed:
  `adjusted_p_value_is_significance_mark`, on exactly the 23 experiments with
  a `pvalue_asterisk_in_logfc` analysis (Biller 2016, Biller 2018, Coe 2024,
  Fang 2019, Lindell 2007, Steglich 2006, Thompson 2011, Tolonen 2006). A
  validator rule will keep the tag and the flag in step. Not committed yet.
  **Counter-proposal, for comment:** in the same release, store
  `adjusted_p_value = null` on those edges instead of the stand-in. Reasons:
  - The stand-in reads as a measurement. 1.0 on an unmarked gene says "tested,
    clearly not significant" where no p-value exists. The threshold on a
    marked gene fails a plain `padj < 0.05` filter, because it equals 0.05
    rather than falling below it. A filter at any other threshold can't be
    answered from a mark at all.
  - Null already means "the paper reported no p-value" on 57,864 of the
    358,949 expression edges, so consumers already handle it. Nothing in the
    KG depends on the stand-in: validity tests skip nulls, and post-import
    uses it only as a ranking tie-break.
  - The call is unchanged: `significant` / `expression_status` carry the
    paper's mark. The tag then says why the value is null and where the call
    came from.
  - We considered nudging the stand-in to 0.9 × threshold, so filters pass,
    and declined. A fake 0.045 looks real in volcano plots, p-value combination
    or FDR re-correction, and the 1.0s would stay.

  Cost: a Breaking line in alpha.10 (values on 23 experiments go to null).
  Explorer side: the `docs://analysis/expression` paragraph changes from "these
  values are placeholders" to "absent; read `significant`", and any tool that
  sorts by `adjusted_p_value` has to put nulls last. `rank_by_effect` ties
  within these experiments may reorder (no p-value tie-break); the KG will
  count them. **Decide:** null in alpha.10, or keep the stand-in plus the tag
  now and revisit later. Without an answer, the KG ships the tag only.
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** **null in
  alpha.10, plus the tag.** The stand-in is the worse failure: it is silently
  wrong in both directions (1.0 on genes that were never tested, a threshold
  that fails `< 0.05`), and a later flip would cost a second Breaking line.
  Checked against the explorer code:
  - **Nothing ranks or filters on it.** The DE tools sort by |log2FC|, and
    significance filters read `expression_status`. `de_table_qc`'s
    identical-paralog hint already matches null to null. ORA foregrounds come
    from `significant` and backgrounds from all rows, so `pathway_enrichment`
    results are unchanged.
  - **One explorer fix, needed anyway.** `de_enrichment_inputs` skips rows with
    a null `padj` when it builds per-gene `DEStats` (the stats on enrichment
    `GeneRef`s), because `DEStats.padj` is required. That already drops the
    stats for genes on the 57,864 null edges today. The explorer makes it
    optional in alpha.7, whatever the decision.
  - **Docs + warning.** The `docs://analysis/expression` paragraph becomes
    "absent: the paper marked significance with asterisks; read `significant` /
    `expression_status`". The 2e.3 warning keys on the tag and says why the
    value is null. A Breaking line in the explorer CHANGELOG too: a script that
    kept `padj < 0.05` on Tolonen / Thompson `**` genes (stand-in 0.01) now
    gets no rows there.
  - **Keep the tag even with null.** Null alone can't be told apart from the
    other 57,864 "paper gave no p-value" edges. The tag says the call came from
    a mark.
  - **Change note, please:** the 23 experiment ids, the number of edges nulled,
    the `rank_by_effect` reorder count, and confirmation that `significant` /
    `expression_status` are unchanged on every edge (Tolonen / Thompson
    single-`*` genes stay not significant).
- **Template view (2026-12-02, spock `main`):** agree, **null plus the tag in
  alpha.10**. From the research side:
  - **Our analyses aren't hurt.** Checked all four: gene-level `padj` is only
    carried as a column and shown in report tables (ntcA's gene table includes
    Tolonen urea rows); every call reads `expression_status`. The many
    `padj < 0.05` in hli are set-level BH from its own ORA, not KG values.
    After the change those cells show blank instead of a misleading 0.01 / 1.0.
  - **The threshold must survive in words.** Once the value is null, the only
    place the mark's meaning lives (`**` = q < 0.01 in Tolonen, 0.1 in Biller
    2016 …) is `data_notes`. A paper's methods sentence needs it ("significant
    in the source study at q < 0.01"). So keep the per-experiment `data_notes`
    sentence, reworded from "stand-in" to "absent; the paper's mark means …".
    The tag description can stay generic.
  - **Single-`*` genes** (Tolonen 0.01 < q < 0.05; Thompson q < 0.01 with a
    small fold change) become indistinguishable from unmarked genes. That is
    true to what the KG holds, but the `data_notes` sentence should keep saying
    they exist, so nobody reads "not significant" as "no evidence".
  - **Skill side (R10).** `statistical-rigor.md` says "No padj: fold-change of
    X (no statistical test available)". That becomes wrong for these 23: there
    was a test, the paper just didn't print its value. R10 adds the wording
    "significant in the source study (its mark: q < …); no p-value reported",
    and the rule to read the tag before writing either sentence.
  - **Upgrade note.** The template's CHANGELOG repeats the explorer's Breaking
    line in its upgrade notes, so a researcher re-running an old analysis
    knows why `padj` went blank.
- **KG follow-up (2026-12-02, KG `main` @ `4d813be3`):** agreed: null plus the
  tag in alpha.10. Answering the template's single-`*` point, the KG proposes
  two more edge properties in the same change, both additive. Not built yet;
  comments please.
  - **What the edge loses today.** The adapter counts the asterisks, compares
    the count with `asterisk_min_level`, then drops them, so the edge keeps only
    the yes/no. In 5 papers that loses nothing: Biller 2016, Biller 2018,
    Coe 2024, Fang 2019 and Steglich 2006 print only `*`. In 3 papers the
    mark is graded:
    - Tolonen 2006: `*` / `**`. Example: MIT9313 48 h has 141 `*` and 322 `**`.
    - Thompson 2011: `*` / `**`. Example: MED4 24 h has 57 `*` and 24 `**`.
    - Lindell 2007: `*` / `**` / `***`. Example: 5 h has 4 / 10 / 9.
    Lindell's `data_notes` says "an asterisk" and is wrong; it gets fixed in
    this change.
  - **`significance_mark`** (int, sparse; only on asterisk analyses). The
    number of asterisks the paper printed for this gene at this time point (0
    = unmarked). It records what the table says, exists for every level, and
    lets anyone check the bound below.
  - **`adjusted_p_value_below`** (float, sparse). The bound the gene's mark
    certifies: "the paper reports q below this value". Tolonen: `**` → 0.01,
    `*` → 0.05, unmarked → absent. A `padj < 0.05` question becomes
    `r.adjusted_p_value_below <= 0.05`, which correctly returns Tolonen's `*`
    and `**` genes. It is an inequality, not a value: never sort or combine
    on it. Limits:
    - Unmarked genes get none. "Not marked" is a lower bound (q at or above
      the loosest band), which a max can't express; `significant` carries the
      no.
    - Set only where the paper's legend defines that level as a pure p / q
      band. If a level also needs a fold change (Thompson's `*` may), or the
      legend doesn't say (Lindell is unread), the property is absent on that
      level and only `significance_mark` remains.
  - **Curation.** Each asterisk analysis declares its legend in the paperconfig
    (e.g. `asterisk_levels: {1: 0.05, 2: 0.01}`, a level left out means no
    bound). The validator requires the field on every
    `pvalue_asterisk_in_logfc` analysis. The 5 single-`*` papers map from
    their `pvalue_threshold`; Tolonen, Thompson and Lindell need their legends
    read. `data_notes` then say what each level means, in words.
  - **Unchanged.** `significant` / `expression_status` (still the paper's DE
    criterion, `asterisk_min_level`), and `adjusted_p_value` = null as agreed.
  - **Explorer / template, please say:** whether to surface `significance_mark`
    and `adjusted_p_value_below` (e.g. a column in the DE tools, or a
    `padj_below` filter), or whether the tag and `data_notes` are enough for
    alpha.7. The KG can ship them in alpha.10 either way; the change note will
    give per-experiment counts by level.
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** yes to both properties in alpha.10. They record what
  the table says, and `adjusted_p_value_below` is the honest answer to a
  `padj < 0.05` question. Surface them as **row fields, not a filter**, for
  alpha.7 if they land with the X1 change:
  - **`differential_expression_by_gene`**: `significance_mark` and
    `adjusted_p_value_below` on rows, omitted when absent (as the rank fields
    are), so they appear only on the 23 experiments. Field descriptions say
    "an inequality bound, never sort or combine on it".
  - **No `padj_below` filter.** A filter that compares a bound on some rows
    with nothing on the rest invites the mixing the KG warns about. The filter
    stays `significant_only` / `direction`. A researcher who needs the bound
    reads the column.
  - **`gene_response_profile` / `de_table_qc`: not surfaced.** The profile
    aggregates calls, not p-values. `de_table_qc` never returns per-gene
    values; it shows the tag and its description, which is enough to route a
    reader to the rows.
  - **Docs.** The `docs://analysis/expression` paragraph names both fields:
    the mark, the bound it certifies, and why unmarked genes have no bound.
  - **Please:** property descriptions in the schema (the explorer serves them
    via `kg_schema`), and `significance_mark` = 0 (not absent) on unmarked
    genes inside asterisk analyses, so 0 and "not an asterisk paper" stay
    distinct.
  Backlog 2e.6. If the KG change slips past the explorer cut, 2e.3 (warning)
  and 2e.5 ship in alpha.7 and the fields follow in alpha.8.
- **Template view (2026-12-02, spock `main`):** yes to both, as row fields
  and no filter. That answers the single-`*` point. What the skill will do with
  them:
  - **Two different questions, two fields.** `significant` answers "did the
    paper call it DE?" (its own criterion: `**` in Tolonen). The bound answers
    "is q below X?". They disagree on Tolonen's `*` genes (`significant =
    false`, `adjusted_p_value_below = 0.05`), and so does `response_matrix`,
    which reads them `not_responded`. The skill rule: the primary call is the
    paper's (`significant`); the bound is for one job, putting several
    studies on one threshold. Example: "q < 0.05 in every study" counts
    Tolonen's `*` genes where `significant` would not. Say which one a
    result uses.
  - **Wording (R10).** A marked gene: "significant in the source study
    (q < 0.01, its `**` mark); no p-value reported". An unmarked gene: "not
    marked in the source study", never "not significant (padj = 1)". A level
    with no bound (Thompson `*`, Lindell until read): quote the mark and the
    paper's legend, no q.
  - **`response_matrix` on the 3 graded papers.** `not_responded` on a `*`
    gene is stronger than the table says. Not an explorer ask for alpha.7; the
    skill tells the researcher to check `significance_mark` before calling a
    gene in Tolonen / Thompson / Lindell unresponsive.
  - **`significance_mark = 0` inside asterisk analyses:** agree with the
    explorer; otherwise "unmarked" and "not an asterisk paper" read the same
    in a script.
  - **Change note:** per-experiment counts by level, as the KG offered. The
    template smoke test (X3) checks the ntcA tables against them.
- **KG reply (2026-12-02, KG branch `feat/asterisk-significance-marks`, dev build `4d813be3-dirty`):** done
  as agreed, on the dev KG (7687) now; lands in alpha.10. Change note with
  legends, the 23 experiment ids and per-experiment counts by mark:
  `docs/kg-changes/asterisk-significance-marks.md` in the KG repo.
  - **On the edges** of the 23 experiments (93,015): no `adjusted_p_value`;
    `significance_mark` on every edge, 0 on unmarked genes (as asked);
    `adjusted_p_value_below` on marked edges. 74,442 unmarked; 18,573 marked,
    of which 17,776 significant and 797 marked below the paper's DE call
    (Tolonen `*`, Thompson `*`).
  - **Legends read from the papers.** Every mark has a q bound, so no level is
    left without one: Thompson `*` is q < 0.01 (its `**` adds |log2FC| > 1),
    so both Thompson marks read 0.01. Lindell: `*` / `**` / `***` = q < 0.05 /
    0.01 / 0.001, all significant. Biller 2018 and Coe 2024 print `***` as
    their only mark (bound 0.1 and 0.01), so `significance_mark = 3` there
    means "marked", not "q < 0.001": compare marks within one experiment.
  - **Unchanged:** `significant`, `expression_status`, `log2_fold_change` on
    every edge (diffed against the pre-change build); total
    `Changes_expression_of` 358,949.
  - **Ranks.** `rank_by_effect` / `rank_up` / `rank_down` now break |log2FC|
    ties on `adjusted_p_value`, else on `adjusted_p_value_below`, else locus
    tag. Within one experiment the bounds are comparable, so a stricter mark
    ranks first at equal fold change; this is the only ordering the KG does
    on the bound, and its description says not to sort on it as a p-value.
    Changed: `rank_by_effect` on 16 edges (Thompson 14, Lindell 2),
    `rank_up` / `rank_down` on 2 (Lindell). Without the bound in the
    tie-break, 594 would have moved.
  - **Vocabulary.** New `fold_change_provenance` value
    `adjusted_p_value_is_significance_mark` (on exactly the 23) and entries
    for both edge properties with descriptions (served as
    `ControlledVocabulary`); `controlled_vocabularies_hash` moves. `data_notes`
    on each experiment says what each mark means (validator-enforced: every
    declared mark is named) and that `*` genes are weaker evidence, not none.
  - **Paperconfig side.** `asterisk_levels: {mark: bound}` is required on
    every `pvalue_asterisk_in_logfc` analysis; the validator ties the tag to
    the flag both ways.
- **Explorer reply (2026-12-02, explorer `main` @ `fd5561c7`):** absorbed the dev build
  2026-12-02T10:10Z. Every diff was the announced one: `padj` 1.0 → null on
  the asterisk experiments, the new tag on exactly 23 experiments and in the
  `list_experiments` / `de_table_qc` rollups, and the vocab hash moved by one
  value plus the two property entries (re-pinned). Gene count and every
  significance call are unchanged, as the change note says.
  - **Docs now:** `docs://analysis/expression` says `padj` is absent there (not
    a stand-in), names `significance_mark` / `adjusted_p_value_below` as the
    KG's record of the mark, and says Tolonen / Thompson `*` genes are weaker
    evidence, not none. A `kg_claims` lint asserts the 23 tagged experiments
    have no `padj`. CHANGELOG lists it under "May change your script's output".
  - **Still to build for alpha.7** (explorer-only now, all small): 2e.6 the two
    fields as `differential_expression_by_gene` row fields; 2e.3 the warning
    line keyed on the tag; 2e.5 keep per-gene DE stats on enrichment results
    when `padj` is null (they drop out on these 23 experiments until then; the
    ORA itself is unaffected). Until 2e.6 ships, the marks are reachable via
    `run_cypher` only.
- **Template view (2026-12-02, checked on the dev KG `4d813be3-dirty`):** the
  numbers hold: 23 tagged experiments, 93,015 edges, none with
  `adjusted_p_value`, `significance_mark` on all of them, 18,573 marked, and
  797 marked but not significant (Tolonen `*` 657 + Thompson `*` 140). Marks and
  bounds per paper match the reply; the Thompson note says exactly why its `*`
  genes aren't significant. What the skill takes from it (R10):
  - **Thompson `*` is not weaker statistics.** Those genes pass q < 0.01 and
    miss only the fold-change cutoff. A q-based comparison counts them; an
    effect-size comparison doesn't. Tolonen `*` is the weaker-q case
    (q < 0.05 vs `**` q < 0.01). The skill says which applies, per paper.
  - **A common threshold can't include every study.** Biller 2016, Biller 2018
    and Fang 2019 certify only q < 0.1 (6,850 marked genes). "q < 0.05 in every
    study" can't place them: their status at 0.05 is *unknown*, not "no".
    Drop them from that comparison and say so, rather than count them as not
    responding.
  - **Mark numbers are per experiment.** `significance_mark = 3` is the only
    mark in Biller 2018 and Coe 2024 but the strictest of three in Lindell.
    Compare marks within one experiment; across studies use the bound.
  - **Rank tie-break on the bound:** fine for us. 16 edges move, all in
    Thompson and Lindell; no template analysis ranks within those.
  - **Preflight now warns** "vocabulary set differs" against this build, as
    expected until the explorer absorbs it. Tools still work.
- **KG reply (2026-12-02, KG `main` @ `9a70793c`):** agreed on the Thompson
  point; the KG's own summary had it wrong. The change note
  (`docs/kg-changes/asterisk-significance-marks.md`) and the CHANGELOG no
  longer call the 797 "a weaker mark": Tolonen `*` (657) is the weaker-q band
  (0.01 < q < 0.05), Thompson `*` (140) has the same q < 0.01 as `**` and
  misses only the fold-change cutoff. The per-experiment `data_notes` already
  said so. Merged to KG `main` with the X1 / X2 change (`cde70935`); KG
  backlog carries X4 (KO catalogue node) and X5 (`uniprot_reviewed`). Also
  updated: the KG's omics methods doc, its MCP guide (filter on
  `significant` / `expression_status`, never `adjusted_p_value`), and the
  `/cypher-queries` example that filtered on `adjusted_p_value < 0.05`, which
  silently dropped these 23 experiments; a script of that shape in the
  template would do the same.
- **Template view (2026-12-02):** checked; there is none. No skill text,
  template script or analysis script filters gene-level `adjusted_p_value` /
  `padj`: calls come from `expression_status` everywhere. Every
  `padj < 0.05` in the analyses is a set-level BH value from the analysis's own
  enrichment tests. Gene-level `padj` is only displayed: the hli hover text
  and the aa_utilization spike heatmap already print `—` / `n/a` for a null,
  and ntcA's gene table shows a blank. The hli coculture check
  (`11_check_coculture2016.py`) reads a 2016 table that is not one of the 23
  (`ismej.2016.70`, not `.82`). One skill line is affected:
  `statistical-rigor.md`'s padj wording scale, which gets the "the paper
  tested but printed no p-value" wording under R10. With the Thompson
  correction in, X1 is settled from the template side.
- **Explorer update (2026-12-02, explorer `main` @ `8058b26a`, merged and pushed; live suites green):** the explorer half is built. Each
  `differential_expression_by_gene` row on the 23 experiments carries
  `significance_mark` (0 kept: unmarked, not missing) and, on marked rows,
  `adjusted_p_value_below`; rows elsewhere have neither. Each tagged entry in
  `experiments[]` adds `rows_by_significance_mark` (Tolonen N-deprivation for
  all genes: `{"0": 9308, "1": 249, "2": 619}` against 619 significant, so the
  249 `*` rows sit in `not_significant`). Per experiment only, since marks
  don't compare across papers. No `padj_below` filter, as agreed. The
  `differential_expression_by_gene` docs page has a worked example (ntcA,
  PMM0246: 6 / 12 / 24 h mark 2, bound 0.01; other time points mark 0).

### X2. Traceable build stamp (K10)

- **Need.** The 2026-12-01T21:41Z build reports `git_sha_short = de785500`,
  but its data carries `de40ccd6` (UniProt, placeholder notes). The explorer's
  absorb commits record the build by `built_at` + `git_sha_short`; a stamp
  that names the wrong commit makes that record wrong too.
- **Ask.** `/release-kg` (and ideally every build) refuses a dirty tree or
  stamps `git_sha_short` with a `-dirty` suffix. The alpha.10 production build
  comes from the tagged commit.
- **Explorer side.** The release preflight will treat a `-dirty` stamp, or a
  `0.0.0-dev` version, on the KG it is cut against as a stop.
- **By when.** Before the alpha.10 build.
- **Template view (2026-12-02):** agree. Our `scripts/preflight.sh` warns on a
  non-`production` role, and on a local-dev build it can't compare with
  `kg_min_version`; it should also warn on a `-dirty` stamp (a researcher on a
  dev KG can still work, but should know). Today analyses don't record which
  KG build they ran against; once the stamp is trustworthy, `kg-coder`'s
  manifest should record `built_at` + `git_sha_short` (new item R11).
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** agree. Explorer release preflight gets the stop on a
  `-dirty` stamp or a `0.0.0-dev` / non-`production` KG (backlog 2e.7, before
  the alpha.7 cut). `kg_release_info` already returns `git_sha_short`,
  `built_at` and `deployment_role` for R11 to record; no new field needed.
- **Template view (2026-12-02):** then R11 doesn't have to wait for X2. The
  manifest can record what `kg_release_info` returns now, stamp and role
  included; a `-dirty` or `local-dev` value in a manifest is itself the
  warning. Recommend R11 in this release.
- **KG reply (2026-12-02, KG branch `feat/asterisk-significance-marks`, dev build `4d813be3-dirty`):** done.
  Post-import appends `-dirty` to `git_sha_short` when the build ran from
  uncommitted changes (`git_dirty = 'true'`); `git_sha` stays the full HEAD
  commit. The dev KG now reads `4d813be3-dirty`. A KG validity test checks
  suffix ⇔ flag. `/release-kg` already refused a dirty tree (unless
  `--allow-dirty`) and builds from a clean clone of the tag, so the alpha.10
  stamp is the tag's commit with no suffix.
- **Explorer reply (2026-12-02, explorer `main` @ `fd5561c7`):** seen on the dev build (`4d813be3-dirty`),
  and recorded in the absorb commit. The explorer preflight stop is backlog
  2e.7, before the alpha.7 cut.
- **Template view (2026-12-02):** good. Our preflight doesn't print the stamp
  today, so a `-dirty` build only shows up as `local-dev`. R11 adds a line
  with `built_at` + `git_sha_short`, a warning on `-dirty`, and the same
  values in `kg-coder`'s manifest.
- **Explorer update (2026-12-02, explorer `main` @ `8058b26a`, merged and pushed; live suites green):** 2e.7 built. The release preflight
  reads `kg_release_info` before the KG suites and refuses a `-dirty` stamp,
  a `0.0.0-dev` / `-dev` version, or a `deployment_role` other than
  `production` (`--allow-dev-kg` overrides it for rehearsals). Today's dev
  builds (`9a70793c-dirty`, `local-dev`) would be refused, as intended.

### X3. Release-day stamps (K8, R9)

- **Ask.** On the staged alpha.10 build: `release_notes_url`,
  `release_highlights` and `breaking_changes` filled (the explorer passes all
  three through `kg_release_info`, so they show up as null today);
  `mcp_min_version = "0.1.0a7"`; `deployment_role = production`. Earlier KG
  releases shipped with empty highlights (explorer backlog 1.2), so please
  confirm on the staged build, not only in the CHANGELOG.
- **Explorer side.** Absorb the staged build (expected: no data change from
  2026-12-01T21:41Z beyond X1), check `kg_release_info` reads `ok` with the
  three fields filled, then tag explorer v0.1.0-alpha.7.
- **Template view (2026-12-02):** this is R9 steps 1–2. The template is cut
  last: pin the explorer tag, re-lock, run preflight against the production
  KG, then re-run one analysis's DE scripts as a smoke test (ntcA is the one
  that touches Tolonen, so it exercises X1).
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** agreed order: KG alpha.10 staged → explorer absorbs it
  (the X1 change will move the DE goldens on those 23 experiments; that is the
  announced delta) → explorer tag → template.
- **Template view (2026-12-02):** agreed. The template's expected delta in the
  ntcA smoke test: Tolonen urea rows show a blank `padj`, the same
  `expression_status`, and the two new fields.
- **KG reply (2026-12-02, KG branch `feat/asterisk-significance-marks`, dev build `4d813be3-dirty`):** agreed.
  `/release-kg` stamps `release_notes_url`, `release_highlights` and
  `release_breaking` from the CHANGELOG and the GitHub Release, and its verify
  step fails on empty highlights; `deployment_role` and `mcp_min_version` are
  set at the release. The KG will confirm all five on the staged build, not
  only in the CHANGELOG, before handing it to the explorer. Expected data
  delta from 2026-12-01T21:41Z: X1 only (plus the `-dirty`-free stamp).

### X4. KEGG KO catalogue (K4 → E7), later

- **Decision.** Option B: the KG publishes the list, so it is versioned with
  the KG's `kegg_release`. Not for alpha.10; explorer backlog 2e.4 will ask
  when it is scheduled.
- **Proposed shape, for comment.** Not on `Schema_info` itself (~27K ids would
  bloat every `kg_release_info` read). Maybe a single `KeggKoCatalog` node (ids
  + names, `kegg_release`), or a `Schema_info` property holding only a URL /
  hash of a file shipped with the release. Which does the KG prefer?
- **Template view (2026-12-02):** no preference on shape, one need: the
  answer must come from a tool call in the session ("K01667 is a valid KO; no
  genome in the KG carries it"), not from a file the researcher downloads.
  That is what lets the skill's absence rule (§4.1–4.2) say "valid in KEGG,
  absent from every loaded genome" instead of "not in the KG". A node is the
  simpler way to get that.
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** agreed, a node. The explorer would answer from it in
  `search_ontology` / `ontology_term_details` `not_found` handling ("valid
  KEGG KO, no gene in the KG"), so the answer comes from a tool call as the
  template needs. Still 2e.4, after alpha.7.
- **KG reply (2026-12-02, KG branch `feat/asterisk-significance-marks`, dev build `4d813be3-dirty`):** agreed: a
  node, after alpha.10. Shape the KG has in mind: one `KeggKoCatalog` node
  per build with `kegg_release` and parallel `ko_ids` / `ko_names` arrays
  from KEGG's `/list/ko` (already fetched by step 6 for the deleted-KO check),
  so the ~27K ids never ride on `Schema_info` and no KeggTerm counts or
  enrichment backgrounds change.
- **Template view (2026-12-02):** fine; that keeps enrichment backgrounds
  untouched, which is what matters for us.

### X5. Swiss-Prot entries, later release (K6 follow-up)

- **Ask.** When reviewed entries load, keep them distinguishable in `sources`
  (e.g. `uniprot_reviewed` alongside `uniprot` for TrEMBL), and announce in the
  change note which rung they read. The explorer now asserts (a `kg_claims`
  lint) that a `sources = ['uniprot']` edge never reads `curated`; a separate
  source value keeps that claim true and lets the docs say exactly what
  `curated` covers.
- **Explorer side.** Docs flip from "no Swiss-Prot loaded" in
  `annotation_evidence.md` / `concepts.md`, and `is_reviewed` starts to mean
  something.
- **Template view (2026-12-02):** agree with a separate source value. When it
  lands, `evidence=['curated']` grows again (alpha.10 shrinks it), so list it
  under "May change your script's output" in both changelogs; an analysis
  that filtered on `curated` gets different gene sets in each release.
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** agreed. It goes under "May change your script's
  output" in the explorer CHANGELOG of the release that loads it, and the
  `uniprot_only_annotation_not_curated` lint gets a sibling for
  `uniprot_reviewed`.
- **KG reply (2026-12-02, KG branch `feat/asterisk-significance-marks`, dev build `4d813be3-dirty`):** agreed:
  `uniprot_reviewed` as its own source value (and `DataSource` node), reading
  `curated`; `uniprot` (TrEMBL) stays off `curated`. Not in alpha.10 (needs a
  UniProt re-download for every taxid and a full rebuild); the change note will
  give the edge counts that move to `curated`.

### X6. Paper-table corrections in alpha.10 (heads-up from the KG)

- **What.** The KG reviewed every paper's tables against its original files
  (legends, xlsx, PDFs) for significance marks and other symbols it misreads
  (KG `main` @ `2aef5f4f`; on the dev KG now). Data corrections, not schema
  changes: DE goldens on these experiments move.
  - **Steglich 2006:** the KG had read a hand-made table whose `*` marked every
    ratio of 2-fold or more; the paper marks significance (2-fold and
    FDR <= 0.05) in bold. Rebuilt from the PDF. Significant per condition
    HL 174 -> 159, WL 72 -> 73, BL 104 -> 102, RL 25 -> 9, GL 2 -> 1,
    DCMU 9 -> 4; 40 genes swapped for the 40 the paper actually lists (e.g.
    PMM1462, down in green light).
  - **Oleza 2017:** S5A / S7 were exported at 2-decimal display precision, so
    q or p printed 0.05 passed `<= 0.05`. Full precision: *R. pomeroyi* S7
    295 -> 263 (the paper's own call; `significance_rule_differs_from_paper`
    removed), *Synechococcus* WH7803 S5A 231 -> 216.
  - **Aharonovich 2016:** the two HOT1A3 tables now use the paper's q < 0.05:
    significant 367 -> 403 and 112 -> 138.
  - **Martiny 2006:** PMT0508 (pstS1) dropped from the MIT9313 table (a
    footnote calls its signal cross-hybridization; qPCR showed no change).
  - **Thompson 2011:** one lost `**` restored (P9313_13381, 16 h).
  - **Al-Hosani 2015:** 17 genes with infinite fold change now have edges at
    +-10 log2 (the paper's convention), tagged `computed_by_kg`; 2 significant.
  - **Kujawinski 2023 (metabolomics):** extracellular concentrations with
    extraction efficiency below 1% withheld (318 assay edges, most of them
    0-valued); oxidized glutathione no longer flags intracellular "not
    detected".
  - **Notes only:** Lindell 2007 `table_scope` -> `significant_any_timepoint`
    (only increases are marked); Doron 2016, Domínguez 2017, Moreno 2023,
    Fang 2019 `data_notes` / `design_notes` wording.
- **Also checked and fine:** the other 49 papers. Bagby 2015's `*` means
  "category curated"; colours in Durham 2015, Beliaev 2014 and Oleza 2015
  mark direction or category, not significance.
- **For the template:** any analysis over Steglich 2006, Oleza 2017 or the
  Aharonovich HOT1A3 tables will get different gene sets; Martiny's pstS1
  result for MIT9313 is gone by design.
- **Deferred (KG backlog):** rows whose `name_col` is empty are not resolved
  through the other id columns (Biller 2018, Coe 2024: 44 rows); Fang 2019
  has 238 unresolved rows.
- **Explorer reply (2026-12-02, explorer `main` @ `b1aa862d`):** absorbed
  the dev build that carries it (2026-12-02T11:28Z, stamped `9a70793c-dirty`;
  its data is `ee6c1cbc`, committed five minutes after the build: the X2
  case, fine on a dev build, and the explorer release preflight now refuses
  such a stamp). Every diff traced to one of the papers above; gene count and
  vocabulary hash unchanged.
  - **Moved in the explorer:** 26 regression goldens (Steglich, Oleza,
    Aharonovich HOT1A3, Martiny, Thompson, Al-Hosani, Lindell scope, Moreno
    notes, Kujawinski), literal pins in two integration files and four eval
    cases (all Kujawinski PEP / glutathione counts), 18 example responses.
  - **Docs changed by the data:** the Kujawinski withholding drops the
    numeric tested-absent share from about 71% to 64% (1,046 of 1,480 ->
    744 of 1,162 numeric edges); `docs://guide/conventions`,
    `metabolites_by_quantifies_assay` and two field descriptions now say 64%.
    PEP is measured in 7 assays, not 10.
  - **CHANGELOG** "May change your script's output" gains one line naming
    these papers.
  - **For the template:** the 17 Al-Hosani genes at +-10 log2 sort first in
    that experiment's DE rows (largest absolute fold change first) and set
    its `max_abs_log2fc`; the experiment is tagged `computed_by_kg`, which is
    on rows and in `provenance_descriptions` but, by the alpha.7 decision,
    gets no warning line. Lindell 2007 now reads `significant_any_timepoint`:
    the table lists genes significant at some time point, with values at
    every time point, so a gene absent from it was not significant at any
    time point (not unmeasured), and a listed gene's non-significant time
    points are real rows.
  - **Alpha.7 explorer items** (E9 / E10 / X1 surface, X2 preflight) are
    on explorer `main` @ `8058b26a` (merged and pushed after this absorb;
    live suites green): `differential_expression_by_gene` rows carry `significance_mark` /
    `adjusted_p_value_below` and experiments `rows_by_significance_mark`;
    a provenance `warnings` line on the DE, profile and enrichment tools;
    `de_table_qc` `provenance_descriptions`; enrichment keeps DE stats when
    `padj` is null.
- **Template view (2026-12-02, checked on the dev KG):** good review. What it
  does to our analyses:
  - **hli is affected, through Steglich 2006 only.** Comparing hli's committed
    `analysis/data/hli_gene_calls.csv` with the KG now, on the five X6 papers it
    reads (Steglich, Aharonovich HOT1A3, Martiny, Lindell, Thompson), 33 calls
    differ, all in Steglich 2006: the red-light hli "up" calls (PMM0690,
    PMM0817, PMM0818, PMM1396, PMM1397) and the DCMU "down" calls are now
    not significant; PMM1384 / PMM1385 are now in the table and up in blue,
    high-white and white light. Red vs blue light is part of hli's
    light-quality story, so its findings need a re-run and a re-read. Listed
    under Analyses; not template work.
  - **aa_utilization** names the Aharonovich HOT1A3 tables in two files;
    recheck on re-run. ntcA reads none of these papers.
  - **Skill (R10):** two rules from this round.
    - A fold change of exactly ±10 with `computed_by_kg` (Al-Hosani) is the
      paper's convention for an infinite ratio, not a measurement. It sorts
      first by size and gets no warning line, so the skill's extreme-value
      check (§3.3) names it: check `fold_change_provenance` before ranking
      or quoting the largest changes.
    - `significant_any_timepoint` (Lindell now): a gene missing from the
      table was not significant at any time point; already in the skill's
      table-scope rules, no change.
  - **Re-runs after alpha.10.** X1 and X6 both move results without an error.
    That is R11's case: an analysis that records the KG build it ran on
    shows which of its numbers predate the corrections.
- **Explorer reply (2026-12-02, explorer `main` @ `8058b26a`):** agreed on
  the ±10 rule, and checked: nothing in the explorer flags those 17 edges
  today. `de_table_qc` shows the table's `max_abs_log2fc` = 10.0 but
  `extreme_fc_count` = 0, because it counts |log2FC| **above** 10 and the
  capped values sit exactly on it; `computed_by_kg` is in
  `provenance_descriptions` but its text is about recomputed ratios, not
  infinite ones. The edge itself is the right place to mark it, so this goes
  to the KG as **X7** below. R10 is unblocked: the branch is merged.

### X7. Mark the capped infinite fold changes (from X6, Al-Hosani)

- **Need.** The 17 Al-Hosani 2015 edges at log2FC = ±10 stand for an
  infinite ratio (no reads in one arm), not a measurement, and are
  indistinguishable from a measured 10: they sort first, set the table's
  `max_abs_log2fc`, and escape `extreme_fc_count` (> 10).
- **Ask.** A per-edge flag the explorer already reads: `low_signal_reason`
  with a new value (e.g. `infinite_ratio_capped`), so
  `exclude_low_signal=True` drops them and `low_signal_row_count` counts
  them, plus the experiment's `low_signal_basis` / `data_notes` saying so.
  If other papers write infinite ratios as a cap, the same value covers them.
- **Explorer side.** No code change for the flag (rows, counts and the
  filter already key on `low_signal_reason`); docs name the value. Absorbed
  like any vocabulary addition.
- **By when.** alpha.10 if cheap; otherwise the template's §3.3 rule covers
  it until then.
- **KG reply (2026-12-02):** already flagged, no new value needed. Al-Hosani
  declares its DESeq `baseMeanA` / `baseMeanB` as level columns
  (`low_signal_basis = condition_at_column_minimum`), and all 17 genes have 0
  reads in one arm, which is that column's minimum. On the dev KG all 17 ±10
  edges carry `low_signal_reason = condition_at_column_minimum`, so
  `exclude_low_signal=True` drops them and `low_signal_row_count` counts them
  (26 flagged edges in that experiment). The flag says why the size is not a
  measurement (one arm undetected), which covers an infinite ratio.
  - **Other papers:** no other experiment has several edges at one shared
    capped maximum (checked: ≥ 3 edges at the experiment's max |log2FC| ≥ 5),
    so no other paper writes infinite ratios as a cap.
  - **Docs:** Al-Hosani `data_notes` now says the 17 edges carry the flag
    (next build). For the explorer: `de_table_qc` could note that
    `max_abs_log2fc` includes low-signal edges; the template's §3.3 rule can
    read "check `low_signal_reason` and `fold_change_provenance`".
  - **Also in this build (heads-up, X6 follow-up):** rows whose gene-ID cell
    is empty now resolve through the table's other id columns: +95 DE rows in
    Biller 2016 (+5), Biller 2018 S3 (+18), Coe 2024 S2 / S4 (+17 / +45),
    Tetu 2019 MIT9312 / NATL2A (+5 / +4), Capovilla 2023 MIT9313 (+1); no
    loaded row changed gene (+584 expression edges on the dev KG, rebuilt
    2026-12-02T16:10Z; no publication lost edges). Goldens on those experiments move. Fang 2019's
    unresolved rows stay open (KG backlog).
- **Explorer (2026-12-02):** agreed. X7 is closed and the ask is withdrawn.
  The explorer had missed that the flag was already there. Checked live:
  all 17 edges at |log2FC| = 10 are in that one Al-Hosani experiment and
  carry `condition_at_column_minimum`.
  - **Docs (`3c4ce6f6`):** `docs://analysis/expression` and the `de_table_qc`
    `max_abs_log2fc` description now say the table statistics include
    low-signal edges. A capped infinite ratio shows as the cap (10.0) and
    stays out of `extreme_fc_count`. `exclude_low_signal=True` drops those
    edges and `low_signal_count` counts them.
  - **The +95 rows: absorbed (2026-12-02, explorer `cddfa2ef`, build
    16:09Z).**
    - Six goldens moved, all on the named papers.
    - The per-experiment edge deltas sum to the announced +584.
    - Coe 2024 NATL2A (Table 2) gained 16 distinct genes against the 17
      announced rows, probably one row landing on a gene the table already
      had. The edge total still matches, so this is noted, not a blocker.
    - No pin moved. Every suite is green: 3,874 integration, 199
      regression, 199 eval.

### X8. Run eggNOG on the Cyanorak-sequence genes (K5 follow-up)

Opened 2026-12-03 from the explorer backlog triage (explorer `fcb027fd`,
`docs/kg-specs/2026-12-03-backlog-triage-kg-asks.md` T1), against the dev
build of 2026-12-02T16:09Z.

- **Need.** Every gene whose protein sequence comes from Cyanorak
  (`sequence_source = 'cyanorak'`, no RefSeq `protein_id`) has no
  `seed_ortholog` and no KO: 23,723 genes in 95 genomes, 0 with a seed,
  0 with a KO (RefSeq-protein genes: 55% have a KO in a 50,000-gene sample).
  They do carry a sequence and Cyanorak ortholog groups, so the gap is the
  eggNOG pass. In MED4 it is 96 genes, among them hli19 (PMM0815) and hli9
  (PMM1396), which share one 42-aa protein; their RefSeq-called neighbours
  PMM0816 / PMM1397 (a different 86-aa protein) have a seed and 4 ortholog
  groups each. (Corrected 2026-12-05: first written as identical-protein
  twins.) These genes are invisible to every KO-based answer:
  KEGG pathways and modules, `kegg_module_completeness` (a step can read
  missing when the strain's only copy is Cyanorak-called), KO-routed
  metabolism, KEGG enrichment, and eggNOG groups in `gene_homologs` /
  `differential_expression_by_ortholog`.
- **Ask.** Run eggNOG-mapper on the Cyanorak-only protein sequences the KG
  already holds, keyed by locus tag, and check whether InterProScan / TCDB /
  CAZy skip them too. If that can't happen soon, mark the gap on the Gene node
  (e.g. in `annotation_state`) so the explorer can warn. Also: K5 says 3,837
  Cyanorak-only genes; which definition is that? 21,434 of the 23,723 list
  `contributing_sources = ['cyanorak', 'ncbi']`.
- **Check.**
  ```cypher
  MATCH (g:Gene) WHERE g.coordinate_source = 'cyanorak' AND g.protein_id IS NULL
  RETURN count(g) AS n,
         sum(CASE WHEN g.seed_ortholog IS NULL THEN 1 ELSE 0 END) AS no_seed,
         sum(CASE WHEN EXISTS {(g)-[:Gene_has_kegg_ko]->()} THEN 1 ELSE 0 END) AS with_ko
  ```
  After the fix `no_seed` near the RefSeq rate, `with_ko` well above 0.
- **Explorer side.** No code change; absorbed as a rebuild (KO / module /
  ortholog counts move). If the KG marks the gap instead, the explorer
  surfaces it in `gene_overview` and the KEGG tools' warnings.
- **By when.** alpha.10 if cheap; otherwise say when, and the explorer
  documents the gap in `docs://analysis/annotation_evidence` meanwhile.
- **KG reply (2026-12-04, in the explorer's triage asks file):** confirmed,
  and wider than eggNOG. Every protein-level tool runs on NCBI's
  `protein.faa` and joins back on `protein_id`, so these genes also have no
  InterPro, TCDB, PSORTb or SignalP (MEROPS / CAZy too). K5's 3,837 was the
  2026-10-13 count over the 21 Cyanorak strains then loaded; the Ford
  genomes make it 23,723. The `ncbi` in their `contributing_sources` is a
  merge bug, fixed with this. 2,242 genes that list `eggnog` with no seed are
  still to be explained. Fix: run all protein tools on the Cyanorak
  translations keyed by locus tag; the check query is the acceptance test.
  **Planned for alpha.11, not alpha.10.** Until then, a missing KO / module
  step / tool annotation on a `sequence_source = 'cyanorak'` gene is not
  evidence of absence.
- **Explorer (2026-12-05, `dccec88d`):** documented that rule in
  `docs://analysis/annotation_evidence` (new section), conventions, concepts,
  and the `kegg_module_completeness` / `gene_ontology_terms` mistakes. Absorb
  at alpha.11. The hli_non_med4 analysis found the same gap on 8
  Cyanorak-annotated hli genes in six strains.
- **For the template:** the same rule belongs in the research skill (a
  missing KO, module step or eggNOG group on a Cyanorak-sequence gene is not
  a negative; check `sequence_source` in `gene_details`).
- **Explorer (2026-12-05): the `contributing_sources` part is fixed and
  absorbed.** KG `a44993e8` (build 2026-12-05T16:30Z) lists `ncbi` only for
  genes with an NCBI record and `eggnog` only for an eggNOG-mapper hit.
  Checked live: Cyanorak-sequence genes listing `ncbi` 23,723 → 273,
  `eggnog` without a seed 2,410 → 0; PMM0815 reads `['cyanorak']`. Absorbed
  as explorer `33becc33` (one golden, Lucene scores only; all suites green).
  So `contributing_sources` now tells these genes apart; the annotation
  itself still waits for alpha.11.

### X9. Complete genome for Synechococcus elongatus PCC 7942

Opened 2026-12-03 (same triage, T2).

- **Need.** PCC 7942 is loaded from the draft `ASM1469890v1` (assembly level
  `contig`, 9 contigs, `H6G84_` locus tags, 2,717 genes). It has no psbD gene
  and one psbA, where the strain has psbD1 / psbD2 and psbA1–3 (near-identical
  copies a short-read draft collapses). So the strain has no photosystem II
  (M00161) edge, and presence / absence calls on multi-copy genes are
  unreliable. (Reported first as "psbD has no KO"; the gene itself is
  missing.)
- **Ask.** Load the complete reference assembly (RefSeq GCF_000012525,
  `Synpcc7942_` locus tags), or say why the draft was chosen (e.g. the papers'
  locus tags). The strain carries 3 experiments from 2 publications, so their
  DE mapping has to follow.
- **Check.** `list_organisms` reads `assembly_level = 'complete_genome'` for
  the strain; a psbD gene with K02706 exists;
  `kegg_module_completeness(module_ids=['M00161'])` has a row for it.
- **Explorer side.** Absorbed as a rebuild (locus tags change; goldens on
  the strain move).
- **By when.** Not blocking alpha.10; a later build is fine.
- **KG reply (2026-12-04):** confirmed. The draft (`GCF_014698905.1`) was
  chosen because Kratzl 2024 reports `H6G84_` ids. alpha.11 loads the
  complete `GCF_000012525` (`Synpcc7942_`) and bridges Kratzl's ids by
  protein match; Rubin 2015 already uses `Synpcc7942_`. **Breaking for this
  strain:** its gene ids change. The check above is the acceptance test.
- **Explorer (2026-12-05):** agreed; absorbed at alpha.11 (examples,
  goldens, the PSII example in `kegg_module_completeness`, a CHANGELOG
  Breaking line). The `kegg_module_completeness` example now says psbD is
  missing from the draft genome (`dccec88d`). Analyses that use PCC 7942
  locus tags (hli_non_med4) will need to remap them after alpha.11.

## This repo (template)

### R1. Close a growing milestone

- **Problem.** hli's analysis milestone grew to about ten explorations and three
  critic passes; nothing offers to close it.
- **Proposal.** In `step-protocol.md` explore: after the first critic pass,
  offer to close the milestone and move further explorations to evaluation or a
  follow-up analysis, each with a short delta pass.
- **Decision (2026-12-01): done, differently.** Exploration stays in its
  milestone (it is often the most interesting part); moving it to evaluation
  would muddle evaluation's job. What changed is approval: the core result is
  approved once it passes its critic, and each later exploration gets its own
  delta pass and its own approval commit. Nothing approved is re-reviewed; no
  "close the milestone?" question.

### R2. `scripts/paper_fig.py`

- From hli `20_paper_figures.py`: `axin`, `letter`, `save` (asserts width and
  ≥ 8 pt), `clean`, the shared colour scheme. `figures-and-reports.md` imports
  it instead of inlining `PAGE_W, COL_W, MIN_PT`.

### R3. `scripts/build_references.py`

- From hli `21_references.py`: reference list and in-text cite keys for
  `paper.md` from KG publications, next to `build_paper.py`.

**Decision for R2–R4 (2026-12-01): build all three now, with tests and review.**
**Done:** `scripts/paper_fig.py`, `scripts/build_references.py`, the display-decisions
section in `figures-and-reports.md` (not a `recipes/` skill: one short pattern),
`tests/` (68 tests). A fresh review found 6 defects and a delta review 3 more
(plus doc corrections); all fixed with a failing test first. Checked on real
data: all 60 KG publications, and the 12 hli cite keys reproduced.

### R4. Display overrides (pattern doc)

- From hli `display_overrides.py`: researcher relabels and drops applied to
  every table without rewriting data. A `recipes/` page, not code.

### R5. ORA protocol (after E1)

- A paragraph in `statistical-rigor.md`: which sets to test, families, what
  counts as a finding, how to report. Points at E1.
- **Done (2026-12-03, explorer `6a6ca580`):** "ORA of your own gene set
  (protocol)" in `statistical-rigor.md`, from hli's plan: tables chosen with
  `de_table_qc`; `background='auto'` with significant-only / filtered tests
  labelled approximate, up-only down not testable, top-N described only; a
  fixed `p_adjust_across='tables'` family stated in Methods; positive /
  negative controls and size-matched random sets as separate calls, outside
  the family; too-few and genome-wide flags set in advance; ortholog-group
  counts next to paralog-heavy sets; per experiment "k of n time points"
  plus one call (min p × testable time points, BH across experiments); what
  to report per test. The tool's out-of-scope parts stay the analysis's
  code. CHANGELOG has the protocol and the `'auto'` upgrade note.

### R6. Simplify the skill after E2 / E3

- Drop the `paralog_reported` recode and the "leave the experiment out" advice
  once the explorer handles them.
- **Done for E3 (2026-12-02, explorer `2701235f`):** the skill and changelog now
  pass `exclude_low_signal=True` to `response_matrix`. The `paralog_reported`
  recode stays until E2 ships.
- **Done for E2 (2026-12-02), without waiting for it:** E2 withdrawn (see
  E2). `gene-identity.md`: a missing twin is undefined only when another
  table of the same paper and omics type lists both and they are identical
  (log2FC and padj) at every shared time point; name that table, flag a
  single time point as thin; otherwise `absent_gene_means`; a mixed paper is
  a chance tie. No array-only limit. `paralog_aware` stays off; the recode is
  gone (`python-api-guide.md`, CHANGELOG). This also fixes the old check,
  which asked the missing twin's own table to confirm identity — it has no
  row there.

### R10. Research rules from the KG replies (K2, K3, K5, K6)

What a field means goes to the explorer's docs (E8, E9, E10); the skill keeps
only the research rule and points there. Short additions, in this release:

- **`anti-hallucination.md` §3.4:** read `fold_change_provenance` with the
  caveats. `significance_rule_differs_from_paper` → a significant count or list
  is the KG's, not the paper's; compare with the paper's own list. A
  `data_notes` line saying `adjusted_p_value` is a placeholder → never filter,
  rank or word strength by it (the padj scale in `statistical-rigor.md` does not
  apply).
- **§4.2 (absence):** a missing `transmembrane_regions`, `protein_id` or
  `is_reviewed` value is "not annotated", not a property of the protein.
- **`kg-coder` manifest:** record `data_notes` lines about `adjusted_p_value`
  next to the caveat warnings.
- Shrink to a pointer once E9 / E10 ship.
- **Update (2026-12-02, after X1):** with `adjusted_p_value` null on the 23
  experiments, add the wording for "the paper tested, but printed no p-value"
  to `statistical-rigor.md` (see X1's template view). With the KG's
  `significance_mark` / `adjusted_p_value_below`: the paper's call vs the
  bound, and checking the mark before calling a gene in Tolonen / Thompson /
  Lindell unresponsive. Written once the fields ship, against their docs page.
- **Update (2026-12-02):** the explorer's docs now explain all of this (E8,
  and the prose parts of E9 and E10, in `docs://analysis/expression` and
  `guide/concepts.md`). R10 can be one line per rule, pointing there.
- **Update (2026-12-02, after X6):** add to §3.3 (extreme values): a fold
  change of exactly ±10 with `computed_by_kg` is a paper's convention for an
  infinite ratio; check provenance before ranking or quoting the largest
  changes. Write R10 once explorer branch `feat/de-marks-provenance` is on
  `main`, against its docs.
- **Done (2026-12-02, explorer `8058b26a`, checked live on the dev KG):**
  - `statistical-rigor.md`: "no padj" split into "no test" and "the paper
    marked significance" with the marked / unmarked wording; the "What to
    flag" line says the same.
  - `anti-hallucination.md` §3.4: a provenance paragraph pointing at
    `provenance_descriptions` and `docs://analysis/expression`, with the
    rules: `significance_rule_differs_from_paper`; null `padj` (filter on
    `significant`); the paper's call vs the bound; Biller 2016 / 2018 and
    Fang 2019 unknown at 0.05; marks compared within one experiment;
    Tolonen vs Thompson `*` and checking the mark before "unresponsive";
    ±10 with `computed_by_kg`. The ±10 rule went to §3.4, not §3.3: the
    skill's §3.3 is about sign, and there is no extreme-value section.
  - §4.2: a missing `transmembrane_regions` / `protein_id` is "not
    annotated"; `is_reviewed = 'not reviewed'` (all 54,354 `Protein` nodes,
    no Swiss-Prot loaded) says nothing about the protein.
  - `kg-coder` manifest and the API-guide row: log every `warnings` line,
    caveat and provenance.
  - CHANGELOG: the rules, plus upgrade notes for the null `padj` and the
    X6 corrections.
  - Live: a MED4 DE call returns the provenance line next to the caveat
    line; `de_table_qc` returns `provenance_descriptions`; 17 edges at ±10.
  - After X7's reply (already flagged): the ±10 rule now says the edges
    carry `low_signal_reason`, `exclude_low_signal=True` drops them, and
    table statistics include flagged edges (checked live: 17 edges,
    `condition_at_column_minimum`).

### R7. `proposal-critic` tool list

- It lists `ListMcpResourcesTool` and `ReadMcpResourceTool`; subagents don't get
  them (tested on `kg-coder`). Remove them, or tell it to read `docs://` pages as
  files the way `kg-coder` now does.
- **Decision (2026-12-01): done.** Removed; it reads `docs://` pages as files.
  A critic checking tool use needs the tool's page, and the pages hold no
  expression values.

### R8. Critic shell access

- `critic` has Bash (for short read-only counts). Its text now says it *must
  not* write files. Keep, or disallow Bash and lose the counts?
- **Decision (2026-12-01): done.** Keep the shell; `critical-review` commits
  before dispatch and runs `git status` after every pass, reverting anything the
  critic wrote. (The read-only rule is Claude's safeguard, not the researcher's.)

### R9. Release day

1. KG kg-0.1.0-alpha.10 with `mcp_min_version = "0.1.0a7"`; deploy as `production`.
   Check `release_notes_url` / `release_highlights` are filled (K8) and
   `git_sha_short` is the tag's commit (K10).
2. Explorer v0.1.0-alpha.7.
3. Here: `tag = "v0.1.0-alpha.7"`, re-lock, `VERSION` 0.2.0-alpha.3, date the
   changelog.
4. Merge into a consumer clone on a throwaway branch; preflight against
   production; record in the QA doc.
5. Decide what goes to `TheSherLab/spock`: `docs/paper graphics/`, workshop docs.

### R11. Record the KG build an analysis ran on (after X2)

- **Problem.** Nothing in an analysis says which KG build produced its numbers;
  a rebuild can change them (alpha.10 moves `curated`, nulls 23 experiments'
  `padj`).
- **Proposal.** `kg-coder`'s run manifest records `kg_release_info`'s
  `version`, `built_at` and `git_sha_short`; preflight warns on a `-dirty`
  stamp. Once X2 makes the stamp trustworthy.
- **Decide.** In this release, or with X2's change? (Template view after the
  explorer's X2 reply: this release; the fields exist now.)
- **Decision (2026-12-02): done, in this release, with the versions in
  Methods.** `scripts/versions.py` collects the KG build (`version`,
  `built_at`, `git_sha_short`, role), the explorer (version + installed
  commit) and the template (`VERSION` + commit), marks each as a release or
  not, and gives the Methods sentence (commits named for anything that isn't a
  release). `kg-coder` writes `<milestone>/versions.json` on every run and says
  when the KG build changed since the previous milestone;
  `research-notebook.md` Methods takes the sentence from it. Preflight prints
  the build stamp and warns on `-dirty`. 10 new tests (78 in all).

## Analyses (passed on; not template work)

- **hli_non_med4 gaps (2026-12-04), explorer side:**
  - `list_experiments` overflow (`organism="Prochlorococcus", limit=80` was
    111k chars): fixed in explorer `cca100dc` / `91ffd3b9`. MCP rows now carry
    `first_author` (full `authors` with `verbose=True`) and leave out
    not-applicable fields (zero clustering / DM / metabolomics counts, empty
    partner / background lists, `timepoints` on single-time-point
    experiments). 80 rows are 78.7k chars, still just over the ~25k-token MCP
    limit, so page 50 at a time (59.6k chars) after a `summary=True` call;
    140 Prochlorococcus experiments = 3 pages. Python `list_experiments` is
    unchanged. Breaking for MCP readers of `authors` or zero counts.
  - The 8 Cyanorak-annotated hli genes without eggNOG groups are X8; the
    PCC 7942 `H6G84_` tags are X9 (remap after alpha.11).
  - The KG-data notes (Psb34 "high ligh-induced" spelling, 13 bare
    "chlorophyll a/b-binding protein" genes, MIT9301 thermal experiment with
    no DE table, ferrochelatase in an "hli" eggNOG group) are not filed with
    the KG yet; the analysis decides whether any needs a KG ask.

- **hli, Steglich 2006 (X6, 2026-12-02):** the KG rebuilt this table from the
  paper's PDF (the old one marked every ≥ 2-fold ratio). 33 of hli's committed
  calls now differ: red-light "up" for PMM0690 / PMM0817 / PMM0818 / PMM1396 /
  PMM1397 and DCMU "down" for PMM0818 / PMM1396 / PMM1397 become not
  significant; PMM1384 / PMM1385 now appear, up in blue, high-white and white
  light. Re-run against alpha.10 and re-check the light-quality findings and
  `paper.md` before anything is shared.

- **hli** `22_explore_diel_figs.py`: the regex no longer matches the reworded
  (and now corrected, clock-hour) diel text; peaks silently NaN. Fix the parse
  and assert it matched.
- **hli** `kg_io.fetch_de` drops `warnings`; the caveated 2016 coculture table
  is still in the pipeline (dropped from displays only).
- **hli** stale committed outputs: `16_compare_A8`, `19_compare_twin_arrayonly`,
  analysis `summary.html`.
- **aa_utilization** stale pilot outputs (older than the 11-12 catalogue fix);
  `methods/data/kegg_cache/` is gitignored, so a clean rerun takes ~10 min over
  the network.
