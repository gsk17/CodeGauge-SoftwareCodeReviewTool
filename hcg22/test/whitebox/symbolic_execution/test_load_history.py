"""White-box tests for load_history - US36b, Harshita (hcg22).

Technique: symbolic execution, inter-procedural by inlining.
Function under test: core.storage.load_history(path).

**Symbolic inputs.** A symbolic path S, and through it a symbolic sequence of
lines. Each line is a symbolic string, and what matters about it is its tag
field F, its arity N, and whether its numeric fields are runs of digits.

The file-level tree has three leaves:

    Path  Path condition                   Witness            Returns
    P1    open(S) raises FileNotFound      "no/such.dat"      ([], 0)
    P2    open(S) raises another OSError   a directory        propagates
    P3    open(S) succeeds                 any readable file  the loop

Under P3, each line reaches exactly one of six leaves. Writing R for "the line
parses" and C for the current review:

    Leaf  Path condition                        Witness                     Effect
    Q1    not R, F = "REPORT"                   REPORT|a.py|x|8|5|85|B|     rejected, C := none
    Q2    not R, F != "REPORT"                  junk                        rejected
    Q3    R, tag = REPORT                       REPORT|a.py|40|8|5|85|B|    C := a new review
    Q4    R, tag != REPORT, C = none            FUNC|f|1|2|3|4|5|OK first   rejected
    Q5    R, tag = FUNC, C != none              FUNC|f|1|2|3|4|5|OK         a record
    Q6    R, tag = ISSUE, C != none             ISSUE|CC001|MAJOR|1|m       an issue

and `not R` itself decomposes into four disjoint conditions from the inlined
`parse_record_line`:

    c2  F not in {REPORT, FUNC, ISSUE}
    c3  N != the arity F declares
    d1  a numeric field is empty
    d2  a numeric field contains a non-digit

plus one that no input satisfies:

    c1  the line is None                  INFEASIBLE

**Nine leaves in all, eight feasible.**

### Finding 1 - the third dead branch in the project, and the first dead by type

`parse_record_line` raises `ValueError` when handed None, and its docstring
argues the case at length: *"data faults return, caller faults raise... this is
the only function in the project that splits the difference."*

`load_history` is its only caller. The lines come from
`handle.read().splitlines()`, whose postcondition is a list of strings. **No
file makes that branch reachable**, so the distinction US34 drew has, today,
exactly zero live instances.

That does not make the guard wrong - a future caller could pass None, and the
guard is what would tell them so. It makes the *claim* untested by anything but
a direct call. The black-box suite at US34 calls it directly and the branch is
covered there; through the pipeline it is dead.

**The proof is of a different kind from the project's other two dead branches.**
US13 `nesting_penalty` and US09 `scan_file` both had guards no *integer* could
satisfy, and the proof was arithmetic - a system with no model. Here the proof
is a postcondition: `splitlines` returns strings. There is no inequality to
solve and no solver to refuse. Three dead branches, two proved by arithmetic
and one by type, and the type argument is the cheaper and the stronger.

### Finding 2 - the one path condition that contradicts itself in plain English

Q1 is reached when **the line could not be parsed and its first field says
REPORT**. Read aloud that is a contradiction; as a path condition it is
perfectly consistent, because `parse_record_line` rejects for four reasons and
only one of them - c2 - is about the tag. A line can carry a sound tag and
unsound numbers, and that is the ordinary case for a half-written file.

The decision has to be there. A rejected REPORT line starts a review that
cannot be built, so the FUNC and ISSUE lines after it must be rejected rather
than attached to the previous review.

**Its limit is exactly the clause it tests.** When the damage reaches the tag
field itself, Q1's condition is false, the line falls to Q2, and `current` is
left open - so a damaged REPORT's followers join the *previous* review. The
counts still balance, which is why no invariant catches it, and the docstring
records it. It is the same shape of fault as US34's tag asymmetry, and the same
cause: **the tag is the only thing in this format that nothing cross-checks.**

### Finding 3 - four ways to be unreadable, one number to report them

c2, c3, d1 and d2 are four disjoint, independently satisfiable conditions, and
all four converge on the same two leaves. The function returns a count, so a
caller comparing it against what `save_review` reported learns **how much** of a
history has decayed and nothing about **why**.

That is a deliberate narrowing and it is worth naming. The story asked for
decay *detection*; this is detection, not diagnosis. A caller wanting the
reason would need the rejected lines themselves, which means returning them -
and a function that returned every bad line would hand its caller the problem
US33's format was designed to contain.

### Finding 4 - the accounting identity is an invariant, not a path property

On every feasible path:

    sum(1 + len(records) + len(issues) for each report) + rejected == len(lines)

Every line increments exactly one of the two sides: it becomes a report, a
record, an issue, or a rejection. There is no leaf that consumes a line without
accounting for it and none that accounts for a line twice.

**A property true on every path is proved by the case analysis, not by
walking.** Enumerating the eight leaves confirms it eight times; what
establishes it is that the six per-line leaves partition the lines. This is the
second invariant of that kind in the cycle, after US38's fixed line count, and
the two were found the same way - by reading the control flow rather than by
solving a condition.

### Finding 5 - what the tree cannot see

Q3's path condition constrains the tag field and the arity. It says nothing
about whether the two **agree in meaning**, because nothing in the format
records what a line was meant to be beyond its tag.

So a FUNC line whose tag is corrupted to REPORT satisfies Q3 exactly: eight
fields, four numeric, all digits. It starts a new review named after a function,
and `rejected` stays at zero. Every branch behaves correctly and the history is
wrong.

No path-based technique can find this, because there is no incorrect path. It
was found at US34 by comparing a line against what wrote it, and it is pinned in
the black-box suite for the same reason.
"""

