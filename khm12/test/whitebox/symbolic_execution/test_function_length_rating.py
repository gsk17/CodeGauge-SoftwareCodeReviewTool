"""White-box tests for function_length_rating - US15, Kasam (khm12).

Technique: symbolic execution.
Function under test: core.complexity.function_length_rating(loc, limit).

**Symbolic inputs.** Two symbolic integers, V for loc and L for limit. The
function branches five times and the tree is a chain, so there are six leaves
and six paths.

    Path  Path condition                       Witness     Returns
    P1    V < 0                                (-1, 50)    ValueError, loc
    P2    V >= 0, L < 1                        (10, 0)     ValueError, limit
    P3    V >= 0, L >= 1, V == 0               (0, 50)     SHORT
    P4    V > 0, L >= 1, V <= L                (50, 50)    OK
    P5    V > L, V <= 2L                       (100, 50)   LONG
    P6    V > 2L                               (101, 50)   VERY_LONG

Six leaves, six paths, no infeasible combinations.

### Finding 1 - P3's path condition has exactly one solution

    V >= 0  and  L >= 1  and  V == 0

The equality pins V and leaves L free, so P3 is reachable by **one value of the
measurement** out of an infinite domain, for every valid limit.

That is the third singleton in the project, and the first of a different kind.
`comment_ratio_percent`'s and `duplicate_block_score`'s singletons are
division-by-zero guards - the arithmetic forces them, and the partition happens
to be a single point. **This one is a description that the specification chose
to make singular.** A band for "suspiciously short" could have been `V <= 2` or
`V < limit // 10`; it is `V == 0` because a one-line function is a getter or a
delegation and a band that caught those would fire on good code.

So the partition is a decision rather than a consequence, and it is the only
singleton in the project that could have been written differently without being
wrong.

### Finding 2 - the guard order is what keeps SHORT reachable

b3 tests `V == 0` and b4 tests `V <= L`. Since `L >= 1` on every path reaching
either, **`V == 0` implies `V <= L`**. The two conditions overlap on exactly
one input, and the order decides which leaf claims it.

Reversed, P3 becomes unreachable: every empty body would satisfy b4 first and
return OK, and `LENGTH_SHORT` would be a constant in the module's public names
that no input could produce. That is a dead-band defect, and it is invisible to
a test suite that never passes 0 - which is to say, invisible to a suite
written from "short, medium, long".

Neither operator is wrong and neither guard is redundant. **The order is the
whole of the correctness**, and it is the second time in two stories that a
property of this module turned out to live in the sequence rather than in the
conditions - US13's cap operator was the first.

### Finding 3 - no limit makes a band empty, unlike the severity bands

Counting the inputs each band holds, for a limit L:

| Band | Inputs | Count |
|---|---|---|
| SHORT | `V == 0` | 1 |
| OK | `1 .. L` | L |
| LONG | `L+1 .. 2L` | L |
| VERY_LONG | `2L+1 ..` | unbounded |

Every count is at least 1 for every `L >= 1`, so **all four bands are populated
at every valid limit**, including L = 1 where OK and LONG hold one value each.

Contrast `classify_severity`, where MINOR is empty at limit 1 and MAJOR at
limits 1 and 2, and where the `validate` floor and `MIN_SOUND_LIMIT` exist
because of it. The difference is entirely in the boundaries: this function uses
`L` and `2L`, both exact multiples, where the severity bands use
`L + L // 2` and truncate. **Integer division in a boundary is what makes a
band collapsible**, and this story has none.

### Finding 4 - it is `parameter_count_rating` with one input moved

For every `V >= 1` the two functions agree band for band:

    OK  <-> RATING_OK      LONG <-> RATING_MANY      VERY_LONG <-> RATING_EXCESSIVE

because b4 and b5 here are b3 and b4 there, unchanged. The only input where
they differ is `V == 0`, which is OK in US14 and SHORT here.

**US14 has no SHORT band and does not need one**: a function taking zero
parameters is ordinary, where a function with zero lines is a stub. The same
arithmetic serves two measurements whose zero means different things, which is
the clearest case in the project of a shape being reusable while its *edges*
are not.

### Finding 5 - scaling is exact, and needs no luck

    function_length_rating(V * f, L * f) == function_length_rating(V, L)

for every integer `f >= 1`, because both boundaries are exact multiples of L
and `V <= L  <=>  Vf <= Lf`. No floor is taken anywhere, so there is no gap for
an integer to fall into.

That is the third distinct behaviour in the project under scaling.
`depth_from_indent` is exact because the floor comes *after* the division;
`classify_severity` survives only because no integer can occupy the gap its
floor opens; this one is exact because there is no floor at all.
"""

import pytest

