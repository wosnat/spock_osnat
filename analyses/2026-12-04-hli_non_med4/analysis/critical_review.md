# Critical review — analysis milestone

## Phase A (the prediction-1 test), 2026-12-06

Two fresh agents reviewed in parallel, at the researcher's request:
- a **code reviewer** (scripts 01–04 and `build_reports.py`, against the proposal, M1–M9 and the frozen module);
- a **critic** (data-integrity + interpretation, over `analysis/data/` and `reports/test.html`).

Neither changed a file; `git status` afterwards showed only the usage log.

**Both reproduced the test independently, with no Blockers:**
- all unit calls (target: 8 up, 8 down; MED4: 7 up, 3 down) from `hli_timepoints.csv`, using their own Simes → Simes → BH;
- the family sizes (target 18 / 18, MED4 12 / 11);
- testability for 33 of 33 units;
- the Fisher table [[5,3],[1,5]], p = 0.1212;
- the decision-rule walk, in the proposal's order and with its thresholds;
- checks b–e.

| # | From | Severity | Finding (summary) | Disposition |
|---|---|---|---|---|
| 1 | both | Concern | **Check a (M7) is not a valid test as run.** Only N was swapped to 2,241; the changed genes were not restricted to that list. At MIT9313 iron 53 h, 23 of 41 up genes and 20 of 34 down genes are absent from it. The 2,241-gene list is the nitrogen study's table, not the iron array: the iron array covers later loci, up to PMT_2832. Chitosan and vDOM are RNA-seq, so no array universe applies to them. None of the 4 units is called under the genome background, so the worry M7 addressed (over-calling) does not arise. No call changes under any variant (restricted, iron up p 0.140; union, 0.304). | **Fixed (A2):** check a run restricted (changed genes and hli intersected with the list) for phosphorus only, where the list fits (0 genes off it). State that iron, chitosan and vDOM have no usable array universe in the KG, and that M7 is moot because none of the 4 is called. Log it beside M7. |
| 2 | critic | Concern | **The Fisher result turns on one not-stress unit.** MIT9313 N_source (urea; q 1.6e-9) is the only not-stress unit called up. Without it the table is [[5,3],[0,6]], p = 0.028; with one more stress unit up it is [[6,2],[1,5]], p = 0.051 (both checked). Growth on urea may be mild N limitation. | **Fixed (A3):** fragility block (p 0.028 without N_source; 0.051 with one more stress unit up), labelled exploratory. No reclassification; the frozen design holds. |
| 3 | critic | Concern | **Step 3 passes by one kind** (4 up against a threshold of 3), and two of the up kinds are soft: darkness is mixed, and salt rests on AS9601 at one time point (q 2.9e-4 → 0.027 under the block check). NATL2A plastic rests on PVC at one time point. test.html lacks the caveats the proposal requires ("two chances" for salt and plastic; "the test is weak"; kind and strain inseparable). | **Fixed:** computed "Read with" paragraph under the outcome. |
| 4 | critic | Concern | **NATL2A darkness direction (unverified).** hli is up at 2 time points and down at 1; the control is on a 13:11 light–dark cycle, so the sign may follow the control arm's light phase. Ribosomal proteins are down in the same unit. | **Fixed, unresolved in KG:** the control light state is "not stated in KG" at all 6 time points (design notes say only "13:11 diel"; `qc_natl2a_dark_control_light_state.csv`). The alternative stays open for evaluation. |
| 5 | critic | Note | "Kinds up (4)" lists 5 kind × strain labels. | **Fixed.** |
| 6 | critic | Note | Calls near threshold, none in the reading: MIT9313 low-density coculture down (q 0.047), MED4 coculture 2025 up (0.040), MIT9313 high-density coculture up lost under the block check (0.052). | **Fixed:** `near_threshold` column. |
| 7 | critic | Note | M8 matches the data: ribosomal proteins are down beside nitrogen and darkness, not salt or plastic. | Recorded; goes into the reading at evaluation. |
| 8 | code | Note | 02:73–81 has no NaN guard and uses inner merges that could hide a unit with only down rows (none today; the qc check catches it). | **Fixed.** |
| 9 | code | Note | Down-direction block losses would get the same flag text as up (none today). | **Fixed.** |
| 10 | code | Note | Checks c and d swap all affected units jointly, while b swaps one unit at a time. Identical = amino-acid identity, a proxy for nucleotide identity. MIT9313 has no identical group. | Deferred to the paper Methods at this milestone's close. |
| 11 | code | Note | `build_reports.py:170, 174` hard-code two facts, both true today. `03:59` would overwrite duplicate cache keys silently (none seen). Check a also recomputes testability (0 changes). | **Fixed.** |

**Fixes applied 2026-12-06** (researcher approved): calls and reading asserted unchanged; `hli_unit_calls.csv` byte-identical.
