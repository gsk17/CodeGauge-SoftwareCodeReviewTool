"""Black-box tests for function_length_rating - US15, Kasam (khm12).

Technique: random testing against invariants.
Function under test: core.complexity.function_length_rating(loc, limit).

No expected band is computed by hand - that would reimplement the boundaries in
the test. Each test states a property every length rating must satisfy and
samples the space randomly. The seed is fixed so a failure replays exactly.

The strongest invariant is **agreement with `parameter_count_rating` above
zero**. US14 bands at `limit` and `2 * limit` into OK, MANY and EXCESSIVE, and
this story uses the same two boundaries with SHORT added below. So for every
positive measurement and every limit, the two functions must land in
corresponding bands - and the only input where they differ is 0.

Sampling that is sharper than checking this function alone, because a rating
tested in isolation is self-consistent whatever boundaries it uses; the
divergence only shows up in the comparison. It is the same reasoning the five
rules' cross-agreement test uses.

The second invariant is **monotonicity**: a longer function is never rated
better, and a more generous limit never rated worse.
"""

import random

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

SEED = 20261208
TRIALS = 400

ORDER = {LENGTH_SHORT: 0, LENGTH_OK: 1, LENGTH_LONG: 2, LENGTH_VERY_LONG: 3}
CORRESPONDS = {LENGTH_OK: RATING_OK, LENGTH_LONG: RATING_MANY,
               LENGTH_VERY_LONG: RATING_EXCESSIVE}


def _inputs(rng, loc_high=400, limit_high=120):
    return rng.randint(0, loc_high), rng.randint(1, limit_high)


def test_the_rating_is_always_one_of_the_four_bands():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        assert function_length_rating(*_inputs(rng)) in ORDER


def test_it_agrees_with_the_parameter_rating_above_zero():
    # the sharpest property in this file: one set of boundaries, two scales
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(1, 120)
        value = rng.randint(1, 400)
        mine = function_length_rating(value, limit)
        assert CORRESPONDS[mine] == parameter_count_rating(value, limit)


def test_zero_is_the_only_input_where_the_two_scales_differ():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(1, 120)
        assert function_length_rating(0, limit) == LENGTH_SHORT
        assert parameter_count_rating(0, limit) == RATING_OK


def test_short_is_reachable_only_at_zero():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        loc, limit = _inputs(rng)
        if function_length_rating(loc, limit) == LENGTH_SHORT:
            assert loc == 0


def test_the_rating_never_improves_as_the_function_grows():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(1, 60)
        previous = -1
        for loc in range(0, 3 * limit + 4):
            current = ORDER[function_length_rating(loc, limit)]
            assert current >= previous
            previous = current


def test_the_rating_never_worsens_as_the_limit_grows():
    # with the length fixed, a more generous limit must give a kinder answer
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        loc = rng.randint(1, 200)
        previous = 99
        for limit in range(1, loc + 4):
            current = ORDER[function_length_rating(loc, limit)]
            assert current <= previous
            previous = current


def test_every_band_is_populated_at_every_limit():
    # unlike the severity bands, no limit makes a band unreachable
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(1, 60)
        seen = {function_length_rating(loc, limit)
                for loc in range(0, 3 * limit + 4)}
        assert seen == set(ORDER)


def test_scaling_both_numbers_preserves_the_band():
    # the boundaries are limit and 2 * limit, both exact multiples, so unlike
    # classify_severity's limit + limit // 2 there is no truncation to survive
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        loc, limit = _inputs(rng, 120, 40)
        expected = function_length_rating(loc, limit)
        for factor in (2, 3, 5, 7):
            assert function_length_rating(loc * factor, limit * factor) == expected


def test_the_band_sizes_follow_the_limit():
    # OK holds `limit` values, LONG holds `limit`, SHORT holds one
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(1, 50)
        bands = [function_length_rating(loc, limit)
                 for loc in range(0, 2 * limit + 1)]
        assert bands.count(LENGTH_SHORT) == 1
        assert bands.count(LENGTH_OK) == limit
        assert bands.count(LENGTH_LONG) == limit


def test_a_negative_length_is_always_rejected():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        with pytest.raises(ValueError):
            function_length_rating(-rng.randint(1, 400), rng.randint(1, 120))


def test_a_limit_below_one_is_always_rejected():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        with pytest.raises(ValueError):
            function_length_rating(rng.randint(0, 400), -rng.randint(0, 50))


def test_the_rating_is_a_pure_function_of_its_two_arguments():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        loc, limit = _inputs(rng)
        assert function_length_rating(loc, limit) == function_length_rating(loc, limit)
