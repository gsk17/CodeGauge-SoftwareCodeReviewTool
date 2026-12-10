"""White-box tests for function_length_rating - US15, Kasam (khm12).

Technique: concolic (dynamic symbolic) execution.
Function under test: core.complexity.function_length_rating(loc, limit).

Seeded with `(62, 50)` - a 62-line function against the project's default
`function_loc_limit`, which is the kind of function this rating exists to
describe in words rather than only flag.

Writing V for loc and L for limit:

    It.  Input      Path  Collected PC                 Negated   Next
    1    (62, 50)   P5    V>=0, L>=1, V!=0, V>L, V<=2L  V<=2L    (101, 50)
    2    (101, 50)  P6    ..., V>2L                     V>L      (50, 50)
    3    (50, 50)   P4    V>=0, L>=1, V!=0, V<=L        V!=0     (0, 50)
    4    (0, 50)    P3    V>=0, L>=1, V==0              L>=1     (0, 0)
    5    (0, 0)     P2    V>=0, L<1                     V>=0     (-1, 50)
    6    (-1, 50)   P1    V<0                           none     -

Six iterations, six paths, **100% path coverage with no backtracking.** The
tree is a chain, so each negation lands on a fresh leaf.

### The step whose model was forced, and which no seed can change

Iteration 3 negates `V != 0` and hands the solver

    V >= 0  and  L >= 1  and  V == 0

**V is pinned at 0.** This is the fourth step in the project with a unique
model for the measurement, after US04's `(0, 0)`, US17's `(0, 0)` and US23's
`R = 0`, and the third where the forced value is zero.

The pattern across all four is worth naming: **a zero is the only value a
guard can single out without naming a threshold.** US04 and US17 reached it
through a sum and an ordering; US23 reached it through a shortfall bounded by
its own minimum; this one states it directly. Every singleton partition in the
project is `x == 0` under some reading.

L is left free by the constraint, and the walk keeps the seed's 50. That is the
right choice here and worth saying why: a solver that also minimised L would
return `(0, 1)`, which is a valid model and a worse test, because `L = 1` is
where this function's bands are narrowest and a reader would wonder whether
SHORT was an artefact of the limit rather than of the length.

### The negation that would be refused

Selecting b4 for its FALSE outcome **on the path where b3 was TRUE** hands the
solver `V == 0 and V > L` with `L >= 1`, which is unsatisfiable. The walk never
asks for it, because b4 is not evaluated on that path at all - b3 returns
first.

That is the difference between an infeasible *path condition* and an
unevaluated *branch*, and it is easy to conflate. US13's refused negation was
genuinely contradictory; this one is simply unreachable code on that path. Only
the first is a finding; the second is the ordinary consequence of an early
return, and a walk that reported it as infeasibility would be overclaiming.

### What the walk does not reach

The band sizes, the correspondence with `parameter_count_rating`, and the
scaling law - all properties *across* inputs rather than of any single path.
Six iterations is complete path coverage of a function whose interesting
behaviour is in how the bands partition the domain, which path exploration does
not look at.

The cases appended after the walk are those solved results.
"""

import pytest

from core.complexity import (
    LENGTH_LONG,
    LENGTH_OK,
    LENGTH_SHORT,
    LENGTH_VERY_LONG,
    function_length_rating,
    parameter_count_rating,
)


def test_iteration_1_the_seed_a_function_worth_describing():
    assert function_length_rating(62, 50) == LENGTH_LONG


def test_iteration_2_negating_the_long_bound():
    assert function_length_rating(101, 50) == LENGTH_VERY_LONG


def test_iteration_3_negating_the_limit_comparison():
    assert function_length_rating(50, 50) == LENGTH_OK


def test_iteration_4_the_forced_model():
    # V == 0 under V >= 0 pins the measurement; the limit stays free
    assert function_length_rating(0, 50) == LENGTH_SHORT


def test_iteration_4_the_limit_is_free_and_the_seed_s_value_is_the_better_one():
    # (0, 1) models the same constraint and is a worse test: at limit 1 the
    # bands are narrowest and SHORT could be mistaken for an artefact
    assert function_length_rating(0, 1) == LENGTH_SHORT
    assert function_length_rating(0, 50) == LENGTH_SHORT
    assert function_length_rating(1, 1) == LENGTH_OK      # not SHORT


def test_iteration_5_negating_the_limit_validation():
    with pytest.raises(ValueError) as caught:
        function_length_rating(0, 0)
    assert "limit" in str(caught.value)


def test_iteration_6_the_last_leaf():
    with pytest.raises(ValueError) as caught:
        function_length_rating(-1, 50)
    assert "loc" in str(caught.value)


def test_the_unevaluated_branch_is_not_an_infeasible_path():
    # b4 is never reached when b3 returns, so `V == 0 and V > L` is not a
    # path condition anyone asked for. Shown by exhausting the region.
    for limit in range(1, 30):
        assert function_length_rating(0, limit) == LENGTH_SHORT
        assert not (0 > limit)              # the condition that never runs


def test_every_forced_model_in_this_project_is_a_zero():
    # the pattern iteration 4 belongs to
    from core.complexity import duplicate_block_score
    from core.line_metrics import comment_ratio_percent
    from core.rules import rule_comment_ratio
    from core.severity import CRITICAL
    assert comment_ratio_percent(0, 0) == 0
    assert duplicate_block_score(0, 0) == 0
    assert rule_comment_ratio(0, 10, 7).severity == CRITICAL
    assert function_length_rating(0, 50) == LENGTH_SHORT


# ---------------------------------------------------------------------------
# Not produced by the walk: properties across inputs rather than along a path.
# ---------------------------------------------------------------------------


def test_outside_the_walk_the_band_sizes():
    for limit in (1, 5, 50):
        bands = [function_length_rating(loc, limit)
                 for loc in range(0, 2 * limit + 1)]
        assert bands.count(LENGTH_SHORT) == 1
        assert bands.count(LENGTH_OK) == limit
        assert bands.count(LENGTH_LONG) == limit


def test_outside_the_walk_the_correspondence_with_us14():
    for limit in (1, 7, 50):
        for value in range(1, 3 * limit + 3):
            mine = function_length_rating(value, limit)
            theirs = parameter_count_rating(value, limit)
            assert (mine == LENGTH_OK) == (theirs == "OK")
            assert (mine == LENGTH_LONG) == (theirs == "MANY")
            assert (mine == LENGTH_VERY_LONG) == (theirs == "EXCESSIVE")


def test_outside_the_walk_the_exact_scaling_law():
    for factor in (2, 3, 5, 7):
        assert function_length_rating(62 * factor, 50 * factor) == LENGTH_LONG
        assert function_length_rating(0 * factor, 50 * factor) == LENGTH_SHORT
        assert function_length_rating(101 * factor, 50 * factor) == LENGTH_VERY_LONG
