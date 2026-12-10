"""Main-thread verdicts on the earlier MED4 conclusions (evaluation, item 3, decision A11).

Each row: one earlier MED4 claim (claim_id from med4_claims.csv), the verdict
(strengthened / weakened / extended / can't tell) on what the non-MED4 evidence in
this analysis adds, and short texts for figure E2. These are interpretations by the
main thread; the evidence numbers come from med4_claims.csv and explore_c*.csv.
Writes evaluation/data/med4_verdicts.csv.
"""
from pathlib import Path

import pandas as pd

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
EV = ROOT / "analyses/2026-12-10-hli_non_med4_rerun/evaluation/data"

ROWS = [
    # claim_id, short_claim, med4_short, non_med4_short, verdict, reason_short, independence_short, show
    ("E06", "hli rise under several stresses", "4 of 5 stresses", "3 of 5 kinds", "extended",
     "salt, nitrogen and plastic in other strains (darkness not interpretable)", "other strains, mostly other studies", True),
    ("E27", "the stress line is blurred", "urea, cyanate up", "urea up; p = 0.12-0.18", "consistent",
     "urea rise in another strain, same study; p = 0.12-0.18 is a low-power null", "other strain, same study", True),
    ("E13", "alternative N sources raise hli", "urea, cyanate", "MIT9313 urea", "consistent",
     "same rise in another strain, same study", "other strain, same study", True),
    ("E09", "nitrogen limitation raises hli", "3 experiments", "MIT9313 up", "consistent",
     "same rise in another strain, same study", "other strain, same study", True),
    ("E20", "nitrogen response builds slowly", "0 → 10 of 17", "2 → 7 of 9", "consistent",
     "same build-up over 48 h, same study and design", "other strain, same study", True),
    ("E08", "iron starvation raises hli", "p 6e-5", "MIT9313 not up", "can't tell",
     "one low-light strain, approximate test, 9 genes", "other strain, same study", True),
    ("E12", "iron re-addition lowers hli", "down", "MIT9313 down", "consistent",
     "same fall; same study, approximate test outside the test", "other strain, same study", True),
    ("E07", "no response to low salinity", "none", "NATL1A none", "can't tell",
     "NATL1A null at one time point where only 2.7% of all genes rose; phage not examined", "other strain, same study", True),
    ("E26", "every inducing stress was in the light", "all in light", "dark vs lit control", "can't tell",
     "darkness compared with lit controls whose hli cycle daily (Biller 2018)", "other strain and study", True),
    ("E23", "rise follows growth arrest", "N: ribosomes first", "1 of 4 rises", "extended",
     "salt and plastic rises without a ribosomal fall (MIT9312 plastic q 0.077; leachate impairs growth); darkness not interpretable", "other strains, mostly other studies", True),
    ("E22", "brief if acute, slow if nutrient", "timing pattern", "N builds; rest unclear", "can't tell",
     "darkness follows the lit controls' rhythm; other stresses 1-2 time points", "other strains and studies", True),
    ("E14", "responders are Prochlorococcus-specific", "15 responders", "30% vs 11%", "strengthened",
     "planned description in other strains: Prochlorococcus-specific 30% vs conserved 11% (without darkness)", "other strains, mostly other studies", True),
    ("E15", "copy number goes with response", "14 of 15 multi-copy", "single 35%, multi 28%", "weakened",
     "single-copy Pro-specific rose >= conserved in all 5 strains; but multi-copy far higher in AS9601", "other strains", True),
    ("E16", "conserved genes are quiet", "4 conserved quiet", "3 of 28 up", "can't tell",
     "one rise in seven cases per group; twice the genome rate but too few", "other strains", True),
    ("E17", "conserved genes carry the falls", "PMM1482 falls", "2 of 28 fell", "can't tell",
     "2 conserved falls in 28 cases, the genome rate; too few", "other strains; 1 of 2 falls same study", True),
    ("E18", "PMM1390 group rises under nitrogen", "Tolonen", "MIT9313 up", "consistent",
     "same group up in MIT9313, same study", "same study", False),
    ("E19", "PMM0064/0093 follow the light schedule", "extended light/dark", "1 of 2 up", "can't tell",
     "the darkness comparison is against lit, rhythmic controls", "other strain and study", False),
    ("E21", "iron response builds slowly", "0 → 6 of 19", "0 → 1 of 9", "can't tell",
     "too few genes changed in MIT9313", "other strain, same study", False),
    ("E05", "constant darkness: no change", "no change", "extended darkness up", "can't tell",
     "different design: dark cells vs controls sampled in their light period (Biller 2018)", "other strain and study", False),
    ("E02", "hli rise at light onset", "4 of 4", "no experiment", "can't tell", "no light-onset experiment outside MED4", "", False),
    ("E25", "response to a shift into light", "clear", "no experiment", "can't tell", "no light-shift experiment outside MED4", "", False),
    ("E03", "no reference set at light onset", "none induced", "no experiment", "can't tell", "not examined here", "", False),
    # E04 (DCMU lowers three hli) dropped on the KG alpha.10 rerun: the claim is no longer made in the MED4 rerun paper
    ("E10", "CO2 limitation raises hli", "2 experiments", "no experiment", "can't tell", "only elevated CO2 outside MED4 (hli down)", "", False),
    ("E11", "phage infection raises hli", "p 8e-12", "no experiment", "can't tell", "phage experiments not used", "", False),
    ("E24", "background light not a driver", "Fig. 5", "not examined", "can't tell", "not examined here", "", False),
    ("E28", "CO2 contrasts not simple", "design point", "not examined", "can't tell", "not examined here", "", False),
    ("E29", "multi-copy Prochlorococcus-only genes carry the response", "responders", "see E14-E16", "can't tell",
     "breadth part holds (E14); copy-number part does not (E15)", "", False),
    ("E30", "Steglich constitutive genes are quiet", "4 genes", "no statement", "can't tell", "no KG statement outside MED4", "", False),
    ("E31", "broad, but all in the light", "see E26", "see E26", "can't tell", "duplicate of E26", "", False),
    ("E01", "earlier analysis exploratory", "design", "this one tested", "can't tell", "design statement, not a finding", "", False),
]

cols = ["claim_id", "short_claim", "med4_short", "non_med4_short", "verdict", "reason_short", "independence_short", "show_in_figure"]
df = pd.DataFrame(ROWS, columns=cols)
claims = pd.read_csv(EV / "med4_claims.csv")
assert set(df.claim_id) == set(claims.claim_id), set(claims.claim_id) ^ set(df.claim_id)
assert df.verdict.isin(["strengthened", "consistent", "weakened", "extended", "can't tell"]).all()
df.to_csv(EV / "med4_verdicts.csv", index=False, encoding="utf-8")
print(df.verdict.value_counts().to_string())
print("shown:", int(df.show_in_figure.sum()))
