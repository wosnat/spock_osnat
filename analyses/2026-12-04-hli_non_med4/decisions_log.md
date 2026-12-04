# Decisions log: hli genes in non-MED4 strains

The Plan dialog, step by step. Facts tagged [KG] come from knowledge-graph queries.

## Step 1 — the question and its size

**Facts the step relies on**
- [KG] Transcriptome experiments outside MED4 that change light: NATL2A extended darkness vs normal day–night cycle, alone and with Alteromonas (2 experiments, 3 time points each); NATL2A dark-tolerant vs parent co-culture on a day–night cycle (an evolved line, not a light change); MIT0604 UV shock (UV mainly damages DNA). No Synechococcus transcriptome experiment changes light.
- [KG] Non-light stresses outside MED4: nitrogen, iron, phosphorus (MIT9313); phosphorus (NATL2A); salt (AS9601, NATL1A); CO2 (MIT9312); DNA damage (MIT0604); phage and others in Synechococcus; plastic leachate (MIT9312, NATL2A); coculture (MIT9313, NATL2A, Synechococcus).
- [KG] The local development KG (build 2aef5f4f, uncommitted) is in use; this analysis also tests a new release of the template and tools.

| # | Decision | Decided by | Reason |
|---|---|---|---|
| 1.1 | Question: in strains other than MED4, are hli genes tied to light, or do they respond to other stresses too? | researcher | — |
| 1.2 | Mode: a test — the method is checked first on cases with a known answer, then applied to the question | researcher | — |
| 1.3 | Purpose: a fresh end-to-end run to check the new release; nothing from the earlier MED4 hli analysis's methods is reused | researcher | — |
| 1.5 | Question reworded: are hli genes part of a general stress response, and in which strains and which stresses? Light is one stress among the others | researcher | Light experiments are too few outside MED4 for a light-vs-stress contrast |
| 1.6 | Targets: every strain except MED4 with hli genes and a usable transcriptome experiment. MED4 light-onset experiments serve only as the known-answer check of the method | Claude proposed, researcher agreed | Hli induction at light onset in MED4 is the clearest known answer in the KG |
| 1.4 | Folder name 2026-12-04-hli_non_med4 | Claude proposed, researcher agreed | — |

**Open questions**
- None.
