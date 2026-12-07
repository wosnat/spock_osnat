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
