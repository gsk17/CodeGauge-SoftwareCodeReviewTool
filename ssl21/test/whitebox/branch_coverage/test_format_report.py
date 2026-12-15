"""White-box tests for format_report - US38, Saaket (ssl21).

Technique: branch coverage.
Function under test: cli.formatter.format_report(report).

**The first function in the project with no arithmetic in any decision.**
Thirty stories of white-box work have been comparisons of integers against
limits; this one tests a reference against None, a string against "", and two
lists against empty.

    b1  report is None   -> ValueError
    b2  timestamp == ""  -> the placeholder instead of a date
    b3  report.records   -> a count instead of "none found"
    b4  report.issues    -> a count instead of "no issues found"

Four decisions, and b2, b3 and b4 are **mutually independent** - every one of
the eight combinations is a legitimate report. With b1 that is nine leaves, and
the table below is the whole program:

    test                    b1     b2     b3     b4
    none_rejected           TRUE   -      -      -
    full_report             FALSE  FALSE  TRUE   TRUE
    no_timestamp            FALSE  TRUE   TRUE   TRUE
    no_records              FALSE  FALSE  FALSE  TRUE
    no_issues               FALSE  FALSE  TRUE   FALSE
    no_records_no_issues    FALSE  FALSE  FALSE  FALSE
    no_timestamp_no_records FALSE  TRUE   FALSE  TRUE
    no_timestamp_no_issues  FALSE  TRUE   TRUE   FALSE
    empty_report            FALSE  TRUE   FALSE  FALSE

### What b3 and b4 do, and what they deliberately do not

They change the **text of one line each** and nothing else. They do not add a
line, remove a line, or change which lines follow. So the line count is the
same on all eight paths for a given number of records and issues, and the
suite's central claim - `lines = 8 + len(records) + len(issues)` - is a
property of the *control flow* rather than of any one path through it.

That is the opposite of how the obvious implementation behaves. Writing "no
issues" as its own line under the heading, or dropping the timestamp line when
there is no timestamp, makes the shape depend on the content. **Branch coverage
would be identical either way**, which is exactly why the invariant is asserted
separately below: covering b3 and b4 proves they run, not that they are
harmless.

### The two loops

One per record and one per issue, independent of each other and of every
decision, each appending exactly one line per item. Bounded at the project's
`k = 2`, which is enough here for the same reason it was enough at US33
`serialise_report`: two iterations show that the line is emitted once per item
and that `"\\n".join` puts no separator anywhere except between lines.

That makes US38 the seventh story to justify `k = 2` and the third to justify it
as *sufficient* rather than *necessary*.
"""

import pytest

from cli.formatter import format_report
from core.severity import MAJOR
from model.function_record import FunctionRecord
from model.issue import Issue
from model.review_report import ReviewReport

#: the fixed lines every path emits: header, file, timestamp, counts, score,
#: the two headings, and the footer rule
FIXED_LINES = 8


def _record(name="withdraw", start=12):
    return FunctionRecord(name, start, 20, 3, 2, 4, 1, 2, 1, 70, 0,
                          cc=5, rating="OK")


def _issue(line=12):
    return Issue("CC001", MAJOR, line, "cyclomatic complexity 14 exceeds limit 10")


def _report(records=None, issues=None, timestamp="2026-12-15T09:00:00"):
    return ReviewReport("a.py", 40, 8, 5, records or [], issues or [],
                        85, "B", timestamp=timestamp)


def test_b1_true_none_is_rejected():
    with pytest.raises(ValueError) as caught:
        format_report(None)
    assert "report" in str(caught.value)


def test_all_decisions_false_a_full_report():
    text = format_report(_report([_record()], [_issue()]))
    assert "2026-12-15T09:00:00" in text
    assert "withdraw" in text
    assert "CC001" in text


def test_b2_true_no_timestamp():
    text = format_report(_report([_record()], [_issue()], timestamp=""))
    assert "not recorded" in text
    assert "withdraw" in text


def test_b3_true_no_records():
    text = format_report(_report([], [_issue()]))
    assert "none found" in text
    assert "CC001" in text


def test_b4_true_no_issues():
    text = format_report(_report([_record()], []))
    assert "no issues found" in text
    assert "withdraw" in text


def test_b3_and_b4_true_nothing_under_either_heading():
    text = format_report(_report([], []))
    assert "none found" in text
    assert "no issues found" in text


def test_b2_and_b3_true():
    text = format_report(_report([], [_issue()], timestamp=""))
    assert "not recorded" in text
    assert "none found" in text


def test_b2_and_b4_true():
    text = format_report(_report([_record()], [], timestamp=""))
    assert "not recorded" in text
    assert "no issues found" in text


def test_every_decision_true_an_empty_report():
    text = format_report(_report([], [], timestamp=""))
    assert "not recorded" in text
    assert "none found" in text
    assert "no issues found" in text
    assert "a.py" in text


# --------------------------------------------------------------------------
# What branch coverage cannot see: the line-count invariant.
# --------------------------------------------------------------------------


def test_the_line_count_is_fixed_on_every_one_of_the_eight_paths():
    for timestamp in ("", "2026-12-15T09:00:00"):
        for records in ([], [_record()], [_record("a", 1), _record("b", 9)]):
            for issues in ([], [_issue()], [_issue(1), _issue(9)]):
                report = _report(records, issues, timestamp)
                lines = format_report(report).splitlines()
                assert len(lines) == FIXED_LINES + len(records) + len(issues)


def test_the_empty_headings_do_not_cost_a_line():
    # the fault branch coverage would miss: "no issues found" as its own line
    with_issue = len(format_report(_report([], [_issue()])).splitlines())
    without = len(format_report(_report([], [])).splitlines())
    assert with_issue - without == 1


def test_the_absent_timestamp_does_not_cost_a_line():
    with_stamp = len(format_report(_report([], [])).splitlines())
    without = len(format_report(_report([], [], timestamp="")).splitlines())
    assert with_stamp == without


# --------------------------------------------------------------------------
# The loops, at k = 2.
# --------------------------------------------------------------------------


def test_one_line_per_record_at_two_records():
    records = [_record("alpha", 1), _record("beta", 30)]
    lines = format_report(_report(records, [])).splitlines()
    named = [line for line in lines if "alpha" in line or "beta" in line]
    assert len(named) == 2
    assert lines.index(named[0]) + 1 == lines.index(named[1])


def test_one_line_per_issue_at_two_issues():
    issues = [_issue(5), _issue(40)]
    lines = format_report(_report([], issues)).splitlines()
    carrying = [line for line in lines if "CC001" in line]
    assert len(carrying) == 2
    assert lines.index(carrying[0]) + 1 == lines.index(carrying[1])


def test_the_two_loops_do_not_interleave():
    text = format_report(_report([_record("alpha", 1)], [_issue()]))
    assert text.index("alpha") < text.index("CC001")


def test_nothing_is_truncated_at_any_width():
    # the column widths are lower bounds, not limits
    name = "a_function_name_far_wider_than_the_column_it_is_printed_in"
    message = "a message far wider than anything the layout reserves for it, " \
              "repeated: " * 4
    text = format_report(_report([_record(name, 1)],
                                 [Issue("LINE001", MAJOR, 7, message)]))
    assert name in text
    assert message in text
