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

Versions at the time of writing: explorer `main` @ `3b79e91`, replies at
`2701235f` (→ v0.1.0-alpha.7),
KG `main` @ `90e3652d`, replies at `4d813be3` (→ kg-0.1.0-alpha.10), template 0.2.0-alpha.2 +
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
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** backlog 2e.1 (L), not alpha.7. Option B: a sibling `gene_set_enrichment` on `pathway_enrichment`'s table-scope background code, with per experiment × time point results, one BH family per set stated in the output, and the untestable / approximate flags. Most of `pathway_enrichment`'s ontology parameters don't apply to a custom set, so a mode on it would read differently per mode. Until then, `de_enrichment_inputs` + `fisher_ora` with a custom `term2gene` remains the route.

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
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** backlog, folded into 2d.6 (identical-value pairs from `de_table_qc`'s `duplicated` hint). Not alpha.7: the mode has to define what "identical" means across time points and how a collapsed pair reads in `gene_set_compare` counts, which needs a short spec. Default stays `paralog_aware=False`; whether `'identical'` becomes the default is decided with the spec. Keep the skill's recode until it ships (R6).

### E3. `exclude_low_signal` on `response_matrix`

- **Problem.** `differential_expression_by_gene`, `_by_ortholog` and
  `gene_response_profile` take it; `response_matrix` doesn't, so the skill says
  to drop whole experiments with `fold_change_inflated_at_low_counts`.
- **Proposal.** Pass it through.
- **Decide.** In alpha.7? (Small.)
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** done for alpha.7. `response_matrix(..., exclude_low_signal=True)` and `gene_set_compare(..., exclude_low_signal=True)` forward it to `gene_response_profile`, with or without `group_map`. A dropped low-signal cell reads `not_known` (the gene is in the table, its fold change isn't trusted), not `down`. Documented in `docs://analysis/expression`; CHANGELOG under Added. R6 can drop the "leave the experiment out" advice.

### E4. Which field a text match hit

- **Problem.** `genes_by_function` searches gene name, product and description
  together; "found by name" vs "by product" needs Cypher or post-filtering.
- **Evidence.** hli gaps log (plan).
- **Proposal.** A `matched_fields` list on each row.
- **Decide.** Priority.
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** already on the backlog as 2d.3 (M; `matched_fields` per row + `by_matched_field` rollup, attributed post-hoc because the full-text index scores fields together). Not alpha.7.

### E5. `gene_ontology_terms(mode='rollup')` needs `level`

- **Problem.** It raises `ValueError` without `level`. Logged as friction in hli.
- **Proposal.** Default a level, or keep the error and have it suggest one.
- **Decide.** Which.
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** done (commit `caf87afe`, alpha.7): no default level, because a sensible level differs per ontology and a silent default would hide the choice. The `ValueError` now names the ontology's level range (e.g. `kegg` 0–3, flat ontologies 0), or for several ontologies points at `ontology_landscape()` / `docs://ontologies/{key}`, and suggests `mode='leaf'`.

### E6. Script-breaking changes under Breaking

- **Problem.** alpha.7's Breaking section lists the other-organism `ValueError`
  and the cyanophage names. `gene_response_profile` row order, exact strain
  matching and omitted null rank fields in MCP output are under
  Changed/Fixed, but each can change a script's output. The 0.2.0-alpha.2 QA
  asked for the same.
- **Proposal.** Add a line each under Breaking, or a short "may change your
  output" list.
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** done for alpha.7. Breaking now ends with a "May change your script's output" list: `gene_response_profile` breadth row order, exact strain matching, MCP profile rows omitting non-applicable rank / log2FC fields, and `evidence=['curated']` returning fewer annotations (UniProt no longer curated). The Upgrading line points at it.

### E7. Is this KO valid in KEGG? (from K4)

- **Problem.** A KO node exists only when some gene carries it, so a KO that is
  absent from the KG may be a typo or a real KO that no genome in the KG
  carries. The difference matters for "strain X lacks enzyme Y". The KG keeps
  KEGG's full KO list (`cache/data/kegg/raw/list_ko.txt`), but outside the graph.
- **Options (for the explorer to decide):**
  - **A. In the explorer:** ship the KO list with the package (or fetch it
    once) and answer in `search_ontology` / `not_found` as "valid in KEGG, no
    gene in the KG".
  - **B. In the graph:** the KG publishes the list as a small `Schema_info`
    artifact and the explorer reads it.
- **Decide.** Which; the KG publishes it for B on request.
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** backlog 2e.4 (M), not alpha.7. Leaning B (a small `Schema_info` artifact), so the list is versioned with the KG's own KEGG release rather than with the package. Not requested yet; we'll ask the KG side when 2e.4 is scheduled.

### E8. Docs pages behind the alpha.10 annotation changes (from K5, K6)

- **Problem.** `analysis/annotation_evidence.md` ("Live state") still lists
  `uniprot` as a curated source. In alpha.10 `curated` means NCBI or Cyanorak
  only, and UniProt-only annotations read `family_inferred` (Pfam: `signature`).
  Nothing says that no Swiss-Prot entry is loaded (every `Protein` reads
  `is_reviewed = 'not reviewed'`), or that a missing `transmembrane_regions` /
  `protein_id` means "not annotated" (Cyanorak-only genes have no RefSeq protein,
  so no UniProt join).
- **Proposal.** Update `annotation_evidence.md`; a line in `guide/concepts.md`
  on what absence of `transmembrane_regions` / `protein_id` means; point at
  TCDB (`Gene_has_tcdb_family`) for transport substrates over GO MF.
- **Decide.** In alpha.7 (docs only; must match the KG it ships with).
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** done for alpha.7, against the rebuilt KG (built 2026-12-01T21:41Z, absorbed in `7fa1a6d3`). `annotation_evidence.md` (ladder table and "Live state") and the GO BP / MF / CC, EC and Pfam ontology pages say `curated` = NCBI or Cyanorak, with UniProt-only edges reading `family_inferred` (Pfam: `signature`). A new `kg_claims` lint entry fails if a UniProt-only edge ever reads `curated` again. `guide/concepts.md` (Protein) adds: no Swiss-Prot loaded (every Protein `is_reviewed = 'not reviewed'`); a null `protein_id` = Cyanorak-only gene; a null `transmembrane_regions` (most genes: only ~10k of 330k carry one) = not annotated, not "no helix"; TCDB over GO MF for transport substrates. CHANGELOG KG-data list carries the UniProt change.

### E9. `adjusted_p_value` that is a placeholder (from K2)

- **Problem.** In 23 experiments from 8 papers the source table marks
  significance with asterisks and has no p-values, so the KG stores a
  placeholder: 0.01, 0.05 or **0.1** on marked genes (by paper) and 1.0 on the
  rest. A script that filters `padj < 0.05` drops every significant gene in
  Biller 2016, Biller 2018 and Fang 2019 (placeholder 0.1) without error, and
  the single-`*` genes in Tolonen 2006 / Thompson 2011 read 1.0. The only
  signal today is a `data_notes` sentence.
- **Evidence.** Checked on the rebuilt KG 2026-12-02: 23 experiments, 9
  distinct notes; values per paper as above.
- **Options (for the explorer to decide):**
  - **A. A warning on DE results** (`differential_expression_by_gene`,
    `gene_response_profile`, `de_table_qc`) naming the experiments whose
    `adjusted_p_value` is a placeholder, like the caveat warnings. Needs a
    structured marker from the KG (K9), not a parse of `data_notes`.
  - **B. Return `padj = null`** for those experiments (the significance call
    stays in `significant` / `expression_status`). Safer, but breaking.
- Either way, a line in `analysis/expression.md`.
- **Decide.** Which; in alpha.7 if K9 lands in alpha.10.
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** doc part done for alpha.7. `docs://analysis/expression` (Caveats vs provenance) explains the placeholder (0.01 / 0.05 / 0.1 on marked genes, 1.0 on the rest; checked live: the 23 experiments carry exactly those). It says to filter on `significant` / `expression_status`, never `adjusted_p_value`, and not to rank by it. The structured warning is backlog 2e.3, blocked on K9; option A preferred (B is breaking). If K9 lands in alpha.10, the warning can follow in alpha.7 or alpha.8.

### E10. `fold_change_provenance` surfaced like the caveats (from K3)

- **Problem.** `de_table_qc` returns `caveat_descriptions` and DE results carry a
  caveat `warnings` line, but `fold_change_provenance` gets neither. 12
  experiments carry `significance_rule_differs_from_paper` (Pandhal 2007 ×2,
  Coe 2024 ×2, the extended light/dark preprint ×2, Biller 2017 ×2, Doré 2021,
  syn9 infection ×3): the KG's significant set is not the paper's, so a
  significant count compared against the paper disagrees.
- **Proposal.** `provenance_descriptions` in `de_table_qc`, and a warning line
  for the provenance values that change what `significant` means
  (`significance_rule_differs_from_paper`, `sign_reversed_by_kg`, …; the KG's
  vocabulary descriptions say which).
- **Decide.** In alpha.7?
- **Explorer reply (2026-12-02, explorer `main` @ `2701235f`):** prose done for alpha.7 (`docs://analysis/expression`: `significance_rule_differs_from_paper` means the significant set is the KG's, so compare counts with the paper's own list). `provenance_descriptions` in `de_table_qc` plus a warning line is backlog 2e.2 (M), not alpha.7. It touches every layer of `de_table_qc` and the DE warnings, so it gets a short spec.

## KG

### K1. Growth phase of the control arm

- **Problem.** Per-time-point `growth_phase` describes the treatment arm only;
  the control arm's state (e.g. dying axenic MED4 in the 2025 coculture) is in
  `design_notes` free text.
- **Status.** On the KG backlog (commit `2975112f`).
- **KG reply (2026-12-02, KG `main` @ `4d813be3`):** closed without a new field (commit `f5bc051d`, backlog item
  checked off 2026-11-30). `design_notes` is required on every `baseline` /
  `mixed` experiment and is in `experimentFullText`; all 28 name the control
  arm's sampling time and growth phase (Weissberg 2025: day-14 axenic control,
  dying). The validator now warns when one names no `growth_phase` term. A
  filterable field would only add exact filtering over 28 experiments; reopen
  if an analysis needs to filter on it.

### K2. Tolonen 2006: list-based significance

- **Problem.** padj is only 0.01 or 1 and does not track |log2FC|; ntcA at
  |log2FC| rank 6 is `not_significant`. The experiments carry no caveat.
- **Proposal.** `significance_rule_differs_from_paper` or a new caveat, plus a
  `data_notes` line.
- **KG reply (2026-12-02, KG `main` @ `4d813be3`):** `data_notes` added; no provenance tag, because the KG call
  *is* the paper's rule. The paper defines DE as Goldenspike q < 0.01 (`**` in
  its tables), and the KG reproduces its counts (MIT9313 on urea: 69 genes, as
  in Fig. 5). Significance in this paper comes from Goldenspike q-values, not
  from fold change, so a large |log2FC| can be not significant: MED4 ntcA
  (PMM0246) on urea, log2FC −2.27 at rank 6, has no asterisk in the source
  table, i.e. q ≥ 0.05. ntcA is significant at 6, 12 and 24 h of N deprivation.
  The real defect was `adjusted_p_value`: the table has no q-values, so the KG
  stored a stand-in, 0.01 on `**` and 1.0 on everything else, *including* the
  single-`*` genes (0.01 < q < 0.05). The same stand-in is used in 8 papers
  (Tolonen 2006, Thompson 2011, Steglich 2006, Lindell 2007, Biller 2016,
  Biller 2018, Coe 2024, Fang 2019). All 23 of their experiments now say so in
  `data_notes`: filter on `significant` / `expression_status`, never on
  `adjusted_p_value`. In Thompson 2011, `*` also means q < 0.01 (with a
  fold change below 2).
