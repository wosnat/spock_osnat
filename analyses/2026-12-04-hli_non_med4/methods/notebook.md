# Methods milestone — notebook

## Context

This milestone builds and freezes everything the test in `proposal.md` needs, and runs the controls. Agreed with the researcher on 2026-12-06:
- the hli set, with each gene's labels and blocks;
- the comparison and marker sets;
- the frozen experiment, unit and time-point list;
- the testable table;
- the counting module, toy-tested;
- the controls: MED4 light onset, stress markers, ribosomal proteins and the comparison sets.

hli enrichment was run only in the MED4 light-onset control. No hli result in the target strains has been opened.

Execution was delegated to the kg-coder agent in two phases. Phase A built the sets, experiments, testable table and module. Phase B ran the controls after two decisions by the researcher. Every number below was read from the data files.

## What I did

Scripts are in `methods/scripts/`. Each was run from the repo root with `uv run python analyses/2026-12-04-hli_non_med4/methods/scripts/<file>`. The module is `methods/hli_method.py` and its tests are in `methods/tests/`.

| Script | Output (`methods/data/`) |
|---|---|
| `01_hli_set.py`, `02_hli_blocks.py` | `hli_set.csv` (259), `hli_kind_b.csv` (6), `hli_blocks.csv`, `hli_blocks_summary.csv` |
| `04_gene_sets.py` | `comparison_sets.csv` (1,827), `marker_sets.csv` (32), `qc_oxidative_stress_candidates*.csv` |
| `05_experiments.py` | `experiments.csv` (80), `qc_shared_controls.csv` |
| `06_testable.py` | `testable.csv` (190 time point × direction tests), `testable_units.csv` (44), `qc_testable_crosscheck.csv` |
| `07_ribosomal_mit9313_chain.py` | `qc_ribosomal_mit9313_nitrogen_chain.csv` (real-data worked example) |
| `08_diff_vs_spike.py` | `qc_diff_vs_spike.csv`, `qc_hli_set_vs_spike.csv` |
| `09_marker_checks.py` | `marker_checks.csv`, `marker_gene_calls.csv` (71) |
| `10_med4_light_onset.py` | `control_med4_light_onset.csv` |
| `11_comparison_set_calls.py` | `comparison_set_calls.csv` (128), `comparison_set_timepoints.csv` (616), `qc_ribosomal_negative_control.csv` |
| `build_reports.py` | `methods/reports/controls.html` |

Tests are run with `uv run python -m pytest -q analyses/2026-12-04-hli_non_med4/methods/tests` and 28 of 28 pass.

Versions (`methods/versions.json`): the KG is a development build (built 2026-12-05, commit a44993e8-dirty), with multiomics-explorer 0.1.0-alpha.6 (ca3c032) and template 0.2.0-alpha.2 (82271c9). The KG build is newer than the one used in the Plan (2aef5f4f). Every count checked in the Plan still matches (see Results).

**Power floor (implementation).** This is the smallest m such that a gene set of m genes, all m of them changed, gives a one-sided hypergeometric p < 0.05, given the background size and the number of genes changed genome-wide. A time point passes if the floor is no larger than the number of hli genes in its background. This is my reading of the proposal's "smallest number of hli genes that could reach significance, computed from table size and genome-wide counts only".

## Results

### hli set: counts match the proposal

| Strain | hli genes | Breadth split |
|---|---|---|
| NATL2A | 41 | 33 Prochlorococcus-only + 4 ungrouped + 4 shared |
| NATL1A | 41 | 37 + 4 |
| MIT9312 | 25 | 20 + 1 ungrouped + 4 |
| AS9601 | 21 | 17 + 4 |
| MIT0604 | 16 | 11 + 1 ungrouped + 4 |
| MIT9301 | 16 | 12 + 4 |
| MIT9313 | 9 | 5 + 4 |
| MIT9303 | 9 | 5 + 4 |
| MED4 (reference) | 23 | 19 + 4 |
| CC9311 / WH7803 / WH8102 / WH8109 | 16 / 9 / 8 / 8 | 8/4/4/4 shared + 8/5/4/4 Synechococcus-only |
| PCC 7002 / PCC 7942 / UTEX 2973 | 5 / 6 / 6 | no Cyanorak group |

