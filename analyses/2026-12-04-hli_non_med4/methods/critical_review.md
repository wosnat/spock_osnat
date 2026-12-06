# Critical review — methods milestone

**Pass 1, 2026-12-06.** Fresh `critic` agent; lens: data-integrity + interpretation. **No Blockers.** The critic checked every number in `notebook.md`, `controls.html` and the paper's methods sections against `methods/data/` and found them consistent, apart from Notes 6, 7 and 10. It also confirmed the sign convention of the MIT0604 mitomycin C table. The critic changed no files: `git status` afterwards showed only the usage log.

| # | Severity | Finding (summary) | Disposition |
|---|---|---|---|
| 1 | Concern | In MIT9313 tables that list only significant genes, the genome background (2,906 KG genes) is ~30% larger than the MIT9313 array (2,241). The approximate tests for 4 target units (iron, phosphorus, chitosan, viral organic matter) are therefore anti-conservative, possibly ~2× on p. This could decide the iron and phosphorus kind calls. Settle before any target hli result is opened. | **Settled by the researcher (M7, 2026-12-06):** pre-registered sensitivity reading with the array universe (2,241) for these 4 units, flagging any call it loses; headline unchanged. Added to the paper's Methods. |
| 2 | Concern | The ribosomal negative control passes (0 of 8 stress units up), but its flag cannot fire in practice. Growth slowdown shows as ribosomal proteins going *down* (MIT9313 nitrogen, phosphorus; NATL2A darkness). | **Fixed in wording** (notebook, paper). **Settled by the researcher (M8, 2026-12-06):** at analysis, each hli up call is shown beside whether ribosomal proteins are down in the same unit, as a description, not a test. |
| 3 | Concern | The comparison sets were not scored against the plan's expectations. Chaperones and oxidative stress are up in 0 stress units; photosystem II is up in NATL2A darkness and has no call in MIT9313 iron or phosphorus. | **Fixed:** an expected / observed / met table is in the notebook, and one sentence is in the paper. The same table goes into `controls.html` at the next rebuild. |
| 4 | Concern | The paper's "two changes after the plan" understates M3 (marker denominator set after the marker results were seen) and M5. | **Fixed:** the paper now lists the two settled choices, the three clarifications (M3, M5, M6) and the removal by rule, none of which changed an outcome. |
| 5 | Note | The power floor never decided testability; the paper didn't say so. Asks whether an inert floor was intended. | **Fixed** (paper sentence). The researcher kept the floor as defined (M9). |
| 6 | Note | "Floors 1–4 on target tests": one target-role row (NATL2A axenic darkness, sensitivity only) has floor 5. | **Fixed** (notebook). |
| 7 | Note | The notebook said "22 of 22" in one place and "28 of 28" in another. | **Fixed:** 28 of 28. |
| 8 | Note | The light-onset correction is over 3 testable conditions, but the plan says "over the 4 conditions"; this was not logged. | **Fixed:** logged as M6; calls unchanged. |
| 9 | Note | The light onset is a pipeline check on a strong known response, not a sensitivity estimate for the target strains. | **Fixed:** sentence added to the paper; red light's 2 of 7 mentioned. |
| 10 | Note | "Red light changed only 7 genes" should read "induced only 7" (7 up, 2 down). | **Fixed.** |
| 11 | Note | The time-point drops were not all for unmatched controls. | **Fixed:** the paper lists the plan's reasons. |
| 12 | Note | M2 costs nothing for targets: the partner experiment (9 up, 5 down) is not testable. | **Fixed:** added to M2. |
| 13 | Note | Mitomycin C changes 86% of genes, which independently supports the removal; the integrase check confirms the sign convention. | **Fixed:** added to M4. |
