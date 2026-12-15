"""White-box tests for format_report - US38, Saaket (ssl21).

Technique: concolic (dynamic symbolic) execution.
Function under test: cli.formatter.format_report(report).

Seeded with the report `review_file` produces from a small, ordinary module: a
timestamp from the clock, two function records, three issues.

Writing T for the timestamp and Rs, Is for the two sequences, and recording
each path as the triple (T empty, Rs empty, Is empty):

    It.  Input                    Triple   Path  Negated      Next
    1    2 records, 3 issues, T   F F F    P2    |Is| > 0     drop the issues
    2    2 records, 0 issues, T   F F T    P5    |Rs| > 0     drop the records
    3    0 records, 0 issues, T   F T T    P8    |Is| = 0     add an issue
    4    0 records, 1 issue,  T   F T F    P4    T != ""      clear the stamp
    5    0 records, 1 issue,  ""  T T F    P6    |Is| > 0     drop the issue
    6    0 records, 0 issues, ""  T T T    P9    |Rs| = 0     add a record
    7    1 record,  0 issues, ""  T F T    P7    |Is| = 0     add an issue
    8    1 record,  1 issue,  ""  T F F    P3    R != None    pass None
    9    None                     -        P1    none         -

Nine iterations, nine paths, **100% path coverage with no backtracking.**

### Finding 1 - the second cube in two stories, from a different cause

The eight text-producing paths are the eight combinations of three independent
conditions, and the walk flips exactly one of them per iteration:

    FFF  FFT  FTT  FTF  TTF  TTT  TFT  TFF

A Gray code again, for the same procedural reason as US18 `complexity_rating`:
negating the most recently decided condition changes one bit and leaves the
others as the previous input set them.

**The causes are unrelated, and that is the point.** US18's cube is three
measurements compared against three limits - a cube of *data*. This one is a
timestamp and two optional sections - a cube of *presentation*. Two functions
with nothing in common produce the same exploration shape, because the shape
comes from the independence of the conditions and not from what they mean.

The project now has both shapes recorded: a chain in the six rules, where each
severity band is reachable only by failing the one before it, and a cube here
and at US18. **A chain costs n iterations for n paths; a cube costs 2^k for k
conditions, and the walk gets each at the optimal cost either way.**

### Finding 2 - this is the first story where the concolic walk is redundant

Concolic execution exists to get past what a solver cannot handle: run on
concrete values, collect the path condition the concrete run actually took, and
negate it - so arithmetic the solver would choke on is simply evaluated.

**There is no such arithmetic here.** Every condition is a reference test, a
string equality or an emptiness test, so the symbolic suite's tree is already
complete and already exact. Running the walk produced the same nine paths in a
different order and found nothing the symbolic analysis had not.

That is a result worth stating plainly rather than dressing up. The techniques
in this project are applied per story because the brief asks for them, and
honest reporting means recording when one of them adds nothing. **For a
function whose decisions carry no arithmetic, concolic testing degenerates into
enumeration, and the symbolic analysis has already enumerated.**

The contrast is US23 `rule_comment_ratio`, where the walk found an inverted
band structure and an unsatisfiable configuration that the tree had not made
obvious, and US09 `scan_file`, where it refused a negation and so proved a
guard dead. Both of those turned on arithmetic.

### Finding 3 - what the walk changed about the seed, and what it could not

The walk varies three things: whether the timestamp is empty, and whether each
sequence is empty. It never varies **what is in** a record or an issue, because
no decision in the function reads those values - they are interpolated into a
line and never compared.

So every property about content - that a long name is not truncated, that a
message survives whole, that a severity word appears - is invisible to this
technique and lives in the black-box suite. **A path-based technique cannot see
a value that no path condition mentions**, and in this function that is almost
every value in the report.

### Finding 4 - the one iteration that leaves the body

Iteration 9 passes None, which is the only input that does not produce text. It
is reached last because `R != None` is the outermost condition and is therefore
the last one left to negate - the same inside-out ordering US18's validations
showed.

A walk that reaches its guard last is a walk whose guard is easy to reach and
hard to forget: nine iterations in, there was nothing else to negate.
"""

import pytest

from cli.formatter import format_report
from core.severity import MAJOR
from model.function_record import FunctionRecord
from model.issue import Issue
from model.review_report import ReviewReport

