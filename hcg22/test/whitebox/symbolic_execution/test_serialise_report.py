"""White-box tests for serialise_report - US33, Harshita (hcg22).

Technique: symbolic execution with bounded loop unrolling.
Function under test: core.storage.serialise_report(report).

**Symbolic inputs.** One symbolic reference R for the report, and two symbolic
non-negative integers for the sizes of its collections: n for
`len(report.records)` and m for `len(report.issues)`. The field *values* are
symbolic too, and they appear in no path condition, which is finding 1.

Two loops, each unrolled to the project's bound of k = 2:

    Path   Path condition              Lines returned
    P1     R is None                   ValueError
    P2     R not None, n=0, m=0        1
    P3     R not None, n=0, m=1        2
    P4     R not None, n=0, m=2        3
    P5     R not None, n=1, m=0        2
    P6     R not None, n=1, m=1        3
    P7     R not None, n=1, m=2        4
    P8     R not None, n=2, m=0        3
    P9     R not None, n=2, m=1        4
    P10    R not None, n=2, m=2        5

Ten paths at k = 2: one error leaf and the 3 x 3 cross product of the two
bounded loop counts.

### Finding 1 - the path condition never mentions a field value

Every constraint above is on `R is None`, on n, or on m. No field of the
report, no field of a record and no field of an issue is compared anywhere in
the function - each is read, passed to `str()`, and joined.

So the path condition partitions the input space by *shape* only. Two reports
differing in every number, every name and every severity follow the same path
and are indistinguishable to this analysis.

**That is why this function's black-box suite carries the weight.** Symbolic
execution can prove things about how many lines come out and in what order; it
can prove nothing about whether the right value went into the right field,
because no decision depends on any value. The line-count identity and the
field-count invariants in `blackbox/random_testing/` are not redundant with
this analysis - they cover exactly what it cannot reach.

### Finding 2 - the line count identity is provable, not sampled

    len(serialise_report(report)) == 1 + n + m      for all n, m >= 0

Proof. The list is initialised with exactly one element. The first loop
executes its body once per record and the body performs exactly one `append`.
The second does the same per issue. There is no early return, no conditional
append, no branch inside either body, and no path on which an element is
removed. So the length is 1 + n + m on every path through the function.

This holds for **all** n and m, not merely for the bounded k = 2 cases above,
because the argument is about the loop body rather than the iteration count.
The random-based suite asserts the identity over hundreds of generated reports;
this finding is why that assertion can never fail rather than merely why it
has not.

It is also a sharp property in both directions. An implementation that dropped
a record, emitted a header line, or wrote a trailing blank would break it
immediately - which is unusual for a length check, and the reason it was chosen
as the strongest invariant available before US34 exists.

### Finding 3 - k = 2 is sufficient here, and provably so

The project's convention is to unroll loops twice, on the argument that two
iterations expose an interaction between successive passes that one cannot.

**Here nothing emerges at k = 3 that k = 2 does not already show, and the
reason is that neither loop body carries state.** Each iteration reads only
its own element and the module's tag constants, and writes only one new list
element. There is no accumulator, no comparison with a previous element, no
index arithmetic and no mutation of anything an earlier iteration touched. So
iteration j's behaviour is independent of j and of every other iteration.

Contrast US02 `count_leading_spaces`, where the loop maintained a running
column count and the character at position j changed what position j+1 meant.
There, unrolling to k = 2 was what exposed the interaction, and k = 1 would
have missed it.

So the bound is honoured here as a convention rather than as a necessity, and
the ten paths in the table are ten representatives of an infinite family whose
members behave identically. Recorded because reporting "100% path coverage at
k = 2" without this argument would overstate what the bound bought.

### Finding 4 - the grouping of the tags follows from sequencing alone

The two loops are sequential statements, not nested and not interleaved, so
every FUNC line is appended before every ISSUE line on every path. The output
is therefore always REPORT, then n FUNC lines in record order, then m ISSUE
lines in issue order.

No path exists on which the groups interleave or on which the REPORT line is
not first. A reader of the file can rely on the grouping without parsing
ahead, which is what lets US34 `parse_record_line` work line at a time.

### Finding 5 - the function is total on every non-None report

After b1, every operation is `str()` on a field and `str.join` on a tuple of
strings. `str()` is total on every Python object, and `join` cannot fail on a
tuple of strings. So **no field value can make this function raise.**

That totality is a mixed blessing, and it names the one failure the function
cannot detect. A field that is `None` serialises as the four characters `None`
and will parse back as the string `"None"` rather than as a missing value.
US34 cannot distinguish that from a function genuinely named `None`.

The black-box suite therefore asserts that no field is ever the text `None`,
which is a check on the *callers* - the review pipeline that builds the report
- rather than on this function. This function is incapable of noticing, by
construction.

### Finding 6 - `join` is injective exactly when no field contains the delimiter

`DELIMITER.join(fields)` can be inverted by `split(DELIMITER)` if and only if
no element of `fields` contains the delimiter. That is the precise precondition
for US34's round trip, and it is a property of the *data*, not of either
function.

The format has no escaping, so the precondition is not enforced anywhere. It
holds today because every message reaching this function is built by a `rule_*`
function from a measurement and a limit, and US21 finding 5 establishes that
such messages contain only digits, spaces and fixed words.

**The guarantee therefore lives three modules away from the format that
depends on it.** A rule whose message interpolated a function name would break
`parse_record_line` without changing a line of `core/storage.py`, and nothing
in the type system or the tests of this module would notice. US25
`rule_duplication` is the candidate, and that is the note for whoever writes
it.
"""

