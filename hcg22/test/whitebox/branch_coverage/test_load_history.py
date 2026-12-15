"""White-box tests for load_history - US36b, Harshita (hcg22).

Technique: branch coverage, inter-procedural by inlining.
Function under test: core.storage.load_history(path).

The loading half of US36, and **the first function in the project that branches
on the result of a function that was written to fail quietly.** US34
`parse_record_line` returns None rather than raising so that one bad line
cannot destroy a history; this is the caller that was promised, and every
branch below exists to honour that promise.

`load_history`'s own decisions:

    e1  open raises FileNotFoundError      -> ([], 0)
    e2  open raises any other OSError      -> propagates
    b1  parsed is None                     -> rejected = rejected + 1
    b2  ...and fields[0] == TAG_REPORT     -> current = None
    b3  tag == TAG_REPORT                  -> start a new review
    b4  current is None                    -> an orphan, rejected
    b5  tag == TAG_FUNC                    -> attach a record
    (implicit else)                        -> attach an issue

`parse_record_line`'s, as reached through this caller:

    c1  line is None                       -> ValueError   INFEASIBLE
    c2  tag not in FIELD_COUNTS            -> None
    c3  len(fields) != FIELD_COUNTS[tag]   -> None
    d1  a numeric field is ""              -> None
    d2  a numeric field has a non-digit    -> None

**c1 is unreachable through this caller**, and the reason is worth stating
exactly: the lines come from `handle.read().splitlines()`, which yields strings
and never None. So the one branch US34 wrote to tell a caller fault from a data
fault cannot be taken by the only caller in the project. The suite proves it
rather than asserting it.

Eleven reachable leaves, and the table of the tests that reach them:

    test                     e1  e2  b1  b2  b3  b4  b5
    missing_file             T   -   -   -   -   -   -
    a_directory              F   T   -   -   -   -   -
    empty_file               F   F   -   -   -   -   -     (loop not entered)
    one_report               F   F   F   -   T   -   -
    a_record                 F   F   F   -   F   F   T
    an_issue                 F   F   F   -   F   F   F
    an_orphan                F   F   F   -   F   T   -
    junk_line                F   F   T   F   -   -   -
    corrupt_report_line      F   F   T   T   -   -   -
    non_numeric_field        F   F   T   F   -   -   -     (d2)
    empty_numeric_field      F   F   T   F   -   -   -     (d1)

### b2 is the decision this story turns on

It is taken on a line that has **already been rejected as unreadable**, which
makes it the only decision in the codebase whose path condition is a
contradiction in ordinary terms: *this line could not be parsed, and this part
of it says REPORT*.

It has to exist. A rejected REPORT line starts a review that cannot be built,
so the FUNC and ISSUE lines after it have nothing to join and must be rejected
too. Without b2 they would attach to the previous review, and the history would
be quietly wrong while every count still balanced.

**And it works only as far as the tag field survives.** The limitation is
recorded in the function's docstring and pinned below: a line damaged past
recognising its tag takes b2's false branch, and if that line was a REPORT its
followers are mis-attached rather than rejected.

### The loop is bounded at k = 2, and here two is necessary

Every previous bounded loop in this project needed k = 2 for the *shape* of the
iteration - a second character, a second comma, a second line. This one needs it
for **state**: `current` is carried from one iteration to the next, and an
orphan is by definition a line whose predecessor did not leave a review open.

A single iteration cannot express that. k = 1 would cover b4 only through a
file whose very first line is a FUNC, and would never reach the case the story
exists for - a damaged REPORT followed by its own records. **This is the first
loop in the project where k = 1 would hide a defect rather than merely prove
less**, which is the strongest justification the convention has had.
"""

import io
import os

import pytest

from core.severity import MAJOR
from core.storage import load_history, save_review
from model.function_record import FunctionRecord
from model.issue import Issue
from model.review_report import ReviewReport