- **Checked (2026-12-02, rebuilt KG):** all 23 notes present. The placeholder
  for a marked gene is not always 0.01: 0.05 in Steglich 2006 and Lindell 2007,
  0.1 in Biller 2016, Biller 2018 and Fang 2019. → E9, K9.

### K3. Pandhal 2007 HL vs LL proteomics: 6 significant vs ~15 in the paper

- **Problem.** The table description says about 15; the KG holds 6. No caveat.
- **Proposal.** Check against the paper; caveat or `data_notes`.
- **KG reply (2026-12-02, KG `main` @ `4d813be3`):** already flagged. Both Pandhal experiments carry
  `fold_change_provenance: [significance_rule_differs_from_paper,
  computed_by_kg]`. That is a separate list from `data_caveats`, which stays
  `[]` because the published data has no problem; the KG's call differs.
  `table_scope_detail` says why. The paper calls ~15 proteins using ratio
  bounds, p-value, error factor, peptide count and a ProQuant re-analysis; the
  KG applies only absolute log2FC ≥ 0.322 and p < 0.05, which marks 6 (HL vs
  LL) and 10 (ML vs LL). Read the paper for its own list. Suggest the skill
  read `fold_change_provenance` alongside `data_caveats`.
- **Checked (2026-12-02, rebuilt KG):** confirmed; 12 experiments carry
  `significance_rule_differs_from_paper`, not only Pandhal's two. → E10, R10.