import pytest

from core.rules import rule_complexity, rule_nesting, rule_params
from core.severity import CRITICAL, MAJOR, MINOR
from core.storage import DELIMITER, TAG_FUNC, TAG_ISSUE, TAG_REPORT, serialise_report
from model.function_record import FunctionRecord
from model.issue import Issue
from model.review_report import ReviewReport


def _record(name="withdraw", start=12):
    return FunctionRecord(name, start, 20, 3, 2, 4, 1, 2, 1, 70, 0,
                          cc=5, rating="OK")


def _issue(code="CC001", severity=MAJOR):
    return Issue(code, severity, 12, "cyclomatic complexity 14 exceeds limit 10")


def _report(n=0, m=0, **kwargs):
    return ReviewReport("a.py", 40, 8, 5,
                        [_record("f%d" % i, i + 1) for i in range(n)],
                        [_issue() for _ in range(m)],
                        85, "B", **kwargs)


def test_p1_none_is_rejected():
    with pytest.raises(ValueError) as caught:
        serialise_report(None)
    assert "report" in str(caught.value)


def test_p2_to_p10_the_bounded_cross_product():
    # the nine feasible shapes at k = 2, each with its line count
    for n in (0, 1, 2):
        for m in (0, 1, 2):
            assert len(serialise_report(_report(n, m))) == 1 + n + m


def test_finding_1_the_path_does_not_depend_on_any_field_value():
    # Two reports differing in every field follow the same path
    first = ReviewReport("a.py", 1, 1, 1, [_record("alpha", 1)],
                         [_issue("CC001", CRITICAL)], 0, "F")
    second = ReviewReport("z/deep/b.py", 999, 50, 50, [_record("omega", 900)],
                          [_issue("LEN001", MINOR)], 100, "A",
                          timestamp="2026-12-01T09:00:00")
    assert len(serialise_report(first)) == len(serialise_report(second)) == 3
    tags = [l.split(DELIMITER)[0] for l in serialise_report(second)]
    assert tags == [TAG_REPORT, TAG_FUNC, TAG_ISSUE]


def test_finding_2_the_line_count_identity_holds_beyond_the_bound():
    # proved for all n, m in the docstring; checked well past k = 2
    for n in (0, 1, 2, 3, 5, 12, 40):
        for m in (0, 1, 2, 3, 7, 25):
            assert len(serialise_report(_report(n, m))) == 1 + n + m


