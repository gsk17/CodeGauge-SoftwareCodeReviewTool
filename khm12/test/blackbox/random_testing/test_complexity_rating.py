"""Black-box tests for complexity_rating - US18, Kasam (khm12).

Technique: random testing against invariants.
Function under test: core.complexity.complexity_rating(cc, max_depth,
param_count, complexity_limit, nesting_limit, param_limit).

No expected verdict is computed by hand - that would reimplement the counting
in the test. Each test states a property every combined rating must satisfy and
samples the space randomly. The seed is fixed so a failure replays exactly.

The strongest invariant is **agreement with the three rules it summarises**:

    the number of rule_* functions that fire on a function
      ==  0  ->  OK      ==  1  ->  COMPLEX      >= 2  ->  SEVERE

`rule_complexity`, `rule_nesting` and `rule_params` each decide independently
whether one measurement is over its limit, and this rating is a count of those
decisions. If the two ever disagree, one of them has the comparison wrong - and
sampling the whole plane is sharper than checking this function alone, because
a rating tested in isolation is self-consistent whatever thresholds it uses.

The second family is **symmetry**: the three measurements are interchangeable.
Swapping which one is over its limit must not change the verdict, because the
rating counts them rather than weighing them. That is the property an
implementation with a typo in one comparison fails and almost nothing else
catches.
"""

import random

import pytest

from core.complexity import (
    COMPLEXITY_COMPLEX,
    COMPLEXITY_OK,
    COMPLEXITY_SEVERE,
    complexity_rating,
)
from core.rules import rule_complexity, rule_nesting, rule_params

SEED = 20261211
TRIALS = 400

BANDS = (COMPLEXITY_OK, COMPLEXITY_COMPLEX, COMPLEXITY_SEVERE)
ORDER = {COMPLEXITY_OK: 0, COMPLEXITY_COMPLEX: 1, COMPLEXITY_SEVERE: 2}


def _inputs(rng, high=30, limit_high=12):
    return (rng.randint(0, high), rng.randint(0, high), rng.randint(0, high),
            rng.randint(1, limit_high), rng.randint(1, limit_high),
            rng.randint(1, limit_high))


def _rules_firing(cc, depth, params, cc_limit, nest_limit, param_limit):
    return sum(1 for issue in (rule_complexity(cc, cc_limit, 1),
                               rule_nesting(depth, nest_limit, 1),
                               rule_params(params, param_limit, 1))
               if issue is not None)


def test_the_verdict_is_always_one_of_three():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        assert complexity_rating(*_inputs(rng)) in BANDS


def test_it_counts_exactly_the_rules_that_fire():
    # the sharpest property in this file
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        args = _inputs(rng)
        firing = _rules_firing(*args)
        expected = BANDS[min(firing, 2)]
        assert complexity_rating(*args) == expected


def test_ok_means_no_rule_fires():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        args = _inputs(rng)
        if complexity_rating(*args) == COMPLEXITY_OK:
            assert _rules_firing(*args) == 0


def test_severe_means_at_least_two_rules_fire():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        args = _inputs(rng)
        if complexity_rating(*args) == COMPLEXITY_SEVERE:
            assert _rules_firing(*args) >= 2


def test_the_three_measurements_are_interchangeable():
    # the rating counts, it does not weigh - so which one is over cannot matter
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(2, 12)
        under, over = limit, limit + rng.randint(1, 20)
        first = complexity_rating(over, under, under, limit, limit, limit)
        second = complexity_rating(under, over, under, limit, limit, limit)
        third = complexity_rating(under, under, over, limit, limit, limit)
        assert first == second == third == COMPLEXITY_COMPLEX


def test_any_two_over_give_the_same_verdict():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(2, 12)
        under, over = limit, limit + rng.randint(1, 20)
        for triple in ((over, over, under), (over, under, over),
                       (under, over, over)):
            assert complexity_rating(triple[0], triple[1], triple[2],
                                     limit, limit, limit) == COMPLEXITY_SEVERE


def test_magnitude_never_changes_the_verdict():
    # once a measurement is over, how far over is irrelevant
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(1, 12)
        baseline = complexity_rating(limit + 1, limit, limit,
                                     limit, limit, limit)
        for excess in (2, 5, 40, 500):
            assert complexity_rating(limit + excess, limit, limit,
                                     limit, limit, limit) == baseline


def test_the_verdict_never_improves_as_a_measurement_grows():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(1, 10)
        previous = -1
        for cc in range(0, 3 * limit + 3):
            current = ORDER[complexity_rating(cc, limit + 1, limit + 1,
                                              limit, limit, limit)]
            assert current >= previous
            previous = current


def test_the_verdict_never_worsens_as_a_limit_grows():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        measurement = rng.randint(1, 25)
        previous = 99
        for limit in range(1, measurement + 3):
            current = ORDER[complexity_rating(measurement, measurement,
                                              measurement,
                                              limit, limit, limit)]
            assert current <= previous
            previous = current


def test_everything_on_its_limit_is_always_ok():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        a, b, c = rng.randint(1, 20), rng.randint(1, 20), rng.randint(1, 20)
        assert complexity_rating(a, b, c, a, b, c) == COMPLEXITY_OK


def test_everything_one_over_is_always_severe():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        a, b, c = rng.randint(1, 20), rng.randint(1, 20), rng.randint(1, 20)
        assert complexity_rating(a + 1, b + 1, c + 1, a, b, c) == COMPLEXITY_SEVERE


def test_scaling_everything_preserves_the_verdict():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        args = _inputs(rng, 20, 8)
        expected = complexity_rating(*args)
        for factor in (2, 3, 5):
            scaled = tuple(value * factor for value in args)
            assert complexity_rating(*scaled) == expected


def test_negative_measurements_are_always_rejected():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        position = rng.randint(0, 2)
        values = [rng.randint(0, 20)] * 3
        values[position] = -rng.randint(1, 50)
        with pytest.raises(ValueError):
            complexity_rating(values[0], values[1], values[2], 10, 3, 4)


def test_limits_below_one_are_always_rejected():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        position = rng.randint(0, 2)
        limits = [rng.randint(1, 12)] * 3
        limits[position] = -rng.randint(0, 30)
        with pytest.raises(ValueError):
            complexity_rating(5, 2, 3, limits[0], limits[1], limits[2])