The six stress strains have:
- 24 shared genes in 4 groups;
- 123 Prochlorococcus-only genes in 18 groups: core 3 groups / 37 genes, accessory 15 groups / 86 genes;
- 6 genes in no group.

All of these match the proposal. The 6 kind-B genes are only in `hli_kind_b.csv`. Compared with the Plan's trial set (`spike/`), the gene list is the same 259 genes. 21 Synechococcus genes are relabelled from "shared" to a new "syn_only" label, for groups with no Prochlorococcus member.

**Random sample of each label, checked by eye** (seed 1; locus tag, strain, group, copies in strain, length in amino acids, block size):

| Label | Sample |
|---|---|
| shared | EW14_0083 MIT0604 CK_00001313 ×1, 91 aa, block 1; sync_1238 CC9311 CK_00000050 ×5, 47 aa; Syncc8109_2353 WH8109 CK_00001313 ×1; SYNW2180 WH8102 CK_00000050 ×1 |
| Prochlorococcus-only | A9601_15981 AS9601 CK_00002026 ×3, block 3; PMT9312_0687 MIT9312 CK_00002025 ×5, block 3; PMM1396 MED4 CK_00002332 ×2, block 4; PMN2A_0417 NATL2A CK_00002332 ×5, block 5 |
| no group | H6G84_08325 PCC 7942 "chlorophyll a/b-binding protein" 58 aa; H6G84_08630 and M744_10280 "hypothetical protein" 68 aa; H6G84_04195 "ferrochelatase" 54 aa (the two-domain short gene added in decision 4.1) |
| Synechococcus-only | sync_2439, sync_1851, sync_1086 (CC9311), SYNW1449 (WH8102) |

Every sampled gene's label matches its group and strain.

**hli blocks** (runs of hli genes with at most 3 other genes between neighbours):

| Strain | Genes | Blocks | Singletons | Largest |
|---|---|---|---|---|
| NATL1A | 41 | 16 | 7 | 5 |
| NATL2A | 41 | 15 | 6 | 5 |
| MIT9312 | 25 | 16 | 12 | 4 |
| MED4 | 23 | 15 | 11 | 4 |
| AS9601 | 21 | 14 | 10 | 4 |
| MIT0604 | 16 | 11 | 9 | 4 |
| MIT9301 | 16 | 12 | 10 | 3 |
| MIT9313 / MIT9303 | 9 | 6 | 4 | 3 |
| CC9311 | 16 | 15 | 14 | 2 |

The other Synechococcus strains have singletons only. Three hli neighbour pairs overlap: NATL1_18051/18061 (3 bp), PMN2A_0945/0946 (3 bp) and PMT9312_1509/PMT9312_RS10090 (39 bp).

### Comparison and marker sets

Genes per strain in each comparison set:

| Set | Prochlorococcus | Cyanorak Synechococcus |
|---|---|---|
| Ribosomal proteins (Cyanorak K.2) | 60–62 | 62–63 |
| Photosystem II (J.8) | 31–35 | 40–41 |
| Chaperones (D.4) | 13–14 | 10–14 |
| Oxidative stress (D.1.4) | 24–29 | 31–41 |

The PCC strains have chaperones by name only (11–13), and no other comparison sets. No hli gene is in any comparison set. One gene sits in both chaperones and oxidative stress in 11 strains. One gene sits in both oxidative stress and photosystem II in MIT9303, MIT9313 and 4 Synechococcus strains.

**Marker sets** (`marker_sets.csv`). Names were matched exactly, allowing a numeric suffix. This keeps out "PSTA" (phosphoserine transaminase), which the trial run had counted as pstA.

