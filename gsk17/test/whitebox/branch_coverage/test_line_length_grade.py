"""White-box tests for line_length_grade - US06, Gunjan (gsk17).

Technique: branch coverage.
Function under test: core.line_metrics.line_length_grade(length, limit).

    b1  length < 0                  -> ValueError
    b2  limit < 1                   -> ValueError
    b3  length <= limit             -> OK
    b4  length <= limit + limit//2  -> LONG
    b5  length < 2 * limit          -> VERY_LONG
    (implicit else)                 -> EXTREME

Six leaves, six tests:

    test              b1     b2     b3     b4     b5
    negative_length   TRUE   -      -      -      -
    zero_limit        FALSE  TRUE   -      -      -
    within_the_limit  FALSE  FALSE  TRUE   -      -
    long              FALSE  FALSE  FALSE  TRUE   -
    very_long         FALSE  FALSE  FALSE  FALSE  TRUE
    extreme           FALSE  FALSE  FALSE  FALSE  FALSE

**No callee, and therefore no infeasible leaf.** This is the second function in
the project with that property, after US18 `complexity_rating`, and for the
same reason: every dead branch found so far came from a rule inlining
`classify_severity` and restating a guard its caller had already made. A
function that calls nothing has nothing to restate.

### b4 and b5 are not reachable at every limit

`b4` needs an integer with `limit < length <= limit + limit // 2`, so
`limit // 2 >= 1` and the band is empty at `limit = 1`. `b5` needs
`limit + limit // 2 < length < 2 * limit`, so `limit - limit // 2 >= 2` and the
band is empty for `limit` in {1, 2}.

| limit | reachable grades | reachable leaves |
|---|---|---|
| 1 | OK, EXTREME | 4 |
| 2 | OK, LONG, EXTREME | 5 |
| 3+ | all four | 6 |

**That is the same table US21, US23 and US24 produced**, because it is a
property of the boundaries rather than of any function that uses them. Fourth
appearance, first time outside `core/rules.py`.

`Thresholds.validate` keeps `line_length_limit` at 2 or more, so the first row
is unreachable through a configuration the menu will accept. The second is
reachable and is tested.

### The duplication, checked rather than assumed

Every leaf above corresponds to a leaf of `classify_severity` under the same
path condition. The last three tests walk both functions over the same inputs
and assert the correspondence, which is the only thing standing between a
deliberate duplication and a silent divergence.
"""

import pytest

from core.line_metrics import (
    LENGTH_EXTREME,
    LENGTH_GRADE_OK,
    LENGTH_LONG,
    LENGTH_VERY_LONG,
    line_length_grade,
)
from core.severity import CRITICAL, INFO, MAJOR, MINOR, classify_severity

LIMIT = 100


def test_b1_true_a_negative_length():
    with pytest.raises(ValueError) as caught:
        line_length_grade(-1, LIMIT)
    assert "length" in str(caught.value)


def test_b2_true_a_limit_below_one():
    with pytest.raises(ValueError) as caught:
        line_length_grade(120, 0)
    assert "limit" in str(caught.value)


def test_b3_true_within_the_limit():
    assert line_length_grade(100, LIMIT) == LENGTH_GRADE_OK


def test_b4_true_long():
    assert line_length_grade(101, LIMIT) == LENGTH_LONG


def test_b5_true_very_long():
    assert line_length_grade(180, LIMIT) == LENGTH_VERY_LONG


def test_all_decisions_false_extreme():
    assert line_length_grade(200, LIMIT) == LENGTH_EXTREME


def test_b1_takes_precedence_over_b2():
    with pytest.raises(ValueError) as caught:
        line_length_grade(-5, -5)
    assert "length" in str(caught.value)
    assert "limit" not in str(caught.value)


# --------------------------------------------------------------------------
# Every boundary.
# --------------------------------------------------------------------------


def test_the_boundary_of_b3():
    assert line_length_grade(100, LIMIT) == LENGTH_GRADE_OK
    assert line_length_grade(101, LIMIT) == LENGTH_LONG


def test_the_boundary_of_b4():
    assert line_length_grade(150, LIMIT) == LENGTH_LONG
    assert line_length_grade(151, LIMIT) == LENGTH_VERY_LONG


def test_the_boundary_of_b5():
    assert line_length_grade(199, LIMIT) == LENGTH_VERY_LONG
    assert line_length_grade(200, LIMIT) == LENGTH_EXTREME


def test_the_boundary_of_b2():
    assert line_length_grade(5, 1) == LENGTH_EXTREME
    with pytest.raises(ValueError):
        line_length_grade(5, 0)


# --------------------------------------------------------------------------
# Which leaves a given limit can reach.
# --------------------------------------------------------------------------


def test_at_a_limit_of_one_only_two_leaves_are_reachable():
    reached = {line_length_grade(length, 1) for length in range(0, 40)}
    assert reached == {LENGTH_GRADE_OK, LENGTH_EXTREME}


def test_at_a_limit_of_two_three_leaves_are_reachable():
    reached = {line_length_grade(length, 2) for length in range(0, 40)}
    assert reached == {LENGTH_GRADE_OK, LENGTH_LONG, LENGTH_EXTREME}


def test_at_a_limit_of_three_every_leaf_is_reachable():
    reached = {line_length_grade(length, 3) for length in range(0, 40)}
    assert reached == {LENGTH_GRADE_OK, LENGTH_LONG, LENGTH_VERY_LONG,
                       LENGTH_EXTREME}


def test_the_default_limit_reaches_every_leaf():
    reached = {line_length_grade(length, LIMIT) for length in range(0, 400)}
    assert len(reached) == 4


def test_the_smallest_limit_the_validator_accepts_is_two():
    from model.thresholds import Thresholds

    assert Thresholds.validate("line_length_limit", 1) is False
    assert Thresholds.validate("line_length_limit", 2) is True


# --------------------------------------------------------------------------
# The correspondence with classify_severity, leaf for leaf.
# --------------------------------------------------------------------------

CORRESPONDENCE = {INFO: LENGTH_GRADE_OK, MINOR: LENGTH_LONG,
                  MAJOR: LENGTH_VERY_LONG, CRITICAL: LENGTH_EXTREME}


def test_each_leaf_matches_the_severity_leaf_under_the_same_condition():
    for limit in (1, 2, 3, 7, 100):
        for length in range(0, 4 * limit + 4):
            assert line_length_grade(length, limit) == \
                CORRESPONDENCE[classify_severity(length, limit)]


def test_both_functions_reject_the_same_inputs():
    for length, limit in ((-1, 10), (-1, 0), (10, 0), (10, -1)):
        with pytest.raises(ValueError):
            line_length_grade(length, limit)
        with pytest.raises(ValueError):
            classify_severity(length, limit)


def test_the_two_functions_share_no_code():
    # the duplication is deliberate: line_metrics imports nothing from severity
    import core.line_metrics as metrics

    source = open(metrics.__file__, encoding="utf-8").read()
    assert "from core.severity" not in source
    assert "import core.severity" not in source
    # the docstring names the other function; the module does not call it
