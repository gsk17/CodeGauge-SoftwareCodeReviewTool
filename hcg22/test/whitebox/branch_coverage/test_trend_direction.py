"""White-box tests for trend_direction - US32, Harshita (hcg22).

Technique: branch coverage, with MC/DC on the one compound condition.
Function under test: core.history.trend_direction(scores).

    b1  score < 0 or score > 100   -> ValueError       (compound)
    b2  not scores                 -> NO_DATA
    b3  len(scores) == 1           -> SINGLE
    b4  last > first               -> RISING
    b5  last < first               -> FALLING
    b6  abs(score - first) > LARGE_CHANGE  -> VOLATILE (inside a loop)
    (implicit else)                -> FLAT

Seven leaves. **No callee**, so no infeasible leaf - the fourth function in the
project of which that is true.

    test              b1     b2     b3     b4     b5     b6
    out_of_range      TRUE   -      -      -      -      -
    empty             FALSE  TRUE   -      -      -      -
    single            FALSE  FALSE  TRUE   -      -      -
    rising            FALSE  FALSE  FALSE  TRUE   -      -
    falling           FALSE  FALSE  FALSE  FALSE  TRUE   -
    volatile          FALSE  FALSE  FALSE  FALSE  FALSE  TRUE
    flat              FALSE  FALSE  FALSE  FALSE  FALSE  FALSE

### MC/DC on b1

`score < 0 or score > 100` is a decision with two conditions, and branch
coverage is satisfied by two tests that never show the two conditions are
independent. **MC/DC needs three**, one per row below:

| Case | score | `score < 0` | `score > 100` | decision | shows |
|---|---|---|---|---|---|
| A | 50 | F | F | F | the baseline |
| B | -1 | **T** | F | **T** | the first condition alone decides |
| C | 101 | F | **T** | **T** | the second condition alone decides |

B against A isolates the first condition; C against A isolates the second. A
test suite with only B and C would cover both branches of the decision and
**prove nothing about either condition**, which is the whole reason the brief
asks for MC/DC rather than branch coverage.

This is the project's third compound condition, after `rule_comment_ratio`'s
identical range check and `scan_file`'s `body and classify_line(...)`.

### b6 is unreachable for a two-element history

The loop runs over `scores[1:-1]`, which is empty when `len(scores) == 2`. So a
two-element history with equal ends is **always FLAT** and can never be
VOLATILE, whatever the two scores are.

That is not a defect - two reviews with the same score have nothing in between
to be volatile about - but it is a reachability fact that no example in the
black-box suite states, and it means **VOLATILE needs at least three reviews**.

### Validation runs over the whole list before any answer

The range check is a loop over every score, completed before `b2` is even
reached. So a thousand-review history with one bad score raises rather than
answering, and an empty list is validated trivially before being reported as
NO_DATA.

The alternative - validate only the scores actually read, which is the first,
the last and the middle - would be faster and would let a corrupt history
produce an answer. **Checking everything is the right call for a function whose
input comes from a file `load_history` may have partially recovered**, and the
cost is one pass.
"""

import pytest

from core.history import (
    FALLING,
    FLAT,
    LARGE_CHANGE,
    NO_DATA,
    RISING,
    SINGLE,
    VOLATILE,
    trend_direction,
)


def test_b1_true_a_score_out_of_range():
    with pytest.raises(ValueError) as caught:
        trend_direction([50, 101, 50])
    assert "score" in str(caught.value)


def test_b2_true_an_empty_history():
    assert trend_direction([]) == NO_DATA


def test_b3_true_a_single_review():
    assert trend_direction([62]) == SINGLE


def test_b4_true_rising():
    assert trend_direction([62, 70, 81]) == RISING


def test_b5_true_falling():
    assert trend_direction([81, 70, 62]) == FALLING


def test_b6_true_volatile():
    assert trend_direction([62, 90, 62]) == VOLATILE


def test_all_decisions_false_flat():
    assert trend_direction([62, 62, 62]) == FLAT


# --------------------------------------------------------------------------
# MC/DC on the compound range check.
# --------------------------------------------------------------------------


def test_mcdc_case_a_neither_condition_holds():
    assert trend_direction([50, 50]) == FLAT      # the decision is false


def test_mcdc_case_b_the_lower_bound_alone_decides():
    with pytest.raises(ValueError):
        trend_direction([50, -1])                 # only `score < 0` is true


def test_mcdc_case_c_the_upper_bound_alone_decides():
    with pytest.raises(ValueError):
        trend_direction([50, 101])                # only `score > 100` is true


def test_the_two_conditions_are_independent():
    # each boundary moves the decision on its own, with the other unchanged
    assert trend_direction([0, 0]) == FLAT
    assert trend_direction([100, 100]) == FLAT
    with pytest.raises(ValueError):
        trend_direction([-1, 0])
    with pytest.raises(ValueError):
        trend_direction([100, 101])


# --------------------------------------------------------------------------
# b6 and the loop it lives in.
# --------------------------------------------------------------------------


def test_b6_is_unreachable_for_a_two_element_history():
    for first in (0, 50, 100):
        assert trend_direction([first, first]) == FLAT


def test_volatile_needs_at_least_three_reviews():
    assert trend_direction([50, 50]) == FLAT
    assert trend_direction([50, 90, 50]) == VOLATILE


def test_the_loop_runs_over_the_middle_only():
    # the ends are never tested against themselves, so a large gap between
    # the ends and nothing else is RISING or FALLING, never VOLATILE
    assert trend_direction([0, 100]) == RISING
    assert trend_direction([100, 0]) == FALLING


def test_the_loop_stops_at_the_first_large_swing():
    # two swings or one, the answer is the same
    assert trend_direction([50, 90, 50]) == VOLATILE
    assert trend_direction([50, 90, 10, 50]) == VOLATILE


def test_two_iterations_of_the_loop():
    # k = 2: the second element is only reached when the first is within range
    assert trend_direction([50, 55, 56, 50]) == FLAT
    assert trend_direction([50, 55, 90, 50]) == VOLATILE


def test_the_boundary_of_b6():
    assert LARGE_CHANGE == 10
    assert trend_direction([50, 60, 50]) == FLAT        # exactly 10
    assert trend_direction([50, 61, 50]) == VOLATILE    # 11
    assert trend_direction([50, 40, 50]) == FLAT        # exactly 10 below
    assert trend_direction([50, 39, 50]) == VOLATILE    # 11 below


# --------------------------------------------------------------------------
# Validation precedes every answer.
# --------------------------------------------------------------------------


def test_a_bad_score_is_caught_even_where_the_ends_would_answer():
    # the ends alone say RISING; the middle is invalid and the call raises
    with pytest.raises(ValueError):
        trend_direction([10, 500, 90])


def test_a_bad_score_is_caught_at_any_position():
    for position in range(0, 4):
        scores = [50, 50, 50, 50]
        scores[position] = 101
        with pytest.raises(ValueError):
            trend_direction(scores)


def test_an_empty_history_is_validated_trivially():
    assert trend_direction([]) == NO_DATA
