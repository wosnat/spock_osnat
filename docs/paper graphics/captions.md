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
Figure 4 process (with an alternative version for showing around), Supplementary Figure S1
agents. Older file names keep their drafting numbers. The retired detailed Figure 4 is
`drafts/fig2_process_safeguards`.

## Figure 1 — figOV_overview (Spock at a glance)

**Spock: an AI research assistant grounded in a knowledge graph.** Spock has three parts. The
knowledge graph (blue) holds the published results of 60 papers (340 experiments, 128
organisms, 330,531 genes; KG release 0.1.0-alpha.10) and is the AI's only data source,
queried through an MCP server (multiomics-kg), never from memory. Several AI
agents (a main agent that does the judging, a coding agent, fresh critics that review) work
under a research protocol (grey): rules learned from past failures and a plan they must
follow. The researcher (orange) asks the question, explores the results with the AI and
decides what they mean. The main agent writes every step to files (the record), which the
researcher reviews; each approved step is saved (rings). Figure 2 shows what the knowledge graph makes possible, Figure 3 the
protocol's safeguards, Figure 4 the research process and Supplementary Figure S1 which agent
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

## Figure 3 — fig1_concepts_cards (six safeguard cards)

**How Spock guards AI-assisted research against hallucination and bias.** Six safeguards, labelled by the part of the research process where each mainly acts (plan or
run; Figure 4 shows the phases). Each card names the safeguard, the danger it counters (red), a verbatim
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

## Figure 4 — fig4_process (how a Spock study runs)

**How Spock gets valid research done.** **(A)** A study runs in five phases. In the plan, the AI
and the researcher turn the question into a test: the AI shows what the knowledge graph (KG)
holds, checks with a throwaway test that the approach can work, and, step by step with the
researcher, fixes the controls and decision rule (panel B); a second AI, new to the work and
unable to open the results, reviews the plan. The plan is then frozen. The method is built and
tested on toy data and against an answer built another way; the analysis runs the planned test,
and anything outside the plan is reported as exploratory; the evaluation sets the results against
the other studies in the KG; and the write-up polishes the paper. Icons mark the Figure 3
safeguards at work in each phase. The researcher approves each phase before the next begins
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
layout itself, and icons mark the other safeguards at work. The plan is frozen after phase 1; if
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
could not follow; the main AI fixes that before the researcher reads the section. All work lives in files under git, where every approval is saved (ring, as in Figures 3
and 4); the knowledge graph (KG) is the only data source. Splitting doing from judging is
Figure 3's *Separate the roles*: no single AI both produces a result and vouches for it.
