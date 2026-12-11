"""Black-box tests for format_report - US38, Saaket (ssl21).

Technique: random testing against invariants.
Function under test: cli.formatter.format_report(report).

No expected text is written out by hand. Reports are generated randomly and the
tests assert properties the rendering must satisfy whatever it contains. The
seed is fixed so a failure replays exactly.

**The oracle here is weaker than in any other story**, and that is worth
stating rather than hiding. For a function returning a number there is an exact
answer to check; for one returning prose there is not, so these tests check
**completeness and structure** instead:

    every value in the report appears somewhere in the text
    the line count grows with the report, by a fixed shape
    no line is unbounded in length
    nothing is printed

The strongest invariant is the **containment property**: for every report,
every file name, number, severity, code, message and rating in it is a
substring of the output. It is sharp against the commonest formatting defect -
a field forgotten in one branch of the layout - and it is blind to the second
commonest, a field rendered in the wrong place. The second is a human's job.

The second invariant is the **line-shape identity**: the output has one line
per function and one per issue, plus a fixed header and footer. It is the
counterpart to US33's line-count identity and it fails the same way, in both
directions.
"""

import contextlib
import io
import random

import pytest

from cli.formatter import format_report
from core.severity import CRITICAL, INFO, MAJOR, MINOR
from model.function_record import FunctionRecord
from model.issue import Issue
from model.review_report import ReviewReport

SEED = 20261211
TRIALS = 200

SEVERITIES = (CRITICAL, MAJOR, MINOR, INFO)
CODES = ("CC001", "NEST001", "PAR001", "LEN001", "DOC001", "LINE001")
GRADES = ("A", "B", "C", "D", "E", "F")
NAMES = ("withdraw", "deposit", "scan_file", "x", "a_very_long_function_name")
RATINGS = ("OK", "COMPLEX", "SEVERE")


def _record(rng):
    return FunctionRecord(
        rng.choice(NAMES), rng.randint(1, 5000), rng.randint(0, 400),
        rng.randint(0, 12), rng.randint(0, 9), rng.randint(0, 30),
        rng.randint(0, 20), rng.randint(0, 50), rng.randint(0, 50),
        rng.randint(0, 300), rng.randint(0, 100),
        cc=rng.randint(1, 40), rating=rng.choice(RATINGS))


def _issue(rng):
    return Issue(rng.choice(CODES), rng.choice(SEVERITIES), rng.randint(1, 5000),
                 "%d exceeds limit %d" % (rng.randint(1, 500), rng.randint(1, 100)))


def _report(rng, max_records=5, max_issues=5):
    return ReviewReport(
        rng.choice(("a.py", "core/scanner.py", "x.py")),
        rng.randint(0, 2000), rng.randint(0, 500), rng.randint(0, 500),
        [_record(rng) for _ in range(rng.randint(0, max_records))],
        [_issue(rng) for _ in range(rng.randint(0, max_issues))],
        rng.randint(0, 100), rng.choice(GRADES),
        timestamp=rng.choice(("", "2026-12-11T09:00:00")))


def test_the_output_is_always_a_non_empty_string():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        text = format_report(_report(rng))
        assert isinstance(text, str)
        assert text.strip() != ""


def test_the_file_name_always_appears():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        report = _report(rng)
        assert report.file_name in format_report(report)


def test_the_score_and_grade_always_appear():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        report = _report(rng)
        text = format_report(report)
        assert str(report.score) in text
        assert report.grade in text


def test_every_function_name_always_appears():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        report = _report(rng)
        text = format_report(report)
        for record in report.records:
            assert record.name in text


def test_every_issue_message_always_appears():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        report = _report(rng)
        text = format_report(report)
        for issue in report.issues:
            assert issue.message in text
            assert issue.code in text
            assert issue.severity in text


def test_every_rating_word_appears_for_its_function():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        report = _report(rng)
        text = format_report(report)
        for record in report.records:
            assert record.rating in text


def test_the_line_shape_identity():
    # one line per function, one per issue, plus a fixed header and footer
    rng = random.Random(SEED)
    baseline = None
    for _ in range(TRIALS):
        report = _report(rng)
        lines = len(format_report(report).splitlines())
        fixed = lines - len(report.records) - len(report.issues)
        if baseline is None:
            baseline = fixed
        assert fixed == baseline


def test_the_output_grows_with_the_report():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        small = _report(rng, 0, 0)
        large = ReviewReport(small.file_name, small.code_lines,
                             small.comment_lines, small.blank_lines,
                             [_record(rng) for _ in range(4)],
                             [_issue(rng) for _ in range(4)],
                             small.score, small.grade)
        assert len(format_report(large).splitlines()) > \
            len(format_report(small).splitlines())


def test_no_line_is_absurdly_long():
    # a message can be long; a layout that pads to the longest value cannot
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        report = _report(rng)
        longest_message = max([len(i.message) for i in report.issues] or [0])
        for line in format_report(report).splitlines():
            assert len(line) <= longest_message + 200


def test_there_is_never_a_trailing_newline():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        assert not format_report(_report(rng)).endswith("\n")


def test_no_blank_line_ever_ends_the_output():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        lines = format_report(_report(rng)).splitlines()
        assert lines[-1].strip() != ""


def test_formatting_twice_gives_the_same_text():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        report = _report(rng)
        assert format_report(report) == format_report(report)


def test_the_input_report_is_never_modified():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        report = _report(rng)
        before = (report.score, report.grade, len(report.records),
                  len(report.issues), report.timestamp)
        format_report(report)
        after = (report.score, report.grade, len(report.records),
                 len(report.issues), report.timestamp)
        assert before == after


def test_nothing_is_ever_printed():
    rng = random.Random(SEED)
    captured = io.StringIO()
    with contextlib.redirect_stdout(captured):
        for _ in range(TRIALS):
            format_report(_report(rng))
    assert captured.getvalue() == ""


def test_none_is_always_rejected():
    for _ in range(5):
        with pytest.raises(ValueError):
            format_report(None)


def test_a_large_report_scales():
    rng = random.Random(SEED)
    report = ReviewReport("big.py", 5000, 400, 300,
                          [_record(rng) for _ in range(200)],
                          [_issue(rng) for _ in range(200)], 12, "F")
    lines = format_report(report).splitlines()
    assert len(lines) >= 400
