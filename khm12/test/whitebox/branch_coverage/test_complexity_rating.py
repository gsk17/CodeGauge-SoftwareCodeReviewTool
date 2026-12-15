"""White-box tests for complexity_rating - US18, Kasam (khm12).

Technique: branch coverage.
Function under test: core.complexity.complexity_rating(cc, max_depth,
param_count, complexity_limit, nesting_limit, param_limit).

**The first graded function in the project that calls nothing.** Every white-box
suite since US19 has been inter-procedural by inlining, because every rule
delegates its severity to `classify_severity`. This one delegates nothing: it
compares six integers and counts. So there is no callee to inline, and
therefore - for the first time in eleven stories - **no infeasible leaf**.

    b1   cc < 0                    -> ValueError
    b2   max_depth < 0             -> ValueError
    b3   param_count < 0           -> ValueError
    b4   complexity_limit < 1      -> ValueError
    b5   nesting_limit < 1         -> ValueError
    b6   param_limit < 1           -> ValueError
    b7   cc > complexity_limit     -> over = over + 1
    b8   max_depth > nesting_limit -> over = over + 1
    b9   param_count > param_limit -> over = over + 1
    b10  over == 0                 -> OK
    b11  over == 1                 -> COMPLEX
    (implicit else)                -> SEVERE

**b7, b8 and b9 are not alternatives.** Every one of them is evaluated on every
path that reaches them, so the eight combinations of their outcomes are all
feasible and all reachable - which is what makes the three measurements
interchangeable. Branch coverage needs only that each goes both ways; the eight
combinations are enumerated anyway, because the collapse from eight
combinations to three verdicts is the behaviour of the function.

    test              b7     b8     b9     verdict
    nothing_over      FALSE  FALSE  FALSE  OK
    complexity_only   TRUE   FALSE  FALSE  COMPLEX
    nesting_only      FALSE  TRUE   FALSE  COMPLEX
    params_only       FALSE  FALSE  TRUE   COMPLEX
    complexity_nest   TRUE   TRUE   FALSE  SEVERE
    complexity_param  TRUE   FALSE  TRUE   SEVERE
    nest_param        FALSE  TRUE   TRUE   SEVERE
    all_three         TRUE   TRUE   TRUE   SEVERE

### The two loops are not unrolled, because they do not need to be

The validations run over two literal tuples of three pairs each, so **the trip
count is a compile-time constant of 3** - there is no input that changes it. The
project has bounded loops at `k = 2` in five previous stories, each time
because the number of iterations depended on the input. Here the bound is not
an approximation: three iterations is the loop, exactly.

That makes b1 to b6 six distinct branches of one unrolled program rather than
one branch taken six times, and the six tests below cover them as such.
"""

import pytest

from core.complexity import (
    COMPLEXITY_COMPLEX,
    COMPLEXITY_OK,
    COMPLEXITY_SEVERE,
    complexity_rating,
)

CC, NEST, PARAM = 10, 3, 4


def test_b1_true_a_negative_cc():
    with pytest.raises(ValueError) as caught:
        complexity_rating(-1, 2, 3, CC, NEST, PARAM)
    assert "cc" in str(caught.value)


def test_b2_true_a_negative_max_depth():
    with pytest.raises(ValueError) as caught:
        complexity_rating(5, -1, 3, CC, NEST, PARAM)
    assert "max_depth" in str(caught.value)


def test_b3_true_a_negative_param_count():
    with pytest.raises(ValueError) as caught:
        complexity_rating(5, 2, -1, CC, NEST, PARAM)
    assert "param_count" in str(caught.value)


def test_b4_true_a_complexity_limit_below_one():
    with pytest.raises(ValueError) as caught:
        complexity_rating(5, 2, 3, 0, NEST, PARAM)
    assert "complexity_limit" in str(caught.value)


def test_b5_true_a_nesting_limit_below_one():
    with pytest.raises(ValueError) as caught:
        complexity_rating(5, 2, 3, CC, 0, PARAM)
    assert "nesting_limit" in str(caught.value)


def test_b6_true_a_param_limit_below_one():
    with pytest.raises(ValueError) as caught:
        complexity_rating(5, 2, 3, CC, NEST, 0)
    assert "param_limit" in str(caught.value)


def test_b10_true_nothing_over():
    assert complexity_rating(5, 2, 3, CC, NEST, PARAM) == COMPLEXITY_OK