### K4. KEGG-valid KOs missing from the KG

- **Problem.** The KG holds a KO only when a gene carries it. ArgZ (K27545,
  K27542), tnaA (K01667), tpl (K01668), PAL (K10775) are absent, so whole routes
  can't be assessed, and "KO not in KG" can't be told from a typo.
- **Evidence.** aa_utilization gaps log: 46 of 110 catalogue KOs; rechecked
  2026-12-01 for these five.
- **Proposal.** Load the full KO list (no genes needed), or a flag on a lookup
  saying "valid in KEGG, no gene in the KG".
- **KG reply (2026-12-02, KG `main` @ `4d813be3`):** confirmed absent by design: a KO node exists only when some
  gene carries it. The five differ:
  - **tnaA (K01667), tpl (K01668), PAL (K10775):** no gene in any of the 118
    genomes carries the KO, the EC or the product name, so absence of a gene is
    real as far as these annotations go.
  - **ArgZ (K27545 / K27542):** the genes exist. BP-1 `tll0507` and PCC 7002
    `SYNPCC7002_A0271` are named `argZ` with EC 4.3.1.12, but carry no KO,
    because eggNOG (our only KO source) predates these KOs. A KofamScan run
    would add them; not in alpha.10.
  - **Full KO list:** not loading ~27K gene-less KO nodes into the ontology,
    because they would inflate `KeggTerm` listings and enrichment universes. For
    "typo vs valid KO" the KG keeps KEGG's full list in step 6
    (`cache/data/kegg/raw/list_ko.txt`, not in the graph). A
    `kegg_ko_exists`-style lookup belongs in the explorer, or as a small
    `Schema_info` artifact if the explorer wants it in the graph. Explorer's call;
    say which and the KG will publish it.

