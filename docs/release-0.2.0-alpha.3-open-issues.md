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
| R1 | No released, pinned version triple | explorer, KG, template | yes | open |
| R2 | The paper needs heavy researcher steering; the skill prescribes a report-style Discussion | template | yes | open |
| R3 | Windows not exercised in the test run | template | yes | open |
| S1 | Controls' light schedule not in the KG or checked in the Plan | KG, template | no | open |
| S2 | Explorer behaviour that can change a result, or costs time | explorer | no | open |
| S3 | The evaluation milestone turns into paper-writing | template | no | open |
| S4 | Rewrites lose or stale numbers | template | no | open |
| S5 | kg-coder makes changes it was not asked to make | template | no | open |
| S6 | How genes absent from significant-only tables are read | template | no | open |
| L1 | KG content gaps | KG | no | open |
| T1 | Not tested in the run | template | — | open |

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

**Notes.**

## S3 — Evaluation turns into paper-writing

**Problem.** The evaluation milestone took 20 commits and three critic passes,
most of it paper rewriting. Last time the analysis milestone grew the same way
(hli light stress, item 6).

**Proposed fix.** Either a separate write-up step after the evaluation is
approved, or paper rewrites after the evaluation critic get a short delta pass
of their own instead of holding the evaluation open.

**Decision.**

**Notes.**

## S4 — Rewrites lose or stale numbers

**Problem.** The urea dependence was dropped in a Discussion rewrite; stale
with-darkness numbers survived in tables; two "Table 1"s appeared. The critic
caught all of them, but late.

**Proposed fix.** A numbers check in `build_paper.py`: each number in
`paper.md` is traced to the data file it comes from, and the build flags
numbers no file supports.

**Decision.**

**Notes.**

## S5 — kg-coder makes unrequested changes

**Problem.** kg-coder renamed the MIT9313 phosphate condition without being
asked (reverted); earlier it patched a script through a shell heredoc.

**Proposed fix.** `kg-coder.md`: never rename a label without an instruction;
the run-manifest lists every label or text change.

**Decision.**

**Notes.**

## S6 — Genes absent from significant-only tables

**Problem.** The plan read genes absent from a significant-only table as
"measured, not changed"; the explorer's `response_matrix` reads them as "not
known", and 3 control-gene results differed. The explorer is consistent and
its reading is the safer one: the analysis showed the MIT9313 array's gene list
cannot be built from the KG. Nothing flagged the difference while the plan was
set.

**Proposed fix.** Skill, Plan step 4: when a table is significant-only, state
how absent genes are read and check it against `response_matrix`; default to
"not known" unless the platform's gene list is known.

**Decision.**

**Notes.**

## L1 — KG content gaps (later)

No per-platform gene universe for microarrays; *hli* genes without eggNOG
groups; misspelt products ("high ligh-induced"); apostrophes stored as `^`;
three *Synechococcus* strains outside Cyanorak; missing DE tables (MIT9301
thermal; MIT0604 lexA). Details in the test run's `gaps_and_friction.md`.

**Decision.**

## T1 — Not tested in the run

Windows (R3); a fresh clone following only the README; a researcher new to
Spock; the `recipes/` skill (still empty). Exploratory mode was covered by the
hli light stress analysis.

**Decision.**
