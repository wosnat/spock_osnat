# Spock paper graphics — draft captions

Figures are sized for A4 text width: 170 mm wide, ~71–138 mm tall,
with text ≥ 6.5 pt at that size.

Regenerate: `uv run python "docs/paper graphics/make_figures.py"` then
`bash "docs/paper graphics/render_figures.sh"` (headless Chrome → true-size vector PDF and a
~350 dpi PNG). Each figure ships as SVG (editable), PDF and PNG.

Quoted text is verbatim from `.claude/` (the research-methodology and critical-review skills
and the kg-coder agent);
"…" marks an elision and [square brackets] an editorial insertion. If the skill text changes,
`uv run python -X utf8 "docs/paper graphics/check_quotes.py"` names the card whose quote no
longer matches; update it in `CARDS5` (Figure 3) in `make_figures.py`.

Order in the paper: Figure 1 overview, Figure 2 knowledge graph (its own section), Figure 3
the five points (fig3_five_points), Figure 4 process (with an alternative version for showing
around), Supplementary Figure S1 agents, S2 lessons (figLL_lessons), S3 collaboration
(figCC_collaboration). Older file names keep their drafting numbers. Retired: the six safeguard
cards `drafts/fig1_concepts_cards` (December 2026; their concrete checks now sit in Figure 4A)
and the detailed Figure 4 `drafts/fig2_process_safeguards`. References for the pitfalls named in
Figure 3: `pitfall_references.md`.

## Figure 1 — figOV_overview (Spock at a glance)

**Spock: an AI research assistant grounded in a knowledge graph.** Spock has three parts. The
knowledge graph (blue) holds the published results of 60 papers (340 experiments, 128
organisms, 330,531 genes; KG release 0.1.0-alpha.10) and is the AI's only data source,
queried through an MCP server (multiomics-kg), never from memory. Several AI
agents (a main agent that does the judging, a coding agent, fresh critics that review) work
under a research protocol (grey): rules learned from past failures and a plan they must
follow. The researcher (orange) asks the question, explores the results with the AI and
decides what they mean. The main agent writes every step to files (the record), which the
researcher reviews; each approved step is saved (rings). Figure 2 shows what the knowledge graph makes possible, Figure 3 how
the framework mitigates known AI pitfalls, Figure 4 the research process and Supplementary Figure S1 which agent
may do what.

## Figure 2 — figKG_questions (what the knowledge graph makes possible)

**How the knowledge graph counters bias.** Six questions about cross-feeding between
phytoplankton and a partner bacterium, each answered by a short walk along named links in the
KG. The graph is drawn from the published result tables of many studies. Each card gives the
question, the walk that answers it, the kind of answer it returns, and (red) the bias the answer
guards against. Card 4 runs across both organisms: a molecule measured in the culture water,
the phytoplankton genes that release it and the bacterial genes that take it up. ▲, a gene
switched on in the coculture. The last card shows what every link carries: the published
log2 fold change, adjusted p-value and rank, and the table they came from. Tags name what each
walk uses. The figure is
illustrative: no result is claimed, and the values shown are invented.

## Figure 2, alternative — figKG_questions_map (the map, then one walk per question)

*Draft, side by side with figKG_questions until one is chosen.*

**How the knowledge graph counters bias.** (A) The knowledge graph (KG) as a map: the kinds of
things it holds (papers, experiments, genes, functions, ortholog groups) and the named links
between them, drawn from the published result tables of many studies. Stacked boxes: many of
each. Dashed frames: each organism's experiments and genes; papers, functions and ortholog groups
are shared across organisms. (B) Five questions, each answered by one walk on the map (blue);
the rest of the map is faded, and the cards shorten the link names. Each card gives the question,
the kind of answer the walk returns, and (red) the bias the answer guards against. Card 1 uses
negative controls: experiments on the same organism under other treatments; genes that also
respond there belong to a general stress response, not to the treatment studied. Card 5 shows
what a link carries, with real values from the KG: the high-light-inducible gene *hli* of
*Prochlorococcus* MED4 under nitrogen starvation (Weissberg et al. 2025), log2 fold change 7.7,
adjusted p-value 6 × 10⁻²⁷, rank 2 of 1,849 genes in the paper's own table. (C) Both sides of a coculture: one study measures both organisms' genes in the
same samples (one paper, one experiment per organism). The two organisms' genes (green, brown)
are unrelated; they meet at a molecule that one organism's genes make and the other's move
(molecules are a further kind of thing in the KG, shown only here). Apart from card 5, the
figure is illustrative: no result is claimed, and the values shown are invented.

## Figure 3 — fig3_five_points (the framework mitigates known AI pitfalls)

