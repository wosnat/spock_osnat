# Release QA — template 0.2.0-alpha.3 (Spock), pre-release round

**Date:** 2026-11-30 · **Branch tested:** `wip/de-table-qc` in `spock_osnat` ·
**Tested on:** Linux, against a local dev KG. This round runs *before* the KG
and explorer releases; the merge into a separate consumer clone and the run
against the production KG are left for release day (below).

| | Version |
|---|---|
| Template | 0.2.0-alpha.2 + `[Unreleased]` (to become 0.2.0-alpha.3) |
| Explorer | `main` @ `235b786`, re-checked at `3b79e91` (to become v0.1.0-alpha.7) |
| KG | `0.0.0-dev`, `main` @ `90e3652d`, role `local-dev` (to become kg-0.1.0-alpha.10) |
| Python | 3.12 |

**Verdict: green**, with the fixes below applied on the branch.

## Results

| Check | Result |
|---|---|
| Merge into a consumer clone | **Not run** — release day |
| `uv sync`, preflight | **Green** on the local dev KG. New KG-minimum check: a simulated production alpha.8 goes red, alpha.10 green, a local dev build warns |
| MCP server over stdio | Pass: 44 tools, `kg_release_info` verdict `ok` (17/17 asserts), `gene_overview` and `de_table_qc` return data, 123 docs resources, tool pages for the two new tools served |
| Allow-list vs served tools | **Fail → fixed.** 42 allowed vs 44 served; added `de_table_qc`, `kegg_module_completeness`. `proposal-critic` gets `kegg_module_completeness` only |
| Usage hook | Pass: object / array / non-JSON / failure events, `false` and `0` kept; a real logged line checked |
| Report index / paper builders | Pass on copies of hli and ntcA; all figures embedded |
| Platform packages | Pass by inheritance: the lock differs from 0.2.0-alpha.2 only in the explorer source, whose dependencies are unchanged |
| Existing analyses on the new stack | Pass: 85 scripts and 70 tests across four analyses ran with exit 0 on copies; core results unchanged. One silent loss (below) |
| Skill links / cold read | **Fail → fixed.** Links and anchors resolve; the cold read found 10 problems that would cause a wrong action and 8 unclear passages (below) |

## Cold-read findings fixed

- Plan step 4 ran `de_table_qc` on the targets in control-validated mode. In
  tables listing only significant genes, every target field (including
  `summary=True`'s `by_target`) reveals the answer. Now: control genes in
  control-validated mode — the table-level fields are identical whatever genes
  are passed (checked on all 83 MED4 tables). `gene_overview` (significant
  counts) waits until approval too.
- `paralog_aware=True` marks `paralog_reported` for any ortholog-group member in
  any table, broader than the twin rule; the skill now says when to recode it.
- `response_matrix` has no `exclude_low_signal`; the skill said to use it.
- The evaluation critic's scope excluded `decisions_log.md` and `paper.md`,
  which its label check reads. Delta passes now name their agent.
- `data_notes` / `table_scope_detail` are verbose-only; now said.
- `kg-coder`'s reading list lacked statistical-rigor and "Verifying the method".
- Decide-gate checklist finalized before the critic; pages not rebuilt after
  dispositions; Plan close didn't update `overview.html`; the index description
  didn't match the script.
- `analyses/README.md`, README step 5 and `CLAUDE.md` described the old Plan.
- My own new text: `EnrichmentResult` warnings "not an attribute" (it is
  `result.warnings`), and "no call matrix yet" (`response_matrix` is one).

## Re-run of the four analyses

| Analysis | Scripts | Result |
|---|---|---|
| ntcA / urea | 4 + 31 tests | same; 11 gene names changed (KG) |
| aa peptide (spike) | 9 | same; a few EC/KO cells (KG); `s01` needs its CLI arguments |
| aa utilization genomics | 32 | same where inputs are current; differences trace to committed outputs older than an 11-12 catalogue fix (analysis-side). `02_validate_kos` took 589 s: its KEGG cache is gitignored |
| hli light stress | 40 + 39 tests | core results unchanged (calls, twin-collapsed tests, clusters, D5). **Silent loss:** `22_explore_diel_figs.py` — the KG reworded diel-cluster `temporal_pattern`, the script's regex stopped matching, and cluster 1's stated peaks went from 4 (median 16.65 h) to none with exit 0 |

No explorer API change broke a script. The caveat warning on the 2016 coculture
table is returned but discarded by hli's and ntcA's `fetch_de`. Upgrade notes
are in the changelog. New python-api-guide row on regex-parsing KG free text.

## Re-check at explorer `3b79e91` (2026-12-01)

One new commit: genome assembly quality on `list_organisms` (`assembly_level`,
CheckM, an `assembly_levels` filter) and the changelog for alpha.7, which now
requires KG alpha.10 and lists named cyanophages as Breaking. Preflight green;
44 tools = allow-list; `de_table_qc` and docs unchanged; the local KG holds the
assembly data (71 complete genomes, 47 draft or chromosome-level). No analysis
script matches the old `Phage` name. Added: anti-hallucination rule on gene
absence in draft genomes; upgrade notes for the cyanophage rename and the hli paper numbers.

## Left for release day

1. Cut kg-0.1.0-alpha.10 with `mcp_min_version = "0.1.0a7"`; deploy as `production`.
2. Cut explorer v0.1.0-alpha.7 (list the script-breaking changes under Breaking).
3. Pin `tag = "v0.1.0-alpha.7"`, re-lock, `VERSION` → 0.2.0-alpha.3, date the changelog.
4. Merge into a consumer clone on a throwaway branch; preflight against production.
5. Decide whether `docs/paper graphics/` and the workshop docs go to `TheSherLab/spock`.

## Passed on

- **To the hli analysis:** fix the diel regex (or assert it matched); log
  `warnings` in `kg_io.fetch_de`.
- **To the aa utilization analysis:** stale committed outputs; consider
  committing the KEGG cache.
- **Open, unverified:** whether `ReadMcpResourceTool` / `ListMcpResourcesTool`
  prompt in subagents (they're not on the allow-list).
