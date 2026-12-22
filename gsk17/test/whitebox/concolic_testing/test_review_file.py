"""White-box tests for review_file - US37, Gunjan (gsk17).

Technique: concolic (dynamic symbolic) execution, compositional at the seams.
Function under test: cli.review.review_file(path, thresholds).

Seeded with **a file from this repository**: `core/line_metrics.py`, reviewed
against the project's default thresholds. Every previous walk in this project
was seeded with a constructed input; this one starts where a user would.

    It.  Input                                  Negated                   Next
    1    core/line_metrics.py, defaults         ratio >= minimum          strip the comments
    2    the same file with comments removed    code > 0                  empty the file
    3    an empty file                          |records| > 0 is false    one function
    4    one small function, no comments        params <= limit           widen the signature
    5    a wide signature                       depth <= limit            nest it
    6    a nested function                      loc <= limit             lengthen it
    7    a long function                        longest <= limit          one long line
    8    a function with a long line            cc <= limit               add decisions
    9    all five rules firing                  critical < 3              push three to CRITICAL
    10   three criticals, raw above 40          score > 40                a second bad function
    11   two bad functions, score at the floor  thresholds != None        pass None
    12   (None thresholds)                      open succeeds             a missing path
    13   (a missing path)                      none                      -

Thirteen iterations. **Every leaf of `review_file`'s own tree, every rule, and
every severity band - and the walk never enumerated the inlined tree.**

### Finding 1 - the seed was a real file, and the tool got it wrong

This is the first time in the project that the pipeline has been run on
ordinary source rather than on a constructed input, and iteration 1 answers a
question none of the constructed seeds could: **does the tool stay quiet on its
own code?**

It does not. `core/line_metrics.py` - 74 lines, two small validated functions,
documented at length - is scored **59, grade C**, with four issues:

    DOC001  MAJOR     line  1   comment ratio 1% is below minimum 10%
    NEST001 CRITICAL  line 10   nesting depth 6 exceeds limit 3
    CC001   MINOR     line 45   cyclomatic complexity 14 exceeds limit 10
    NEST001 CRITICAL  line 45   nesting depth 6 exceeds limit 3

Every one of the four is false, and the walk traced each to its cause.

**1. Docstrings are classified as code.** `classify_line` (US01) recognises `#`
and nothing else, so the file's 73 docstring and code lines count as code and
its single `#` line is the only comment. The measured ratio is 1%. The file is
one of the most heavily documented in the repository.

**2. Prose is counted as boolean operators.** `_measure` counts `" and "` and
`" or "` in every code line, and a docstring is a code line, so eleven
occurrences of the English words *and* and *or* inside `depth_from_indent`'s
documentation become eleven decision points. Its cyclomatic complexity is
reported as 14; it has two `if` statements and a real complexity of 3.

**3. A continuation line is measured as nesting.** The deepest "nesting" in
both functions is a wrapped `raise` whose second line is aligned under the
opening parenthesis at column 25, which `depth_from_indent` reads as level 6.
Nothing in either function is nested more than two deep.

The third is not a docstring problem and it was **predicted in writing**.
`depth_from_indent`'s own docstring says: *"a continuation line, a hand-aligned
argument list or a file mixing conventions all produce widths that are not
whole levels"*. US03 recorded the hazard, US09 wired the measurement up to it
anyway, and nothing between the two noticed, because no test before this one
measured a file written in the project's own house style.

**All three are recorded as defects rather than fixed here.** The root cause of
the first two is in `core/scanner.py`'s `classify_line`, which is Sprint 1 code
with seven suites of its own, and a change there moves numbers in every
downstream story. That is a scoped piece of work for the hardening week, not
something to slip into a commit that is supposed to be adding tests.

What iteration 1 establishes is the thing thirty stories of unit testing could
not: **every stage of this pipeline satisfies its own contract, and the tool
still mis-measures ordinary Python.** That is the single strongest argument in
this project for integration-level testing, and it cost one real file.

### Finding 2 - the walk degrades one measurement at a time, which the Gray
codes could not do

US18 and US38 both produced Gray codes, because their conditions were
independent: flipping one changed one. Here the conditions are **not**
independent, because they are all read from one file. Adding nesting adds
lines, which moves `loc`; adding decisions adds `if` statements, which adds
nesting.

So iterations 4 to 8 cannot be a Gray code. Each negation asks for a file
satisfying one more constraint than the last, and the natural answer is to
*accumulate* - iteration 8's file trips all five rules because nothing it added
could take away what iterations 4 to 7 put in.

**That is the practical difference between a cube and a pipeline.** A cube's
conditions can be set one at a time; a pipeline's conditions are coupled through
the input, and the walk accumulates instead of toggling. Recorded because it is
the first time the project's own technique produced a visibly different
exploration for a structural reason rather than an accidental one.

### Finding 3 - iteration 10 had to add a function, and that is Finding 2 of
the symbolic suite arriving from the other direction

Negating `score > CAPPED_SCORE` at iteration 10 asks for a file whose raw score
is at or below 40 with three criticals present. No edit to a **single**
function satisfies it: five rules plus the file rule cap the penalty at 90, and
three criticals plus the rest of one function cannot push the raw score below
40 while keeping the critical count at three.

The solver's answer is to add a second function. That is the same bound the
symbolic suite derived arithmetically - `score >= 100 - 15 * (5n + 1)` - reached
here by failing to satisfy a constraint rather than by computing. **Two
techniques, one result, neither borrowed from the other**, which is the
strongest form the project's cross-checking takes.

### Finding 4 - no negation was refused, and that is unexpected

US09 `scan_file` is inlined into this function, and US09's own walk refused a
negation: its `relative > 0` guard is dead. Reaching that guard through
`review_file` would require a file whose function body is indented *less* than
its header, which `scan_file`'s `_body_end` already excludes - so the dead code
is still dead, and still dead for the same reason.

But no negation **in this walk** was refused, because no negation in this walk
reached that guard: the thirteen conditions negated are all in `review_file`,
the rules, and the scorer. **A compositional walk inherits its callees'
unreachable code without re-deriving it**, which is the cost of not building the
inlined tree and the reason US09's finding is cited rather than repeated.

### Finding 5 - what thirteen iterations did not touch

Four of the seven thresholds were never varied. The walk changed the *file* to
satisfy each negation, because that is the input a user varies; it could
equally have changed the limits, and a walk seeded with a strict `Thresholds`
would reach the same leaves by making the code look worse without editing it.

The two are not equivalent in one respect, and it is the respect that matters
for the report: **a limit can be set to a value no file can satisfy**, and a
file cannot be written to satisfy a limit that is already impossible. US23's
unsatisfiable `comment_ratio_min = 150` is exactly that case, and no walk over
files will ever find it.
"""

