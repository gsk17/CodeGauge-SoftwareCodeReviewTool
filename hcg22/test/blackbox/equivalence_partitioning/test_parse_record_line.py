"""Black-box tests for parse_record_line - US34, Harshita (hcg22).

Technique: equivalence partitioning with boundary value analysis.
Function under test: core.storage.parse_record_line(line).

The inverse of US33 `serialise_report`, one line at a time. Reads a stored line
back into a tag and a tuple of typed values, and **rejects a corrupt line
without raising**, so that one bad line does not destroy a history.

    R1  a REPORT line            -> (TAG_REPORT, 7 values)
    R2  a FUNC line              -> (TAG_FUNC, 7 values)
    R3  an ISSUE line            -> (TAG_ISSUE, 4 values)
    R4  an empty line            -> None
    R5  an unknown tag           -> None
    R6  too few fields           -> None
    R7  too many fields          -> None
    R8  a non-numeric number     -> None
    R9  a pipe inside a message  -> None
    R10 line is None             -> ValueError

### The decision: a corrupt line returns None, it does not raise

The story is "stored lines parsed back and **corrupt ones rejected so that one
bad line does not destroy my history**". Raising would make corruption fatal by
default: `load_history` (US36) would abort on the first bad line and the
remaining history would be unreachable. That is precisely the outcome the story
exists to prevent.

So rejection is a return value, and the caller skips what it cannot read.
`load_history` will count the rejected lines and report them, because silently
dropping data is almost as bad as refusing all of it - but that is US36's job,
and this function's contract is to answer "is this line readable, and if so what
does it say".

**R10 is the exception, and the distinction is the crux of the story.** A `None`
*line* is not corrupt data - there is no line. It means a caller passed
something it never read from a file, which is a programmer error, and a silent
`None` return would make it indistinguishable from a corrupt line that was
genuinely read. Data faults return `None`; caller faults raise. Every other
function in this project raises on bad input, and this one has to split the
difference.

### The return shape

A `(tag, values)` pair rather than a `ReviewReport` or a `FunctionRecord`,
because a single line is not a whole object: one REPORT line plus n FUNC lines
plus m ISSUE lines make a report, and assembling them is US36's work. Returning
a partially filled object here would mean inventing values for the fields this
line does not carry.

Numbers come back as `int`, not as text. That is the half of the round trip that
can fail - `str()` is total, `int()` is not - and it is why R8 exists.

### R9 - the US33 limitation, now enforced rather than described

`serialise_report` has no escaping, so a `|` inside an issue message produces a
line with six fields where ISSUE expects five. US33's suite asserts that this
happens and that no rule the project contains can produce such a message.

**This function is where that limitation becomes a rejection.** Such a line
fails the field count and returns `None`, so the damage is contained to one
line rather than corrupting the fields after it. That is the strongest argument
for the tagged format: a header declaring the counts would have made the same
input unreadable for the whole file.

The note for whoever writes US25 `rule_duplication` stands: a message
interpolating a function name would start producing lines that round-trip to
`None`, and nothing in `core/storage.py` would need to change for the data loss
to begin.
"""

import pytest

from core.severity import CRITICAL, MAJOR
from core.storage import (
    DELIMITER,
    TAG_FUNC,
    TAG_ISSUE,
    TAG_REPORT,
    parse_record_line,
    serialise_report,
)
from model.function_record import FunctionRecord
from model.issue import Issue
from model.review_report import ReviewReport


def _record(name="withdraw", start=12):
    return FunctionRecord(name, start, 20, 3, 2, 4, 1, 2, 1, 70, 0,
                          cc=5, rating="OK")


def _issue(message="cyclomatic complexity 14 exceeds limit 10"):
    return Issue("CC001", MAJOR, 12, message)


def _report(records=None, issues=None, **kwargs):
    return ReviewReport("a.py", 40, 8, 5, records or [], issues or [],
                        85, "B", **kwargs)


def test_r1_a_report_line():
    line = "REPORT|a.py|40|8|5|85|B|2026-12-02T09:00:00"
    tag, values = parse_record_line(line)
    assert tag == TAG_REPORT
    assert values == ("a.py", 40, 8, 5, 85, "B", "2026-12-02T09:00:00")


def test_r1_the_numbers_come_back_as_integers():
    _, values = parse_record_line("REPORT|a.py|40|8|5|85|B|")
    assert values[1:5] == (40, 8, 5, 85)
    for number in values[1:5]:
        assert isinstance(number, int)


def test_r2_a_func_line():
    line = "FUNC|withdraw|12|20|3|2|5|OK"
    tag, values = parse_record_line(line)
    assert tag == TAG_FUNC
    assert values == ("withdraw", 12, 20, 3, 2, 5, "OK")


def test_r3_an_issue_line():
    line = "ISSUE|CC001|MAJOR|12|cyclomatic complexity 14 exceeds limit 10"
    tag, values = parse_record_line(line)
    assert tag == TAG_ISSUE
    assert values == ("CC001", "MAJOR", 12,
                      "cyclomatic complexity 14 exceeds limit 10")


