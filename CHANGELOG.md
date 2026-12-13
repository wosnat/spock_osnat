# Changelog

All notable changes to the `multiomics_research_template` are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
this project adheres to [Semantic Versioning](https://semver.org/).

The **version triple** a tester runs — template / explorer / KG — is printed by
`./scripts/preflight.sh`. This changelog covers the **template** only; the
explorer pin lives in `pyproject.toml` and the KG version comes from
`kg_release_info`.

## [Unreleased]

## [0.2.0-alpha.3] — 2026-12-13

Harvested from the first workshop and from analyses run since 0.2.0-alpha.2.
The Plan phase is now a five-step conversation, `paper.md` is written for its
reader, and DE tables are checked before their values are read.

**Ships with explorer `v0.1.0-alpha.7` and needs KG `0.1.0-alpha.10` or later**
(preflight checks both). Run `uv sync` after pulling. Re-running older analysis
scripts can give different results without an error: read the upgrade notes at the
end of this section first. Analyses already under way keep their layout.

### Added — database and tool citations

- `scripts/build_references.py --source <id>` (repeatable) cites the databases
  and annotation tools the results drew on, by KG source id, with the version
  and references from `kg_release_info` → `data_sources`; writes
  `data_sources.csv` and a second list in `references.md`. An unknown id stops
  the run and lists the valid ids.
- `scripts/versions.py` records each source's version in `versions.json`.
- `research-notebook.md` (Citations): Methods cite each database and tool, with
  its version.

### Changed — Plan checks, write-up step, release checks

From the hli non-MED4 release test run.

- **Plan step 2** lists what the KG attaches to each experiment
  (`list_derived_metrics(experiment_ids=…)`) and, for experiments that change
  light or run over hours, the controls' light schedule at each sampling time.
- **Plan step 4:** a missing gene is read by the table's `table_scope`
  (`all_detected_genes` / `filtered_subset` / `top_n`: not known;
  significant-only: "not reported as changed"), checked against
  `response_matrix` on the control genes.
- **Write-up step** after the evaluation: the evaluation approves the
  conclusions; paper polishing continues as `write-up` iterations with the cold
  reader, a delta pass for any changed claim, number or label, and its own
  approval commit. The push request follows the last approval.
- **`scripts/check_paper_numbers.py`** (new, tested): the numbers added to or
  removed from `paper.md` since a given commit, for tracing before each review.
- **`kg-coder`** changes only what the task names; its run-manifest lists every
  label or text change as `old → new`.
- **Python guide:** enrichment tools return all rows from Python but only
  significant rows over MCP; pass `include_nonsignificant` explicitly when
  comparing the two.
- **`preflight.sh --release`:** RED unless the explorer is pinned to a tag and
  the KG is a committed production release. The everyday check is unchanged.

### Changed — paper.md is written for its reader

From the hli non-MED4 release test run (about ten rounds of researcher
rewrites; the same friction in hli light stress).

- **Results paragraphs have four parts:** why → what was done → what it showed
  → a closing bottom line. One idea per sentence; sections of two to four
  paragraphs, detail in the Supplementary Text.
- **The Discussion is a narrative argument** (the answer → what each finding
  means → what stays open → what would settle it) with one conceptual figure.
  The findings table with labels, the comparison with other studies and the
  caveats move to a **Supplementary Discussion**.
- **Cold reader** (`critical-review/cold-reader.md`): a fresh agent reads only
  `paper.md` as a biologist and reports each paragraph's bottom line, hard
  sentences, unknown terms, and whether the Discussion is an argument or a
  report; run before the researcher reads a new or rewritten section.
- Eval `evaluation-source-comparison` updated to the new Discussion order, with
  a cold-reader check.

### Changed — the Plan phase is a conversation

From the first workshop (participant reflections, three workshop analyses) and
the ntcA/urea analysis. Researchers found Spock overwhelming and hard to follow;
the Plan phase wrote a whole proposal before walking the researcher through it.

- **Five-step Plan dialog.** Clarify and size the question → show what the KG
  holds → agree the approach → check the approach can work (`spike/`) → set the
  framing. Each step ends with a "so far" summary the researcher confirms;
  `proposal.md` is written afterwards, as the record of what was agreed.
  Critic findings are brought to the researcher as suggestions with reasons.
- **Big questions are split** into smaller analyses done one after another.
- **Two modes**, chosen in step 1: *exploratory* (scope and deliverables, no
  framing) and *control-validated* (controls pass → method frozen → targets
  scored once).
- **Framing terms renamed:** the validation set and the expected-negative /
  falsifiability check are now **positive and negative controls**, each with its
  expected result stated, plus a **decision rule** for every reading of the target.
- **Looking at data during planning is free.** The one exception, in
  control-validated mode, is a plain-language question before showing the data
  that answers the question; what is seen early is recorded quietly.
- **`decisions_log.md` replaces `proposal_notebook.md`:** a numbered table per
  step with who decided each point (adopted from a workshop analysis).
- **New `proposal-critic` agent** for Plan-phase reviews: no shell, no file
  writing, experiment-level and annotation KG tools only. In three analyses the
  critic had opened the tested result while checking the plan.
- Analyses started under the old layout keep `proposal_notebook.md`; nothing
  needs migrating.

### Changed — evaluation: two labels and a comparison with other studies

- Each finding in `paper.md` is labelled **tested as planned** or **exploratory**;
  Methods says once what was examined before the plan was set. The evaluation
  critic checks the labels against `decisions_log.md`.
- The Discussion compares each finding with the other KG experiments that bear on
  it: agrees / disagrees / can't tell, and why. Cross-paper integration was the
  workshop's most-valued strength.

### Changed — how Spock works with the researcher (Rule 10)

- **Rules are for Claude, not the researcher.** Claude no longer narrates rules
  or process; a rule is mentioned only when it changes what the researcher gets,
  in one sentence about the consequence.
- **The rules bind Claude, not the researcher.** Claude never reports from
  memory, by gene name alone, or from outside the KG on its own initiative (the
  reason these rules exist). The researcher can lift them explicitly; the result
  is then labelled. Never "I'm not allowed to", never an unexplained refusal.
- **Process steps are offered:** co-define can be waved through, two milestones
  can run in one go (each still approved), results can be shown before review,
  marked "not yet reviewed".
- **Suggest, don't run.** Claude's own extra analyses and plots become an
  "I could also…" list; only what was asked is changed.
- **Several comments at once** are handled as a numbered checklist.
- **A one-line map** of where the analysis is opens each message.
- **`overview.html`**: a plain-language page per analysis (where we are, the
  plan, decisions, findings), listed first in `index.html`, opened in the browser
  when created, linked in every message that updates it, and self-refreshing. Files are now
  written for a named reader (`artifacts.md` — "Who reads which file");
  `decisions_log.md` is the researcher's and is written in plain language.

### Changed — DE tables are checked before their values are read

From the hli light-stress analysis, which found a caveated coculture table, a
34-gene filtered table and identical-paralog twins by hand, late, in the
analysis milestone. The KG now reviews every DE table, and the explorer's new
`de_table_qc` reports it.

- **Plan step 4 runs `de_table_qc`** on the target genes whenever DE values feed
  the analysis, once per organism, before any experiment is chosen. Experiments
  dropped or restricted are recorded in `decisions_log.md`.
- **New anti-hallucination check 3.4, the KG's caveats on a table.** Every DE,
  `gene_response_profile` and enrichment result carries a caveat `warnings` line;
  scripts log it, and each caveat's meaning decides what the table can still be
  used for. Check 3.3 (sign distribution) now reads `negative_fraction` together
  with the table's scope, and 4.4 (missing is not zero) reads `absent_gene_means`.
- **Identical paralogs ("twins")** in DE tables: a duplicated pair is one
  measurement; a twin missing from a filtered table is undefined, not
  "not significant", when the same paper (same omics type) shows the pair
  identical in another table (`gene-identity.md`).
- **Up / down / not-responded calls come from `response_matrix`**
  (`group_by='timepoint'`), not hand-coded from
  `table_scope`.
- **`kg-coder` reports every `warnings` line verbatim** (caveat and
  provenance) in its run manifest.
- **Provenance rules in check 3.4.** What the KG did to a table now comes as
  its own `warnings` line. On the 23 experiments whose papers marked
  significance with asterisks, `padj` is null: filter on `significant`, word
  a marked gene as "significant in the source study (q < …); no p-value
  reported" (`statistical-rigor.md`), compare marks within one experiment,
  use `adjusted_p_value_below` only to put studies on one q threshold, and
  check the mark before calling a Tolonen / Thompson / Lindell gene
  unresponsive. A log2FC of exactly ±10 (Al-Hosani) is a paper's cap for an
  infinite ratio, not a measurement; `exclude_low_signal=True` drops it.
- **Check 4.2:** a missing `transmembrane_regions` or `protein_id` is "not
  annotated", and `is_reviewed = 'not reviewed'` says nothing while no
  Swiss-Prot entry is loaded.
- **Tools:** `de_table_qc` and `kegg_module_completeness` are on the allow-list;
  `proposal-critic` gets `kegg_module_completeness` (annotation data) but not
  `de_table_qc`, whose target counts in a significant-only table are answer data.

### Changed — preflight

- **Preflight checks the KG is new enough** for the skills:
  `[tool.spock] kg_min_version` in `pyproject.toml`. The KG checked the
  explorer's version, but nothing checked the KG's; an older KG lacks the caveat
  data, and its empty fields read as "clean". A local dev KG gets a warning.
- **A local KG without credentials passes.** Empty `NEO4J_USERNAME` /
  `NEO4J_PASSWORD` are an error only when the connection then fails.
- **The explorer pin line shows a branch** when the explorer is pulled from one.
- **The KG build stamp is shown** (`built_at` and commit), with a warning when
  the build was made from uncommitted files (`-dirty`).

### Fixed — from the release QA cold read

- **Plan step 4 no longer shows the answer in control-validated mode.** In
  tables that list only significant genes, whether a target is reported is the
  answer, and `de_table_qc` returns it in every target field, `summary=True`
  included. Control-validated plans pass the control genes; the table-level
  fields don't depend on the genes passed. `gene_overview` (which carries
  significant counts) waits until the plan is approved there too.
