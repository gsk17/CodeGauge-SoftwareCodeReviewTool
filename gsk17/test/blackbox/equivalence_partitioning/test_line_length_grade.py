"""Black-box tests for line_length_grade - US06, Gunjan (gsk17).

Technique: equivalence partitioning with boundary value analysis.
Function under test: core.line_metrics.line_length_grade(length, limit).

Reinstated from the product backlog after the Sprint 2 review dropped it on 6
December. It is Gunjan's ninth function, and the reason it came back rather
than staying dropped is in `sprint-3-review.md` §7: the individual requirement
is nine functions per member, and the re-cut left three members at eight.

    R1  below the limit        (80, 100)   -> OK
    R2  exactly on the limit   (100, 100)  -> OK
    R3  just over              (101, 100)  -> LONG
    R4  half again over        (150, 100)  -> LONG
    R5  past half again        (151, 100)  -> VERY_LONG
    R6  at twice the limit     (200, 100)  -> EXTREME
    R7  a negative length                  -> ValueError
    R8  a limit below 1                    -> ValueError

### It grades, where `rule_line_length` reports

US24 already compares a length against a limit and raises an issue when it is
over. This one describes **the whole spectrum in one word**, including the part
US24 is silent about: a line within its limit has no issue and still has a
grade.

That is the same division of labour as US15 `function_length_rating` against
US21 `rule_length` - the rule reports a fault, the grade describes a
measurement. `ReviewReport.longest_line_grade` has carried the field since
Sprint 0 waiting for it.

### The bands are `classify_severity`'s bands, and the tests say so out loud

    OK        <= limit                     INFO
    LONG      <= limit + limit // 2        MINOR
    VERY_LONG <  2 * limit                 MAJOR
    EXTREME   >= 2 * limit                 CRITICAL

**The boundaries are identical.** Not similar - identical, down to the integer
truncation in `limit // 2`. So `line_length_grade` is `classify_severity` with
four different words, and the correspondence is asserted below rather than left
for a reader to notice.

Two reasons to pin it rather than to collapse the two functions into one. If
they ever diverge, that is either a deliberate decision someone should have to
make explicitly or a defect, and this test is what makes the difference
visible. And the duplication is itself a finding for the white-box work at
commit 3: the project has two functions with one body and no shared code,
which is worth being able to say with evidence.

### Why it is not simply a call to `classify_severity`

`core/line_metrics.py` depends on nothing in `core/severity.py` and the
dependency is one-way by design. More to the point, the two answer different
questions: a severity says how serious a finding is, and a grade says how long
a line is. Giving a clean line the severity `INFO` would put every line in the
file into the issue vocabulary, which is exactly the confusion US15's docstring
warned about when it refused to let `rule_length` describe a short function.
"""

import pytest

from core.line_metrics import (
    LENGTH_EXTREME,
    LENGTH_GRADE_OK,
    LENGTH_LONG,
    LENGTH_VERY_LONG,
    line_length_grade,
)
from core.severity import CRITICAL, INFO, MAJOR, MINOR, classify_severity

LIMIT = 100


def test_r1_below_the_limit():
    assert line_length_grade(80, LIMIT) == LENGTH_GRADE_OK


def test_r2_exactly_on_the_limit():
    assert line_length_grade(100, LIMIT) == LENGTH_GRADE_OK


def test_r3_just_over_the_limit():
    assert line_length_grade(101, LIMIT) == LENGTH_LONG


def test_r4_half_again_over():
    assert line_length_grade(150, LIMIT) == LENGTH_LONG


def test_r5_past_half_again():
    assert line_length_grade(151, LIMIT) == LENGTH_VERY_LONG


def test_r6_at_twice_the_limit():
    assert line_length_grade(200, LIMIT) == LENGTH_EXTREME


def test_r7_a_negative_length_is_rejected():
    with pytest.raises(ValueError) as caught:
        line_length_grade(-1, LIMIT)
    assert "length" in str(caught.value)


def test_r8_a_limit_below_one_is_rejected():
    with pytest.raises(ValueError) as caught:
        line_length_grade(120, 0)
    assert "limit" in str(caught.value)


# --------------------------------------------------------------------------
# Boundary value analysis at each of the three edges.
# --------------------------------------------------------------------------


def test_the_boundary_between_ok_and_long():
    assert line_length_grade(100, LIMIT) == LENGTH_GRADE_OK
    assert line_length_grade(101, LIMIT) == LENGTH_LONG


def test_the_boundary_between_long_and_very_long():
    assert line_length_grade(150, LIMIT) == LENGTH_LONG
    assert line_length_grade(151, LIMIT) == LENGTH_VERY_LONG


def test_the_boundary_between_very_long_and_extreme():
    assert line_length_grade(199, LIMIT) == LENGTH_VERY_LONG
    assert line_length_grade(200, LIMIT) == LENGTH_EXTREME


def test_a_length_of_zero_is_valid():
    # an empty line is zero characters, not an error
    assert line_length_grade(0, LIMIT) == LENGTH_GRADE_OK


def test_the_smallest_valid_limit():
    assert line_length_grade(1, 1) == LENGTH_GRADE_OK
    assert line_length_grade(2, 1) == LENGTH_EXTREME


def test_the_bands_that_collapse_at_a_small_limit():
    # at limit 1, LONG needs 1 < length <= 1, which no integer satisfies, and
    # VERY_LONG needs 1 < length < 2. Both are empty, exactly as the severity
    # bands are - the same arithmetic, so the same degeneracy.
    for length in range(0, 10):
        assert line_length_grade(length, 1) in (LENGTH_GRADE_OK, LENGTH_EXTREME)


def test_the_bands_at_a_limit_of_two():
    # MINOR's counterpart becomes reachable at 2: 2 + 2 // 2 == 3
    assert line_length_grade(3, 2) == LENGTH_LONG
    assert line_length_grade(4, 2) == LENGTH_EXTREME


# --------------------------------------------------------------------------
# The correspondence with classify_severity.
# --------------------------------------------------------------------------

#: the grade each severity band corresponds to, boundary for boundary
CORRESPONDENCE = {
    INFO: LENGTH_GRADE_OK,
    MINOR: LENGTH_LONG,
    MAJOR: LENGTH_VERY_LONG,
    CRITICAL: LENGTH_EXTREME,
}


def test_the_grade_agrees_with_the_severity_at_every_boundary():
    for limit in (1, 2, 3, 4, 10, 100):
        for length in range(0, 3 * limit + 3):
            expected = CORRESPONDENCE[classify_severity(length, limit)]
            assert line_length_grade(length, limit) == expected, (length, limit)


def test_the_two_reject_the_same_inputs():
    for length, limit in ((-1, 100), (-50, 1), (0, 0), (10, -3)):
        with pytest.raises(ValueError):
            line_length_grade(length, limit)
        with pytest.raises(ValueError):
            classify_severity(length, limit)


def test_the_four_grades_are_distinct_words():
    grades = (LENGTH_GRADE_OK, LENGTH_LONG, LENGTH_VERY_LONG, LENGTH_EXTREME)
    assert len(set(grades)) == 4
    for grade in grades:
        assert grade not in (INFO, MINOR, MAJOR, CRITICAL)