def _record(name="withdraw", start=12):
    return FunctionRecord(name, start, 20, 3, 2, 4, 1, 2, 1, 70, 0,
                          cc=5, rating="OK")


def _issue():
    return Issue("CC001", MAJOR, 12, "cyclomatic complexity 14 exceeds limit 10")


def _report(name="a.py", records=None, issues=None):
    return ReviewReport(name, 40, 8, 5, records or [], issues or [], 85, "B")


def _write(tmp_path, text, name="reviews.dat"):
    path = tmp_path / name
    io.open(str(path), "w", encoding="utf-8", newline="\n").write(text)
    return str(path)


def test_e1_true_a_missing_file():
    assert load_history(os.path.join("no", "such", "history.dat")) == ([], 0)


def test_e2_true_a_directory_propagates(tmp_path):
    with pytest.raises(OSError):
        load_history(str(tmp_path))


def test_the_loop_is_never_entered_for_an_empty_file(tmp_path):
    assert load_history(_write(tmp_path, "")) == ([], 0)


def test_b3_true_a_report_line_starts_a_review(tmp_path):
    path = _write(tmp_path, "")
    save_review(_report(), path)
    reports, rejected = load_history(path)
    assert rejected == 0
    assert len(reports) == 1
    assert reports[0].file_name == "a.py"


def test_b5_true_a_func_line_attaches_a_record(tmp_path):
    path = _write(tmp_path, "")
    save_review(_report(records=[_record()]), path)
    reports, rejected = load_history(path)
    assert rejected == 0
    assert [r.name for r in reports[0].records] == ["withdraw"]


def test_all_decisions_false_an_issue_line_attaches_an_issue(tmp_path):
    path = _write(tmp_path, "")
    save_review(_report(issues=[_issue()]), path)
    reports, rejected = load_history(path)
    assert rejected == 0
    assert [i.code for i in reports[0].issues] == ["CC001"]


def test_b4_true_an_orphan(tmp_path):
    path = _write(tmp_path, "FUNC|withdraw|12|20|3|2|5|OK\n")
    assert load_history(path) == ([], 1)


def test_b1_true_b2_false_a_junk_line(tmp_path):
    path = _write(tmp_path, "junk\n")
    assert load_history(path) == ([], 1)


def test_b1_and_b2_true_a_corrupt_report_line(tmp_path):
    # the tag survives, the numbers do not: the review is lost and so are its
    # followers
    path = _write(tmp_path,
                  "REPORT|a.py|x|8|5|85|B|\nFUNC|withdraw|12|20|3|2|5|OK\n")
    reports, rejected = load_history(path)
    assert reports == []
    assert rejected == 2


# --------------------------------------------------------------------------
# The inlined branches of parse_record_line.
# --------------------------------------------------------------------------


def test_c2_true_an_unknown_tag(tmp_path):
    path = _write(tmp_path, "SUMMARY|1|2|3\n")
    assert load_history(path) == ([], 1)


def test_c3_true_the_wrong_number_of_fields(tmp_path):
    path = _write(tmp_path, "FUNC|withdraw|12|20\n")
    assert load_history(path) == ([], 1)


def test_c3_true_a_stray_delimiter_in_a_message(tmp_path):
    path = _write(tmp_path, "REPORT|a.py|40|8|5|85|B|\n"
                            "ISSUE|CC001|MAJOR|12|a message with a | in it\n")
    reports, rejected = load_history(path)
    assert len(reports) == 1
    assert reports[0].issues == []
    assert rejected == 1


def test_d2_true_a_non_numeric_count(tmp_path):
    path = _write(tmp_path, "REPORT|a.py|40|8|5|85|B|\n"
                            "FUNC|withdraw|x|20|3|2|5|OK\n")
    reports, rejected = load_history(path)
    assert len(reports) == 1
    assert reports[0].records == []
    assert rejected == 1