| Marker set | Genes |
|---|---|
| Nitrogen, MIT9313 (7) | PMT0601 glnA, PMT1481 glnB, PMT1853 amt1, PMT1831 ntcA, PMT1777 glsF, PMT0205 pipX, PMT2229 urtA |
| Iron, MIT9313 (2) | PMT0801 isiB, PMT0287 idiA2 |
| Phosphate, MIT9313 (9) | PMT0508 and PMT0993 pstS, PMT0702 pstC, PMT0701 pstA, PMT0700 pstB, PMT0994 phoB, PMT_0995/0996/0997 phoR; the KG product calls 0995 and 0996 "fragment, likely pseudogene" |
| Phosphate, WH8102 (9) | SYNW1018, SYNW1815, SYNW2507 pstS; SYNW1270 pstC; SYNW1271 pstA; SYNW1272 pstB; SYNW1799 phoX; SYNW0947 phoB; SYNW0948 phoR |
| DNA repair, MIT0604 (5) | EW14_1920 recA, EW14_1561 lexA, EW14_0953 umuC, EW14_0954 umuD, EW14_2082 recN |

### Frozen experiments and units

`experiments.csv` has 80 experiments. Target strains: 12 stress, 7 not stress, 6 unclear, 1 sensitivity only (NATL2A axenic darkness), 5 dropped. MED4: 10 stress, 3 not stress, 2 unclear, 6 light-onset control, 12 dropped. Synechococcus: 1 stress, 1 not stress, 4 unclear, 5 dropped. The 5 PCC cocultures are not used.

Time points dropped as planned:
- MIT9313 nitrogen: 0 h and 24 h. MIT9313 phosphate: 0, 4 and 12 h (its table lists genes significant at 24 h).
- NATL2A coculture: −12 h.
- MED4 nitrogen: 0 h and 24 h. MED4 low-N coculture: "days 60+89". MED4 coculture 2025: day 18.

**Shared controls** (`qc_shared_controls.csv`). For MIT9313 nitrite and urea, the KG shows:
- the same publication (10.1038/msb4100087);
- the same control text ("N-replete Pro99 medium (MIT9313)");
- the same timing and identical design notes.

The KG does not say that they used the same control arrays. MED4 urea and cyanate, and WH8102's phoB and phoR knockouts, are in the same situation. Other unit joins rest on design notes:
- MIT9312 elevated CO2: a re-analysis of the same libraries;
- MED4 low CO2 with and without O2: one air control.

### Testable time points and units

For all 190 time point × direction tests, our changed counts and background sizes match `gene_set_enrichment`'s own counts (`qc_testable_crosscheck.csv`, 0 mismatches). Power floors are 1–4 on target unit tests, and 5 on one NATL2A axenic-darkness row (sensitivity only). In practice the floor never decided testability (decision M5; critic note 5). The floor is 1 whenever fewer than 5% of the background changed in that direction. Every target time point that fails, fails the 10-gene rule; none fails on the floor alone.

**Target units, after the marker checks** (`testable_units.csv`):

| Testable | Units |
|---|---|
| Both directions, stress (8) | AS9601 salt; NATL1A salt; MIT9312 plastic; NATL2A plastic; NATL2A darkness; MIT9313 nitrogen; MIT9313 iron; MIT9313 phosphorus |
| Both directions, not stress (6) | MIT9313 N source (nitrite + urea); MIT9313 chitosan; MIT9313 viral organic matter; MIT9313 coculture low density; MIT9301 free-living vs biofilm; MIT9303 chitosan |
| Both directions, unclear (3) | MIT9312 elevated CO2; NATL2A coculture; NATL2A dark-tolerant line |
| Up only | MIT9313 coculture high density (unclear) |
| Down only | MIT9313 iron re-added (unclear) |
| Not testable | MIT0604 DNA damage: both experiments failed their marker check |

**Testable stress kinds: 6 of 7** (salt, darkness, nitrogen, iron, phosphorus, plastic). There are 6 testable not-stress units, so the stress vs not-stress Fisher test in the decision rule can run. 4 of those 6 not-stress units are MIT9313.

### Worked example on real data: ribosomal proteins, MIT9313 nitrogen deprivation