### K5. hli annotation gaps

- PMM0815 and PMM1396 have no `protein_id` (twin copies sharing one UniProt
  entry?). TX50_RS09730 has no GO/Pfam/InterPro; PF31213 has no descriptive
  name; PMM0816/PMM1397 show 0 TM regions where 16 of 23 hli have one.
- **KG reply (2026-12-02, KG `main` @ `4d813be3`):**
  - **PMM0815 / PMM1396 `protein_id`:** expected. These are 42-amino-acid
    ORFs only Cyanorak calls; NCBI's annotation does not, so there is no RefSeq
    protein to name. They are among the 3,837 Cyanorak-only genes. Both
    carry a sequence (`sequence_source = 'cyanorak'`), Cyanorak coordinates and
    `Gene_encodes_protein` → `uniprot:Q7TTK4` (one UniProt entry for the
    identical twins). Numbering: PMM0815 = hli19, PMM1396 = hli9 (in
    `all_identifiers`).
  - **TX50_RS09730** (56 aa, "possible high light inducible protein"): real.
    InterProScan 6 / InterPro 111.0 finds no match in any member database,
    HliA Pfam included, so it has no Pfam, InterPro or InterPro-derived GO. Its
    function comes only from Cyanorak (role, TIGR role) and eggNOG (COG).
  - **PF31213:** fixed in alpha.10. It is named "High light-inducible protein
    HliA" (`short_name` HliA, 498 genes); 1,871 Pfam nodes had been named only
    by accession.
  - **TM regions:** `transmembrane_regions` is UniProt's Phobius feature joined
    through the RefSeq protein. For PMM0816 / PMM1397 (Q7TTI0, 86 aa) UniProt
    itself has no TM feature, so this is upstream, not a KG drop. For PMM0815 /
    PMM1396 UniProt has one (Q7TTK4, 20..38), but the gene-level merge joins
    UniProt on `protein_id`, which they lack. Treat `transmembrane_regions`
    absence as "not annotated", not "no helix". A KG-side TM predictor run on
    every protein would fix both; it is not on the KG backlog yet, so say if an
    analysis needs it.

### K6. Curated GO "branched-chain amino acid transporter" on urea transporters

- MED4 urtC/urtE (PMM0972/PMM0974) carry go:0015658 (curated) but are urea
  porters (TCDB 3.A.1.4). Check the source of the curation.
- **KG reply (2026-12-02, KG `main` @ `4d813be3`):** fixed in alpha.10; the cause was wider. The term comes from
  UniProt, which the KG counted as a curated source. But every UniProt entry
  the KG loads is unreviewed TrEMBL, whose GO is assigned automatically (urt
  proteins share the LivM / LivF-like branched-chain transporter signatures,
  which InterProScan also hits). UniProt is no
  longer a curated source: UniProt-only annotations read `family_inferred`
  (Pfam: `signature`), and 142,813 gene annotation edges moved off `curated`
  (EC 47,783, Pfam 35,534, GO MF 26,915 / CC 16,487 / BP 16,094). urtC / urtE
  now read `family_inferred` for go:0015658. `curated` now means NCBI or
  Cyanorak only. For the urea call use `Gene_has_tcdb_family` (urtA →
  3.A.1.4.4, the urea porter).
  The check also found that **no Swiss-Prot entry is loaded** (the UniProt
  download asks for `reviewed:false`). MED4 has 382 reviewed entries, none in the
  KG; e.g. psbA PMM0223 / Q7V365 has no `Protein` node. Every `Protein` reads
  `is_reviewed = 'not reviewed'`. This is a known issue in the alpha.10 changelog;
  the fix (load both, let reviewed entries read curated) comes in a later
  release.