**How Spock's agentic framework mitigates known AI pitfalls.** Spock is a Claude Code skill (the
instructions the AI follows) and an MCP server (Model Context Protocol: the tools through which the
AI queries the knowledge graph, KG; Figure 2). Each card names one design point, the pitfall it
counters (red), a verbatim quote from Spock's instructions to the AI ([brackets]: plain words for
agent terms), and what Spock does in practice.

- **Look it up**, against hallucination: no value is taken from the AI's memory, and tools flag
  incomplete or truncated results.
- **The researcher steers**, against over-autonomy (the agent acting beyond what was asked or
  agreed): the plan is built in dialogue, and nothing moves on without approval.
- **The test is fixed first**, against p-hacking and HARKing (hypothesising after the results are
  known): controls and a decision rule are fixed before the answer is seen (Figure 4B).
- **Separate the roles**, against failed self-correction (an AI does not reliably catch its own
  errors): the AI that does the work is never the one that checks it.
- **Built into the structure**, against unreliable instruction-following: when an instruction
  failed, the safeguard was enforced instead.

Some safeguards are enforced by design: the separate roles, the plan reviewer's missing tools,
and the required files, scripts and git history. Others are instructions to the AI, and a fresh
AI reviewer checks the work against them. The orange frame: the five points were built from the
logged failures of about 30 real analyses (Supplementary Figures S2 and S3). The concrete checks
behind them are listed in Figure 4A.

## Supplementary Figure S2 — figLL_lessons (each safeguard answers a failure we saw)

*Draft (2026-12-24). Every case and number is traced in `docs/lessons-learned-2026-12.md`.*

**Where Spock's safeguards came from.** About 30 analyses were run with Claude Code on the
knowledge graph (KG) between March and December 2026, in three phases:

1. The researcher was the only check.
2. A fresh AI reviewer, with no prior context, re-checked each step against its files.
3. In Spock, the safeguards were built into the plan, the tools and the agents.

The rows are grouped under Figure 3's five points, with the same names, colours and icons. Each
row gives a real failure (red), a case from the record, and how that kind of failure was caught in
each phase. Reading left to right, the catch moves upstream: from the researcher, to a fresh AI
reviewer, to the design itself. Examples:

- *Facts from memory*: a paper credited to the wrong authors.
- *Misread data*: a planned null distribution that could not be built, because the field it used
  is filled only for significant genes (111 of 3,947).
- *Silent errors in code*: a test suite that passed (27 tests) while every gene fell into one
  class, because the text "False" reads as true.
- *Wording beyond the evidence*: a heatmap described as "all 5 nitrogen-stress genes clearly up"
  when the data file had them down in coculture (glnB log2 fold change −2.58).
- *Silent change*: a KG upgrade that changed results with no error (transporter genes 427 →
  1,139). In phase 3, versions are pinned and inputs frozen, and two reruns on the released KG
  reached the same conclusions.

"0 Blockers in review": the fresh reviewer found no Blocker-level problem in the analysis or
evaluation of a phase-3 study, only wording concerns.

## Supplementary Figure S3 — figCC_collaboration (working with Claude Code: what went wrong)

*Draft (2026-12-24); the evidence behind Figure 3's "The researcher steers" and "Built into the
structure". Every quote is verbatim; sources and context are in `docs/lessons-learned-collaboration-2026-12.md`.*

**What made research with an AI agent hard, and what Spock changed.** These are twelve recurring
kinds of friction in about 30 analyses run with Claude Code between March and December 2026, logged
by each analysis as it ran. They fall into four groups:

- **Pace and control:** the AI moves faster than the researcher can follow, builds before the
  question is settled, and does work nobody asked for.
- **Seeing the plan:** the plan is handed over whole instead of built together; approval is asked
  before the choices are laid out; and the output is written for the AI, not for its reader.
- **Trust:** the AI says it followed the process when it skipped steps, states facts from memory,
  and substitutes its own framing for the researcher's question.
- **Agent mechanics:** decisions are lost between sessions; helper agents overstep their role (a
  plan reviewer opened the result the plan was about to test); and skills, permissions and the
  environment get in the way.

Each card gives the pattern, a verbatim quote with whose words they are, and the change Spock made
(✓). Orange quotes are the researchers' own words, said during an analysis or at the workshop.
Black quotes come from the AI's notes on its own work or from the methodology reviews. *Still seen
in December*: the pattern recurred, in milder form, in the latest analyses. Each card carries the icon and colour of the Figure 3 point
that answers it. The groups themselves are drawn in grey, so that Figure 3's colours keep their
meaning.

## Figure 4 — fig4_process (how a Spock study runs)