Source: `qc_ribosomal_mit9313_nitrogen_chain.csv`. The kept time points are 3, 6, 12 and 48 h.

- **Down.** 3 h has 0 genes changed, so it is not testable. The other three time points:
  - 6 h: 13 of 21 changed genes are ribosomal, p = 2.57e-16;
  - 12 h: 17 of 27, p = 2.14e-21;
  - 48 h: 41 of 240, p = 1.67e-26.

  Simes over the 3 testable time points takes the smallest of:
  - 3 × 1.67e-26 / 1 = 5.02e-26;
  - 3 × 2.14e-21 / 2 = 3.22e-21;
  - 3 × 2.57e-16 / 3 = 2.57e-16.

  That gives an experiment p of 5.02e-26. There is one experiment in the unit, so the unit p is the same.
- **Up.** 3 h is not testable (1 gene changed). 6 h: 0 of 18, p = 1. 12 h: 0 of 19, p = 1. 48 h: 1 of 82, p = 0.904. Simes = min(2.71, 1.5, 1), capped at 1, so the unit p is 1.
- After BH over the 18 testable target units, ribosomal proteins are called down in this unit (q = 9.0e-25), not up.

The tool's p-values equal scipy's hypergeometric tail recomputed from the same counts (maximum difference 0).

### Controls

**MED4 light onset (positive control, known answer): pass.** The hli set has 23 genes; the background is the genome (1,973 genes); each condition has one time point (45 min).

| Condition | hli up / 23 | Genes up genome-wide | Testable | p | BH q (3 conditions) | Call |
|---|---|---|---|---|---|---|
| Blue | 13 | 66 | yes | 1.71e-14 | 5.13e-14 | up |
| Red | 2 | 7 | no (fewer than 10 changed) | — | — | not testable |
| White 13 | 11 | 71 | yes | 5.73e-11 | 8.59e-11 | up |
| White 55 | 12 | 97 | yes | 8.75e-11 | 8.75e-11 | up |
| Green, DCMU (reported beside) | 0 | 0–1 | no | — | outside | — |

3 conditions are testable and all 3 are up. That is exactly the minimum the plan requires; with one more condition untestable, the check would have failed. No hli gene is down in any light condition.

**Stress markers in their own experiments.** Markers are counted by gene name, a name being up if any of its copies is up. The denominator is the names measured at one or more kept time points (decision M3); the per-copy count is shown for comparison.

| Experiment | Names up / measured (needed) | Not measured | Result | Up | Per-copy count |
|---|---|---|---|---|---|
| MIT9313 nitrogen (3, 6, 12, 48 h) | 4/7 (4) | — | pass, at the minimum | glnA, ntcA, amt1, urtA | 4/7 |
| MIT9313 iron (16, 28, 53 h) | 2/2 (1) | — | pass | isiB, idiA2 | 2/2 |
| MIT9313 phosphate (24 h) | 6/6 (3); 5/6 without the two phoR fragments | — | pass either way | pstA, pstB, pstC, pstS, phoB, phoR (fragment PMT_0995) | 6/9 |
| WH8102 phosphorus (early, late) | 7/7 (4) | — | pass | all | 9/9 |
| MIT0604 mitomycin C (2 h) | 1/4 (2) | lexA | **fail: removed** | recN (+2.45) | 1/5 |
| MIT0604 UV (1 h after shock) | 1/4 (2) | lexA | **fail: removed** | umuD (+0.23) | 1/5 |

The other MIT0604 marker readings:
- **UV:** recA is *down*, log2FC −1.34, padj 5.7e-50. recN is down (−0.64). umuC is not changed.
- **Mitomycin C:** umuC is down (−2.66). recA and umuD are not changed.
- **lexA** (EW14_1561) has no row in either table.

By the agreed rule, both experiments are removed and DNA damage becomes "not testable". It is not read as "no".

