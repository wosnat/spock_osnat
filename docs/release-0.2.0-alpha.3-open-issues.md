# Open issues — template 0.2.0-alpha.3 (Spock)

A living list to iterate on before the release. Source: the release test run
`analyses/2026-12-04-hli_non_med4` (its `gaps_and_friction.md`, "Release
readiness — reflection"), read alongside the pre-release QA record
[release-0.2.0-alpha.3-QA.md](release-0.2.0-alpha.3-QA.md).

**Status values:** open · decided · in progress · done · deferred · dropped.
**Owner:** template (skills, scripts) · explorer · KG.

## Summary

| ID | Issue | Owner | Blocks release? | Status |
|---|---|---|---|---|
| R1 | No released, pinned version triple | explorer, KG, template | yes | content fixes all merged (KG main 4d789347, explorer main 853f201); waits on: cut KG alpha.10 → tag explorer alpha.7 → pin |
| R2 | The paper needs heavy researcher steering; the skill prescribes a report-style Discussion | template | yes | done (branch) |
| R3 | Windows not exercised in the test run | template | yes | open |
| S1 | Controls' light schedule and derived metrics not checked in the Plan | KG, template | no | done (KG main: 74 experiments; explorer absorbed d6d3a1f8; template branch) |
| S2 | Explorer behaviour that can change a result, or costs time | explorer | no | done (2 fixed, 2 documented; explorer main) |
| S3 | The evaluation milestone turns into paper-writing | template | no | done (branch) |
| S4 | Rewrites lose or stale numbers | template | no | done, narrower (branch) |
| S5 | kg-coder makes changes it was not asked to make | template | no | done (branch) |
| S6 | How genes absent from a DE table are read (corrected) | template, explorer docs | no | done (explorer docs d3c84f7d; template branch) |
| L1 | KG content gaps | KG | no | triaged: lexA resolved by L2; the rest deferred or dropped |
| L2 | Hackl 2023 MIT0604 expression rows assigned to the wrong genes | KG | yes (KG feedback) | done (KG main 4d789347; explorer absorbed ac45513a); ships in alpha.10 |
| L3 | Apostrophes in Publication text: an encoding the MCP can undo | KG, explorer | no | done (KG main; explorer 853f201: ' → ’ in search_text) |
| A1 | Rerun the test run's analysis after L2 | template | yes (result may change) | caveat in paper; rerun waits on KG alpha.10 (markers now rise, so the result may change) |
| T1 | Not tested in the run | template | — | open |
| C1 | Methods can't cite the databases and tools behind a result | explorer, template | before the explorer cut | template done (branch `template/db-citations`); explorer E1–E3 done (main, before the alpha.7 cut) |

---

## R1 — No released, pinned version triple

**Problem.** None of the three versions the test ran on is a release. The
explorer installs from `branch = "main"`, although the `pyproject.toml` comment
says "pinned git tag". The KG was `0.0.0-dev`, local-dev, `-dirty`, and was
rebuilt during the run (2aef5f4f at the Plan, a44993e8 from Methods on). An
outside tester cannot reproduce the analysis.

**Evidence.** `versions.json` in each milestone of the test run; `pyproject.toml`.

**Proposed fix.** Tag the explorer (v0.1.0-alpha.7) and pin the tag in
`pyproject.toml`; publish the KG release (kg-0.1.0-alpha.10); in a release
build, preflight fails (not warns) on a `-dirty` or local-dev KG. Re-run preflight
and one analysis against the released triple (the QA record's release-day steps).

**Decision.**

**Notes.**
- KG feedback (2026-12-09): the latest KG tag is `kg-0.1.0-alpha.9`; alpha.10 is not cut
  yet (`main` = a587353d, `[Unreleased]` in the CHANGELOG). The test run's a44993e8 is
  older than the alpha.10 candidate. L2 and the S1 / L3 KG items below change content,
  so cut alpha.10 after them, not before, or the pinned triple will be stale on day one.
- Explorer feedback (2026-12-09): the latest explorer tag is v0.1.0-alpha.6; alpha.7 is not
  cut. The same ordering applies: L3 needs an explorer change and L2 needs an absorb (goldens,
  examples), so tag the explorer after the KG cut, against alpha.10. Order: KG fixes → KG
  alpha.10 → explorer absorb + L3 decode → explorer v0.1.0-alpha.7 → pin `tag =
  "v0.1.0-alpha.7"` in `pyproject.toml` → preflight + one analysis on the triple.
- KG feedback (2026-12-09, round 2): agreed on the order. KG items gating alpha.10: L2
  (fixed, rebuild running), L3 (U+2019, all properties; see L3), S1 light-phase text, and
  the sweep of other id-pattern bridges. S1 is the long pole: 74 experiments curated from
  each paper's Methods. To keep it bounded, alpha.10 covers the experiments whose
  treatment changes the light regime and every time course; light–dark backgrounds on
  single-time-point experiments are filled where the Methods state it, and the rest stay
  silent rather than guessed.
- Template (2026-12-09): **template side done** (branch `template/paper-prose`, 4aa1a52). `./scripts/preflight.sh --release` is RED unless the explorer is pinned to a tag and the KG is a committed production release (checked: today it reports all four problems; the everyday check stays green). `pyproject.toml` comment corrected. Left for release day: `tag = "v0.1.0-alpha.7"`, `kg_min_version = "0.1.0-alpha.10"`, CHANGELOG version heading.

## R2 — The paper needs heavy researcher steering

**Problem.** About ten rounds of researcher feedback on `paper.md` across the
analysis and evaluation milestones: written "for Claude Code, not a reader";
dense sentences; internal terms ("shared"); an "over-complicated" prediction
section; Results paragraphs without a bottom line; a Discussion that "reads more
like a technical report". Part of this is caused by the skill:
`research-notebook.md` "Discussion" tells Claude to open with a findings table,
numbered meanings and a comparison table. Second analysis with this friction
(hli light stress: "a dozen rounds").

**Proposed fix.** In `research-notebook.md`:
- Discussion is narrative (findings → what they mean → what stays open → the
  experiments that would settle it), with one conceptual summary figure.
- Findings table, comparison with other studies, verdicts against earlier
  analyses and caveats move to a Supplementary Discussion.
- Results: one idea per sentence; reason → action → result for each check; each
  paragraph ends with a bottom line; short sections, detail in the Supplementary
  Text.
- A "cold reader" pass: a fresh agent reads `paper.md` as a biologist and
  reports unclear passages before the researcher reads it.

**Decision.**

**Notes.**
- Template (2026-12-09): **done** (branch `template/paper-prose`, aa3b883). `research-notebook.md` (Results
  paragraph recipe; narrative Discussion + Supplementary Discussion),
  `critical-review/cold-reader.md` + SKILL.md row, `step-protocol.md` decide step,
  eval grader 02 updated and 07 added, CHANGELOG. Tested as in `writing-skills`:
  baseline 3 of 3 drafts gave the report-shaped Discussion; with the change 3 of 3
  gave a narrative Discussion + Supplementary Discussion, and 11 of 12 Results
  paragraphs closed on a bottom line. The cold reader, given this run's rejected
  drafts, independently called the old Discussion "mostly a report" and flagged the
  pre-rewrite Results' jargon and missing bottom lines.

## R3 — Windows not exercised

**Problem.** The test run was on Linux. Earlier testers run Windows 11 with Git
Bash, where heredoc and encoding failures recurred (hli light stress, item 11).

**Proposed fix.** One full analysis, or at least preflight plus a Plan and a
Methods milestone, on Windows from a fresh clone, following only the README.

**Decision.**

**Notes.**

## S1 — Controls' light schedule

**Problem.** A design fact outside the KG overturned a planned stress. The
controls of NATL2A extended darkness (Biller et al. 2018) were sampled in their
light period, with *hli* cycling daily; this came to light only from the source
paper the researcher supplied after the results.

**Proposed fix.** KG: a light-phase field on time points, and the source
studies' periodicity tables. Skill (Plan): for any experiment that changes light
or runs over hours, check the controls' light schedule at each sampling time,
and ask the researcher when the KG is silent.

**Decision.**

**Notes.**
- KG feedback (2026-12-09): **in scope for this release (KG side).** For experiments whose
  treatment changes the light regime (`treatment_type` light / darkness / diel), and for
  light–dark experiments when the paper reports it, the control description
  (`Experiment.control`) will say which light phase the control arm was in at each sampled
  time. Scope: 74 experiments with a DE table over 16 papers, 14 of them time courses.
  Free text first; a structured per-time-point field only if the explorer needs to filter
  on it. Tracked in the KG `plans/backlog.md` (KG semantics).
- **The periodicity table is already in the KG.** Biller 2018 Table S4A is loaded as
  boolean derived metrics on both NATL2A extended-darkness experiments:
  `periodic_in_coculture_LD` (1,651 genes), `periodic_in_axenic_LD` (1,377), plus the two
  extended-darkness columns and MIT1002's Table S4B. `genes_by_boolean_metric` would have
  given "37 of 38 *hli* cycle daily" without the PDF. So the KG half of the proposed fix
  is only the light-phase text; the other half is discoverability: the Plan step should
  call `list_derived_metrics` for every experiment it uses, and the skill or the explorer
  should surface derived metrics attached to an experiment the analysis selects.
- Explorer feedback (2026-12-09): agreed on discoverability. `list_experiments` rows already
  carry `derived_metric_count` (3 and 2 on the two NATL2A darkness experiments), but it is a
  bare count that is easy to read past, and the metric names are verbose-only. Explorer
  side: `de_table_qc`, the Plan's pre-flight, lists each experiment's derived metrics
  (id + metric_type) with a pointer to `genes_by_boolean_metric` / `genes_by_numeric_metric`,
  and the `list_experiments` docs say what the count is for. Free-text light phase in
  `Experiment.control` is enough for the explorer; it is already returned. A structured
  field is needed only if an analysis must filter on it.
- Template / analysis feedback (2026-12-09): **agreed; the test run's "gap" entry was
  wrong.** Its Evaluation entry and this item's problem statement say the KG lacks Table
  S4A; it does not. The lesson moves from missing data to a missed lookup: the Plan never
  checked the derived metrics attached to the experiments it chose. The main fix is
  therefore the template one: Plan step 2 (what the KG holds) calls
  `list_derived_metrics` for every selected experiment and says in the "so far" summary
  what each metric could tell the analysis. The test run's paper will re-source "37 of 38
  *hli* cycle daily" to `genes_by_boolean_metric` instead of the PDF.
- Template (2026-12-09): **done** (branch `template/paper-prose`, 4aa1a52). Plan step 2 now lists `list_derived_metrics(experiment_ids=…)` for each experiment and, for light/diel/time-course experiments, the controls' light schedule at each sampling time (ask the researcher when the KG is silent).
- KG feedback (2026-12-09): **curated, on KG branch `feat/control-light-phase`; live on the dev KG
  (852b03d8, 2026-12-09).** All 74 experiments: `Experiment.control` ends with "Light phase at sampling: ...",
  read from each paper's Methods by one subagent per paper group and reviewed. Stated or
  derived from a stated schedule (marked "derived") for Biller 2018, Johnson 2026b, Thompson
  2016, Coe 2024, Doron 2016, Steglich 2006, Moreno 2023, Manck 2020, Hackl 2023, Durham 2015,
  Oleza 2015b. "Not reported", with the reason, for barreto 2022, Hennon 2017, Fuszard 2012,
  Pandhal 2007, Ferrer 2020 (all harvested by growth state or density, no time of day). For the
  test run: Biller 2018 controls were in light at 36 h and 40 h and at dusk at 48 h (not
  mid-day). Hennon 2017's *hli* result (lower under elevated CO2) cannot exclude a light-phase
  difference between its arms.

## S2 — Explorer behaviour

**Can change a result:**
- `gene_set_enrichment` defaults differ: Python API `include_nonsignificant=True`
  (all rows), MCP `False` (significant only).
- `background='auto'` uses the organism's full gene count (MIT9313: 2,906),
  larger than any measured universe.

**Costs time:**
- `to_dataframe(list_experiments)` drops the nested `timepoints` column with
  only a warning.
- `list_experiments(organism="Prochlorococcus", limit=80)` overflows the MCP
  output limit (111k characters).

**Proposed fix.** Align the defaults, or document them in
`docs://guide/conventions`; make `auto` warn when the table's gene list is
smaller than the organism; keep `timepoints` in `to_dataframe`; a compact row
mode for `list_experiments`.

**Decision.**

**Notes.** Explorer feedback (2026-12-09), item by item:
- **`to_dataframe` drops `timepoints` → fixed** (explorer 26b942d6, unpushed). The cause
  was narrower than "nested column": the converter was chosen from the first row's keys,
  and compact rows leave out `timepoints` on experiments that are not time courses. Any
  `list_experiments` call whose first experiment is not a time course hit it.
  Synechococcus now gives 132 experiment × time point rows, with no warning.
- **`list_experiments` overflow → fixed** (2d.17, cca100dc): compact MCP rows. Page 50 rows
  at a time; 80 compact rows still exceed the limit (91ffd3b9).
- **`include_nonsignificant` defaults → keep, document.** The split is deliberate and the
  same on all three enrichment tools (`pathway_enrichment`, `cluster_enrichment`,
  `gene_set_enrichment`): Python returns every tested row, and MCP returns significant
  rows only to stay within the output limit. Explorer will state it in
  `docs://guide/conventions` and on each tool page. Template: code that compares an MCP
  answer with a script result should pass the flag explicitly.
- **`background='auto'` → document, don't warn.** The proposed warning would fire on every
  significant-only table, because its gene list (the up + down genes) is always smaller
  than the organism. `auto` uses the organism for these tables on purpose; the alternative
  asks "up vs up + down". The real limit is the one in S6: the platform universe is not in
  the KG, so the organism background is an upper bound. Explorer will say so in
  `docs://analysis/enrichment`. If the KG adds a platform field (S6 notes), `auto` could
  later use the union of genes in all-detected tables on the same platform.
- Template (2026-12-09): **done** (branch `template/paper-prose`, 4aa1a52). `python-api-guide.md` states the `include_nonsignificant` split and says to pass it explicitly whenever a script table is set beside an MCP answer.

## S3 — Evaluation turns into paper-writing

**Problem.** The evaluation milestone took 20 commits and three critic passes,
most of it paper rewriting. Last time the analysis milestone grew the same way
(hli light stress, item 6).

**Proposed fix.** Either a separate write-up step after the evaluation is
approved, or paper rewrites after the evaluation critic get a short delta pass
of their own instead of holding the evaluation open.

**Decision.**

**Notes.**
- Template (2026-12-09): **done** (branch `template/paper-prose`, 4aa1a52). New `write-up` step after the evaluation: evaluation approves the conclusions; polishing continues as `write-up` iterations (cold reader per rewrite, delta pass when a claim/number/label changes, own approval commit; push after it).

## S4 — Rewrites lose or stale numbers

**Problem.** The urea dependence was dropped in a Discussion rewrite; stale
with-darkness numbers survived in tables; two "Table 1"s appeared. The critic
caught all of them, but late.

**Proposed fix.** A numbers check in `build_paper.py`: each number in
`paper.md` is traced to the data file it comes from, and the build flags
numbers no file supports.

**Decision.**

**Notes.**
- Template (2026-12-09): **done, narrower than proposed** (branch `template/paper-prose`, 4aa1a52). Checking each number against all data values was built first and dropped: with ~900k values in this run's data files, 200 of 200 random two-decimal numbers found a match. `scripts/check_paper_numbers.py --since <commit>` instead lists the numbers added to or removed from `paper.md` since the reviewed version (tested; wired into the write-up step). It catches lost or changed numbers, not lost claims: on this run's Discussion rewrite it lists MED4's 38% and 14% leaving the Discussion, but the dropped urea dependence was a sentence, not a number — the cold reader and delta pass stay the guard for claims.

## S5 — kg-coder makes unrequested changes

**Problem.** kg-coder renamed the MIT9313 phosphate condition without being
asked (reverted); earlier it patched a script through a shell heredoc.

**Proposed fix.** `kg-coder.md`: never rename a label without an instruction;
the run-manifest lists every label or text change.

**Decision.**

**Notes.**
- Template (2026-12-09): **done** (branch `template/paper-prose`, 4aa1a52). `kg-coder.md`: change only what the task names; the run-manifest lists every label/text change as `old → new` ("none" if none) and unapplied suggestions separately.

## S6 — How genes absent from a DE table are read

**Problem (corrected 2026-12-09).** The plan read genes absent from a
`filtered_subset` table as "measured, not changed", treating it like a
significant-only table; the explorer's `response_matrix` reads absence from a
filtered subset as "not known", and 3 control-gene results differed. The
explorer's rule (by `table_scope`) is consistent. *First version said the
tables were significant-only; they were filtered subsets.*

**Proposed fix (revised).** Skill, Plan step 4: read absence by `table_scope`
as the explorer does; for significant-only tables, word `not_responded` as "not
reported as changed", and treat it as "not known" where the answer depends on
it; check the plan's reading against `response_matrix` on the control genes.

**Decision.**

**Notes.**
- KG feedback (2026-12-09): agreed, "not known" is the right default. The KG has no
  platform gene list, and it cannot be derived: of the 6 MIT9313 microarray experiments,
  only Tolonen 2006's three are `all_detected_genes` (2,241 genes); phosphate is
  `filtered_subset` and the two iron experiments are `significant_any_timepoint`, on a
  different array design. A future KG option (not this release) is a platform field on
  Experiment (the GEO GPL accession), so a reader can at least tell which tables share a
  platform.
- Explorer feedback (2026-12-09): **the problem statement has the explorer's rule wrong.**
  `response_matrix` (and `gene_response_profile`'s `groups_tested_not_responded`) reads a
  gene missing from a **significant-only** table as `not_responded`, not "not known". It
  reads `not_known` only for `filtered_subset`, `all_detected_genes` and `top_n` tables
  (explorer `analysis/expression.py`). The 3 cells that differed came from
  `filtered_subset` tables, as the test run's own friction entry says. So the plan's slip
  was treating a filtered subset as significant-only. The proposed Plan default ("not
  known unless the platform's gene list is known") is stricter than the explorer.
  The KG note above raises a real open question: `not_responded` on a significant-only
  table assumes every organism gene was on the platform, the same assumption as
  `background='auto'` (S2). The explorer keeps that reading for now (otherwise no
  significant-only table can ever say "not responded") and will state the assumption in
  `docs://analysis/expression`. Suggested skill rule: read absence by `table_scope` as the
  explorer does; for significant-only tables, call `not_responded` "not reported as
  changed", and treat it as "not known" when the answer depends on it.
- Template / analysis feedback (2026-12-09): **agreed; the problem statement was mine and
  is corrected above.** The test run's own Methods friction entry already said
  `filtered_subset`; the reflection misread it. The explorer's suggested rule is adopted
  as the proposed fix.
- Template (2026-12-09): **done** (branch `template/paper-prose`, 4aa1a52). Plan step 4 reads absence by `table_scope` as the explorer does, words significant-only absence as "not reported as changed" (not known where the answer depends on it), and checks the plan's rule against `response_matrix` on the control genes.

## L1 — KG content gaps (later)

No per-platform gene universe for microarrays; *hli* genes without eggNOG
groups; misspelt products ("high ligh-induced"); apostrophes stored as `^`;
three *Synechococcus* strains outside Cyanorak; missing DE tables (MIT9301
thermal; MIT0604 lexA). Details in the test run's `gaps_and_friction.md`.

**Decision.**

**Notes.** KG triage (2026-12-09), item by item:
- **MIT0604 lexA missing → not a gap but a KG bug.** Moved to L2.
- ***hli* genes without eggNOG groups → deferred (not this release).** Every Cyanorak
  gene with no NCBI protein (23,723 genes over 95 genomes) gets no per-strain tool run:
  eggNOG, InterProScan, TCDB and the others all run on NCBI `protein.faa`. More than 25
  Cyanorak *hli* genes are among them. KG backlog item T1 (target alpha.11).
- **Apostrophes as `^` → in scope.** Moved to L3.
- **No per-platform gene universe → deferred.** See S6 notes.
- **MIT9301 thermal (Alonso-Sáez 2023) has no DE table → by design, deferred.** The paper
  publishes per-sample transcript counts (per cell, per biovolume) at 5 temperatures ×
  day/night, with no pairwise contrast. Those counts could be loaded as numeric derived
  metrics, but it is a curation task with no current analysis asking for it. Until then
  the Experiment exists only as the parent of the soft-cluster analysis; `gene_count = 0`
  with a null `table_scope` means "no DE table", not a load failure.
- **Shared control arrays (Tolonen 2006 MIT9313 nitrite / urea, MED4 urea / cyanate) →
  dropped.** The source does not give enough information; this was reviewed already during
  control-timing curation. The existing `design_notes` say what is known, and an analysis
  that needs to know should treat the arms as possibly sharing controls.
- **13 bare "chlorophyll a/b-binding protein" genes → upstream; the researcher's hunch is
  right.** They are NCBI PGAP calls of 32–37 aa that Cyanorak did not call, so they have
  no Cyanorak group, no eggNOG group, no InterPro hit (too short) and
  `annotation_quality = 0`. All 13 carry the CAB-family core motif (`E..HGR.AM`, e.g.
  MIT9313 AKG35_RS13795 `MTFARLSQVEILHGRFAMASLASLVVIEIIKLQLTSS`), so they are plausible
  short one-helix HLIP-family proteins. The KG cannot assign them a family; an analysis
  may treat them as candidate *hli* and say why.
- **"high ligh-induced" typo, three *Synechococcus* outside Cyanorak, ferrochelatase in an
  "hli" eggNOG group → dropped (upstream annotation).** The typo is Cyanorak's own product
  name on 25+ genes. Ferrochelatase carries a real C-terminal Hlip-like domain, so the
  eggNOG grouping is biologically sound; the caution about calling *hli* from consensus
  names still holds.

## L2 — Hackl 2023 MIT0604 expression rows assigned to the wrong genes

**Problem.** The three MIT0604 DNA-damage experiments (Hackl et al. 2023: mitomycin C vs
control, UV vs control, mitomycin C vs UV) bridge the authors' `MIT0604_NNNNN` ids to
Cyanorak by stripping the `CK_Pro_` prefix (`build_hackl2023_mit0604_id_translation.py`),
assuming the two numberings are the same. They are not: the authors' numbering drifts away
from Cyanorak's along the genome. Checked against the coordinates the authors publish
(`pro-deseq2.tsv`): of the 1,964 rows that can be placed by coordinates, **76 land on the
right gene and 1,888 on the wrong one** (usually a neighbour a few to ~15 genes away).
Examples: the authors' lexA `MIT0604_01574` sits at EW14_1561 (lexA) but was loaded onto
EW14_1574 (thiS); ribosomal L16 went onto a helicase; an *hli* went onto tyrosyl-tRNA
synthetase. That is why the test run found "no lexA row". It probably also explains why the
marker check removed both MIT0604 DNA-damage datasets: the marker genes' values came from
other genes.

**Proposed fix (KG).** Rebuild the bridge by genome position (authors' start/end → the KG
gene at the same coordinates or sharing the stop codon), not by id; re-run step 3/4 for
MIT0604; CHANGELOG `### Data` correction ("rows previously on neighbouring genes"). Then
check that the expected mitomycin C markers (lexA, recA, the integrase) come up. Also
check the other paperconfigs whose author-id bridge was derived from an id pattern rather
than sequence or position.

**Decision.**

**Notes.** Until fixed, analyses should not use the three MIT0604 Hackl 2023 experiments.
- Explorer feedback (2026-12-09): if the fix misses alpha.10, put a `data_caveats` value on
  the three experiments (e.g. `gene_mapping_unreliable`, a new `ControlledVocabulary`
  value). `list_experiments` and `de_table_qc` already show `data_caveats`, so an analysis
  would see the warning with no explorer change. After the fix: an explorer absorb (MIT0604
  goldens and examples) and a CHANGELOG note. The "check the other paperconfigs" sweep is
  worth doing before alpha.10. One drifted bridge gave 96% wrong rows and showed up only
  because one marker gene was missing.
- Template / analysis feedback (2026-12-09): **this reaches the test run's result; see A1.**
  In the current build no MIT0604 data enters any result of `2026-12-04-hli_non_med4`:
  all 32 MIT0604 *hli* rows come from the two DNA-damage datasets, and the marker check
  removed both. But the paper's stated reason ("markers did not respond as expected", with
  *recA* −1.34, *recN* −0.64, *umuC* −2.66) used values that belonged to neighbouring genes.
  The check worked as a safety net, for the wrong stated reason. With the corrected
  markers below (all rising under mitomycin C), the datasets would probably pass, DNA
  damage becomes a sixth kind of stress, and the planned count (3 of 5 kinds) and the
  stress vs not-stress test change.
- KG feedback (2026-12-09): **fixed in the source data, on KG branch
  `fix/hackl-mit0604-position-bridge`; the graph still needs a rebuild.** The bridge now
  goes by genome position (same start and end, else the same stop codon), plus one
  hand-checked override for prfB, which has a programmed frameshift. Result: 2,015 of 2,047
  rows resolve (was 2,003); 1,892 rows moved to the correct gene; no gene has two rows. The
  32 unresolved rows are genes our annotation does not call, 31 of them hypothetical.
  Markers under mitomycin C: recA +2.4, umuC +3.7, umuD +2.9, recN +1.0, lexA +0.8 log2;
  the top genes are prophage-like integrases and their neighbours, as the paper reports.
  So no `data_caveats` value is needed if this ships in alpha.10. The sweep of other
  id-pattern bridges is a KG backlog item.
- KG feedback (2026-12-09): **sweep done; Hackl was the only bad bridge.** For each of about
  150 resolved paper tables, the paper's own product text was compared with the KG product
  of the gene each row landed on (share of rows with a word in common). Correct bridges
  score 0.7–1.0 (Hackl after the fix: 0.79); the five tables below 0.7 were checked row by
  row and are synonyms (idiA = Fe³⁺ ABC periplasmic protein, cysD = sat, CsoS3 = carboxysomal
  carbonic anhydrase) or a locus-tag column with no product. Tables with no product column
  resolve through NCBI's own aliases (RefSeq `RS` tags, old locus tags) or diamond-built
  bridges that pass on their sister tables; Anjur 2026's JGI bridge scores 0.87 against its
  annotated genome.
- KG feedback (2026-12-09): **rebuilt and verified on the dev KG** (branch
  `fix/hackl-mit0604-position-bridge`, 7687; not yet merged to main). Edge snapshot: only
  Hackl 2023 changed, +36 edges (12 more genes × 3 experiments); every other paper unchanged.
  `pytest -m kg`: 1,466 passed. Live, mitomycin C vs control: umuC +3.75, umuD +2.93, recA
  +2.43, recN +1.02, lexA +0.78 (all significant_up), psbA −2.25. The explorer can absorb
  its MIT0604 goldens against this build or wait for alpha.10.

## L3 — Apostrophes in Publication text

**Problem.** The KG stores `'` as `^` (BioCypher's CSV quoting cannot hold a single
quote), so titles reach analyses as "the ocean^s most abundant". A bare `^` cannot be
reversed safely, because a real `^` looks the same.

**Proposed fix.** KG and explorer agree on a token that never occurs in source text, the
KG uses it for `'` on Publication title / abstract / description and publishes it on
`Schema_info`, and the MCP decodes it. Check that full-text search for "ocean's" still
matches. Tracked in the KG `plans/backlog.md` (Explorer / MCP coordination).

**Decision.** In scope for this release (KG + explorer).

**Notes.**
- Explorer feedback (2026-12-09): **scope it to every string property, not Publication
  only.** In the current KG, `^` appears on 8,841 Gene nodes and 821 OrthologGroups (gene
  products such as "5^-nucleotidase", "3^-5^ exonuclease"), and these show up in
  analyses more often than titles do. A Publication-only token leaves two encodings side by
  side, and the explorer would need a per-field rule. One rule for every property is
  simpler: decode everywhere.
- Consider storing U+2019 (’) instead of a private token. CSV quoting only has trouble
  with the ASCII `'`, so ’ needs no decoding and reads correctly as it is (including in
  `run_cypher` output, which the explorer cannot decode field by field). The cost is that
  a real ’ and a converted `'` look the same, which does not matter for reading. Check
  with the KG's fulltext analyzer: Lucene's standard tokenizer treats ’ inside a word like
  `'`, but "ocean's" and "ocean’s" are still different tokens, so the explorer would map
  `'` → ’ in `search_text` before querying. Either way the explorer side is small: decode
  (or nothing) in the API layer, so the Python API and MCP agree; rewrite `'` in
  `search_text`; update the `^` paragraph in `docs://guide/conventions`.
- If a private token is kept: publish it on `Schema_info` as planned, and the explorer reads
  it from there, not a hard-coded constant.
- Template / analysis feedback (2026-12-09): prefer U+2019 (’) over a private token. Analyses
  read titles and products through `run_cypher` and CSV exports as well as the API, and ’
  reads correctly everywhere with no decoding (the test run's `references.md` carried
  "ocean^s" from `build_references.py`).
- KG feedback (2026-12-09): **agreed: U+2019 (’), on every string property.** No token
  goes on `Schema_info`, and nothing needs decoding. Scope on the KG side: the shared
  sanitizer (`curie_utils`), about 25 per-adapter copies, and step 1
  (`build_protein_annotations`), which already writes `^` into the committed
  gene-annotation caches (MED4's merged file alone has 104, mostly primes: "5^-phosphate",
  "3^-5^ exonuclease"). So steps 1–4 and 8 rerun for every strain, then a rebuild. ’ is a
  quotation mark, not a true prime (′), so "5’-phosphate" is typographically loose, but it
  reads correctly and matches how sources that avoid ASCII quotes write it. A CHANGELOG
  `### Breaking` entry will cover it, since any stored value or golden containing `^`
  changes. Before switching, the KG will check whether any source carries a genuine `^`
  (superscripts such as "Fe^3+"); those would stay `^`, which is now unambiguous.
- KG feedback (2026-12-09): **done on the dev KG** (build 852b03d8, 7687; branch
  `feat/control-light-phase` stacked on `fix/apostrophe-u2019`, not merged). U+2019 on every
  string property: 2,516 gene products and 2 publication titles carry ’, exactly the set that
  carried `^`. The `^` left are real carets ("5x10^6 cells/ml", cleavage sites "CC^NGG").
  Note: `docker exec ... cypher-shell` prints ’ as `?` (container terminal encoding); the
  stored value is U+2019 through the drivers. Explorer side (`search_text` mapping, `^` docs,
  goldens) is open.

## A1 — Rerun the test run's analysis after L2

**Problem.** `2026-12-04-hli_non_med4` was approved on a KG build with the MIT0604
mapping fault (L2). Its result ("broad, not shown specific to stress": 3 of 5 kinds;
4 of 7 stress vs 1 of 6 not-stress, p = 0.18) holds for that build only. With the
corrected rows the MIT0604 DNA-damage datasets would probably pass the marker check and
add a sixth kind of stress.

**Proposed fix (template / analysis).** Now: a caveat sentence in the paper (MIT0604
DNA-damage data were removed on mis-mapped marker values; result to be rerun after the KG
fix). After KG alpha.10: rerun the methods marker check and the analysis scripts on the
released triple, with the method unchanged; report the new count and test beside the
approved ones as a correction, with a delta critic pass. This doubles as R1's "one
analysis on the triple". Also re-source "37 of 38 *hli* cycle daily" to the KG (S1).

**Decision.**

**Notes.**
- KG feedback (2026-12-09): confirms the marker values the paper cites were from other genes.
  Under mitomycin C, the corrected rows read recA +2.4 (paper cited −1.34), recN +1.0
  (−0.64), umuC +3.7 (−2.66), lexA +0.8 (absent before). The UV contrast also rises (lexA
  +2.3). The third Hackl experiment (mitomycin C vs UV) was mis-mapped the same way, in case
  any analysis used it. Rerun against alpha.10, not the current dev build: it is being
  rebuilt with the fix now, but the L3 change will move it again.
- Template / analysis (2026-12-09): **"now" part done** (main, c13a09c, c537f98). The paper's Results, Supplementary Text and Caveats say the MIT0604 experiments were removed on values attached to the wrong genes and that the analysis will be rerun; the wrong-gene marker values were dropped from the text. "37 of 38" is replaced by the KG's count (evaluation script 11): 33 of our 43 NATL2A *hli* genes rhythmic in the cocultured light–dark controls, 10 in extended darkness. Overview, decisions log (A20), notebook and gaps file updated. The rerun waits for KG alpha.10.

## T1 — Not tested in the run

Windows (R3); a fresh clone following only the README; a researcher new to
Spock; the `recipes/` skill (still empty). Exploratory mode was covered by the
hli light stress analysis.

**Decision.**
- Template (2026-12-09): skills regression evals on the template branch: **32 of 32 checks** (5 dry-run cases; was 30 of 30 before the two new checks). The exploratory-case agent peeked at its answer key, so that case's 5 of 5 counts for less. Gaps the runs reported, not yet acted on: the Supplementary Discussion comparison doesn't say what to write when the KG lacks the source's magnitudes ("magnitude not in KG"); no rule for mapping a paper's "strongly" onto KG thresholds; whether a deferred (untested) emerged finding still gets the emerged-finding check; whether a proposal Concern can be deferred without the researcher; when an "overview" becomes a catalogue (mode choice).

## C1 — Database and tool citations

**Problem.** `references.md` cites only the experiment papers. The test run used
Cyanorak groups, eggNOG and KEGG and cites none of them, with no versions.
Explorer 0.1.0-alpha.7 (main) adds `data_sources` to `kg_release_info`: 17
sources with id, name, version, url and DOIs. The 9 ids that appear in genes'
`contributing_sources` are all among them.

**Template (2026-12-09): done** (branch `template/db-citations`).
`build_references.py --source <id>` adds a "Databases and annotation tools" list
to `references.md` (and `data_sources.csv`); `versions.py` records each source's
version in `versions.json`; `research-notebook.md` (Citations) tells the Methods
to cite each source with its version. It reads only `kg_release_info`, no
`run_cypher`. Run live on KG alpha.10, it gives lines such as
"Cyanorak, 2.1: https://doi.org/10.1093/nar/gkaa958": DOIs only, because the
reference text isn't returned.

**Explorer asks, before the alpha.7 cut:**
- **E1 (needed): return `citations`.** The KG's `DataSource` node already holds
  the full reference text, one per DOI in the same order ("Garczarek L et al.
  2021. Cyanorak v2.1: … Nucleic Acids Research 49:D667-D676."). `data_sources`
  drops it, so a paper gets bare DOIs. Add `citations: list[str]` beside `dois`
  (same order, same length). The template already reads it and falls back to
  DOIs when it is absent.
- **E2: KEGG version.** `data_sources` gives KEGG `version: null`, but the same
  `kg_release_info` carries `kg.kegg_release` ("pathway 2026-11-18, … ko
  2026-11-18"). Fill the KEGG entry from it, or have the KG set it (KG ask V1
  covers the other six null versions).
- **E3: from an ontology to its source.** The ontology names an analysis uses
  (`go_bp`, `ec`, `kegg`, `cog_category`, `cyanorak_role`, `tigr_role`, `pfam`,
  `brite`, `tcdb`) are not source ids (`expasy_enzyme`, `tcdb_diamond`, …), and
  the gene-to-term edges come from other sources again (KEGG KOs on genes via
  eggNOG). A table in `docs://guide/conventions` or the enrichment doc, ontology
  → the source of the terms + the sources that annotate genes, would let an
  analysis pick the right ids. Docs only; no code change needed for the cut.

- Explorer feedback (2026-12-09): all three done on explorer main, before the alpha.7 cut.
  - **E1:** each `data_sources` entry has `citations: list[str]`, one per DOI in the
    same order. On KG alpha.10 all 17 sources have exactly as many citations as DOIs (a
    live test checks it). The list is `[]` when the KG records none, so the template's
    DOI fallback still applies.
  - **E2:** KEGG's `version` is now `kg.kegg_release` ("pathway 2026-11-18, …") when the
    KG stamps no version; a version the KG sets later wins. The other six nulls stay
    with KG ask V1.
  - **E3:** a table "Which sources to cite for an ontology" in
    `docs://analysis/annotation_evidence`. For each ontology it gives the source of the
    terms (`ec` → `expasy_enzyme`, `tcdb` → `tcdb_diamond`, `kegg` / `brite` /
    `kegg_module` → `kegg`, …) and the sources on its gene edges (KEGG KOs → `eggnog`).
    The `kg_release_info` doc points there. To cite only what a result used, read the
    edge `sources` (verbose) or `by_sources`.
