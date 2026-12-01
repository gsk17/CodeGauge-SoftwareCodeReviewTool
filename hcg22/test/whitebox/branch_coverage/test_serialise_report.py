"""White-box tests for serialise_report - US33, Harshita (hcg22).

Technique: branch coverage.
Function under test: core.storage.serialise_report(report).

Three decisions, one on a value and two on collection sizes:

    b1  report is None            -> ValueError
    b2  the record loop is entered / exited
    b3  the issue loop is entered / exited

Four tests give full branch coverage:

    test                     b1     b2 entered   b3 entered
    none_rejected            TRUE   -            -
    empty_report             FALSE  FALSE        FALSE
    one_record               FALSE  TRUE         FALSE
    one_issue                FALSE  FALSE        TRUE

**b1 is the only decision taken on a value**, and the only one that can fail.
The other two are loop conditions, so what they partition is the *size* of two
collections rather than anything about their contents. No field of a report, no
record and no issue is ever compared, which means branch coverage here says
nothing whatever about whether the fields are serialised correctly - only about
whether the loops run.

That makes this the weakest function in the project for structural coverage and
the one most dependent on its black-box suite. The line-count identity in
`blackbox/random_testing/` is the property that actually constrains the
implementation; branch coverage constrains only its skeleton.

**The empty report is the partition the story exists for**, and it is also the
only input reaching the all-FALSE leaf. A clean file with no functions in it is
a legitimate review and must serialise to one parseable line rather than to an
empty list, because an empty list is indistinguishable from a failed write.

See `symbolic_execution/test_serialise_report.py` findings 2 and 3 for why the
line count is provable by construction and why bounding each loop at k = 2 is
sufficient here, where US02's loop needed the unrolling to find anything.
"""

import pytest

from core.storage import DELIMITER, TAG_FUNC, TAG_ISSUE, TAG_REPORT, serialise_report
from core.severity import MAJOR
from model.function_record import FunctionRecord
from model.issue import Issue
from model.review_report import ReviewReport


def _record(name="withdraw", start=12):
    return FunctionRecord(name, start, 20, 3, 2, 4, 1, 2, 1, 70, 0,
                          cc=5, rating="OK")


def _issue():
    return Issue("CC001", MAJOR, 12, "cyclomatic complexity 14 exceeds limit 10")


def _report(records=None, issues=None):
    return ReviewReport("a.py", 40, 8, 5, records or [], issues or [], 85, "B")


def test_b1_true_none_is_rejected():
    # b1 TRUE - neither loop is reached
    with pytest.raises(ValueError) as caught:
        serialise_report(None)
    assert "report" in str(caught.value)


def test_b1_false_both_loops_exit_immediately():
    # b1 FALSE, b2 FALSE, b3 FALSE - the empty report, and the only input
    # that reaches this leaf. One line, never an empty list.
    lines = serialise_report(_report())
    assert len(lines) == 1
    assert lines[0].startswith(TAG_REPORT + DELIMITER)


def test_b2_true_the_record_loop_is_entered():
    # b1 FALSE, b2 TRUE, b3 FALSE
    lines = serialise_report(_report(records=[_record()]))
    assert len(lines) == 2
    assert lines[1].startswith(TAG_FUNC + DELIMITER)


def test_b3_true_the_issue_loop_is_entered():
    # b1 FALSE, b2 FALSE, b3 TRUE - the two loops are independent, so the
    # issue loop runs whether or not the record loop did
    lines = serialise_report(_report(issues=[_issue()]))
    assert len(lines) == 2
    assert lines[1].startswith(TAG_ISSUE + DELIMITER)


def test_both_loops_entered():
    # not needed for branch coverage; included because it is the only case
    # that exercises the ordering between the two loops
    lines = serialise_report(_report(records=[_record()], issues=[_issue()]))
    assert [line.split(DELIMITER)[0] for line in lines] == [
        TAG_REPORT, TAG_FUNC, TAG_ISSUE]


def test_no_decision_is_taken_on_any_field_value():
    # Two reports whose every field differs take the same path and produce
    # the same number of lines. Pinned because it is the reason branch
    # coverage of this function is uninformative about correctness.
    first = ReviewReport("a.py", 1, 1, 1, [_record("alpha", 1)], [], 0, "F")
    second = ReviewReport("z/b.py", 999, 50, 50, [_record("omega", 900)], [],
                          100, "A")
    assert len(serialise_report(first)) == len(serialise_report(second)) == 2


def test_the_empty_report_is_never_an_empty_list():
    # an empty list would be indistinguishable from a failed write
    assert serialise_report(_report()) != []


def test_the_loops_cannot_interleave():
    # sequential loops, so every FUNC precedes every ISSUE whatever the counts
    records = [_record("a", 1), _record("b", 2), _record("c", 3)]
    issues = [_issue(), _issue()]
    tags = [l.split(DELIMITER)[0] for l in serialise_report(
        _report(records=records, issues=issues))]
    assert tags == [TAG_REPORT, TAG_FUNC, TAG_FUNC, TAG_FUNC,
                    TAG_ISSUE, TAG_ISSUE]
