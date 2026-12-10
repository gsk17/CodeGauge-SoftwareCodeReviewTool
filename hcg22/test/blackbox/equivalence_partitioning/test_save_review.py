"""Black-box tests for save_review - US36a, Harshita (hcg22).

Technique: equivalence partitioning with boundary value analysis.
Function under test: core.storage.save_review(report, path).

**The first function in the project to write a file.** US33 turned a report
into lines and US34 reads one line back; this appends those lines to
`reviews.dat` so a review survives restarting the tool.

    R1  a new file                 -> created, holding the report's lines
    R2  an existing file           -> appended, the earlier review intact
    R3  an empty report            -> one REPORT line written
    R4  several reviews in turn    -> every line present, in order
    R5  report is None             -> ValueError
    R6  path in a missing folder   -> OSError
    R7  path is a directory        -> OSError

### What it returns

The **number of lines appended**, which is `1 + len(records) + len(issues)` by
US33's line-count identity. A caller that wants to know the write succeeded has
a number to check, and `load_history` has something to compare against when it
reports how many lines it rejected.

Returning `None` would make a successful empty write indistinguishable from a
failure, which is the same confusion US33 avoided by refusing to return an
empty list for an empty report.

### Append, never overwrite

A history file is the point of the story, so the mode is append. **There is no
way to ask this function to replace a file**, and that is deliberate: a
truncating write with the wrong argument loses every past review, and nothing
in the backlog needs one. Deleting a history is the user's job in their own
shell.

### Where one review ends and the next begins

Reviews are concatenated with no separator. The structure is carried entirely
by the tags: **a `REPORT` line starts a new review**, and the `FUNC` and
`ISSUE` lines after it belong to it until the next `REPORT`.

That is why US33 chose a tag per line over a header declaring counts, and it is
the contract US36b `load_history` will read against. R4 pins it - after writing
three reviews, the file holds exactly three `REPORT` lines.

### Newlines

Each line is written followed by `\\n`, including the last. US33 returns lines
without terminators on purpose - *"writing the file is US36's job, not this
one's"* - so the terminator is added here and only here. A file written by this
function therefore always ends in a newline, which means appending to it never
joins two records onto one line.

**That is the invariant R2 exists for**, and it is the one thing a careless
implementation gets wrong: writing `"\\n".join(lines)` without a trailing
newline works perfectly until the second review is appended.
"""

import pytest

from core.severity import CRITICAL, MAJOR
from core.storage import DELIMITER, TAG_FUNC, TAG_ISSUE, TAG_REPORT, save_review
from model.function_record import FunctionRecord
from model.issue import Issue
from model.review_report import ReviewReport


def _record(name="withdraw", start=12):
    return FunctionRecord(name, start, 20, 3, 2, 4, 1, 2, 1, 70, 0,
                          cc=5, rating="OK")


def _issue(code="CC001", severity=MAJOR):
    return Issue(code, severity, 12, "cyclomatic complexity 14 exceeds limit 10")


def _report(file_name="a.py", records=None, issues=None, score=85, grade="B"):
    return ReviewReport(file_name, 40, 8, 5, records or [], issues or [],
                        score, grade)


def _lines(path):
    return path.read_text(encoding="utf-8").splitlines()


def test_r1_a_new_file_is_created(tmp_path):
    path = tmp_path / "reviews.dat"
    written = save_review(_report(records=[_record()]), str(path))
    assert path.exists()
    assert written == 2
    assert len(_lines(path)) == 2


def test_r2_an_existing_file_is_appended_not_replaced(tmp_path):
    path = tmp_path / "reviews.dat"
    save_review(_report("first.py"), str(path))
    save_review(_report("second.py"), str(path))
    lines = _lines(path)
    assert len(lines) == 2
    assert "first.py" in lines[0]
    assert "second.py" in lines[1]


def test_r3_an_empty_report_writes_one_line(tmp_path):
    path = tmp_path / "reviews.dat"
    assert save_review(_report(), str(path)) == 1
    assert len(_lines(path)) == 1
    assert _lines(path)[0].startswith(TAG_REPORT + DELIMITER)


