# Statistical rigor

## What the KG provides

- log2FC and padj as each source study computed them (DESeq2, Rockhopper,
  Goldenspike, …) — per-study statistics; never combine or compare p-values
  across studies
- Precomputed summary counts (gene counts, significant counts)

## What you must compute in scripts

- Enrichment: call `pathway_enrichment` (KG terms over DE results),
  `gene_set_enrichment` (your own gene sets over DE results; protocol
  below) or `cluster_enrichment` (clusters), choosing their `background`;
  the primitives below are for anything the tools don't cover
- Multiple testing correction when comparing across conditions
- Effect size reporting (not just significance)
- Volcano plots and heatmaps (row order by meaning — [figures-and-reports.md](figures-and-reports.md))

### Enrichment: background set construction

This section owns the *methodology* — which background to use and why.
For the *computation* — the enrichment building blocks the explorer
ships (`de_enrichment_inputs`, `cluster_enrichment_inputs`, `fisher_ora`,
`signed_enrichment_score`, `EnrichmentResult`) and worked recipes — read
`docs://analysis/enrichment`. Use those rather than reimplementing the
Fisher math by hand.

The background set is the universe of genes that *could* have been
detected. Getting this wrong inflates or deflates enrichment
p-values — it's the most common enrichment error.

**Which background to use depends on the question:**

| Question | Background set | How to get it |
|----------|---------------|---------------|
| "Are nitrogen-responsive genes enriched for GO term X?" | All genes tested in the experiment | `differential_expression_by_gene(organism=..., experiment_ids=[...], limit=None)` — use all returned locus tags, not just significant ones |
| "Are genes in cluster Y enriched for function X?" | All genes in the organism's genome | `genes_by_function("*", organism=..., limit=None)` — returns all annotated genes |
| "Is ontology term X over-represented in my gene set?" | All genes with any annotation in that ontology | `background="annotated"` in the enrichment tools; by hand, `genes_by_ontology(ontology=..., term_ids=[<root>], organism=..., max_gene_set_size=None, limit=None)` — the default size cap drops a root term |

**Common mistakes:**
- Using only significant genes as background (guarantees
  inflated enrichment)
- Using the whole genome when only a subset was measured
  (e.g., proteomics covers fewer genes than RNA-seq)
- Not filtering background to the same organism as the test set
- Forgetting that `differential_expression_by_gene` returns only
  genes with DE edges — genes with no expression data at all are
  not in the background

