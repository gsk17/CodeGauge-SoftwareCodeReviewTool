"""The review pipeline - member M1 (gsk17, Gunjan).

**The module that runs the others.** Twenty-six functions have been built that
each do one thing to a number; this is the first that runs them in order and
produces the thing the brief actually asks for - a review of a file.

### Why it is not in cli/formatter.py or cli/menu.py

The implementation plan lists those two for Task 9 and names no module for the
pipeline itself. It is neither presentation nor interaction, so it goes in its
own file rather than being buried in either. That keeps US38 `format_report`
and US39 `run()` each owning one file, and it means a future batch mode could
call the pipeline without importing a menu. Recorded as a deliberate deviation
from the plan.

It sits under `cli/` rather than `core/` because it is the tool's top-level
use case rather than a measurement: everything in `core/` takes numbers and
returns numbers, and this takes a path and returns a report.

### The three stages

    scan      core.scanner.scan_file        file  -> records and line counts
    complete  core.complexity               records -> records with verdicts
    judge     core.rules, core.scoring      records -> issues, score, grade

`scan_file` fills the eleven fields a line-based scan can measure and leaves
`cc` and the ratings at their defaults, saying in its own docstring that they
are "filled in by the complexity stage". **This is that stage.**

### Everything here is a pure function of the file and the thresholds, except
the timestamp

`ReviewReport.timestamp` is "" until this function sets it, and it is set from
the clock. That one field is why two reviews of an unchanged file are not equal
objects, and it is deliberate: a history whose entries could not be ordered in
time would not be a history. The black-box suite asserts its shape rather than
its value, and asserts that nothing else moves between two runs.
"""

from datetime import datetime

from core.complexity import (
    complexity_rating,
    cyclomatic_complexity,
    duplicate_block_score,
    function_length_rating,
    nesting_penalty,
    parameter_count_rating,
)
from core.line_metrics import comment_ratio_percent
from core.rules import (
    rule_comment_ratio,
    rule_complexity,
    rule_length,
    rule_line_length,
    rule_nesting,
    rule_params,
)
from core.scanner import scan_file
from core.scoring import grade_band, score_from_issues
from core.severity import CRITICAL, INFO, MAJOR, MINOR
from model.review_report import ReviewReport

#: the line a file-level finding is reported against. `Issue` carries a line
#: because every per-function rule has one, and `comment_ratio_percent`
#: measures the whole file, so its finding belongs to no record. Line 1 is as
#: close to "the file itself" as the model allows; inventing a null line would
#: mean every consumer special-casing one rule.
FILE_LINE = 1

#: how a timestamp is written: ISO-8601 to the second, 19 characters
TIMESTAMP_FORMAT = "%Y-%m-%dT%H:%M:%S"


def _complete(record, thresholds):
    """Fill in the fields the complexity stage owns, in place.

    `cc` is computed first because the rating depends on it. Each of the other
    five is independent of the rest, and each is the function whose own story
    produced it - nothing is recalculated here.
    """
    record.cc = cyclomatic_complexity(record.decision_points,
                                      record.bool_operators)
    record.rating = complexity_rating(record.cc, record.max_depth,
                                      record.param_count,
                                      thresholds.complexity_limit,
                                      thresholds.nesting_limit,
                                      thresholds.param_limit)
    record.penalty = nesting_penalty(record.max_depth,
                                     thresholds.nesting_limit)
    record.length_rating = function_length_rating(record.loc,
                                                  thresholds.function_loc_limit)
    record.param_rating = parameter_count_rating(record.param_count,
                                                 thresholds.param_limit)
    record.duplication = duplicate_block_score(record.duplicate_lines,
                                               record.loc)
    return record


def _function_issues(record, thresholds):
    """Every finding against one function, dropping the rules that passed.

    Five rules fire per function. Each returns None when the measurement is
    within its limit, which is what makes dropping them a single pass - the
    reason `core.rules` returns None rather than an empty list.
    """
    found = (
        rule_complexity(record.cc, thresholds.complexity_limit,
                        record.start_line),
        rule_nesting(record.max_depth, thresholds.nesting_limit,
                     record.start_line),
        rule_params(record.param_count, thresholds.param_limit,
                    record.start_line),
        rule_length(record.loc, thresholds.function_loc_limit,
                    record.start_line),
        rule_line_length(record.longest_line, thresholds.line_length_limit,
                         record.start_line),
    )
    return [issue for issue in found if issue is not None]


def _file_issues(comment_lines, code_lines, thresholds):
    """Every finding against the file itself.

    One rule today, `rule_comment_ratio`, reported at line 1.

    **A file with no code lines is not reported as badly documented.**
    `comment_ratio_percent` returns 0 for an empty file - "the honest answer",
    as US04 put it - and a floor rule handed 0 fires at its worst severity. So
    an empty file would be reported as critically under-documented, which is
    not a finding about anything: there is nothing in it to document. The guard
    is on the code count rather than on the ratio, because a file of pure
    comments is a legitimate 100% and must still pass.
    """
    if code_lines == 0:                    # nothing in it to document
        return []
    ratio = comment_ratio_percent(comment_lines, code_lines)
    issue = rule_comment_ratio(ratio, thresholds.comment_ratio_min, FILE_LINE)
    if issue is None:
        return []
    return [issue]


def review_file(path, thresholds):
    """Review one source file - US37.

    Returns a complete `ReviewReport`: the records with their verdicts filled
    in, every issue the rules raised, a score and a grade.

    **The thresholds are validated before the file is opened**, so a caller
    fault costs nothing and leaves nothing behind. That is `save_review`'s
    ordering at US36a, for the same reason.

    **A missing path raises `OSError`**, from `scan_file`. The path is named by
    the user, so its absence means they mistyped something and silence would
    hide it. `load_history` takes the opposite decision for a path that is the
    tool's own, and the pair is recorded in both docstrings.

    **Issues come back in line order**, the file-level finding at line 1 first
    and then down the file as a reader would walk it. The alternative is
    grouping by rule, which reads well in a summary and badly in a report
    someone is working through. The sort is stable, so two findings against the
    same function keep the order the rules ran in.

    **The score is computed from the issues, not from the measurements.** It
    counts the severities and hands them to `score_from_issues`, which means a
    reader can recompute the score from the printed issue list and get the same
    number. A score derived from the measurements directly could disagree with
    the issues beside it, and nothing in the report would say which was right.
    """
    if thresholds is None:                 # before anything is opened
        raise ValueError("thresholds must not be None")

    records, code_lines, comment_lines, blank_lines = scan_file(path)

    issues = _file_issues(comment_lines, code_lines, thresholds)
    for record in records:
        _complete(record, thresholds)
        issues.extend(_function_issues(record, thresholds))
    issues.sort(key=lambda issue: issue.line)     # stable: rule order survives

    counts = [sum(1 for issue in issues if issue.severity == band)
              for band in (CRITICAL, MAJOR, MINOR, INFO)]
    score = score_from_issues(counts[0], counts[1], counts[2], counts[3])

    return ReviewReport(path, code_lines, comment_lines, blank_lines,
                        records, issues, score, grade_band(score),
                        timestamp=datetime.now().strftime(TIMESTAMP_FORMAT))