def test_b7_true_complexity_only():
    assert complexity_rating(11, 2, 3, CC, NEST, PARAM) == COMPLEXITY_COMPLEX


def test_b8_true_nesting_only():
    assert complexity_rating(5, 4, 3, CC, NEST, PARAM) == COMPLEXITY_COMPLEX


def test_b9_true_params_only():
    assert complexity_rating(5, 2, 5, CC, NEST, PARAM) == COMPLEXITY_COMPLEX


def test_b7_and_b8_true():
    assert complexity_rating(11, 4, 3, CC, NEST, PARAM) == COMPLEXITY_SEVERE


def test_b7_and_b9_true():
    assert complexity_rating(11, 2, 5, CC, NEST, PARAM) == COMPLEXITY_SEVERE


def test_b8_and_b9_true():
    assert complexity_rating(5, 4, 5, CC, NEST, PARAM) == COMPLEXITY_SEVERE


def test_all_three_true_and_b11_false():
    assert complexity_rating(11, 4, 5, CC, NEST, PARAM) == COMPLEXITY_SEVERE


# --------------------------------------------------------------------------
# The validations are ordered, and the order is observable.
# --------------------------------------------------------------------------


def test_the_measurements_are_validated_before_the_limits():
    # b1 to b3 run before b4 to b6, so a call wrong in both ways names the
    # measurement. Observable only because the error message carries the name.
    with pytest.raises(ValueError) as caught:
        complexity_rating(-1, 2, 3, 0, NEST, PARAM)
    assert "cc" in str(caught.value)
    assert "complexity_limit" not in str(caught.value)


def test_the_measurements_are_validated_in_signature_order():
    with pytest.raises(ValueError) as caught:
        complexity_rating(-1, -1, -1, CC, NEST, PARAM)
    assert "cc" in str(caught.value)
    assert "max_depth" not in str(caught.value)


def test_the_limits_are_validated_in_signature_order():
    with pytest.raises(ValueError) as caught:
        complexity_rating(5, 2, 3, 0, 0, 0)
    assert "complexity_limit" in str(caught.value)
    assert "nesting_limit" not in str(caught.value)


# --------------------------------------------------------------------------
# Every boundary, and the claim that no leaf is unreachable.
# --------------------------------------------------------------------------


def test_the_boundary_of_b7():
    assert complexity_rating(10, 2, 3, CC, NEST, PARAM) == COMPLEXITY_OK
    assert complexity_rating(11, 2, 3, CC, NEST, PARAM) == COMPLEXITY_COMPLEX


def test_the_boundary_of_b8():
    assert complexity_rating(5, 3, 3, CC, NEST, PARAM) == COMPLEXITY_OK
    assert complexity_rating(5, 4, 3, CC, NEST, PARAM) == COMPLEXITY_COMPLEX


def test_the_boundary_of_b9():
    assert complexity_rating(5, 2, 4, CC, NEST, PARAM) == COMPLEXITY_OK
    assert complexity_rating(5, 2, 5, CC, NEST, PARAM) == COMPLEXITY_COMPLEX


def test_every_leaf_is_reachable_at_every_valid_limit():
    # the claim this suite opens with: there is no callee, so no leaf is
    # excluded by a caller's guard. Checked at the smallest valid limits,
    # where the severity bands in classify_severity would be empty.
    for limit in (1, 2, 3, 10):
        assert complexity_rating(limit, limit, limit,
                                 limit, limit, limit) == COMPLEXITY_OK
        assert complexity_rating(limit + 1, limit, limit,
                                 limit, limit, limit) == COMPLEXITY_COMPLEX
        assert complexity_rating(limit + 1, limit + 1, limit,
                                 limit, limit, limit) == COMPLEXITY_SEVERE
        assert complexity_rating(limit + 1, limit + 1, limit + 1,
                                 limit, limit, limit) == COMPLEXITY_SEVERE


def test_over_two_and_over_three_reach_the_same_leaf():
    # where the magnitude information is lost: b11 is false for both, and the
    # implicit else cannot tell them apart
    two = complexity_rating(11, 4, 3, CC, NEST, PARAM)
    three = complexity_rating(11, 4, 5, CC, NEST, PARAM)
    assert two == three == COMPLEXITY_SEVERE
