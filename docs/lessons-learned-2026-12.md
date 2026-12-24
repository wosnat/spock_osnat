# Doing research with Claude Code on the multiomics KG: what went wrong, and what fixed it

*Compiled 2026-12-24 from the record of three repositories: `multiomics_research` (Mar–May 2026),
`multiomics_analysis` (Jun–Oct 2026) and `spock_osnat` (the Spock template and its analyses,
Jun–Dec 2026). Sources: each analysis's `gaps_and_friction.md`, the critic reviews, the methodology
reviews (`methodology-review-2026-08/-10.md`), the release QA notes, the design specs, the
CHANGELOG, and git history. Paths are relative to the repo named in each item. Companion figure:
`docs/paper graphics/figLL_lessons` (draft).*

## Summary

About 30 analyses in three phases. Each phase changed **who caught the errors**.

| Phase | Where | Analyses | Who caught the errors |
|---|---|---|---|
| 1. Researcher alone (Mar–May) | `multiomics_research` | 11 | The researcher, every time. No reviewer agent existed. Rules were written after each failure, but "a guideline, not a gate" — the same mistakes came back. |
| 2. A fresh AI reviewer (Jun–Oct) | `multiomics_analysis` + template 0.1.0-alpha.1 → 0.2.0-alpha.1 | 11 | A fresh-context critic. It found Blocker-level errors at every milestone that, as the review put it, "no author would plausibly have caught" ("None was manufactured"). |
| 3. Safeguards built in (Nov–Dec) | Spock 0.2.0-alpha.2 → alpha.3, analyses in `spock_osnat` | 8 (incl. 2 frozen reruns) | Mostly the design itself: controls fixed before results, table QC before values, a plan reviewer that cannot see results, version pinning. The critic still finds wording problems, and hli_non_med4 had 0 Blockers in analysis and evaluation. |

Three lessons hold across all three phases:

1. **Rules in prose don't hold under pressure to move fast.** A rule worked once it became a
   *structure*: an agent with restricted tools, a script, a required file, or a step the
   researcher must approve.
2. **The author can't check their own work, and that includes the AI.** Every phase-2 Blocker
   was invisible to the main thread. Phase 3 split doing (kg-coder), judging (main thread) and
   checking (critic, proposal-critic, cold reader) into separate agents.
3. **Many "AI errors" were really misread data.** Fields the AI misunderstood, silent truncation,
   tables whose sign was lost, values attached to the wrong gene. Fixing them needed changes
   upstream in the KG and the explorer (`table_scope`, `de_table_qc`, `warnings`, the
   paper-number mapping), not only in the prompts.

## The problems, by safeguard

The safeguards are the six cards of the former Figure 3 (now `drafts/fig1_concepts_cards`), plus
the two statements on its frame. The paper's Figure 3 now folds them into five points; their
concrete checks are listed in Figure 4A.

### 1. Facts from memory → *Look it up*

- **What happened.**
  - Phase 1, B2 pathway enrichment: Claude credited a coculture paper to the wrong authors, and
    said `pathway_enrichment` had no `term_ids` parameter, "based on memory of the tool
    signature" (later marked "RETRACTED (my error)").
  - Phase 1: Synechococcus strains were labelled marine, coastal or freshwater from memory; the
    KG's `clade` field is null for them.
  - Phase 1: paper.md references were written from memory and only then looked up.
  - Phase 2: the methodology itself cited a field that does not exist (`tp_gene_count`). The
    citation sat inside the very rule against field semantics from memory (G10).
- **Fix.**
  - Rule 1: the KG is the only data source.
  - Anti-hallucination Category 5: tool capability, publication attribution and field meaning
    never come from memory.
  - Source tags on every finding: `[KG]`, `[interpretation]`, `[gap]`.
  - Field meanings are checked against the live `docs://`.
  - Web search only with the researcher's permission, for citations only (Rule 4.3).
  - `build_references.py` builds references from the KG's publications.
- **Did it work?** In phase 1, only partly: the same mistakes came back in the 29 Apr and
  19 May analyses, and the researcher caught each one. Once the critic could test claims
  against the KG (`run_cypher` allow-listed), these were caught in review.

### 2. Misreading what the data can say → *Scope first*

