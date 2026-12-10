# Evaluation milestone: critical review (interpretation only)

Reviewer: `critic`, cold read of paper.md (Discussion) and evaluation/. Trusted inputs: proposal, decisions_log, methods/, analysis/, evaluation/data.

**Verdict:** the set-level results and the cautious answer to Q2 hold up. Two conclusions reached past the evidence.

| # | Severity | Finding | Disposition |
|---|---|---|---|
| V1 | Blocker | "Responds to a change in light rather than light level" is not supported. Constant dark vs light = light-to-dark transfer run on separate days, with tiny significant-only tables; at gene level 4 responders were lower in the dark (0.5 h, infected), which the paper's own table scores as agreeing with Thompson 2016. Fig 5 does not measure light level within a study. The KG has no steady light-level contrast with hli measured (A.11). | **Fixed:** conclusion dropped. Q1 now says hli respond to a shift into light; dependence on steady light level is open. Constant-dark and light-level evidence described as what it is. |
| V2 | Blocker | Steglich "constitutive" support for the quiet group is not independent: it is the same arrays, which also feed the clustering. PMM1390 is strongly N-induced (Tolonen) and sits on the group boundary. | **Fixed:** "independently" removed. The row now reads "Consistent (same data)"; the Discussion states the circularity and PMM1390. |
| V3 | Concern | Schedule-extension reversal (responders higher in the dark arm) is missing from Q1. | **Fixed:** added to Q1 with the genome-wide flag and [interpretation] explanations (time-of-day gating, dawn response passed). |
| V4 | Concern | Steglich operon row omits linked PMM1317 (quiet, KG name "hli6") and treats PMM0815 as ns. | **Fixed:** all linked genes listed; PMM0815 shares PMM1396's probe; reading now "Mostly agrees". Added to the source-comparison caveat. |
| V5 | Concern | "Our calls carry no magnitude" is wrong: PMM0689 log2FC 1.0–3.4. | **Fixed:** magnitudes given (checked in hli_gene_calls.csv: 2.04, 3.45, 1.00; PMM1128 1.26, 1.96); reading "Partly disagrees (PMM0689), or a gene-mapping problem". |
| V6 | Concern | Bagby: the air-vs-t0 drop is recovery from handling stress; low-CO2 "up" partly means failure to recover. | **Fixed:** stated in Q2, the table and the caveats; "air was supplied" removed from relief. |
| V7 | Concern | Time-course features are presented as "fitting" the sink reading but do not discriminate it from a general stress response; phage brevity argues against it; alternatives (oxidative, handling, phage transcription) unnamed. | **Fixed:** "consistent with … equally with a general stress response", one bullet per feature, alternatives named. |
| V8 | Concern | The conserved genes "hardly changed" is wrong: they carry the most down-calls (PMM1482 down under low CO2, N deprivation 6/12 h, extended darkness). | **Fixed:** "rarely induced, but carry the most down-calls" (checked in hli_gene_calls.csv). |
| V9 | Concern | "New readings" for studies without KG statements is a novelty claim the KG cannot support. | **Fixed:** "the knowledge graph records no statement … we have not checked the papers themselves". |
| V10 | Concern | Missing caveats: re-reading not replication; dark/light separate days; Bagby t0; light onset = dark-to-dim shift; no steady light-level contrast; urea/cyanate induce; Steglich statement spreading. | **Fixed:** all added. |
| V11 | Note | Light-onset and DCMU results were seen during planning. | **Fixed:** stated in Q1 and the caveats. |
| V12 | Note | Tolonen's "hli10" might be PMM1390 (unverified; the KG lacks the numbering). | Left as is; the row already says we cannot tell which three. Numbering gap logged earlier (gaps_and_friction.md). |
| V13 | Note | Q2 conclusion strength is right. | No change. |
| V14 | Note | Follow-up "stress in darkness" would not separate the readings, since darkness stops growth. | **Fixed:** follow-up 1 now crosses stress with two or more acclimated light intensities; follow-up 2 added for steady light level. |

## Delta pass (interpretation)

No Blocker. V1–V11 and V14 confirmed in the text; spot-checks held except one count.

| # | Severity | Finding | Disposition |
|---|---|---|---|
| W1 | Concern | Thompson 2016: seven responders were down in the dark at 0.5 h (infected), not four; four is the KG-linked subset. | **Fixed** in both places. |
| W2 | Concern | "Responders correspond to the Bhaya/Lindell types" maps unverified designations, untagged; beyond A.14's background use. | **Fixed:** tagged [interpretation], "resembles", "we have not mapped their gene designations onto ours". |
| W3 | Note | Lindell 2004 expansion claim beyond the notebook summary. | Kept: the abstract states "phage may be mediating the expansion of the hli gene family" (web search, A.14). |
| W4 | Note | Thompson 2016 reading partial (uninfected: no change). | **Fixed:** "Agrees for infected cells; no change detected in uninfected cells". |
| W5 | Note | PMM0689 "as strong as induced genes" too broad. | **Fixed:** magnitudes per light. |
| W6 | Note | 55 µmol called "dim". | **Fixed:** "dim (13) or moderate (55)". |

