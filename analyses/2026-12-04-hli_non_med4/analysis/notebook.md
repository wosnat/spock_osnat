# Analysis milestone — notebook

## Context

Methods approved 2026-12-06 (commit 29874f8): the hli set, comparison and marker sets, experiments, units and testable time points are frozen. The MED4 light-onset control passed (3 of 3 testable conditions), and 6 of 7 stress kinds are testable in 8 target stress units against 6 not-stress units.

**Scope agreed with the researcher (2026-12-06):**
1. **The test (prediction 1):** hli up or down in every testable target unit, with Benjamini–Hochberg correction; the call for each stress kind; the decision rule step by step, including the stress vs not-stress Fisher test if reached; per-strain results beside it.
2. **Sensitivity checks** (none changes a call; each flags):
   - MIT9313 array universe (2,241) for the 4 significant-only units (M7);
   - single gene block;
   - kind-B genes added;
   - identical non-neighbour copies counted once;
   - NATL2A darkness from the axenic experiment.
3. **Beside each hli up call:** ribosomal proteins down in the same unit, yes or no (M8).
4. **Described part, no p-values:** gene scores; Prochlorococcus-only vs shared against the genome's own difference; one heatmap per ortholog group; gene categories.
5. **Main heatmap:** every hli gene × unit, with a band for the unit calls of hli and the comparison sets.
6. **MED4** beside everything as "reference, already seen"; Synechococcus as rows in the 4 shared-group heatmaps only.

**Order:** items 1–3 (phase A) are computed and committed first, so the test's answer is fixed before the gene-level description (phase B) is built. Comparison with the earlier MED4 analysis and with other KG studies, and the final reading, are left to evaluation.