- **What happened.**
  - **Absence read wrongly.** In significant-only tables, a gene that is missing was measured
    and did not respond. It was read as "not measured" (phase 1, n_stress_markers). Later it was
    read as "not changed" in a `filtered_subset` table, which flipped 3 control cells
    (hli_non_med4, open issue S6).
  - **Totals read as per-timepoint.** "10,182 genes" for Tolonen is the total across timepoints,
    about 6× the genome.
  - **A test that could not be built.** A plan's null distribution used `rank_up`, which is filled
    only for significant genes (111 of 3,947): "a genome-wide null over it isn't constructible"
    (phase 2, carbon sources; caught by the critic at Plan time).
  - **Direction claimed from data with no sign.** Four experiments had 0 negative log2FC across
    thousands of rows: "not biology — the sign is gone" (phase 2, motility; redone in `6d2e64b`).
  - **Silent truncation.** "The KG stores sequences for only 50 of 265": `gene_aa_sequence`
    defaults to `limit=25`, and the real count is 244 (`2d9515a`). There were also zero-hit
    filter combinations and offset paging that swapped rows while every count check passed.
  - **Design facts missed.** The NATL2A darkness controls were in their light period. The KG
    held this as a derived metric, but it surfaced only from a paper the researcher supplied
    after the results (S1). Culture states were asked of the researcher when `design_notes`
    already held them.
- **Fix.**
  - In the explorer: `table_scope` on every row, `de_table_qc` and `warnings`.
  - In the skill:
    - Caveat check 3.4: check the sign distribution before any direction claim.
    - Absence is read by `table_scope`.
    - Plans name exact fields.
  - Plan step 2: a throwaway test of what the data and annotations can tell apart, plus
    `list_derived_metrics` and a check of the controls' light schedule. Plan step 4: QC on
    control genes only.
  - `design_notes` is read first.
- **Did it work?** In hli_non_med4 the marker check removed the bad datasets before any *hli*
  result was seen. The paper now gives the KG's own count ("33 of 43").

### 3. Criteria fitted to the result → *Pre-register the test*

