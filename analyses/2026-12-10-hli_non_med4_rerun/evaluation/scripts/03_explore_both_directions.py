"""Task C (exploratory, descriptive; no p-values, no KG calls): where the 'Prochlorococcus-specific genes
changed more in both directions' result comes from.

Unit of count: a gene-experiment pair ("cell") in a stress experiment (unit), from analysis/data/gene_unit_cells.csv
(hli) and genome_unit_cells.csv (gene_set == 'genome': non-hli genes, kind-B candidates excluded).
Cells kept: up, down, mixed, not_changed (not_measured / not_testable left out, as in the paper).
Shares as in the paper: up share = (up + mixed) / n, down share = (down + mixed) / n.
'Pure' shares count a mixed cell as neither: pure up = up / n, pure down = down / n.
Breadth labels in the data: pro_only = Prochlorococcus-specific, shared = conserved.

Writes evaluation/data/explore_c1_by_unit.csv, explore_c1_summary.csv, explore_c2_hli_vs_genome.csv,
explore_c2_genome_breadth_reference.csv, explore_c3_core_accessory.csv, explore_c4_copy_number.csv
(C5 MED4 rows are in each file under family = MED4).
Run from repo root:
  uv run python -X utf8 analyses/2026-12-10-hli_non_med4_rerun/evaluation/scripts/03_explore_both_directions.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path("analyses/2026-12-10-hli_non_med4_rerun")
ANA = ROOT / "analysis" / "data"
OUT = ROOT / "evaluation" / "data"
KEEP = ["up", "down", "mixed", "not_changed"]

cells = pd.read_csv(ANA / "gene_unit_cells.csv", encoding="utf-8")
cells = cells[(cells["class"] == "stress") & cells.cell.isin(KEEP) & cells.breadth.isin(["pro_only", "shared"])
              & cells.role.isin(["target", "reference_MED4"])].copy()
cells["family"] = cells.role.map({"target": "target", "reference_MED4": "MED4"})
cells["strain"] = cells.organism.str.replace("Prochlorococcus ", "", regex=False)
cells["breadth_label"] = cells.breadth.map({"pro_only": "Pro-specific", "shared": "conserved"})
cells["subset"] = cells.core_or_accessory.fillna("conserved").map(
    {"core": "Pro core", "accessory": "Pro accessory", "conserved": "conserved"})
cells["copy_class"] = cells.copies_in_strain.map(lambda c: "single-copy" if c == 1 else "multi-copy")

gen = pd.read_csv(ANA / "genome_unit_cells.csv", encoding="utf-8")
gen = gen[(gen.gene_set == "genome") & (gen["class"] == "stress") & gen.cell.isin(KEEP)].copy()
gen["strain"] = gen.organism.str.replace("Prochlorococcus ", "", regex=False)

# reconcile with the paper's genome baseline (og_stress_baseline.csv)
base = pd.read_csv(ANA / "og_stress_baseline.csv", encoding="utf-8")
b0 = base[(base.scope == "pooled") & (base.side == "stress")].iloc[0]
assert len(gen) == b0.n_cells, (len(gen), b0.n_cells)
# reconcile hli totals with breadth_stress_summary.csv
bss = pd.read_csv(ANA / "breadth_stress_summary.csv", encoding="utf-8")
for fam, br in [("target", "pro_only"), ("target", "shared"), ("MED4", "pro_only"), ("MED4", "shared")]:
    r = bss[(bss.scope == "pooled") & (bss.block == fam) & (bss.breadth == br) & (bss.subset == "all") & (bss.side == "stress")].iloc[0]
    n = len(cells[(cells.family == fam) & (cells.breadth == br)])
    assert n == r.n_cells, (fam, br, n, r.n_cells)


def summ(df):
    n = len(df)
    vc = df.cell.value_counts()
    up, dn, mx, nc = (int(vc.get(k, 0)) for k in KEEP)
    return pd.Series(dict(n=n, up_only=up, down_only=dn, mixed=mx, unchanged=nc,
                          up_share=(up + mx) / n if n else None, down_share=(dn + mx) / n if n else None,
                          pure_up=up / n if n else None, pure_down=dn / n if n else None,
                          changed_share=(up + dn + mx) / n if n else None))


def table(df, by):
    return df.groupby(by, sort=False).apply(summ, include_groups=False).reset_index()


R = lambda x: round(x, 4) if isinstance(x, float) else x

# ---------------------------------------------------------------- C1
c1u = table(cells, ["family", "strain", "unit_id", "stress_kind", "breadth_label"])
c1u.to_csv(OUT / "explore_c1_by_unit.csv", index=False, encoding="utf-8")
rows = []
for fam in ["target", "MED4"]:
    f = cells[cells.family == fam]
    variants = {"all stress experiments": f}
    if fam == "target":
        variants["without NATL2A darkness"] = f[f.unit_id != "NATL2A_darkness"]
        variants["NATL2A darkness only"] = f[f.unit_id == "NATL2A_darkness"]
    else:
        variants["without MED4 extended darkness"] = f[f.unit_id != "MED4_extended_darkness"]
    for vname, v in variants.items():
        for br in ["Pro-specific", "conserved"]:
            s = summ(v[v.breadth_label == br])
            rows.append(dict(family=fam, variant=vname, breadth=br, **s.to_dict()))
c1s = pd.DataFrame(rows)
# contribution of NATL2A darkness to the Pro-specific falls (target)
f = cells[(cells.family == "target") & (cells.breadth_label == "Pro-specific")]
falls = f[f.cell.isin(["down", "mixed"])]
contrib = falls.groupby(["unit_id", "cell"]).size().rename("n").reset_index()
c1s.to_csv(OUT / "explore_c1_summary.csv", index=False, encoding="utf-8")
contrib.to_csv(OUT / "explore_c1_fall_sources.csv", index=False, encoding="utf-8")

# ---------------------------------------------------------------- C2
rows = []
gt = cells[cells.family == "target"]
for scope, sub_h, sub_g in [("pooled", gt, gen),
                            ("pooled without NATL2A darkness", gt[gt.unit_id != "NATL2A_darkness"], gen[gen.unit_id != "NATL2A_darkness"])] + \
        [(s, gt[gt.strain == s], gen[gen.strain == s]) for s in sorted(gt.strain.unique())]:
    for name, d in [("hli (all)", sub_h), ("Pro-specific hli", sub_h[sub_h.breadth == "pro_only"]),
                    ("conserved hli", sub_h[sub_h.breadth == "shared"]), ("genome (non-hli)", sub_g)]:
        rows.append(dict(scope=scope, set=name, **summ(d).to_dict()))
c2 = pd.DataFrame(rows)
g_ = c2[c2.set == "genome (non-hli)"].set_index("scope")
c2["up_ratio_to_genome"] = c2.apply(lambda r: r.up_share / g_.loc[r.scope, "up_share"] if g_.loc[r.scope, "up_share"] else None, axis=1)
c2["down_ratio_to_genome"] = c2.apply(lambda r: r.down_share / g_.loc[r.scope, "down_share"] if g_.loc[r.scope, "down_share"] else None, axis=1)
c2.to_csv(OUT / "explore_c2_hli_vs_genome.csv", index=False, encoding="utf-8")
bd = pd.read_csv(ANA / "breadth_difference.csv", encoding="utf-8")
bd[bd.set.str.startswith("genome")].to_csv(OUT / "explore_c2_genome_breadth_reference.csv", index=False, encoding="utf-8")

# ---------------------------------------------------------------- C3 and C4


def within_strain(df, col, levels, fam):
    out = []
    for s in sorted(df.strain.unique()):
        for lv in levels:
            out.append(dict(family=fam, strain=s, group=lv, **summ(df[(df.strain == s) & (df[col] == lv)]).to_dict()))
    t = pd.DataFrame(out)
    for lv in levels:
        out.append(dict(family=fam, strain="pooled (all cells)", group=lv, **summ(df[df[col] == lv]).to_dict()))
        sub = t[(t.group == lv) & (t.n > 0)]
        out.append(dict(family=fam, strain=f"equal strain weight ({len(sub)} strains with n>0)", group=lv,
                        n=int(sub.n.sum()), up_share=sub.up_share.mean(), down_share=sub.down_share.mean(),
                        pure_up=sub.pure_up.mean(), pure_down=sub.pure_down.mean(), changed_share=sub.changed_share.mean()))
    return out


c3 = []
c4 = []
for fam in ["target", "MED4"]:
    f = cells[cells.family == fam]
    c3 += within_strain(f, "subset", ["Pro core", "Pro accessory", "conserved"], fam)
    if fam == "target":
        # equal weight over strains that have both core and accessory cells
        both = [s for s in f.strain.unique()
                if {"Pro core", "Pro accessory"} <= set(f.loc[f.strain == s, "subset"])]
        for lv in ["Pro core", "Pro accessory"]:
            per = [summ(f[(f.strain == s) & (f.subset == lv)]) for s in both]
            c3.append(dict(family=fam, strain=f"equal weight, strains with both core and accessory ({';'.join(sorted(both))})",
                           group=lv, n=int(sum(p.n for p in per)), up_share=sum(p.up_share for p in per) / len(per),
                           down_share=sum(p.down_share for p in per) / len(per),
                           pure_up=sum(p.pure_up for p in per) / len(per), pure_down=sum(p.pure_down for p in per) / len(per)))
    p = f[f.breadth == "pro_only"]
    c4 += within_strain(p, "copy_class", ["single-copy", "multi-copy"], fam)
    for sb in ["Pro core", "Pro accessory"]:
        for cc in ["single-copy", "multi-copy"]:
            c4.append(dict(family=fam, strain=f"pooled, {sb} only", group=cc,
                           **summ(p[(p.subset == sb) & (p.copy_class == cc)]).to_dict()))
c3 = pd.DataFrame(c3)
c4 = pd.DataFrame(c4)
c3.to_csv(OUT / "explore_c3_core_accessory.csv", index=False, encoding="utf-8")
c4.to_csv(OUT / "explore_c4_copy_number.csv", index=False, encoding="utf-8")

pd.set_option("display.width", 250, "display.max_rows", 300, "display.max_colwidth", 60)
cols = ["n", "up_only", "down_only", "mixed", "unchanged", "up_share", "down_share", "pure_up", "pure_down"]
print("C1 summary\n", c1s.round(3).to_string(index=False))
print("\nC1 Pro-specific fall sources (target)\n", contrib.to_string(index=False))
print("\nC1 by unit (target)\n", c1u[c1u.family == "target"][["strain", "unit_id", "breadth_label"] + cols].round(3).to_string(index=False))
print("\nC2\n", c2[["scope", "set", "n", "up_share", "down_share", "changed_share", "up_ratio_to_genome", "down_ratio_to_genome"]].round(3).to_string(index=False))
print("\nC3\n", c3[["family", "strain", "group", "n", "up_share", "down_share", "pure_up", "pure_down"]].round(3).to_string(index=False))
print("\nC4\n", c4[["family", "strain", "group", "n", "up_share", "down_share", "pure_up", "pure_down"]].round(3).to_string(index=False))
