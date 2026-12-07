# Evaluation milestone — notebook

## Context

Analysis approved 2026-12-07 (commit b0c8bca). Test reading: broad response, stress selectivity not shown (Fisher p = 0.12). Description: Prochlorococcus-specific hli genes changed more often than conserved ones.

**Scope agreed with the researcher (2026-12-07, A10):**
1. Final reading: each finding labelled *tested as planned* or *exploratory* (checked against `decisions_log.md`), caveats in their own section.
2. Comparison with KG studies that discuss hli: per finding, agrees / disagrees / can't tell, with the reason; consistency (same data) vs independent evidence named as such; every linked gene listed, including those that disagree.
3. What the non-MED4 results add to the earlier MED4 analysis (`analyses/2026-11-16-hli_light_stress`): for each of its conclusions about hli, does the evidence here strengthen, weaken or extend it (A11)? Includes its responder / quiet split, translated into conserved vs Prochlorococcus-specific.
4. Abstract and Discussion in plain style (reason → action → result), then a fresh critic.

## What I did

## Results

## Surprises

## Decisions

## Decide-gate checklist

### Working notes (not yet reviewed)
- **External source used (A13):** Biller et al. 2018 PDF and Table S4A, at `multiomics_biocypher_kg/data/Prochlorococcus/papers_and_supp/Biller 2018` (researcher-provided; from the paper, not the KG). Controls were lit at 36, 40 and 48 h (expected sunrise at 35 h; 13:11 cycle with simulated dawn and dusk). 37 of 38 hli genes are periodic in cocultured L:D controls; 11 in co-cultured extended darkness.
- **Exploration C1–C5:** `evaluation/data/explore_*.csv`, Fig. E1.
- **MED4 verdicts:** `evaluation/data/med4_verdicts.csv` (main thread), Fig. E2. After A13: 10 strengthened, 3 extended, 1 weakened, 17 can't tell.
- **Literature (Task A):** `evaluation/data/literature_comparison.csv`. Most findings have no KG statement. Where one exists, it comes from the source study (consistency, not independent support).