import io
import os

import pytest

from core.severity import MAJOR
from core.storage import DELIMITER, TAG_REPORT, load_history, save_review
from model.function_record import FunctionRecord
from model.issue import Issue
from model.review_report import ReviewReport

GOOD_REPORT = "REPORT|a.py|40|8|5|85|B|"
GOOD_FUNC = "FUNC|withdraw|12|20|3|2|5|OK"
GOOD_ISSUE = "ISSUE|CC001|MAJOR|12|complexity 14 exceeds limit 10"

#: one witness per way of being unreadable, from the inlined callee
UNREADABLE = (
    ("c2", "SUMMARY|1|2|3"),                       # unknown tag
    ("c3", "FUNC|withdraw|12|20"),                 # wrong arity
    ("d1", "FUNC|withdraw||20|3|2|5|OK"),          # an empty count
    ("d2", "FUNC|withdraw|x|20|3|2|5|OK"),         # a non-digit count
)


def _record(name="withdraw", start=12):
    return FunctionRecord(name, start, 20, 3, 2, 4, 1, 2, 1, 70, 0,
                          cc=5, rating="OK")


def _report(name="a.py", records=None, issues=None):
    return ReviewReport(name, 40, 8, 5, records or [],
                        issues or [], 85, "B")


def _write(tmp_path, lines, name="reviews.dat"):
    path = tmp_path / name
    text = "" if not lines else "\n".join(lines) + "\n"
    io.open(str(path), "w", encoding="utf-8", newline="\n").write(text)
    return str(path)


# --------------------------------------------------------------------------
# The three file-level leaves.
# --------------------------------------------------------------------------


def test_p1_a_missing_file():
    assert load_history(os.path.join("no", "such", "history.dat")) == ([], 0)


def test_p2_another_oserror_propagates(tmp_path):
    with pytest.raises(OSError):
        load_history(str(tmp_path))


def test_p3_a_readable_file_reaches_the_loop(tmp_path):
    reports, rejected = load_history(_write(tmp_path, [GOOD_REPORT]))
    assert len(reports) == 1
    assert rejected == 0


# --------------------------------------------------------------------------
# The six per-line leaves, one witness each.
# --------------------------------------------------------------------------


def test_q1_unreadable_with_a_report_tag(tmp_path):
    path = _write(tmp_path, ["REPORT|a.py|x|8|5|85|B|", GOOD_FUNC])
    assert load_history(path) == ([], 2)


def test_q2_unreadable_with_any_other_tag(tmp_path):
    reports, rejected = load_history(_write(tmp_path, ["junk"]))
    assert (reports, rejected) == ([], 1)


def test_q3_a_report_line(tmp_path):
    reports, rejected = load_history(_write(tmp_path, [GOOD_REPORT]))
    assert reports[0].file_name == "a.py"
    assert rejected == 0


def test_q4_an_orphan(tmp_path):
    assert load_history(_write(tmp_path, [GOOD_FUNC])) == ([], 1)
    assert load_history(_write(tmp_path, [GOOD_ISSUE], "i.dat")) == ([], 1)


def test_q5_a_func_line_under_a_report(tmp_path):
    reports, rejected = load_history(_write(tmp_path, [GOOD_REPORT, GOOD_FUNC]))
    assert [r.name for r in reports[0].records] == ["withdraw"]
    assert rejected == 0


def test_q6_an_issue_line_under_a_report(tmp_path):
    reports, rejected = load_history(_write(tmp_path, [GOOD_REPORT, GOOD_ISSUE]))
    assert [i.code for i in reports[0].issues] == ["CC001"]
    assert rejected == 0


