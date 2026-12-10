"""Main-thread verdicts on the earlier MED4 conclusions (evaluation, item 3, decision A11).

Each row: one earlier MED4 claim (claim_id from med4_claims.csv), the verdict
(strengthened / weakened / extended / can't tell) on what the non-MED4 evidence in
this analysis adds, and short texts for figure E2. These are interpretations by the
main thread; the evidence numbers come from med4_claims.csv and explore_c*.csv.
Writes evaluation/data/med4_verdicts.csv.

KG alpha.10 rerun: every number in the short texts is read from a data file below (with an assert per value);
the verdicts and the wording around the numbers are unchanged.
"""
import re
from pathlib import Path

import pandas as pd

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
AN = ROOT / "analyses/2026-12-10-hli_non_med4_rerun"
EV = AN / "evaluation/data"
ANA = AN / "analysis/data"
MET = AN / "methods/data"
MED4_RERUN = ROOT / "analyses/2026-12-10-hli_light_stress_rerun/analysis/data"
WD = "without NATL2A darkness"

claims = pd.read_csv(EV / "med4_claims.csv", encoding="utf-8")
QUOTE = claims.set_index("claim_id").claim_verbatim


def quoted(cid, phrase):
    """A MED4 number taken from the MED4 rerun claim quote (med4_claims.csv); assert the quote carries it."""
    assert phrase in QUOTE[cid], (cid, phrase, QUOTE[cid])
    return phrase


def pc(x):
    return f"{x:.0%}"


# ---------------------------------------------------------------- numbers, each from a data file
# without-darkness kinds and Fisher p (wd_fisher.csv, checked against wd_rule_walk.csv)
fis = pd.read_csv(EV / "wd_fisher.csv", encoding="utf-8").set_index("variant")
rw = pd.read_csv(EV / "wd_rule_walk.csv", encoding="utf-8")
k_test_wd = len(fis.loc[WD, "kinds_testable"].split(";"))
k_up_wd = len(fis.loc[WD, "kinds_up"].split(";"))
rw_wd = rw[rw.variant == WD].set_index("step")
assert (k_test_wd, k_up_wd) == (int(rw_wd.loc["1", "value"]), int(rw_wd.loc["2", "value"]))
P_LO, P_HI = fis.p_one_sided.min(), fis.p_one_sided.max()
assert sorted(fis.p_one_sided.round(12)) == sorted(rw[rw.step == "4b"].value.astype(float).round(12))
P_RANGE = f"{P_LO:.2f}-{P_HI:.2f}"

# shares without darkness (wd_fig3c_rows.csv; genome rate from fig_nodark_genome_baseline.csv)
f3 = pd.read_csv(EV / "wd_fig3c_rows.csv", encoding="utf-8").set_index(["row", "variant"])
SPEC = f3.loc[("Prochlorococcus-specific", "without darkness")]
CONS = f3.loc[("conserved", "without darkness")]
assert abs(SPEC.share_up - SPEC.n_up / SPEC.n_cells) < 1e-12 and abs(CONS.share_up - CONS.n_up / CONS.n_cells) < 1e-12
gb = pd.read_csv(EV / "fig_nodark_genome_baseline.csv", encoding="utf-8")
GEN = gb[(gb.scope == "pooled") & (gb.side == "stress")].iloc[0]
cg = pd.read_csv(EV / "wd_conserved_groups.csv", encoding="utf-8")
cg = cg[cg.variant == "without darkness"]
assert (int(cg.n_up.sum()), int(cg.n_cells.sum()), int(cg.n_down.sum())) == (CONS.n_up, CONS.n_cells, CONS.n_down)
N_GROUPS = len(cg)
PER_GROUP = int(CONS.n_cells) // N_GROUPS
NUM_WORD = {5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}  # spelled out as in the approved text
assert (cg.n_cells == PER_GROUP).all()
assert round(CONS.n_up / N_GROUPS) == 1  # "one rise in <n> cases per group"
UP_RATIO = CONS.share_up / GEN.share_up
DOWN_RATIO = CONS.share_down / GEN.share_down
assert 0.8 <= DOWN_RATIO <= 1.25, DOWN_RATIO  # "the genome rate" for the falls

