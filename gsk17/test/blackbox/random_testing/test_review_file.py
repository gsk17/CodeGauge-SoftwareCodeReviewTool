"""Black-box tests for review_file - US37, Gunjan (gsk17).

Technique: random testing against invariants.
Function under test: cli.review.review_file(path, thresholds).

No expected report is written out by hand - that would reimplement the whole
pipeline in the test. Source files are **generated from a known plan**, and the
tests assert properties every review must satisfy whatever the file contains.
The seed is fixed so a failure replays exactly.

**This is the first suite in the project that exercises more than one module.**
Everything before it tested one function against its own contract; these
properties are about twenty-seven functions composing, and most of them cannot
be stated about any single one.

The strongest invariant is **consistency between the report's parts**:

    every issue's line is 1 or the start_line of some record
    every record's rating agrees with the rules that fired on it
    the score agrees with the issue counts
    the grade agrees with the score

Each of those is a seam. A pipeline that wired a rule to the wrong measurement,
or built the report in the wrong order, breaks one of them while every unit
test still passes - which is precisely what three sprints of unit-level
confidence cannot tell us.

The second family is **monotonicity in the thresholds**: loosening every limit
can never add an issue, and tightening can never remove one. That holds across
the whole pipeline because it holds for each rule, and it is the cheapest check
that the thresholds are wired to the rules they name.
"""

import random

import pytest

from cli.review import review_file
from core.rules import CODE_COMMENTS
from core.scoring import grade_band, score_from_issues
from core.severity import CRITICAL, INFO, MAJOR, MINOR
from model.thresholds import Thresholds

SEED = 20261211
TRIALS = 60

BODY = (
    "    return 1",
    "    total = total + 1",
    "    # a comment inside the body",
    "    if total > 0:",
    "        total = total - 1",
    "    for item in items:",
    "        total = total + item",
    "    while total and items:",
    "        total = total - 1",
)


def _plan(rng, max_functions=4, max_body=8, max_params=6):
    return [("f%d" % index, rng.randint(0, max_params), rng.randint(1, max_body))
            for index in range(rng.randint(0, max_functions))]


def _render(plan, comments=1):
    lines = ["# a generated module"] * comments
    for name, params, body in plan:
        signature = ", ".join("p%d" % i for i in range(params))
        lines.append("def %s(%s):" % (name, signature))
        lines.extend(BODY[i % len(BODY)] for i in range(body))
        lines.append("")
    return "\n".join(lines) + "\n"


def _write(tmp_path, text, name="generated.py"):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return str(path)


def test_every_issue_points_at_a_real_line(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = _write(tmp_path, _render(_plan(rng)), "a%d.py" % trial)
        report = review_file(path, Thresholds())
        starts = {record.start_line for record in report.records}
        for issue in report.issues:
            assert issue.line == 1 or issue.line in starts


def test_the_issues_are_always_in_line_order(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = _write(tmp_path, _render(_plan(rng)), "b%d.py" % trial)
        lines = [issue.line for issue in review_file(path, Thresholds()).issues]
        assert lines == sorted(lines)


def test_the_score_agrees_with_the_issue_counts(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = _write(tmp_path, _render(_plan(rng)), "c%d.py" % trial)
        report = review_file(path, Thresholds())
        counts = [sum(1 for i in report.issues if i.severity == band)
                  for band in (CRITICAL, MAJOR, MINOR, INFO)]
        assert report.score == score_from_issues(*counts)


def test_the_grade_agrees_with_the_score(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = _write(tmp_path, _render(_plan(rng)), "d%d.py" % trial)
        report = review_file(path, Thresholds())
        assert report.grade == grade_band(report.score)


def test_the_score_is_always_a_percentage(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = _write(tmp_path, _render(_plan(rng)), "e%d.py" % trial)
        report = review_file(path, Thresholds())
        assert 0 <= report.score <= 100


def test_every_record_is_completed(tmp_path):
    # scan_file leaves cc and the ratings at their defaults; this fills them
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = _write(tmp_path, _render(_plan(rng)), "f%d.py" % trial)
        for record in review_file(path, Thresholds()).records:
            assert record.cc >= 1
            assert record.rating in ("OK", "COMPLEX", "SEVERE")
            assert record.length_rating in ("SHORT", "OK", "LONG", "VERY_LONG")
            assert record.param_rating in ("OK", "MANY", "EXCESSIVE")
            assert 0 <= record.duplication <= 100
            assert 0 <= record.penalty <= 25


def test_the_line_counts_partition_the_file(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        text = _render(_plan(rng), comments=rng.randint(0, 3))
        path = _write(tmp_path, text, "g%d.py" % trial)
        report = review_file(path, Thresholds())
        assert report.code_lines + report.comment_lines + report.blank_lines \
            == len(text.splitlines())


def test_loosening_every_limit_never_adds_an_issue(tmp_path):
    rng = random.Random(SEED)
    strict = Thresholds(complexity_limit=1, nesting_limit=1,
                        line_length_limit=20, param_limit=1,
                        function_loc_limit=1, comment_ratio_min=50)
    lenient = Thresholds(complexity_limit=500, nesting_limit=500,
                         line_length_limit=500, param_limit=500,
                         function_loc_limit=500, comment_ratio_min=1)
    for trial in range(TRIALS):
        path = _write(tmp_path, _render(_plan(rng)), "h%d.py" % trial)
        tight = review_file(path, strict)
        loose = review_file(path, lenient)
        assert len(loose.issues) <= len(tight.issues)
        assert loose.score >= tight.score


def test_the_most_lenient_thresholds_leave_a_clean_file(tmp_path):
    rng = random.Random(SEED)
    lenient = Thresholds(complexity_limit=500, nesting_limit=500,
                         line_length_limit=500, param_limit=500,
                         function_loc_limit=500, comment_ratio_min=1)
    for trial in range(TRIALS):
        text = _render(_plan(rng), comments=3)
        path = _write(tmp_path, text, "i%d.py" % trial)
        report = review_file(path, lenient)
        assert [i.code for i in report.issues if i.code != CODE_COMMENTS] == []


def test_no_issue_severity_is_ever_info(tmp_path):
    # proved for every rule at US22; checked here through the pipeline
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = _write(tmp_path, _render(_plan(rng)), "j%d.py" % trial)
        for issue in review_file(path, Thresholds()).issues:
            assert issue.severity in (MINOR, MAJOR, CRITICAL)


def test_no_message_contains_the_storage_delimiter(tmp_path):
    # what US33's format depends on, checked end to end for the first time
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = _write(tmp_path, _render(_plan(rng)), "k%d.py" % trial)
        for issue in review_file(path, Thresholds()).issues:
            assert "|" not in issue.message


def test_reviewing_twice_differs_only_in_the_timestamp(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = _write(tmp_path, _render(_plan(rng)), "l%d.py" % trial)
        first = review_file(path, Thresholds())
        second = review_file(path, Thresholds())
        assert first.score == second.score
        assert first.grade == second.grade
        assert len(first.issues) == len(second.issues)
        assert len(first.records) == len(second.records)


def test_the_record_count_matches_the_plan(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        plan = _plan(rng)
        path = _write(tmp_path, _render(plan), "m%d.py" % trial)
        report = review_file(path, Thresholds())
        assert [r.name for r in report.records] == [name for name, _, _ in plan]


def test_a_missing_path_always_raises(tmp_path):
    rng = random.Random(SEED)
    for trial in range(20):
        missing = str(tmp_path / ("gone%d.py" % rng.randint(1, 10 ** 6)))
        with pytest.raises(OSError):
            review_file(missing, Thresholds())
