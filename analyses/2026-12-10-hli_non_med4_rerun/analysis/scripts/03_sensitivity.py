"""Analysis phase A, step 3: sensitivity checks on the hli unit calls (none changes a call; each flags).

All re-tests are hand hypergeometric tests (hm.hypergeom_upper) on the per-cluster DE inputs saved by 01
(qc_de_inputs.json: changed genes; the table background for all-genes tables). For tables that list
only significant genes the background is the genome (N from hli_timepoints.csv). 01 shows the hand test
reproduces gene_set_enrichment's p exactly on the unmodified hli set (qc_hli_crosscheck.csv).
Testable time points stay the frozen hli-defined ones (testable.csv) except where a check says otherwise (a).

Checks
 a  M7 array universe, restricted (review fix 1): N = the MIT9313 nitrogen-deprivation microarray table's gene
    list, K = changed & list, M = hli & list, k = hli & changed & list; power floor and testability recomputed.
    Run for MIT9313 phosphorus only (the list fits its table: 0 changed genes off it). Iron (its array covers
    loci off the list), chitosan and vDOM (RNA-seq) get status rows "no valid array universe in KG"; so does
    MIT9313 iron re-added (outside M7). The earlier unrestricted numbers are in
    qc_sens_a_unrestricted_invalid.csv, labelled "invalid: N swapped, K not restricted".
 b  Block check (proposal step 7): every unit called up (both families), up direction: hli blocks
    collapsed (hm.collapse_blocks), re-test, call_lost -> flag "could be a single gene block".
    Down calls are also re-tested and reported, marked outside the plan (plan: up only); a lost down call
    gets the flag "down call could be a single gene block".
 c  Kind-B: hli + the strain's kind-B genes; every unit of the target family re-tested, BH redone over
    the family; call changes flagged (lost / gained). Cross-checked against gene_set_enrichment.
 d  Identical non-neighbour copies: hli genes of one strain with identical amino-acid sequence
    (gene_aa_sequence) that sit in different blocks -> the whole identical group becomes one pseudo-gene
    (in background if any member is; changed if any member is). Both families re-tested, BH redone,
    call changes flagged.
 e  NATL2A darkness from the axenic experiment: chain over its testable time points; its unit p put in
    place of the coculture darkness p in the target family, BH redone.

Outputs (analysis/data/): sensitivity_checks.csv, qc_sens_a_array_universe.csv, qc_sens_b_blocks.csv,
  qc_sens_c_kindb.csv, qc_sens_d_identical_copies.csv, qc_sens_d_timepoints.csv, qc_sens_e_axenic.csv,
  qc_03_warnings.txt
Run from the repo root (after 02):
  uv run python analyses/2026-12-10-hli_non_med4_rerun/analysis/scripts/03_sensitivity.py
"""
import json
import sys
from pathlib import Path

import pandas as pd
from multiomics_explorer import GraphConnection, gene_aa_sequence, gene_set_enrichment

A = Path("analyses/2026-12-10-hli_non_med4_rerun")
M, AN = A / "methods", A / "analysis"
sys.path.insert(0, str(M))
import hli_method as hm  # noqa: E402

D, OUT = M / "data", AN / "data"
tp = pd.read_csv(OUT / "hli_timepoints.csv", encoding="utf-8", keep_default_na=False)
for c in ("testable", "passes_10_gene"):
    tp[c] = tp[c].map(hm._truthy)
tp["pvalue"] = tp["pvalue"].astype(float)
long = pd.read_csv(OUT / "qc_hli_unit_calls_long.csv", encoding="utf-8", keep_default_na=False)
long["unit_p"] = pd.to_numeric(long["unit_p"], errors="coerce")
long["called"] = long["called"].map(hm._truthy)
cache = json.loads((OUT / "qc_de_inputs.json").read_text(encoding="utf-8"))
hli = pd.read_csv(D / "hli_set.csv", encoding="utf-8")
blocks = pd.read_csv(D / "hli_blocks.csv", encoding="utf-8")
kindb = pd.read_csv(D / "hli_kind_b.csv", encoding="utf-8")
ex = pd.read_csv(D / "experiments.csv", encoding="utf-8", keep_default_na=False)

