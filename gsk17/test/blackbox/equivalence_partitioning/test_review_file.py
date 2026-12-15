"""Black-box tests for review_file - US37, Gunjan (gsk17).

Technique: equivalence partitioning with boundary value analysis.
Function under test: cli.review.review_file(path, thresholds).

**The orchestrator.** Twenty-six functions have been built that each do one
thing to a number; this is the first that runs them in order and produces the
thing the brief actually asks for - a review of a file.

    R1  a clean file               -> no issues, score 100, grade A
    R2  a file with one problem    -> one issue, score below 100
    R3  a file with many problems  -> issues in line order
    R4  an empty file              -> no records, no issues, score 100
    R5  a file with no functions   -> no records, file-level rules still run
    R6  a poorly commented file    -> a DOC001 issue at line 1
    R7  the path does not exist    -> OSError
    R8  thresholds is None         -> ValueError

### Where it lives, and why not where the plan said

The implementation plan lists `cli/formatter.py` and `cli/menu.py` for Task 9
and does not name a module for `review_file`. It is the **pipeline**, not
presentation and not interaction, so it goes in `cli/review.py` rather than
being buried in either.

That keeps US38 `format_report` and US39 `run()` each owning one file, and it
means a future batch mode could call the pipeline without importing a menu.
Recorded as a deliberate deviation.

### What it fills in that `scan_file` left alone

`scan_file` fills the eleven fields a line-based scan can measure. This
function completes each record:

| Field | From |
|---|---|
| `cc` | `cyclomatic_complexity(decision_points, bool_operators)` |
| `rating` | `complexity_rating(cc, max_depth, param_count, …)` |
| `penalty` | `nesting_penalty(max_depth, nesting_limit)` |
| `length_rating` | `function_length_rating(loc, function_loc_limit)` |
| `param_rating` | `parameter_count_rating(param_count, param_limit)` |
| `duplication` | `duplicate_block_score(duplicate_lines, loc)` |

`FunctionRecord` has said since Sprint 0 that these are "filled in by the
complexity stage". **This is that stage**, and US09's docstring named it.

### Issues come back in line order

Five rules fire per function - complexity, nesting, parameters, length, line
length - and one fires per file, `rule_comment_ratio`. Sorting all of them by
line number puts the file-level finding first, at line 1, and then walks down
the file as a reader would.

The alternative is grouping by rule, which reads well in a summary and badly
in a report someone is working through. **R3 pins the order**, because a
reader scrolling a report is following line numbers and nothing else.

### R6 is the one rule that is not about a function

`comment_ratio_percent` measures the whole file, so its issue belongs to no
record. It is reported at **line 1**, which is as close to "the file itself" as
the `Issue` model allows - `Issue` carries a line because every other rule has
one, and inventing a null line for this case would mean every consumer
special-casing it.

### The timestamp is the only non-deterministic thing in the pipeline

`ReviewReport.timestamp` defaults to `""` *"until `review_file` sets it"*, and
this is where it is set, from the clock, to the second in ISO-8601. Every other
value in a report is a pure function of the file and the thresholds.

So the tests assert its **shape** rather than its value. That one field is why
two reviews of an unchanged file are not equal objects, and it is deliberate:
a history whose entries could not be ordered in time would not be a history.
"""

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
from model.thresholds import Thresholds


def _write(tmp_path, lines, name="sample.py"):
    path = tmp_path / name
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)


CLEAN = [
    "# A small, well-behaved module.",
    "# Two comments keep the ratio healthy.",
    "def add(a, b):",
    "    # add two numbers",
    "    return a + b",
]


def test_r1_a_clean_file_scores_full_marks(tmp_path):
    report = review_file(_write(tmp_path, CLEAN), Thresholds())
    assert report.issues == []
    assert report.score == 100
    assert report.grade == "A"
    assert len(report.records) == 1


def test_r2_one_problem_lowers_the_score(tmp_path):
    source = CLEAN[:2] + ["def wide(a, b, c, d, e, f):", "    return a"]
    report = review_file(_write(tmp_path, source), Thresholds())
    assert [i.code for i in report.issues] == [CODE_PARAMS]
    assert report.score < 100


def test_r3_issues_come_back_in_line_order(tmp_path):
    source = [
        "# one comment",
        "def wide(a, b, c, d, e, f):",
        "    return a",
        "def deep(x):",
        "    if x:",
        "        if x:",
        "            if x:",
        "                return x",
    ]
    report = review_file(_write(tmp_path, source), Thresholds())
    lines = [issue.line for issue in report.issues]
    assert lines == sorted(lines)