### K7. Zinser 2009 clusters (unverified since the rebuild)

- Cluster sizes summed to 1697 vs `total_gene_count` 1756. The KG has since
  fixed cluster gene counts (`c74c294d`) and the peak text; recheck.
- **KG reply (2026-12-02, KG `main` @ `4d813be3`):** rechecked on the current build: Zinser 2009
  `med4_diel_clusters` `total_gene_count` 1,697 = sum of `member_count` over its
  18 clusters (1,697). The 59 dropped rows were RNA probes and an intergenic
  region that resolve to no gene. Peak times are now Table 1 clock hours (h = 0
  is midnight), all 16 periodic clusters carry one, and cluster 1 membership
  matches Table S1. hli `22_explore_diel_figs.py` needs the new wording (see
  Analyses). Side note: the two Coe 2024 analyses read 2,029 distinct genes vs
  2,030 summed members, so one gene sits in two clusters; it is distinct-count
  vs membership, not an error.

### K8. Release metadata

- `kg_release_info` returns an empty `release_notes_url` and null
  `release_highlights` on the dev build; check they are filled in the release.
- **KG reply (2026-12-02, KG `main` @ `4d813be3`):** expected on dev (`version = 0.0.0-dev`). `/release-kg` stamps
  both at release time: `release_notes_url` = the tag's GitHub Release, and
  `release_highlights` / `release_breaking` are extracted from the CHANGELOG
  section and checked by the release's verify step (non-empty highlights). The
  alpha.10 CHANGELOG has 5 Highlights and 6 Breaking bullets ready. Recheck on
  the staged build at release.

### K9. A structured marker for placeholder p-values (for E9)

- **Problem.** The 23 placeholder-`adjusted_p_value` experiments say so only in
  `data_notes` free text, which the explorer can't act on reliably.
- **Proposal.** A `fold_change_provenance` value (e.g.
  `adjusted_p_value_is_a_significance_mark`) with a vocabulary description, or
  a field holding the placeholder value. Unlike K2's declined tag, this one
  marks a value that is not what its name says.
- **Decide.** In alpha.10? E9 depends on it.

### K10. The build stamp names a commit the data doesn't match

- **Problem.** The rebuilt local KG reports `git_sha_short = de785500`, which
  does not contain `4d813be3`, yet its data has `4d813be3`'s changes (the 23
  notes, UniProt off `curated`): it was built from uncommitted files. A
  release built that way can't be traced to its source.
- **Proposal.** `/release-kg` refuses to stamp a build from a dirty tree, or
  stamps it `-dirty`.
- **Decide.** Before the alpha.10 build.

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
- **Done for E3 (2026-12-02, explorer `2701235f`):** the skill and changelog now
  pass `exclude_low_signal=True` to `response_matrix`. The `paralog_reported`
  recode stays until E2 ships.

### R10. Research rules from the KG replies (K2, K3, K5, K6)

What a field means goes to the explorer's docs (E8, E9, E10); the skill keeps
only the research rule and points there. Short additions, in this release:

- **`anti-hallucination.md` §3.4:** read `fold_change_provenance` with the
  caveats. `significance_rule_differs_from_paper` → a significant count or list
  is the KG's, not the paper's; compare with the paper's own list. A
  `data_notes` line saying `adjusted_p_value` is a placeholder → never filter,
  rank or word strength by it (the padj scale in `statistical-rigor.md` does not
  apply).
- **§4.2 (absence):** a missing `transmembrane_regions`, `protein_id` or
  `is_reviewed` value is "not annotated", not a property of the protein.
- **`kg-coder` manifest:** record `data_notes` lines about `adjusted_p_value`
  next to the caveat warnings.
- Shrink to a pointer once E9 / E10 ship.
- **Update (2026-12-02):** the explorer's docs now explain all of this (E8,
  and the prose parts of E9 and E10, in `docs://analysis/expression` and
  `guide/concepts.md`). R10 can be one line per rule, pointing there.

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
   Check `release_notes_url` / `release_highlights` are filled (K8) and
   `git_sha_short` is the tag's commit (K10).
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
