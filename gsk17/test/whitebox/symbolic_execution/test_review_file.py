"""White-box tests for review_file - US37, Gunjan (gsk17).

Technique: symbolic execution, compositional rather than exhaustive.
Function under test: cli.review.review_file(path, thresholds).

**Symbolic inputs.** A symbolic path S, a symbolic `Thresholds` with seven
symbolic limits, and - through `scan_file` - a symbolic file: symbolic counts
for code, comment and blank lines, and a symbolic sequence of records each
carrying eleven symbolic integers.

    Path  Path condition                              Witness              Returns
    P1    thresholds = None                           (any, None)          ValueError
    P2    open(S) fails                               a missing path       OSError
    P3    code = 0                                    an empty file        no file issue
    P4    code > 0, ratio >= minimum                  a commented file     no file issue
    P5    code > 0, ratio < minimum                   a bare file          DOC001 at line 1
    P6    |records| = 0                               no functions         no per-function rules
    P7    |records| > 0                               any function         five rules per record

`review_file`'s own tree is seven leaves. The inlined tree is not.

### Finding 1 - the first story where the inlined tree is not worth building

Twenty-six functions are reached. Each of the five per-function rules has four
outcomes, `complexity_rating` has eight, and the file-level rule has four, so a
file with **one** function already carries

    4^5  x  4  x  8  =  32,768

leaf combinations, multiplied again per further function and again by
`scan_file`'s own paths. The tree is finite and completely useless: every one
of those combinations is a composition of contracts that were enumerated,
witnessed and covered in their own stories.

So the analysis is compositional. **Each stage's tree is cited; only the seams
are solved.** That is a methodological change rather than a shortcut, and the
two results below are the argument for it - neither is visible in any single
stage, and both fall out of composing two of them.

### Finding 2 - a file with one function can never score zero

A review of a file with n functions has at most **5n + 1** issues: five
per-function rules fire at most once each per function, and `rule_comment_ratio`
fires at most once for the file. Every issue costs at most `CRITICAL_WEIGHT`,
which is 15. So

    score >= 100 - 15 * (5n + 1)

For n = 1 that is 100 - 90 = **10**, and the bound is tight: a single function
can be built that trips all five rules at CRITICAL with the file rule also
CRITICAL, and it scores exactly 10. **`WORST_SCORE` is unreachable through the
pipeline for a one-function file**, and two functions are needed to reach 0.

US29 `score_from_issues` floors the score at 0 and its own suite reaches the
floor directly, with `(10, 0, 0, 0)`. No file produces ten critical issues from
one function, because no file *can*. The floor is correct, defensive and - for
the commonest input a reviewer looks at, a module with one function in it -
dead.

That is a composition result: it needs the rule count from `core.rules`, the
weight from `core.scoring`, and the record structure from `core.scanner`, and
no one of the three can state it.

### Finding 3 - the critical cap binds in a window 15 points wide

`score_from_issues` lowers a score to `CAPPED_SCORE` when three or more
critical issues are present *and* the raw score is above 40. Three criticals
already cost 45, so the cap lowers the score only when the remaining issues
cost **less than 15 further points**:

| other penalty | raw | capped |
|---|---|---|
| 0 to 14 | 55 down to 41 | yes, to 40 |
| 15 | 40 | already there |
| 16+ | below 40 | no |

With four criticals the raw score is 40 exactly and the cap never lowers
anything; with five it is 25 and the cap is irrelevant. **The cap is live only
at exactly three critical issues and a nearly clean file otherwise** - which is
reachable, and is pinned below with a witness.

So the decision US29's docstring spends twenty lines defending, the one that
distinguishes "lower to 40" from "set to 40", governs a 15-point window at one
exact critical count. The defence is right and the window is narrow, and both
facts are worth having.

### Finding 4 - the new guard is load-bearing on exactly one input

`_file_issues` returns early when `code_lines == 0`. Enumerating what reaches
the comment rule without it:

| code | comments | ratio | fires at the default minimum of 10 |
|---|---|---|---|
| 0 | 0 | 0 | yes - the empty file |
| 0 | c > 0 | 100 | no |
| k > 0 | 0 | 0 | yes, correctly |

**The guard changes the answer for one input in the whole domain**: the file
with nothing in it. For a comments-only file the ratio is already 100 and the
rule is silent anyway, so the guard is redundant there.

Branch coverage sees the guard taken and reports it covered by any empty file.
Only the arithmetic shows that it matters once - and this is the sharpest
example in the project of coverage and consequence coming apart.

The guard also has one further effect, which is a consequence of a known
defect. `comment_ratio_min` may be set above 100 - `Thresholds.validate`
accepts 150, the open item recorded at US23 - and at such a minimum a
comments-only file would report DOC001, since 100 < 150. The guard suppresses
that too. **It is masking a symptom of the missing ceiling, not fixing it**, and
the fix remains where US23 put it: a ceiling in `Thresholds.validate`.

### Finding 5 - the clock appears in no path condition

`datetime.now()` is the one non-deterministic value in the pipeline, and it is
read **after** the last decision and written straight into the report. It is in
no path condition, so it cannot change which path any input takes.

That is why two reviews of an unchanged file are equal in every field but one,
and it is also why the non-determinism costs the analysis nothing: a value that
no decision reads is a value symbolic execution can ignore. Had the timestamp
been used to order anything, or compared with a stored one, every path
condition in this tree would have carried the clock and none of them would have
been solvable.
"""

