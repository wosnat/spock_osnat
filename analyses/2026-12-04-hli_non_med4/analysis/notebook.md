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

## What I did

- **Phase A** (scripts 01–05, report `reports/test.html`): the hli set-level test per time point and direction via `gene_set_enrichment` (same selection as methods script 11), then Simes → Simes → BH (target family, 18 units each way; MED4 family, 12 up / 11 down). Kind calls; the decision rule; sensitivity checks a–e; ribosomal-down beside each up call (M8). Committed before phase B (51a829f).
- **Phase A reviews** (researcher's request): a fresh code reviewer and a fresh critic each reproduced every unit call and the Fisher p. The fixes (check a restricted to phosphorus, fragility block, caveats, NATL2A control light state, code notes) left the calls and reading unchanged (f36e8e6). Decisions A2 and A3.
- **Phase B** (scripts 06–09, report `reports/description.html`, 23 figures): gene calls, gene × unit cells, scores, Prochlorococcus-only vs shared against the genome, categories, heatmaps. Reviewed the same way; fixes left every value unchanged.

## Results

### Prediction 1 (tested as planned) `[KG]`

| Step | Outcome |
|---|---|
| 1. Kinds testable | 6 of 7 (DNA damage removed by marker rule) |
| 2. Kinds up | 4: darkness (NATL2A), nitrogen (MIT9313), plastic (MIT9312, NATL2A), salt (AS9601) |
| 3. ≥ half? | 4 ≥ 3: yes |
| 4a. Not-stress units testable | 6 (≥ 3) |
| 4b. Fisher, stress vs not stress | [[5,3],[1,5]], OR 8.33, one-sided p = 0.121 |
| **Reading** | **broad response, stress selectivity not shown** |

Target unit calls (q up / q down):

| Unit | Class | q up | q down | Call |
|---|---|---|---|---|
| AS9601_salt | stress | 2.87e-4 | 1 | up |
| MIT9312_plastic | stress | 2.88e-9 | 1 | up |
| MIT9313_nitrogen | stress | 3.12e-8 | 1 | up |
| NATL2A_plastic | stress | 1.23e-3 | 1 | up |
| NATL2A_darkness | stress | 1.19e-13 | 1.58e-9 | up, mixed |
| MIT9313_iron | stress | 0.433 | 1 | not up |
| MIT9313_phosphorus | stress | 1 | 1 | not up |
| NATL1A_salt | stress | 1 | 1 | not up |
| MIT9313_N_source | not stress | 1.59e-9 | — | up |
| MIT9313_coculture_low_density | not stress | 1 | 0.0466 | down (near threshold) |
| MIT9301 freeliving vs biofilm | not stress | 0.199 | 0.0968 | not up |
| MIT9303_chitosan | not stress | 1 | 0.0968 | not up |
| MIT9313_chitosan | not stress | 1 | 1 | not up |
| MIT9313_vDOM | not stress | 0.453 | 1 | not up |
| MIT9313_coculture_high_density | unclear | 9.68e-4 | not testable | up (lost under block check) |
| NATL2A_dark_tolerant_line | unclear | 3.52e-3 | 5.05e-6 | up, mixed |
| MIT9312_elevated_CO2 | unclear | — | 7.4e-8 | down |
| MIT9313_iron_readded | unclear | — | 2.9e-4 | down |
| NATL2A_coculture | unclear | — | 1.98e-37 | down |

**Fragility (exploratory, not part of the rule):**
- The only not-stress up unit is MIT9313_N_source, carried by urea. Without it, p = 0.028; with one more stress unit up, p = 0.051.
- Step 3 passes by one kind. Darkness is mixed (NATL2A, out of 41 hli: 1 h 9 up / 0 down; 5 h 0 up / 28 down; 13 h 31 up / 2 down). Salt is up in 1 of 2 strains, at one time point. Both plastic calls rest on PVC at one time point.

**Ribosomal proteins down beside an hli up call (M8):** MIT9313 nitrogen, NATL2A darkness and the NATL2A dark-tolerant line; not salt or plastic. `[interpretation]` Growth slowdown is a candidate explanation for the nitrogen and darkness calls, not for salt or plastic.

**MED4 (reference, already seen):** up in CO2 limitation, iron, low-N axenic, low-N coculture and nitrogen, and in 2 not-stress units (N_source; coculture 2025, q 0.040). Reading: broad response, stress selectivity not testable (2 not-stress units).

### Sensitivity checks `[KG]`

| Check | Result |
|---|---|
| a. MIT9313 array background (restricted, phosphorus only) | not called either way; iron, chitosan and vDOM have no valid array universe in the KG; none of the 4 pre-registered units was called under the genome background. Outside M7: MIT9313 iron re-addition (unclear) is called down on an approximate test that could not be re-checked |
| b. Gene blocks | 1 call lost: MIT9313 coculture high density (unclear), q 9.7e-4 → 0.052. AS9601 salt q 2.9e-4 → 0.027 (kept) |
| c. Kind-B genes added | no change |
| d. Identical copies counted once (23 groups, 64 genes) | no change |
| e. NATL2A darkness from the axenic experiment | up (q 4.2e-14); not down (the coculture is called down) |
| NATL2A control light state | not stated in KG at any time point |

### Gene-level description (described, no p-values) `[KG]`

Prochlorococcus-only minus shared mean score:

| Strain | hli | Genome (non-hli) | Behind it |
|---|---|---|---|
| AS9601 | 0.647 | −0.082 | salt, 1 time point |
| MIT9312 | 0.600 | −0.031 | plastic, 2 |
| MIT9313 | 0.150 | 0.0005 | iron 2, nitrogen 3, phosphorus 1 |
| NATL1A | 0.027 | 0.021 | salt, 1 |
| NATL2A | 0.124 | 0.019 | darkness 3, plastic 2 |
| Average (5 strains, equal weight) | 0.310 | −0.014 | |
| MED4 (reference) | 0.148 | 0.019 | 9 units |

- 15 of 20 target shared-gene scores are 0.
- Each shared group's average difference: CK_00000050 0.346, CK_00001058 0.368, CK_00001313 0.235, CK_00001414 0.290.
- Core − shared 0.335; accessory − shared 0.294.

Gene categories:

| Strain | Down only | Silent | Up | Up only via a mixed gene cell |
|---|---|---|---|---|
| AS9601 | 2 | 8 | 11 | 0 |
| MIT9312 | 0 | 7 | 18 | 0 |
| MIT9313 | 1 | 1 | 7 | 0 |
| NATL1A | 0 | 40 | 1 | 0 |
| NATL2A | 6 | 3 | 32 | 19 |
| MED4 | 2 | 1 | 20 | 0 |

AS9601 (salt-acclimated, 5% vs 3.8%) and NATL1A (low-salinity acclimation) each rest on one time point. NATL2A: 27 of 32 up genes are up only under darkness.

## Surprises

- The 2,241-gene "MIT9313 array" used in methods (M7) is the nitrogen study's table, not a platform universe. The iron table has later loci. M7 was corrected (A2); no call is affected.
- NATL2A darkness flips direction within 12 h (up, down, up). The KG doesn't record the diel control's light phase.
- The only not-stress induction (urea) is enough to move the Fisher p across 0.05 (0.121 → 0.028 without it; exploratory).

## Decisions

- **2026-12-06, researcher (A1):** phase A committed before phase B.
- **2026-12-06, researcher (A2):** check a restricted to phosphorus; the M7 premise corrected.
- **2026-12-06, researcher (A3):** urea stays not-stress; its weight in the Fisher result is reported as exploratory.
- **Claude (stated, open to change):**
  - kind testable = testable up;
  - Fisher uses testable-up units;
  - the "carrying" experiment = the smallest experiment p;
  - identical copies = identical amino-acid sequence, swapped jointly;
  - heatmap columns are unit types shared across strains;
  - the ≥ 5-gene group threshold is counted in the stress strains;
  - the score denominator = measured kept time points (no effect on hli).

## Decide-gate checklist

- **QC gate**
  - Phase A:
    - hli counts vs `gene_set_enrichment`: 160 of 160 match, max |Δp| = 0;
    - 3 unit p-values recomputed by hand;
    - testability 33 of 33.
  - Phase B:
    - gene calls vs k: 127 of 127;
    - 8 stratified random cells re-derived from raw DE rows;
    - 3 scores recomputed from raw DE rows;
    - 178 of 178 target genes present.
  - Code review, both phases (fresh agent): 0 Blockers; Concerns fixed (check a; MIT0604 band); Notes fixed or recorded.
  - Critical review, both phases (data-integrity + interpretation): 0 Blockers; all cells, scores, breadth figures, unit calls and the Fisher p independently recomputed; Concerns fixed in text. Record: `critical_review.md`.
- **Outputs:**
  - `analysis/scripts/01–09`, `build_reports.py`, `build_description.py`;
  - `analysis/data/`:
    - test: `hli_timepoints`, `hli_unit_calls`, `hli_kind_calls`, `prediction1_reading.json`, `sensitivity_checks`, `test_table`, `hli_up_with_ribosomal`;
    - description: `gene_calls`, `gene_unit_cells`, `gene_scores`, `breadth_difference`, `gene_categories`;
  - `analysis/figures/` (23 heatmaps, PNG + SVG);
  - reports `test.html`, `description.html`;
  - paper figures (researcher's request, 2026-12-07): `analysis/figures/paper/fig1–3` (PNG + SVG, print-checked) from `scripts/10_paper_figures.py`, captions in `captions.md`, embedded in `paper.md`; delta critic pass on the figures: 0 Blockers, 1 Concern fixed (`critical_review.md`);
  - paper Methods (sensitivity checks, gene-level description) and Results.
- **Results presented (2026-12-07):** test reading, fragility, time courses, ribosomal coincidence, per-group and Prochlorococcus-specific vs conserved description with the genome baseline; paper figures 1–3 and S1–S2; paper rewritten for a journal reader (A8) with renamed terms (A9). Every addition had a fresh delta review; all findings dispositioned in `critical_review.md`.
- **Waivers / researcher requests during explore:** paper figures, MED4 in figures, Fig. 3 redesign around "is each group related to stress", controls figure, summary panel, plain-language rewrite (A4–A9).
- **Advance rationale:** the test's answer is fixed and checked (broad response, stress selectivity not shown); the description is complete and its limits stated; what remains is interpretation, comparison with other KG studies and MED4 against the earlier analysis, which belong to evaluation.
- **Approved by the researcher 2026-12-07.**