## Frozen rerun delta pass (2026-12-10, KG 0.1.0-alpha.10)

Scope: changes to `paper.md` since 2812093 and the files they rest on; the four script edits. Lens: data-integrity + interpretation. Critic checked ~40 changed numbers against the data files; all matched. No Blockers. The critic wrote no files.

| # | Severity | Finding (critic, condensed verbatim) | Disposition |
|---|---|---|---|
| R1 | Concern | "This version" understates the change: calls also changed in blue and both white lights (PMM1384, PMM1385 ns → up), PMM1482 gained rows (blue ns → up), and the blue-light photosystem I call went down → neither; "all other experiments gave the same calls" holds only outside Steglich. | **Fixed:** paragraph now says calls changed in every light-onset comparison except green, lists PMM1482, and the blue-light PSI change. |
| R2 | Concern | "Read the same information as before" is wrong for the diel peaks: all 9 approved peaks move +4.0 h (`qc_diel_peaks_vs_approved.csv`, `delta_h`), 7 clusters newly gain a peak; `analysis/notebook.md` still gives the old values. Also Coculture HOT1A3 2016 light 10 → 27 µmol (dropped, A.8). | **Fixed:** paragraph says peaks move by 4 h and no paper result uses them; superseded note added to `analysis/notebook.md`. The coculture light change affects no result (A.8); recorded here. |
| R3 | Concern | Thompson 2016 row: "PMM0689 (hli22) unchanged", but `hli_gene_calls.csv` has PMM0689 down in Phage lysate (dark) at 2.5 h (−1.16) and 4.5 h (−1.29), fitting "Diminished transcripts included hli22". | **Fixed:** row reports the dark-lysate decreases; reading "agrees … and for the decrease of hli22". |
| R4 | Concern | Steglich light-onset row reads "Consistent (same data)", but the quoted sentences name gene groups, not induction; in red only 2 of the 8 own-signal genes are up (others log2fc 1.14–1.68, ns). | **Fixed:** row states the earlier release's "induced in all colours except green", gives the red-light result, reading "Agrees for blue and white; for red, the table's own marks support only 2 of the 8". |
| R5 | Note | The operon sentence maps to 3 genes; the three sentences link 11 genes, PMM1397 via the separate hli8 sentence. | **Fixed:** "maps these to 11 MED4 genes, and PMM1397 (hli8) through a separate sentence". |
| R6 | Note | hli8 red log2fc 1.14 is above the 2-fold cut; it fails on FDR, not fold change. | **Fixed:** "a 2.2-fold change the table does not mark at its FDR". |
| R7 | Note | Tolonen: at 24 h PMM0690 is higher than PMM1390 (2.87 vs 2.64). | **Fixed:** 24 h ranking added. |
| R8 | Note | Lindell: the phage table is up-only, so "unchanged" should be "not induced". | **Fixed.** |
| R9 | Note | "The other six are quiet throughout": each now has `n_up` = 1 (`explore_D5_conservation.csv`). | **Fixed:** "were up in at most one call each". |
| R10 | Note | Johnson 2026 statement is about the HLI iModulon, attached to a KEGG pathway, not hli genes. | **Fixed:** "(for one study, about an *hli*-named regulon)". |
| R11 | Note | Bagby handling honest; "as recorded in the earlier knowledge-graph release" can't be checked against the current release; citing the paper's page would be stronger. | **Deferred:** the KG no longer holds the sentence and Rule 1 keeps us off the paper itself; the wording states the source. Researcher may choose to cite the page. |

### Cold reader (same pass)

| Point | Disposition |
|---|---|
| "This version" doesn't say whether conclusions changed; one sentence packs four changes; script-wording parenthesis opaque | **Fixed:** opens with "The conclusions are unchanged…"; split into short sentences; script detail reduced to one plain sentence. |
| Steglich "modest to minor" row: real disagreement or mapping problem left unresolved | **Kept as is:** the KG cannot say which; the row says both and notes the rows are new in this release. |
| "Consistent (same data)" circular | **Fixed:** "re-reads the source's own arrays". |
| DCMU / darkness paragraph has no closing sentence | **Fixed:** closing sentence added, pointing to the Discussion. |
| Terms (DCMU, responders, quiet genes, reference sets) | **Not changed:** each is defined earlier in Methods or Results; the reader read excerpts only. |