import pytest

from cli.review import FILE_LINE, TIMESTAMP_FORMAT, review_file
from core.rules import (
    CODE_COMMENTS,
    CODE_COMPLEXITY,
    CODE_LENGTH,
    CODE_LINE_LENGTH,
    CODE_NESTING,
    CODE_PARAMS,
)
from core.scoring import (
    CAPPED_SCORE,
    CRITICAL_CAP_COUNT,
    CRITICAL_WEIGHT,
    WORST_SCORE,
    score_from_issues,
)
from core.severity import CRITICAL, INFO, MAJOR, MINOR
from model.thresholds import Thresholds

#: five per-function rules plus one per file
RULES_PER_FUNCTION = 5
RULES_PER_FILE = 1


def _write(tmp_path, lines, name="sample.py"):
    path = tmp_path / name
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)


def _worst_function(name="tangled", params=40):
    """One function that trips all five per-function rules at CRITICAL."""
    lines = ["def %s(%s):" % (name, ", ".join("p%d" % i for i in range(params)))]
    lines += ["    if a and b and c and d and e and g and h and i and j:"]
    lines += ["    " + "    " * level + "if x:" for level in range(12)]
    lines += ["    y = " + " + ".join(["1"] * 120)]
    lines += ["    z = %d" % index for index in range(300)]
    return lines


# --------------------------------------------------------------------------
# The seven leaves of review_file's own tree.
# --------------------------------------------------------------------------


def test_p1_none_thresholds(tmp_path):
    with pytest.raises(ValueError) as caught:
        review_file(_write(tmp_path, ["# c", "x = 1"]), None)
    assert "thresholds" in str(caught.value)


def test_p2_a_path_that_cannot_be_opened(tmp_path):
    with pytest.raises(OSError):
        review_file(str(tmp_path / "gone.py"), Thresholds())


def test_p3_no_code_lines(tmp_path):
    report = review_file(_write(tmp_path, [""]), Thresholds())
    assert report.code_lines == 0
    assert report.issues == []


def test_p4_the_ratio_meets_the_minimum(tmp_path):
    report = review_file(_write(tmp_path, ["# a", "# b", "x = 1"]), Thresholds())
    assert [i for i in report.issues if i.code == CODE_COMMENTS] == []


def test_p5_the_ratio_falls_short(tmp_path):
    report = review_file(_write(tmp_path, ["x = %d" % i for i in range(20)]),
                         Thresholds())
    comments = [i for i in report.issues if i.code == CODE_COMMENTS]
    assert len(comments) == 1
    assert comments[0].line == FILE_LINE


def test_p6_no_records(tmp_path):
    report = review_file(_write(tmp_path, ["# a", "x = 1"]), Thresholds())
    assert report.records == []


def test_p7_records_present(tmp_path):
    report = review_file(_write(tmp_path, ["# a", "def f(x):", "    return x"]),
                         Thresholds())
    assert len(report.records) == 1


# --------------------------------------------------------------------------
# Finding 2 - the reachable score floor is 10 for one function, 0 for two.
# --------------------------------------------------------------------------


def test_the_issue_count_is_bounded_by_five_per_function_plus_one(tmp_path):
    for functions in (1, 2, 3):
        source = []
        for index in range(functions):
            source += _worst_function("f%d" % index)
        report = review_file(_write(tmp_path, source), Thresholds())
        assert len(report.issues) <= RULES_PER_FUNCTION * functions + RULES_PER_FILE


def test_one_function_cannot_score_zero_and_its_floor_is_ten(tmp_path):
    report = review_file(_write(tmp_path, _worst_function()), Thresholds())
    assert len(report.issues) == RULES_PER_FUNCTION + RULES_PER_FILE
    assert {issue.severity for issue in report.issues} == {CRITICAL}
    assert report.score == 100 - CRITICAL_WEIGHT * (RULES_PER_FUNCTION
                                                    + RULES_PER_FILE)
    assert report.score == 10
    assert report.score > WORST_SCORE


def test_two_functions_reach_the_floor(tmp_path):
    source = _worst_function("first") + _worst_function("second")
    report = review_file(_write(tmp_path, source), Thresholds())
    assert report.score == WORST_SCORE
    assert report.grade == "F"


def test_the_bound_agrees_with_the_scoring_function_directly():
    # what US29's own suite reaches, and what no one-function file can produce
    assert score_from_issues(10, 0, 0, 0) == WORST_SCORE
    assert score_from_issues(RULES_PER_FUNCTION + RULES_PER_FILE, 0, 0, 0) == 10