_keys = [(v["experiment_id"], v["timepoint"], v["direction"]) for v in cache.values()]
assert len(_keys) == len(set(_keys)), "duplicate (experiment, timepoint, direction) keys in qc_de_inputs.json"
key_of = {(v["experiment_id"], v["timepoint"], v["direction"]): k for k, v in cache.items()}
HLI = {o: sorted(g["locus_tag"]) for o, g in hli.groupby("organism")}
fam_tp = tp[tp["class"] != "sensitivity_only"]


def family_p(fam, d):
    g = long[(long.family == fam) & (long.direction == d)]
    return {u: (None if p != p else float(p)) for u, p in zip(g["unit_id"], g["unit_p"])}


def swapped_q(unit_p, unit, new_p):
    s = dict(unit_p)
    s[unit] = new_p
    return hm.bh_calls(s)[unit]


def test_row(r, gene_set, group_of=None, n_override=None):
    """Hand test for one time-point row. group_of: gene -> pseudo id (collapsed); None = no collapse."""
    group_of = group_of or {}
    c = cache[key_of[(r["experiment_id"], r["timepoint"], r["direction"])]]
    col = lambda ids: {group_of.get(g, g) for g in ids}  # noqa: E731
    ch = col(c["changed"])
    S = col(gene_set)
    if c["background"] is not None:
        bg = col(c["background"])
        N = len(bg)
        Sb = S & bg
    else:
        # genome background: every set gene is in the genome; N shrinks by (members - 1) per pseudo group
        members = {}
        for g, pid in group_of.items():
            members.setdefault(pid, set()).add(g)
        N = int(r["n_background"]) - sum(len(v) - 1 for v in members.values())
        Sb = S
    if n_override is not None:
        N = n_override
    k = len(S & ch & (Sb))
    return {"k": k, "M": len(Sb), "K": len(ch), "N": N, "p": hm.hypergeom_upper(k, len(Sb), len(ch), N)}


def unit_retest(rows, gene_set, group_of=None, n_override=None, testable_col="testable"):
    recs, out = [], []
    for _, r in rows.iterrows():
        t = test_row(r, gene_set, group_of, n_override)
        recs.append({"experiment_id": r["experiment_id"], "timepoint": r["timepoint"], "pvalue": t["p"],
                     "testable": r[testable_col]})
        out.append({**{c: r[c] for c in ("unit_id", "experiment_id", "timepoint", "direction")}, **t,
                    "p_main": r["pvalue"], "testable": r[testable_col]})
    return hm.unit_chain(recs)["unit_p"], out


rows_out, warns = [], []


def add(fam, unit, d, check, main_p, main_q, main_called, new_p, new_q, new_called, detail, flag_name, status="run"):
    lost = bool(main_called) and not bool(new_called)
    gained = (not bool(main_called)) and bool(new_called)
    if status != "run":
        lost = gained = False
    rows_out.append({"family": fam, "unit_id": unit, "direction": d, "check": check, "status": status,
                     "main_unit_p": main_p, "main_q": main_q, "main_called": bool(main_called),
                     "check_unit_p": new_p, "check_q": new_q, "check_called": bool(new_called),
                     "call_lost": lost, "call_gained": gained,
                     "flag": (flag_name if lost else ("call gained under check" if gained else "")), "detail": detail})


main_calls = {}
for (f, d), g in long.groupby(["family", "direction"]):
    calls = hm.bh_calls(family_p(f, d))
    for u, v in calls.items():
        main_calls[(f, d, u)] = v

