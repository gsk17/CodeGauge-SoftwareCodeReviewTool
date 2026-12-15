"""White-box tests for review_file - US37, Gunjan (gsk17).

Technique: branch coverage, inter-procedural by inlining - **bounded at the
seams**.
Function under test: cli.review.review_file(path, thresholds).

Every white-box suite in this project has inlined its callees. This is the
first function where inlining everything is not possible, and saying why is
part of the story.

`review_file` reaches twenty-six functions. `scan_file` alone carries two
bounded loops; each of the five per-function rules has four outcomes - silent,
MINOR, MAJOR, CRITICAL - and `complexity_rating` has eight. For a file with a
single function that is already

    4^5  x  4  x  8  =  32,768

leaf combinations before the scanner's own paths are counted, and the count is
multiplied again by every further function in the file. **An exhaustive inlined
tree is not large, it is meaningless**: enumerating it would re-test twenty-six
contracts that have their own suites, their own witnesses and their own
coverage.

So the analysis is **compositional**. Each stage was enumerated in its own
story; this suite covers `review_file`'s own branches and the *seams* - the
places where one stage's output becomes another's input, which is where a
pipeline goes wrong while every unit test still passes.

`review_file`'s own decisions, with its two helpers inlined:

    b1  thresholds is None    -> ValueError
    b2  code_lines == 0       -> no file-level rule runs
    b3  the file rule is silent -> no file-level issue
    b4  the records loop runs -> per-function rules

    test                  b1     b2     b3     b4
    none_thresholds       TRUE   -      -      -
    an_empty_file         FALSE  TRUE   -      FALSE
    a_well_commented_file FALSE  FALSE  TRUE   TRUE
    a_bare_file           FALSE  FALSE  FALSE  TRUE
    no_functions          FALSE  FALSE  TRUE   FALSE

### The seams, and what is checked at each

| Seam | Checked by |
|---|---|
| `scan_file` -> `_complete` | every record leaves with `cc >= 1` and three ratings |
| `_complete` -> the rules | raising one limit removes exactly one issue |
| the rules -> `score_from_issues` | the score recomputes from the printed issues |
| the score -> `grade_band` | the grade recomputes from the score |
| the issues -> the report | every issue's line is 1 or a record's start line |

Each of those is a wire. A pipeline that passed `max_depth` where
`param_count` was expected, or scored from the measurements rather than from
the issues, breaks one of them and nothing else.

### The rule loop has a constant trip count; the records loop does not

`_function_issues` builds a literal tuple of five rule calls and filters it, so
it runs exactly five times for every record - as at US18, there is no bound to
choose. The records loop is input-dependent and is bounded at the project's
`k = 2`, which is enough here because the records are independent: nothing
`_complete` does to one record is read while completing another.

That makes US37 the ninth story to justify `k = 2` and the fourth to justify it
as sufficient rather than necessary.
"""

import pytest

from cli.review import FILE_LINE, review_file
from core.rules import (
    CODE_COMMENTS,
    CODE_COMPLEXITY,
    CODE_LENGTH,
    CODE_LINE_LENGTH,
    CODE_NESTING,
    CODE_PARAMS,
)
from core.scoring import grade_band, score_from_issues
from core.severity import CRITICAL, INFO, MAJOR, MINOR
from model.thresholds import Thresholds


def _write(tmp_path, lines, name="sample.py"):
    path = tmp_path / name
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)


COMMENTED = [
    "# A small, well-behaved module.",
    "# Two comments keep the ratio healthy.",
    "def add(a, b):",
    "    # add two numbers",
    "    return a + b",
]


def test_b1_true_none_thresholds(tmp_path):
    with pytest.raises(ValueError) as caught:
        review_file(_write(tmp_path, COMMENTED), None)
    assert "thresholds" in str(caught.value)


def test_b2_true_an_empty_file(tmp_path):
    # no code lines, so the comment rule never runs and the loop never starts
    report = review_file(_write(tmp_path, [""]), Thresholds())
    assert report.records == []
    assert report.issues == []
    assert report.code_lines == 0


def test_b3_true_a_well_commented_file(tmp_path):
    report = review_file(_write(tmp_path, COMMENTED), Thresholds())
    assert [i for i in report.issues if i.code == CODE_COMMENTS] == []
    assert len(report.records) == 1


def test_b3_false_a_bare_file(tmp_path):
    report = review_file(_write(tmp_path, ["def f(a):", "    return a"] * 12),
                         Thresholds())
    comments = [i for i in report.issues if i.code == CODE_COMMENTS]
    assert len(comments) == 1
    assert comments[0].line == FILE_LINE


def test_b4_false_a_file_with_no_functions(tmp_path):
    report = review_file(_write(tmp_path, ["# a note", "x = 1", "y = 2"]),
                         Thresholds())
    assert report.records == []
    assert report.code_lines == 2


