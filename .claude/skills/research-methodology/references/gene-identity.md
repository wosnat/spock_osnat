# Gene identity rules

## Locus tags, not gene names

Gene names are ambiguous. Always:
- Resolve gene names to locus tags early (`resolve_gene`,
  `genes_by_function`)
- Report locus tags in all tables and analysis outputs
- Use gene names as labels alongside locus tags, never as the sole
  identifier

### Gene discovery tools

- By name/keyword: `resolve_gene`, `genes_by_function`
- By pathway/ontology: `search_ontology` → `genes_by_ontology`
- By homology: `search_homolog_groups` → `genes_by_homolog_group`
- By prior knowledge: start with `resolve_gene` for known names

## Paralog handling

When paralogs exist (multiple locus tags share a gene name):
- Treat each locus tag as a separate entity throughout
- Never aggregate expression data across locus tags that share
  a name without explicitly noting they are paralogs
- In tables: always include locus_tag column; add a suffix like
  "katA-1", "katA-2" when presenting results
- Use `gene_overview` on all locus tags to confirm they are
  distinct genes — except in a control-validated Plan, where its
  `significant_up_count` / `significant_down_count` are answer data: use
  `resolve_gene` or `gene_details` until the plan is approved

**Identical paralogs ("twins") in DE tables.** Near-identical copies can share
one microarray probe, and on RNA-seq the reads can be split between them, so
the table holds the same value twice or lists only one copy. `de_table_qc`
flags both per target and per table: `targets_duplicated_with_paralog`
(identical values) and `missing_targets_with_reported_paralog` (missing while
its paralog is listed); `verbose=True` names the pairs (`target_paralog_flags`).
The KG holds no probe map, so twins are an inference. Whether a paper can
tell a pair apart depends on how it measured them (probe design, how its
pipeline split reads, shared peptides), so the evidence comes from the same
paper. The rule:
- A pair duplicated in a table (same log2FC and padj) is one measurement
  there, not two — collapse it in any set-level count or test, or run the
  set-level result both ways.
- A twin missing from a significant-only or filtered table while its paralog
  is listed (`missing_targets_with_reported_paralog`) is *undefined*, not
  "not significant", only if the same paper and omics type lists both
  elsewhere — **another time point of the same experiment, or another of its
  tables** — and they are identical at every time point where both have
  rows. Name that experiment and time points when you call the cell
  undefined. A single
  identical time point is thin evidence; say so.
- Otherwise, including when no other table of that paper lists both, the
  missing twin keeps the table's own `absent_gene_means`. A pair that matches
  at some time points and differs at others in one paper is a chance tie,
  not a twin.
- Use `paralog_aware=False` (the default) on `gene_response_profile` /
  `response_matrix`. `paralog_aware=True` marks a missing gene
  `paralog_reported` whenever any ortholog-group member is listed, in any
  table — far broader than this rule — and overrides `not_responded` /
  `not_known`. The rare twin cell is set by hand, per the rule above.
*(hli light stress: coding the unlisted twin "ns" split one response into
two false clusters; PMM0815–0818 / PMM1396–1399 are identical on the phage
microarray and on the low-salinity RNA-seq.)*

See [Anti-hallucination — Paralog conflation](anti-hallucination.md#11-paralog-conflation)
for a concrete failure example.

## Ortholog cluster rules

Genes in the same ortholog cluster are NOT interchangeable:
- Ortholog clusters are for cross-organism comparison of
  *conserved function*, not for within-organism gene equivalence
- When reporting per-gene expression, use locus tags, not cluster
  membership
- If a gene has no expression data, say so — don't substitute
  a cluster-mate's data
- Group strains by ecotype from the `clade` field of `list_organisms`
  (HLI–HLIV, LLI–LLIV, …), never from the strain name. *(hli light
  stress: groups were labelled "HL-only" from strain names until the
  researcher pointed to the `clade` field.)*

See [Anti-hallucination — Ortholog cluster conflation](anti-hallucination.md#12-ortholog-cluster-conflation)
for a concrete failure example.

## Gene function claims

Gene function claims must come from `gene_overview`,
`gene_ontology_terms`, or `genes_by_function` output — not from
training data. If intrinsic knowledge disagrees with the KG
annotation, report the KG annotation and note the discrepancy.

Label anything from your own knowledge as SKILL.md Rule 3 says (`[interpretation]`
in chat and notebooks; in words in `paper.md`).