**Ribosomal proteins (negative control).** Of 8 testable target stress units, 0 are called up. 3 are called down: MIT9313 nitrogen, MIT9313 phosphorus and NATL2A darkness. The control passes, but in practice its flag cannot fire. The plan flags hli "possibly growth-linked" only if ribosomal proteins are up in at least as many stress units as hli. With 0 ribosomal up calls, that happens only when hli is up nowhere, and then the reading is already "not induced" (critic Concern 2). Growth slowdown shows up here as ribosomal proteins going *down*.

**Comparison sets against the plan's expectations** (8 testable target stress units):

| Set | Expected (plan) | Observed | Met? |
|---|---|---|---|
| Chaperones | up under some stresses | up in 0 stress units (only up call: NATL2A dark-tolerant line, unclear) | not met |
| Oxidative stress (D.1.4) | up under some stresses | no call in any unit, either direction | not met |
| Photosystem II | down in darkness and under nutrient stress | down: salt, plastic, MIT9313 nitrogen; **up** in NATL2A darkness; no call in MIT9313 iron or phosphorus | partly met (nitrogen only of darkness + nutrient) |

These sets carry no "if it fails" consequence; this is reporting. `[interpretation]` If hli is called up at analysis, it would be the only stress-linked set to respond in these units. That bears on how its calls are read, and is noted for the evaluation.

**Comparison-set calls in the target strains** (BH per set and direction over 18 testable units each way; `comparison_set_calls.csv`):

| Set | Called up | Called down |
|---|---|---|
| Ribosomal proteins | none | MIT9313 nitrogen (q 9.0e-25), MIT9313 phosphorus (8.6e-15), NATL2A darkness (1.3e-6); not stress: MIT9313 viral organic matter (1.1e-5), MIT9303 chitosan (7.2e-3); unclear: NATL2A dark-tolerant line (1.4e-15) |
| Photosystem II | NATL2A darkness (q 8.7e-3; up at 1 of 3 time points) | AS9601 salt (1.4e-3), MIT9312 plastic (3.2e-2), MIT9313 nitrogen (1.4e-3); unclear: NATL2A dark-tolerant line (1.4e-7) |
| Chaperones | unclear: NATL2A dark-tolerant line (q 3.7e-3) | not stress: MIT9303 chitosan (3.0e-2) |
| Oxidative stress (D.1.4) | none | none |

No unit is mixed.

**MED4 comparison sets (own family, reference):**
- Ribosomal proteins: up in extended light (q 0.018); down in CO2 limitation, low-N axenic and nitrogen.
- Photosystem II: down in CO2 limitation, low-N axenic, low-N coculture and nitrogen.
- Chaperones and oxidative stress: no calls.

## Surprises

- **The MIT0604 DNA-repair markers do not go up.** After UV, recA is strongly down. After mitomycin C, umuC is down while recN goes up. I re-read these through separate KG calls and every value matches. The two tables are also consistent with the KG's direct mitomycin-vs-UV contrast; for recA, +0.11 − (−1.34) = +1.44, as reported. So this is what the data say, not a sign error in one table. `[interpretation]` Possible reasons:
  - the 1–2 h sampling may miss or follow the repair response;
  - Prochlorococcus may not regulate these genes the way the textbook SOS response does.

  The rule removes the experiments either way.
- **The MED4 light-onset control passes at the edge.** Red light changed only 7 genes up, so it could not be tested.
- **Photosystem II is called up under NATL2A darkness,** at 1 of 3 time points. The plan expected "down in darkness". This is a comparison set, so it is recorded, not acted on.
- **Oxidative-stress genes (D.1.4) are not called in any target or MED4 unit, in either direction.**
- **Significant-only tables use a larger background.** For these tables, the tool's "genome" background is the organism's KG gene count (MIT9313 2,906). That is larger than the 2,241 genes on the MIT9313 array, which makes those approximate tests anti-conservative (critic Concern 1). A sensitivity reading with the array universe was added for the 4 affected units (decision M7).
- **3 marker cells disagree between readers.** For MIT9313 phosphate 24 h, PMT0508, PMT_0996 and PMT_0997 are absent from a `filtered_subset` table. The module reads them as "not changed"; the explorer's `response_matrix` reads them as "not known". Neither counts them as up, so no pass/fail changes.

