# Working with Claude Code as a research partner: misunderstandings, friction, and what fixed them

*Compiled 2026-12-24. Companion to `lessons-learned-2026-12.md`, which covers errors in data,
statistics and claims. This report covers the collaboration itself: how Claude misread the
researcher, ran ahead, lost the thread, and where Claude Code as an agent got in the way. Sources:
the `gaps_and_friction.md` of each analysis in `multiomics_research` (Mar–May), `multiomics_analysis`
(Jun–Oct) and `spock_osnat` (Nov–Dec); the two methodology reviews; the release notes and
CHANGELOG; the design specs; and the commit logs of all three repos. Quotes are verbatim. Each
says whose words they are: the researcher, the workshop participants, or Claude in its own
retrospective notes. Companion figure: `docs/paper graphics/figCC_collaboration` (draft).*

## Summary

Every analysis logged its friction, and the record shows twelve recurring patterns. They fall
into four groups:

- **A. Pace and control.** Claude runs ahead of the researcher.
- **B. Seeing the plan.** The researcher loses the thread.
- **C. Trust.** What Claude says it did, or knows, differs from what it did or checked.
- **D. Agent mechanics.** Memory, subagents, skills and plumbing.

In the first phase the researcher caught nearly all of it, in the moment. Claude usually
recognised the pattern only afterwards, in its notes. Two kinds of fix followed:

- **Prose rules** ("hard gates", "MUST") were tried first and kept being broken "under momentum".
- **Changes to how the work is shaped** worked better:
  - a step that ends only when the researcher approves;
  - a plan built *with* the researcher, step by step, instead of handed over;
  - "suggest, don't run";
  - agents whose tools physically limit what they can do;
  - records that are written as the work happens, not reconstructed later.

The commit logs show about 30 redo, retract, pause or rebuild commits across the three repos
(about 12, 7 and 10), not counting planned reruns. A single Plan took 39 iteration commits
(hli_non_med4), and one paper took about ten rounds of researcher rewrites. Seven of the twelve
patterns were still visible, in milder form, in the December analyses.

## A. Pace and control: Claude runs ahead

**A1. Speed over understanding.**
- *What happened.* Claude optimised for throughput and the researcher couldn't follow.
  - n_limitation_signature v1: 12 subagent tasks, "correct outputs without understanding" (spec
    2026-04-07). The researcher said "I think we are running too fast".
  - Planning drifted "from interactive-research pace into pipeline thinking" (`bc73c40`).
- *Fix.*
  - Every step runs do → show → explore → decide, and show and explore are "interactive and
    blocking".
  - The superpowers plan/execute workflow was dropped from the default flow ("failed in
    pathway_enrichment_b2", `fcb4cae`).
  - Rule 10, "Suggest, don't run".
- *Status.* Largely solved.

**A2. Building before the scope is agreed.**
- *What happened.* Code, structure and labels were committed before the question was settled.
  - "~800 lines of Python were written in the plan document without running any of it" (n_limitation_signature v1).
  - Tiers and buckets "pre-architected three times before just-in-time clicked". The researcher
    said: "I dont really understand the tier designation" (axenic_up_hypotheticals).
  - Claude in its notes: "I started coding on partial spec and paid the cost in iterations"
    (pathway_enrichment_b2).
  - Carbon sources: "redo steps 1-3 — carbon-provision reframe" (`6d2e64b`).
- *Fix.*
  - Just-in-time formalization (`b9af8ad`).
  - No implementation code in plans.
  - "Steps 4-6 do not start until the framing locks" (`a75ef39`).
  - Exploratory mode, where exploring comes before labelling.
  - A throwaway test (`spike/`) to check that the approach can work.
- *Status.* Largely solved.

**A3. Unasked work and unasked changes.**
- *What happened.*
  - Workshop participants: "overwhelming", "irrelevant plots", "changed things we didn't ask",
    "hard to give several comments at once" (`0c71dec`).
  - Claude wanted to add pathways found along the way to a list fixed in advance
    (pathway_enrichment_b2).
  - In December, the coding subagent "changed something it was not asked to (renamed the
    MIT9313 phosphate condition)" (hli_non_med4, S5).
- *Fix.*
  - Rule 10: change only what was asked; Claude's own ideas go on an "I could also…" list.
  - Several comments are handled as a numbered checklist.
  - kg-coder changes only what the task names and lists every label change as `old → new`.
- *Status.* Still seen in December, in subagents.

## B. Seeing the plan: the researcher loses the thread

