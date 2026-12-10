"""Toy tests for methods/hli_method.py. Fixtures are CSV text read with csv.DictReader, so every
field arrives as the string a real CSV yields. Expected values are computed by hand (comments).

Run from the repo root:
  uv run python -m pytest -q analyses/2026-12-10-hli_non_med4_rerun/methods/tests
"""
import csv
import io
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import hli_method as hm  # noqa: E402


def rows(text):
    return list(csv.DictReader(io.StringIO(text.strip())))


# ------------------------------------------------------------------ Simes
def test_simes_worked_example():
    # sorted 0.01, 0.04, 0.30: 3*.01/1 = .03, 3*.04/2 = .06, 3*.30/3 = .30 -> .03
    assert hm.simes([0.30, 0.01, 0.04]) == pytest.approx(0.03)


def test_simes_single_and_cap():
    assert hm.simes([0.2]) == pytest.approx(0.2)
    assert hm.simes([0.9, 0.95]) == pytest.approx(0.95)  # 2*.9/1 = 1.8, 2*.95/2 = .95
    assert hm.simes([]) is None


def test_simes_from_csv_strings():
    r = rows("p\n0.02\n0.5")
    # 2*.02/1 = .04, 2*.5/2 = .5 -> .04
    assert hm.simes([x["p"] for x in r]) == pytest.approx(0.04)


# ------------------------------------------------------------------ BH
def test_bh_worked_example():
    # n=4: .01*4/1=.04, .02*4/2=.04, .03*4/3=.04, .5*4/4=.5 -> [.04,.04,.04,.5]
    assert hm.bh([0.01, 0.02, 0.03, 0.50]) == pytest.approx([0.04, 0.04, 0.04, 0.50])


def test_bh_monotone_and_order_kept():
    # input order 0.04, 0.01, 0.03: sorted .01*3/1=.03, .03*3/2=.045, .04*3/3=.04 -> step-up min
    # from the top: .04, then min(.045,.04)=.04, then min(.03,.04)=.03 -> by input [.04, .03, .04]
    assert hm.bh([0.04, 0.01, 0.03]) == pytest.approx([0.04, 0.03, 0.04])


# ------------------------------------------------------------------ chain
CHAIN = """
experiment_id,timepoint,pvalue,testable
A,t1,0.01,True
A,t2,0.04,True
A,t3,0.30,True
A,t4,0.001,False
B,t1,0.20,True
C,t1,0.0001,False
"""


def test_unit_chain_testable_only():
    out = hm.unit_chain(rows(CHAIN))
    # A: Simes(.01,.04,.30) = .03 (t4 is not testable and must not enter)
    assert out["experiments"]["A"]["p"] == pytest.approx(0.03)
    assert out["experiments"]["A"]["n_testable"] == 3
    # B: .20; C: no testable time point -> left out
    assert out["experiments"]["B"]["p"] == pytest.approx(0.20)
    assert "C" not in out["experiments"]
    # unit: Simes(.03, .20) = min(2*.03/1, 2*.20/2) = .06
    assert out["unit_p"] == pytest.approx(0.06)


def test_unit_chain_nothing_testable():
    out = hm.unit_chain(rows("experiment_id,timepoint,pvalue,testable\nA,t1,0.01,False"))
    assert out["unit_p"] is None and out["experiments"] == {}


# ------------------------------------------------------------------ power floor
def test_power_floor_worked_example():
    # N=100, K=10: m=1 10/100 = .1; m=2 45/4950 = .00909 -> 2
    assert hm.power_floor(100, 10) == 2


def test_power_floor_larger_K():
    # N=100, K=60: m=5 C(60,5)/C(100,5) = 5461512/75287520 = .0725; m=6 50063860/1192052400 = .0420
    assert hm.power_floor(100, 60) == 6


def test_power_floor_unreachable_and_zero():
    # N=4, K=3: m=1 .75, m=2 3/6 = .5, m=3 1/4 = .25 -> never < .05
    assert hm.power_floor(4, 3) is None
    assert hm.power_floor(100, 0) is None


