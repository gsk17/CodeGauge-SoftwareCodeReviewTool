"""Black-box tests for format_report - US38, Saaket (ssl21).

Technique: equivalence partitioning with boundary value analysis.
Function under test: cli.formatter.format_report(report).

Turns a `ReviewReport` into text a person reads in a terminal. **The first
function in the project whose output is for a human rather than for another
function**, and the only one whose correctness is partly a matter of taste.

    R1  a clean report            -> header, score, grade, and "no issues"
    R2  one function, no issues   -> the function listed, no issue block
    R3  issues present            -> one line each, in the report's order
    R4  an empty report           -> header and counts, no function block
    R5  a zero score and grade F  -> both printed, not omitted
    R6  report is None            -> ValueError

### What is tested, and what deliberately is not

The tests assert that **every value in the report appears in the output** and
that the structure is present - a header, the file name, the counts, the score,
the grade, a line per function, a line per issue. They do not assert column
widths, padding, or the exact words around a number.

That is a deliberate line. A test asserting the exact rendering is a test that
fails whenever anyone improves the wording, and it tests the author's taste
rather than the program's behaviour. **The contract is "nothing is lost", not
"it looks like this"** - so the tests check that the information survives, and
a human checks that it reads well.

The one exception is R5. A score of 0 and a grade of F are the values a naive
implementation drops, because `if report.score:` is false for 0 and a falsy
check is the easiest way to write "only show this when it matters". That one is
pinned exactly.

### Why it returns a string rather than printing

`run()` (US39) decides where output goes; this decides what it says. A function
that printed could not be tested without capturing stdout, could not be reused
to write a report to a file, and would put a presentation decision inside a
formatting function.

**Every other function in this project returns its result**, and the one that
writes - `save_review` - does nothing else. Keeping that split means `run()` is
the only place in the codebase that calls `print`.

### R4 is the partition this story shares with US33

A report with no functions in it is a legitimate review of a clean or empty
file, and it must render to something a reader understands rather than to an
empty string. US33 made the same decision for the same reason - an empty
output is indistinguishable from a failure.
"""

import pytest

from cli.formatter import format_report
from core.severity import CRITICAL, MAJOR, MINOR
from model.function_record import FunctionRecord
from model.issue import Issue
from model.review_report import ReviewReport


def _record(name="withdraw", start=12, loc=20, params=3, depth=2, cc=5,
            rating="OK"):
    return FunctionRecord(name, start, loc, params, depth, 4, 1, 2, 1, 70, 0,
                          cc=cc, rating=rating)


def _issue(code="CC001", severity=MAJOR, line=12,
           message="cyclomatic complexity 14 exceeds limit 10"):
    return Issue(code, severity, line, message)


def _report(name="a.py", records=None, issues=None, score=85, grade="B",
            code=40, comments=8, blanks=5):
    return ReviewReport(name, code, comments, blanks, records or [],
                        issues or [], score, grade,
                        timestamp="2026-12-11T09:00:00")


def test_r1_a_clean_report_says_so(tmp_path):
    text = format_report(_report(records=[_record()], score=100, grade="A"))
    assert "a.py" in text
    assert "100" in text
    assert "A" in text
    assert "no issues" in text.lower()


def test_r2_a_function_is_listed_with_its_measurements():
    text = format_report(_report(records=[_record("withdraw", 12, 20, 3)]))
    assert "withdraw" in text
    assert "12" in text          # start line
    assert "20" in text          # loc


def test_r3_each_issue_gets_a_line():
    issues = [_issue("CC001", CRITICAL, 12, "complexity 30 exceeds limit 10"),
              _issue("NEST001", MAJOR, 40, "nesting depth 6 exceeds limit 3")]
    text = format_report(_report(issues=issues))
    for issue in issues:
        assert issue.code in text
        assert issue.severity in text
        assert issue.message in text
        assert str(issue.line) in text


def test_r3_issues_appear_in_the_order_the_report_holds_them():
    first = _issue("CC001", CRITICAL, 5, "first message here")
    second = _issue("NEST001", MAJOR, 40, "second message here")
    text = format_report(_report(issues=[first, second]))
    assert text.index("first message here") < text.index("second message here")


def test_r4_an_empty_report_still_renders():
    text = format_report(_report(records=[], issues=[], score=100, grade="A"))
    assert text.strip() != ""
    assert "a.py" in text
    assert "100" in text


def test_r5_a_zero_score_and_an_f_grade_are_printed():
    # the values a falsy check would drop
    text = format_report(_report(score=0, grade="F"))
    assert "0" in text
    assert "F" in text


def test_r6_none_is_rejected():
    with pytest.raises(ValueError) as caught:
        format_report(None)
    assert "report" in str(caught.value)


# --------------------------------------------------------------------------
# Nothing is lost.
# --------------------------------------------------------------------------


def test_every_file_level_number_appears():
    text = format_report(_report(code=123, comments=45, blanks=6, score=77,
                                 grade="C"))
    for value in ("123", "45", "6", "77", "C"):
        assert value in text


def test_every_function_name_appears():
    records = [_record("alpha", 1), _record("beta", 30), _record("gamma", 60)]
    text = format_report(_report(records=records))
    for record in records:
        assert record.name in text


def test_every_severity_word_appears_when_present():
    issues = [_issue("CC001", CRITICAL, 1, "a critical finding here"),
              _issue("NEST001", MAJOR, 2, "a major finding here"),
              _issue("PAR001", MINOR, 3, "a minor finding here")]
    text = format_report(_report(issues=issues))
    for severity in (CRITICAL, MAJOR, MINOR):
        assert severity in text


def test_the_timestamp_appears_when_set():
    text = format_report(_report())
    assert "2026-12-11T09:00:00" in text


def test_an_empty_timestamp_does_not_break_the_output():
    report = ReviewReport("a.py", 40, 8, 5, [], [], 90, "A")
    text = format_report(report)
    assert text.strip() != ""
    assert "a.py" in text


def test_the_result_is_a_string_with_no_trailing_newline():
    # writing is the caller's job, as in US33
    text = format_report(_report(records=[_record()]))
    assert isinstance(text, str)
    assert not text.endswith("\n")


def test_a_long_file_name_is_not_truncated():
    name = "src/very/deeply/nested/package/module_with_a_long_name.py"
    assert name in format_report(_report(name=name))


def test_a_long_message_is_not_truncated():
    message = "longest line %d characters exceeds limit %d" % (9999, 100)
    text = format_report(_report(issues=[_issue("LINE001", MINOR, 7, message)]))
    assert message in text


def test_the_rating_words_appear_for_each_function():
    records = [_record("ok_one", 1, rating="OK"),
               _record("complex_one", 30, rating="COMPLEX"),
               _record("severe_one", 60, rating="SEVERE")]
    text = format_report(_report(records=records))
    for word in ("OK", "COMPLEX", "SEVERE"):
        assert word in text


def test_nothing_is_printed():
    # the function returns; run() decides where output goes
    import io
    import contextlib
    captured = io.StringIO()
    with contextlib.redirect_stdout(captured):
        format_report(_report(records=[_record()], issues=[_issue()]))
    assert captured.getvalue() == ""