- **The twin rule is per paper, and `paralog_aware` stays off.** A survey of
  the KG's 42 identical paralog pairs showed identity follows how a paper
  measured the pair, not the pair: the hli twins are identical at every time
  point in some papers (array and RNA-seq) and different at every one in
  others. A missing twin is undefined only when another table of the same
  paper and omics type shows the pair identical. `paralog_aware=True` marks
  far more than that, so scripts leave it off instead of recoding its
  `paralog_reported` cells; the few twin cells are set by hand.
- **ORA of your own gene set** (`statistical-rigor.md`): a protocol for the
  explorer's new `gene_set_enrichment` — tables chosen with `de_table_qc`,
  `background='auto'` (significant-only tables against the genome, labelled
  approximate), a fixed correction family, controls and size-matched random
  sets outside it, flags set in advance, ortholog-group counts next to
  paralog-heavy sets, and one call per experiment rather than per time point.
- **Low-signal edges with `response_matrix`:** pass `exclude_low_signal=True`
  (explorer alpha.7); a dropped cell reads `not_known`.
- **The evaluation critic can read what it checks:** `decisions_log.md`,
  `proposal.md` and the milestone's `paper.md` section are in its scope. A
  Plan delta pass uses a fresh `proposal-critic`, never a general agent.
- **`kg-coder` reads `statistical-rigor` and "Verifying the method"**, and
  knows where Python-only functions are documented.
