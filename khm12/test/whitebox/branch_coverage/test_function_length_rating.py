"""White-box tests for function_length_rating - US15, Kasam (khm12).

Technique: branch coverage.
Function under test: core.complexity.function_length_rating(loc, limit).

Five decisions, each returning or raising immediately when true:

    b1  loc < 0            -> ValueError
    b2  limit < 1          -> ValueError
    b3  loc == 0           -> SHORT
    b4  loc <= limit       -> OK
    b5  loc <= 2 * limit   -> LONG
    (implicit else)        -> VERY_LONG

Six leaves, so six tests give full branch coverage:

    test                b1     b2     b3     b4     b5
    negative_loc        TRUE   -      -      -      -
    zero_limit          FALSE  TRUE   -      -      -
    empty_body          FALSE  FALSE  TRUE   -      -
    within_the_limit    FALSE  FALSE  FALSE  TRUE   -
    over_the_limit      FALSE  FALSE  FALSE  FALSE  TRUE
    far_over            FALSE  FALSE  FALSE  FALSE  FALSE

A dash means the decision is not reached on that path.

**b3 is satisfied by exactly one input**, and that is what makes it the hardest
branch in the function to cover by accident. Every other leaf holds `limit`
values or infinitely many; this one holds `loc == 0`. A suite built from
"short, medium, long" cases never reaches it, because 1 is short and 0 is not a
length anyone thinks to write down.

**b3 must come before b4, and the order is load-bearing.** `0 <= limit` is true
for every valid limit, so if b4 were evaluated first every empty body would be
rated OK and **SHORT would be unreachable** - a band in the public constants
that no input could produce. The test at the bottom pins the order by checking
that 0 and 1 land in different bands at every limit.
"""

import pytest

from core.complexity import (
    LENGTH_LONG,
    LENGTH_OK,
    LENGTH_SHORT,
    LENGTH_VERY_LONG,
    function_length_rating,
)


def test_b1_true_a_negative_length():
    # b1 TRUE - returns before b2, so an equally invalid limit is never seen
    with pytest.raises(ValueError) as caught:
        function_length_rating(-1, 0)
    assert "loc" in str(caught.value)


def test_b2_true_a_limit_below_one():
    # b1 FALSE, b2 TRUE
    with pytest.raises(ValueError) as caught:
        function_length_rating(10, 0)
    assert "limit" in str(caught.value)


def test_b3_true_an_empty_body():
    # the only input that reaches this leaf
    assert function_length_rating(0, 50) == LENGTH_SHORT


def test_b4_true_within_the_limit():
    assert function_length_rating(50, 50) == LENGTH_OK


def test_b5_true_over_the_limit():
    assert function_length_rating(100, 50) == LENGTH_LONG


def test_all_decisions_false_far_over():
    assert function_length_rating(101, 50) == LENGTH_VERY_LONG


def test_b1_takes_precedence_over_b2():
    with pytest.raises(ValueError) as caught:
        function_length_rating(-5, -5)
    assert "limit" not in str(caught.value)


def test_b3_takes_precedence_over_b4():
    # the order that keeps SHORT reachable. If b4 ran first, 0 <= limit would
    # be true for every valid limit and SHORT would be dead.
    for limit in range(1, 30):
        assert function_length_rating(0, limit) == LENGTH_SHORT
        assert function_length_rating(1, limit) != LENGTH_SHORT


def test_b3_is_never_true_for_any_positive_length():
    for limit in range(1, 20):
        for loc in range(1, 3 * limit + 3):
            assert function_length_rating(loc, limit) != LENGTH_SHORT


def test_the_boundary_of_b4():
    assert function_length_rating(50, 50) == LENGTH_OK
    assert function_length_rating(51, 50) == LENGTH_LONG


def test_the_boundary_of_b5():
    assert function_length_rating(100, 50) == LENGTH_LONG
    assert function_length_rating(101, 50) == LENGTH_VERY_LONG


def test_the_boundary_of_b2():
    assert function_length_rating(10, 1) == LENGTH_VERY_LONG
    with pytest.raises(ValueError):
        function_length_rating(10, 0)


def test_every_leaf_is_reachable_at_the_smallest_valid_limit():
    # limit 1 is where classify_severity's bands collapse; here all four
    # survive, because both boundaries are exact multiples
    assert function_length_rating(0, 1) == LENGTH_SHORT
    assert function_length_rating(1, 1) == LENGTH_OK
    assert function_length_rating(2, 1) == LENGTH_LONG
    assert function_length_rating(3, 1) == LENGTH_VERY_LONG
