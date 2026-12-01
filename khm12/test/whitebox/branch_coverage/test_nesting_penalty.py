"""White-box tests for nesting_penalty - US13, Kasam (khm12).

Technique: branch coverage.
Function under test: core.complexity.nesting_penalty(depth, limit).

Four decisions:

    b1  depth < 0                       -> ValueError
    b2  limit < 1                       -> ValueError
    b3  depth <= limit                  -> 0
    b4  charged > NESTING_PENALTY_CAP   -> 25
    (implicit else)                     -> charged

Five leaves, so five tests give full branch coverage:

    test                        b1     b2     b3     b4
    negative_depth              TRUE   -      -      -
    zero_limit                  FALSE  TRUE   -      -
    within_the_limit            FALSE  FALSE  TRUE   -
    cap_binds                   FALSE  FALSE  FALSE  TRUE
    charged_uncapped            FALSE  FALSE  FALSE  FALSE

A dash means the decision is not reached on that path.

**b4 is the decision that cannot be covered by choosing inputs from expected
values.** `nesting_penalty(8, 3)` and `nesting_penalty(9, 3)` both return 25,
and they take different branches: at five levels over the arithmetic produces
25 and b4 is FALSE, while at six levels over it produces 30 and b4 is TRUE.

So a test written as "assert the cap gives 25" covers whichever leaf its input
happens to reach, and a suite of such tests can return 25 everywhere while
leaving b4 FALSE throughout. **Inputs for this function have to be chosen from
the path conditions, not from the results.** The black-box suite records that
it cannot distinguish the two cases
(`test_r5_and_r6_are_indistinguishable_from_the_result`); this file is where
the distinction is made, and it is made by picking `limit + 7` for the TRUE
branch and `limit + 5` for the FALSE one.

**b4 uses `>` and not `>=`, and both give identical results for every input.**
See `symbolic_execution/test_nesting_penalty.py` finding 3 - the operators
differ only in which leaf claims `depth - limit == 5`, so the choice is
invisible to any test of the return value and visible only in the branch
counts this file produces.
"""

import pytest

from core.complexity import (
    NESTING_PENALTY_CAP,
    NESTING_PENALTY_PER_LEVEL,
    nesting_penalty,
)


def test_b1_true_negative_depth():
    # b1 TRUE - returns before b2 is evaluated, so the equally invalid limit
    # is never looked at and never named in the message
    with pytest.raises(ValueError) as caught:
        nesting_penalty(-1, 0)
    assert "depth" in str(caught.value)


def test_b2_true_a_limit_below_one():
    # b1 FALSE, b2 TRUE
    with pytest.raises(ValueError) as caught:
        nesting_penalty(5, 0)
    assert "limit" in str(caught.value)


def test_b3_true_within_the_limit():
    # b1 FALSE, b2 FALSE, b3 TRUE - the limit is inclusive, so sitting
    # exactly on it is free
    assert nesting_penalty(3, 3) == 0


def test_b4_true_the_cap_binds():
    # every decision FALSE until b4, which is TRUE. Six levels over charges
    # 30, which the cap reduces. Chosen as limit + 7 so the arithmetic is
    # strictly above the cap and b4 cannot be satisfied by coincidence.
    assert nesting_penalty(10, 3) == NESTING_PENALTY_CAP
    assert (10 - 3) * NESTING_PENALTY_PER_LEVEL == 35      # before the cap


def test_b4_false_charged_without_the_cap():
    # every decision FALSE - the implicit else. Five levels over produces 25
    # from the arithmetic, which equals the cap and is not produced by it.
    assert nesting_penalty(8, 3) == 25
    assert (8 - 3) * NESTING_PENALTY_PER_LEVEL == 25       # exactly the cap


def test_b4_true_and_b4_false_return_the_same_number():
    # The reason this function needs branch coverage rather than result
    # coverage. Two leaves, one value.
    assert nesting_penalty(8, 3) == nesting_penalty(10, 3)


def test_b1_takes_precedence_over_b2():
    # Both arguments invalid; the caller learns about one fault only
    with pytest.raises(ValueError) as caught:
        nesting_penalty(-5, -5)
    assert "limit" not in str(caught.value)


def test_the_boundary_of_b3():
    # on the limit is free, one past it is the first charged level
    assert nesting_penalty(3, 3) == 0
    assert nesting_penalty(4, 3) == NESTING_PENALTY_PER_LEVEL


def test_the_boundary_of_b4():
    # b4 FALSE at five levels over, TRUE at six - the only pair of adjacent
    # inputs that straddles this decision
    assert nesting_penalty(8, 3) == 25        # 25 from the arithmetic
    assert nesting_penalty(9, 3) == 25        # 30, capped
    assert (8 - 3) * NESTING_PENALTY_PER_LEVEL == NESTING_PENALTY_CAP
    assert (9 - 3) * NESTING_PENALTY_PER_LEVEL > NESTING_PENALTY_CAP


def test_the_constants_are_what_the_specification_says():
    assert NESTING_PENALTY_PER_LEVEL == 5
    assert NESTING_PENALTY_CAP == 25