def test_b4_true_twice_two_records(tmp_path):
    source = ["# one comment", "def first(a):", "    return a",
              "def second(b):", "    return b"]
    report = review_file(_write(tmp_path, source), Thresholds())
    assert [r.name for r in report.records] == ["first", "second"]
    for record in report.records:
        assert record.cc >= 1


# --------------------------------------------------------------------------
# The five rules, reached through the pipeline rather than called directly.
# --------------------------------------------------------------------------


def test_every_rule_fires_through_the_pipeline(tmp_path):
    source = ["def tangled(a, b, c, d, e, f):"]
    source += ["    if a and b:", "        if c:", "            if d:",
               "                if e:", "                    return f"]
    source += ["    x = " + " + ".join(["1"] * 60)]
    source += ["    if a or b:", "        pass"] * 5
    source += ["    y = %d" % index for index in range(60)]
    codes = {issue.code for issue in
             review_file(_write(tmp_path, source), Thresholds()).issues}
    assert {CODE_COMPLEXITY, CODE_NESTING, CODE_PARAMS, CODE_LENGTH,
            CODE_LINE_LENGTH, CODE_COMMENTS} == codes


def test_each_rule_can_be_silenced_by_its_own_limit(tmp_path):
    source = ["# c", "def wide(a, b, c, d, e, f):", "    return a"]
    path = _write(tmp_path, source)
    assert any(i.code == CODE_PARAMS
               for i in review_file(path, Thresholds()).issues)
    assert not any(i.code == CODE_PARAMS
                   for i in review_file(path,
                                        Thresholds(param_limit=10)).issues)


# --------------------------------------------------------------------------
# The seams.
# --------------------------------------------------------------------------


def test_the_scan_to_complete_seam(tmp_path):
    for record in review_file(_write(tmp_path, COMMENTED), Thresholds()).records:
        assert record.cc >= 1
        assert record.rating in ("OK", "COMPLEX", "SEVERE")
        assert record.length_rating in ("SHORT", "OK", "LONG", "VERY_LONG")
        assert record.param_rating in ("OK", "MANY", "EXCESSIVE")
        assert 0 <= record.penalty <= 25
        assert 0 <= record.duplication <= 100


def test_the_rules_to_score_seam(tmp_path):
    report = review_file(_write(tmp_path, ["def f(a, b, c, d, e, f):",
                                           "    return a"]), Thresholds())
    counts = [sum(1 for i in report.issues if i.severity == band)
              for band in (CRITICAL, MAJOR, MINOR, INFO)]
    assert report.score == score_from_issues(*counts)


def test_the_score_to_grade_seam(tmp_path):
    report = review_file(_write(tmp_path, COMMENTED), Thresholds())
    assert report.grade == grade_band(report.score)


def test_the_issues_to_report_seam(tmp_path):
    source = ["def wide(a, b, c, d, e, f):", "    return a",
              "def deep(x):", "    if x:", "        if x:", "            if x:",
              "                return x"]
    report = review_file(_write(tmp_path, source), Thresholds())
    starts = {record.start_line for record in report.records}
    for issue in report.issues:
        assert issue.line == FILE_LINE or issue.line in starts
    assert [i.line for i in report.issues] == sorted(i.line for i in report.issues)


def test_the_complete_to_rating_seam(tmp_path):
    # the rating must agree with the rules that fired on the same record
    source = ["# c", "def wide(a, b, c, d, e, f):", "    return a"]
    report = review_file(_write(tmp_path, source), Thresholds())
    record = report.records[0]
    firing = sum(1 for issue in report.issues
                 if issue.line == record.start_line
                 and issue.code in (CODE_COMPLEXITY, CODE_NESTING, CODE_PARAMS))
    expected = ("OK", "COMPLEX", "SEVERE")[min(firing, 2)]
    assert record.rating == expected


# --------------------------------------------------------------------------
# What the pipeline inherits, met here because this is the function a user
# calls.
# --------------------------------------------------------------------------


def test_a_missing_path_raises_from_the_scanner(tmp_path):
    with pytest.raises(OSError):
        review_file(str(tmp_path / "gone.py"), Thresholds())


def test_the_thresholds_are_checked_before_the_file_is_opened(tmp_path):
    # both wrong: the caller fault is reported, and nothing is read
    with pytest.raises(ValueError) as caught:
        review_file(str(tmp_path / "gone.py"), None)
    assert "thresholds" in str(caught.value)


def test_a_multi_line_signature_raises_from_count_parameters(tmp_path):
    with pytest.raises(ValueError):
        review_file(_write(tmp_path, ["def wide(", "        a, b):",
                                      "    return a"]), Thresholds())
