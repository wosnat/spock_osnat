"""hli_method — the frozen statistics and call rules of the hli analysis (proposal.md, decisions 5.50, 5.51).

Reusable logic only; scripts in methods/ and analysis/ import it. Every rule has a worked example.

1. Power floor (proposal "Testable"; decision 5.31)
   For one time point x direction with N genes in the background and K of them changed in that
   direction (genome-wide counts, from the table only), the power floor is the smallest set size m
   such that a gene set of m genes, ALL of them changed, reaches one-sided Fisher (hypergeometric)
   p < 0.05:
       p(m) = P(X >= m | population N, K successes, m draws) = C(K, m) / C(N, m)
       floor = min { m >= 1 : p(m) < alpha }   (None if no m <= K reaches it)
   Worked example: N = 100, K = 10. m = 1: 10/100 = 0.100; m = 2: C(10,2)/C(100,2) = 45/4950 =
   0.00909 < 0.05 -> floor = 2.
   A time point passes the floor if floor <= n_hli_in_background (the hli genes in that test's
   background). It is testable in a direction if K >= 10 (the 10-gene rule) AND it passes the floor.

2. Simes (combining correlated p-values; decision 5.26)
       p_simes = min_i ( n * p_(i) / i ), p_(1) <= ... <= p_(n), capped at 1.
   Worked example: p = [0.01, 0.04, 0.30] -> 3*0.01/1 = 0.03, 3*0.04/2 = 0.06, 3*0.30/3 = 0.30
   -> 0.03.

3. Time point -> experiment -> unit chain (proposal step 3)
   Raw time-point p-values (never the tool's p_adjust), testable time points only:
   experiment p = Simes over the experiment's testable time points in that direction;
   unit p = Simes over the experiment p's of the unit's experiments that have at least one
   testable time point. A unit with none is not testable in that direction (p = None).
   Worked example: experiment A testable p = [0.01, 0.04, 0.30] -> 0.03; experiment B testable
   p = [0.20] -> 0.20; unit p = Simes([0.03, 0.20]) = min(2*0.03/1, 2*0.20/2) = 0.06.

4. Benjamini–Hochberg over every testable unit (one family per gene set and direction).
       q_(i) = min_{j >= i} ( n * p_(j) / j ), capped at 1; call "up" at q < 0.05.
   Worked example: p = [0.01, 0.02, 0.03, 0.50] -> q = [0.04, 0.04, 0.04, 0.50].

5. Gene call at one time point (proposal step 5): a gene listed and significant -> 'up'/'down'
   by direction; listed, not significant -> 'not_changed'; absent from an all-genes table ->
   'not_measured'; absent from a table that lists only significant genes -> 'not_changed'
   ("not significant", counts as measured).

6. Unit cell (heatmaps; decision 5.45/5.51), over the unit's kept time points:
   unit not testable (either direction) -> 'not_testable'; gene measured at no time point ->
   'not_measured'; else 'mixed' if up at one and down at another; else 'up' if up at any; else
   'down' if down at any; else 'not_changed'.
   Set level: a unit called up and also called down counts as 'up' with the flag 'mixed'.

7. Block collapse for the re-test (proposal step 7). Each hli block becomes one pseudo-gene
   'block:<block_id>'; all other genes stay as they are. A block is in the background if any
   member is; it is changed (in the direction tested) if any member is. In tables that list only
   significant genes the background is the genome with each hli block counted as one gene.
   Worked example: genome {a,b,c,h1,h2,h3}, blocks B1={h1,h2}, B2={h3}; changed {a,h1}.
   -> background {a,b,c,block:B1,block:B2} (N = 5), changed {a, block:B1} (K = 2),
      set {block:B1, block:B2} (M = 2), overlap 1.

8. "Call lost" rule: put the unit's re-test p in place of its original p, all other units'
   p unchanged, redo BH; the call is lost if the unit's new q is not < 0.05. A lost call carries
   the flag "could be a single gene block"; the call itself does not change.
"""
from __future__ import annotations