import os

import pytest

from cli.review import review_file
from core.rules import (
    CODE_COMMENTS,
    CODE_COMPLEXITY,
    CODE_LENGTH,
    CODE_LINE_LENGTH,
    CODE_NESTING,
    CODE_PARAMS,
)
from core.scoring import CAPPED_SCORE, CRITICAL_CAP_COUNT, WORST_SCORE
from core.severity import CRITICAL, INFO, MAJOR, MINOR
from model.thresholds import Thresholds

#: iteration 1's seed: a real file from this repository
SEED = os.path.join("core", "line_metrics.py")


def _write(tmp_path, lines, name):
    path = tmp_path / name
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)


SMALL = ["def small(a):", "    return a"]
WIDE = ["def wide(%s):" % ", ".join("p%d" % i for i in range(6)), "    return p0"]
NESTED = ["def nested(x):", "    if x:", "        if x:", "            if x:",
          "                return x"]
LONG = ["def long_one(x):"] + ["    y%d = %d" % (i, i) for i in range(60)]
WIDE_LINE = ["def wide_line(x):", "    y = " + " + ".join(["1"] * 60)]


def _all_five(name="tangled"):
    """Iteration 9: one function on which all five per-function rules fire."""
    lines = ["def %s(%s):" % (name, ", ".join("p%d" % i for i in range(6)))]
    lines += ["    if a and b:", "        if c:", "            if d:",
              "                if e:", "                    return f"]
    lines += ["    y = " + " + ".join(["1"] * 60)]
    lines += ["    if a or b:", "        pass"] * 5
    lines += ["    z%d = %d" % (i, i) for i in range(60)]
    return lines


def _three_criticals(name="awful"):
    """Iteration 10: exactly three CRITICAL issues on an otherwise clean file."""
    lines = ["# a comment"] * 30
    lines += ["def %s(%s):" % (name, ", ".join("p%d" % i for i in range(40)))]
    lines += ["    " + "    " * level + "if x:" for level in range(12)]
    lines += ["    y = " + " + ".join(["1"] * 120)]
    return lines


def _worst(name="dire"):
    """Iteration 11: a function bad in every way, at CRITICAL throughout."""
    lines = ["def %s(%s):" % (name, ", ".join("p%d" % i for i in range(40)))]
    lines += ["    if a and b and c and d and e and g and h and i and j:"]
    lines += ["    " + "    " * level + "if x:" for level in range(12)]
    lines += ["    y = " + " + ".join(["1"] * 120)]
    lines += ["    z%d = %d" % (i, i) for i in range(300)]
    return lines


