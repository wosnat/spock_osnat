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

Versions at the time of writing: explorer `main` @ `3b79e91` (→ v0.1.0-alpha.7),
KG `main` @ `90e3652d` (→ kg-0.1.0-alpha.10), template 0.2.0-alpha.2 +
`[Unreleased]` (→ 0.2.0-alpha.3).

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

### E3. `exclude_low_signal` on `response_matrix`

- **Problem.** `differential_expression_by_gene`, `_by_ortholog` and
  `gene_response_profile` take it; `response_matrix` doesn't, so the skill says
  to drop whole experiments with `fold_change_inflated_at_low_counts`.
- **Proposal.** Pass it through.
- **Decide.** In alpha.7? (Small.)

### E4. Which field a text match hit

- **Problem.** `genes_by_function` searches gene name, product and description
  together; "found by name" vs "by product" needs Cypher or post-filtering.
- **Evidence.** hli gaps log (plan).
- **Proposal.** A `matched_fields` list on each row.
- **Decide.** Priority.

### E5. `gene_ontology_terms(mode='rollup')` needs `level`

- **Problem.** It raises `ValueError` without `level`. Logged as friction in hli.
- **Proposal.** Default a level, or keep the error and have it suggest one.
- **Decide.** Which.

### E6. Script-breaking changes under Breaking

- **Problem.** alpha.7's Breaking section lists the other-organism `ValueError`
  and the cyanophage names. `gene_response_profile` row order, exact strain
  matching and omitted null rank fields in MCP output are under
  Changed/Fixed, but each can change a script's output. The 0.2.0-alpha.2 QA
  asked for the same.
- **Proposal.** Add a line each under Breaking, or a short "may change your
  output" list.

## KG

### K1. Growth phase of the control arm

- **Problem.** Per-time-point `growth_phase` describes the treatment arm only;
  the control arm's state (e.g. dying axenic MED4 in the 2025 coculture) is in
  `design_notes` free text.
- **Status.** On the KG backlog (commit `2975112f`).

### K2. Tolonen 2006: list-based significance

- **Problem.** padj is only 0.01 or 1 and does not track |log2FC|; ntcA at
  |log2FC| rank 6 is `not_significant`. The experiments carry no caveat.
- **Proposal.** `significance_rule_differs_from_paper` or a new caveat, plus a
  `data_notes` line.

### K3. Pandhal 2007 HL vs LL proteomics: 6 significant vs ~15 in the paper

- **Problem.** The table description says about 15; the KG holds 6. No caveat.
- **Proposal.** Check against the paper; caveat or `data_notes`.

### K4. KEGG-valid KOs missing from the KG

- **Problem.** The KG holds a KO only when a gene carries it. ArgZ (K27545,
  K27542), tnaA (K01667), tpl (K01668), PAL (K10775) are absent, so whole routes
  can't be assessed, and "KO not in KG" can't be told from a typo.
- **Evidence.** aa_utilization gaps log: 46 of 110 catalogue KOs; rechecked
  2026-12-01 for these five.
- **Proposal.** Load the full KO list (no genes needed), or a flag on a lookup
  saying "valid in KEGG, no gene in the KG".

### K5. hli annotation gaps

- PMM0815 and PMM1396 have no `protein_id` (twin copies sharing one UniProt
  entry?). TX50_RS09730 has no GO/Pfam/InterPro; PF31213 has no descriptive
  name; PMM0816/PMM1397 show 0 TM regions where 16 of 23 hli have one.

### K6. Curated GO "branched-chain amino acid transporter" on urea transporters

- MED4 urtC/urtE (PMM0972/PMM0974) carry go:0015658 (curated) but are urea
  porters (TCDB 3.A.1.4). Check the source of the curation.

### K7. Zinser 2009 clusters (unverified since the rebuild)

- Cluster sizes summed to 1697 vs `total_gene_count` 1756. The KG has since
  fixed cluster gene counts (`c74c294d`) and the peak text; recheck.

### K8. Release metadata

- `kg_release_info` returns an empty `release_notes_url` and null
  `release_highlights` on the dev build; check they are filled in the release.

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

### R6. Simplify the skill after E2 / E3

- Drop the `paralog_reported` recode and the "leave the experiment out" advice
  once the explorer handles them.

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
2. Explorer v0.1.0-alpha.7.
3. Here: `tag = "v0.1.0-alpha.7"`, re-lock, `VERSION` 0.2.0-alpha.3, date the
   changelog.
4. Merge into a consumer clone on a throwaway branch; preflight against
   production; record in the QA doc.
5. Decide what goes to `TheSherLab/spock`: `docs/paper graphics/`, workshop docs.

## Analyses (passed on; not template work)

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