# copy number without darkness (wd_copy_number.csv; per strain from wd_per_strain.csv)
cn = pd.read_csv(EV / "wd_copy_number.csv", encoding="utf-8")
cn = cn[cn.variant == WD].set_index("set")
SINGLE = cn.loc["Prochlorococcus-specific, single-copy", "up_share"]
MULTI = cn.loc["Prochlorococcus-specific, multi-copy", "up_share"]
ps = pd.read_csv(EV / "wd_per_strain.csv", encoding="utf-8")
ps = ps[ps.split == "copy"].assign(share=lambda d: d.rose / d.n).pivot(index="strain", columns="cls", values="share")
assert (ps["Pro-specific, single-copy"] >= ps["conserved"]).all()  # "in all <n> strains"
N_STRAINS = len(ps)
multi_minus_single = (ps["Pro-specific, multi-copy"] - ps["Pro-specific, single-copy"]).dropna()
assert multi_minus_single.idxmax() == "AS9601"  # "multi-copy far higher in AS9601"

# ribosomal genes beside each hli rise without darkness (wd_ribosomal.csv)
rb = pd.read_csv(EV / "wd_ribosomal.csv", encoding="utf-8").set_index("unit_id")
N_RISES = len(rb)
N_RIB_DOWN = int(rb.ribosomal_called_down.sum())
assert rb.loc["MIT9312_plastic", "ribosomal_unit_call"] == "not_up"
Q_9312_PLASTIC_RIB = f"{rb.loc['MIT9312_plastic', 'ribosomal_q_down']:.2g}"

# NATL1A low salinity: testable time points and the strain's genome share up
uc = pd.read_csv(ANA / "hli_unit_calls.csv", encoding="utf-8")
uc = uc[uc.set_name == "hli"].set_index("unit_id")
assert uc.loc["NATL1A_salt", "unit_call"] == "not_up"
N_TP_NATL1A = int(uc.loc["NATL1A_salt", "n_testable_timepoints_up"])
TP_WORD = {1: "one time point", 2: "two time points", 3: "three time points"}[N_TP_NATL1A]
NATL1A_GEN = gb[(gb.scope == "per strain") & (gb.strain == "NATL1A") & (gb.side == "stress")].share_up.iloc[0]

# MIT9313 timing (gene-level calls per kept time point; iron from hli_timepoints.csv as in 02 E21)
gc = pd.read_csv(ANA / "gene_calls.csv", encoding="utf-8")


def gene_tp(unit):
    g = gc[(gc.unit_id == unit) & gc.kept_gene_level & gc.unit_in_use]
    out = []
    for _, gt in g.sort_values("timepoint_order").groupby(["experiment_id", "timepoint_order"], sort=True):
        out.append((int((gt.call == "up").sum()), gt.loc[gt.call != "not_measured", "locus_tag"].nunique()))
    return out


n_tp = gene_tp("MIT9313_nitrogen")
assert n_tp[0][1] == n_tp[-1][1]
N_BUILD = f"{n_tp[0][0]} → {n_tp[-1][0]} of {n_tp[-1][1]}"
tps = pd.read_csv(ANA / "hli_timepoints.csv", encoding="utf-8")
fe = tps[(tps.unit_id == "MIT9313_iron") & (tps.direction == "up")].sort_values("timepoint_order")
assert fe.n_hli_in_background.nunique() == 1
FE_BUILD = f"{int(fe.k_hli_changed.iloc[0])} → {int(fe.k_hli_changed.iloc[-1])} of {int(fe.n_hli_in_background.iloc[0])}"
N_HLI_9313 = int(fe.n_hli_in_background.iloc[0])

# PMM0064 / PMM0093 groups in NATL2A extended darkness (og_stress_summary.csv, panel a)
og = pd.read_csv(ANA / "og_stress_summary.csv", encoding="utf-8")
od = og[(og.panel == "a") & (og.block == "target") & (og.column == "darkness")
        & og.group.isin(["cyanorak:CK_00001313", "cyanorak:CK_00000050"])]
assert len(od) == 2
SCHED = f"{int((od.n_up + od.n_mixed > 0).sum())} of {len(od)} up"

# MED4 light onset (methods control) and MED4 rerun phage p (MED4 rerun experiment_calls.csv)
lo = pd.read_csv(MET / "control_med4_light_onset.csv", encoding="utf-8")
lo = lo[lo.in_check & (lo.direction == "up")]
LIGHT_ONSET = f"{int(lo.called.sum())} of {int(lo.testable.sum())} testable"
assert int(lo.called.sum()) == int(lo.testable.sum())
ec = pd.read_csv(MED4_RERUN / "experiment_calls.csv", encoding="utf-8")
ph = ec[(ec.set == "hli") & (ec.direction == "up") & (ec.experiment_id == "10.1038/nature06130_viral_phage_infected_med4_microarray")]
assert len(ph) == 1
PHAGE_P = f"{ph.padj_exp_bh.iloc[0]:.0e}".replace("e-", "e-").replace("e-0", "e-")
m_ = re.search(r"\(p (\d) × 10⁻(\S+?)\)", QUOTE["E11"])
assert m_ and PHAGE_P == f"{m_.group(1)}e-{m_.group(2).translate(str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹', '0123456789'))}", (PHAGE_P, QUOTE["E11"])