# --------------------------------------------------------------------------
# Finding 1 - c1 is dead, and the proof is a postcondition.
# --------------------------------------------------------------------------


def test_c1_cannot_be_reached_by_any_file(tmp_path):
    # splitlines() yields strings. Checked over every witness in this suite,
    # including the pathological ones, and no call raises.
    lines = [GOOD_REPORT, GOOD_FUNC, GOOD_ISSUE, "", "junk", "|", "|||||||",
             "REPORT", "REPORT|a.py|x|8|5|85|B|"] + \
            [line for _, line in UNREADABLE]
    path = _write(tmp_path, lines)
    reports, rejected = load_history(path)              # must not raise
    assert rejected > 0
    for line in io.open(path, encoding="utf-8").read().splitlines():
        assert isinstance(line, str)


def test_the_guard_is_only_reachable_by_calling_the_callee_directly():
    from core.storage import parse_record_line
    with pytest.raises(ValueError) as caught:
        parse_record_line(None)
    assert "line" in str(caught.value)


# --------------------------------------------------------------------------
# Finding 2 - Q1's condition, and the clause it cannot test.
# --------------------------------------------------------------------------


def test_q1_requires_both_clauses(tmp_path):
    # unreadable and tagged REPORT: the followers are rejected
    both = _write(tmp_path, ["REPORT|a.py|x|8|5|85|B|", GOOD_FUNC], "both.dat")
    assert load_history(both) == ([], 2)

    # unreadable, tagged otherwise: the current review stays open
    other = _write(tmp_path, [GOOD_REPORT, "junk", GOOD_FUNC], "other.dat")
    reports, rejected = load_history(other)
    assert rejected == 1
    assert len(reports[0].records) == 1


def test_the_clause_fails_when_the_tag_itself_is_damaged(tmp_path):
    # the recorded limitation: Q2 instead of Q1, so the FUNC line joins the
    # review before the damaged one
    path = _write(tmp_path, [GOOD_REPORT, "corrupted", GOOD_FUNC])
    reports, rejected = load_history(path)
    assert rejected == 1
    assert len(reports) == 1
    assert [r.name for r in reports[0].records] == ["withdraw"]


def test_a_sound_tag_with_unsound_numbers_is_the_ordinary_case(tmp_path):
    # which is why Q1 exists at all: tag intact, numbers not
    line = "REPORT|a.py|x|8|5|85|B|"
    assert line.split(DELIMITER)[0] == TAG_REPORT
    assert load_history(_write(tmp_path, [line])) == ([], 1)


# --------------------------------------------------------------------------
# Finding 3 - four ways in, one number out.
# --------------------------------------------------------------------------


def test_the_four_ways_of_being_unreadable_are_indistinguishable(tmp_path):
    counts = set()
    for name, line in UNREADABLE:
        reports, rejected = load_history(
            _write(tmp_path, [GOOD_REPORT, line], "%s.dat" % name))
        assert len(reports) == 1
        assert reports[0].records == []
        counts.add(rejected)
    assert counts == {1}                   # the same answer, four causes


# --------------------------------------------------------------------------
# Finding 4 - the accounting identity, on every leaf.
# --------------------------------------------------------------------------


def test_the_identity_holds_for_every_combination_of_leaves(tmp_path):
    pieces = [GOOD_REPORT, GOOD_FUNC, GOOD_ISSUE, "junk",
              "REPORT|a.py|x|8|5|85|B|"] + [line for _, line in UNREADABLE]
    for index in range(len(pieces)):
        lines = pieces[index:] + pieces[:index]
        path = _write(tmp_path, lines, "rot%d.dat" % index)
        reports, rejected = load_history(path)
        accounted = sum(1 + len(r.records) + len(r.issues) for r in reports)
        assert accounted + rejected == len(lines), index


def test_no_line_is_counted_twice_or_dropped(tmp_path):
    path = _write(tmp_path, [])
    save_review(_report(records=[_record()]), path)
    written = io.open(path, encoding="utf-8").read().splitlines()
    reports, rejected = load_history(path)
    accounted = sum(1 + len(r.records) + len(r.issues) for r in reports)
    assert accounted == len(written)
    assert rejected == 0


# --------------------------------------------------------------------------
# Finding 5 - the agreement the path condition does not require.
# --------------------------------------------------------------------------


def test_a_func_line_retagged_as_a_report_satisfies_q3(tmp_path):
    # eight fields, four numeric, every digit a digit: nothing to reject
    line = TAG_REPORT + GOOD_FUNC[len("FUNC"):]
    path = _write(tmp_path, [GOOD_REPORT, line])
    reports, rejected = load_history(path)
    assert rejected == 0
    assert len(reports) == 2
    assert reports[1].file_name == "withdraw"
