"""Analysis phase A, steps 4-5 and verification.

M8: for each hli up call (target and MED4), whether the ribosomal-protein set is called down in the same
unit (methods/data/comparison_set_calls.csv). Description only.
Flags table (deliverable 2): every hli time point x direction test, target and MED4 (plus the MIT0604 rows
removed by the marker check, untested, and the NATL2A axenic sensitivity rows), with background, flags and
unit calls.
Verification: 3 unit p-values recomputed by hand from the time-point counts with scipy hypergeom and a
separately written Simes (not hli_method).

Outputs (analysis/data/): hli_up_with_ribosomal.csv, test_table.csv, qc_hand_unit_p.csv
Run from the repo root (after 03):
  uv run python analyses/2026-12-10-hli_non_med4_rerun/analysis/scripts/04_flags_ribosomal_verify.py
"""
import sys
from pathlib import Path

import pandas as pd
from scipy.stats import hypergeom

A = Path("analyses/2026-12-10-hli_non_med4_rerun")
M, AN = A / "methods", A / "analysis"
sys.path.insert(0, str(M))
import hli_method as hm  # noqa: E402

D, OUT = M / "data", AN / "data"
uc = pd.read_csv(OUT / "hli_unit_calls.csv", encoding="utf-8", keep_default_na=False)
for c in ("called_up", "called_down", "mixed", "testable_up", "testable_down"):
    uc[c] = uc[c].map(hm._truthy)
tp = pd.read_csv(OUT / "hli_timepoints.csv", encoding="utf-8", keep_default_na=False)
tp["testable"] = tp["testable"].map(hm._truthy)
sc = pd.read_csv(OUT / "sensitivity_checks.csv", encoding="utf-8", keep_default_na=False)
for c in ("call_lost", "call_gained"):
    sc[c] = sc[c].map(hm._truthy)
cs = pd.read_csv(D / "comparison_set_calls.csv", encoding="utf-8", keep_default_na=False)
for c in ("called_up", "called_down"):
    cs[c] = cs[c].map(hm._truthy)
tt = pd.read_csv(D / "testable.csv", encoding="utf-8", keep_default_na=False)

# ------------------------------------------------------------ M8
rib = cs[cs.set_name == "ribosomal_proteins"].set_index(["family", "unit_id"])
m8 = []
for _, r in uc[uc["called_up"]].iterrows():
    k = (r["family"], r["unit_id"])
    rr = rib.loc[k] if k in rib.index else None
    m8.append({"family": r["family"], "label_family": "target" if r["family"] == "target" else "reference, already seen",
               "unit_id": r["unit_id"], "organism": r["organism"], "class": r["class"], "stress_kind": r["stress_kind"],
               "hli_unit_call": r["unit_call"], "hli_mixed": r["mixed"], "hli_q_up": r["bh_q_up"],
               "ribosomal_called_down": bool(rr["called_down"]) if rr is not None else None,
               "ribosomal_q_down": rr["bh_q_down"] if rr is not None else None,
               "ribosomal_called_up": bool(rr["called_up"]) if rr is not None else None,
               "ribosomal_unit_call": rr["unit_call"] if rr is not None else "no row",
               "ribosomal_testable_down": rr["testable_down"] if rr is not None else None})
m8 = pd.DataFrame(m8).sort_values(["family", "class", "unit_id"])
m8.to_csv(OUT / "hli_up_with_ribosomal.csv", index=False, encoding="utf-8")
pd.set_option("display.width", 250)
print(m8.to_string(index=False))

# ------------------------------------------------------------ flags table
block_lost = set(sc.loc[sc["check"].str.startswith("b:") & sc["call_lost"], "unit_id"] + "|" +
                 sc.loc[sc["check"].str.startswith("b:") & sc["call_lost"], "direction"])
array_lost = set(sc.loc[sc["check"].str.startswith("a:") & sc["call_lost"], "unit_id"] + "|" +
                 sc.loc[sc["check"].str.startswith("a:") & sc["call_lost"], "direction"])