# --------------------------------------------------------------------------
# Iteration 1 - the seed, which is a real file.
# --------------------------------------------------------------------------


def test_iteration_1_the_tool_misjudges_its_own_source():
    # Pinned as found. Fixing it is defect work in core/scanner.py; this
    # records the behaviour so the fix has something to change.
    report = review_file(SEED, Thresholds())
    codes = [issue.code for issue in report.issues]
    assert CODE_COMMENTS in codes          # 1% measured on a documented file
    assert CODE_NESTING in codes           # a wrapped raise, read as level 6
    assert CODE_COMPLEXITY in codes        # prose "and"/"or" as decisions
    assert report.score < 100
    assert len(report.records) >= 2


def test_the_cause_docstrings_are_classified_as_code():
    from core.scanner import classify_line
    prose = '    **The result is floored, not rounded.** 28 comments in 170'
    assert classify_line(prose) == "code"
    assert classify_line("    # a real comment") == "comment"
    lines = open(SEED, encoding="utf-8").read().splitlines()
    comments = sum(1 for line in lines if classify_line(line) == "comment")
    code = sum(1 for line in lines if classify_line(line) == "code")
    # The file is documented at length and almost none of it is seen as such.
    # Stated as a ratio rather than as a count of `#` lines: the count is
    # incidental - adding one constant with a `#:` comment changes it - and
    # the defect is that the measured ratio bears no relation to how well the
    # file is actually documented.
    assert code > 60
    assert comments * 100 // (comments + code) < 10


def test_the_cause_prose_counts_as_boolean_operators():
    from core.scanner import _BOOL_OPERATORS, classify_line
    prose = "    is written to, and returns how many whole levels that width"
    assert classify_line(prose) == "code"
    assert sum(prose.count(operator) for operator in _BOOL_OPERATORS) == 1


def test_the_cause_a_continuation_line_reads_as_nesting(tmp_path):
    # the hazard US03's own docstring predicted, reaching a rule for the
    # first time at US37
    source = ["def validated(value):",
              "    if value < 0:",
              '        raise ValueError("value must not be negative, got %r"',
              "                         % (value,))",
              "    return value"]
    report = review_file(_write(tmp_path, source, "cont.py"), Thresholds())
    assert report.records[0].max_depth > 2
    assert any(i.code == CODE_NESTING for i in report.issues)


# --------------------------------------------------------------------------
# Iterations 2 and 3 - the file-level leaves.
# --------------------------------------------------------------------------


def test_iteration_2_the_comments_removed(tmp_path):
    source = [line for line in
              open(SEED, encoding="utf-8").read().splitlines()
              if not line.strip().startswith("#")]
    source = [line for line in source if '"""' not in line]
    report = review_file(_write(tmp_path, source, "stripped.py"), Thresholds())
    assert any(i.code == CODE_COMMENTS for i in report.issues)


def test_iteration_3_an_empty_file(tmp_path):
    report = review_file(_write(tmp_path, [""], "empty.py"), Thresholds())
    assert report.issues == []
    assert report.records == []
    assert report.score == 100


# --------------------------------------------------------------------------
# Iterations 4 to 8 - one rule added per step, and never taken away.
# --------------------------------------------------------------------------


def test_iteration_4_a_wide_signature(tmp_path):
    codes = {i.code for i in
             review_file(_write(tmp_path, WIDE, "w.py"), Thresholds()).issues}
    assert CODE_PARAMS in codes


def test_iteration_5_a_nested_function(tmp_path):
    codes = {i.code for i in
             review_file(_write(tmp_path, NESTED, "n.py"), Thresholds()).issues}
    assert CODE_NESTING in codes


def test_iteration_6_a_long_function(tmp_path):
    codes = {i.code for i in
             review_file(_write(tmp_path, LONG, "l.py"), Thresholds()).issues}
    assert CODE_LENGTH in codes


def test_iteration_7_a_long_line(tmp_path):
    codes = {i.code for i in
             review_file(_write(tmp_path, WIDE_LINE, "wl.py"),
                         Thresholds()).issues}
    assert CODE_LINE_LENGTH in codes


def test_iteration_8_a_complex_function(tmp_path):
    codes = {i.code for i in
             review_file(_write(tmp_path, _all_five(), "c.py"),
                         Thresholds()).issues}
    assert CODE_COMPLEXITY in codes


def test_iteration_9_all_five_rules_at_once(tmp_path):
    report = review_file(_write(tmp_path, _all_five(), "five.py"), Thresholds())
    codes = {i.code for i in report.issues}
    assert {CODE_COMPLEXITY, CODE_NESTING, CODE_PARAMS, CODE_LENGTH,
            CODE_LINE_LENGTH} <= codes


