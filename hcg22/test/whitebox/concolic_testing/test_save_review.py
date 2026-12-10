"""White-box tests for save_review - US36a, Harshita (hcg22).

Technique: concolic (dynamic symbolic) execution, inter-procedural.
Function under test: core.storage.save_review(report, path).

Seeded with a report of one function and one issue, written to a path that
does not yet exist - the first call a user's first review would make.

    It.  Input                          Path  Negated              Next
    1    (1 record, 1 issue, new path)  P5    n + m >= 1           an empty report
    2    (empty report, new path)       P3    path is openable     a missing folder
    3    (empty report, bad folder)     P2    report is not None   None
    4    (None, any path)               P1    none left            -

Four iterations, four of the five paths. **P4 is never produced, and the reason
is the finding.**

### The walk cannot reach P4, because the loop count is not an input it controls

P4 is "one or two lines written" and P5 is "three or more". Both are the same
branch of the same loop, differing only in how many times it runs - and the
loop count is `1 + n + m`, derived from the report's collections.

Negating a loop condition asks the solver for *a different number of
iterations*, which here means **a different report shape**. The seed had one
record and one issue; iteration 1 negates toward zero of each. Nothing in the
path conditions distinguishes two lines from four, so no negation asks for it,
and the walk stops at four leaves of five.

That is US33's situation from the other side. There the walk reached every
branch and six of ten paths because the negations traced a line through a grid.
Here there is no grid - **one loop, one count, and the count is the only thing
that varies** - so the walk collapses the five paths into the two the
negations happen to produce.

**The honest report is: branch coverage complete by walk, path coverage
complete by enumeration**, which is the same sentence US33's write-up ended on
and is becoming the standard outcome for this module.

### The step where the solver had to change the world, not the input

Iteration 2 negates "the path is openable". The constraint is not about the
`path` string's contents - any string can name a missing folder - but about
**whether the directory it names exists**.

So the solver's model is a filesystem state, and the test must construct one.
That is a kind of input no other story in this project has: twenty-six
functions whose path conditions are closed over their arguments, and then this.
`tmp_path / "nope" / "r.dat"` is the model, and what makes it satisfy the
constraint is the absence of a directory rather than the presence of a value.

A walk that treated `path` as an ordinary symbolic string would conclude the
constraint is unsatisfiable, because every string is a valid path. **The
constraint lives outside the program's variables**, which is the practical
limit of applying this technique to I/O.

### The negation that produced an ordering, not a branch

Iteration 3 negates `report is not None` and lands on P1. The useful part is
not the leaf - it is that **the file is not created**, which no path condition
states and no branch expresses.

`serialise_report(report)` runs before `open(path, "a")`, so the validation
either passes or raises while the filesystem is untouched. Reverse the two
statements and every `save_review(None, path)` leaves a zero-byte
`reviews.dat` behind, and `load_history` would later read an empty history
where there should be no history at all.

**A statement order is not a branch, so no coverage measure sees it and no
negation produces it.** It joins the project's other order-dependent
correctness: US15's SHORT band, which is only reachable because its guard
precedes the limit comparison.

### What the walk does not reach

The accumulation identity, which is the property this story actually turns on.
It is a relationship **across calls**, and a concolic walk explores one call:
nothing in a single invocation's path condition says anything about what the
next one will find.

The cases appended after the walk are that identity and the solved file
properties.
"""

import pytest

from core.severity import MAJOR
from core.storage import DELIMITER, TAG_REPORT, parse_record_line, save_review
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


def test_iteration_1_the_seed_a_first_review(tmp_path):
    path = tmp_path / "reviews.dat"
    assert save_review(_report(records=[_record()], issues=[_issue()]),
                       str(path)) == 3
    assert len(_lines(path)) == 3


def test_iteration_2_negating_the_loop_toward_zero(tmp_path):
    # the smallest report the loop can be asked for: one line, never none
    path = tmp_path / "empty.dat"
    assert save_review(_report(), str(path)) == 1


def test_iteration_3_negating_the_path_being_openable(tmp_path):
    # the model is a filesystem state, not a string value
    with pytest.raises(OSError):
        save_review(_report(), str(tmp_path / "nope" / "r.dat"))


def test_iteration_3_any_string_is_a_valid_path_so_the_constraint_is_external(tmp_path):
    # the same shape of string succeeds when the directory exists
    (tmp_path / "yes").mkdir()
    assert save_review(_report(), str(tmp_path / "yes" / "r.dat")) == 1


def test_iteration_4_negating_the_report_validation(tmp_path):
    with pytest.raises(ValueError) as caught:
        save_review(None, str(tmp_path / "r.dat"))
    assert "report" in str(caught.value)


def test_iteration_4_the_ordering_the_negation_revealed(tmp_path):
    # no branch expresses it: validation runs before the file is touched
    path = tmp_path / "r.dat"
    with pytest.raises(ValueError):
        save_review(None, str(path))
    assert not path.exists()


def test_the_walk_cannot_distinguish_two_lines_from_four(tmp_path):
    # P4 and P5 are the same branch at different counts, and no negation asks
    for index, count in enumerate((1, 2, 3, 5)):
        path = tmp_path / ("c%d.dat" % index)
        report = _report(records=[_record() for _ in range(count)])
        assert save_review(report, str(path)) == 1 + count


# ---------------------------------------------------------------------------
# Not produced by the walk: a property across calls, which one invocation's
# path condition says nothing about.
# ---------------------------------------------------------------------------


def test_outside_the_walk_the_accumulation_identity(tmp_path):
    path = tmp_path / "many.dat"
    total = 0
    for index in range(8):
        total += save_review(_report(records=[_record()] * (index % 3),
                                     name="f%d.py" % index), str(path))
    assert len(_lines(path)) == total


def test_outside_the_walk_every_file_ends_in_a_newline(tmp_path):
    path = tmp_path / "nl.dat"
    for index in range(4):
        save_review(_report(name="f%d.py" % index), str(path))
        assert path.read_text(encoding="utf-8").endswith("\n")


def test_outside_the_walk_each_review_starts_a_report_line(tmp_path):
    path = tmp_path / "rc.dat"
    for index in range(5):
        save_review(_report(records=[_record()], name="f%d.py" % index),
                    str(path))
    tags = [l.split(DELIMITER)[0] for l in _lines(path)]
    assert tags.count(TAG_REPORT) == 5


def test_outside_the_walk_everything_written_parses_back(tmp_path):
    path = tmp_path / "ps.dat"
    for index in range(4):
        save_review(_report(records=[_record()], issues=[_issue()],
                            name="f%d.py" % index), str(path))
    for line in _lines(path):
        assert parse_record_line(line) is not None
