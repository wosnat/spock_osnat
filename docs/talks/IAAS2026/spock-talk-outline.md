# Talk outline — IAAS 2026, Dec 2026

**Title:** SPOCK: Literature-grounded AI research assistance, tested on
*Prochlorococcus*–*Alteromonas* interactions
**Session:** Advanced Monitoring, Sensing & Algae Biotechnology · **12 min**

## Intent

Show what a cool project Spock is. Not recruiting users: no setup, no
how-to-install. The room is sensor, monitoring and algae-biotech people, mostly
not *Prochlorococcus* geneticists.

Two pillars carry the talk:

1. **Integration.** Scattered literature becomes one knowledge graph, so you can
   ask questions no single paper could answer.
2. **AI research done right.** The researcher decides, the plan is fixed before
   the results, a critic checks the claims, and everything is recorded.

The *hli* analyses are the proof. Each *hli* slide carries a small badge,
**INTEGRATION** or **DONE RIGHT**, naming the pillar it demonstrates.
*Prochlorococcus*–*Alteromonas* is the **test bed** the KG was built around, not
a separate result.

**Anti-goals:** a tool tour, a methods lecture, overclaiming *hli* as a stress
sensor, or the 2025 coculture payoff presented as tested.

## Slides (≈12, ~1 min each)

| # | Min | Slide | Pillar |
|---|---|---|---|
| 1 | 0:00 | Title | — |
| 2 | 0:15 | Hook | — |
| 3 | 1:30 | Integration: the KG | INTEGRATION |
| 4 | 2:30 | Done right: how Spock works | DONE RIGHT |
| 5 | 3:45 | Meet *hli* | — |
| 6 | 4:45 | Act 1: MED4 | INTEGRATION |
| 7 | 5:45 | Act 2: the real test | DONE RIGHT |
| 8 | 6:45 | The answer: not yet a sensor | DONE RIGHT |
| 9 | 7:45 | What it caught | DONE RIGHT |
| 10 | 8:30 | The twist | INTEGRATION |
| 11 | 9:30 | Back to the test bed | INTEGRATION |
| 12 | 10:30 | Close | both |

**1. Title.** Name, lab, title.

**2. Hook.**
- *Prochlorococcus* is the ocean's most abundant photosynthetic cell, and
  *Alteromonas* is its "helper" heterotroph.
- Decades of omics on the pair sit in separate papers, each answering its own
  question.
- Questions that cut across papers (who feeds whom, who helps whom survive,
  which genes always respond) rarely get asked.

**3. Integration: the KG.** Visual: `figOV_overview` or `figKG_questions`.
- Both organisms, with genes, expression, orthologs and metabolites, in one
  graph.
- Numbers from release 0.1.0-alpha.9: 60 papers, 340 experiments, 123
  organisms, 330,531 genes. **Refresh from the new release.**
- Built around the *Pro*–*Alt* system: the cross-feeding question cards show
  what it is for.
- Speaker point: for this room, this is data fusion.

**4. Done right: how Spock works.** Visual: a simplified `fig1_concepts_cards`,
or Plan→Run from `fig2_process_safeguards`.
- You ask in plain English, and an AI analyst queries the KG, runs the
  statistics and makes the figures.
- The researcher stays in charge.
- The plan and the decision rule are fixed before the results.
- A separate AI critic re-checks every claim.
- Everything is recorded, down to a paper with references and versions.
- Speaker point: "Does the AI make things up? This is how we keep it honest."

**5. Meet *hli*.** Small light-protection proteins.
- The family is expanded in *Prochlorococcus*: 9 to 41 copies per strain.
- Cyanophages carry them too.
- The question, framed for this room: do they respond only to light, or to
  stress in general, making them a possible stress sensor?

**6. Act 1: MED4** (INTEGRATION).
- 27 comparisons from 10 publications, in one analysis.
- *hli* rises with light, as expected, and also under nitrogen, CO₂ and other
  stresses.
- Labelled exploratory: the experiments were looked at during planning.
- Visual: paper Fig. 1 (heatmap of set tests), simplified.

**7. Act 2: the real test** (DONE RIGHT).
- Six other strains.
- The prediction, controls and decision rule were fixed before any *hli*
  result was seen.
- Positive control: the method must detect the known light response in MED4,
  and it did.
- Marker genes confirm that each stress actually stressed the cells.

**8. The answer: not yet a sensor** (DONE RIGHT).
- As a set, *hli* rose under nitrogen deprivation, salt and plastic leachate.
- It did not rise under iron or phosphate starvation.
- It also rose on urea, which is not a stress, and stress vs not-stress was not
  significant.
- So: a broad responder, not shown to be stress-specific. An honest answer
  beats a hyped one.

**9. What it caught** (DONE RIGHT). One item, about 45 s.
- **The day/night trap.** Visual: two clock faces, treated cells in the dark
  and control cells in daylight at the same moment.
  - Spoken in one sentence: "To test extended darkness, the cells kept in the
    dark were compared with control cells that were in their daytime, so the
    comparison mixed 'dark' with 'time of day'."
  - Spock flagged it, the experiment was set aside, and the answer was the
    same with it and without it (p = 0.12 / 0.18).
- (Left out on purpose: the DNA-damage values attached to the wrong genes, and
  the excluded MED4 table with 82% negative fold changes. Osnat: that table
  reflects a strong phage response, not broken data.)

**10. The twist** (INTEGRATION). Descriptive.
- The rise comes mainly from the *Prochlorococcus*-specific copies.
- Share of stress cases with a rise: 30% for *Prochlorococcus*-specific copies,
  11% for the four conserved copies, 5.8% for all other genes.
- Copy number alone does not explain it.
- Speaker point: "Where to look next for a sensor."

**11. Back to the test bed** (INTEGRATION). Descriptive.
- In the months-long low-nitrogen coculture with *Alteromonas* (Weissberg et
  al. 2025), *hli* induction peaks at day 31 and declines by day 89.
- On day 18 the axenic culture is dying while the coculture survives.
- The stress signal and the helper, in one picture.
- Label: descriptive.

**12. Close.**
- The two pillars again, in one line each.
- Next: the interaction questions the KG now makes askable.
- Acknowledgements.

## Open / to check

- KG numbers: refresh from the release you are bringing up now.
- Both *hli* analyses will be re-run on the new KG. Re-check every number in
  slides 6–11 against the new papers before building slides: 27 comparisons /
  10 papers, the stress list, 30% / 11% / 5.8%, p = 0.12 / 0.18, day 31 / 89 /
  18.
- Slide 11: confirm the day-31/89 and day-18 figures against the 2025 paper's
  framing. Check that showing your own coculture data this way is how you want
  it presented.
- Acknowledgements: who to name (lab, co-developers, analysts).
- Visuals: reuse paper graphics where possible. *hli* paper figures will need
  simplifying for a 1-minute slide.
- Format: PowerPoint (as in `analyses/2026-11-04-aa_utilization_genomics/slides/`)
  unless you prefer otherwise.
