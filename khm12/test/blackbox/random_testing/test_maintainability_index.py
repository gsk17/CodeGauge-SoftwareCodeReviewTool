"""Black-box tests for maintainability_index - US16, Kasam (khm12).

Technique: random testing against invariants.
Function under test: core.complexity.maintainability_index(cc, loc,
comment_ratio_percent).

No expected index is written out; the tests assert what must hold for every
input. The seed is fixed so a failure replays exactly.

The properties are the three directions the formula has to respect and the two
boundaries it must never cross:

    the result is always between 0 and 100
    it never rises as complexity rises
    it never rises as length rises
    it never falls as documentation rises
    an index of 100 or 0 is reachable, and nothing is outside them

**Monotonicity is the property worth having**, because it is what a reader
assumes without being told. A reader comparing two functions expects the one
with more decision points to score no better, all else equal, and an index that
broke that would be worse than no index: it would be actively misleading in the
one comparison people make with it.

It also constrains the implementation more than the examples do. A table of
five cases is satisfied by any formula that happens to pass through five
points; monotonicity in three variables is satisfied only by one with the right
signs on every term.
"""

import random

import pytest

from core.complexity import (
    MAX_MAINTAINABILITY,
    MIN_MAINTAINABILITY,
    maintainability_index,
)

SEED = 20261220
TRIALS = 300


def _inputs(rng, cc_high=60, loc_high=400):
    return (rng.randint(0, cc_high), rng.randint(0, loc_high),
            rng.randint(0, 100))


def test_the_result_is_always_a_percentage():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        value = maintainability_index(*_inputs(rng))
        assert MIN_MAINTAINABILITY <= value <= MAX_MAINTAINABILITY


def test_it_never_rises_as_complexity_rises():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        loc = rng.randint(0, 400)
        ratio = rng.randint(0, 100)
        previous = MAX_MAINTAINABILITY + 1
        for cc in range(0, 60):
            current = maintainability_index(cc, loc, ratio)
            assert current <= previous
            previous = current


def test_it_never_rises_as_length_rises():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        cc = rng.randint(0, 30)
        ratio = rng.randint(0, 100)
        previous = MAX_MAINTAINABILITY + 1
        for loc in range(0, 200, 3):
            current = maintainability_index(cc, loc, ratio)
            assert current <= previous
            previous = current


def test_it_never_falls_as_documentation_rises():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        cc = rng.randint(0, 30)
        loc = rng.randint(0, 200)
        previous = MIN_MAINTAINABILITY - 1
        for ratio in range(0, 101):
            current = maintainability_index(cc, loc, ratio)
            assert current >= previous
            previous = current


def test_a_perfect_index_is_reachable_and_a_zero_one_too():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        assert maintainability_index(0, rng.randint(0, 4), 0) == MAX_MAINTAINABILITY
        assert maintainability_index(rng.randint(75, 200), 0, 100) == MIN_MAINTAINABILITY


def test_documentation_never_rescues_the_worst_functions():
    # 50 decision points costs 100 points; the credit is capped at 50
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        cc = rng.randint(75, 300)
        loc = rng.randint(0, 400)
        assert maintainability_index(cc, loc, 100) == MIN_MAINTAINABILITY


def test_the_terms_are_independent():
    # changing one argument changes the result by that term alone, except
    # where a clamp intervenes
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        cc = rng.randint(1, 20)
        loc = rng.randint(0, 100)
        before = maintainability_index(cc, loc, 0)
        after = maintainability_index(cc + 1, loc, 0)
        if MIN_MAINTAINABILITY < after and before < MAX_MAINTAINABILITY:
            assert before - after == 2


def test_a_negative_argument_is_always_rejected():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        position = rng.randint(0, 2)
        values = [rng.randint(0, 50), rng.randint(0, 200), rng.randint(0, 100)]
        values[position] = -rng.randint(1, 500)
        with pytest.raises(ValueError):
            maintainability_index(values[0], values[1], values[2])


def test_a_ratio_above_one_hundred_is_always_rejected():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        with pytest.raises(ValueError):
            maintainability_index(rng.randint(0, 50), rng.randint(0, 200),
                                  rng.randint(101, 10 ** 5))


def test_the_function_is_pure():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        args = _inputs(rng)
        assert maintainability_index(*args) == maintainability_index(*args)


def test_it_agrees_with_the_formula_wherever_no_clamp_applies():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        cc, loc, ratio = _inputs(rng, 30, 200)
        raw = 100 - 2 * cc - loc // 5 + ratio // 2
        if MIN_MAINTAINABILITY <= raw <= MAX_MAINTAINABILITY:
            assert maintainability_index(cc, loc, ratio) == raw
