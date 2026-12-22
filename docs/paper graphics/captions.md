# Spock paper graphics — draft captions

Figures are sized for A4 text width: 170 mm wide, ~71–138 mm tall,
with text ≥ 6.5 pt at that size.

Regenerate: `uv run python "docs/paper graphics/make_figures.py"` then
`bash "docs/paper graphics/render_figures.sh"` (headless Chrome → true-size vector PDF and a
~350 dpi PNG). Each figure ships as SVG (editable), PDF and PNG.

Quoted text is verbatim from `.claude/skills/research-methodology/` (SKILL.md,
references/plan-phase.md, references/research-notebook.md) and `.claude/agents/kg-coder.md`;
"…" marks an elision and [square brackets] an editorial insertion. If the skill text changes,
`uv run python -X utf8 "docs/paper graphics/check_quotes.py"` names the card whose quote no
longer matches; update it in `CARDS` in `make_figures.py`.

Order in the paper: Figure 1 overview, Figure 2 knowledge graph, Figure 3 safeguard cards,
Figure 4 process, Supplementary Figure S1 agents. File names keep their drafting numbers.

## Figure 1 — figOV_overview (Spock at a glance)

**Spock: an AI research assistant grounded in a knowledge graph.** Spock has three parts. The
knowledge graph (blue) holds the published results of 60 papers (340 experiments, 128
organisms, 330,531 genes; KG release 0.1.0-alpha.10) and is the AI's only data source. The AI
agent works under a research protocol (violet): rules learned from past failures and a plan it
must follow. The researcher (orange) asks the question, explores the results with the AI and
decides what they mean. The agent writes every step to files (the record), which the
researcher reviews. Figure 2 shows what the knowledge graph makes possible, Figure 3 the
protocol's safeguards and Figure 4 the research process.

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

## Figure 3 — fig1_concepts_cards (six safeguard cards)

**How Spock guards AI-assisted research against hallucination and bias.** Six safeguards, labelled by the phase of the research process where each sits in Figure 4A
(plan or run) and in the same left-to-right order. Each card names the safeguard, the danger it counters (red), a verbatim
quote from the instructions Spock gives the AI, and, below the line, what Spock does in
practice. **Look it up:** values, gene identities, the meaning of tools and fields, and the
absence of data all come from a knowledge graph (KG) query; gaps are flagged, not filled from
memory. **Scope first:** before any success criteria are set, a quick test checks what the
data, annotations and candidate controls can actually tell apart, and may send the approach
back; big questions are split into smaller analyses. **Pre-register the test:** genes that
must respond, genes that must not, and how every outcome will be read are fixed before the
answer is seen (Figure 4B), and the AI that reviews the plan cannot open the results. Anything
outside the plan is reported as exploratory; an unplanned pattern is tested only through a
prediction recorded first, on data not used to find it; and no confirmatory claim is made on
data that were already published. **Check the computation:** each method is tested on toy data
in the real file format, then on one real case against an answer built another way, by someone
other than its author, and its code is reviewed afresh. Statistics run in scripts, with the
package's own pipeline, the correct background gene set and multiple-testing correction, and
effect sizes are not compared across measurement platforms. **Claims match evidence:** numbers come before
interpretation; words such as "therefore", "all" or "independent" each need a contrast, a file
and a number; and each finding is set against the other studies in the KG. **Separate the roles:** the coding
AI returns files, not conclusions; the main AI judges from those files; and a reviewer AI with
no prior context re-checks the claims against the files. The orange frame is
the researcher, who approves every step: the AI never moves on alone, and every version of the
work is kept. Quotes are verbatim from `.claude/skills/research-methodology/` (SKILL.md,
references/plan-phase.md, references/research-notebook.md) and `.claude/agents/kg-coder.md`.

## Figure 4 — fig2_process_safeguards (the process, with Figure 3's safeguards on it)

**Where each safeguard acts in the Spock research process.** **(A)** The researcher (orange,
as in Figure 3's frame) poses a question and approves every step; the AI assistant does the
work. Each AI step is drawn as the Figure 3 card it carries. In the plan: the AI shows what the
knowledge graph (KG) holds (*Look it up*); checks with a throwaway test that the approach can
work, which may send the approach back (*Scope first*); and, with the researcher, fixes the controls and decision rule
(*Pre-register the test*, panel B); and a second AI, new to the work and unable to open the
results, reviews the plan (*Separate the roles*). Each plan step is a short dialog that the researcher confirms before the next (orange
two-way arrows). The researcher approves or asks for a
revision, and the plan is then frozen. In an overview, where nothing is being tested, there is
no framing and every result is reported as exploratory. The work then runs in three stages:
building and testing the method, the analysis, and the evaluation, each through the same loop.
The researcher agrees what the stage will do. A coding AI runs the code and returns files, not
conclusions; the method is tested on toy data and against an answer built another way, by
someone other than the coding AI (*Check the computation*). The main AI reads the files and judges what they show, numbers
before interpretation (*Claims match evidence*). The researcher and the AI explore the results
together; a pattern nobody planned for is tested only through a prediction recorded first.
Before the stage is presented for approval, the method and statistics code is reviewed, a fresh AI
re-checks the claims against the files, and another fresh AI reads each new section of the paper
as its reader would (*Separate the roles*); the researcher then approves, or asks for a revision
or a redo. Once the core result is approved, each further exploration gets its own check, over
its own claims only, and its own approval. If the results contradict the frozen plan, the plan is
reopened and the change recorded, never made silently. After the evaluation has approved the
conclusions, the paper is polished in a write-up phase (3): each rewritten section is read cold
by a fresh AI before the researcher sees it, and a rewrite that changes a number or a claim is
re-checked by a fresh AI; the researcher then approves the paper. Every approval is saved and
never overwritten (rings).
**(B)** What the plan fixes before the result is seen, drawn as the frozen plan: the seven
parts of a framing, each with a few words quoted from the skill (`references/plan-phase.md`),
and the run order the skill prescribes. Positive controls show the data
can reveal an effect at all; negative controls show what "no effect" looks like. Methods are
settled on the controls first; the targets are scored once, last.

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
files. All work lives in files under git, where every approval is saved (ring, as in Figures 3
and 4); the knowledge graph (KG) is the only data source. Splitting doing from judging is
Figure 3's *Separate the roles*: no single AI both produces a result and vouches for it.