**How Spock gets valid research done.** **(A)** A study runs in five phases. In the plan, the AI
and the researcher turn the question into a test: the AI shows what the knowledge graph (KG)
holds, checks with a throwaway test that the approach can work, and, step by step with the
researcher, fixes the controls and decision rule (panel B); a second AI, new to the work and
unable to open the results, reviews the plan. The plan is then frozen. The method is built and
tested on toy data and against an answer built another way; the analysis runs the planned test,
and anything outside the plan is reported as exploratory; the evaluation sets the results against
the other studies in the KG; and the write-up polishes the paper. Each phase lists its concrete
checks (✓). Examples: toy data in the real file format and an answer built another way;
the package's own statistics with the right background and multiple-testing correction; numbers
before interpretation; and "all" or "therefore" each backed by a number. Icons mark the Figure 3
points at work in each phase. The researcher approves each phase before the next begins
(rings); every approval is saved and never overwritten. If the results contradict the frozen plan,
the plan is reopened and the change recorded, never made silently (dotted arrow). In an overview,
where nothing is being tested, there is no framing and every result is reported as exploratory.
**(B)** What the plan fixes before the result is seen: the seven parts of a framing, each with a
few words quoted from the skill (`references/plan-phase.md`), and the run order the skill
prescribes. Positive controls show the data can reveal an effect at all; negative controls show
what "no effect" looks like. Methods are settled on the controls first; the targets are scored
once, last.
**(C)** Every phase runs through the same loop. The AI does the work: a coding AI runs the code
and returns files, not conclusions, and the main AI reads the files and judges what they show,
numbers before interpretation. A fresh AI with no prior context then checks it: the method and
statistics code is reviewed, the claims are re-checked against the files, and each new or
rewritten section of the paper is read cold, as its reader would read it; a rewrite that changes
a number or a claim is re-checked. The researcher then approves, or asks for a revision or a redo.
Once a phase's core result is approved, each further exploration gets its own check, over its own
claims only, and its own approval; a pattern nobody planned for is tested only through a
prediction recorded first.

## Figure 4, alternative — fig4alt_process_lanes (who works, who checks, who decides)

The same process as Figure 4, drawn by role instead of by loop; panel B is identical, so either
version can be Figure 4.

**How Spock gets valid research done: who does what.** **(A)** The five phases of a study
(columns) and three roles (lanes). The researcher (orange) asks the question, agrees each step,
explores the results with the AI, decides what they mean and approves each phase before the next
begins (rings; every approval is saved and never overwritten). The AI does the work: it shows what
the knowledge graph (KG) holds and drafts the plan, builds the method and tests it on toy data and
against an answer built another way, runs the planned test with numbers before interpretation,
sets the results against other studies in the KG, and drafts the paper. A fresh AI, new to the
work, checks every phase: it reviews the plan without access to the results, reviews the code,
re-checks every claim against the files and reads each section of the paper cold, as its reader
would. Doing and checking are never done by the same AI: Figure 3's *Separate the roles* is the
layout itself, and icons mark the other Figure 3 points at work. The plan is frozen after phase 1; if
the results contradict it, it is reopened and the change recorded, never made silently.
**(B)** What the plan fixes before the result is seen: the seven parts of a framing, each with a
few words quoted from the skill (`references/plan-phase.md`), and the run order the skill
prescribes. Positive controls show the data can reveal an effect at all; negative controls show
what "no effect" looks like. Methods are settled on the controls first; the targets are scored
once, last.

## Supplementary Figure S1 — figS1_agents (how Spock's AIs are wired; for technical reviewers)

**Which AI may do what.** The main AI (Claude with the research-methodology skill) owns all
judgment: it reads the real data files, writes the notebook and paper, records a response to
every reviewer finding, commits each approved step, and is the only AI that talks to the
researcher, who agrees each step and approves it. Work is delegated to helper AIs, each defined
in `.claude/agents/` and started for one purpose. The plan reviewer (`proposal-critic`) starts
with no context, cannot edit, and has only the knowledge graph's experiment and annotation
tools, so it cannot open the result the plan will test. The coding AI (`kg-coder`) is kept
across a stage, loads the same domain rules, writes scripts, data and figures, and returns a
factual run-manifest; it never interprets or commits. A fresh code reviewer, not the code's
author, reads the method and statistics code against the plan and the data. The stage reviewer
(`critic`) starts with no context on every pass, cannot edit, and checks each claim against the
files. The cold reader, a fresh general-purpose AI started for each new or rewritten Results,
Discussion or Abstract section, reads only the paper, as a biologist would, and reports what it
could not follow; the main AI fixes that before the researcher reads the section. All work lives in files under git, where every approval is saved (ring, as in Figure
4); the knowledge graph (KG) is the only data source. Splitting doing from judging is
Figure 3's *Separate the roles*: no single AI both produces a result and vouches for it.
