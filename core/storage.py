"""Serialised review storage - member M4 (hcg22, Harshita).

The brief forbids a database and the runtime is standard library only, so a
review history is a plain text file. This module owns the text format: turning
a report into lines (US33), reading one line back (US34), and appending to and
loading `reviews.dat` (US36). Nothing else in the project knows what the file
looks like.

`core/history.py` holds the functions that reason *about* a history - comparing
two scores, describing a trend - and never touches a file. The split is
deliberate: the trend functions take integers and are trivially testable, while
everything that can fail because of a malformed file lives here.

### The format

One line per thing, pipe-delimited, with a tag in the first field saying what
the line is and therefore how many fields follow:

    REPORT|<file_name>|<code>|<comment>|<blank>|<score>|<grade>|<timestamp>
    FUNC|<name>|<start_line>|<loc>|<param_count>|<max_depth>|<cc>|<rating>
    ISSUE|<code>|<severity>|<line>|<message>

**Why a tag rather than a fixed layout.** A reader has to know what a line is
before it can know how many fields to expect. The alternative - a header line
declaring the counts - means one corrupted number makes the whole file
unreadable instead of one line. With tags, US34 `parse_record_line` can reject
a single bad line and keep the rest, which is the whole point of the story.

**There is no escaping, and that is a recorded limitation.** A message
containing `|` produces a line US34 will split into too many fields. Every
message this project generates is built by a `rule_*` function from a
measurement and a limit - "80 lines exceeds limit 50" - so no pipe can occur
today, and the black-box tests assert that over all four rules rather than
assuming it. Escaping, quoting, or choosing a delimiter that cannot appear all
cost more than the problem is worth while the only producers are four rules
whose messages are fully determined.

**If a rule ever formats a message from a function name, this breaks.** That is
the note for whoever writes US25 `rule_duplication`.
"""

#: first field of each line, naming what the line holds
TAG_REPORT = "REPORT"
TAG_FUNC = "FUNC"
TAG_ISSUE = "ISSUE"

#: the delimiter. Not configurable: US34 has to agree with it exactly.
DELIMITER = "|"


def serialise_report(report):
    """Turn a ReviewReport into a list of text lines - US33.

    One REPORT line, then one FUNC line per record in order, then one ISSUE
    line per issue in order. Returns bare strings with no trailing newlines -
    writing the file is US36's job, not this one's, and a function that
    returned newline-terminated lines would make US36's `writelines` correct
    and its `write` subtly wrong.

    **A report with no functions and no issues is one line, never an empty
    list.** A clean file with nothing in it is a legitimate review and must
    serialise to something a reader can parse back into an empty report. An
    empty list would be indistinguishable from a failed write, which is the one
    confusion a history file cannot afford.

    **An empty timestamp keeps its field.** `ReviewReport.timestamp` is "" until
    `review_file` sets it, and the field is positional - omitting it would shift
    nothing here, because it is last, but omitting *any* empty field would
    shift every field after it. The timestamp is last precisely so that the
    damage is contained if this is ever got wrong.
    """
    if report is None:
        raise ValueError("report must not be None")

    lines = [DELIMITER.join((
        TAG_REPORT,
        str(report.file_name),
        str(report.code_lines),
        str(report.comment_lines),
        str(report.blank_lines),
        str(report.score),
        str(report.grade),
        str(report.timestamp),      # "" until review_file sets it
    ))]

    for record in report.records:
        lines.append(DELIMITER.join((
            TAG_FUNC,
            str(record.name),
            str(record.start_line),
            str(record.loc),
            str(record.param_count),
            str(record.max_depth),
            str(record.cc),
            str(record.rating),
        )))

    for issue in report.issues:
        lines.append(DELIMITER.join((
            TAG_ISSUE,
            str(issue.code),
            str(issue.severity),
            str(issue.line),
            str(issue.message),
        )))

    return lines