from math import comb
from typing import Iterable, Mapping, Sequence

import numpy as np
from scipy.stats import hypergeom

ALPHA = 0.05
MIN_CHANGED = 10


# ---------------------------------------------------------------- p-value arithmetic
def hypergeom_upper(k: int, M: int, K: int, N: int) -> float:
    """One-sided Fisher (over-representation) p: P(X >= k) for a set of M genes drawn from a
    background of N with K changed. Same 2x2 as fisher_ora (alternative='greater')."""
    if k <= 0:
        return 1.0
    return float(hypergeom.sf(k - 1, N, K, M))


def power_floor(n_background: int, n_changed: int, alpha: float = ALPHA) -> int | None:
    """Smallest m with C(K, m) / C(N, m) < alpha (all m set genes changed); None if no m <= K."""
    N, K = int(n_background), int(n_changed)
    if N <= 0 or K <= 0:
        return None
    for m in range(1, K + 1):
        if comb(K, m) / comb(N, m) < alpha:
            return m
    return None


def timepoint_testable(n_changed: int, floor: int | None, n_set_in_background: int) -> dict:
    passes_10 = int(n_changed) >= MIN_CHANGED
    passes_floor = floor is not None and floor <= int(n_set_in_background)
    return {"passes_10_gene": passes_10, "passes_floor": passes_floor, "testable": passes_10 and passes_floor}


def _finite(pvals) -> np.ndarray:
    """p-values as floats; ValueError on NaN/inf or values outside [0, 1]."""
    p = np.asarray([float(x) for x in pvals], dtype=float)
    if not np.all(np.isfinite(p)):
        raise ValueError(f"non-finite p-value in {list(p)}")
    if p.size and (p.min() < 0 or p.max() > 1):
        raise ValueError(f"p-value outside [0, 1] in {list(p)}")
    return p


def simes(pvals: Iterable[float]) -> float | None:
    p = np.sort(_finite(pvals))
    if p.size == 0:
        return None
    n = p.size
    return float(min(1.0, np.min(n * p / np.arange(1, n + 1))))


def bh(pvals: Sequence[float]) -> list[float]:
    p = _finite(pvals)
    n = p.size
    if n == 0:
        return []
    order = np.argsort(p)
    ranked = p[order] * n / np.arange(1, n + 1)
    q_sorted = np.minimum.accumulate(ranked[::-1])[::-1]
    q = np.empty(n)
    q[order] = np.minimum(q_sorted, 1.0)
    return [float(x) for x in q]


# ---------------------------------------------------------------- the chain
def unit_chain(timepoints: Iterable[Mapping]) -> dict:
    """timepoints: rows with keys experiment_id, timepoint, pvalue (raw), testable (bool).
    Returns {'experiments': {exp: {'p': .., 'n_testable': .., 'pvalues': [..]}}, 'unit_p': ..}.
    Only testable time points enter; experiments without one are left out.
    A testable time point with a missing or non-finite p raises ValueError."""
    by_exp: dict[str, list[float]] = {}
    for r in timepoints:
        if _truthy(r["testable"]):
            p = _finite([r["pvalue"] if r["pvalue"] not in ("", None) else float("nan")])[0]
            by_exp.setdefault(r["experiment_id"], []).append(float(p))
    exps = {e: {"pvalues": ps, "n_testable": len(ps), "p": simes(ps)} for e, ps in by_exp.items()}
    unit_p = simes([v["p"] for v in exps.values()]) if exps else None
    return {"experiments": exps, "unit_p": unit_p}


def bh_calls(unit_p: Mapping[str, float | None], alpha: float = ALPHA) -> dict:
    """BH over the testable units (p not None). Returns {unit: {'p','q','called'}}; untestable
    units get q None, called False."""
    keys = [u for u, p in unit_p.items() if p is not None]
    q = bh([unit_p[u] for u in keys])
    out = {u: {"p": None, "q": None, "called": False} for u in unit_p}
    for u, qq in zip(keys, q):
        out[u] = {"p": unit_p[u], "q": qq, "called": qq < alpha}
    return out


