"""Black-box tests for duplicate_block_score - US17, Kasam (khm12).

Technique: random testing against invariants.
Function under test: core.complexity.duplicate_block_score(duplicate_lines,
total_lines).

No expected percentage is computed by hand - that would reimplement the
division in the test. Each test states a property every duplication score must
satisfy and samples the space randomly. The seed is fixed so a failure replays
exactly.

The strongest invariant is the **division identity from both sides**:

    score * total <= duplicates * 100 < (score + 1) * total

which pins the floor exactly: it fails if the function rounds, truncates
toward zero on a negative, or divides the wrong way round. It is the same
property `depth_from_indent`'s suite uses, and it is the sharpest statement of
"floored division" that does not restate the division.

The second invariant is **scale invariance**: multiplying both counts by the
same factor cannot change the percentage, because the factor cancels inside the
division before the floor is taken. An implementation that floored either
argument first, or that subtracted rather than divided, breaks it.

**One property deliberately absent.** There is no test that the score equals
`duplicates * 100 // total`. That would be the implementation, written twice.
"""

import random

import pytest

from core.complexity import duplicate_block_score

SEED = 20261202
TRIALS = 400


def _inputs(rng, total_high=400):
    total = rng.randint(1, total_high)
    return rng.randint(0, total), total


def test_the_score_is_always_a_percentage():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        assert 0 <= duplicate_block_score(*_inputs(rng)) <= 100


def test_the_division_identity_holds_from_both_sides():
    # score * total <= duplicates * 100 < (score + 1) * total
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        duplicates, total = _inputs(rng)
        score = duplicate_block_score(duplicates, total)
        assert score * total <= duplicates * 100
        assert duplicates * 100 < (score + 1) * total


def test_no_duplication_always_scores_zero():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        assert duplicate_block_score(0, rng.randint(0, 400)) == 0


def test_total_duplication_always_scores_one_hundred():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        total = rng.randint(1, 400)
        assert duplicate_block_score(total, total) == 100


def test_the_score_never_falls_as_duplication_grows():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        total = rng.randint(1, 120)
        previous = -1
        for duplicates in range(0, total + 1):
            current = duplicate_block_score(duplicates, total)
            assert current >= previous
            previous = current


def test_the_score_never_rises_as_the_function_grows():
    # with the duplicate count fixed, a longer function is less duplicated
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        duplicates = rng.randint(0, 40)
        previous = 101
        for total in range(max(duplicates, 1), max(duplicates, 1) + 60):
            current = duplicate_block_score(duplicates, total)
            assert current <= previous
            previous = current


def test_scaling_both_counts_leaves_the_score_unchanged():
    # the factor cancels inside the division before the floor is taken
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        duplicates, total = _inputs(rng, 60)
        expected = duplicate_block_score(duplicates, total)
        for factor in (2, 3, 5, 7):
            assert duplicate_block_score(duplicates * factor,
                                         total * factor) == expected


def test_the_score_never_overstates_the_duplication():
    # flooring, stated as a one-sided bound: the reported percentage of the
    # function is never more lines than were actually duplicated
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        duplicates, total = _inputs(rng)
        score = duplicate_block_score(duplicates, total)
        assert score * total // 100 <= duplicates


def test_a_whole_percentage_round_trips():
    # if the counts are built from a percentage, that percentage comes back
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        percent = rng.randint(0, 100)
        hundreds = rng.randint(1, 20)
        total = 100 * hundreds
        assert duplicate_block_score(percent * hundreds, total) == percent


def test_the_empty_function_is_always_zero():
    assert duplicate_block_score(0, 0) == 0


def test_more_duplicates_than_lines_is_always_rejected():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        total = rng.randint(0, 200)
        with pytest.raises(ValueError):
            duplicate_block_score(total + rng.randint(1, 50), total)


def test_negative_counts_are_always_rejected():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        with pytest.raises(ValueError):
            duplicate_block_score(-rng.randint(1, 100), rng.randint(0, 400))
        with pytest.raises(ValueError):
            duplicate_block_score(0, -rng.randint(1, 100))


def test_the_resolution_is_the_function_size():
    # one duplicate line in a long function rounds away entirely, which is the
    # same insensitivity US04 found in the comment ratio
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        total = rng.randint(101, 600)
        assert duplicate_block_score(1, total) == 0