def test_r4_several_reviews_keep_their_structure(tmp_path):
    path = tmp_path / "reviews.dat"
    for index in range(3):
        save_review(_report("f%d.py" % index,
                            records=[_record()], issues=[_issue()]),
                    str(path))
    tags = [line.split(DELIMITER)[0] for line in _lines(path)]
    assert tags == [TAG_REPORT, TAG_FUNC, TAG_ISSUE] * 3
    assert tags.count(TAG_REPORT) == 3


def test_r5_none_is_rejected(tmp_path):
    with pytest.raises(ValueError) as caught:
        save_review(None, str(tmp_path / "reviews.dat"))
    assert "report" in str(caught.value)


def test_r6_a_path_in_a_missing_folder_is_rejected(tmp_path):
    with pytest.raises(OSError):
        save_review(_report(), str(tmp_path / "no-such-folder" / "reviews.dat"))


def test_r7_a_directory_path_is_rejected(tmp_path):
    with pytest.raises(OSError):
        save_review(_report(), str(tmp_path))


def test_nothing_is_written_when_the_report_is_rejected(tmp_path):
    # the validation happens before the file is touched
    path = tmp_path / "reviews.dat"
    with pytest.raises(ValueError):
        save_review(None, str(path))
    assert not path.exists()


# --------------------------------------------------------------------------
# Boundary value analysis - the newline, and the join it protects.
# --------------------------------------------------------------------------


def test_the_file_always_ends_in_a_newline(tmp_path):
    path = tmp_path / "reviews.dat"
    save_review(_report(), str(path))
    assert path.read_text(encoding="utf-8").endswith("\n")


def test_appending_never_joins_two_records_onto_one_line(tmp_path):
    # the invariant the trailing newline exists for
    path = tmp_path / "reviews.dat"
    for index in range(4):
        save_review(_report("f%d.py" % index), str(path))
    lines = _lines(path)
    assert len(lines) == 4
    for line in lines:
        assert line.count(TAG_REPORT) == 1


def test_no_blank_lines_are_introduced(tmp_path):
    path = tmp_path / "reviews.dat"
    save_review(_report(records=[_record(), _record("beta", 40)]), str(path))
    save_review(_report(issues=[_issue()]), str(path))
    assert "" not in _lines(path)


def test_the_returned_count_matches_the_lines_written(tmp_path):
    path = tmp_path / "reviews.dat"
    total = 0
    for records, issues in (([], []), ([_record()], []), ([], [_issue()]),
                            ([_record(), _record("b", 9)], [_issue(), _issue()])):
        total += save_review(_report(records=records, issues=issues), str(path))
    assert total == len(_lines(path))


def test_the_count_is_the_line_count_identity(tmp_path):
    # 1 + len(records) + len(issues), as US33 proved
    path = tmp_path / "reviews.dat"
    for records, issues in (([], []), ([_record()], [_issue(), _issue()]),
                            ([_record()] * 5, [_issue()] * 3)):
        report = _report(records=records, issues=issues)
        assert save_review(report, str(path)) == 1 + len(records) + len(issues)


def test_what_was_written_can_be_read_back_line_by_line(tmp_path):
    # the half of the round trip that exists today; US36b completes it
    from core.storage import parse_record_line
    path = tmp_path / "reviews.dat"
    save_review(_report(records=[_record()], issues=[_issue()]), str(path))
    parsed = [parse_record_line(line) for line in _lines(path)]
    assert None not in parsed
    assert [tag for tag, _ in parsed] == [TAG_REPORT, TAG_FUNC, TAG_ISSUE]


def test_a_zero_score_and_an_f_grade_survive_the_write(tmp_path):
    path = tmp_path / "reviews.dat"
    save_review(_report("bad.py", score=0, grade="F"), str(path))
    fields = _lines(path)[0].split(DELIMITER)
    assert "0" in fields
    assert "F" in fields


def test_a_critical_issue_survives_the_write(tmp_path):
    path = tmp_path / "reviews.dat"
    save_review(_report(issues=[_issue("NEST001", CRITICAL)]), str(path))
    assert CRITICAL in _lines(path)[1].split(DELIMITER)