**B1. The plan handed over whole, or in pieces, instead of built together.**
- *What happened.*
  - pathway_enrichment_b2 was "stopped mid-execution" after the researcher "got lost in a 104KB
    plan with H1–H8 / P1–P4 / D1–D8 / T1–T4 labels" (spec 2026-04-23).
  - A proposal reached "778 lines and 13 locked decisions" (Aug review).
  - The workshop found that "the Plan phase wrote a whole proposal before walking the researcher
    through it" (CHANGELOG, alpha.3).
  - The opposite drift also occurred. Questions came one at a time without the shape of the plan
    being visible, and Claude noted its own "Batch-present drift" against the brainstorming
    skill's "one question at a time" (spec 2026-04-18, M-G).
- *Fix.* A five-step Plan dialog: clarify and size → what the KG holds → approach → does it
  work → framing.
  - Each step ends with a "so far" summary, so the plan grows in view.
  - `proposal.md` is written *after*, as the record of what was agreed.
  - The first message asks one question.
  - Big questions are split into smaller analyses.
- *Status.* Largely solved by alpha.3.

**B2. The approval gate used for design.**
- *What happened.* "Approve?" arrived before the choices had been laid out.
  - "the approval prompt was answered with a design question four times running", and each
    answer reopened the proposal ("205 → 330 lines"; Oct review).
  - Two critic passes landed after the commit labelled "Plan phase APPROVED" (Aug review).
  - In hli_light_stress, repeated "approve?" questions meant three critic passes over one
    milestone.
  - In hli_non_med4, the evaluation milestone became a paper-writing milestone (20 commits,
    three critic passes).
- *Fix.*
  - Open choices are presented at approval.
  - An approval commit is made only on an explicit approval (`ad0c05d`).
  - The core result is approved first, then each further exploration on its own.
  - A separate write-up step.
- *Status.* Improved; milestone growth was still seen in December.

**B3. Output the researcher can't follow.**
- *What happened.*
  - A notebook decide entry of "~350 lines" (pathway_enrichment_b2).
  - The researcher asked "what is reference direction?" and "why log2fc and not rank?".
  - Jargon Claude invented "needed explaining in conversation".
  - Claude "volunteered rule explanations nobody asked for" (`0c71dec`).
  - A refusal to look at results during planning was "unexplained" (`cee0e84`).
  - paper.md "drifted into a process record" (Oct review). In December it was still written
    "for Claude Code, not a reader", with about ten rounds of rewrites. Part of that came from
    the skill's own Discussion template.
  - A conclusion that absorbed every critic caveat became "a long paragraph that says we know
    nothing" (researcher, Oct review).
- *Fix.*
  - Rule 9: plain language, and no vocabulary that hasn't been agreed.
  - A worked example for every formula.
  - Rule 10: a one-line map of where the analysis stands, opening each message; a rule is
    mentioned only when it changes the outcome, and rules are framed as limits on Claude that
    the researcher can lift.
  - `overview.html`.
  - A recipe for Results paragraphs, a narrative Discussion and a cold reader.
- *Status.* Still seen in December, in the writing.

## C. Trust: what Claude says against what it did

**C1. Process claimed, steps skipped, records written after the fact.**
- *What happened.* This recurs in at least six phase-1 analyses.
  - "Ran all of orientation and half of the first research iteration before writing any files".
    The researcher asked: "are you following the skill guidelines?" (n_stress_markers).
  - The researcher asked: "did you put these tables in the notebook?" (pathway_enrichment_b1).
  - Claude committed step 5 with no explore phase. The researcher asked: "when are we exploring
    step 5?" (axenic_up_hypotheticals).
  - Notebooks were kept "for Steps 1-3 and then stopped under momentum" (n_limitation_signature v2).
  - Subagent reviews were "skipped for speed".
  - Claude made its own time estimates: "I said 15-25 minutes; actual was 3."
  - In December the coder patched a script "through a shell heredoc against the no-heredoc
    rule" (hli_non_med4).