N_STEGLICH = len(re.findall(r"PMM\d{4}", QUOTE["E30"]))  # the genes named in the quote
assert N_STEGLICH == 4, QUOTE["E30"]  # PMM0064, PMM0093, PMM0471, PMM1390 as quoted
for k_, v_ in dict(k_wd=f"{k_up_wd} of {k_test_wd}", p_range=P_RANGE, spec=pc(SPEC.share_up), cons=pc(CONS.share_up),
                   single=pc(SINGLE), multi=pc(MULTI), n_strains=N_STRAINS, cons_up=f"{int(CONS.n_up)} of {int(CONS.n_cells)}",
                   cons_down=f"{int(CONS.n_down)} of {int(CONS.n_cells)}", up_ratio=f"{UP_RATIO:.2f}", down_ratio=f"{DOWN_RATIO:.2f}",
                   rib=f"{N_RIB_DOWN} of {N_RISES}", q9312=Q_9312_PLASTIC_RIB, natl1a=f"{NATL1A_GEN:.1%} at {N_TP_NATL1A} tp",
                   n_build=N_BUILD, fe_build=FE_BUILD, sched=SCHED, light=LIGHT_ONSET, phage=PHAGE_P).items():
    print(f"value {k_}: {v_}")

ROWS = [
    # claim_id, short_claim, med4_short, non_med4_short, verdict, reason_short, independence_short, show
    ("E06", "hli rise under several stresses", f"{quoted('E06', 'four of the five stresses') and '4 of 5 stresses'}",
     f"{k_up_wd} of {k_test_wd} kinds", "extended",
     "salt, nitrogen and plastic in other strains (darkness not interpretable)", "other strains, mostly other studies", True),
    ("E27", "the stress line is blurred", "urea, cyanate up", f"urea up; p = {P_RANGE}", "consistent",
     f"urea rise in another strain, same study; p = {P_RANGE} is a low-power null", "other strain, same study", True),
    ("E13", "alternative N sources raise hli", "urea, cyanate", "MIT9313 urea", "consistent",
     "same rise in another strain, same study", "other strain, same study", True),
    ("E09", "nitrogen limitation raises hli", f"{quoted('E09', 'three experiments') and '3 experiments'}", "MIT9313 up",
     "consistent", "same rise in another strain, same study", "other strain, same study", True),
    ("E20", "nitrogen response builds slowly", f"0 → {quoted('E20', '10 of 17')}", N_BUILD, "consistent",
     "same build-up over 48 h, same study and design", "other strain, same study", True),
    ("E08", "iron starvation raises hli", f"{quoted('E08', 'p 6 × 10⁻⁵') and 'p 6e-5'}", "MIT9313 not up", "can't tell",
     f"one low-light strain, approximate test, {N_HLI_9313} genes", "other strain, same study", True),
    ("E12", "iron re-addition lowers hli", "down", "MIT9313 down", "consistent",
     "same fall; same study, approximate test outside the test", "other strain, same study", True),
    ("E07", "no response to low salinity", "none", "NATL1A none", "can't tell",
     f"NATL1A null at {TP_WORD} where only {NATL1A_GEN:.1%} of all genes rose; phage not examined", "other strain, same study", True),
    ("E26", "every inducing stress was in the light", "all in light", "dark vs lit control", "can't tell",
     "darkness compared with lit controls whose hli cycle daily (Biller 2018)", "other strain and study", True),
    ("E23", "rise follows growth arrest", "N: ribosomes first", f"{N_RIB_DOWN} of {N_RISES} rises", "extended",
     f"salt and plastic rises without a ribosomal fall (MIT9312 plastic q {Q_9312_PLASTIC_RIB}; leachate impairs growth); darkness not interpretable", "other strains, mostly other studies", True),
    ("E22", "brief if acute, slow if nutrient", "timing pattern", "N builds; rest unclear", "can't tell",
     "darkness follows the lit controls' rhythm; other stresses 1-2 time points", "other strains and studies", True),
    ("E14", "responders are Prochlorococcus-specific", f"{quoted('E14', '15 genes') and '15 responders'}",
     f"{pc(SPEC.share_up)} vs {pc(CONS.share_up)}", "strengthened",
     f"planned description in other strains: Prochlorococcus-specific {pc(SPEC.share_up)} vs conserved {pc(CONS.share_up)} (without darkness)", "other strains, mostly other studies", True),
    ("E15", "copy number goes with response", f"{quoted('E15', 'Fourteen of the 15') and '14 of 15 multi-copy'}",
     f"single {pc(SINGLE)}, multi {pc(MULTI)}", "weakened",
     f"single-copy Pro-specific rose >= conserved in all {N_STRAINS} strains; but multi-copy far higher in AS9601", "other strains", True),
    ("E16", "conserved genes are quiet", f"{quoted('E16', 'the four') and '4 conserved quiet'}", f"{int(CONS.n_up)} of {int(CONS.n_cells)} up", "can't tell",
     f"one rise in {NUM_WORD[PER_GROUP]} cases per group; {UP_RATIO:.1f} times the genome rate but too few", "other strains", True),
    ("E17", "conserved genes carry the falls", "PMM1482 falls", f"{int(CONS.n_down)} of {int(CONS.n_cells)} fell", "can't tell",
     f"{int(CONS.n_down)} conserved falls in {int(CONS.n_cells)} cases, the genome rate; too few", "other strains; 1 of 2 falls same study", True),
    ("E18", "PMM1390 group rises under nitrogen", "Tolonen", "MIT9313 up", "consistent",
     "same group up in MIT9313, same study", "same study", False),
    ("E19", "PMM0064/0093 follow the light schedule", "extended light/dark", SCHED, "can't tell",
     "the darkness comparison is against lit, rhythmic controls", "other strain and study", False),
    ("E21", "iron response builds slowly", f"0 → {quoted('E21', '6 of 19')}", FE_BUILD, "can't tell",
     "too few genes changed in MIT9313", "other strain, same study", False),
    ("E05", "constant darkness: no change", "no change", "extended darkness up", "can't tell",
     "different design: dark cells vs controls sampled in their light period (Biller 2018)", "other strain and study", False),
    ("E02", "hli rise at light onset", LIGHT_ONSET, "no experiment", "can't tell", "no light-onset experiment outside MED4", "", False),
    ("E25", "response to a shift into light", "clear", "no experiment", "can't tell", "no light-shift experiment outside MED4", "", False),
    ("E03", "no reference set at light onset", "none induced", "no experiment", "can't tell", "not examined here", "", False),
    # E04 (DCMU lowers three hli) dropped on the KG alpha.10 rerun: the claim is no longer made in the MED4 rerun paper
    ("E10", "CO2 limitation raises hli", f"{quoted('E10', 'both testable experiments') and '2 experiments'}", "no experiment",
     "can't tell", "only elevated CO2 outside MED4 (hli down)", "", False),
    ("E11", "phage infection raises hli", f"p {PHAGE_P}", "no experiment", "can't tell", "phage experiments not used", "", False),
    ("E24", "background light not a driver", "Fig. 5", "not examined", "can't tell", "not examined here", "", False),
    ("E28", "CO2 contrasts not simple", "design point", "not examined", "can't tell", "not examined here", "", False),
    ("E29", "multi-copy Prochlorococcus-only genes carry the response", "responders", "see E14-E16", "can't tell",
     "breadth part holds (E14); copy-number part does not (E15)", "", False),
    ("E30", "Steglich constitutive genes are quiet", f"{N_STEGLICH} genes", "no statement", "can't tell", "no KG statement outside MED4", "", False),
    ("E31", "broad, but all in the light", "see E26", "see E26", "can't tell", "duplicate of E26", "", False),
    ("E01", "earlier analysis exploratory", "design", "this one tested", "can't tell", "design statement, not a finding", "", False),
]

cols = ["claim_id", "short_claim", "med4_short", "non_med4_short", "verdict", "reason_short", "independence_short", "show_in_figure"]
df = pd.DataFrame(ROWS, columns=cols)
assert set(df.claim_id) == set(claims.claim_id), set(claims.claim_id) ^ set(df.claim_id)
assert df.verdict.isin(["strengthened", "consistent", "weakened", "extended", "can't tell"]).all()
df.to_csv(EV / "med4_verdicts.csv", index=False, encoding="utf-8")
print(df.verdict.value_counts().to_string())
print("shown:", int(df.show_in_figure.sum()))