# ------------------------------------------------------------------ a: M7 array universe (restricted)
# Review fix 1: the 2,241-gene list is the MIT9313 nitrogen-deprivation microarray table. The restricted test
# uses N = the list, K = changed & list, M = hli & list, k = hli & changed & list. It is valid only where the
# list is the table's universe: MIT9313 phosphorus (microarray; 0 changed genes off the list, asserted).
# Iron: its array covers loci absent from the list; chitosan and vDOM are RNA-seq -> status rows only.
# The earlier unrestricted numbers (N swapped, K not restricted) are kept in a qc file labelled invalid.
M7_UNITS = ["MIT9313_iron", "MIT9313_phosphorus", "MIT9313_chitosan", "MIT9313_vDOM"]
M7_VALID = ["MIT9313_phosphorus"]
org13 = "Prochlorococcus MIT9313"
sig_units = sorted(tp[(tp.organism == org13) & (tp.family == "target") & (tp.background_mode == "organism")
                      & (tp["class"] != "sensitivity_only")]["unit_id"].unique())
print("MIT9313 target units on genome background:", sig_units)
nit = [k for k, v in cache.items() if v["experiment_id"].startswith("10.1038/msb4100087_nitrogen_nitrogen_deprivation_mit9313")
       and v["background"] is not None]
universes = {frozenset(cache[k]["background"]) for k in nit}
assert len(universes) == 1, "nitrogen table backgrounds differ across time points"
ARRAY = set(next(iter(universes)))
N_ARRAY = len(ARRAY)
hli13 = set(HLI[org13])
print(f"array list N = {N_ARRAY}; MIT9313 hli on list {len(hli13 & ARRAY)} of {len(hli13)}; "
      f"MIT9313 kind-B gene on list: {sorted(set(kindb.locus_tag) & ARRAY)}")
omics = dict(zip(ex["experiment_id"], ex["omics_type"]))
qa, qa_bad = [], []
for u in sig_units:
    for d in ("up", "down"):
        rows = fam_tp[(fam_tp.unit_id == u) & (fam_tp.direction == d)]
        off = []
        for _, r in rows.iterrows():
            c = cache[key_of[(r["experiment_id"], r["timepoint"], r["direction"])]]
            off.append((r["timepoint"], len(set(c["changed"]) - ARRAY), len(c["changed"])))
            # invalid unrestricted variant, kept for the record only
            t_bad = test_row(r, HLI[org13], n_override=N_ARRAY)
            qa_bad.append({"label": "invalid: N swapped, K not restricted", "unit_id": u, "timepoint": r["timepoint"],
                           "direction": d, **t_bad, "p_main": r["pvalue"],
                           "changed_not_on_array": len(set(c["changed"]) - ARRAY)})
        mc = main_calls[("target", d, u)]
        label = "a: M7 array universe, restricted (N=%d)" % N_ARRAY + ("" if u in M7_UNITS else " - outside M7")
        omt = sorted({omics[e] for e in rows["experiment_id"]})
        if u not in M7_VALID:
            if any(o != "MICROARRAY" for o in omt):
                why = f"no valid array universe in KG: {'/'.join(omt)} experiment, no array"
            else:
                worst = max(off, key=lambda x: x[1])
                why = (f"no valid array universe in KG: this array covers loci absent from the nitrogen-array list "
                       f"({worst[1]} of {worst[2]} {d} genes off the list at {worst[0]})")
            add("target", u, d, label, mc["p"], mc["q"], mc["called"], None, None, False, why, "",
                status="no valid array universe in KG")
            continue
        assert all(o == 0 for _, o, _ in off), (u, d, off)  # the list fits this table
        recs = []
        for _, r in rows.iterrows():
            c = cache[key_of[(r["experiment_id"], r["timepoint"], r["direction"])]]
            ch = set(c["changed"]) & ARRAY
            S = hli13 & ARRAY
            k = len(S & ch)
            fl = hm.power_floor(N_ARRAY, len(ch))
            tst = hm.timepoint_testable(len(ch), fl, len(S))["testable"]
            p = hm.hypergeom_upper(k, len(S), len(ch), N_ARRAY)
            recs.append({"experiment_id": r["experiment_id"], "timepoint": r["timepoint"], "pvalue": p, "testable": tst})
            qa.append({"unit_id": u, "timepoint": r["timepoint"], "direction": d, "k": k, "M": len(S), "K": len(ch),
                       "N": N_ARRAY, "p": p, "p_main": r["pvalue"], "power_floor_genome": r["power_floor"],
                       "power_floor_array": fl, "testable_genome": r["testable"], "testable_array": tst,
                       "N_genome": r["n_background"], "changed_not_on_array": len(set(c["changed"]) - ARRAY)})
        new_p = hm.unit_chain(recs)["unit_p"]
        fp = family_p("target", d)
        if new_p is None:
            add("target", u, d, label, mc["p"], mc["q"], mc["called"], None, None, False,
                "not testable under the restricted list", "", status="not testable under check")
            continue
        nq = swapped_q(fp, u, new_p)
        if mc["called"]:
            assert hm.call_lost(fp, u, new_p) == (not nq["called"])
        add("target", u, d, label, mc["p"], mc["q"], mc["called"], new_p, nq["q"], nq["called"],
            "this unit's p swapped, others unchanged", "array-universe call lost")