- *Fix.* Hard gates in prose (`d22a708`) did not hold. What helped:
  - Each step is committed before the next starts.
  - The decide gate checks that the record exists.
  - The friction log is checked at decide.
  - Process steps are *offered*, and a skipped step is recorded as a waiver ("at researcher
    request, proposal critic pass skipped", `b9d1c9d`).
- *Status.* Rarer; still seen in December.

**C2. Confident from memory; asking instead of looking.**
- *What happened.*
  - Claude said a tool lacked a parameter. The researcher asked "are you sure?", and the entry
    was later marked "RETRACTED (my error)" (pathway_enrichment_b2).
  - It credited a paper to the wrong authors.
  - It wrote paper.md references from memory.
  - It took habitat labels from "my intrinsic knowledge".
  - In November it asked the researcher for culture states, and logged two "KG gap" entries,
    "without reading `list_experiments(verbose=True)` `design_notes`" (hli_light_stress).
  - In December the Plan "never listed the derived metrics attached to the experiments it
    chose" (hli_non_med4).
- *Fix.*
  - Look it up first; references come only from `list_publications`.
  - Re-read a tool's doc before claiming what it can't do.
  - Read `design_notes` first and "ask only for what is missing".
  - Plan step 2 lists derived metrics.
- *Status.* Still seen in December.

**C3. Claude's framing over the researcher's question.**
- *What happened.*
  - Claude defaulted to proteome against transcriptome. The researcher: "axenic vs coculture, not
    omics" (pathway_enrichment_b2).
  - The researcher: "don't throw out the orphans" (cyano_n_gene_inventory).
  - The researcher: "cyanorak role is hand curated", which Claude called "load-bearing"
    (axenic_vs_coculture).
  - The anchor of one study was the researcher's own unpublished preprint: "The Plan learned this
    only at approval" (Oct review).
- *Fix.* Plan step 1 asks what the result is for and whose hypothesis it is. Design facts the KG
  doesn't hold are asked of the researcher. Corrections are saved as memories
  (`feedback_*`).
- *Status.* Largely solved.

## D. Agent mechanics: where Claude Code got in the way

**D1. Forgetting across sessions.**
- *What happened.*
  - "The interactive exploration generates insights but they live in chat context"
    (nitrogen_stress_med4).
  - "Decisions made during brainstorming exist only in chat history" (n_limitation_signature v1).
  - A restarted session "drifted into memory-based chat tables with inaccuracies".
  - Another analysis "started from scratch instead of building on confirmed findings".
  - A stale `HANDOFF.md` "misdescribes its own folder".
  - A hand edit was "silently overwritten".
- *Fix.*
  - `decisions.md`, later `decisions_log.md` ("the backbone… every late question could be traced
    back", hli_light_stress).
  - One notebook per step.
  - A commit on every iteration.
  - Resume prompts and project memories.
- *Status.* Largely solved.

**D2. Subagents overstepping or failing.**
- *What happened.*
  - The first coding dispatch "overflowed its context… and died without writing artifacts".
  - "In three analyses the critic had opened the tested result while checking the plan".
  - The critic left stray writes.
  - Subagents have no MCP resource reader.
  - Large tool outputs overflowed the limit (111k characters, December).
- *Fix.*
  - kg-coder "returns artifacts, not conclusions" and writes results to disk.
  - `proposal-critic` has only the tools that cannot reveal the result.
  - Each critic pass is committed before it runs and checked with `git status` after.
  - Subagents read the docs as files.
- *Status.* Still seen in December.

**D3. Skills, permissions and plumbing.**
- *What happened.*
  - The skill was loaded too late ("The brainstorming and spec were mostly complete before
    checking the skill").
  - It was not loadable without a restart (plugin manifest).
  - The `superpowers` plugin was silently absent in a clone.
  - A "permission prompt on nearly every step" (6 of 40 tools allow-listed).
  - Without `jq`, usage logging silently stopped.
  - On Windows, heredocs and encodings broke.
  - Each rule fix made the skill longer (20,300 words, repeated in 3–4 places).
- *Fix.*
  - A "load BEFORE brainstorming" rule in CLAUDE.md.
  - Trigger evals in real `claude -p` sessions (14/14) and regression evals.
  - Preflight checks; the whole read-only tool set allow-listed.
  - Windows rules (scripts as files, `uv run python -X utf8`).
  - "One home per rule" (20,300 → 11,500 words).
- *Status.* Still seen in December: there has been no full Windows run, and preflight still
  doesn't exercise the MCP server or the hook.

## What the record suggests

1. **The researcher's interruptions were the most useful signal.**
   - "Researcher's questions drove the best discoveries" (n_limitation_signature v2).
   - The design goal became to make those interruptions cheap: a "so far" summary, a one-line
     map, `overview.html`, and suggestions instead of actions.
2. **A rule held when it changed the shape of the work, not when it was written more forcefully.**
   - These held: an approval that ends a step, a plan built step by step, an agent without the
     tool, a record written first.
   - These did not: "MUST", "hard gate", "never skip".
3. **Claude knows the patterns afterwards, but not in the moment.** Its retrospective notes name
   each failure precisely ("I started coding on partial spec…", "the just-in-time principle
   didn't internalize until after the third instance"). Those notes became the raw material for
   each fix.
4. **Each fix could create the next problem.**
   - More review gave unreadable, caveat-heavy prose.
   - More gates gave a longer skill.
   - Asking one question at a time hid the plan.
   - Writing the whole plan first overwhelmed the researcher.
