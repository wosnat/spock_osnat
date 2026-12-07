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

(to be filled at decide)