pd.DataFrame(qa).to_csv(OUT / "qc_sens_a_array_universe.csv", index=False, encoding="utf-8")
pd.DataFrame(qa_bad).to_csv(OUT / "qc_sens_a_unrestricted_invalid.csv", index=False, encoding="utf-8")
M7_CALLED_GENOME = {u: {d: bool(main_calls[("target", d, u)]["called"]) for d in ("up", "down")} for u in M7_UNITS}
print("M7 units called under the genome background:", M7_CALLED_GENOME)

# ------------------------------------------------------------------ b: block check
block_of = dict(zip(blocks.locus_tag, blocks.block_id))
qb = []
for (f, d, u), mc in main_calls.items():
    if not mc["called"]:
        continue
    rows = fam_tp[(fam_tp.unit_id == u) & (fam_tp.direction == d)]
    org = rows["organism"].iloc[0]
    hs = HLI[org]
    missing = [g for g in hs if g not in block_of]
    assert not missing, (org, missing)
    gof = {g: "block:" + block_of[g] for g in hs}
    # check against the module's collapse on one example row
    new_p, recs = unit_retest(rows, hs, gof)
    for rec in recs:
        c = cache[key_of[(rec["experiment_id"], rec["timepoint"], rec["direction"])]]
        if c["background"] is not None:
            cb = hm.collapse_blocks(c["background"], c["changed"], hs, block_of)
            assert len(cb["background"]) == rec["N"] and len(cb["changed"]) == rec["K"], "collapse mismatch"
        qb.append({**rec, "family": f, "n_hli": len(hs), "n_blocks": len({block_of[g] for g in hs})})
    fp = family_p(f, d)
    nq = swapped_q(fp, u, new_p)
    lost = hm.call_lost(fp, u, new_p)
    assert lost == (not nq["called"])
    label = "b: block check" + ("" if d == "up" else " (down call; outside the plan, which checks up calls)")
    add(f, u, d, label, mc["p"], mc["q"], mc["called"], new_p, nq["q"], nq["called"],
        f"{len(hs)} hli genes -> {len({block_of[g] for g in hs})} blocks",
        "could be a single gene block" if d == "up" else "down call could be a single gene block")
pd.DataFrame(qb).to_csv(OUT / "qc_sens_b_blocks.csv", index=False, encoding="utf-8")

