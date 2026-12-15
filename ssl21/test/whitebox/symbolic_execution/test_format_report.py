"""White-box tests for format_report - US38, Saaket (ssl21).

Technique: symbolic execution.
Function under test: cli.formatter.format_report(report).

**Symbolic inputs.** One symbolic reference R for the report, and through it a
symbolic string T for the timestamp and two symbolic sequences, Rs for the
records and Is for the issues. Writing |Rs| for a length:

    Path  Path condition                        Witness                Returns
    P1    R = None                              None                   ValueError
    P2    R != None, T != "", |Rs|>0, |Is|>0    full report            8+|Rs|+|Is| lines
    P3    R != None, T  = "", |Rs|>0, |Is|>0    no timestamp           8+|Rs|+|Is|
    P4    R != None, T != "", |Rs|=0, |Is|>0    no functions           8+|Is|
    P5    R != None, T != "", |Rs|>0, |Is|=0    no issues              8+|Rs|
    P6    R != None, T  = "", |Rs|=0, |Is|>0    neither stamp nor fns  8+|Is|
    P7    R != None, T  = "", |Rs|>0, |Is|=0    no stamp, no issues    8+|Rs|
    P8    R != None, T != "", |Rs|=0, |Is|=0    clean file             8
    P9    R != None, T  = "", |Rs|=0, |Is|=0    empty report           8

**Nine leaves, nine feasible.** As at US18, nothing is dead - and for a
different reason: US18 reaches no callee, while this one reaches three, none of
which branches.

### Finding 1 - the first path condition in the project a solver cannot help with

Every path condition above is a reference comparison, a string equality, or an
emptiness test. **There is no arithmetic anywhere in the tree.** Thirty stories
of symbolic execution in this project have been systems of integer
inequalities - `V > L`, `A <= L + L//2`, `loc <= 2 * limit` - solved by hand
and recorded as witnesses.

Here the "solving" is case analysis over a finite product of booleans, and any
witness satisfying a case works as well as any other. The witnesses in the
table are therefore **examples, not solutions**: `T = ""` is the only value
satisfying `T = ""`, but every other string satisfies `T != ""` equally, so
there is nothing to choose.

That is worth writing down because it marks the boundary of the technique. The
symbolic analysis of this function is correct, complete, and nearly content-free
- and the *interesting* property of the function is not in the tree at all. It
is Finding 2.

### Finding 2 - the output's shape is a path invariant, not a path property

On all eight reachable paths through the body:

    len(output.splitlines()) == 8 + len(records) + len(issues)

The eight fixed lines are appended unconditionally. b2, b3 and b4 each choose
*what one line says* and never *whether it is said*, so the count is
independent of all three.

**A property true on every path is not discovered by walking paths.** It is
proved by observing that the eight appends are outside every conditional, and
that the two loops append exactly one line per item - which is a statement
about the program's structure. Enumerating the nine leaves confirms it nine
times and establishes nothing; the argument is what establishes it.

This is the clearest instance in the project of a case where the useful
white-box result came from reading the control flow rather than from solving
anything, and it is the counterweight to the eleven stories where solving was
the whole of the work.

### Finding 3 - two reports of the same file diff cleanly, and that is why

Because the count depends only on the shape, and because every column is padded
to a fixed width rather than to the widest value present, **the line a value
appears on is determined by the report's shape alone.** Rename one function to
something forty characters longer and no other line moves.

The alternative - measuring the content and padding to it - is what a reader
would ask for if they were looking at one report. It makes two reports of the
same file, one before a change and one after, differ on every line. The layout
is written for the second reader, who has two reports, and it costs the first
reader nothing but some ragged columns.

### Finding 4 - the widths are lower bounds, so nothing can be lost

`ljust` pads a value to a width and returns it unchanged when it is wider. So
for every value v and every width w, the rendered field has length
`max(len(v), w)` - never `w`.

The consequence is that the function cannot truncate, and therefore cannot lose
information, for any input. The black-box suite checks this for a long file
name and a long message, which are the two values that can plausibly be long.
Symbolically it holds for all eleven rendered values at once, which is the
stronger statement and the one the module's docstring makes.

### Finding 5 - the one thing the tree cannot distinguish

P3, P6, P7 and P9 all carry `T = ""`, and the output says "not recorded". A
report that has never been through `review_file`, and a report whose timestamp
was lost somewhere between the review and here, produce identical text.

`ReviewReport.timestamp` defaults to "" and `review_file` is the only writer,
so today the first case is the only one. **The formatter cannot tell them
apart, and neither can a reader of the output** - which is acceptable while
there is one writer and worth knowing before there are two. Recorded rather
than fixed: a second marker would be a field with no present meaning.
"""

import pytest

from cli.formatter import format_report
from core.severity import CRITICAL, MAJOR, MINOR
from model.function_record import FunctionRecord
from model.issue import Issue
from model.review_report import ReviewReport

