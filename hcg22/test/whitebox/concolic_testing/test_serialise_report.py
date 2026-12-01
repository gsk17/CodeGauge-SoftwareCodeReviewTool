"""White-box tests for serialise_report - US33, Harshita (hcg22).

Technique: concolic (dynamic symbolic) execution with bounded loops.
Function under test: core.storage.serialise_report(report).

Seeded with a report of **two records and one issue** - the shape a review of a
small module actually produces, so the first concrete run is a plausible
measurement rather than a contrived one.

Writing n for `len(report.records)` and m for `len(report.issues)`:

    It.  Input          Path  Collected PC                    Negated      Next
    1    (n=2, m=1)     P9    R!=None, n>=1, n>=2, m>=1, m<2  m<2          (n=2, m=2)
    2    (n=2, m=2)     P10   R!=None, n>=1, n>=2, m>=2       m>=1         (n=2, m=0)
    3    (n=2, m=0)     P8    R!=None, n>=1, n>=2, m=0        n>=2         (n=1, m=0)
    4    (n=1, m=0)     P5    R!=None, n>=1, n<2, m=0         n>=1         (n=0, m=0)
    5    (n=0, m=0)     P2    R!=None, n=0, m=0               R!=None      None
    6    None           P1    R is None                       none         -

Six iterations. **This is the first walk in the project where the symbolic
variables are collection sizes rather than values**, and the first where
complete branch coverage and complete path coverage are different achievements.

### Branch coverage in six steps, path coverage needs ten inputs

The negations above exercise every branch: the None check in both directions,
and each loop entered and exited. After six iterations there is no unexplored
branch left.

**Path coverage at k = 2 is not reached, and no sequence of negations would
reach it.** The bounded tree has ten leaves - the error leaf plus the 3 x 3
cross product of n and m in {0, 1, 2} - and the walk visits six of them: P1,
P2, P5, P8, P9 and P10. P3, P4, P6 and P7 are never produced, because each
negation changes one loop count while carrying the other forward, so the walk
traces a path through the grid rather than filling it.

That is a structural property of the method, not an oversight. Concolic
exploration negates one branch at a time, and the unvisited leaves differ from
visited ones in *both* coordinates. Reaching them requires enumerating the
cross product directly, which is what the symbolic analysis table does and what
`symbolic_execution/test_serialise_report.py` asserts.

**So the two techniques are not substitutes here even for coverage, let alone
for correctness**, and the honest report for this story is: branch coverage
complete by walk, path coverage complete by enumeration.

### The step where the solver chose a size, not a number

Iteration 1 negates `m < 2`. The constraint handed to the solver is

    R != None  and  n >= 2  and  m >= 2

whose models are every pair of collection sizes with at least two of each. The
solver's job is to produce *a shape*, and the elements it fills that shape with
are entirely unconstrained - no path condition mentions a field, so any record
and any issue will do.

That is a different kind of step from every other walk in this project, where
the solver reported a model of an arithmetic system and the number it returned
was the thing under test. Here the number returned is a length, and the data is
arbitrary. A walk could satisfy every constraint with records whose every field
was zero and never notice.

Recorded because it is the clearest case of path exploration being blind to the
thing the function exists to do. `serialise_report` turns fields into text; the
walk constrains how many lines of text, and nothing about the fields.

### The step that drops a sibling term

Iteration 3 negates `m >= 1` and carries `n >= 1, n >= 2` forward while
dropping `m >= 2`, which belonged to the negated branch's sibling. Keeping it
would give `m >= 2 and m = 0`, which is unsatisfiable - so as in US13's walk,
the mistake fails loudly here rather than producing a plausible wrong test.

### What the walk does not reach

Everything the function does to a field. The walk establishes the line counts
and the tag ordering for six shapes, and says nothing about field counts per
tag, about the positional timestamp, about `None` fields serialising as text,
or about the delimiter precondition US34 depends on.

The cases appended after the walk are taken from the solved results of the
symbolic analysis rather than from any negation.
"""

import pytest

from core.severity import MAJOR
from core.storage import DELIMITER, TAG_FUNC, TAG_ISSUE, TAG_REPORT, serialise_report
from model.function_record import FunctionRecord
from model.issue import Issue
from model.review_report import ReviewReport


def _record(name="withdraw", start=12):
    return FunctionRecord(name, start, 20, 3, 2, 4, 1, 2, 1, 70, 0,
                          cc=5, rating="OK")


