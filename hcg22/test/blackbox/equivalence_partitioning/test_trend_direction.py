"""Black-box tests for trend_direction - US32, Harshita (hcg22).

Technique: equivalence partitioning with boundary value analysis.
Function under test: core.history.trend_direction(scores).

Reinstated from the product backlog after the 6 December re-cut dropped it. It
is Harshita's ninth function, and it is the one of her three dropped stories
that belongs in the module she already built: `compare_scores` (US31) judges
two scores, and this judges a sequence of them.

    R1  no scores          []              -> NO_DATA
    R2  one score          [62]            -> SINGLE
    R3  ends higher        [62, 70, 81]    -> RISING
    R4  ends lower         [81, 70, 62]    -> FALLING
    R5  ends level, steady [62, 62, 62]    -> FLAT
    R6  ends level, erratic [62, 90, 62]   -> VOLATILE
    R7  a score outside 0 to 100           -> ValueError

### It reads the ends, not the slope

`RISING` means the last score is higher than the first. It does not mean every
step was an improvement, and the suite says so with a sequence that falls
before it climbs. A trend over a review history is a statement about where the
file started and where it is now, which is the question a person asks when they
open the history.

**`VOLATILE` is the exception, and it exists because the ends can lie.** A file
that scored 62, then 90, then 62 has not been flat; it has been rewritten twice.
Reporting that as `FLAT` would hide the only interesting thing in the history,
so a swing of more than 10 points in between overrides the reading of the ends.

### Why 10, and why only when the ends are level

Ten points is `LARGE_CHANGE`, the constant US31 already uses to separate a small
move from a large one. Reusing it rather than inventing a second threshold
means the two functions in this module agree about what "a lot" means - and if
the project ever changes its mind, it changes one constant.

The override applies **only when the first and last scores are equal**. A
sequence that rose overall is `RISING` however jagged it was, because the ends
are not lying in that case: the file genuinely improved. Volatility is only
worth reporting when it is the thing the summary would otherwise conceal.

### Two scores is the smallest sequence with a direction

`SINGLE` is its own answer rather than `FLAT`, because one review is not a
trend and calling it flat would claim evidence that does not exist. The same
argument US33 and US38 both made for refusing to render an empty thing as
nothing: a reader cannot tell an answer of "no change" from an answer of "no
data" unless the function says which.
"""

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


def test_r1_no_scores():
    assert trend_direction([]) == NO_DATA


def test_r2_one_score():
    assert trend_direction([62]) == SINGLE


def test_r3_ending_higher_is_rising():
    assert trend_direction([62, 70, 81]) == RISING


def test_r4_ending_lower_is_falling():
    assert trend_direction([81, 70, 62]) == FALLING


def test_r5_level_and_steady_is_flat():
    assert trend_direction([62, 62, 62]) == FLAT


def test_r6_level_but_erratic_is_volatile():
    assert trend_direction([62, 90, 62]) == VOLATILE


def test_r7_a_score_outside_the_range_is_rejected():
    for scores in ([101], [-1], [50, 101, 50], [50, -1, 50], [0, 50, 101]):
        with pytest.raises(ValueError) as caught:
            trend_direction(scores)
        assert "score" in str(caught.value)


# --------------------------------------------------------------------------
# Boundary value analysis.
# --------------------------------------------------------------------------


def test_the_smallest_sequence_with_a_direction():
    assert trend_direction([62, 63]) == RISING
    assert trend_direction([63, 62]) == FALLING
    assert trend_direction([62, 62]) == FLAT


def test_a_difference_of_one_point_is_a_direction():
    assert trend_direction([50, 51]) == RISING
    assert trend_direction([51, 50]) == FALLING


def test_the_boundary_of_the_volatility_threshold():
    # LARGE_CHANGE is 10, and the swing must exceed it rather than meet it
    assert LARGE_CHANGE == 10
    assert trend_direction([50, 60, 50]) == FLAT
    assert trend_direction([50, 61, 50]) == VOLATILE
    assert trend_direction([50, 40, 50]) == FLAT
    assert trend_direction([50, 39, 50]) == VOLATILE


def test_volatility_applies_only_when_the_ends_are_level():
    # a jagged sequence that ends higher is still RISING
    assert trend_direction([50, 90, 60]) == RISING
    assert trend_direction([60, 10, 50]) == FALLING


def test_the_extremes_of_the_valid_range():
    assert trend_direction([0, 100]) == RISING
    assert trend_direction([100, 0]) == FALLING
    assert trend_direction([0, 0]) == FLAT
    assert trend_direction([100, 100]) == FLAT
    assert trend_direction([0, 50, 0]) == VOLATILE
    assert trend_direction([100, 50, 100]) == VOLATILE


def test_a_single_score_at_each_extreme():
    assert trend_direction([0]) == SINGLE
    assert trend_direction([100]) == SINGLE


# --------------------------------------------------------------------------
# What it shares with compare_scores, and what it does not.
# --------------------------------------------------------------------------


def test_two_scores_agree_with_compare_scores_on_direction():
    from core.history import IMPROVED, MUCH_IMPROVED, REGRESSED, MUCH_REGRESSED
    from core.history import compare_scores

    rising = {IMPROVED, MUCH_IMPROVED}
    falling = {REGRESSED, MUCH_REGRESSED}
    for before, after in ((50, 51), (50, 90), (10, 11), (0, 100)):
        assert trend_direction([before, after]) == RISING
        assert compare_scores(before, after) in rising
    for before, after in ((51, 50), (90, 50), (11, 10), (100, 0)):
        assert trend_direction([before, after]) == FALLING
        assert compare_scores(before, after) in falling


def test_it_says_nothing_about_magnitude():
    # compare_scores separates a small move from a large one; this does not
    assert trend_direction([50, 51]) == trend_direction([50, 100]) == RISING


def test_a_long_steady_history():
    assert trend_direction([70] * 40) == FLAT


def test_a_long_history_with_one_spike():
    scores = [70] * 20 + [95] + [70] * 20
    assert trend_direction(scores) == VOLATILE


def test_the_input_is_not_modified():
    scores = [62, 90, 62]
    trend_direction(scores)
    assert scores == [62, 90, 62]