def test_d1_true_an_empty_count(tmp_path):
    path = _write(tmp_path, "REPORT|a.py|40|8|5|85|B|\n"
                            "FUNC|withdraw||20|3|2|5|OK\n")
    reports, rejected = load_history(path)
    assert len(reports) == 1
    assert reports[0].records == []
    assert rejected == 1


def test_c1_is_unreachable_through_this_caller(tmp_path):
    # splitlines() yields strings, never None, so the ValueError US34 raises
    # for a None line cannot be raised through load_history for any file
    path = _write(tmp_path, "\n".join([
        "", "junk", "REPORT|a.py|40|8|5|85|B|", "FUNC|f|1|2|3|4|5|OK",
        "ISSUE|CC001|MAJOR|1|m", "REPORT|b.py|x|8|5|85|B|", "|", "||||||||",
    ]) + "\n")
    reports, rejected = load_history(path)      # must not raise
    assert rejected >= 1
    for line in io.open(path, encoding="utf-8").read().splitlines():
        assert line is not None


# --------------------------------------------------------------------------
# The loop, at k = 2, where two iterations are necessary.
# --------------------------------------------------------------------------


def test_two_lines_are_needed_to_reach_the_orphan_case(tmp_path):
    # iteration 1 rejects a REPORT and clears `current`; iteration 2 finds a
    # FUNC with nothing to join. One iteration cannot express this.
    path = _write(tmp_path, "REPORT|a.py|x|8|5|85|B|\n"
                            "FUNC|withdraw|12|20|3|2|5|OK\n")
    assert load_history(path) == ([], 2)


def test_state_carries_from_one_iteration_to_the_next(tmp_path):
    path = _write(tmp_path, "")
    save_review(_report(records=[_record("alpha", 1), _record("beta", 30)]), path)
    reports, rejected = load_history(path)
    assert rejected == 0
    assert [r.name for r in reports[0].records] == ["alpha", "beta"]


def test_a_second_report_closes_the_first(tmp_path):
    path = _write(tmp_path, "")
    save_review(_report("first.py", records=[_record()]), path)
    save_review(_report("second.py", records=[_record()]), path)
    reports, rejected = load_history(path)
    assert rejected == 0
    assert [r.file_name for r in reports] == ["first.py", "second.py"]
    assert len(reports[0].records) == len(reports[1].records) == 1


# --------------------------------------------------------------------------
# What every path has in common.
# --------------------------------------------------------------------------


def test_the_accounting_identity_holds_on_every_path(tmp_path):
    cases = ("", "junk\n", "FUNC|f|1|2|3|4|5|OK\n",
             "REPORT|a.py|40|8|5|85|B|\n",
             "REPORT|a.py|40|8|5|85|B|\nFUNC|f|1|2|3|4|5|OK\n",
             "REPORT|a.py|x|8|5|85|B|\nFUNC|f|1|2|3|4|5|OK\n",
             "SUMMARY|1|2|3\nREPORT|a.py|40|8|5|85|B|\nISSUE|CC001|MAJOR|1|m\n")
    for index, text in enumerate(cases):
        path = _write(tmp_path, text, "case%d.dat" % index)
        reports, rejected = load_history(path)
        accounted = sum(1 + len(r.records) + len(r.issues) for r in reports)
        assert accounted + rejected == len(text.splitlines()), text


def test_the_recorded_limitation_a_tag_damaged_past_recognition(tmp_path):
    # b2 takes its false branch, so the FUNC line joins the previous review
    # instead of being rejected. The counts still balance; the history does not.
    path = _write(tmp_path, "REPORT|first.py|40|8|5|85|B|\n"
                            "corrupted\n"
                            "FUNC|withdraw|12|20|3|2|5|OK\n")
    reports, rejected = load_history(path)
    assert rejected == 1                          # only the damaged line
    assert len(reports) == 1
    assert [r.name for r in reports[0].records] == ["withdraw"]