def call_lost(unit_p: Mapping[str, float | None], unit: str, new_p: float, alpha: float = ALPHA) -> bool:
    """True if the unit's call is lost when new_p replaces its p (all other p unchanged).
    Only defined for a unit that was called with its original p: otherwise ValueError (the block
    check runs only on units called up)."""
    if not bh_calls(unit_p, alpha)[unit]["called"]:
        raise ValueError(f"call_lost: unit {unit!r} was not called with its original p")
    swapped = dict(unit_p)
    swapped[unit] = new_p
    return not bh_calls(swapped, alpha)[unit]["called"]


def unit_set_call(up_called: bool, down_called: bool) -> tuple[str, bool]:
    """Set-level unit call: ('up'|'down'|'not_up', mixed_flag)."""
    if up_called:
        return "up", bool(down_called)
    if down_called:
        return "down", False
    return "not_up", False


# ---------------------------------------------------------------- gene-level rules
ALL_GENES_SCOPES = {"all_detected_genes"}
KNOWN_SCOPES = {"all_detected_genes", "significant_only", "significant_any_timepoint", "filtered_subset", "top_n"}


def gene_call(table_scope: str, listed, significant, direction) -> str:
    """One gene at one time point. listed / significant may be bools or CSV strings.
    table_scope must be one of KNOWN_SCOPES (the KG's five values); anything else raises."""
    if table_scope not in KNOWN_SCOPES:
        raise ValueError(f"unknown table_scope {table_scope!r}")
    if not _truthy(listed):
        return "not_measured" if table_scope in ALL_GENES_SCOPES else "not_changed"
    if not _truthy(significant):
        return "not_changed"
    d = str(direction).lower()
    if d not in ("up", "down"):
        raise ValueError(f"significant gene needs direction up/down, got {direction!r}")
    return d


def unit_cell(calls: Iterable[str], unit_testable, kept: Iterable | None = None) -> str:
    """Heatmap cell for one gene x unit. calls: the gene's call at each of the unit's time points.
    Only kept time points count (kept = proposal drops applied AND the time point testable in
    either direction). Pass `kept` (booleans or CSV strings, parallel to calls) to filter here;
    with kept=None the caller must pass kept time points only."""
    if not _truthy(unit_testable):
        return "not_testable"
    calls = list(calls)
    if kept is not None:
        kept = list(kept)
        if len(kept) != len(calls):
            raise ValueError("kept must be parallel to calls")
        calls = [c for c, k in zip(calls, kept) if _truthy(k)]
    measured = [c for c in calls if c != "not_measured"]
    if not measured:
        return "not_measured"
    up, down = "up" in measured, "down" in measured
    if up and down:
        return "mixed"
    if up:
        return "up"
    if down:
        return "down"
    return "not_changed"


# ---------------------------------------------------------------- block collapse
def collapse_blocks(background: Iterable[str], changed: Iterable[str], gene_set: Iterable[str],
                    block_of: Mapping[str, str]) -> dict:
    """Replace every gene in an hli block by 'block:<id>'. block_of maps each hli locus tag to
    its block_id. Returns background, changed, gene_set as sorted lists of ids."""
    def c(ids):
        return sorted({("block:" + block_of[g]) if g in block_of else g for g in ids})
    return {"background": c(background), "changed": c(changed), "gene_set": c(gene_set)}


# ---------------------------------------------------------------- helpers
def _truthy(v) -> bool:
    """Bools from CSV strings: 'True'/'true'/'1'/'yes' -> True; 'False'/''/'0'/'nan' -> False."""
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if v is None:
        return False
    if isinstance(v, (int, np.integer)):
        return v != 0
    if isinstance(v, float):
        return v == v and v != 0
    s = str(v).strip().lower()
    if s in ("true", "1", "yes", "y", "t"):
        return True
    if s in ("false", "0", "no", "n", "f", "", "nan", "none", "na"):
        return False
    raise ValueError(f"cannot read {v!r} as a boolean")
