"""Black-box tests for trend_direction - US32, Harshita (hcg22).

Technique: random testing against invariants.
Function under test: core.history.trend_direction(scores).

Histories are generated rather than written out, and the tests assert what must
hold whatever the sequence contains. The seed is fixed so a failure replays
exactly.

The properties:

    the answer is always one of six words
    reversing a history swaps RISING and FALLING
    only the ends and the largest swing matter, not the order in between
    the length of the history never changes the answer on its own
    an out-of-range score is always rejected, and the list is never modified

**Reversal is the sharpest.** `trend_direction(list(reversed(scores)))` must be
the mirror of `trend_direction(scores)` for every history, which is a statement
no finite table of examples makes and which fails immediately if the
implementation compares against a mean, a slope or a neighbour rather than
against the two ends.

The second-sharpest is **insensitivity to the middle order**: shuffling
everything except the first and last score cannot change the answer, because
neither the ends nor the largest swing changes. An implementation that looked
at consecutive differences would fail it on the first shuffle.
"""

import random

import pytest

from core.history import (
    FALLING,
    FLAT,
    LARGE_CHANGE,
    NO_DATA,
    RISING,
    SINGLE,
    VOLATILE,
    trend_direction,
)

SEED = 20261220
TRIALS = 300

ANSWERS = (NO_DATA, SINGLE, RISING, FALLING, FLAT, VOLATILE)

MIRROR = {RISING: FALLING, FALLING: RISING, FLAT: FLAT, VOLATILE: VOLATILE,
          SINGLE: SINGLE, NO_DATA: NO_DATA}


def _history(rng, length=None):
    if length is None:
        length = rng.randint(0, 12)
    return [rng.randint(0, 100) for _ in range(length)]


def test_the_answer_is_always_one_of_six_words():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        assert trend_direction(_history(rng)) in ANSWERS


def test_reversing_a_history_mirrors_the_answer():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        scores = _history(rng)
        assert trend_direction(list(reversed(scores))) == \
            MIRROR[trend_direction(scores)]


def test_shuffling_the_middle_changes_nothing():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        scores = _history(rng, rng.randint(3, 12))
        expected = trend_direction(scores)
        middle = scores[1:-1]
        rng.shuffle(middle)
        assert trend_direction([scores[0]] + middle + [scores[-1]]) == expected


def test_an_empty_history_and_a_single_review():
    rng = random.Random(SEED)
    assert trend_direction([]) == NO_DATA
    for _ in range(TRIALS):
        assert trend_direction([rng.randint(0, 100)]) == SINGLE


def test_a_constant_history_is_always_flat():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        score = rng.randint(0, 100)
        length = rng.randint(2, 20)
        assert trend_direction([score] * length) == FLAT


def test_a_history_ending_higher_is_always_rising():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        first = rng.randint(0, 50)
        scores = [first] + _history(rng, rng.randint(0, 6)) + \
            [rng.randint(first + 1, 100)]
        assert trend_direction(scores) == RISING


def test_a_history_ending_lower_is_always_falling():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        first = rng.randint(51, 100)
        scores = [first] + _history(rng, rng.randint(0, 6)) + \
            [rng.randint(0, first - 1)]
        assert trend_direction(scores) == FALLING


def test_level_ends_are_flat_or_volatile_and_nothing_else():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        score = rng.randint(0, 100)
        scores = [score] + _history(rng, rng.randint(1, 8)) + [score]
        assert trend_direction(scores) in (FLAT, VOLATILE)


def test_volatility_is_decided_by_the_largest_swing():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        score = rng.randint(20, 80)
        swing = rng.randint(0, LARGE_CHANGE)
        assert trend_direction([score, score + swing, score]) == FLAT
        bigger = rng.randint(LARGE_CHANGE + 1, 20)
        assert trend_direction([score, score + bigger, score]) == VOLATILE


def test_an_out_of_range_score_is_always_rejected():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        scores = _history(rng, rng.randint(1, 8))
        position = rng.randint(0, len(scores) - 1)
        scores[position] = rng.choice((rng.randint(101, 10 ** 4),
                                       -rng.randint(1, 10 ** 4)))
        with pytest.raises(ValueError):
            trend_direction(scores)


def test_the_history_is_never_modified():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        scores = _history(rng)
        before = list(scores)
        trend_direction(scores)
        assert scores == before


def test_the_function_is_pure():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        scores = _history(rng)
        assert trend_direction(scores) == trend_direction(scores)


def test_a_long_history_scales():
    rng = random.Random(SEED)
    scores = [rng.randint(0, 100) for _ in range(5000)]
    assert trend_direction(scores) in ANSWERS