FIXED_LINES = 8
STAMP = "2026-12-15T09:00:00"


def _record(name="withdraw", start=12, rating="OK"):
    return FunctionRecord(name, start, 20, 3, 2, 4, 1, 2, 1, 70, 0,
                          cc=5, rating=rating)


def _issue(code="CC001", severity=MAJOR, line=12, message="14 exceeds limit 10"):
    return Issue(code, severity, line, message)


def _report(records, issues, timestamp=STAMP):
    return ReviewReport("a.py", 40, 8, 5, records, issues, 85, "B",
                        timestamp=timestamp)


#: one witness per feasible path, in the order of the table above
WITNESSES = (
    ("P2", [_record()], [_issue()], STAMP),
    ("P3", [_record()], [_issue()], ""),
    ("P4", [], [_issue()], STAMP),
    ("P5", [_record()], [], STAMP),
    ("P6", [], [_issue()], ""),
    ("P7", [_record()], [], ""),
    ("P8", [], [], STAMP),
    ("P9", [], [], ""),
)


def test_p1_the_only_leaf_that_does_not_return_text():
    with pytest.raises(ValueError) as caught:
        format_report(None)
    assert "report" in str(caught.value)


def test_every_witness_renders():
    for name, records, issues, timestamp in WITNESSES:
        text = format_report(_report(records, issues, timestamp))
        assert text.strip() != "", name
        assert "a.py" in text, name


def test_the_eight_witnesses_cover_all_eight_combinations():
    combinations = {(timestamp == "", len(records) == 0, len(issues) == 0)
                    for _, records, issues, timestamp in WITNESSES}
    assert len(combinations) == 8


# --------------------------------------------------------------------------
# Finding 2 - the invariant that holds on every path.
# --------------------------------------------------------------------------


def test_the_line_count_identity_on_every_feasible_path():
    for name, records, issues, timestamp in WITNESSES:
        text = format_report(_report(records, issues, timestamp))
        assert len(text.splitlines()) == \
            FIXED_LINES + len(records) + len(issues), name


def test_the_identity_holds_as_the_sequences_grow():
    # the loops are the only source of variation, and each contributes one
    for count in range(0, 6):
        records = [_record("f%d" % i, i + 1) for i in range(count)]
        issues = [_issue(line=i + 1) for i in range(count)]
        text = format_report(_report(records, issues))
        assert len(text.splitlines()) == FIXED_LINES + 2 * count


def test_no_decision_changes_the_count():
    # the same shape under all eight combinations gives the same count
    counts = set()
    for timestamp in ("", STAMP):
        for records in ([], [_record()]):
            for issues in ([], [_issue()]):
                text = format_report(_report(records, issues, timestamp))
                counts.add(len(text.splitlines()) - len(records) - len(issues))
    assert counts == {FIXED_LINES}


# --------------------------------------------------------------------------
# Finding 3 - the position of a value does not depend on its width.
# --------------------------------------------------------------------------


def test_a_wider_value_moves_no_other_line():
    narrow = format_report(_report([_record("x", 1)], [_issue()])).splitlines()
    wide = format_report(_report([_record("x" * 90, 1)],
                                 [_issue()])).splitlines()
    assert len(narrow) == len(wide)
    for index, line in enumerate(narrow):
        if "x" in line and "line" in line:
            continue                       # the record's own line, as expected
        assert line == wide[index]


def test_two_reports_of_the_same_shape_differ_only_where_values_differ():
    first = format_report(_report([_record("alpha", 1)], [_issue()]))
    second = format_report(_report([_record("beta", 1)], [_issue()]))
    differing = [a for a, b in zip(first.splitlines(), second.splitlines())
                 if a != b]
    assert len(differing) == 1


# --------------------------------------------------------------------------
# Finding 4 - the widths are lower bounds.
# --------------------------------------------------------------------------


def test_every_rendered_value_survives_whatever_its_width():
    values = ("x", "a_name_of_exactly_24_char", "a" * 200)
    for name in values:
        text = format_report(_report([_record(name, 1)], []))
        assert name in text


def test_every_severity_and_code_survives():
    issues = [_issue("CC001", CRITICAL, 1, "a critical finding"),
              _issue("NEST001", MAJOR, 2, "a major finding"),
              _issue("LINE001", MINOR, 3, "a minor finding")]
    text = format_report(_report([], issues))
    for issue in issues:
        assert issue.code in text
        assert issue.severity in text
        assert issue.message in text


# --------------------------------------------------------------------------
# Finding 5 - the two reasons for an empty timestamp are indistinguishable.
# --------------------------------------------------------------------------


def test_a_never_reviewed_report_and_a_lost_timestamp_render_identically():
    never = ReviewReport("a.py", 40, 8, 5, [], [], 85, "B")   # default ""
    lost = ReviewReport("a.py", 40, 8, 5, [], [], 85, "B", timestamp="")
    assert format_report(never) == format_report(lost)