- **`kg-coder` reads explorer docs as files.** It has no MCP resource reader
  (confirmed in a test run; ntcA logged the same), so `docs://` pages are read
  from the explorer package in the venv, the files the MCP server serves.
  `proposal-critic` does the same; its two resource-reader tools, which
  subagents never received, are removed.
- **Explorations after the core result are approved one by one.** The core of
  a milestone is approved once it passes its critic; each later exploration gets
  a delta pass and its own approval commit, so a growing milestone is never
  re-reviewed or re-approved as a whole.
- **A critic's stray writes are caught.** `critical-review` commits before a
  pass and runs `git status` after it, reverting anything the critic changed;
  the critic keeps its shell for counts.
- **The decide-gate checklist is finalized after the critic**, and pages are
  rebuilt after the dispositions.
- **`analyses/README.md`, the README and `CLAUDE.md`** describe the current
  Plan, layout and commits.
- **New python-api-guide row: don't regex-parse KG free text** without
  asserting every row matched.
- **Gene absence in a draft genome** (anti-hallucination 4.2 and the self-check):
  read `list_organisms` `assembly_level` / `checkm_completeness` before "strain X
  lacks Y"; compare presence across closed genomes, or report draft strains
  separately.

### Added — shared helpers from the hli analysis

- **`scripts/paper_fig.py`**: the paper-figure frame. Layout in inches at print
  size, panel letters, and `save_paper_figure`, which refuses a figure of the
  wrong width, with text under 8 pt or with anything drawn past the edge, then
  writes PNG + SVG at the exact size (never cropped, even with a global
  `savefig.bbox="tight"`), byte-reproducibly for one matplotlib version.
  Replaces the inline `check_figure` in `figures-and-reports.md`.
- **`scripts/build_references.py`**: `references.md` / `references.csv` for
  paper.md from KG publications: author–year cite keys with 2006a / 2006b;
  particles, suffixes, "Filho"-type names, "Family Initials" and group names
  parsed, `--cite-override` for the rest; DOIs matched case-insensitively; a
  stop when a DOI is not in the KG. It reproduces the hli analysis's
  hand-built cite keys for all 12 publications, and gives sensible keys for all
  60 KG publications.
- **Display decisions** (`figures-and-reports.md`): the `display_overrides.py`
  pattern — display only, keyed by id, cited to `decisions_log.md`, drop vs
  mark, toy-tested.
