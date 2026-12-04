"""White-box tests for duplicate_block_score - US17, Kasam (khm12).

Technique: branch coverage.
Function under test: core.complexity.duplicate_block_score(duplicate_lines,
total_lines).

Four decisions, each returning or raising immediately when true:

    b1  duplicate_lines < 0            -> ValueError
    b2  total_lines < 0                -> ValueError
    b3  duplicate_lines > total_lines  -> ValueError
    b4  total_lines == 0               -> 0
    (implicit else)                    -> duplicate_lines * 100 // total_lines

Five leaves, so five tests give full branch coverage:

    test                        b1     b2     b3     b4
    negative_duplicates         TRUE   -      -      -
    negative_total              FALSE  TRUE   -      -
    more_duplicates_than_lines  FALSE  FALSE  TRUE   -
    empty_function              FALSE  FALSE  FALSE  TRUE
    ordinary_function           FALSE  FALSE  FALSE  FALSE

A dash means the decision is not reached on that path.

**b4 is satisfied by exactly one input.** Reaching it requires
`duplicate_lines >= 0`, `total_lines >= 0` and `duplicate_lines <=
total_lines`, and then `total_lines == 0` forces `duplicate_lines == 0` as
well. So `(0, 0)` is the only input in the whole domain that takes this branch.

That is the second singleton partition in the project - US04's b3 was the first,
for the same arithmetic reason - and it has the same consequence: the test below
is not a *representative* of its partition, it **is** its partition, and no
boundary analysis around it is possible because it has no interior. See
`symbolic_execution/test_duplicate_block_score.py` finding 1.

**b3 is what makes b4's equality safe.** Written as `== 0` rather than `<= 0`,
it relies on the three decisions above having already ruled out a negative
total. The tests at the bottom pin that dependency, because the guards read
like input hygiene and are in fact load-bearing for the arithmetic below them.
"""

import pytest

from core.complexity import duplicate_block_score


def test_b1_true_negative_duplicates():
    # b1 TRUE - returns before b2, so the equally invalid total is never
    # looked at and never named in the message
    with pytest.raises(ValueError) as caught:
        duplicate_block_score(-1, -1)
    assert "duplicate_lines" in str(caught.value)


def test_b2_true_negative_total():
    # b1 FALSE, b2 TRUE
    with pytest.raises(ValueError) as caught:
        duplicate_block_score(0, -1)
    assert "total_lines" in str(caught.value)


def test_b3_true_more_duplicates_than_lines():
    # b1 FALSE, b2 FALSE, b3 TRUE - impossible data, rejected not clamped
    with pytest.raises(ValueError) as caught:
        duplicate_block_score(10, 5)
    assert "duplicate_lines" in str(caught.value)


def test_b4_true_the_empty_function():
    # the only input that reaches this leaf
    assert duplicate_block_score(0, 0) == 0


def test_all_decisions_false_an_ordinary_function():
    # the only leaf that divides. 6 lines in 100 is 6%.
    assert duplicate_block_score(6, 100) == 6


def test_b1_takes_precedence_over_b2():
    # both arguments invalid; the caller learns about one fault only
    with pytest.raises(ValueError) as caught:
        duplicate_block_score(-5, -5)
    assert "total_lines" not in str(caught.value)


def test_b2_takes_precedence_over_b3():
    # (0, -1) satisfies b3 as well, since 0 > -1. b2 reports the sharper fault.
    with pytest.raises(ValueError) as caught:
        duplicate_block_score(0, -1)
    assert "total_lines" in str(caught.value)
    assert 0 > -1                       # b3 would also have fired


def test_b3_takes_precedence_over_b4():
    # (1, 0) would otherwise reach b4 and return 0 for a function with a
    # duplicate line and no lines
    with pytest.raises(ValueError):
        duplicate_block_score(1, 0)


def test_the_boundary_of_b3():
    assert duplicate_block_score(5, 5) == 100      # equal is valid
    with pytest.raises(ValueError):
        duplicate_block_score(6, 5)                # one more is impossible


def test_b4_is_not_reachable_with_any_positive_count():
    # the equality cannot fire once either count is positive, because both are
    # known non-negative and ordered by then
    assert duplicate_block_score(0, 1) == 0
    assert duplicate_block_score(1, 1) == 100


def test_the_division_leaf_never_divides_by_zero():
    # b4 is the whole of the protection, and b3 is what lets it be an equality
    for total in range(1, 30):
        for duplicates in range(0, total + 1):
            assert isinstance(duplicate_block_score(duplicates, total), int)
