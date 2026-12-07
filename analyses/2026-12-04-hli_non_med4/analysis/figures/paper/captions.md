# Paper figure captions

Figures made by `analysis/scripts/10_paper_figures.py` from `analysis/data/` (and `methods/data/comparison_set_calls.csv` for the ribosomal-protein calls). Target strains only; MED4 is not shown.

## Figure 1

**Calls for the *hli* gene set in every target unit, and how many stress and not-stress units had *hli* called up.**

**(a)** One row per target unit (20 units in six strains), labelled strain · condition and grouped into stress units (8 testable, 1 not testable), not-stress units (6) and unclear units (5). Unclear units were corrected together with the others but enter no reading. For stress units, the stress kind is given. Bars show −log10 of the Benjamini–Hochberg corrected unit q value for the *hli* set, signed by direction: up to the right, down to the left. Orange and blue bars are called (q < 0.05); grey bars are not called. A unit with q = 1 has no bar. Dashed lines mark q = 0.05 on each side. "n.t." marks a direction that was not testable. The axis is cut at 15; the one longer bar (NATL2A coculture, down) is printed with its q value. The right-hand column gives the call for the ribosomal-protein set in the same unit: "down" (called down, q < 0.05), "–" (not called down) or "n.t." (not testable down). MIT0604 UV and mitomycin C were removed by the stress-marker check, so that unit has no calls.

**(b)** Units testable in the up direction, stress (n = 8) and not stress (n = 6), split into *hli* called up (orange) and not called up (grey): 5 of 8 and 1 of 6. The one-sided Fisher's exact test on this 2 × 2 table gave p = 0.12.

## Figure 2

**The time points under each stress-unit call: the share of *hli* genes changed at each kept time point in the 8 testable target stress units.**

One panel per unit, the 5 units with *hli* called up first (salt, darkness, nitrogen, plastic leachate × 2), then the 3 not called up. The panel title gives the unit and its call with the corrected q value; NATL2A extended darkness was called both up and down. Bars give the number of *hli* genes changed at that time point as a share of the *hli* genes in the background (n, bottom right of each panel; n differs between strains, 9 to 41): up above zero in orange, down below zero in blue. One gene is 1/n of the bar scale, so heights are not comparable across panels with different n. MIT9313 values (nitrogen deprivation, iron starvation, phosphate starvation) are from microarrays; the other five units (AS9601, MIT9312, NATL1A, NATL2A) are from RNA-seq. A testable time point with no *hli* gene changed is drawn as a grey tick at zero (e.g. MIT9313 phosphate starvation). An asterisk marks a time point and direction with p < 0.05 in the per-time-point *hli* set test (uncorrected). "n.t." marks a direction not testable at that time point (MIT9313 iron starvation, 16 h, down). Time points are in the order of each experiment; for the plastic-leachate units the two experiments (HDPE, 120 min; PVC, 90 min) are shown side by side. Time points at which neither direction was testable are not shown (MIT9313 iron starvation 28 h; MIT9313 nitrogen deprivation 3 h). In total 15 time points are shown. Darkness time points are hours into extended darkness.

## Figure 3

**Gene scores of Prochlorococcus-only and shared *hli* genes in each target strain, and the difference between the two set against the same difference for the rest of the genome.**

**(a)** For each of the five strains with a testable stress unit, the mean gene score of Prochlorococcus-only *hli* genes (filled circle) and of shared *hli* genes (open circle). Small grey points are single genes; Prochlorococcus-only genes are drawn above the row and shared genes below it, with vertical jitter. The score of a gene is the share of kept time points at which it was called up in each testable stress unit of its strain, averaged over those units with equal weight. Genes: AS9601 17 Prochlorococcus-only, 4 shared; MIT9312 20, 4; MIT9313 5, 4; NATL1A 37, 4; NATL2A 33, 4. Genes without a Cyanorak group are left out. Under each strain name: the stress kinds of its units and the number of kept time points in them. In NATL1A the two means overlap (0.027 and 0); single genes with the same score overlap.

**(b)** The difference in mean score (Prochlorococcus-only − shared) for *hli* genes (filled circle) and for all other genes in a Cyanorak group in the same strain (genome, open triangle), per strain and averaged over the five strains with equal weight. The averages are printed (*hli* 0.31, genome −0.014). In NATL1A the two markers overlap (*hli* 0.027, genome 0.021). No p-values were computed for this figure.
