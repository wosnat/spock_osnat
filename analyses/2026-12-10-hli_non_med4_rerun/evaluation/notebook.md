# Evaluation milestone — notebook

## Context

Analysis approved 2026-12-07 (commit b0c8bca). Test reading: broad response, stress selectivity not shown (Fisher p = 0.12). Description: Prochlorococcus-specific hli genes changed more often than conserved ones.

**Scope agreed with the researcher (2026-12-07, A10):**
1. Final reading: each finding labelled *tested as planned* or *exploratory* (checked against `decisions_log.md`), caveats in their own section.
2. Comparison with KG studies that discuss hli: per finding, agrees / disagrees / can't tell, with the reason; consistency (same data) vs independent evidence named as such; every linked gene listed, including those that disagree.
3. What the non-MED4 results add to the earlier MED4 analysis (`analyses/2026-11-16-hli_light_stress`): for each of its conclusions about hli, does the evidence here strengthen, weaken or extend it (A11)? Includes its responder / quiet split, translated into conserved vs Prochlorococcus-specific.
4. Abstract and Discussion in plain style (reason → action → result), then a fresh critic.

## What I did

- **Task A** (`scripts/01_literature.py`): KG publications that discuss hli, against each finding. **[KG]**
- **Task B** (`scripts/02_med4_vs_earlier.py`): the earlier MED4 conclusions (31 claims, quoted) with the matching evidence here, and the earlier responder / quiet split re-labelled. **[KG]**
- **Task C** (`scripts/03`): exploratory breakdown of "both directions", core vs accessory, and copy number. Researcher request (A12).
- **A13**: Biller et al. 2018 PDF and Table S4A, from the paper, not the KG, used at the researcher's direction. The darkness controls were sampled in their light period, and hli is rhythmic in the controls.
- **Task D** (`scripts/06`, `07`, `08`): key results recomputed without NATL2A darkness (A14).
- **Verdicts** (`scripts/05`, main thread): `data/med4_verdicts.csv`. Figures E1 and E2 are made by `scripts/04_figures.py`.
- **Critic**: one pass after A14. Findings and dispositions are in `critical_review.md`.

## Results

**Test (tested as planned).** Broad response, stress selectivity not shown (4 of 6 kinds; Fisher p = 0.12). **[KG]** Re-read without darkness after the result: 3 of 5 kinds, p = 0.18; same answer. **[KG + paper]**

**Description (planned as description; breakdowns exploratory), without darkness:**

| Gene set | Share rose under stress |
|---|---|
| Pro-specific | 30% (37/122) |
| conserved | 11% (3/28) |
| all other genes | 5.8% |
| Pro core | 44% |
| Pro accessory | 24% |

- The core/accessory gap comes mostly from the two NATL strains; strain by strain it is not consistent.
- Single-copy Pro-specific genes rose at least as often as conserved genes in all 5 strains (4–15 cases each).
- Multi-copy vs single-copy differs by strain.

**What these strains add to the earlier MED4 conclusions** (`med4_verdicts.csv`, Fig. E2):
- Counts: 1 strengthened, 6 consistent (same study, other strain), 2 extended, 1 weakened, 21 can't tell.
- Strengthened: the responders are Prochlorococcus-specific.
- Extended:
  - breadth: salt and plastic leachate added;
  - not every rise follows a ribosomal fall.
- Weakened: copy number goes with response.

**Literature:**
- Most findings have no KG statement about hli.
- The statements that do exist come from the source studies of our data, so they show consistency, not independent support.

## Surprises

- The "both directions" pattern was the darkness experiment: 26 of 27 Pro-specific falls.
- The darkness comparison was against controls sampled in their light period, with hli rhythmic in those controls (Biller 2018). The KG does not record this.
- Without darkness, single-copy Pro-specific genes rose as often as multi-copy ones, pooled.

## Decisions

A10–A14, in `decisions_log.md`.

## Decide-gate checklist

- **QC gate**
  - Every exploratory recomputation reproduces the approved values before changing anything (scripts 06–10 assert).
  - MED4 genome table: reproduces all 253 MED4 hli cells.
  - Figures pass the print check, and reruns are byte-identical.
  - Critical review, three passes (`critical_review.md`):
    - pass 1: 0 Blockers / 6 Concerns;
    - pass 2: 0 / 4;
    - pass 3: 0 / 9.
    All findings were fixed or recorded.
