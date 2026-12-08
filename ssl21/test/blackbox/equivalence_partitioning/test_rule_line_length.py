"""Black-box tests for rule_line_length - US24, Saaket (ssl21).

Technique: equivalence partitioning with boundary value analysis.
Function under test: core.rules.rule_line_length(length, limit, line).

**The sixth rule, and the first in two stories to add nothing new.** US23
`rule_comment_ratio` had to mirror its measurement because it compares against
a floor; this one is a ceiling rule like the first four, so the contract US22
wrote into the module applies unchanged.

    R1  well within the limit   (40, 100, 7)   -> None
    R2  exactly on the limit    (100, 100, 7)  -> None
    R3  one character over      (101, 100, 7)  -> Issue, MINOR
    R4  half again over         (150, 100, 7)  -> Issue, MINOR
    R5  approaching twice over  (190, 100, 7)  -> Issue, MAJOR
    R6  twice the limit or more (200, 100, 7)  -> Issue, CRITICAL
    R7  a zero-length line      (0, 100, 7)    -> None
    R8  length negative                        -> ValueError
    R9  limit below 1                          -> ValueError

### What it measures, and what it does not

The **longest line in a function**, which `scan_file` records as
`FunctionRecord.longest_line`. So one issue per function, naming the line the
function starts at - not one issue per over-long line.

That is a deliberate narrowing and it costs something: a function with forty
over-long lines and one with a single over-long line produce the same finding.
The alternative is a `FunctionRecord` carrying a list of offending line
numbers, which makes every downstream function take a list where it currently
takes an integer. **The project's design principle is that everything after the
scanner works on integers**, and keeping it is worth more than the precision.

Recorded here because a reader of the report will reasonably assume `LINE001`
means "a line is too long" and not "the longest line is too long", and those
differ when they go looking for it.

### R7 is the partition worth arguing about

A zero-length line is a blank line, and a blank line is never too long. The
rule returns `None`, as `rule_length` does for a zero-line function. Neither
rule reports the absence of something it exists to measure too much of - the
same division of labour US15 and US21 settled, where the rule reports one thing
and a rating describes the spectrum.

### No new severity logic

R3 to R6 are severity partitions, not rule partitions: all four take the same
path through `rule_line_length` and differ only inside `classify_severity`. The
test at the bottom asserts that all six rules band identically for identical
numbers while carrying six distinct codes - **the only test that would fail if
this one re-implemented the bands.**
"""

import pytest

from core.rules import (
    CODE_COMMENTS,
    CODE_COMPLEXITY,
    CODE_LENGTH,
    CODE_LINE_LENGTH,
    CODE_NESTING,
    CODE_PARAMS,
    rule_complexity,
    rule_length,
    rule_line_length,
    rule_nesting,
    rule_params,
)
from core.severity import CRITICAL, INFO, MAJOR, MINOR


def test_r1_well_within_the_limit():
    assert rule_line_length(40, 100, 7) is None


def test_r2_exactly_on_the_limit_is_acceptable():
    assert rule_line_length(100, 100, 7) is None


def test_r3_one_character_over_raises_a_minor_issue():
    issue = rule_line_length(101, 100, 7)
    assert issue is not None
    assert issue.code == CODE_LINE_LENGTH
    assert issue.severity == MINOR
    assert issue.line == 7


def test_r4_half_again_over_is_still_minor():
    # MINOR runs to limit + limit // 2, which is 150 here
    assert rule_line_length(150, 100, 7).severity == MINOR


def test_r5_approaching_twice_over_is_major():
    assert rule_line_length(151, 100, 7).severity == MAJOR
    assert rule_line_length(199, 100, 7).severity == MAJOR


def test_r6_twice_the_limit_or_more_is_critical():
    assert rule_line_length(200, 100, 7).severity == CRITICAL
    assert rule_line_length(900, 100, 7).severity == CRITICAL


def test_r7_a_blank_line_is_not_too_long():
    assert rule_line_length(0, 100, 7) is None


def test_r8_a_negative_length_is_rejected():
    with pytest.raises(ValueError) as caught:
        rule_line_length(-1, 100, 7)
    assert "length" in str(caught.value)


def test_r9_a_limit_below_one_is_rejected():
    with pytest.raises(ValueError) as caught:
        rule_line_length(120, 0, 7)
    assert "limit" in str(caught.value)


def test_the_message_names_both_numbers():
    message = rule_line_length(140, 100, 7).message
    assert "140" in message
    assert "100" in message


def test_the_line_number_is_carried_through_untouched():
    assert rule_line_length(140, 100, 1).line == 1
    assert rule_line_length(140, 100, 2048).line == 2048


# --------------------------------------------------------------------------
# Boundary value analysis, at the default line_length_limit of 100.
# --------------------------------------------------------------------------


def test_boundaries_around_the_limit():
    assert rule_line_length(99, 100, 7) is None
    assert rule_line_length(100, 100, 7) is None      # on it
    assert rule_line_length(101, 100, 7) is not None  # the first finding


def test_boundaries_between_minor_and_major():
    assert rule_line_length(150, 100, 7).severity == MINOR
    assert rule_line_length(151, 100, 7).severity == MAJOR


def test_boundaries_between_major_and_critical():
    assert rule_line_length(199, 100, 7).severity == MAJOR
    assert rule_line_length(200, 100, 7).severity == CRITICAL


def test_this_rule_can_never_emit_info():
    # reaching classify_severity requires length > limit; INFO requires
    # length <= limit. Proved for the shape at US22.
    for length in range(101, 400):
        assert rule_line_length(length, 100, 7).severity != INFO


# --------------------------------------------------------------------------
# The rule shape, now in its sixth instance.
# --------------------------------------------------------------------------


def test_all_six_codes_are_distinct():
    codes = {CODE_COMPLEXITY, CODE_NESTING, CODE_PARAMS, CODE_LENGTH,
             CODE_COMMENTS, CODE_LINE_LENGTH}
    assert len(codes) == 6


def test_the_five_ceiling_rules_band_identically():
    # The only test that would fail if any one of them re-implemented the
    # bands. rule_comment_ratio is excluded: it compares against a floor and
    # mirrors its measurement, so it is tested against these through the
    # mirror in its own suite.
    for limit in range(1, 9):
        for measurement in range(limit + 1, limit * 3 + 4):
            severities = {
                rule_line_length(measurement, limit, 7).severity,
                rule_length(measurement, limit, 7).severity,
                rule_params(measurement, limit, 7).severity,
                rule_nesting(measurement, limit, 7).severity,
                rule_complexity(measurement, limit, 7).severity,
            }
            assert len(severities) == 1


def test_the_five_ceiling_rules_agree_on_the_clean_case():
    for limit in range(1, 9):
        for measurement in range(0, limit + 1):
            assert rule_line_length(measurement, limit, 7) is None
            assert rule_length(measurement, limit, 7) is None
            assert rule_params(measurement, limit, 7) is None
            assert rule_nesting(measurement, limit, 7) is None
            assert rule_complexity(measurement, limit, 7) is None
