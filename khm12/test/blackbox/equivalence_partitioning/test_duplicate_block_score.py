"""Black-box tests for duplicate_block_score - US17, Kasam (khm12).

Technique: equivalence partitioning with boundary value analysis.
Function under test: core.complexity.duplicate_block_score(duplicate_lines,
total_lines).

Expresses duplication as a whole-number percentage, so that `rule_duplication`
(US25) has a figure to compare against `duplicate_limit`.

    R1  no duplication            (0, 100)   -> 0
    R2  a quarter duplicated      (25, 100)  -> 25
    R3  entirely duplicated       (100, 100) -> 100
    R4  a fraction that floors    (1, 3)     -> 33, not 34
    R5  an empty function         (0, 0)     -> 0, not an error
    R6  more duplicates than lines (10, 5)   -> ValueError
    R7  duplicate_lines negative             -> ValueError
    R8  total_lines negative                 -> ValueError

### The decisions taken today

**The function takes two counts, not two blocks of text.** `core/scanner.py` is
the only module in this project that reads characters, and
`FunctionRecord.duplicate_lines` has existed since Sprint 0 as the integer the
scanner produces. So the comparison that identifies duplicate lines belongs to
the scanner, and this function converts a count into a percentage. Taking text
here would put character handling in `core/complexity.py` and break the
property that makes every graded function in this module analysable by hand.

**An empty function returns 0 rather than raising.** `(0, 0)` gives a
denominator of zero, and the obvious implementation raises
`ZeroDivisionError` - a crash rather than a measurement. A function with no
lines contains no duplication, so 0 is the honest answer and the caller is not
made to special-case it. This is the same decision `comment_ratio_percent` took
at US04 for the same reason.

**The result is floored.** 1 duplicate line in 3 is 33.33%, reported as 33.
**This is the fifth function in the project to floor a derived measure**, after
`comment_ratio_percent`, the `classify_severity` bands, `depth_from_indent` and
`parameter_count_rating`. The argument is unchanged: a derived measure must
never overstate what it measured, because over-reporting invents a finding
while under-reporting merely misses one. Flooring also keeps 100 meaningful -
it means every line is duplicated and nothing else.

**More duplicates than lines is rejected, not clamped.** It cannot happen: a
duplicate line is one of the function's own lines. A caller producing it has a
counting bug, and clamping to 100 would hide it in a plausible-looking figure.
Same argument `Thresholds.validate` makes for rejecting a limit below 1.

### A note for the retrospective

This story was estimated at 8 points, and the shape it has turned out to need
is a validated floored division - the shape of `comment_ratio_percent`, which
is 3 points. The estimate was made at Sprint 0 planning poker when "duplication
expressed as a percentage" could have meant comparing blocks of text.

**Recorded here rather than argued now**, because the hours will say whether
the estimate or the design is the thing that was wrong, and the Sprint 2
retrospective is where that belongs. The four rules clustering at 0.83-0.90
h/point is the precedent: a shape repeated becomes cheap, and the estimate that
preceded the shape does not know that yet.
"""

import pytest

from core.complexity import duplicate_block_score


def test_r1_no_duplication():
    assert duplicate_block_score(0, 100) == 0


def test_r2_a_quarter_duplicated():
    assert duplicate_block_score(25, 100) == 25


def test_r3_entirely_duplicated():
    assert duplicate_block_score(100, 100) == 100


def test_r3_a_short_function_entirely_duplicated():
    # 100 does not require a round number of lines
    assert duplicate_block_score(3, 3) == 100
    assert duplicate_block_score(1, 1) == 100


def test_r4_a_fraction_floors_down():
    # 1 in 3 is 33.33%, reported as 33
    assert duplicate_block_score(1, 3) == 33
    # 2 in 3 is 66.67%, reported as 66 and never 67
    assert duplicate_block_score(2, 3) == 66


def test_r5_an_empty_function_scores_zero():
    # a denominator of zero is a measurement, not a crash
    assert duplicate_block_score(0, 0) == 0


def test_r6_more_duplicates_than_lines_is_rejected():
    with pytest.raises(ValueError) as caught:
        duplicate_block_score(10, 5)
    assert "duplicate_lines" in str(caught.value)


def test_r6_the_boundary_of_that_rejection():
    # equal is valid and means total duplication; one more is impossible
    assert duplicate_block_score(5, 5) == 100
    with pytest.raises(ValueError):
        duplicate_block_score(6, 5)


def test_r7_negative_duplicate_lines_is_rejected():
    with pytest.raises(ValueError) as caught:
        duplicate_block_score(-1, 100)
    assert "duplicate_lines" in str(caught.value)


def test_r8_negative_total_lines_is_rejected():
    with pytest.raises(ValueError) as caught:
        duplicate_block_score(0, -1)
    assert "total_lines" in str(caught.value)


def test_a_duplicate_count_with_no_lines_is_rejected():
    # (1, 0) is R6 at the smallest scale, and must not reach the division
    with pytest.raises(ValueError):
        duplicate_block_score(1, 0)


# --------------------------------------------------------------------------
# Boundary value analysis.
# --------------------------------------------------------------------------


def test_boundaries_at_zero():
    assert duplicate_block_score(0, 1) == 0
    assert duplicate_block_score(1, 1) == 100


def test_boundaries_at_one_hundred():
    assert duplicate_block_score(99, 100) == 99
    assert duplicate_block_score(100, 100) == 100


def test_the_smallest_non_zero_percentage():
    # 1 line in 100 is exactly 1%; 1 in 101 floors to 0
    assert duplicate_block_score(1, 100) == 1
    assert duplicate_block_score(1, 101) == 0


def test_the_boundary_around_the_default_limit():
    # the project's default duplicate_limit is 6, so 6 and 7 are the pair
    # rule_duplication will band either side of
    assert duplicate_block_score(6, 100) == 6
    assert duplicate_block_score(7, 100) == 7
    # and the smallest function that can produce exactly 6% is 50 lines
    assert duplicate_block_score(3, 50) == 6


def test_the_result_is_always_between_zero_and_one_hundred():
    for total in range(1, 40):
        for duplicates in range(0, total + 1):
            score = duplicate_block_score(duplicates, total)
            assert 0 <= score <= 100


def test_flooring_never_rounds_up_at_the_halfway_point():
    # the residues where flooring and rounding disagree most
    assert duplicate_block_score(1, 2) == 50        # exactly 50
    assert duplicate_block_score(1, 8) == 12        # 12.5, not 13
    assert duplicate_block_score(5, 8) == 62        # 62.5, not 63


def test_a_large_function_is_insensitive_to_one_duplicate_line():
    # the metric's resolution is the function's size, as in US04
    assert duplicate_block_score(0, 500) == 0
    assert duplicate_block_score(1, 500) == 0
    assert duplicate_block_score(5, 500) == 1