from core.complexity import (
    LENGTH_LONG,
    LENGTH_OK,
    LENGTH_SHORT,
    LENGTH_VERY_LONG,
    RATING_EXCESSIVE,
    RATING_MANY,
    RATING_OK,
    function_length_rating,
    parameter_count_rating,
)
from core.severity import MAJOR, MINOR, classify_severity

CORRESPONDS = {LENGTH_OK: RATING_OK, LENGTH_LONG: RATING_MANY,
               LENGTH_VERY_LONG: RATING_EXCESSIVE}


def test_p1_a_negative_length():
    with pytest.raises(ValueError) as caught:
        function_length_rating(-1, 50)
    assert "loc" in str(caught.value)


def test_p2_a_limit_below_one():
    with pytest.raises(ValueError) as caught:
        function_length_rating(10, 0)
    assert "limit" in str(caught.value)


def test_p3_the_only_solution_of_its_path_condition():
    assert function_length_rating(0, 50) == LENGTH_SHORT


def test_p4_within_the_limit():
    assert function_length_rating(50, 50) == LENGTH_OK


def test_p5_over_the_limit():
    assert function_length_rating(100, 50) == LENGTH_LONG


def test_p6_far_over_the_limit():
    assert function_length_rating(101, 50) == LENGTH_VERY_LONG


def test_finding_1_no_other_input_reaches_p3():
    for limit in range(1, 40):
        shorts = [loc for loc in range(0, 3 * limit + 3)
                  if function_length_rating(loc, limit) == LENGTH_SHORT]
        assert shorts == [0]


def test_finding_2_the_two_guards_overlap_on_exactly_one_input():
    # V == 0 implies V <= L whenever L >= 1, so the order decides the leaf
    for limit in range(1, 40):
        overlap = [v for v in range(0, 3 * limit + 3) if v == 0 and v <= limit]
        assert overlap == [0]
        assert function_length_rating(0, limit) == LENGTH_SHORT


def test_finding_2_reversing_the_guards_would_kill_the_short_band():
    # what the other order produces, written out so the defect is visible
    def reversed_order(loc, limit):
        if loc <= limit:
            return LENGTH_OK
        if loc == 0:
            return LENGTH_SHORT            # unreachable
        if loc <= 2 * limit:
            return LENGTH_LONG
        return LENGTH_VERY_LONG

    for limit in range(1, 30):
        assert reversed_order(0, limit) == LENGTH_OK
        assert function_length_rating(0, limit) == LENGTH_SHORT
        # and they agree everywhere else
        for loc in range(1, 3 * limit + 3):
            assert reversed_order(loc, limit) == function_length_rating(loc, limit)


def test_finding_3_the_band_sizes_follow_the_limit():
    for limit in range(1, 40):
        bands = [function_length_rating(loc, limit)
                 for loc in range(0, 2 * limit + 1)]
        assert bands.count(LENGTH_SHORT) == 1
        assert bands.count(LENGTH_OK) == limit
        assert bands.count(LENGTH_LONG) == limit


def test_finding_3_no_band_is_empty_at_any_limit():
    for limit in range(1, 40):
        seen = {function_length_rating(loc, limit)
                for loc in range(0, 3 * limit + 3)}
        assert seen == {LENGTH_SHORT, LENGTH_OK, LENGTH_LONG, LENGTH_VERY_LONG}


def test_finding_3_the_severity_bands_by_contrast_do_collapse():
    # the comparison that explains why: a floor in the boundary
    assert {classify_severity(v, 1) for v in range(2, 8)} == {"CRITICAL"}
    assert MINOR not in {classify_severity(v, 1) for v in range(2, 8)}
    assert MAJOR not in {classify_severity(v, 2) for v in range(3, 10)}


def test_finding_4_it_is_the_parameter_rating_with_one_input_moved():
    for limit in range(1, 30):
        for value in range(1, 3 * limit + 3):
            assert CORRESPONDS[function_length_rating(value, limit)] == \
                parameter_count_rating(value, limit)
        assert function_length_rating(0, limit) == LENGTH_SHORT
        assert parameter_count_rating(0, limit) == RATING_OK


def test_finding_5_scaling_is_exact_for_every_factor():
    for limit in range(1, 30):
        for loc in range(0, 3 * limit + 3):
            expected = function_length_rating(loc, limit)
            for factor in range(1, 9):
                assert function_length_rating(loc * factor,
                                              limit * factor) == expected


def test_finding_5_there_is_no_floor_anywhere_in_the_boundaries():
    # both boundaries are exact multiples, so no gap exists to fall into
    for limit in range(1, 40):
        assert function_length_rating(limit, limit) == LENGTH_OK
        assert function_length_rating(limit + 1, limit) == LENGTH_LONG
        assert function_length_rating(2 * limit, limit) == LENGTH_LONG
        assert function_length_rating(2 * limit + 1, limit) == LENGTH_VERY_LONG
