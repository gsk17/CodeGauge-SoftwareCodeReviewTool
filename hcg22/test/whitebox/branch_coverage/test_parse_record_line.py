"""White-box tests for parse_record_line - US34, Harshita (hcg22).

Technique: branch coverage, inter-procedural by inlining `_is_count`.
Function under test: core.storage.parse_record_line(line).

Four decisions in the parser and two in its helper:

    b1  line is None                        -> ValueError
    b2  tag not in FIELD_COUNTS             -> None
    b3  len(fields) != FIELD_COUNTS[tag]    -> None
    b4  not _is_count(fields[position])     -> None        (inside a loop)
    b5  text == ""                          -> False       (in _is_count)
    b6  character not in _DIGITS            -> False       (in _is_count)

Five leaves in the parser, so five tests give full branch coverage - and b5 and
b6 need one more each, because they are two different reasons for the same b4
outcome:

    test                      b1  b2  b3  b4  b5  b6
    none_raises                T   -   -   -   -   -
    unknown_tag                F   T   -   -   -   -
    wrong_field_count          F   F   T   -   -   -
    empty_numeric_field        F   F   F   T   T   -
    non_digit_numeric_field    F   F   F   T   F   T
    a_valid_line               F   F   F   F   F   F

**b4 sits in a loop whose bound comes from a table, not from the input.**
`NUMERIC_FIELDS` gives four positions for REPORT, five for FUNC and one for
ISSUE, so an ISSUE line can never reach a second iteration of that loop while a
FUNC line always reaches five. The unrolling bound is therefore per-tag and
structural - see `symbolic_execution/test_parse_record_line.py` finding 1.

**b5 and b6 are the two routes to a rejected count**, and they are different
faults: an empty field is a missing value, a non-digit field is a wrong one.
Covering only one of them leaves the other outcome of `_is_count` unexercised
while the parser's own branch coverage looks complete. This is the same shape
as US23's disjunction, where one negated decision had two models.

**b3 is `!=` and not `<`.** Both a short line and a long one must be rejected,
and a long one is how an unescaped delimiter in a message arrives. The two
directions are separate tests below.
"""

import pytest

from core.storage import (
    DELIMITER,
    FIELD_COUNTS,
    NUMERIC_FIELDS,
    TAG_FUNC,
    TAG_ISSUE,
    TAG_REPORT,
    parse_record_line,
)

VALID_REPORT = "REPORT|a.py|40|8|5|85|B|2026-12-04T09:00:00"
VALID_FUNC = "FUNC|withdraw|12|20|3|2|5|OK"
VALID_ISSUE = "ISSUE|CC001|MAJOR|12|cyclomatic complexity 14 exceeds limit 10"


def test_b1_true_none_raises():
    # b1 TRUE - the only leaf that raises
    with pytest.raises(ValueError) as caught:
        parse_record_line(None)
    assert "line" in str(caught.value)


def test_b2_true_an_unknown_tag():
    # b1 FALSE, b2 TRUE
    assert parse_record_line("SUMMARY|a|1|2|3|4|5|6") is None


def test_b2_true_an_empty_line():
    # splitting "" gives [""], and "" is not a tag
    assert parse_record_line("") is None


def test_b3_true_too_few_fields():
    # b1 FALSE, b2 FALSE, b3 TRUE
    assert parse_record_line("FUNC|withdraw|12|20|3|2|5") is None


def test_b3_true_too_many_fields():
    # the other direction, and the reason b3 is != rather than <
    assert parse_record_line(VALID_FUNC + "|extra") is None


def test_b4_true_by_b5_an_empty_numeric_field():
    # b4 TRUE because _is_count returned False at its first decision
    assert parse_record_line("FUNC|withdraw||20|3|2|5|OK") is None


def test_b4_true_by_b6_a_non_digit_numeric_field():
    # b4 TRUE because _is_count walked into a character that is not a digit
    assert parse_record_line("FUNC|withdraw|12|20|3|2|five|OK") is None


def test_all_decisions_false_a_valid_line():
    tag, values = parse_record_line(VALID_FUNC)
    assert tag == TAG_FUNC
    assert values == ("withdraw", 12, 20, 3, 2, 5, "OK")


def test_b4_false_for_every_tag():
    # the loop completes without rejecting, at each of its three bounds
    for line, tag in ((VALID_REPORT, TAG_REPORT), (VALID_FUNC, TAG_FUNC),
                      (VALID_ISSUE, TAG_ISSUE)):
        parsed = parse_record_line(line)
        assert parsed is not None
        assert parsed[0] == tag


def test_the_loop_bound_differs_per_tag():
    # ISSUE reaches one iteration, REPORT four, FUNC five
    assert len(NUMERIC_FIELDS[TAG_ISSUE]) == 1
    assert len(NUMERIC_FIELDS[TAG_REPORT]) == 4
    assert len(NUMERIC_FIELDS[TAG_FUNC]) == 5


def test_b4_at_each_position_of_each_tag():
    # every iteration of the loop can reject, not only the first
    for line in (VALID_REPORT, VALID_FUNC, VALID_ISSUE):
        fields = line.split(DELIMITER)
        for position in NUMERIC_FIELDS[fields[0]]:
            damaged = list(fields)
            damaged[position] = "x"
            assert parse_record_line(DELIMITER.join(damaged)) is None


def test_b6_false_at_every_character_of_a_long_count():
    # _is_count's loop completes for a multi-digit field
    assert parse_record_line("ISSUE|CC001|MAJOR|123456|m") is not None
    assert parse_record_line("ISSUE|CC001|MAJOR|12345x|m") is None


def test_a_text_field_is_never_checked_by_is_count():
    # b4 is not reached for positions outside NUMERIC_FIELDS
    assert parse_record_line("FUNC|12345|12|20|3|2|5|OK") is not None
    assert parse_record_line("FUNC|withdraw|12|20|3|2|5|NOT_A_RATING") is not None


def test_the_field_counts_table_matches_the_serialiser():
    assert FIELD_COUNTS == {TAG_REPORT: 8, TAG_FUNC: 8, TAG_ISSUE: 5}
