"""White-box tests for maintainability_index - US16, Kasam (khm12).

Technique: branch coverage.
Function under test: core.complexity.maintainability_index(cc, loc,
comment_ratio_percent).

    b1  cc < 0                      -> ValueError
    b2  loc < 0                     -> ValueError
    b3  comment_ratio_percent < 0   -> ValueError
    b4  comment_ratio_percent > 100 -> ValueError
    b5  index > 100                 -> clamp high
    b6  index < 0                   -> clamp low
    (implicit else)                 -> the computed index

Seven leaves, seven tests. **No callee, so no infeasible leaf** - the third
function in the project with that property, after US18 and US06, and the same
cause each time: every dead branch found so far came from inlining a callee
that restates a guard the caller already made.

    test              b1     b2     b3     b4     b5     b6
    negative_cc       TRUE   -      -      -      -      -
    negative_loc      FALSE  TRUE   -      -      -      -
    negative_ratio    FALSE  FALSE  TRUE   -      -      -
    ratio_over_100    FALSE  FALSE  FALSE  TRUE   -      -
    clamped_high      FALSE  FALSE  FALSE  FALSE  TRUE   -
    clamped_low       FALSE  FALSE  FALSE  FALSE  FALSE  TRUE
    computed          FALSE  FALSE  FALSE  FALSE  FALSE  FALSE

### The validation loop has a constant trip count

`b1` to `b3` are one `if` inside a loop over a literal tuple of three pairs, so
the trip count is 3 for every input and the loop unrolls exactly. That makes
them three distinct branches of one unrolled program rather than one branch
taken three times, and no bound has to be chosen.

Second function in this module with that property, after US18. The project's
`k = 2` convention has now been met nine times and genuinely not applied twice,
both in `core/complexity.py` - which is what a convention being thought about
looks like.

### b5 and b6 are strict, so the exact boundaries fall through

`index > 100` and `index < 0`, not `>=` and `<=`. An input computing exactly
100 or exactly 0 takes **neither** clamp and reaches the final return. Those
two inputs are the ones that distinguish this implementation from one that
assigns rather than compares, and both are tested.

### b4 cannot be merged into b3

A ratio of 150 is not negative, so `b3` passes it and `b4` catches it. They are
tested separately because they fail for different reasons and name the same
argument in different messages, and because a reader checking that a
percentage is validated at both ends needs to see both.
"""

import pytest

from core.complexity import (
    MAX_MAINTAINABILITY,
    MAX_RATIO_PERCENT,
    MIN_MAINTAINABILITY,
    maintainability_index,
)


def test_b1_true_a_negative_complexity():
    with pytest.raises(ValueError) as caught:
        maintainability_index(-1, 10, 10)
    assert "cc" in str(caught.value)


def test_b2_true_a_negative_length():
    with pytest.raises(ValueError) as caught:
        maintainability_index(5, -1, 10)
    assert "loc" in str(caught.value)


def test_b3_true_a_negative_ratio():
    with pytest.raises(ValueError) as caught:
        maintainability_index(5, 10, -1)
    assert "comment_ratio_percent" in str(caught.value)


def test_b4_true_a_ratio_above_one_hundred():
    with pytest.raises(ValueError) as caught:
        maintainability_index(5, 10, 101)
    assert "comment_ratio_percent" in str(caught.value)
    assert "at most" in str(caught.value)


def test_b5_true_clamped_high():
    assert maintainability_index(1, 5, 20) == MAX_MAINTAINABILITY   # raw 107


def test_b6_true_clamped_low():
    assert maintainability_index(60, 200, 0) == MIN_MAINTAINABILITY  # raw -60


def test_all_decisions_false_a_computed_index():
    assert maintainability_index(5, 50, 20) == 90


# --------------------------------------------------------------------------
# The order of the four validations, which is observable.
# --------------------------------------------------------------------------


def test_the_measurements_are_validated_in_signature_order():
    with pytest.raises(ValueError) as caught:
        maintainability_index(-1, -1, -1)
    assert "cc" in str(caught.value)
    assert "loc" not in str(caught.value)


def test_a_negative_ratio_is_caught_before_the_ceiling_is_tested():
    with pytest.raises(ValueError) as caught:
        maintainability_index(0, 0, -5)
    assert "negative" in str(caught.value)
    assert "at most" not in str(caught.value)


def test_the_ceiling_is_tested_after_all_three_measurements():
    with pytest.raises(ValueError) as caught:
        maintainability_index(-1, 0, 500)
    assert "cc" in str(caught.value)          # the measurement wins


# --------------------------------------------------------------------------
# The two clamps are strict, so their boundaries fall through.
# --------------------------------------------------------------------------


def test_exactly_one_hundred_takes_neither_clamp():
    # 100 - 2 - 0 + 2 == 100, computed rather than clamped
    assert maintainability_index(1, 0, 4) == MAX_MAINTAINABILITY
    assert maintainability_index(0, 0, 0) == MAX_MAINTAINABILITY


def test_exactly_zero_takes_neither_clamp():
    # 100 - 60 - 40 + 0 == 0, computed rather than clamped
    assert maintainability_index(30, 200, 0) == MIN_MAINTAINABILITY


def test_one_either_side_of_the_high_clamp():
    assert maintainability_index(1, 0, 2) == 99      # 99, below the ceiling
    assert maintainability_index(1, 0, 4) == 100     # exactly 100
    assert maintainability_index(1, 0, 6) == 100     # 101, clamped


def test_one_either_side_of_the_low_clamp():
    assert maintainability_index(29, 200, 0) == 2    # above the floor
    assert maintainability_index(30, 200, 0) == 0    # exactly 0
    assert maintainability_index(31, 200, 0) == 0    # -2, clamped


# --------------------------------------------------------------------------
# The three terms, each reached on its own.
# --------------------------------------------------------------------------


def test_each_term_reaches_the_computation():
    assert maintainability_index(10, 0, 0) == 80     # complexity alone
    assert maintainability_index(0, 100, 0) == 80    # length alone
    assert maintainability_index(50, 0, 40) == 20    # all three


def test_the_ratio_ceiling_constant_is_separate_from_the_index_ceiling():
    # both are 100 and they bound different things
    assert MAX_RATIO_PERCENT == 100
    assert MAX_MAINTAINABILITY == 100
    assert maintainability_index(50, 0, MAX_RATIO_PERCENT) == 50
    with pytest.raises(ValueError):
        maintainability_index(50, 0, MAX_RATIO_PERCENT + 1)