def test_power_floor_matches_hypergeom():
    # all m genes changed: p(m) = P(X >= m) with M = m; floor m has p < .05, m-1 does not
    N, K = 2241, 19
    m = hm.power_floor(N, K)
    assert hm.hypergeom_upper(m, m, K, N) < 0.05
    assert m == 1 or hm.hypergeom_upper(m - 1, m - 1, K, N) >= 0.05


def test_timepoint_testable_from_csv():
    r = rows("n_changed,floor,n_hli\n9,2,5\n10,2,5\n40,6,5\n40,,5")
    got = [hm.timepoint_testable(int(x["n_changed"]), int(x["floor"]) if x["floor"] else None, int(x["n_hli"]))
           for x in r]
    assert [g["testable"] for g in got] == [False, True, False, False]
    assert [g["passes_10_gene"] for g in got] == [False, True, True, True]
    assert [g["passes_floor"] for g in got] == [True, True, False, False]


# ------------------------------------------------------------------ gene call and unit cell
GENE = """
table_scope,listed,significant,direction,expected
all_detected_genes,False,,,not_measured
significant_only,False,,,not_changed
significant_any_timepoint,False,,,not_changed
filtered_subset,False,,,not_changed
all_detected_genes,True,False,,not_changed
all_detected_genes,True,True,up,up
significant_any_timepoint,True,True,down,down
"""


def test_gene_call_not_measured_vs_not_significant():
    for x in rows(GENE):
        assert hm.gene_call(x["table_scope"], x["listed"], x["significant"], x["direction"]) == x["expected"], x


def test_gene_call_string_false_is_false():
    # the bool("False") trap
    assert hm.gene_call("all_detected_genes", "False", "False", "") == "not_measured"


CELL = """
calls,unit_testable,expected
up|down|not_changed,True,mixed
up|not_measured,True,up
down|not_changed,True,down
not_changed|not_changed,True,not_changed
not_measured|not_measured,True,not_measured
up|up,False,not_testable
down|up,True,mixed
"""


def test_unit_cell_rule():
    for x in rows(CELL):
        assert hm.unit_cell(x["calls"].split("|"), x["unit_testable"]) == x["expected"], x


def test_unit_set_call_mixed():
    assert hm.unit_set_call(True, True) == ("up", True)
    assert hm.unit_set_call(True, False) == ("up", False)
    assert hm.unit_set_call(False, True) == ("down", False)
    assert hm.unit_set_call(False, False) == ("not_up", False)


# ------------------------------------------------------------------ BH calls and call lost
UNITS = """
unit,p
A,0.01
B,0.02
C,0.03
D,0.50
E,
"""


def test_bh_calls_skip_untestable():
    up = {x["unit"]: (float(x["p"]) if x["p"] else None) for x in rows(UNITS)}
    out = hm.bh_calls(up)
    # E untestable: out of the family (n = 4); q = [.04,.04,.04,.5]
    assert out["E"]["q"] is None and out["E"]["called"] is False
    assert out["A"]["q"] == pytest.approx(0.04) and out["A"]["called"]
    assert not out["D"]["called"]


def test_call_lost_and_kept():
    up = {x["unit"]: (float(x["p"]) if x["p"] else None) for x in rows(UNITS)}
    # A -> .20: sorted .02,.03,.20,.50 -> 4*.02=.08, 4*.03/2=.06, 4*.2/3=.267, .5 -> q_A = .267: lost
    assert hm.call_lost(up, "A", 0.20) is True
    # A -> .015: sorted .015,.02,.03,.5 -> .06,.04,.04,.5 -> q = .04,.04,.04: kept
    assert hm.call_lost(up, "A", 0.015) is False
    # the other units' p are not changed by the swap
    assert up["B"] == 0.02


# ------------------------------------------------------------------ block collapse
BLOCKS = """
locus_tag,block_id
h1,B1
h2,B1
h3,B2
"""