removed = tt[(tt["marker_status"] == "fail_removed_from_unit") & (tt["role"] == "target")].copy()
removed["family"] = "target"
base = pd.concat([tp, removed], ignore_index=True)
ucx = uc.set_index("unit_id")
rows = []
for _, r in base.iterrows():
    u, d = r["unit_id"], r["direction"]
    flags = []
    if r["background_mode"] == "organism":
        flags.append("approximate")
    if r["marker_status"] == "fail_removed_from_unit":
        flags.append("uninterpretable (removed by marker check)")
    if r["marker_status"] == "no marker check":
        flags.append("no marker check")
    if r["class"] == "sensitivity_only":
        flags.append("sensitivity only (not a unit)")
    if not hm._truthy(r["testable"]):
        flags.append("time point not testable")
    unit = ucx.loc[u] if u in ucx.index else None
    if unit is not None:
        if unit["status"].startswith("not testable"):
            flags.append("unit not testable")
        elif not unit[f"testable_{d}"]:
            flags.append(f"unit not testable ({d})")
        if unit["mixed"]:
            flags.append("mixed")
        if f"{u}|{d}" in block_lost:
            flags.append("could be a single gene block" if d == "up" else "down call could be a single gene block")
        if f"{u}|{d}" in array_lost:
            flags.append("array-universe call lost")
    rows.append({"family": r["family"], "organism": r["organism"], "class": r["class"], "stress_kind": r["stress_kind"],
                 "unit_id": u, "experiment_id": r["experiment_id"], "timepoint": r["timepoint"], "direction": d,
                 "table_scope": r["table_scope"], "background_mode": r["background_mode"],
                 "n_background": r["n_background"], "n_changed": r["n_changed"],
                 "n_hli_in_background": r["n_hli_in_background"],
                 "k_hli_changed": r.get("k_hli_changed", "") if r["marker_status"] != "fail_removed_from_unit" else "",
                 "pvalue": r.get("pvalue", "") if r["marker_status"] != "fail_removed_from_unit" else "",
                 "power_floor": r["power_floor"], "testable": r["testable"], "marker_status": r["marker_status"],
                 "unit_p_dir": unit[f"unit_p_{d}"] if unit is not None else "",
                 "unit_q_dir": unit[f"bh_q_{d}"] if unit is not None else "",
                 "unit_called_dir": unit[f"called_{d}"] if unit is not None else "",
                 "unit_call": unit["unit_call"] if unit is not None else "",
                 "flags": "; ".join(flags)})
ft = pd.DataFrame(rows).sort_values(["family", "class", "organism", "unit_id", "experiment_id", "timepoint", "direction"])
ft.to_csv(OUT / "test_table.csv", index=False, encoding="utf-8")
print(f"\ntest_table rows {len(ft)}")
print(ft["flags"].str.split("; ").explode().value_counts().to_string())


# ------------------------------------------------------------ hand verification of 3 unit p-values
def simes_hand(ps):
    ps = sorted(ps)
    n = len(ps)
    return min(1.0, min(n * p / (i + 1) for i, p in enumerate(ps)))


hv = []
for u, d in [("NATL2A_darkness", "up"), ("MIT9312_plastic", "up"), ("MIT9313_nitrogen", "up")]:
    g = tp[(tp.unit_id == u) & (tp.direction == d) & tp["testable"]]
    exp_p = {}
    for e, ge in g.groupby("experiment_id"):
        ps = [float(hypergeom.sf(int(k) - 1, int(N), int(K), int(Mm))) if int(k) > 0 else 1.0
              for k, N, K, Mm in zip(ge.k_hli_changed, ge.n_background, ge.n_changed, ge.n_hli_in_background)]
        exp_p[e] = simes_hand(ps)
        for t, k, Mm, K, N, p, pt in zip(ge.timepoint, ge.k_hli_changed, ge.n_hli_in_background, ge.n_changed,
                                         ge.n_background, ps, ge.pvalue):
            hv.append({"unit_id": u, "direction": d, "experiment_id": e, "timepoint": t, "k": k, "M": Mm, "K": K, "N": N,
                       "p_hand": p, "p_tool": float(pt), "level": "time point"})
    up = simes_hand(list(exp_p.values()))
    p_file = float(uc.loc[uc.unit_id == u, f"unit_p_{d}"].iloc[0])
    hv.append({"unit_id": u, "direction": d, "level": "unit", "p_hand": up, "p_tool": p_file,
               "experiment_id": ";".join(f"{e}={v:.4g}" for e, v in exp_p.items())})
hv = pd.DataFrame(hv)
hv["rel_diff"] = (hv["p_hand"] - hv["p_tool"]).abs() / hv["p_tool"].abs().clip(lower=1e-300)
hv.to_csv(OUT / "qc_hand_unit_p.csv", index=False, encoding="utf-8")
print("\n" + hv[["unit_id", "level", "timepoint", "k", "M", "K", "N", "p_hand", "p_tool", "rel_diff"]].to_string(index=False))