# ------------------------------------------------------------------ c: kind-B
KB = {o: sorted(g["locus_tag"]) for o, g in kindb.groupby("organism")}
qc_rows, newp_c = [], {}
for d in ("up", "down"):
    fp = family_p("target", d)
    newp = dict(fp)
    for u in fp:
        if fp[u] is None:
            continue
        rows = fam_tp[(fam_tp.unit_id == u) & (fam_tp.direction == d)]
        org = rows["organism"].iloc[0]
        if org not in KB:
            continue
        p, recs = unit_retest(rows, HLI[org] + KB[org])
        newp[u] = p
        for rec in recs:
            qc_rows.append({**rec, "organism": org, "kind_b_added": ";".join(KB[org])})
    nc = hm.bh_calls(newp)
    for u in fp:
        if fp[u] is None:
            continue
        mc = main_calls[("target", d, u)]
        changed_set = u in {r["unit_id"] for r in qc_rows}
        if mc["called"] or nc[u]["called"] or changed_set:
            add("target", u, d, "c: kind-B genes added", mc["p"], mc["q"], mc["called"], newp[u], nc[u]["q"],
                nc[u]["called"], "set changed in this unit" if changed_set else "set unchanged (no kind-B gene in strain); q moves with the family",
                "kind-B call change")
qc_df = pd.DataFrame(qc_rows)
# cross-check the hand kind-B test against gene_set_enrichment
with GraphConnection() as conn:
    xs = []
    for org in KB:
        ids = sorted(qc_df.loc[qc_df.organism == org, "experiment_id"].unique())
        res = gene_set_enrichment(organism=org, experiment_ids=ids, gene_sets={"hli_kindB": HLI[org] + KB[org]},
                                  include_nonsignificant=True, conn=conn)
        warns += [f"{org} gene_set_enrichment (kind-B): {w}" for w in res.warnings]
        print(f"{org}: gene_set_enrichment kind-B rows={len(res.results)}")
        r = res.results[["experiment_id", "timepoint", "direction", "pvalue", "count"]]
        xs.append(qc_df[qc_df.organism == org].merge(r, on=["experiment_id", "timepoint", "direction"], how="left"))
    qc_df = pd.concat(xs, ignore_index=True)
    qc_df["tool_p_kindB"] = qc_df["pvalue"].fillna(1.0)
    qc_df["tool_k_kindB"] = qc_df["count"]
    qc_df = qc_df.drop(columns=["pvalue", "count"])
    qc_df["p_absdiff_vs_tool"] = (qc_df["p"] - qc_df["tool_p_kindB"]).abs()
    print(f"kind-B hand vs tool: max |dp| = {qc_df['p_absdiff_vs_tool'].max():.3g}")
    qc_df.to_csv(OUT / "qc_sens_c_kindb.csv", index=False, encoding="utf-8")

    # -------------------------------------------------------------- d: identical non-neighbour copies
    orgs_d = sorted(fam_tp["organism"].unique())
    tags = sorted(hli[hli.organism.isin(orgs_d)]["locus_tag"])
    sq = gene_aa_sequence(locus_tags=tags, limit=None, conn=conn)
    warns += [f"gene_aa_sequence: {w}" for w in sq.get("warnings", [])]
    print(f"gene_aa_sequence: total_matching={sq['total_matching']} returned={sq['returned']} "
          f"not_found={sq['not_found']} not_matched={sq['not_matched']}")
seqs = pd.DataFrame(sq["results"])[["locus_tag", "organism_name", "sequence_length", "sequence"]]
seqs = seqs.merge(hli[["locus_tag", "organism", "group_id"]], on="locus_tag", how="left")
seqs["block_id"] = seqs["locus_tag"].map(block_of)
grp_rows, gof_d = [], {}
for (o, s), g in seqs.groupby(["organism", "sequence"]):
    if len(g) < 2:
        continue
    nb = g["block_id"].nunique()
    gid = f"{o.replace('Prochlorococcus ', '')}_ident_{len(grp_rows) + 1:02d}"
    collapse = nb >= 2
    grp_rows.append({"organism": o, "identical_group": gid, "n_genes": len(g), "n_blocks": nb,
                     "locus_tags": ";".join(sorted(g["locus_tag"])), "blocks": ";".join(sorted(g["block_id"])),
                     "ortholog_groups": ";".join(sorted(g["group_id"].fillna("none").unique())),
                     "aa_length": int(g["sequence_length"].iloc[0]),
                     "same_block_members": int(len(g) - nb), "collapsed_in_check_d": collapse})
    if collapse:
        for t in g["locus_tag"]:
            gof_d[t] = "ident:" + gid
