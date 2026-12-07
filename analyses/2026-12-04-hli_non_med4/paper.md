# hli genes in non-MED4 strains: light or other stresses?

## Abstract

## Question

Are the high-light-inducible (*hli*) genes of *Prochlorococcus* part of a general stress response, and if so in which strains and under which stresses? We ask this in the *Prochlorococcus* strains other than MED4 that have transcriptome experiments under stress (AS9601, MIT0604, MIT9312, MIT9313, NATL1A and NATL2A), treating light as one stress among the others. The question was framed as a test: the prediction, controls and decision rule were fixed before any *hli* result in these strains was examined. A second, descriptive question asks whether *hli* genes in ortholog groups found only in *Prochlorococcus* respond differently from those shared with *Synechococcus*.

## Background

*hli* genes encode small, single-helix proteins related to the chlorophyll a/b-binding family. The family is large and uneven across *Prochlorococcus* strains: from 9 genes in MIT9313 and MIT9303 to 41 in NATL1A and NATL2A. Every *Prochlorococcus* strain carries the same four *hli* genes in ortholog groups shared with *Synechococcus*, each as a single copy. The remainder (5 to 37 genes per strain) fall in ortholog groups found only in *Prochlorococcus*, and most of them have a second, often near-identical copy in the same genome, frequently next to it. Such a family could serve a single purpose, protection against excess light, or respond to many kinds of stress, perhaps with the expanded *Prochlorococcus*-only copies carrying the broader response.

An earlier analysis of MED4 found *hli* genes induced by light and also under several other stresses, with one group of genes responding and another staying quiet; that split was noticed only after the results were seen. MED4 is therefore used here as a reference, not as evidence. Outside MED4, the knowledge graph used here holds transcriptome experiments on salt (Al-Hosani et al. 2015; He et al. 2022), extended darkness (Biller et al. 2018), nitrogen deprivation (Tolonen et al. 2006), iron starvation (Thompson et al. 2011), phosphate starvation (Martiny et al. 2006), DNA damage (Hackl et al. 2023) and plastic leachate (Tetu et al. 2019), together with comparisons that are not stresses, such as growth on alternative nitrogen sources (Tolonen et al. 2006), coculture with a heterotrophic bacterium (Aharonovich & Sher 2016), chitosan or viral lysate addition (Capovilla et al. 2023; Fang et al. 2019) and free-living versus biofilm cells (Anjur-Dietrich et al. 2026). Because most kinds of stress were measured in a single strain, stress and strain cannot be fully separated, and among these experiments only one strain has one that changes the light.

## Methods

Full details are given in the Extended Methods.

**Data.** We used published transcriptome experiments (RNA-seq and microarray) in *Prochlorococcus* strains other than MED4, as integrated in a multi-omics knowledge graph (Supplementary Table S1). For each experiment we used the list of genes that the original study called significantly up or down; we did not re-analyse raw data.

**Experiments and how they were grouped.** Before looking at any *hli* result, we sorted the experiments into three classes. Stress experiments expose cells to a stress (for example salt, darkness or nitrogen deprivation). Not-stress experiments compare conditions that are not expected to stress the cells (for example growth on a different nitrogen source, chitosan addition, free-living versus biofilm cells, or MIT9313 grown with a heterotrophic bacterium at low density). A third class holds comparisons that fit neither, such as elevated CO₂, an evolved strain, or other cocultures with a heterotrophic bacterium (for example MIT9313 at high density, where the source study reports growth inhibition); these are reported but do not enter the test. Some studies compared several treatments against one shared control. Counting each of these separately would count the same control several times, so treatments sharing a control were combined and counted once. Below, "experiment" means such a combined comparison, and "dataset" a single published comparison within it. MED4 was analysed in the same way as a reference, but it does not enter any result.

**hli genes.** *hli* genes were collected from curated ortholog groups, from gene names and products, and from broader ortholog groups, leaving out related genes with other known roles (Supplementary Table S2). Each gene was placed in its Cyanorak ortholog group. Groups found in *Synechococcus* or *Cyanobium* as well as *Prochlorococcus* are called shared; the others are called *Prochlorococcus*-only. A *Prochlorococcus*-only group present in all nine *Prochlorococcus* strains studied is called core, and the rest accessory.