def test_the_accumulation_is_real_nothing_was_taken_away(tmp_path):
    # iterations 4 to 9 each add a code and keep the ones before it
    path = _write(tmp_path, _all_five(), "acc.py")
    codes = {i.code for i in review_file(path, Thresholds()).issues}
    for code in (CODE_PARAMS, CODE_NESTING, CODE_LENGTH, CODE_LINE_LENGTH,
                 CODE_COMPLEXITY):
        assert code in codes


# --------------------------------------------------------------------------
# Iterations 10 and 11 - the scorer's two adjustments.
# --------------------------------------------------------------------------


def test_iteration_10_three_criticals_and_the_cap(tmp_path):
    report = review_file(_write(tmp_path, _three_criticals(), "cap.py"),
                         Thresholds())
    criticals = sum(1 for i in report.issues if i.severity == CRITICAL)
    assert criticals == CRITICAL_CAP_COUNT
    assert report.score == CAPPED_SCORE


def test_iteration_11_a_second_function_was_needed_to_reach_the_floor(tmp_path):
    one = review_file(_write(tmp_path, _worst("only"), "one.py"), Thresholds())
    assert one.score > WORST_SCORE

    two = review_file(_write(tmp_path, _worst("first") + _worst("second"),
                             "two.py"), Thresholds())
    assert two.score == WORST_SCORE


# --------------------------------------------------------------------------
# Iterations 12 and 13 - the guards, reached last as always.
# --------------------------------------------------------------------------


def test_iteration_12_none_thresholds():
    with pytest.raises(ValueError) as caught:
        review_file(SEED, None)
    assert "thresholds" in str(caught.value)


def test_iteration_13_a_missing_path(tmp_path):
    with pytest.raises(OSError):
        review_file(str(tmp_path / "gone.py"), Thresholds())


# --------------------------------------------------------------------------
# Finding 4 - the callee's dead code is inherited, not re-derived.
# --------------------------------------------------------------------------


def test_the_scanner_guard_stays_dead_through_the_pipeline(tmp_path):
    # US09 proved the `relative > 0` guard unreachable: a body line is never
    # indented less than its header, because _body_end ends the body at the
    # first line that is not. The line after the body belongs to no record.
    source = ["def outer(a):", "    return a", "x = 1"]
    report = review_file(_write(tmp_path, source, "dead.py"), Thresholds())
    assert [r.name for r in report.records] == ["outer"]
    assert report.records[0].loc == 1                   # "x = 1" is excluded
    assert report.records[0].max_depth == 1             # one level, never less


# --------------------------------------------------------------------------
# Finding 5 - the limits were never varied, and one of them cannot be satisfied.
# --------------------------------------------------------------------------


def test_the_same_leaves_are_reachable_by_tightening_instead(tmp_path):
    # the walk edited files; tightening the limits reaches the same leaves
    # one comment, so the file rule is satisfiable at all: a file with code
    # and no comments fails every minimum of 1 or more
    path = _write(tmp_path, ["# a comment"] + WIDE, "wide.py")
    lenient = Thresholds(param_limit=10, comment_ratio_min=1)
    assert [i.code for i in review_file(path, lenient).issues] == []
    strict = Thresholds(complexity_limit=1, nesting_limit=2, param_limit=2,
                        function_loc_limit=1, line_length_limit=20,
                        comment_ratio_min=90)
    codes = {i.code for i in review_file(path, strict).issues}
    assert CODE_PARAMS in codes
    assert CODE_COMMENTS in codes
    assert CODE_LINE_LENGTH in codes


def test_a_limit_no_file_can_satisfy_is_not_reachable_by_editing_a_file(tmp_path):
    # the comment ratio is a percentage, so 150 is unsatisfiable by construction
    impossible = Thresholds(comment_ratio_min=150)
    for lines in (["# a", "x = 1"], ["# a"] * 50 + ["x = 1"],
                  ["# a"] * 500 + ["x = 1"]):
        report = review_file(_write(tmp_path, lines, "imp.py"), impossible)
        assert [i.code for i in report.issues] == [CODE_COMMENTS]


def test_no_severity_is_ever_info_through_the_pipeline(tmp_path):
    for lines, name in ((SMALL, "a.py"), (WIDE, "b.py"), (NESTED, "c.py"),
                        (_all_five(), "d.py"), (_worst(), "e.py")):
        report = review_file(_write(tmp_path, lines, name), Thresholds())
        for issue in report.issues:
            assert issue.severity in (MINOR, MAJOR, CRITICAL)
            assert issue.severity != INFO