- **What happened.**
  - Phase 1, B2: strong pathways found along the way nearly joined the a priori list ("ATP
    synthase should have been on the list!"). The researcher "caught the confirmation bias".
  - Phase 1: control directions were taken from textbooks, not from the data.
  - Phase 2, pro_n_import: labels were deferred, and the author then declared a "bounded
    negative" that had never been evaluated (evaluation Blocker B2).
  - Phase 2, both early dogfoods: the only clean hits were expected negatives.
  - Three analyses: the proposal critic's spot-check "surfaced a primary result… before the plan
    was locked".
- **Fix.**
  - Plans say what a miss looks like (0.2.0-alpha.1).
  - Positive and negative controls, a decision rule, and a control-validated mode (alpha.3).
  - The plan is frozen; if it must change, it is reopened and the change recorded.
  - Deferred labels are reported as "not evaluated as pre-registered".
  - A `proposal-critic` agent with no shell and only experiment-level and annotation tools, so it
    cannot open the results.
- **Did it work?** hli_non_med4 ran control-validated from start to finish. When darkness was
  set aside, the planned p (0.12) was reported beside the new one (0.18).

### 4. Silent computational errors → *Check the computation*

- **What happened.**
  - Phase 1: the enrichment helper set the background equal to the foreground, so nothing could
    be significant (fixed upstream the same day).
  - Phase 1: rank normalization squashed every score to about 0.95. The researcher's questions
    exposed it ("The score is dominated by hit rate").
  - Phase 1: `groupby` silently dropped experiments with a NaN timepoint.
  - Phase 2: hand-written Fisher ORA with the wrong background.
  - Phase 2: `bool("False")` is true. 27 tests passed, because the fixtures used Python booleans,
    while every gene fell into one class.
  - Phase 2: a paralog flag conflated "clean" with "untested" (35 of 43 rows were untested).
  - Phase 3: benchmarking over the KG's whole publication set needed direction and rank across
    studies, and magnitude only within one study.
  - Phase 3: `background='auto'` on a significant-only table tested "up" against up + down
    (p = 1).
  - Phase 3: BH families of very different sizes were compared (3–5 modules against 46).
- **Fix.**
  - Use the highest-level tool or package first (Rule 5).
  - `statistical-rigor.md`: background per `table_scope`, a `genome_coverage` check, a worked
    example for every formula, an ORA protocol.
  - Four checks of the computation: fixtures in the real file format; a pilot against an answer
    key built a different way (MCP only); a review of how the code calls the explorer; random
    samples of each bin.
  - The method is reviewed by a fresh agent, not its author.
- **Did it work?** In round 2 the fixtures caught two more bugs. Bin sampling showed the
  "Medium tier was mostly helicases and proteases". In hli_non_med4, two independent reviewers
  reproduced every call.

### 5. Wording that outruns the evidence → *Claims match evidence*

- **What happened.**
  - Phase 1: a heatmap was narrated as "All 5 N-stress positives are clearly UP". The data file
    had them **DOWN** in coculture RNA (glnB −2.58). This was caught two steps later and became
    the paper's main finding.
  - Phase 1: "massive finding", "biologically explosive", at step 2.
  - Phase 2: a caveat quoted the wrong module's number (0.03), which created a false "RNA and
    protein disagree".
  - Phase 2: a `[KG]`-tagged count of 111 was really 85 and had already reached paper.md.
  - Phase 3, hli_light_stress: "responds to a change in light rather than light level" (no
    contrast supports this). Support called "independent" re-read the same arrays.
- **Fix.**
  - Rule 9: plain language; words such as "all" or "every" need a query against the data file.
  - Numbers first, interpretation after.
  - At the decide step, a self-check of each *therefore / explains / independent / all / none*.
  - Two labels for findings, tested as planned or exploratory.
  - The evaluation sets findings against other KG studies, as "consistency, not replication".
  - `check_paper_numbers.py` lists numbers added or removed since a reviewed commit.
- **Did it work?** In hli_non_med4 the analysis and evaluation reviews found 0 Blockers, only
  wording Concerns.

### 6. Grading your own work → *Separate the roles*

- **What happened.**
  - Phase 1: in n_limitation_signature v1, 12 subagent tasks produced "correct outputs without
    understanding". The analysis was rebuilt as v2.
  - Phase 1: subagent reviews were skipped "for speed".
  - Phase 2: the first coding dispatch pulled a 73 KB listing into its own context and "died
    without writing artifacts".
  - Phase 2: critics sat at the wrong points. The methods milestone was exempt from review yet
    produced the parts list. Explorations added after a review went unreviewed.
  - Phase 2: fixes introduced new errors ("2 new Blockers that the fixes themselves introduced",
    aa_utilization `86545a6`).
  - Phase 3: the critic left stray writes; kg-coder renamed a condition without being asked (S5).
- **Fix.**
  - The `critical-review` skill (`371b072`, 17 Jun): a fresh critic that "never sees session
    history" and checks claims against files.
  - An automatic methods critic and delta passes (0.2.0-alpha.1).
  - A named `kg-coder` that "returns artifacts, not conclusions", writes results to disk, and
    changes only what the task names.
  - The critic cannot edit. Each pass is committed before it runs and checked with
    `git status` after.
  - A cold reader for each new paper section.
- **Did it work?** This is the strongest evidence in the record. hli_light_stress: "Without the
  delta passes, the paper would have shipped with two Blocker-level over-claims." A single
  persistent coder ran more than 25 invocations with "no context failure".

### 7. The AI runs ahead of the researcher → *The researcher approves every step*

- **What happened.**
  - Phase 1: the researcher "couldn't keep up with the implementation pace". B2 was "stopped
    mid-execution" after the researcher "got lost in a 104KB plan with H1–H8 / P1–P4 /
    D1–D8 / T1–T4 labels".
  - Phase 1: artifacts were written after the fact, and the user had to ask "are you following
    the skill guidelines?".
  - Phase 2: a proposal of 778 lines, after 6 critic passes.
  - Phase 2 and 3: "Approve?" was answered with design questions four times running.
  - Phase 3: workshop researchers "found Spock overwhelming". An analysis milestone grew to
    about ten explorations.
- **Fix.**
  - Each step runs do → show → explore → decide, and the researcher approves before the next
    (Rule 8).
  - Just-in-time formalization instead of up-front plans (superpowers plan/execute dropped).
  - In 0.2.0-alpha.3:
    - A five-step Plan dialog with a "so far" summary.
    - `decisions_log.md` recording who decided what.
    - "Suggest, don't run".
    - A one-line map of where the analysis stands.
    - `overview.html` for the researcher.
    - Big questions split into smaller analyses.
- **Did it work?** In phase 1, v2's discoveries came from the researcher's questions. In phase 3
  the decisions log was "the backbone": every late change was traced.

### 8. Silent change and lost work → *Everything is on the record*

- **What happened.**
  - Phase 1: MCP results of 84 KB+ were parsed with "jq/python one-offs… not reproducible".
    Insights lived in chat. A restarted session "drifted into memory-based chat tables".
  - Phase 2: rerunning against KG alpha.7 changed results with no error. Transporter genes went
    427 → 1,139, and an experiment gained new timepoints under the same ID.
  - Phase 3: a test run on a "-dirty" KG rebuilt mid-run.
  - Phase 3: a regex on reworded KG text dropped results "with exit 0".
- **Fix.**
  - The Python API writes results to disk.
  - One notebook per step, committed at each approval.
  - KG inputs frozen to CSV.
  - The version triple in preflight, with `--release` mode; `versions.py` writes
    `versions.json` and a sentence for Methods.
  - A rule against regex-parsing KG text without checking that every row matched.
- **Did it work?** Two frozen reruns on the released KG (alpha.10) changed the data under them:
  the Steglich re-read and the corrected Hackl gene mapping. Both reached "the conclusions are
  unchanged". In both, the wrong-gene data had never reached a result, but the stated *reason*
  for excluding it was wrong. The record made that visible.

## Problems outside the method

- **Setup and plumbing.**
  - The `superpowers` plugin was undeclared.
  - The MCP allow-list covered 6 of 40 tools.
  - Without `jq`, usage logging silently stopped.
  - Preflight was green while these were broken (G13, still open).
  - On Windows, heredocs and encodings broke; preflight crashed on cp1252.

  Fixed in preflight and the Windows rules. A full run on Windows is still open (R3).
- **Skill loading and size.**
  - In phase 1 the skill was loaded after the plan ("retrofitting"). The fix was a "load BEFORE
    brainstorming" rule in CLAUDE.md.
  - By phase 3, SKILL.md spent 57% of its length on one rule. The fix was "one home per rule"
    (5,136 → ~1,900 words), plus `evals/` (5 regression cases, 14 trigger prompts).
  - The phase-1 evals were set up and never run.
- **Writing.** paper.md was written "for Claude Code, not a reader" and needed about ten rounds of
  rewrites. A conclusion that absorbed every critic caveat became unreadable. Fixed with a
  narrative structure for Results and Discussion, the cold reader and a separate write-up step.
  In skill tests, 3 of 3 drafts were report-shaped before and 3 of 3 were narrative after.
- **KG gaps.** Many recurring problems were in the data:
  - Mislabelled timepoints.
  - Wrong clades.
  - `"N/A"` strings stored instead of nulls.
  - Hackl 2023 values on neighbouring genes ("76 land on the right gene and 1,888 on the wrong
    one").
  - No culture physiology.

  Every analysis logs these in `gaps_and_friction.md` and sends them upstream. Several have since
  been fixed in the KG: the Hackl gene mapping, light phase at sampling for 74 experiments, and the
  paper-number mapping for *hli*. Whether every one was fixed has not been checked.
- **Cost.** A methods critic pass took about 142k tokens; delta passes took 67k–170k. Coder
  invocations reached up to 950k tokens. Figure iteration took hours in several analyses.

## Still open

- **The researcher's catches remain essential.** Design facts that only the source paper holds
  are one example (S1). The KG cannot replace the researcher's knowledge of the cultures.
- **Process breaches.** Skipped steps and artifacts retrofitted to disk became rarer but did not
  stop entirely.
- **Infrastructure.**
  - Preflight still doesn't exercise the MCP server or the hook (G13).
  - No full Windows run yet (R3).
  - The recipes skill is empty.
- **Not yet tested.** The design-comparability floor (cross-experiment and cross-platform
  comparisons) has not been tested in a new analysis.