- **`scripts/versions.py`**: the KG build, explorer and Spock template an
  analysis ran on, each with its commit when it isn't a release. `kg-coder`
  writes `<milestone>/versions.json` on every run and says when the KG build
  changed since the previous milestone; paper.md Methods takes its sentence
  ("Data were retrieved from the multiomics knowledge graph release … with
  multiomics-explorer …, using the Spock research template …"). KG rebuilds
  change results without an error (alpha.10 nulls `padj` on 23 experiments and
  corrects several paper tables), so an analysis now says which build its
  numbers came from.
- **`tests/`** for the template's scripts; a bare `uv run pytest` runs them
  (`testpaths`), and each analysis's tests run by path.

### Fixed — preflight's update check

- **Preflight's "a newer version exists" check now orders pre-releases
  correctly.** It used `sort -V`, which ranks `1.0.0` below `1.0.0-rc.1`. Once a
  final release followed a pre-release of the same number, everyone on the final
  release would have been told the pre-release was newer. It now compares with
  Python's `packaging` (now a direct dependency) and skips tags it can't parse.
  No current version is affected, since every tag so far is an alpha.

### Added — updating a fork

- **README, "Updating your fork to a new Spock version":** step by step, with a FAQ and what
  to do about conflicts.
- The update command is now `git pull --no-rebase upstream main`. Without the
  flag, recent git refuses to pull into a fork that has its own commits.
- `gene_set_enrichment` is on the allow-list.

### Upgrade notes — explorer alpha.7 and KG alpha.10

Re-running four analyses (85 scripts) on the new stack: nothing fails, and no
explorer API change broke a script. Things that change without an error:
- **Caveat warnings** appear on any DE call that includes a caveated table (e.g.
  the 2016 MED4–HOT1A3 coculture). Scripts that discard the envelope never see
  them; log `result["warnings"]` / `df.attrs["warnings"]`. A second line
  names experiments whose values the KG changed from the paper
  (`fold_change_provenance`).
- **`pathway_enrichment` defaults to `background='auto'`** (explorer): a
  significant-only or filtered table now tests against the genome instead
  of its own rows, where "up" was tested against up + down (p = 1). Scripts
  that left `background` unset get different p-values on those tables; each
  row now carries `background_mode`. Pass `background='table_scope'` to
  reproduce an old run. In Python, `include_nonsignificant` defaults to True
  on the enrichment functions (every test; filter on `p_adjust`); MCP
  returns only significant rows.
- **Enrichment rows drop `gene_name` / `product` / `gene_category`**
  (explorer, Python `pathway_enrichment` / `cluster_enrichment` /
  `fisher_ora`): they named one member gene per term. Read a term's genes
  with `overlap_genes()`.
- **`padj` is null on 23 experiments** (8 papers that marked significance
  with asterisks; earlier builds stored a stand-in 0.01 / 0.05 / 0.1 / 1.0).
  A `padj < 0.05` filter now returns nothing from them; filter on
  `significant`. Their DE rows gain `significance_mark` and
  `adjusted_p_value_below`.
- **Paper-table corrections (KG):** Steglich 2006 rebuilt from the paper
  (33 hli calls changed), Oleza 2017 and Aharonovich HOT1A3 significant
  counts, Martiny pstS1 dropped, Al-Hosani ±10 values tagged
  `computed_by_kg`, Lindell 2007 now `significant_any_timepoint`.
- **New columns:** `organism_name` on `genes_by_ontology` / `genes_in_cluster`
  rows, `low_signal_reason` on DE rows, `data_caveats`, `fold_change_type`,
  `low_signal_basis`, `table_stats` … on `list_experiments`. Code that writes
  every column gets wider CSVs.
- **Breaking (explorer):** a locus tag from another organism raises
  `ValueError` when `organism` is given; the generic `Phage` organism is
  replaced by six named cyanophages (e.g. `Prochlorococcus phage P-SSP7`), so
  code matching `Phage` as a partner or organism name finds nothing.
- **KG content:** the paper numbers hli1–hli22 now resolve to one MED4 gene
  each with `resolve_gene` (most `gene_name`s stay `hli`), and PMM1317's
  `gene_name` changed hli6 → hli13; the 2016 coculture light
  level and the 2025 coculture `control_timing` changed; EC/KO annotations,
  publication–gene links and phage organisms changed; diel-cluster
  `temporal_pattern` text is reworded, which empties any regex that parsed the
  old wording.

## [0.2.0-alpha.2] — 2026-11-01

Third dogfood harvest, from the analysis of which nitrogen compounds
*Alteromonas* passes to *Prochlorococcus* in coculture (full review:
`docs/methodology-review-2026-10.md` in the consumer clone). Prepared for the
first workshop, where every attendee runs the template.

**This is the first public 0.2.0 release.** It includes everything in the
0.2.0-alpha.1 section below, which was an internal test build and was never
tagged. Coming from 0.1.0-alpha.2, read both sections. 0.2.0-alpha.1's
folder-layout change (the Plan → Run arc) is the breaking one; this release only
adds files (`reports/`, `index.html`, `paper.html`, agents).

**The template moved and is now called Spock:**
[TheSherLab/spock](https://github.com/TheSherLab/spock) (previously
`wosnat/multiomics_research_template`). GitHub redirects the old URL. Existing
clones should repoint anyway:
`git remote set-url upstream https://github.com/TheSherLab/spock.git` (or
`origin`, if you cloned the template directly). The project name in
`pyproject.toml` is now `spock`.

**Ships with explorer `v0.1.0-alpha.6`, for KG `0.1.0-alpha.8` or later** (alpha.9
adds only release notifications). Run `uv sync`
after pulling. The KG's `mcp_min_version` is now `0.1.0a6`, so an older explorer
fails preflight's contract check. Scripts written against explorer alpha.5 can
break or silently change results. The explorer's own release notes have the
details; the changes most likely to affect an analysis are:
- **`coculture_partner` is a list,** and it now includes culture-background
  partners. `list_experiments(coculture_partner="Alteromonas")` returns 53
  experiments, not 5. Add `treatment_type=['coculture']` to keep only
  coculture-vs-axenic contrasts.
- **TCDB fields changed.** `substrate_depth`, `tcdb_evidence_score`,
  `min_evidence_score` with `ontology='tcdb'` and several TCDB edge columns are
  gone, and `gene_overview.tcdb_family_count` is now `tcdb_assignment_count`.
  Transport rows for MED4 drop from about 1,200 to 136.
- **The Python keyword aliases from alpha.5 now raise `TypeError`.** For example,
  `publication_doi` → `publication_dois`, `value_min` → `min_value`, and
  `kg_release_info(conn)` → `kg_release_info(conn=conn)` (preflight itself had
  to change).
- **`gene_neighbors` caps `window` at 100.** A larger window now raises
  `ValueError`.
- **TCDB family-level substrates are opt-in.** Pass
  `include_tcdb_family_substrates=True` to get them. Without it, the metabolite
  tools warn: "No direct TCDB system call …".
- **New warnings appear on the metabolite tools** (for example "Stereo forms hold
  more rows …"). A script that fails on any warning it doesn't recognise will
  stop on them.
- **The KG content changed** (75 genome strains, 11 papers, corrected fold
  changes, refreshed KEGG/TCDB/GO). Re-running an older analysis will not
  reproduce its numbers.

  *Release QA* re-ran the N-import coculture analysis under alpha.6:
  - Both toy-test suites still pass.
  - The methods scripts stopped on the removed TCDB columns, the window cap and
    the new warnings.
  - The MED4 transporter universe went from 365 to 225 genes (the TCDB calls
    from 356 to 203).
  - One axenic RNA experiment has half its former rows.

### Added
- **Figures follow the `dataviz` skill, and results come back as HTML pages.** A new reference, `figures-and-reports.md`, makes Claude Code's
  bundled `dataviz` skill the way every figure is made. It also fixes the
  template's colours (orange = up, blue = down, a gray midpoint, violet for
  ranks, all checked with dataviz's validator) and the figure conventions the
  last analysis had to reach one request at a time: a colorbar on every heatmap,
  dividers between condition blocks, fold change with both ends labelled in
  words, one word per cell in summary figures, and one omics layer per panel.
  Every figure script reads the milestone's CSVs and saves both PNG and SVG.
  Each Run milestone now produces HTML reports in `reports/`: a required
  `summary.html` (what was asked, the findings table, links) plus one page per
  aspect, so a data-heavy milestone isn't crammed onto one page. Pages are
  self-contained, open offline, are interactive where hover, sort or filter
  helps, print cleanly to PDF, and are rebuilt in place as the work iterates
  (git keeps the history).
- **`index.html` at each analysis root**, generated by
  `scripts/build_report_index.py`, lists every report by milestone plus the
  paper: the one page to bookmark.
- **`paper.html`**, generated from `paper.md` by `scripts/build_paper.py`, has
  every figure embedded and every table in place. It is one file to read, send,
  or print to PDF, and the build fails visibly when `paper.md` cites a figure
  that doesn't exist. `markdown` is now a dependency.
- **Two named agents in `.claude/agents/`.** `kg-coder` is the Run-phase coding
  subagent. It preloads the methodology and `dataviz`, so the domain rules travel
  with it instead of depending on the prompt, and is continued across a
  milestone. `critic` is the reviewer the `critical-review` skill dispatches. It
  cannot edit files, and a fresh one runs for every pass.
- **Design comparability is part of every framing.** For each experiment the
  proposal now states what each arm is compared against and that reference
  sample's physiological state, whether contrasts share samples or one fitted
  model, and what the experiment can and cannot confirm. The researcher is asked
  for the culture states the KG does not hold. This was the second analysis in a
  row whose framing compared the same metric across designs that weren't
  comparable: here, a late-decline "early" reference and contrasts that were one
  fitted model.
- **The Question stage asks what the result is for:** a standalone result, or
  part of a paper (or a rewrite of one), and whose hypothesis it is. Last time
  the Plan learned only at approval that the anchor was the researcher's own
  preprint.

### Changed
- **The Plan phase closes on a design review, not a sign-off.** In both analyses
  so far the researcher answered "approve?" with design input, four rounds in a
  row the second time. The close now presents a short list of the open design
  choices, each with a recommendation, and runs a scoped delta critic pass over
  whatever the review changed. The `critical-review` skill now covers
  Plan-phase delta passes.
- **A methods milestone that builds the entity set is planned as a discovery
  milestone.** "The methods milestone stays minimal" did not hold for the second
  time: a method that builds transport systems, tiers and classes took 21
  decisions across seven versions. Such a milestone now plans for that, and
  replaces the single spot-run on one real row with four verification layers,
  each of which caught errors the others could not:
  1. fixtures in the real file format;
  2. a pilot against an independent answer key built from MCP calls alone;
  3. a review of how the module calls the explorer (an offset-paging bug passed
     every count check);
  4. a random sample of every bin before its rule is approved (a "Medium" tier
     turned out to be mostly helicases).
- **`paper.md` is paper-ready.** It is written for the reader of the eventual
  paper and drops into a manuscript as is. It contains no internal vocabulary,
  file paths or process history (those stay in the notebooks), uses figure
  numbers and captions, and every citation must appear in References and vice
  versa. Its conclusion opens with a findings table and numbered plain-language
  meanings, with caveats in their own section. Last time the conclusion that had
  absorbed every critic caveat was rejected as unreadable, and a separate
  manuscript had to be written at the end.
- **Every iteration is committed; approval gets its own commit; a push is
  requested at the end.** "One commit per phase" is replaced by an iteration
  commit after every round that changes files (each design-review round, do /
  explore round, critic pass, report rebuild), made by the main thread before
  the researcher looks. An `approved` commit closes each phase, only on
  explicit approval. Reports and notebooks are rebuilt in place, so the commits
  are what keep every version the researcher saw. When the evaluation milestone
  is approved, Claude asks the researcher to push, showing what will go public,
  and pushes only on a yes.
- **`gaps_and_friction.md` records what worked, not only what went wrong.**
  Entries carry a type tag (`[pitfall]`, `[bkm]`, `[kg-gap]`, `[tool]`,
  `[method-gap]`) so logs from many analyses can be pooled into best-known
  methods and pitfalls.
- **The critic checks report and paper numbers against the data, checks design
  comparability, and writes in plain language.** Its fixes now favour a separate
  caveat over folding every caveat into the headline.
- **Scripting guidance for Windows:** write code to a script file rather than a
  shell heredoc, pass `encoding="utf-8"` explicitly, and add `-X utf8` when
  running a bundled tool with `python -I`.
- **More data libraries in the venv**, each smoke-tested on this release's
  pandas 3:
  - `openpyxl` and `xlrd` for Excel supplements (`.xlsx` and old `.xls`);
  - `pyarrow` for Parquet;
  - `tabulate` for `DataFrame.to_markdown()` in notebooks;
  - `jinja2` for report templates;
  - `networkx`;
  - `matplotlib-venn`;
  - `adjustText` for gene labels that don't overlap;
  - `biopython`;
  - `pytest`, which the methods milestone's toy tests need. `uv sync` used not
    to install it.

  The Python guide lists them by task. `upsetplot` was tried and left out: it
  crashes on its first plot under pandas 3. biopython is capped below 1.87,
  the last release with Intel-Mac packages.
- **Python is pinned to 3.12** (`.python-version`). `uv` installs it if it's
  missing. Every dependency has prebuilt packages for 3.12 on Windows, macOS
  (Intel and Apple Silicon) and Linux, so nothing has to be compiled.
- **The README install list is complete and required.** It adds git with Git
  Bash on Windows (preflight and the usage logger are bash scripts), `jq`, a
  Claude account, and a GitHub login on the machine for the end-of-analysis
  push. It gives a one-line install command for Windows, macOS and Linux.

### Fixed
- **Preflight could pass with `superpowers` missing from this clone.**
  `claude plugin list` also reports installs scoped to *other* projects, and
  without `jq` the check matched any of them. It now parses the list with the
  venv's Python and accepts only a user-scoped install or one scoped to this
  repo.
- **`jq` is required, and preflight goes red without it.** Without `jq` the usage
  hook skips without a message, so logging was off with no sign of it.
- **The usage log recorded wrong values or skipped calls.**
  - `"truncated": false` was logged as `null` (jq's `false // null` is `null`), so
    the log could never show that a result was complete.
  - A response that was a JSON array crashed the hook, and that call went
    unlogged.
  - On Windows, jq ended each line with CRLF, which mixed line endings in
    pooled logs.

  All three are fixed.
- **The anti-hallucination self-check allowed comparing fold-change magnitudes
  across studies,** contradicting the statistics reference. It now says: compare
  direction and rank across studies, magnitude only within one platform and
  study, and never p-values.

## [0.2.0-alpha.1] — 2026-09-15 (internal test build, not released)

*Used only to dogfood the arc in the consumer clone; never tagged. Its changes
ship in 0.2.0-alpha.2. The version string still appears in that clone's usage
logs and in the October methodology review, so the number is not reused.*

Second dogfood harvest, carried in from the consumer clone that ran the arc end
to end (which organic carbon compounds *Alteromonas* takes up in coculture with
*Prochlorococcus*). Minor bump rather than patch: the analysis folder layout
changes, which is breaking for anyone mid-analysis — existing analyses keep
their numbered structure as git history; the new arc applies to new analyses.
Ships alongside KG `0.1.0-alpha.7` and explorer `v0.1.0-alpha.5`.

### Changed
- **Research methodology restructured from a 6-step flow into a two-phase arc:
  Plan → Run.** The Plan phase is one grounded `superpowers:brainstorming`
  conversation converging on a single `proposal.md` (question + KG entries +
  *enumerated* framing — hypothesis, approach, an explicit statistics decision,
  and a named validation set), committed once. The Run phase is three milestones
  (`methods/` → `analysis/` → `evaluation/`, one commit each) advancing through
  `co-define → do → show → explore → decide`. The old `1_question/` … `6_evaluate/`
  numbered folders are replaced by `proposal.md` + the three named milestone
  folders. Execution (KG queries, scripts) is delegated to a coding subagent
  (`superpowers:subagent-driven-development`) that returns artifacts, not
  conclusions; the main thread owns `notebook.md` and all judgment. The hard
  gates were re-lettered (GATE A–E); critical review now runs on the proposal
  and at the analysis and evaluation milestones.
- **The arc hardened by its first full dogfood.** The four places it fell short
  were fixed:
  - **The methods milestone now gets an automatic critical review whenever it
    produces a data file** later milestones consume — a parts list, a curated
    candidate set, a classification table. Such a file carries claims (substrate
    labels, confidence flags, class assignments) that every downstream number
    inherits, and later milestones read it as a trusted input, so nothing else
    re-checks it. Run on demand in the dogfood, that review found a regulatory
    protein sitting in the candidate set as a confident sugar importer, plus a
    gene count cited from the KG that was 30% high and had already reached the
    paper. A methods milestone that only produces a tested function still gets
    the review only on request.
  - **A milestone that keeps producing after its review gets a second,
    delta-only pass.** Exploration happens *after* the critic by construction —
    you ask for follow-ups, and new figures and claims land during decide. In
    the dogfood the first pass came back clean and the delta pass over what
    followed caught a figure caption citing the wrong module's number, which had
    inverted the interpretation drawn from it.
  - **Toy tests use the real data's form, and one real row is spot-run by hand.**
    A green suite proves nothing when the fixture's values are the wrong type: in
    the dogfood, 27 passing tests hid a string-vs-boolean bug that would have
    collapsed every control class the moment the scorer met a real CSV.
  - **The decide gate now checks the friction log** — every friction the notebook
    points at actually exists, and a review finding that exposed a gap the plan
    didn't anticipate is logged as friction, not only as a fix. The log tends to
    go quiet in exactly the late milestones where the lessons are most expensive.
- **The framing now states what a MISS looks like, not only a HIT.** Every
  proposal names in advance the result that would signal "no real signal" and a
  pre-registered expected-negative class that should *not* score if the signal is
  genuine — so a true null and a noise result are distinguishable. Both dogfood
  runs' only clean single-module hits were expected-negatives, which is exactly
  what let a negative be read as real rather than as a failed method. A null is a
  valid outcome.
- Pinned to the latest knowledge-graph tools (explorer v0.1.0-alpha.5, paired
  with KG 0.1.0-alpha.7) — run `uv sync` after pulling. See the explorer and KG
  release notes for what the graph can now answer; the KG's `mcp_min_version`
  moves to `0.1.0a5`, so older explorer pins fail preflight's contract check.
  **Re-running an analysis written against an earlier KG will not reproduce its
  numbers.** In release QA, re-running the carbon-sources scripts against KG
  0.1.0-alpha.7 changed three things without any error:
  - **TCDB now carries many weak homology calls.** A default
    `genes_by_ontology(ontology="tcdb")` for *Alteromonas* HOT1A3 returns 1,139
    genes, up from 427; the additions are low-identity matches (median ~32%)
    that include regulators and sensor kinases. Pass a trust filter
    (`max_tier=2` gives 435; or `min_evidence_score=`) when a transporter set
    has to mean "transporter".
  - **TCDB genes attach at different levels, and family names are descriptive.**
    Code that matches TC numbers such as `3.A.1.10` in `term_name` finds nothing
    — read the number from `term_id` instead.
  - **Experiments can gain timepoints under the same ID.** The HOT1A3 coculture
    RNA-seq experiment now has days 18 and 31 alongside day 11 (day 11 is
    unchanged); a script that did not filter on `timepoint` now pulls three
    times the rows.
  Freeze KG-derived inputs to CSV (as the methodology already requires) and
  compare before trusting a re-run. Details: `docs/release-0.2.0-alpha.1-QA.md`.
- Pinned to explorer v0.1.0-alpha.4 (superseded above in the same release).
  Fixed a result-flattening bug: queries that mix different
  `gene_derived_metrics` kinds no longer silently drop the scalar `value` column
  when converting tool output to a dataframe.

### Added
- **`critical-review` skill** — a fresh-context critic subagent that re-checks a
  claim-bearing artifact against its own files, never against the author's
  narrative. Lens matched to the milestone (interpretation-only on the proposal
  and evaluation; data-integrity + interpretation on analysis and data-emitting
  methods), findings cited by file, column, and number; the author dispositions
  each one (fixed / disputed / deferred) before the researcher sees the milestone.
- `run_cypher` added to the pre-approved KG tools — the critic uses it to
  spot-check a single claim against the raw graph.
- `ontology_term_details` (new in explorer v0.1.0-alpha.5) added to the
  pre-approved KG tools, so it runs without a permission prompt like the rest.
- `docs/release-0.2.0-alpha.1-QA.md` — the release test run in a consumer clone:
  what was checked, what passed, and what was fixed before release.
- `docs/methodology-review-2026-08.md` — what the first full dogfood showed, with
  the evidence behind each of the changes above, plus four further findings that
  occurred only once and are being watched rather than acted on.
- `docs/methodology-test-brief.md` — the brief for the next round: whether the
  four changes earn their place and whether the four watch items recur.

### Fixed
- Preflight no longer crashes on Windows when printing its success line — the
  Python check block now forces UTF-8 output so the ✓/⚠ status glyphs render on
  cp1252 consoles instead of raising `UnicodeEncodeError` after all checks pass.

## [0.1.0-alpha.2] — 2026-06-16

First update after the initial clone target, harvesting lessons from the first
two dogfood analyses (P-acquisition capacity in Prochlorococcus ecotypes;
motility regulation in an Alteromonas coculture).

### Added
- Preflight now reports which KG deployment you're connected to and warns
  (without blocking) if it isn't the production KG — so you can't unknowingly
  run an analysis against a staging or alpha database. Set `EXPECTED_KG_ROLE`
  if you mean to target a non-production KG.
- Preflight checks that the required research plugin is enabled and tells you
  how to install it if it's missing, instead of failing partway into step 1.
- Research-methodology guidance harvested from the first real analyses:
  - **Co-define each step before doing it.** The flow now opens with a
    plain-language proposal you agree to (a `co-define` phase + GATE 0), so you
    shape each step rather than reacting to finished work.
  - **Reach for the highest-level tool first** (Rule 5) — don't hand-roll or
    re-wrap analysis the package already ships (e.g. call `pathway_enrichment`
    rather than rebuilding Fisher ORA).
  - **Plain language with the researcher** (Rule 9) — no internal codes,
    step-IDs, or undefined jargon in conversation.
  - **Direction (up/down) claims need a present sign** (anti-hallucination 3.4)
    — check the all-gene log2FC sign distribution before comparing direction; a
    table can read all-positive because the sign was lost, not because biology
    went one way.
  - **Reopen path** — when a later step's data contradicts an already-locked
    earlier step, edit the lock instead of papering over it; locks are
    provisional until their data has been pulled.

### Changed
- Pinned to the latest knowledge-graph tools (explorer v0.1.0-alpha.3) — run
  `uv sync` after pulling. Adds new lookups (finding the genes and pathways a
  publication discusses) plus two fixes that bit the first dogfood:
  genome-only and metabolomics-only strains now resolve in the single-organism
  tools (e.g. `genes_by_ontology`) instead of being wrongly rejected, and gene
  lookups no longer error on genes that have no expression data.
- A typical analysis now runs without a permission prompt at nearly every step:
  the full set of read-only KG tools is pre-approved out of the box.
- A fresh clone no longer needs a manual plugin install — the research plugin is
  enabled automatically when you trust the workspace.

### Fixed
- Corrected the per-timepoint and pathway-background gene-count guidance in the
  research methodology so it points at the real data fields (counts that were
  attributed to a field name that doesn't exist).
- Usage logging no longer fails on machines without `jq` installed.
- The setup instructions use a placeholder KG address instead of a hardcoded one.

## [0.1.0-alpha.1] — 2026-06-10

Initial alpha template — clean clone target for lab testers.

### Added
- Research skills (`research-methodology` + recipes) under `.claude/skills/`,
  auto-loading on workspace trust (no plugin install).
- `.mcp.json` registering the `multiomics-kg` MCP server via `uv run` (creds via `.env`).
- `pyproject.toml` pinning the explorer to `v0.1.0-alpha.1` via git tag.
- `scripts/preflight.sh` — DOA gate: version triple, KG compatibility contract,
  Python API smoke call, and staleness check.
- Usage-logging hook writing JSONL into the repo's `usage/` (committed, attributable per fork).
- Tester onboarding `README.md`, `.env.example`, and an empty `analyses/` scaffold.