**Asking whether hli genes respond as a set.** For each sampled time point, we asked whether *hli* genes were over-represented among the genes the study called up, and separately among those it called down (one-sided Fisher's exact test). A time point was used only if at least 10 genes changed in that direction, because with fewer changed genes the test has almost no power. The time points of an experiment, and the datasets within it, were then combined into one p value (Simes method), and p values were corrected for the number of experiments tested (Benjamini–Hochberg). *hli* was called up or down in an experiment when the corrected p was below 0.05.

**How the result was to be read, fixed in advance.** A kind of stress counted as raising *hli* if *hli* rose in at least one of its experiments. An experiment in which *hli* rose at some time points and fell at others counted as a rise. The answer was then read in steps:
- If fewer than four kinds of stress could be tested, there was too little data.
- If *hli* rose under no kind of stress, *hli* is not induced by stress.
- If it rose under fewer than half of the kinds tested, the response is specific to those stresses.
- Otherwise the response is broad, and we asked whether it is specific to stress, by comparing how often *hli* rose in stress and in not-stress experiments (one-sided Fisher's exact test). With fewer than three testable not-stress experiments this comparison cannot be made. A p value below 0.05 would indicate a general stress response; otherwise stress selectivity is not shown.

**Controls.** To check that the method finds a response that is known to exist, we required it to detect the rise of *hli* when MED4 is moved from darkness into light (Steglich et al. 2006), in at least three of four light conditions. To check that each stress experiment really stressed the cells, we looked at genes known to respond to that stress (for example nitrogen-assimilation genes under nitrogen deprivation). A dataset was kept only if at least half of its measured marker genes rose; datasets that failed were removed. Ribosomal-protein genes, which are not expected to rise under stress and often fall when growth slows, served as a negative control and as a sign of slower growth. Chaperone, oxidative-stress and photosystem II genes were tested in the same way for comparison.

**Gene-by-gene description.** To see which *hli* genes respond, each gene was called up, down or unchanged at each time point from the study's own significance calls, and then summarised for each experiment as up, down, both (up at one time point and down at another) or unchanged. We counted, for each ortholog group and for *Prochlorococcus*-only and shared genes overall, the share of gene–experiment pairs in which the gene rose, separately under stress and under not-stress conditions. To judge whether a share is high, we computed the same share for all other genes in the same experiments. This part is descriptive; no p values were computed.

## Results

### *hli* genes rise under four of six kinds of stress, and in one comparison that is not a stress

The controls behaved as expected. In MED4, the method detected the rise of *hli* in all three light conditions that could be tested, the minimum required; red light changed too few genes to test (Supplementary Fig. S1a). In the stress experiments with marker genes, the markers rose as expected under nitrogen, iron and phosphate starvation in MIT9313 (Supplementary Fig. S1b). The two DNA-damage datasets in MIT0604 (UV and mitomycin C) showed fewer than half of their DNA-repair markers rising, so they were removed. This left six kinds of stress, in eight experiments across five strains, and six not-stress experiments.

*hli* genes rose as a set under four of the six kinds of stress (Fig. 1a):
- salt, in AS9601 (corrected p = 2.9 × 10⁻⁴);
- extended darkness, in NATL2A (1.2 × 10⁻¹³);
- nitrogen deprivation, in MIT9313 (3.1 × 10⁻⁸);
- plastic leachate, in MIT9312 (2.9 × 10⁻⁹) and NATL2A (1.2 × 10⁻³).

They did not rise under iron or phosphate starvation in MIT9313, nor under salt in NATL1A. Of the six not-stress experiments, *hli* rose in one: MIT9313 grown on alternative nitrogen sources (1.6 × 10⁻⁹), a rise that came from growth on urea.

Because *hli* rose under four of six kinds of stress, more than half, the response counts as broad. We then asked whether it is specific to stress. *hli* rose in five of eight stress experiments and in one of six not-stress experiments. This difference was not significant (p = 0.12; Fig. 1b). By the rule set in advance, the answer is a broad response whose specificity to stress could not be shown.

This answer sits close to the thresholds in both directions:
- Four kinds of stress raised *hli*, against a threshold of three. Salt and plastic leachate each had two experiments, so each had two chances to count.
- The darkness response included a fall as well as a rise (corrected p for the fall 1.6 × 10⁻⁹).
- The salt result rests on a single time point in one of two strains.
- Had *hli* not risen with urea, the stress comparison would have given p = 0.028 (computed after the result, for illustration only).

The test also has little power. Only eight stress and six not-stress experiments were available, and most kinds of stress were measured in a single strain, so the effect of a stress cannot be told apart from the strain it was measured in.

These calls do not depend on how the *hli* genes were counted. Many *hli* genes sit next to each other or are near-identical copies, so one signal could be counted several times. Treating each run of neighbouring *hli* genes as a single gene, or counting identical copies once, removed none of the rises above, and neither did adding six short genes that may or may not be *hli* genes. The darkness result came from NATL2A grown together with a heterotrophic bacterium. In the same experiment without the bacterium, *hli* still rose, but the fall was not seen (Supplementary Text).

![Fig. 1. hli genes respond as a set under four of six kinds of stress, and in one comparison that is not a stress. (a) Each row is one experiment. Bars show how strongly hli genes were over-represented among the genes that rose (right, orange) or fell (left, blue), as −log10 of the corrected p value; dashed lines mark corrected p = 0.05, and grey bars are not significant. Experiments are grouped into stress, not stress, and other comparisons that are neither; strains other than MED4 are above, MED4 (shown for reference) below. The right-hand column shows whether ribosomal-protein genes fell in the same experiment. n.t., not testable (too few genes changed, or, for MIT0604, removed because its marker genes did not respond). (b) Number of stress and not-stress experiments in which hli rose. One-sided Fisher's exact test, p = 0.12. MED4 has only two not-stress experiments, too few to test.](analysis/figures/paper/fig1.png)

### The rises differ in timing, and two coincide with lower ribosomal-protein expression

Looking at the individual time points shows that the four responses are not alike (Fig. 2):
- **Darkness (NATL2A).** The response changed direction. After 1 h of darkness 9 of 41 *hli* genes rose; after 5 h, 28 fell; after 13 h, 31 rose.
- **Nitrogen deprivation (MIT9313).** The response built up over time, from 2 of 9 *hli* genes up after 6 h to 7 of 9 after 48 h.
- **Plastic leachate.** In MIT9312 most *hli* genes rose (14 of 25 with leachate from high-density polyethylene, HDPE, and 18 of 25 with leachate from polyvinyl chloride, PVC). In NATL2A only a few did (2 and 5 of 41).
- **Salt (AS9601).** 11 of 21 *hli* genes rose, in a single comparison of salt-acclimated cells.

The darkness experiment compared cells in prolonged darkness with control cells kept on a day–night cycle. The data do not say whether the control cells were in light or in darkness at each sampling time. The up–down–up pattern could therefore partly reflect the control's own light cycle; this cannot be checked here.

A rise in *hli* could reflect a response to the stress itself or come with slower growth. To look for a sign of slower growth, we looked at ribosomal-protein genes, which often fall when growth slows; because stress itself slows growth, this cannot separate the two, only show where slower growth is likely. They fell in the same experiment as the *hli* rise under nitrogen deprivation and under darkness, but not under salt or plastic leachate (Fig. 1a, right column). They rose in no stress experiment (Supplementary Fig. S1c). So two of the four *hli* rises come with a sign of slower growth. The other two show no such sign in ribosomal proteins, although under plastic leachate in MIT9312 the fall in ribosomal proteins only just missed significance (corrected p = 0.077).

![Fig. 2. The time course behind each stress result. Each panel is one stress experiment; bars show the share of the strain's hli genes that rose (orange, above zero) or fell (blue, below zero) at each sampling time. n, number of hli genes measured; asterisk, a time point significant before correction; grey tick, a time point tested where no hli gene changed; n.t., not testable. Strains other than MED4 are above, MED4 (shown for reference) below. Because n differs between strains, bar heights should not be compared between panels. MIT9313 and three of the MED4 experiments were measured by microarray, the others by RNA-seq.](analysis/figures/paper/fig2.png)

### *Prochlorococcus*-only *hli* genes changed more often than shared ones (descriptive)

We next asked which *hli* genes carry these responses, and in particular whether genes found only in *Prochlorococcus* behave differently from the four genes shared with *Synechococcus*. Across the strains other than MED4, under stress:
- *Prochlorococcus*-only *hli* genes rose in 41% of cases (64 of 155 gene–experiment pairs);
- shared *hli* genes rose in 16% (5 of 32);
- all other genes in the same experiments rose in 7.8% (Fig. 3c).

*Prochlorococcus*-only genes also fell more often than shared genes (17% against 9%), so they changed more in both directions, not only upward. Within the *Prochlorococcus*-only genes, those in core groups rose in 50% of cases and those in accessory groups in 38%; both are above the shared genes.

Looking group by group, 19 of the 22 ortholog groups rose more often under stress than genes in general (Fig. 3a, b). This includes three of the four shared groups, so shared genes are not silent; they respond less often. This comparison needs care for two reasons. First, how often genes in general rose differs a lot between strains, from 2.0% in MIT9313 to 17.8% in MIT9312, and the overall rate mixes these. Second, many groups rest on only a few gene–experiment pairs. Of the three groups that never rose under stress, one is a shared group (CK_00001058), which instead fell under darkness and nitrogen deprivation, and two are small accessory groups. The two core groups with the most data rose in 48% (CK_00002025, 25 pairs) and 67% (CK_00002026, 12 pairs) of cases. Scores computed gene by gene within each strain point the same way, but the difference comes mostly from AS9601 and MIT9312 (Supplementary Fig. S2).

It is less clear whether these genes respond to stress specifically. *Prochlorococcus*-only genes also rose in not-stress experiments (7 of 37 cases), as did shared genes (3 of 24). But the not-stress experiments come from different strains (MIT9301, MIT9303 and MIT9313) than most of the stress experiments, so the two cannot be compared directly. MIT9313 is the only strain with both kinds of experiment. Within it, *Prochlorococcus*-only genes rose in 6 of 15 stress cases and 6 of 20 not-stress cases, and shared genes in 2 of 12 and 1 of 16 (Fig. 3c). These are small numbers, and the difference is modest.

Two limits apply to this whole comparison. The shared side is only four genes in each strain, all single-copy, while most *Prochlorococcus*-only genes have several copies, so we cannot tell whether a difference comes from how widespread a group is or from how many copies it has. And this comparison was planned as a description, not as a test.

![Fig. 3. How often each hli ortholog group changed under stress and under not-stress conditions. (a) Each row is one Cyanorak ortholog group, marked shared (with Synechococcus/Cyanobium), core or accessory (Prochlorococcus-only). Each column is a kind of stress, or all not-stress experiments together. Bars give the share of the group's gene–experiment pairs in which the gene rose (orange) or fell (blue); a grey line means measured with no change, and a blank means not measured. MED4 and Synechococcus WH8102 are shown for reference. (b) Strains other than MED4 only: the share of each group's gene–experiment pairs that rose under stress (dot) and under not-stress conditions (ring). Vertical lines give the same share for all other genes (solid, stress; dashed, not stress). ≠ marks groups whose stress and not-stress values come from different strains. (c) The same share for all Prochlorococcus-only and all shared hli genes together: pooled over the strains other than MED4, within MIT9313 alone (the only strain with both kinds of experiment), and in MED4. Descriptive; no p values.](analysis/figures/paper/fig3.png)

## Discussion

## References

The studies whose data were analysed are listed here; those not cited in the text appear in Supplementary Table S1.




- Dikla Aharonovich, Daniel Sher (2016). Transcriptional response of Prochlorococcus to co-culture with a marine Alteromonas: differences between strains and the involvement of putative infochemicals. *The ISME Journal*. https://doi.org/10.1038/ismej.2016.70
- Sumaya Al-Hosani, Mai M. Oudah, Andreas Henschel, Lina F. Yousef (2015). Global transcriptome analysis of salt acclimated Prochlorococcus AS9601. *Microbiological Research*. https://doi.org/10.1016/j.micres.2015.04.006
- Maya I. Anjur-Dietrich, Katelyn G. Jones, James I. Mullet, Nhi Vo, Kurt G. Castro, Sierra M. Parker, Sallie W. Chisholm (2026). Biofilm formation and dynamics in the marine cyanobacterium Prochlorococcus. *Nature Communications*. https://doi.org/10.1038/s41467-026-77598-7
- Sarah C Bagby, Sallie W Chisholm (2015). Response of Prochlorococcus to varying CO2:O2 ratios. *ISME Journal*. https://doi.org/10.1038/ismej.2015.36
- Marcelo Malisano Barreto Filho, Zhiying Lu, Melissa Walker, J. Jeffrey Morris (2022). Community context and pCO 2 impact the transcriptome of the “helper” bacterium Alteromonas in co-culture with picocyanobacteria. *ISME Communications*. https://doi.org/10.1038/s43705-022-00197-2
- Steven J Biller, Allison Coe, Sallie W Chisholm (2016). Torn apart and reunited: impact of a heterotroph on the transcriptome of Prochlorococcus. *The ISME Journal*. https://doi.org/10.1038/ismej.2016.82
- Steven J. Biller, Allison Coe, Sara E. Roggensack, Sallie W. Chisholm (2018). Heterotroph interactions alter Prochlorococcus transcriptome dynamics during extended periods of darkness. *mSystems*. https://doi.org/10.1128/mSystems.00040-18
- Giovanna Capovilla, Rogier Braakman, Gregory P. Fournier, Thomas Hackl, Julia Schwartzman, Xinda Lu, Alexis Yelton, Krista Longnecker, Melissa C. Kido-Soule, Elaina Thomas, Gretchen Swarr, Alessandro Mongero, Jack G. Payette, Kurt G. Castro, Jacob R. Waldbauer, Elizabeth B. Kujawinska, Otto X. Cordero, Sallie W. Chisholm (2023). Chitin utilization by marine picocyanobacteria and the evolution of a planktonic lifestyle. *Proceedings of the National Academy of Sciences*. https://doi.org/10.1073/pnas.2213271120
- Allison Coe, Rogier Braakman, Steven J. Biller, Aldo Arellano, Christina Bliem, Nhi N. Vo, Konnor von Emster, Elaina Thomas, Michelle DeMers, Claudia Steglich, Jef Huisman, Sallie W. Chisholm (2024). Emergence of metabolic coupling to the heterotroph Alteromonas promotes dark survival in Prochlorococcus. *ISME Communications*. https://doi.org/10.1093/ismeco/ycae131
- Xiaoting Fang, Yaxin Liu, Yao Zhao, Yue Chen, Riyue Liu, Qi-Long Qin, Gang Li, Yu-Zhong Zhang, Wan Chan, Wolfgang R. Hess, Qinglu Zeng (2019). Transcriptomic responses of the marine cyanobacterium Prochlorococcus to viral lysis products. *Environmental Microbiology*. https://doi.org/10.1111/1462-2920.14513
- Thomas Hackl, Raphaël Laurenceau, Markus J. Ankenbrand, Christina Bliem, Zev Cariani, Elaina Thomas, Keven D. Dooley, Aldo A. Arellano, Shane L. Hogle, Paul Berube, Gabriel E. Leventhal, Elaine Luo, John M. Eppley, Ahmed A. Zayed, John Beaulaurier, Ramunas Stepanauskas, Matthew B. Sullivan, Edward F. DeLong, Steven J. Biller, Sallie W. Chisholm (2023). Novel integrative elements and genomic plasticity in ocean ecosystems. *Cell*. https://doi.org/10.1016/j.cell.2022.12.006
- Xiayu He, Huan Liu, Lijuan Long, Junde Dong, Sijun Huang (2022). Acclimation and stress response of Prochlorococcus to low salinity. *Frontiers in Microbiology*. https://doi.org/10.3389/fmicb.2022.1038136
- Gwenn MM Hennon, J Jeffrey Morris, Sheean T Haley, Erik R Zinser, Alexander R Durrant, Elizabeth Entwistle, Terje Dokland, Sonya T Dyhrman (2018). The impact of elevated CO 2 on Prochlorococcus and microbial interactions with ‘helper’ bacterium Alteromonas. *The ISME Journal*. https://doi.org/10.1038/ismej.2017.189
- Zachary Johnson, Natalie C. Sadler, Marci R. Garcia, Xiaolu Li, Jordan Rozum, Lindsey Anderson, Tong Zhang, Song Feng, Wei-Jun Qian, Margaret S. Cheung, Pavlo Bohutskyi (2026). Extreme genome reduction selectively retains modular regulatory architecture in Prochlorococcus MED4: conserved transcriptional modules reveal core physiological regulatory programs. *bioRxiv*. https://doi.org/10.64898/2026.04.15.718746
- Adam C. Martiny, Maureen L. Coleman, Sallie W. Chisholm (2006). Phosphate acquisition genes in Prochlorococcus ecotypes: Evidence for genome-wide adaptation. *PNAS*. https://doi.org/10.1073/pnas.0601301103
- Claudia Steglich, Matthias Futschik, Trent Rector, Robert Steen, Sallie W. Chisholm (2006). Genome-Wide Analysis of Light Sensing in Prochlorococcus. *Journal of Bacteriology*. https://doi.org/10.1128/JB.01097-06
- Vera Tai, Ian T. Paulsen, Katherine Phillippy, D. Aaron Johnson, Brian Palenik (2009). Whole-genome microarray analyses of Synechococcus–Vibrio interaction. *Environmental Microbiology*. https://doi.org/10.1111/j.1462-2920.2009.01997.x
- Sasha G Tetu, Bianca Brahamsha, Daniel A Johnson, Vera Tai, Katherine Phillippy, Brian Palenik, Ian T Paulsen (2009). Microarray analysis of phosphate regulation in the marine cyanobacterium Synechococcus sp. WH8102. *The ISME Journal*. https://doi.org/10.1038/ismej.2009.31
- Sasha G. Tetu, Indrani Sarker, Verena Schrameyer, Russell Pickford, Liam D.H. Elbourne, Lisa R. Moore, Ian T. Paulsen (2019). Plastic leachates impair growth and oxygen production in Prochlorococcus, the ocean^s most abundant photosynthetic bacteria. *Communications Biology*. https://doi.org/10.1038/s42003-019-0410-x
- Anne W Thompson, Katherine Huang, Mak A Saito, Sallie W Chisholm (2011). Transcriptome response of high- and low-light-adapted Prochlorococcus strains to changing iron availability. *The ISME Journal*. https://doi.org/10.1038/ismej.2011.49
- Luke R. Thompson, Qinglu Zeng, Sallie W. Chisholm (2016). Gene Expression Patterns during Light and Dark Infection of Prochlorococcus by Cyanophage. *PLOS ONE*. https://doi.org/10.1371/journal.pone.0165375
- Andrew C Tolonen, John Aach, Debbie Lindell, Zackary I Johnson, Trent Rector, Robert Steen, George M Church, Sallie W Chisholm (2006). Global gene expression of Prochlorococcus ecotypes in response to changes in nitrogen availability. *Molecular Systems Biology*. https://doi.org/10.1038/msb4100087
- Osnat Weissberg, Dikla Aharonovich, Daniel Sher (2025). Transcriptomic and Proteomic Analysis Reveals Nitrogen Recycling as a Core Mechanism for Prochlorococcus Prolonged Survival. *bioRxiv*. https://doi.org/10.1101/2025.11.24.690089

## Supplementary information

### Extended Methods

**Data and software.** All data came from the multiomics knowledge graph (development build of 2026-12-05), queried with the multiomics-explorer package (version 0.1.0-alpha.6, commit ca3c032) inside the Spock research template (version 0.2.0-alpha.2, commit 82271c9). We used only transcriptome experiments (RNA-seq and microarray). For each one we took the genes the original study reported as significantly up or down, as published. Supplementary Table S1 lists every experiment with its source publication, its class and its sampling times.

**What was fixed in advance.** Before we looked at any *hli* result in these strains, a written plan fixed the prediction, the gene sets, the class of every experiment, the rules for when a time point can be tested, the controls and the rule for reading the result. A few details were settled after the plan but still before any *hli* result was seen:
- Two choices the plan had left open were made: which genes form the oxidative-stress set, and that pairs of experiments whose shared control could not be confirmed would be combined.
- Three rules were stated more precisely. Marker genes are counted by name, out of those measured; this was set after the marker results were seen. The rule that the *hli* set must be large enough to reach significance at all was defined exactly (see "The set test in detail"). The light-control correction covers only the conditions that could be tested.
- The marker rule removed the DNA-damage experiments.
- Two additions were made: a check of the approximate MIT9313 tests (below), and the report of ribosomal-protein genes beside each *hli* rise.

None of these changed the result.

**Finding the hli genes.** We used three routes. First, the 36 curated Cyanorak ortholog groups named "high light inducible protein". Second, a search of gene names and products. Third, broader eggNOG ortholog groups (at the level of all cyanobacteria) that contain known *hli* genes. Related genes with other known roles were left out: ferrochelatase, the *Prochlorococcus* light-harvesting proteins, CP43, IsiA and Psb34. Some short genes inside *hli* gene clusters carry the chlorophyll a/b-binding domain or the *hli* sequence motif; these were checked and added. Six other short genes have only a weak motif and no *hli* neighbours. Because we could not be sure they are *hli* genes, they were kept out of the main set and used only in a check. The final set has 9 to 41 genes per *Prochlorococcus* strain, 259 genes in 16 strains. Before any expression data were read, neighbouring *hli* genes (at most three other genes apart, on the same contig) were grouped into blocks.

**Comparison and marker genes.** Four comparison sets came from Cyanorak functional categories: ribosomal proteins (K.2), photosystem II (J.8), chaperones (D.4) and oxidative stress (D.1.4). Marker genes for each stress were chosen by exact gene name:
- nitrogen: *glnA*, *glnB*, *amt*, *ntcA*, *glsF*, *pipX*, *urtA*;
- iron: *isiB*, *idiA*;
- phosphate: the *pst* and *pho* genes;
- DNA repair: *recA*, *lexA*, *umuC*, *umuD*, *recN*.

There are no established marker genes for salt, darkness or plastic leachate, so those experiments could not be checked this way.

**Sorting and combining experiments.** Each dataset was classed as stress, not stress or neither, using the design notes in the knowledge graph. Datasets that shared one control were combined into one experiment. Where we could not confirm whether two datasets from one study shared a control, we combined them anyway, so that no control is counted twice. Some time points were left out: those with no matching control, those from a table filtered to another time point, samples taken before the treatment began, and pooled samples.

**The set test in detail.** For each time point and direction, we tested whether a gene set was over-represented among the genes the study called significant (one-sided Fisher's exact test). The test needs a background: the full list of genes that could have changed. When the study's table lists every gene, that list was the background. When it lists only the significant genes, we used the whole genome instead, which makes the test approximate. In MIT9313 this matters: the genome in the knowledge graph (2,906 genes) is larger than the microarray that measured it, which can make an approximate test call too much. We checked this where possible (see sensitivity checks).

A time point was used only if at least 10 genes changed in that direction across the genome. We also required that the *hli* set be large enough to reach p < 0.05 even in principle; this never removed a time point. The p values of an experiment's time points were combined with the Simes method, and then combined over the datasets of the experiment. They were corrected with the Benjamini–Hochberg method over all experiments in the strains other than MED4, separately for each gene set and direction; MED4 was corrected on its own. An experiment in which *hli* was called both up and down counts as up. Comparisons classed as neither stress nor not stress were included in the correction, but they do not enter the result.

**Controls in detail.** For the positive control, MED4 cells were moved from darkness into blue, red or two intensities of white light for 45 min. Each condition was tested on its own, with correction over the conditions that could be tested. The control passed if at least three conditions could be tested and showed *hli* up. For the marker check, a stress dataset was kept if at least half of its measured marker genes rose at one or more time points (for iron, one of the two markers). A dataset that failed was removed; if no dataset of a kind of stress remained, that kind counted as not testable rather than as "no response". For ribosomal proteins, the plan said that if they rose in at least as many stress experiments as *hli* did, the *hli* result would be flagged as possibly reflecting growth rather than stress. They rose in none, so this flag did not apply.

**Sensitivity checks.** These checks could not change a result; they could only flag one.
- **Neighbouring genes.** Neighbouring *hli* genes may be switched on together, so one signal could appear several times. Each block of neighbours was counted as one gene, and the experiment was tested again.
- **Uncertain genes.** The six short genes that may or may not be *hli* genes were added to the set.
- **Identical copies.** Some *hli* genes are identical copies in different places in the genome. Their transcripts can be hard to tell apart, on microarrays through cross-hybridisation and in RNA-seq through shared reads. Copies with identical protein sequences were counted once; identical protein sequence was used as a stand-in for identical DNA.
- **Darkness without the heterotroph.** The NATL2A darkness experiment was run both with and without a heterotrophic bacterium. The main analysis used the culture with the bacterium; the check used the one without.
- **MIT9313 background.** For the approximate MIT9313 tests, we repeated the test using the gene list of the MIT9313 nitrogen-deprivation microarray (2,241 genes) as the background. The changed genes and the *hli* set were limited to that list. This was possible only for phosphate starvation. The iron-starvation table contains genes missing from that list, and the chitosan and viral-lysate experiments used RNA-seq, for which no comparable list exists.

**Gene-by-gene description in detail.** At every time point used, each *hli* gene was called up, down or unchanged from the study's significance call. If a gene was missing from a table that lists every gene, it was treated as not measured. If it was missing from a table that lists only significant genes, it was treated as measured and unchanged. For each experiment a gene was then summarised as up, down, both (up at one time point, down at another), unchanged, not measured or not testable. In Fig. 3a, a gene marked both counts toward the rises and the falls; in Fig. 3b and c it counts as a rise. Shares were calculated over all gene–experiment pairs together. The same calls were made for every other gene in the same experiments, to give the rate for genes in general.

For Supplementary Fig. S2, each gene got a score: the share of time points at which it rose, in each stress experiment of its strain, averaged over those experiments with equal weight. In MED4, the constant-darkness experiment could be tested only for falls, not rises. It is still included in the MED4 shares and scores, where it adds no rises. Genes without a Cyanorak group were left out of the group comparisons.

**Checks on the analysis itself.** The statistics code was tested on made-up inputs whose answers were worked out by hand. Its gene calls and one enrichment result were compared with separate queries to the knowledge graph. Every figure and number was then recomputed from the data files in an independent, automated review.

### Supplementary Text

**Controls (Supplementary Fig. S1).** In MED4, *hli* rose as a set after 45 min of blue light (13 of 23 genes; corrected p = 5.1 × 10⁻¹⁴), of white light at 13 µmol photons m⁻² s⁻¹ (11 of 23; 8.6 × 10⁻¹¹) and of white light at 55 µmol photons m⁻² s⁻¹ (12 of 23; 8.8 × 10⁻¹¹). Red light changed too few genes for a test. Three conditions out of three tested showed the rise, which is the minimum the plan required. This shows that the method can find a strong, known response. It does not show how sensitive the method is in the other strains, which have fewer *hli* genes and mostly face other stresses.

The marker genes behaved as expected in MIT9313: 4 of 7 rose under nitrogen deprivation, 2 of 2 under iron starvation and 6 of 6 under phosphate starvation. In *Synechococcus* WH8102, 7 of 7 phosphate markers rose. In MIT0604 the DNA-repair markers did not respond as expected. After UV, one of four measured markers rose (*umuD*), while *recA* (log2 fold change −1.34) and *recN* (−0.64) fell. After mitomycin C, one rose (*recN*) and *umuC* fell (−2.66). *lexA* was not measured. Both MIT0604 datasets were therefore removed.

Ribosomal-protein genes rose in no stress experiment. They fell under nitrogen and phosphate starvation in MIT9313 and under darkness in NATL2A. Chaperone and oxidative-stress genes rose in no stress experiment. Photosystem II genes fell under salt in AS9601, plastic leachate in MIT9312 and nitrogen deprivation in MIT9313, and rose under darkness in NATL2A.

**Sensitivity checks.** Counting neighbouring *hli* genes as one removed a single rise, in MIT9313 grown with a heterotroph at high density. That comparison is outside the test (corrected p rose from 9.7 × 10⁻⁴ to 0.052). The salt result in AS9601 weakened (corrected p 0.027) but held. Adding the uncertain genes, or counting identical copies once, changed nothing. In the NATL2A darkness culture without the heterotroph, *hli* rose (4.2 × 10⁻¹⁴) but did not fall. In MIT9313, none of the four experiments that rely on approximate tests showed a significant *hli* change, so an over-generous test could not have produced a false call there. Phosphate starvation stayed non-significant with the microarray background. One other approximate MIT9313 test does carry a call: a fall of *hli* when iron was added back. This comparison is outside the test, and it could not be checked with a microarray background.

**How close the result came to the thresholds.** These numbers were computed after the result, for illustration, and are not part of the rule. With one more stress experiment showing a rise, the stress comparison would have given p = 0.051. Had *hli* not risen in the urea dataset, it would have given p = 0.028.

**Comparisons that are neither stress nor not stress.** *hli* rose in MIT9313 grown with a heterotroph at high density (corrected p 9.7 × 10⁻⁴) and in a dark-tolerant line of NATL2A (3.5 × 10⁻³). It fell under elevated CO₂ in MIT9312, after iron was added back in MIT9313, in NATL2A grown with a heterotroph (2.0 × 10⁻³⁷) and in the dark-tolerant NATL2A line (5.1 × 10⁻⁶). Among the not-stress experiments, it also fell in MIT9313 grown with a heterotroph at low density (0.047).

**MED4 (reference).** Analysed in the same way, MED4 showed *hli* rising in five stress experiments (CO₂ limitation, iron starvation, nitrogen deprivation and two low-nitrogen starvations) and in both of its not-stress experiments. With only two not-stress experiments, it cannot be tested whether the response is specific to stress. *hli* fell under extended light (corrected p = 4.3 × 10⁻⁹). How these results compare with the earlier MED4 analysis is left to the Discussion.

**Genes in each strain.** In NATL2A, 32 of 41 *hli* genes rose in at least one stress experiment; 27 of them rose only under darkness, and 19 of those both rose and fell at different times. In NATL1A, 40 of 41 genes did not change at the single time point of its low-salinity experiment. In MIT9312 18 of 25 genes rose, in MIT9313 7 of 9, and in AS9601 11 of 21 at its single salt time point.

**Ortholog groups in detail (Fig. 3).** Under stress, 19 of the 22 groups rose more often than genes in general (7.8%). In the not-stress experiments, 16 groups had genes; 8 of these rose more often than genes in general (3.7%) and 8 never rose. Two groups rose more often in not-stress experiments than under stress: the shared group CK_00000050 (1 of 8 stress pairs against 2 of 6) and the accessory group CK_00002661 (1 of 5 against 1 of 1).

These shares rest on few pairs. Each shared group has 8 stress and 6 not-stress pairs. For 7 of the 9 accessory groups with a not-stress value, that value comes from just 1 or 2 pairs. For seven groups, the not-stress value comes only from MIT9301 and the stress value from other strains. The rate for genes in general also varies by strain: under stress it ranges from 2.0% in MIT9313 to 17.8% in MIT9312. Within MIT9313, genes in general rose less often under stress (2.0%) than in not-stress experiments (4.2%).

In MED4, *Prochlorococcus*-only genes rose about as often in its two not-stress experiments as under stress: 11 of 24 pairs against 55 of 144 (55 of 125 without constant darkness). Nine of those 11 rises came from growth on alternative nitrogen sources (9 of 13 pairs there, against 2 of 11 in coculture). Shared genes in MED4 rose in 6 of 36 stress pairs and in none of 8 not-stress pairs.

**Gene scores (Supplementary Fig. S2).** Averaged over the five strains, *Prochlorococcus*-only genes scored 0.31 higher than shared genes. For comparison, the same difference for all other genes, grouped the same way, was −0.014. The difference came mostly from AS9601 (0.65) and MIT9312 (0.60), each of which has one stress experiment with one or two time points. It was smaller in MIT9313 (0.15), NATL2A (0.12) and NATL1A (0.03). Fifteen of the 20 shared genes scored 0. The figure for all other genes shows how large a difference to expect for genes in general; because those genes change less often overall, it is not an exact like-for-like comparison. Two other explanations remain open: the shared groups may have specialised functions rather than being less stress-linked, and near-identical neighbouring copies can appear to change together because their transcripts are hard to tell apart.

**Synechococcus (reference).** In *Synechococcus* only the four shared groups were followed. In WH8102 the only stress experiment is phosphate stress, with two time points. One shared gene rose at the early time point and fell at the late one, and the other three did not change. CC9311 has no stress experiment, so it is shown by copy number only.

### Supplementary Tables

The tables are provided as data files with the analysis.
- **Table S1.** Experiments: source publication, class, how datasets were combined, and sampling times (`methods/data/experiments.csv`).
- **Table S2.** *hli* genes with ortholog group, shared or *Prochlorococcus*-only, copy number and block (`methods/data/hli_set.csv`).
- **Table S3.** Results for the comparison gene sets in every experiment (`methods/data/comparison_set_calls.csv`).
- **Table S4.** *hli* results in every experiment, with every test and its background (`analysis/data/test_table.csv`, `hli_unit_calls.csv`).
- **Table S5.** Gene scores and per-strain differences (`analysis/data/gene_scores.csv`, `gene_categories.csv`, `breadth_difference.csv`).
- **Table S6.** The shares behind Fig. 3, per group and per strain, with the rate for genes in general (`analysis/data/og_stress_summary.csv`, `breadth_stress_summary.csv`, `og_stress_baseline.csv`).

### Supplementary Figures

![Supplementary Fig. S1. The controls. (a) Positive control: MED4 after 45 min of light following darkness. Bars show the share of the 23 hli genes that rose (orange) or fell (blue) under each light condition, with the corrected p value for the rise. Red light changed too few genes for a test (hatched). (b) Marker genes in each stress experiment: each marker's result (up, down, unchanged, not measured), how many rose out of those measured, and whether the experiment passed. The two MIT0604 DNA-damage experiments failed and were removed. Salt, darkness and plastic-leachate experiments have no marker genes. WH8102 is shown for reference. (c) Results for hli and for the comparison gene sets in each stress and not-stress experiment of the strains other than MED4.](analysis/figures/paper/figS1.png)

![Supplementary Fig. S2. Gene scores of Prochlorococcus-only and shared hli genes. (a) In each strain, the average score of Prochlorococcus-only (filled) and shared (open) hli genes, with single genes as grey points. A gene's score is the share of time points at which it rose, averaged over its strain's stress experiments. (b) The difference between the two averages, for hli genes (circle) and for all other genes grouped the same way (triangle), in each strain and averaged over the five strains; MED4 below for reference. (c) hli ortholog groups strain by strain: dot size shows the number of copies in the strain, and fill shows the average gene score. Synechococcus WH8102 and CC9311 are shown for reference for the four shared groups; CC9311 has no stress experiment. Descriptive; no p values.](analysis/figures/paper/figS2.png)