**Worked example (Fisher's exact):**

Suppose 800 MED4 genes were tested in experiment E1. Of these,
120 are significantly upregulated. Of the 800 total, 40 are
annotated to GO term "response to oxidative stress". Of the 120
significant genes, 12 have this annotation.

```
                  In GO term    Not in GO term
Significant          12              108         = 120
Not significant      28              652         = 680
                     40              760         = 800

Fisher's exact test on this 2×2 table.
Expected: 120 × 40/800 = 6.0
Observed: 12 → enrichment ratio = 2.0×
```

Report: "response to oxidative stress" enriched 2.0-fold among
upregulated genes (Fisher's exact p = X, BH-corrected q = Y,
12/40 annotated genes significant vs 6.0 expected).

Always report: fold enrichment, raw p-value, corrected q-value,
counts (k/K from n/N), and the background set definition.

### ORA of your own gene set (protocol)

Asking "is my gene set (a paper's list, a function, the controls) over-
represented among the genes that changed?" across DE tables. Use
`gene_set_enrichment` (`docs://tools/gene_set_enrichment`,
`docs://analysis/enrichment`); it shares `pathway_enrichment`'s backgrounds,
test and envelope. Settle every choice below in the Plan, before results.

- **Tables first.** Choose `experiment_ids` with `de_table_qc` (caveats,
  scope, sign). One test is one experiment × time point × direction × set.
- **Background** (`background='auto'`, each row's `background_mode`): a full
  table tests against its listed genes. A significant-only or filtered table
  tests against the genome, which assumes every unlisted gene was measured
  and not significant — label those tests approximate. An up-only table has
  no testable down direction; a top-N or expression-filtered table is
  described, not tested.
- **Correction family** (`p_adjust_across`): the default `'tables'` corrects
  each set across every table, time point and direction in the call. The
  family is the call's `experiment_ids`, so fix that list in the plan;
  adding a table changes every `p_adjust`. State the family in Methods.
- **Controls, outside the family:** a positive and a negative control set
  tested identically, and size-matched random sets drawn from the same
  background (about 5% should come out enriched; far more means the test
  is anti-conservative there). Run them as separate calls so they don't
  enter the target set's family.
- **Flags, thresholds set in advance:** too few genes changed in a direction
  to test (report the set's gene-level calls instead); a genome-wide
  response (a large share of the genome changed, where a real partial
  response can miss significance — show the set's share next to the
  genome's); `not_found_genes` / `empty_gene_sets` reported, never dropped.
- **Near-identical paralogs** in the set are not independent, so the
  p-value overstates the evidence; show a count per ortholog group next to
  the gene-level test ([gene-identity.md](gene-identity.md#paralog-handling)).
- **What counts as a finding.** Time points are not independent replicates:
  per experiment, report "enriched at k of n time points" and one call per
  direction (smallest time-point p × number of testable time points, then
  BH across experiments within the set). Across studies compare calls, not
  p-values. A finding names its experiments, direction and flags.
- **Report** per test: k/K from n/N, fold enrichment, p, `p_adjust` and its
  family, `background_mode`, flags. Aggregates, random sets and thresholds
  like "too few" are the analysis's own code (the tool leaves them out).
*(hli light stress: the protocol above, run with `fisher_ora` before the
tool existed; the tool reproduces its backgrounds on all 1,284 tests.)*

## Worked examples for formulas

Every formula in the proposal or a methods module must include at least one worked example
with concrete numbers showing input → computation → output.

Shorthand like "reference direction as expected sign" is not
sufficient — a researcher must be able to verify the formula
produces the expected result by reading the example. If there are
edge cases (e.g., what happens when a gene is not significant?),
include an example for those too.

## What to flag

- Studies without adjusted p-values: report as fold-change only, unless
  the study marked significance (see the wording below)
- Borderline significance (padj near 0.05)
- Duplicate KG entries for the same gene/condition (different
  contrasts — investigate, don't cherry-pick)
- Small sample sizes or missing replicates
- Conflation of paralogs or orthologs in aggregated results

## Strength of language vs strength of evidence

- padj < 0.001: "strongly significant" / "highly significant"
- padj < 0.01: "significant"
- padj < 0.05: "nominally significant" or "borderline significant"
- padj = 0.05: "at the conventional threshold" — flag explicitly
- No padj because the study ran no test: "fold-change of X (no statistical
  test available)"
- No padj because the paper marked significance with asterisks
  (`fold_change_provenance` has `adjusted_p_value_is_significance_mark`): the
  study did test. A marked gene: "significant in the source study (q < 0.01,
  its `**` mark); no p-value reported", with the bound from
  `adjusted_p_value_below`, or the paper's legend when the mark has no bound.
  An unmarked gene: "not marked in the source study", never "not significant
  (padj = 1)". Read the provenance before writing either sentence.
- Never write "consistent with [mechanism]" for data without
  statistical support — use "suggestive of" or "potentially
  related to"

## Cross-experiment comparison caveats

- Compare direction (up/down) and rank across platforms, not
  magnitude
- Compare log2FC magnitudes only within the same platform and study
- When presenting cross-experiment tables, include a platform
  column and note the caveat
- Use `gene_response_profile` rank fields (comparable across
  platforms) instead of raw fold changes for cross-study comparisons
- Expression data from different platforms (microarray, RNA-seq)
  or different statistical tests (Goldenspike, Rockhopper, DESeq2)
  are NOT directly comparable
- Never compare p-values across studies — designs, sample sizes and
  power differ. Use direction and rough magnitude, with the caveat

## Cross-omics comparison (RNA vs protein)

RNA-seq and proteomics measure different molecular layers. Expect
discordance — it is biologically real, not an error:

- **Direction agreement** is the primary comparison metric. Report
  the fraction of genes where RNA and protein change in the same
  direction.
- **Magnitude comparison** across omics is not meaningful. RNA
  log2FC and protein log2FC have different dynamic ranges,
  detection limits, and noise profiles.
- **Expected discordance rate:** Literature reports 40-60%
  directional agreement between mRNA and protein for differentially
  expressed genes. Agreement above 60% is notable; below 40%
  warrants investigation of technical factors.
- **Sources of genuine discordance:** post-transcriptional
  regulation, protein stability differences, translational
  control, different temporal dynamics (mRNA changes precede
  protein changes).
- **Reporting format:** "Of N genes with both RNA and protein DE
  data, X (Y%) show concordant direction. Z genes show discordant
  regulation (RNA up / protein down or vice versa)." List the
  discordant genes — they are often the most biologically
  interesting.
- **Do not** dismiss discordant genes as noise. Flag them for
  follow-up: post-transcriptional regulation is a real and
  important biological signal in this system.

Summary statistics come from scripts over complete data — see
[anti-hallucination.md 3.2](anti-hallucination.md#32-fabricated-summary-statistics).
