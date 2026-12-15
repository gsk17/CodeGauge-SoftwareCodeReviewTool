"""Report rendering - member M3 (ssl21, Saaket).

Turns a `ReviewReport` into the text a person reads in a terminal. **The first
module in the project whose output is for a human rather than for another
function**, and the only one whose correctness is partly a matter of taste.

It returns a string and never prints. `run()` (US39) decides where output goes;
this decides what it says. A function that printed could not be tested without
capturing stdout, could not be reused to write a report to a file, and would
put a presentation decision inside a formatting function. Every other function
in this project returns its result, and the one that writes - `save_review` -
does nothing else. Keeping that split means `run()` is the only place in the
codebase that calls `print`.

### The shape is fixed, the values are not

The output is **eight fixed lines plus one line per function and one per
issue**. The fixed lines are always present, whatever the report holds: a
header, the file name, the timestamp, the line counts, the score and grade, a
functions heading, an issues heading, and a footer rule.

That the count is fixed is the property worth stating, because the obvious
implementation breaks it. Writing "no issues" as an extra line when the issue
list is empty, or dropping the timestamp line when the timestamp is "", makes
the output's shape depend on its content - and a reader scanning several
reports then cannot tell at a glance which part of a report they are looking
at. **The headings carry the empty case instead**: `Issues : no issues found`
is one line, exactly as `Issues : 3` is one line.

### What is deliberately not asserted

The black-box suite checks that every value in the report survives into the
output and that the structure is present. It does not check column widths,
padding, or the exact words around a number. A test asserting the exact
rendering fails whenever anyone improves the wording, and tests the author's
taste rather than the program's behaviour. **The contract is "nothing is
lost", not "it looks like this".**

The one exception is a score of 0 and a grade of F, which are pinned exactly,
because they are the values a naive implementation drops: `if report.score:`
is false for 0, and a falsy check is the easiest way to write "only show this
when it matters".

### Nothing is padded to the longest value

Columns are padded to fixed widths, not to the widest value in the report. A
layout that measured its own content would make one long function name shift
every other line, so two reports of the same file would not diff cleanly
against each other. A value wider than its column pushes the line out rather
than being truncated - **nothing is ever cut** - which is why a long file name
and a long message both appear in full.
"""

#: width of the label column on the fixed lines
_LABEL = 10

#: the rule drawn above and below a report
_WIDTH = 72

#: how wide the function name column is before a long name pushes the line out
_NAME = 24

#: how wide the severity word is printed, the widest being "CRITICAL"
_SEVERITY = 8

#: what the headings say when there is nothing under them
_NO_FUNCTIONS = "none found"
_NO_ISSUES = "no issues found"

#: what the timestamp line says before review_file has set one
_NO_TIMESTAMP = "not recorded"


def _heading(label, text):
    """One fixed line: a padded label, a colon, and its value."""
    return "%s: %s" % (label.ljust(_LABEL), text)


def _function_line(record):
    """One line describing a function and its measurements."""
    return "  %s line %-6d loc %-5d params %-3d depth %-3d cc %-4d %s" % (
        str(record.name).ljust(_NAME),
        record.start_line,
        record.loc,
        record.param_count,
        record.max_depth,
        record.cc,
        record.rating,
    )


def _issue_line(issue):
    """One line describing a rule violation."""
    return "  %s %-8s line %-6d %s" % (
        str(issue.severity).ljust(_SEVERITY),
        issue.code,
        issue.line,
        issue.message,
    )


def format_report(report):
    """Render a review as text for a terminal - US38.

    Returns a string with **no trailing newline**, as US33 returns its lines
    without terminators: adding one is the caller's decision, and `print` adds
    its own. The last line is always the footer rule, so the output never ends
    in a blank line either.

    **A report with nothing in it still renders.** A review of a clean or empty
    file has no functions and no issues, and it must come back as something a
    reader understands rather than as an empty string - an empty output is
    indistinguishable from a failure. US33 made the same decision for the same
    reason, and it is the partition the two stories share.

    `None` is rejected rather than rendered as an empty report, because it is a
    caller fault and not a legitimate review. The distinction is the one
    `parse_record_line` drew at US34: data faults return, caller faults raise.

    The report is read and never modified. Nothing here writes to it, and the
    random suite pins that, because a formatter that sorted the issue list in
    place would change the report its caller is about to save.
    """
    if report is None:
        raise ValueError("report must not be None")

    timestamp = report.timestamp
    if timestamp == "":                    # "" until review_file sets one
        timestamp = _NO_TIMESTAMP

    if report.records:
        functions = str(len(report.records))
    else:                                  # the empty case, on the heading
        functions = _NO_FUNCTIONS
    if report.issues:
        issues = str(len(report.issues))
    else:                                  # likewise: one line, either way
        issues = _NO_ISSUES

    lines = [" CodeGauge review ".center(_WIDTH, "=")]
    lines.append(_heading("File", report.file_name))
    lines.append(_heading("Reviewed", timestamp))
    lines.append(_heading("Lines", "%d code, %d comment, %d blank"
                          % (report.code_lines, report.comment_lines,
                             report.blank_lines)))
    lines.append(_heading("Score", "%d/100   Grade: %s"
                          % (report.score, report.grade)))

    lines.append(_heading("Functions", functions))
    for record in report.records:
        lines.append(_function_line(record))

    lines.append(_heading("Issues", issues))
    for issue in report.issues:
        lines.append(_issue_line(issue))

    lines.append("=" * _WIDTH)             # always last: never a blank end
    return "\n".join(lines)                # no terminator: the caller's call