- **Outputs**
  - `evaluation/scripts/01–10`.
  - `evaluation/data/`: literature, MED4 claims and verdicts, explore_*, wd_*, fig_nodark_*, MED4 genome baseline, urea counterfactual.
  - Figs E1 (now Supplementary Fig. S4) and E2 (now Supplementary Fig. S5).
  - In `paper.md`: Abstract, Discussion, Supplementary Discussion, and the revised Results and figures without NATL2A darkness.
- **Researcher requests during the milestone** (A11–A19):
  - the MED4 question reframed;
  - the "both directions" dig;
  - figures;
  - darkness taken out;
  - the MED4 genome table;
  - the narrative Discussion and Fig. 4;
  - the title.
- **External source:** Biller et al. 2018 (paper and Table S4A), used at the researcher's direction and labelled as from the paper.

## Approval

Evaluation approved by the researcher 2026-12-07. The analysis is complete.

## After approval (2026-12-09)

Write-up corrections, recorded as A20; no result changed. The MIT0604 DNA-damage experiments were removed on marker values the KG had attached to the wrong genes (KG bug; markers rise under mitomycin C in the corrected data), so DNA damage may become a sixth kind of stress when the analysis is rerun on the corrected KG. The daily-rhythm count is now from the KG (`data/periodicity_natl2a_hli_summary.csv`): 33 of 43 NATL2A hli genes rhythmic in the cocultured light–dark controls (31 of 37 core), 10 in extended darkness.

## Frozen rerun on KG 0.1.0-alpha.10 (2026-12-10)

Decisions R.1, R.2 (`decisions_log.md`). Every script rerun unchanged (82875c8); stale hard-coded labels replaced by values read from data (08df9a8, b47398a: Fig. 4 boxes, Fig. S1b, Fig. S2b, Fig. 1 legend, Fig. S5 short texts, NATL2A light state from the KG); MED4 claims re-quoted from the MED4 rerun, DCMU claim E04 dropped (the MED4 rerun finds no DCMU effect). `og_stress_summary.csv` and `breadth_stress_summary.csv` have no producer in the current scripts; they were regenerated with the script version that made them (516c2bb of `analysis/scripts/10_paper_figures.py`), run outside the repo. New: `scripts/12_shares_without_mit0604.py`.

| What | Approved | Rerun | Source |
|---|---|---|---|
| MIT0604 marker check | fail (1 of 4 after UV and after mitomycin C) | pass (4 of 5 UV, 5 of 5 mitomycin C) | `methods/data/marker_checks.csv` |
| DNA damage (MIT0604) | not testable | tested, hli not up (q 0.35; mitomycin C 10 of 16 hli up vs 866 of 2,015 genes) | `analysis/data/hli_unit_calls.csv`, `test_table.csv` |
| Kinds up / testable (planned) | 4 / 6 | 4 / 7 | `analysis/data/prediction1_reading.json` |
| Fisher, planned | 5/8 vs 1/6, p = 0.12 | 5/9 vs 1/6, p = 0.17 | `evaluation/data/wd_fisher.csv` |
| Without darkness | 3/5 kinds; 4/7 vs 1/6, p = 0.18 | 3/6 kinds; 4/8 vs 1/6, p = 0.24 | `wd_rule_walk.csv`, `wd_fisher.csv` |
| Urea counterfactual | 0.049 | 0.070 | `wd_urea_counterfactual.csv` |
| Reading | broad response, stress selectivity not shown | unchanged | `prediction1_reading.json` |
| Shares up (Pro-specific / conserved / all genes) | 30% / 11% / 5.8% | 33% / 16% / 11%; without MIT0604 30% / 11% / 5.8% | `wd_fig3c_rows.csv`, `wd_shares_without_mit0604.csv` |
| Gene-score difference, strain average | 0.30 (5 strains) | 0.24 (6 strains; MIT0604 −0.06) | `fig_nodark_scores_difference.csv` |
| All other unit calls | — | unchanged; corrected p moved slightly (one more unit in the correction) | `hli_unit_calls.csv` |

Critic delta pass + cold reader: `critical_review.md` (Frozen rerun delta pass). Process note: as for the MED4 rerun, methods → analysis → evaluation ran as one pass with one approval (frozen method).

Rerun approved by the researcher 2026-12-10.