def test_r4_an_empty_line_is_rejected():
    assert parse_record_line("") is None


def test_r4_whitespace_only_is_rejected():
    assert parse_record_line("   ") is None


def test_r5_an_unknown_tag_is_rejected():
    for tag in ("SUMMARY", "report", "Report", "FUNCTION", "X", "0"):
        assert parse_record_line("%s|a|1|2|3|4|5|6" % tag) is None


def test_r6_too_few_fields_is_rejected():
    assert parse_record_line("REPORT|a.py|40|8|5|85|B") is None       # 7, needs 8
    assert parse_record_line("FUNC|withdraw|12|20|3|2|5") is None     # 7, needs 8
    assert parse_record_line("ISSUE|CC001|MAJOR|12") is None          # 4, needs 5
    assert parse_record_line("REPORT") is None                        # 1


def test_r7_too_many_fields_is_rejected():
    assert parse_record_line("REPORT|a.py|40|8|5|85|B||extra") is None
    assert parse_record_line("FUNC|withdraw|12|20|3|2|5|OK|extra") is None
    assert parse_record_line("ISSUE|CC001|MAJOR|12|msg|extra") is None


def test_r8_a_non_numeric_number_is_rejected():
    assert parse_record_line("REPORT|a.py|forty|8|5|85|B|") is None
    assert parse_record_line("FUNC|withdraw|12|20|3|2|five|OK") is None
    assert parse_record_line("ISSUE|CC001|MAJOR|twelve|msg") is None


def test_r8_an_empty_number_is_rejected():
    # an empty field is valid for the timestamp and not for a count
    assert parse_record_line("REPORT|a.py||8|5|85|B|") is None
    assert parse_record_line("FUNC|withdraw|12|20|3|2||OK") is None


def test_r8_a_float_is_rejected():
    # the format stores integers; 8.0 is not one
    assert parse_record_line("REPORT|a.py|40|8.0|5|85|B|") is None


def test_r9_a_pipe_inside_a_message_is_rejected():
    # the US33 limitation, contained to one line rather than corrupting the
    # fields after it
    report = _report(issues=[_issue("complexity 12 | limit 10")])
    line = serialise_report(report)[1]
    assert len(line.split(DELIMITER)) == 6
    assert parse_record_line(line) is None


def test_r10_none_raises_rather_than_returning_none():
    # a caller fault, not a data fault
    with pytest.raises(ValueError) as caught:
        parse_record_line(None)
    assert "line" in str(caught.value)


# --------------------------------------------------------------------------
# The round trip against US33 - the first thing this story had to assert.
# --------------------------------------------------------------------------


def test_the_round_trip_for_an_empty_report():
    report = _report()
    lines = serialise_report(report)
    assert len(lines) == 1
    tag, values = parse_record_line(lines[0])
    assert tag == TAG_REPORT
    assert values == ("a.py", 40, 8, 5, 85, "B", "")


def test_the_round_trip_recovers_every_record_field():
    record = _record("withdraw", 12)
    report = _report(records=[record])
    tag, values = parse_record_line(serialise_report(report)[1])
    assert tag == TAG_FUNC
    assert values == (record.name, record.start_line, record.loc,
                      record.param_count, record.max_depth,
                      record.cc, record.rating)


def test_the_round_trip_recovers_every_issue_field():
    issue = _issue()
    report = _report(issues=[issue])
    tag, values = parse_record_line(serialise_report(report)[1])
    assert tag == TAG_ISSUE
    assert values == (issue.code, issue.severity, issue.line, issue.message)


def test_the_round_trip_over_a_full_report():
    records = [_record("alpha", 1), _record("beta", 30)]
    issues = [Issue("CC001", CRITICAL, 1, "cyclomatic complexity 20 exceeds limit 10"),
              Issue("NEST001", MAJOR, 30, "nesting depth 6 exceeds limit 3")]
    report = _report(records=records, issues=issues,
                     timestamp="2026-12-02T09:00:00")
    lines = serialise_report(report)
    parsed = [parse_record_line(line) for line in lines]
    assert None not in parsed
    assert [tag for tag, _ in parsed] == [
        TAG_REPORT, TAG_FUNC, TAG_FUNC, TAG_ISSUE, TAG_ISSUE]


def test_an_empty_timestamp_survives_the_round_trip_as_an_empty_string():
    # the positional field US33 kept deliberately last
    _, values = parse_record_line(serialise_report(_report())[0])
    assert values[-1] == ""


def test_a_zero_score_and_an_f_grade_survive_the_round_trip():
    report = ReviewReport("bad.py", 500, 0, 0, [], [], 0, "F")
    _, values = parse_record_line(serialise_report(report)[0])
    assert values[4] == 0
    assert values[5] == "F"


def test_a_file_name_with_a_path_survives_the_round_trip():
    report = ReviewReport("src/core/scanner.py", 1, 1, 1, [], [], 90, "A")
    _, values = parse_record_line(serialise_report(report)[0])
    assert values[0] == "src/core/scanner.py"
