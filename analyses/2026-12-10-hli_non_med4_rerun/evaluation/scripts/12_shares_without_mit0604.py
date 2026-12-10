"""Fig. 3c stress shares (without NATL2A darkness) with and without MIT0604.

Added on the KG alpha.10 frozen rerun. DNA damage in MIT0604 became testable on this
release, and mitomycin C changed 1,748 of 2,015 MIT0604 genes, which raises the rate for
genes in general. This script states the pooled shares with and without MIT0604, so the
paper can say how much of the change comes from that one strain. Descriptive only.

Inputs (evaluation/data/): wd_per_strain.csv (split == "copy"), fig_nodark_genome_baseline.csv
Output (evaluation/data/): wd_shares_without_mit0604.csv
"""
from pathlib import Path

import pandas as pd

DATA = Path("analyses/2026-12-10-hli_non_med4_rerun/evaluation/data")

ps = pd.read_csv(DATA / "wd_per_strain.csv", encoding="utf-8")
ps = ps[ps["split"] == "copy"].copy()
ps["set"] = ps["cls"].map(lambda c: "conserved" if c == "conserved" else "Prochlorococcus-specific")

gb = pd.read_csv(DATA / "fig_nodark_genome_baseline.csv", encoding="utf-8")
gb = gb[(gb["scope"] == "per strain") & (gb["side"] == "stress")].copy()
# share_up counts a pair that both rose and fell as a rise (n_up + n_mixed).
gb["rose"] = gb["n_up"] + gb["n_mixed"]

pooled = gb_pooled = pd.read_csv(DATA / "fig_nodark_genome_baseline.csv", encoding="utf-8")
pooled = pooled[(pooled["scope"] == "pooled") & (pooled["side"] == "stress")].iloc[0]
assert gb["n_cells"].sum() == pooled["n_cells"], "per-strain cells do not add up to the pooled row"
assert abs(gb["rose"].sum() / gb["n_cells"].sum() - pooled["share_up"]) < 1e-12

rows = []
for variant, keep in [("all strains", lambda s: True), ("without MIT0604", lambda s: s != "MIT0604")]:
    sub = ps[ps["strain"].map(keep)]
    for name, g in sub.groupby("set"):
        rows.append(dict(variant=variant, set=name, rose=int(g["rose"].sum()), n=int(g["n"].sum())))
    gsub = gb[gb["strain"].map(keep)]
    rows.append(dict(variant=variant, set="all other genes", rose=int(gsub["rose"].sum()), n=int(gsub["n_cells"].sum())))

out = pd.DataFrame(rows)
out["share_up"] = out["rose"] / out["n"]

# Check against the Fig. 3c file for the all-strains Prochlorococcus-specific row.
f3 = pd.read_csv(DATA / "wd_fig3c_rows.csv", encoding="utf-8").set_index(["row", "variant"])
ref = f3.loc[("Prochlorococcus-specific", "without darkness")]
got = out[(out["variant"] == "all strains") & (out["set"] == "Prochlorococcus-specific")].iloc[0]
assert got["n"] == ref["n_cells"] and got["rose"] == ref["n_up"] + ref["n_mixed"], (got, ref)

out.to_csv(DATA / "wd_shares_without_mit0604.csv", index=False, encoding="utf-8")
print(out.to_string(index=False))