## Decisions

- **2026-12-06, researcher:** oxidative-stress comparison set = Cyanorak D.1.4 "Oxidative stress" (24–29 genes per Prochlorococcus strain). It is consistent with the other Cyanorak sets and large enough to test. The antioxidant-enzyme-only alternatives have 6–7 genes.
- **2026-12-06, researcher:** each experiment pair whose shared control the KG cannot confirm stays one unit, to avoid counting one comparison twice: MIT9313 nitrite + urea, MED4 urea + cyanate, WH8102 phoB + phoR.
- **2026-12-06, by the agreed rule:** MIT0604 UV and mitomycin C are removed for failing their marker checks. DNA damage is not testable, leaving 6 of 7 stress kinds.
- **2026-12-06, Claude (stated, open to change):** the MIT9313 phosphate marker check counts the two phoR fragments (the frozen set). Without them the result is the same.
- MED4 stress units have no marker check. The proposal lists markers only for target-strain and WH8102 experiments.
- **2026-12-06, researcher (M7):** the 4 MIT9313 target units from significant-only tables (iron, phosphorus, chitosan, viral organic matter) get a pre-registered sensitivity reading with the array universe (2,241 genes) as background; calls that do not survive are flagged. Headline unchanged.
- **2026-12-06, researcher (M8):** at analysis, each hli up call is shown beside whether ribosomal proteins are down in the same unit (description, not a test).
- **2026-12-06, researcher (M9):** power floor kept as defined, though inert in practice.

## Decide-gate checklist

- **QC gate**
  - Toy tests: 28 of 28 pass, with fixtures as CSV strings (layer 1).
  - Independent answer, by me through separate MCP calls rather than the module's API (layer 2):
    - MIT0604 marker gene calls: 10 of 10 values match;
    - MED4 blue-light hli count: 13 up, matching;
    - light-onset p-values recomputed from the counts with scipy: match to every printed digit.
  - Code review by a fresh agent (layer 3): no Blockers, 4 Concerns, 11 Notes, all fixed or recorded; no output changed.
    - Fixed: non-finite p now raises; light-onset pass counts conditions; marker rule counts names over measured names (M3); decisions M1–M5 logged; `call_lost`, `gene_call` and `unit_cell` guarded; reading rules added to the controls report.
    - The reviewer independently rebuilt the block partitions (identical) and the whole comparison-set chain (236 rows, max q difference 4e-15).
  - Random sample of each hli label checked by eye (layer 4): every sampled label is right (Results).
  - Testable counts against the tool: 190 of 190 match.
  - Critical review (data-integrity + interpretation), pass 1: no Blockers, 4 Concerns, 9 Notes; every Note and Concerns 3–4 fixed; Concerns 1–2 settled by the researcher (M7, M8). Record: `critical_review.md`. No delta pass: the changes after it add a pre-registered reading and a description, no new result or claim.
- **Outputs:** `methods/hli_method.py` (+ 28 tests); `methods/data/` — `hli_set.csv`, `hli_blocks.csv`, `comparison_sets.csv`, `marker_sets.csv`, `experiments.csv`, `testable.csv`, `testable_units.csv`, `marker_checks.csv`, `marker_gene_calls.csv`, `control_med4_light_onset.csv`, `comparison_set_calls.csv`, `comparison_set_timepoints.csv`, `qc_*`, `versions.json`; `methods/reports/controls.html`; paper Methods and Methods checks; `references.md`.
- **Results presented:** to the researcher on 2026-12-06 — controls, critic findings and two design choices (M7, M8) plus the floor question (M9).
- **Advance rationale:** the positive control passes (3 of 3 testable light conditions); markers pass in every target stress experiment except MIT0604 DNA damage, removed by rule; 6 of 7 stress kinds testable in 8 units against 6 not-stress units, which meets the plan's minimum of 4 kinds; the method is frozen. Approved by the researcher on 2026-12-06.