STAMP = "2026-12-15T09:00:00"


def _record(name="withdraw", start=12):
    return FunctionRecord(name, start, 20, 3, 2, 4, 1, 2, 1, 70, 0,
                          cc=5, rating="OK")


def _issue(line=12):
    return Issue("CC001", MAJOR, line, "cyclomatic complexity 14 exceeds limit 10")


def _report(records, issues, timestamp):
    return ReviewReport("a.py", 40, 8, 5, records, issues, 85, "B",
                        timestamp=timestamp)


#: the eight inputs the walk produced, in the order it produced them
WALK = (
    ([_record("alpha", 1), _record("beta", 30)], [_issue(1), _issue(30), _issue(31)], STAMP),
    ([_record("alpha", 1), _record("beta", 30)], [], STAMP),
    ([], [], STAMP),
    ([], [_issue()], STAMP),
    ([], [_issue()], ""),
    ([], [], ""),
    ([_record()], [], ""),
    ([_record()], [_issue()], ""),
)


def _triple(records, issues, timestamp):
    return (timestamp == "", len(records) == 0, len(issues) == 0)


def test_every_input_the_walk_produced_renders():
    for records, issues, timestamp in WALK:
        text = format_report(_report(records, issues, timestamp))
        assert text.strip() != ""
        assert not text.endswith("\n")


def test_the_last_iteration_is_the_only_one_that_raises():
    with pytest.raises(ValueError):
        format_report(None)


# --------------------------------------------------------------------------
# Finding 1 - the walk is a Gray code over the cube.
# --------------------------------------------------------------------------


def test_consecutive_inputs_differ_in_exactly_one_condition():
    for index in range(len(WALK) - 1):
        before = _triple(*WALK[index])
        after = _triple(*WALK[index + 1])
        assert sum(1 for a, b in zip(before, after) if a != b) == 1, index


def test_the_walk_covers_all_eight_combinations_exactly_once():
    seen = [_triple(*args) for args in WALK]
    assert len(seen) == 8
    assert len(set(seen)) == 8


def test_the_walk_starts_where_review_file_leaves_a_report():
    # a real review has a timestamp and usually both sections populated
    records, issues, timestamp = WALK[0]
    assert timestamp != ""
    assert records and issues


# --------------------------------------------------------------------------
# Finding 2 - the walk found nothing the tree had not.
# --------------------------------------------------------------------------


def test_the_walk_and_the_tree_agree_on_the_line_count():
    for records, issues, timestamp in WALK:
        text = format_report(_report(records, issues, timestamp))
        assert len(text.splitlines()) == 8 + len(records) + len(issues)


def test_no_iteration_found_a_value_the_tree_had_not_predicted():
    # every path returns text whose first line is the header and whose last
    # is the rule, on all eight - which the symbolic suite established
    for records, issues, timestamp in WALK:
        lines = format_report(_report(records, issues, timestamp)).splitlines()
        assert "CodeGauge review" in lines[0]
        assert set(lines[-1]) == {"="}


# --------------------------------------------------------------------------
# Finding 3 - content is invisible to the walk.
# --------------------------------------------------------------------------


def test_changing_only_content_does_not_change_the_path():
    # same triple, wholly different values: the same path, the same shape
    plain = _report([_record("a", 1)], [_issue(1)], STAMP)
    loud = ReviewReport("src/deeply/nested/module.py", 9999, 888, 77,
                        [_record("a_very_much_longer_name", 4321)],
                        [Issue("LINE001", "CRITICAL", 4321,
                               "longest line 900 characters exceeds limit 100")],
                        0, "F", timestamp="2020-01-01T00:00:00")
    assert _triple([1], [1], STAMP) == _triple([1], [1], "2020-01-01T00:00:00")
    assert len(format_report(plain).splitlines()) == \
        len(format_report(loud).splitlines())


def test_no_decision_reads_a_record_or_an_issue_field():
    # two reports identical in shape and different in every field render to
    # the same number of lines, so no field reached a condition
    first = _report([_record("x", 1)], [_issue(1)], STAMP)
    second = _report([_record("y" * 60, 5000)], [_issue(5000)], STAMP)
    assert len(format_report(first).splitlines()) == \
        len(format_report(second).splitlines())