def test_r4_an_empty_file(tmp_path):
    report = review_file(_write(tmp_path, [""]), Thresholds())
    assert report.records == []
    assert report.issues == []
    assert report.score == 100
    assert report.grade == "A"


def test_r5_a_file_with_no_functions(tmp_path):
    source = ["# a note", "x = 1", "y = 2"]
    report = review_file(_write(tmp_path, source), Thresholds())
    assert report.records == []
    assert report.code_lines == 2
    assert report.comment_lines == 1


def test_r6_a_poorly_commented_file_is_reported_at_line_one(tmp_path):
    source = ["def f(a):", "    return a"] * 12      # no comments at all
    report = review_file(_write(tmp_path, source), Thresholds())
    comment_issues = [i for i in report.issues if i.code == CODE_COMMENTS]
    assert len(comment_issues) == 1
    assert comment_issues[0].line == 1


def test_r7_a_missing_path_is_rejected(tmp_path):
    with pytest.raises(OSError):
        review_file(str(tmp_path / "gone.py"), Thresholds())


def test_r8_none_thresholds_is_rejected(tmp_path):
    with pytest.raises(ValueError) as caught:
        review_file(_write(tmp_path, CLEAN), None)
    assert "thresholds" in str(caught.value)


# --------------------------------------------------------------------------
# What it fills in, and the boundaries it inherits.
# --------------------------------------------------------------------------


def test_the_record_is_completed_not_just_scanned(tmp_path):
    report = review_file(_write(tmp_path, CLEAN), Thresholds())
    record = report.records[0]
    assert record.cc >= 1                      # scan_file leaves this at 0
    assert record.rating != ""
    assert record.length_rating != ""
    assert record.param_rating != ""


def test_the_file_name_is_carried_into_the_report(tmp_path):
    path = _write(tmp_path, CLEAN, "withdrawals.py")
    report = review_file(path, Thresholds())
    assert report.file_name.endswith("withdrawals.py")


def test_the_timestamp_is_set_and_shaped_like_a_timestamp(tmp_path):
    report = review_file(_write(tmp_path, CLEAN), Thresholds())
    assert report.timestamp != ""
    assert len(report.timestamp) == 19          # YYYY-MM-DDTHH:MM:SS
    assert report.timestamp[4] == "-" and report.timestamp[10] == "T"


def test_the_timestamp_is_the_only_thing_that_changes_between_runs(tmp_path):
    path = _write(tmp_path, CLEAN)
    first = review_file(path, Thresholds())
    second = review_file(path, Thresholds())
    assert (first.score, first.grade) == (second.score, second.grade)
    assert len(first.issues) == len(second.issues)
    assert len(first.records) == len(second.records)


def test_raising_a_limit_removes_its_issue(tmp_path):
    source = CLEAN[:2] + ["def wide(a, b, c, d, e, f):", "    return a"]
    path = _write(tmp_path, source)
    strict = review_file(path, Thresholds(param_limit=4))
    lenient = review_file(path, Thresholds(param_limit=10))
    assert any(i.code == CODE_PARAMS for i in strict.issues)
    assert not any(i.code == CODE_PARAMS for i in lenient.issues)


def test_every_rule_can_fire_through_the_pipeline(tmp_path):
    # one file that trips all six, so no rule is silently unwired
    long_line = "    x = " + " + ".join(["1"] * 60)
    source = ["def tangled(a, b, c, d, e, f):"]
    source += ["    if a and b:", "        if c:", "            if d:",
               "                if e:", "                    return f"]
    source += [long_line]
    # ten more decisions, so the cyclomatic complexity clears the limit of 10.
    # The nested block above contributes only 4 ifs and one `and`, for a
    # complexity of 6 - not enough to fire CC001, which is what this fixture
    # was written to prove is wired.
    source += ["    if a or b:", "        pass"] * 5
    source += ["    y = %d" % i for i in range(60)]
    report = review_file(_write(tmp_path, source), Thresholds())
    codes = {issue.code for issue in report.issues}
    assert {CODE_PARAMS, CODE_NESTING, CODE_LENGTH, CODE_LINE_LENGTH,
            CODE_COMMENTS} <= codes
    assert CODE_COMPLEXITY in codes


def test_a_multi_line_signature_stops_the_review(tmp_path):
    # inherited from count_parameters through scan_file. Recorded here
    # because this is the function a user calls, so this is where they meet it.
    source = ["def wide(", "        a, b):", "    return a"]
    with pytest.raises(ValueError):
        review_file(_write(tmp_path, source), Thresholds())