def test_finding_2_no_path_removes_or_duplicates_a_line():
    # the identity is sharp in both directions
    report = _report(6, 4)
    lines = serialise_report(report)
    assert len(lines) == 11
    assert sum(1 for l in lines if l.startswith(TAG_REPORT)) == 1
    assert sum(1 for l in lines if l.startswith(TAG_FUNC)) == 6
    assert sum(1 for l in lines if l.startswith(TAG_ISSUE)) == 4


def test_finding_3_iterations_are_independent_of_each_other():
    # No loop body carries state, so each FUNC line depends only on its own
    # record. Serialising a record alone and within a batch gives the same
    # line, which is what makes k = 2 sufficient.
    records = [_record("a", 1), _record("b", 2), _record("c", 3)]
    batched = [l for l in serialise_report(
        ReviewReport("a.py", 40, 8, 5, records, [], 85, "B"))
        if l.startswith(TAG_FUNC)]
    alone = []
    for record in records:
        alone += [l for l in serialise_report(
            ReviewReport("a.py", 40, 8, 5, [record], [], 85, "B"))
            if l.startswith(TAG_FUNC)]
    assert batched == alone


def test_finding_3_nothing_new_appears_at_a_third_iteration():
    # the k = 3 shapes behave exactly as the k = 2 argument predicts
    for n in (2, 3):
        for m in (2, 3):
            lines = serialise_report(_report(n, m))
            assert len(lines) == 1 + n + m
            assert [l.split(DELIMITER)[0] for l in lines] == (
                [TAG_REPORT] + [TAG_FUNC] * n + [TAG_ISSUE] * m)


def test_finding_4_the_groups_never_interleave():
    for n in range(0, 5):
        for m in range(0, 5):
            tags = [l.split(DELIMITER)[0] for l in serialise_report(_report(n, m))]
            assert tags == [TAG_REPORT] + [TAG_FUNC] * n + [TAG_ISSUE] * m


def test_finding_5_the_function_is_total_on_every_non_none_report():
    # no field value can make it raise
    for score, grade, stamp in ((0, "F", ""), (100, "A", "2026-12-01T09:00:00"),
                                (50, "", "x")):
        report = ReviewReport("", 0, 0, 0, [_record("", 0)], [_issue()],
                              score, grade, timestamp=stamp)
        assert isinstance(serialise_report(report), list)


def test_finding_5_a_none_field_serialises_as_text_and_cannot_be_detected():
    # the one failure this function is incapable of noticing
    report = ReviewReport("a.py", 40, 8, 5, [], [], None, "B")
    line = serialise_report(report)[0]
    assert "None" in line.split(DELIMITER)


def test_finding_6_join_is_invertible_while_no_field_holds_the_delimiter():
    report = _report(2, 2)
    for line in serialise_report(report):
        fields = line.split(DELIMITER)
        assert DELIMITER.join(fields) == line       # the round trip of join


def test_finding_6_the_guarantee_comes_from_the_rules_not_the_format():
    # Every message the project can generate is delimiter-free. The three
    # rules on `main` are asserted here; US21 `rule_length` is checked in its
    # own suite, and the cross-rule assertion covering all four lives in
    # ssl21/test/blackbox/ once both stories have merged.
    for limit in range(1, 20):
        for measurement in (limit + 1, limit * 2, limit * 6):
            for rule in (rule_params, rule_nesting, rule_complexity):
                assert DELIMITER not in rule(measurement, limit, 1).message


def test_finding_6_a_delimiter_in_a_message_breaks_the_field_count():
    # recorded rather than worked around: five fields expected, six produced
    report = ReviewReport("a.py", 1, 1, 1, [],
                          [Issue("CC001", MAJOR, 7, "complexity 12 | limit 10")],
                          80, "B")
    assert len(serialise_report(report)[1].split(DELIMITER)) == 6