def _issue():
    return Issue("CC001", MAJOR, 12, "cyclomatic complexity 14 exceeds limit 10")


def _shape(n, m, **kwargs):
    return ReviewReport("a.py", 40, 8, 5,
                        [_record("f%d" % i, i + 1) for i in range(n)],
                        [_issue() for _ in range(m)],
                        85, "B", **kwargs)


def _tags(report):
    return [line.split(DELIMITER)[0] for line in serialise_report(report)]


def test_iteration_1_the_seed_a_plausible_review():
    # two functions, one finding - the shape a small module produces
    assert _tags(_shape(2, 1)) == [TAG_REPORT, TAG_FUNC, TAG_FUNC, TAG_ISSUE]


def test_iteration_2_negating_the_issue_loop_exit():
    # m >= 2: the solver returns a shape, and the elements are arbitrary
    assert len(serialise_report(_shape(2, 2))) == 5


def test_iteration_3_negating_the_issue_loop_entry():
    # m = 0, carrying n >= 2 forward and dropping m >= 2
    assert _tags(_shape(2, 0)) == [TAG_REPORT, TAG_FUNC, TAG_FUNC]


def test_iteration_3_the_wrong_prefix_is_unsatisfiable():
    # keeping m >= 2 alongside m = 0 has no model, so the mistake cannot be
    # made silently here
    assert not [m for m in range(0, 20) if m >= 2 and m == 0]


def test_iteration_4_negating_the_record_loop_bound():
    assert _tags(_shape(1, 0)) == [TAG_REPORT, TAG_FUNC]


def test_iteration_5_negating_the_record_loop_entry():
    # n = 0, m = 0 - the empty report, one line
    assert serialise_report(_shape(0, 0)) == serialise_report(_shape(0, 0))
    assert len(serialise_report(_shape(0, 0))) == 1


def test_iteration_6_the_last_leaf():
    with pytest.raises(ValueError) as caught:
        serialise_report(None)
    assert "report" in str(caught.value)


def test_the_walk_visits_six_of_the_ten_bounded_leaves():
    # P1, P2, P5, P8, P9, P10 are reached by negation; P3, P4, P6, P7 are not,
    # because each differs from a visited leaf in both coordinates.
    visited = [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2)]
    unvisited = [(0, 1), (0, 2), (1, 1), (1, 2)]
    for n, m in visited + unvisited:
        assert len(serialise_report(_shape(n, m))) == 1 + n + m
    assert len(visited) + 1 == 6                 # plus the None leaf
    assert len(visited) + len(unvisited) + 1 == 10


def test_the_walk_is_blind_to_every_field():
    # the same shape with entirely different data takes the same path
    rich = ReviewReport("z/deep/b.py", 999, 50, 50,
                        [_record("omega", 900), _record("alpha", 1)],
                        [_issue()], 0, "F", timestamp="2026-12-01T09:00:00")
    assert _tags(rich) == _tags(_shape(2, 1))


# ---------------------------------------------------------------------------
# Not produced by the walk. Solved results of the symbolic analysis, all
# concerning fields rather than shapes.
# ---------------------------------------------------------------------------


def test_outside_the_walk_the_field_count_per_tag():
    expected = {TAG_REPORT: 8, TAG_FUNC: 8, TAG_ISSUE: 5}
    for line in serialise_report(_shape(2, 2)):
        fields = line.split(DELIMITER)
        assert len(fields) == expected[fields[0]]


def test_outside_the_walk_an_empty_timestamp_keeps_its_field():
    fields = serialise_report(_shape(0, 0))[0].split(DELIMITER)
    assert len(fields) == 8
    assert fields[-1] == ""


def test_outside_the_walk_a_set_timestamp_occupies_the_same_position():
    fields = serialise_report(
        _shape(0, 0, timestamp="2026-12-01T09:00:00")
    )[0].split(DELIMITER)
    assert len(fields) == 8
    assert fields[-1] == "2026-12-01T09:00:00"


def test_outside_the_walk_the_record_order_is_preserved():
    names = [l.split(DELIMITER)[1] for l in serialise_report(_shape(4, 0))
             if l.startswith(TAG_FUNC)]
    assert names == ["f0", "f1", "f2", "f3"]


def test_outside_the_walk_no_line_carries_a_newline():
    for line in serialise_report(_shape(3, 3)):
        assert "\n" not in line and "\r" not in line
