"""Black-box tests for line_length_grade - US06, Gunjan (gsk17).

Technique: random testing against invariants.
Function under test: core.line_metrics.line_length_grade(length, limit).

No expected grade is written out by hand; the tests assert properties every
answer must satisfy for every input. The seed is fixed so a failure replays
exactly.

The four properties worth having are the ones a table of examples cannot state:

    the answer is always one of four words
    it never improves as the length grows
    it never worsens as the limit grows
    scaling both by the same positive factor changes nothing

The last is the sharpest. `line_length_grade(101, 100)` and
`line_length_grade(202, 200)` describe the same situation at different scales,
so they must agree - and they do only because every boundary in the function is
a multiple or a half of the limit rather than a fixed number of characters.

A fifth property is checked here and is not about this function at all: **the
grade agrees with `classify_severity` on every input the two share.** The
equivalence-partitioning suite pins the correspondence at the boundaries; this
one samples the whole space, which is what would catch a divergence in the
middle of a band rather than at its edge.
"""

import random

import pytest

from core.line_metrics import (
    LENGTH_EXTREME,
    LENGTH_GRADE_OK,
    LENGTH_LONG,
    LENGTH_VERY_LONG,
    line_length_grade,
)
from core.severity import CRITICAL, INFO, MAJOR, MINOR, classify_severity

SEED = 20261220
TRIALS = 400

GRADES = (LENGTH_GRADE_OK, LENGTH_LONG, LENGTH_VERY_LONG, LENGTH_EXTREME)

#: worst last, so a larger index is a worse grade
ORDER = {LENGTH_GRADE_OK: 0, LENGTH_LONG: 1, LENGTH_VERY_LONG: 2,
         LENGTH_EXTREME: 3}

CORRESPONDENCE = {INFO: LENGTH_GRADE_OK, MINOR: LENGTH_LONG,
                  MAJOR: LENGTH_VERY_LONG, CRITICAL: LENGTH_EXTREME}


def test_the_answer_is_always_one_of_four_words():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        length = rng.randint(0, 5000)
        limit = rng.randint(1, 500)
        assert line_length_grade(length, limit) in GRADES


def test_the_grade_never_improves_as_the_length_grows():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(1, 60)
        previous = -1
        for length in range(0, 3 * limit + 4):
            current = ORDER[line_length_grade(length, limit)]
            assert current >= previous
            previous = current


def test_the_grade_never_worsens_as_the_limit_grows():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        length = rng.randint(0, 400)
        previous = 99
        for limit in range(1, length + 4):
            current = ORDER[line_length_grade(length, limit)]
            assert current <= previous
            previous = current


def test_scaling_both_arguments_preserves_the_grade():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        length = rng.randint(0, 300)
        limit = rng.randint(1, 100)
        expected = line_length_grade(length, limit)
        for factor in (2, 3, 7, 50):
            assert line_length_grade(length * factor, limit * factor) == expected


def test_anything_at_or_below_the_limit_is_ok():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(1, 500)
        length = rng.randint(0, limit)
        assert line_length_grade(length, limit) == LENGTH_GRADE_OK


def test_anything_at_or_beyond_twice_the_limit_is_extreme():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(1, 500)
        length = rng.randint(2 * limit, 10 * limit)
        assert line_length_grade(length, limit) == LENGTH_EXTREME


def test_the_grade_agrees_with_the_severity_over_the_whole_space():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        length = rng.randint(0, 2000)
        limit = rng.randint(1, 300)
        assert line_length_grade(length, limit) == \
            CORRESPONDENCE[classify_severity(length, limit)]


def test_a_negative_length_is_always_rejected():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        with pytest.raises(ValueError):
            line_length_grade(-rng.randint(1, 10 ** 6), rng.randint(1, 500))


def test_a_limit_below_one_is_always_rejected():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        with pytest.raises(ValueError):
            line_length_grade(rng.randint(0, 5000), -rng.randint(0, 500))


def test_the_function_is_pure():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        length = rng.randint(0, 5000)
        limit = rng.randint(1, 500)
        assert line_length_grade(length, limit) == line_length_grade(length, limit)


def test_nothing_is_printed():
    import contextlib
    import io

    captured = io.StringIO()
    rng = random.Random(SEED)
    with contextlib.redirect_stdout(captured):
        for _ in range(TRIALS):
            line_length_grade(rng.randint(0, 5000), rng.randint(1, 500))
    assert captured.getvalue() == ""
