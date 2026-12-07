# Critical review — evaluation milestone

## Pass 1 (after the darkness re-reading, commit 7630b54), 2026-12-07

A fresh critic (data-integrity + interpretation) checked the following and found every number right:
- the source-paper facts (the Biller 2018 PDF and Table S4A);
- every number in the rewritten Results and Supplementary Text;
- the MED4 verdicts and Figs E1–E2.

It found no Blockers, 6 Concerns and 11 Notes.

| # | Severity | Finding | Disposition |
|---|---|---|---|
| C1 | Concern | Results opened with "three kinds" before the planned answer; setting darkness aside was not marked as decided after the results; Methods still gave darkness as a stress example | **Fixed:** the section now opens with the planned 4 of 6 / p = 0.12, then the re-reading, explicitly after the results; Methods points to it |
| C2 | Concern | "Copy number does not explain the difference" too strong; the pooled 35% vs 28% hides opposite strain trends (AS9601 9/9 vs 2/8) | **Fixed:** "copy number alone does not explain"; within-strain single-copy vs conserved (≥ in all 5 strains); multi- vs single-copy stated per strain (`wd_per_strain.csv`, script 08) |
| C3 | Concern | The core/accessory gap attributed to NATL1A; it comes from both NATL strains (without them 68% vs 59%); supplementary strain values included darkness, unlabelled | **Fixed:** text and supplementary values without darkness |
| C4 | Concern | Fig. E1 b, c include darkness, unlabelled, and show the opposite copy-number order | **Fixed:** redrawn without darkness and labelled |
| C5 | Concern | E29 strengthened contradicts E15; the E14 label was about copy number while the value was breadth; E17 strengthened on 2 events; E27 strengthened on a low-power null | **Fixed:** E29 and E17 → can't tell; E14 relabelled "responders are Prochlorococcus-specific"; E27 → consistent |
| C6 | Concern | "Strengthened" used for same-study, other-strain evidence | **Fixed:** new verdict "consistent (same study, other strain)" for E09, E12, E13, E18, E20, E27; E07 → can't tell (NATL1A null where 2.7% of all genes rose) |
| N1 | Note | "37 of 38" is a count from Table S4A, not stated in the paper text | **Fixed:** "the study's periodicity table marks…" |
| N2 | Note | 40 h is mid-morning; 48 h is at lights-off | **Fixed** |
| N3 | Note | "light-grown controls" may read as continuous light | **Fixed:** "controls sampled in their light period" |
| N4 | Note | The GEO counts in the source folder could check the controls' hli peak time | Offered to the researcher; not run |
| N5 | Note | With-darkness figures unlabelled in the Supplementary Text; "15 of 20" is with darkness | **Fixed:** labelled; 17 of 20 without |
| N6 | Note | "three do not" may read as "no slower growth"; plastic leachate impairs growth (Tetu 2019) | **Fixed** |
| N7 | Note | E19 and E05 reasons lean on darkness | **Fixed** |
| N8 | Note | Stale evidence text for E15 and E05 in med4_claims.csv | **Fixed** in script 02 |
| N9 | Note | Notebook stale and its sections empty | **Fixed** |
| N10 | Note | "17 of 22" can't be read from any figure (figures include darkness) | Recorded: stated in text; `wd_group_shares.csv` |
| N11 | Note | Abstract and Discussion empty | Next step |

## Pass 2 (NATL2A darkness taken out of the paper, commit cd4836c), 2026-12-07

A fresh critic checked every number in the revised Results, Extended Methods and Supplementary Text against `fig_nodark_*`, `wd_*` and `wd_per_strain.csv`, and looked at all six figures. All numbers match. It found no Blockers, 4 Concerns and 8 Notes.

