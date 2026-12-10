"""White-box tests for save_review - US36a, Harshita (hcg22).

Technique: branch coverage, inter-procedural by inlining `serialise_report`.
Function under test: core.storage.save_review(report, path).

**The function with the fewest branches and the most behaviour**, and the two
facts are related. Its own body has no `if` at all:

    lines = serialise_report(report)       # b1, inlined: report is None
    with open(path, "a", encoding="utf-8") as handle:
        for line in lines:                 # b2: the write loop
            handle.write(line + "\\n")
    return len(lines)

So the decisions are:

    b1  report is None (inside serialise_report)  -> ValueError
    b2  the write loop runs / does not run        -> never zero; see below
    b3  open() succeeds / raises                  -> OSError

Four leaves:

    test                    b1     b2        b3
    none_rejected           TRUE   -         -
    missing_folder          FALSE  -         raises
    directory_path          FALSE  -         raises
    a_report_written        FALSE  >= 1      succeeds

**b2 has no zero-iteration case and cannot be given one.** `serialise_report`
returns at least the REPORT line for any report it accepts, so the loop always
runs at least once. That is US33's "never an empty list" decision reaching into
this function: an empty return there would have made an empty write here
indistinguishable from a failure, and the loop would have a branch nobody could
test meaningfully.

**b3 is not a branch in this code** - there is no `try`. `open` either returns
a handle or raises, and the exception propagates. That is deliberate: the menu
decides what to tell a user about an unwritable path, and swallowing the error
here would leave the caller with a return value of 0 and no way to tell a
failed write from an empty one. See
`symbolic_execution/test_save_review.py` finding 3.

**The order of the two statements is load-bearing**, and no branch expresses
it. `serialise_report` is called *before* `open`, so a rejected report leaves
no file behind - not even an empty one. Reversed, every `save_review(None, ...)`
would create a zero-byte `reviews.dat`. The test at the bottom pins it.
"""

import pytest

from core.severity import MAJOR
from core.storage import DELIMITER, TAG_FUNC, TAG_ISSUE, TAG_REPORT, save_review
from model.function_record import FunctionRecord
from model.issue import Issue
from model.review_report import ReviewReport


def _record(name="withdraw", start=12):
    return FunctionRecord(name, start, 20, 3, 2, 4, 1, 2, 1, 70, 0,
                          cc=5, rating="OK")


def _issue():
    return Issue("CC001", MAJOR, 12, "cyclomatic complexity 14 exceeds limit 10")


def _report(records=None, issues=None, name="a.py"):
    return ReviewReport(name, 40, 8, 5, records or [], issues or [], 85, "B")


def _lines(path):
    return path.read_text(encoding="utf-8").splitlines()


def test_b1_true_none_is_rejected(tmp_path):
    with pytest.raises(ValueError) as caught:
        save_review(None, str(tmp_path / "reviews.dat"))
    assert "report" in str(caught.value)


def test_b3_raises_a_missing_folder(tmp_path):
    with pytest.raises(OSError):
        save_review(_report(), str(tmp_path / "nope" / "reviews.dat"))


def test_b3_raises_a_directory_path(tmp_path):
    with pytest.raises(OSError):
        save_review(_report(), str(tmp_path))


def test_all_decisions_false_a_report_is_written(tmp_path):
    path = tmp_path / "reviews.dat"
    written = save_review(_report(records=[_record()], issues=[_issue()]),
                          str(path))
    assert written == 3
    assert [l.split(DELIMITER)[0] for l in _lines(path)] == [
        TAG_REPORT, TAG_FUNC, TAG_ISSUE]


def test_b2_always_runs_at_least_once(tmp_path):
    # the smallest report still writes its REPORT line
    path = tmp_path / "reviews.dat"
    assert save_review(_report(), str(path)) == 1
    assert len(_lines(path)) == 1


def test_b2_runs_once_per_line_for_every_shape(tmp_path):
    for index, (records, issues) in enumerate((
            ([], []), ([_record()], []), ([], [_issue()]),
            ([_record()] * 3, [_issue()] * 2))):
        path = tmp_path / ("shape%d.dat" % index)
        written = save_review(_report(records, issues), str(path))
        assert written == 1 + len(records) + len(issues)
        assert len(_lines(path)) == written


def test_the_validation_happens_before_the_file_is_opened(tmp_path):
    # the ordering no branch expresses: a rejected report leaves no file
    path = tmp_path / "reviews.dat"
    with pytest.raises(ValueError):
        save_review(None, str(path))
    assert not path.exists()


def test_an_open_failure_leaves_no_partial_write(tmp_path):
    # the folder does not exist, so nothing is created anywhere
    target = tmp_path / "nope" / "reviews.dat"
    with pytest.raises(OSError):
        save_review(_report(records=[_record()]), str(target))
    assert not target.exists()
    assert not target.parent.exists()


def test_the_loop_writes_the_same_lines_serialise_report_returned(tmp_path):
    from core.storage import serialise_report
    report = _report(records=[_record(), _record("beta", 40)],
                     issues=[_issue()])
    path = tmp_path / "reviews.dat"
    save_review(report, str(path))
    assert _lines(path) == serialise_report(report)


def test_append_mode_covers_create_and_extend_with_no_branch(tmp_path):
    # one call, two behaviours, and no decision in this function chooses
    path = tmp_path / "reviews.dat"
    assert not path.exists()
    save_review(_report(name="first.py"), str(path))      # creates
    save_review(_report(name="second.py"), str(path))     # extends
    lines = _lines(path)
    assert len(lines) == 2
    assert "first.py" in lines[0] and "second.py" in lines[1]