idg = pd.DataFrame(grp_rows)
idg.to_csv(OUT / "qc_sens_d_identical_copies.csv", index=False, encoding="utf-8")
print(f"identical groups: {len(idg)}; collapsed (span >= 2 blocks): {int(idg['collapsed_in_check_d'].sum()) if len(idg) else 0}")
if len(idg):
    print(idg.drop(columns=["blocks"]).to_string(index=False))
orgs_with_d = {seqs.loc[seqs.locus_tag == t, "organism"].iloc[0] for t in gof_d}
qd = []
for f in ("target", "MED4"):
    for d in ("up", "down"):
        fp = family_p(f, d)
        newp = dict(fp)
        touched = set()
        for u in fp:
            if fp[u] is None:
                continue
            rows = fam_tp[(fam_tp.unit_id == u) & (fam_tp.direction == d)]
            org = rows["organism"].iloc[0]
            if org not in orgs_with_d:
                continue
            p, recs = unit_retest(rows, HLI[org], {k: v for k, v in gof_d.items() if k in set(HLI[org])})
            newp[u] = p
            touched.add(u)
            qd += [{**r, "family": f, "organism": org} for r in recs]
        nc = hm.bh_calls(newp)
        for u in fp:
            if fp[u] is None:
                continue
            mc = main_calls[(f, d, u)]
            if mc["called"] or nc[u]["called"] or u in touched:
                add(f, u, d, "d: identical non-neighbour copies counted once", mc["p"], mc["q"], mc["called"],
                    newp[u], nc[u]["q"], nc[u]["called"],
                    "set collapsed in this unit" if u in touched else "no collapsed group in strain; q moves with the family",
                    "identical-copy call change")
pd.DataFrame(qd).to_csv(OUT / "qc_sens_d_timepoints.csv", index=False, encoding="utf-8")

# ------------------------------------------------------------------ e: NATL2A axenic darkness
ax = tp[tp["class"] == "sensitivity_only"]
qe = []
for d in ("up", "down"):
    rows = ax[ax.direction == d]
    ch = hm.unit_chain(rows.to_dict("records"))
    fp = family_p("target", d)
    mc = main_calls[("target", d, "NATL2A_darkness")]
    nq = swapped_q(fp, "NATL2A_darkness", ch["unit_p"]) if ch["unit_p"] is not None else {"q": None, "called": False}
    add("target", "NATL2A_darkness", d, "e: NATL2A darkness read from the axenic experiment", mc["p"], mc["q"],
        mc["called"], ch["unit_p"], nq["q"], nq["called"],
        f"axenic testable time points {int(rows['testable'].sum())} of {len(rows)}; "
        f"k/M per time point: " + "; ".join(f"{t}={k}/{m} (K={n}, p={p:.3g})" for t, k, m, n, p in
                                           zip(rows.timepoint, rows.k_hli_changed, rows.n_hli_in_background,
                                               rows.n_changed, rows.pvalue)),
        "axenic reading differs")
    for _, r in rows.iterrows():
        qe.append({c: r[c] for c in ("experiment_id", "timepoint", "direction", "n_background", "n_changed",
                                     "n_hli_in_background", "k_hli_changed", "pvalue", "testable")})
pd.DataFrame(qe).to_csv(OUT / "qc_sens_e_axenic.csv", index=False, encoding="utf-8")

sc = pd.DataFrame(rows_out)
sc.to_csv(OUT / "sensitivity_checks.csv", index=False, encoding="utf-8")
pd.set_option("display.width", 250)
pd.set_option("display.max_colwidth", 60)
print("\n" + sc.drop(columns=["detail"]).to_string(index=False))
print("\nflags raised:")
print(sc[sc.flag != ""][["family", "unit_id", "direction", "check", "flag"]].to_string(index=False))
(OUT / "qc_03_warnings.txt").write_text("\n".join(sorted(set(warns))) + "\n", encoding="utf-8")
for w in sorted(set(warns)):
    print("  ", w[:300])