def test_collapse_blocks_worked_example():
    block_of = {x["locus_tag"]: x["block_id"] for x in rows(BLOCKS)}
    out = hm.collapse_blocks(background=["a", "b", "c", "h1", "h2", "h3"], changed=["a", "h1"],
                             gene_set=["h1", "h2", "h3"], block_of=block_of)
    assert out["background"] == ["a", "b", "block:B1", "block:B2", "c"]  # N = 5
    assert out["changed"] == ["a", "block:B1"]  # K = 2: B1 up because one member is
    assert out["gene_set"] == ["block:B1", "block:B2"]  # M = 2
    # overlap 1 of M = 2: P(X >= 1) = 1 - C(3,2)/C(5,2) = 1 - 3/10 = .7
    assert hm.hypergeom_upper(1, 2, 2, 5) == pytest.approx(0.7)


def test_collapse_block_in_background_if_any_member_is():
    block_of = {"h1": "B1", "h2": "B1"}
    out = hm.collapse_blocks(background=["a", "h2"], changed=[], gene_set=["h1", "h2"], block_of=block_of)
    assert out["background"] == ["a", "block:B1"]


def test_block_retest_with_fisher_ora_matches_hand_value():
    # the explorer's own Fisher primitive on collapsed ids must give the hand value .7
    from multiomics_explorer import EnrichmentInputs, fisher_ora
    out = hm.collapse_blocks(background=["a", "b", "c", "h1", "h2", "h3"], changed=["a", "h1"],
                             gene_set=["h1", "h2", "h3"], block_of={"h1": "B1", "h2": "B1", "h3": "B2"})
    inputs = EnrichmentInputs(organism_name="toy", gene_sets={"u|t|up": out["changed"]},
                              background={"u|t|up": out["background"]}, cluster_metadata={"u|t|up": {}})
    t2g = pd.DataFrame({"term_id": "hli", "term_name": "hli", "locus_tag": out["gene_set"]})
    res = fisher_ora(inputs, t2g, min_gene_set_size=1, max_gene_set_size=None)
    assert res.results.loc[0, "pvalue"] == pytest.approx(0.7)
    assert res.results.loc[0, "gene_ratio"] == "1/2" and res.results.loc[0, "bg_ratio"] == "2/5"


def test_truthy_rejects_garbage():
    with pytest.raises(ValueError):
        hm._truthy("maybe")


# ------------------------------------------------------------------ guards (code review)
def test_simes_rejects_nan():
    with pytest.raises(ValueError):
        hm.simes([0.01, float("nan")])


def test_bh_rejects_nan():
    with pytest.raises(ValueError):
        hm.bh([0.01, float("nan"), 0.2])


def test_unit_chain_rejects_nan_and_blank_on_testable():
    with pytest.raises(ValueError):
        hm.unit_chain(rows("experiment_id,timepoint,pvalue,testable\nA,t1,nan,True"))
    with pytest.raises(ValueError):
        hm.unit_chain(rows("experiment_id,timepoint,pvalue,testable\nA,t1,,True"))
    # a non-testable time point with a blank p is ignored
    out = hm.unit_chain(rows("experiment_id,timepoint,pvalue,testable\nA,t1,,False\nA,t2,0.2,True"))
    assert out["unit_p"] == pytest.approx(0.2)


def test_call_lost_raises_for_unit_never_called():
    up = {x["unit"]: (float(x["p"]) if x["p"] else None) for x in rows(UNITS)}
    # D (p .5, q .5) was not called: the block check is undefined for it
    with pytest.raises(ValueError):
        hm.call_lost(up, "D", 0.001)


def test_gene_call_rejects_unknown_scope():
    with pytest.raises(ValueError):
        hm.gene_call("whole_genome", "False", "", "")
    # the five KG scopes are accepted; top_n absent reads as not changed
    assert hm.gene_call("top_n", "False", "", "") == "not_changed"


def test_unit_cell_kept_filter():
    # t1 up (kept), t2 down (dropped time point) -> 'up', not 'mixed'
    r = rows("call,kept\nup,True\ndown,False")
    assert hm.unit_cell([x["call"] for x in r], "True", kept=[x["kept"] for x in r]) == "up"
    # nothing kept -> not measured
    assert hm.unit_cell(["up"], "True", kept=["False"]) == "not_measured"
    with pytest.raises(ValueError):
        hm.unit_cell(["up", "down"], "True", kept=["True"])