# --------------------------------------------------------------------------
# Finding 3 - the cap's 15-point window.
# --------------------------------------------------------------------------


def test_the_cap_lowers_a_score_only_below_fifteen_further_points():
    # a MINOR costs 3, so five of them are the 15 points the window allows
    for minors in range(0, 5):
        raw = 100 - CRITICAL_WEIGHT * CRITICAL_CAP_COUNT - 3 * minors
        assert raw > CAPPED_SCORE
        assert score_from_issues(CRITICAL_CAP_COUNT, 0, minors, 0) == CAPPED_SCORE
    assert score_from_issues(CRITICAL_CAP_COUNT, 0, 5, 0) == CAPPED_SCORE
    assert score_from_issues(CRITICAL_CAP_COUNT, 0, 6, 0) < CAPPED_SCORE


def test_four_criticals_sit_exactly_on_the_cap():
    assert score_from_issues(4, 0, 0, 0) == CAPPED_SCORE
    assert score_from_issues(5, 0, 0, 0) < CAPPED_SCORE


def test_the_cap_is_reachable_through_the_pipeline(tmp_path):
    # three criticals and one minor: raw 52, lowered to 40
    source = ["# c"] * 30
    source += ["def wide(%s):" % ", ".join("p%d" % i for i in range(40))]
    source += ["    " + "    " * level + "if x:" for level in range(12)]
    source += ["    y = " + " + ".join(["1"] * 120)]
    report = review_file(_write(tmp_path, source), Thresholds())
    criticals = sum(1 for i in report.issues if i.severity == CRITICAL)
    assert criticals == CRITICAL_CAP_COUNT
    assert report.score == CAPPED_SCORE


# --------------------------------------------------------------------------
# Finding 4 - the guard matters for exactly one input.
# --------------------------------------------------------------------------


def test_the_guard_changes_the_answer_only_for_the_empty_file(tmp_path):
    empty = review_file(_write(tmp_path, [""], "empty.py"), Thresholds())
    assert [i for i in empty.issues if i.code == CODE_COMMENTS] == []


def test_a_comments_only_file_is_silent_with_or_without_the_guard(tmp_path):
    # ratio 100 at a denominator of comments alone, so the rule is silent anyway
    report = review_file(_write(tmp_path, ["# a", "# b"], "c.py"), Thresholds())
    assert report.code_lines == 0
    assert [i for i in report.issues if i.code == CODE_COMMENTS] == []


def test_a_file_with_code_and_no_comments_still_reports(tmp_path):
    report = review_file(_write(tmp_path, ["x = %d" % i for i in range(20)],
                                "bare.py"), Thresholds())
    assert [i.code for i in report.issues] == [CODE_COMMENTS]


def test_the_guard_also_suppresses_the_unsatisfiable_minimum(tmp_path):
    # the open item from US23: validate accepts a minimum above 100, which no
    # file can meet. The guard hides it for a file with no code lines.
    assert Thresholds.validate("comment_ratio_min", 150) is True
    strict = Thresholds(comment_ratio_min=150)
    comments_only = review_file(_write(tmp_path, ["# a"], "co.py"), strict)
    assert comments_only.issues == []
    with_code = review_file(_write(tmp_path, ["# a", "x = 1"], "wc.py"), strict)
    assert [i.code for i in with_code.issues] == [CODE_COMMENTS]


# --------------------------------------------------------------------------
# Finding 5 - the clock is in no decision.
# --------------------------------------------------------------------------


def test_the_timestamp_is_shaped_as_the_format_says(tmp_path):
    report = review_file(_write(tmp_path, ["# a", "x = 1"]), Thresholds())
    assert TIMESTAMP_FORMAT == "%Y-%m-%dT%H:%M:%S"
    assert len(report.timestamp) == 19
    assert report.timestamp[4] == "-" and report.timestamp[10] == "T"


def test_nothing_but_the_timestamp_moves_between_two_reviews(tmp_path):
    path = _write(tmp_path, ["# a", "def f(a, b, c, d, e, f):", "    return a"])
    first = review_file(path, Thresholds())
    second = review_file(path, Thresholds())
    assert (first.score, first.grade) == (second.score, second.grade)
    assert [i.code for i in first.issues] == [i.code for i in second.issues]
    assert [r.rating for r in first.records] == [r.rating for r in second.records]


def test_the_severity_bands_reachable_through_the_pipeline(tmp_path):
    # INFO is never emitted, as every rule proved separately at US22
    source = ["def wide(a, b, c, d, e):", "    return a"]
    source += _worst_function("awful")
    report = review_file(_write(tmp_path, source), Thresholds())
    assert {i.severity for i in report.issues} <= {MINOR, MAJOR, CRITICAL}
    assert INFO not in {i.severity for i in report.issues}