| # | Severity | Finding | Disposition |
|---|---|---|---|
| C1 | Concern | "Five kinds that remained" and p = 0.18 given before the reader learns darkness was set aside; Methods has no pointer | **Fixed:** flagged at first use; Methods pointer |
| C2 | Concern | Title, Question and Background still promise a light comparison outside MED4 | **Fixed in Results:** the light part cannot be answered outside MED4. Title / Question wording left for the researcher |
| C3 | Concern | Table S5 cites the with-darkness files; `wd_per_strain.csv` and `fig_nodark_scores_difference.csv` unlisted | **Fixed** |
| C4 | Concern | "Differ in timing" heading left over from darkness | **Fixed:** "differ in size and build-up" |
| N1 | Note | Our inference attributed to the source study | **Fixed:** "the design of the source study showed" |
| N2 | Note | Wrong "therefore" (darkness left out because of the falls) | **Fixed** |
| N3 | Note | Corrected p values come from the planned correction, which includes darkness | **Fixed:** stated in Extended Methods |
| N4 | Note | Fig. S1 caption mentions darkness | **Fixed** |
| N5 | Note | Fig. S3: "axenic (re-read)" label, grey slivers unexplained, p not said to be corrected | **Fixed:** figure labels and caption |
| N6 | Note | "(11 in extended darkness)" unclear | **Fixed** |
| N7 | Note | MED4 darkness columns may confuse | **Fixed:** caption clause |
| N8 | Note | "Genes in each strain" lacks a lead-in | **Fixed** |

## Pass 3 (final: Abstract, Discussion, Fig. 4, Supplementary Discussion; commit ec6ab4b), 2026-12-07

A fresh critic checked the new parts against the data, the plan and the decisions log. Its counts all checked out, including the urea counterfactual, which it recomputed. It found no Blockers, 9 Concerns and 8 Notes, all fixed in wording or figure labels.

| # | Severity | Finding | Disposition |
|---|---|---|---|
| C1 | Concern | Abstract: "slower growth does not explain the response" is causal | **Fixed:** "not simply a sign of slower growth" |
| C2 | Concern | "Copy number did not explain" reverted from "alone"; it is post hoc | **Fixed:** "alone" everywhere; marked descriptive |
| C3 | Concern | "Carried by" stated as fact; the pooled ratio hides that the NATL strains barely rose | **Fixed:** "descriptively … mainly"; NATL strains stated in the Discussion |
| C4 | Concern | "Expanded … narrower role" reads as an untested evolutionary claim | **Fixed:** "One interpretation, not tested here …"; "other, perhaps specialised, roles" |
| C5 | Concern | The urea dependence had disappeared (without darkness, p = 0.049 had hli not risen with urea) | **Fixed:** restored in Results, computed by `evaluation/scripts/10_urea_counterfactual.py`; urea as possible mild N limitation added to the Discussion and caveats |
| C6 | Concern | Abstract and table lead with post-hoc counts; the pooled 30%/11% labelled planned | **Fixed:** the Abstract gives both p values and marks darkness as set aside after the results; the table leads with the planned counts and labels the pooled shares exploratory |
| C7 | Concern | Fig. 4 shows salt as two kinds; the Abstract omits NATL1A | **Fixed:** salt "in one of two strains"; Fig. 4 shows one salt box |
| C8 | Concern | The urea arrow merged into the stress flow | **Fixed:** separate dashed arrow; bars labelled stress-only |
| C9 | Concern | Caveats missing or not tied to findings (salt one time point, no markers for salt or plastic, positive-control sensitivity, urea, identical copies); "did stress the cells" overclaimed | **Fixed:** caveats grouped by the finding they limit; Results sentence limited to the experiments with markers |
| N1 | Note | AS9601 statement embellished | **Fixed:** quotes "many of the highly expressed genes", direction not stated |
| N2 | Note | Independent MED4 publications agree with the Prochlorococcus-specific pattern | Recorded; outside the scope "outside MED4" |
| N3 | Note | The MED4 summary omits the iron divergence and two consistent rows; "test" too strong | **Fixed** |
| N4 | Note | Two tables numbered 1 | **Fixed:** the findings table is unnumbered ("Summary of findings") |
| N5 | Note | Stale pointer to the Discussion | **Fixed** |
| N6 | Note | Abstract states the MED4 result as fact | **Fixed:** "an earlier, exploratory analysis … suggested" |
| N7 | Note | Title and Question promise light | **Fixed:** researcher chose title B; Question states that light is only via the MED4 control |
| N8 | Note | Ribosomal row label | **Fixed:** "description added before the hli results" |
