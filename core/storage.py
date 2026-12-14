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


#: how many fields each kind of line carries, the tag included
FIELD_COUNTS = {
    TAG_REPORT: 8,
    TAG_FUNC: 8,
    TAG_ISSUE: 5,
}

#: which field positions must parse as whole numbers, counting the tag as 0
NUMERIC_FIELDS = {
    TAG_REPORT: (2, 3, 4, 5),      # code, comment, blank, score
    TAG_FUNC: (2, 3, 4, 5, 6),     # start_line, loc, params, depth, cc
    TAG_ISSUE: (3,),               # line
}

#: the only characters a stored count may contain
_DIGITS = "0123456789"


def _is_count(text):
    """Is this field a plain run of digits?

    `str.isdigit()` is true for characters `int()` refuses - superscripts and
    some other scripts - so it would turn a corrupt line into a crash rather
    than a rejection. The explicit test keeps the promise that no stored line
    can make this module raise.
    """
    if text == "":
        return False
    for character in text:
        if character not in _DIGITS:
            return False
    return True


def parse_record_line(line):
    """Read one stored line back, or reject it - US34.

    The inverse of `serialise_report`, one line at a time. Returns
    `(tag, values)` with the numeric fields converted to `int`, or **None when
    the line cannot be read**.

    **A corrupt line is a return value, not an exception.** The story is that
    one bad line must not destroy a history: raising would make corruption
    fatal by default, and `load_history` (US36) would abort on the first damaged
    line and leave the rest of the file unreachable. So rejection is reported,
    and the caller skips what it cannot read. Counting and reporting the
    rejected lines is US36's job; deciding whether a line is readable is this
    function's.

    **A None `line` raises, and that distinction is the point.** It is not
    corrupt data - there is no line. It means a caller passed something it never
    read from a file, which is a programmer error, and returning None would make
    it indistinguishable from a line that was genuinely read and genuinely
    damaged. Data faults return; caller faults raise. This is the only function
    in the project that splits the difference.

    **A `(tag, values)` pair rather than an object**, because one line is not a
    whole report: one REPORT line plus n FUNC lines plus m ISSUE lines make one,
    and assembling them is US36's work. Returning a half-filled
    `ReviewReport` here would mean inventing the fields this line does not
    carry.

    Numbers come back as `int`. That is the half of the round trip that can
    fail - `str()` is total, `int()` is not - and it is why a non-numeric count
    is one of the rejection cases.

    A `|` inside a message is rejected here, which is where US33's
    unescaped-delimiter limitation becomes a contained failure: the line is
    refused rather than silently mis-parsed, and the fields of every other line
    survive. That is the strongest argument for the tagged format - a header
    declaring the counts would have let one such line make the whole file
    unreadable.
    """
    if line is None:                       # a caller fault, not a data fault
        raise ValueError("line must not be None")

    fields = line.split(DELIMITER)
    tag = fields[0]
    if tag not in FIELD_COUNTS:            # unknown tag, or an empty line
        return None
    if len(fields) != FIELD_COUNTS[tag]:   # too few, too many, or a stray `|`
        return None

    values = list(fields[1:])
    for position in NUMERIC_FIELDS[tag]:
        if not _is_count(fields[position]):
            return None
        values[position - 1] = int(fields[position])
    return (tag, tuple(values))


def save_review(report, path):
    """Append a review to the history file - US36a.

    **The first function in the project to write a file.** US33 turns a report
    into lines and US34 reads one line back; this puts them on disk so a review
    survives restarting the tool.

    Returns the **number of lines appended**, which is
    `1 + len(records) + len(issues)` by US33's line-count identity. A caller
    that wants to know the write succeeded has a number to check, and
    `load_history` has something to compare against when it reports how many
    lines it rejected. Returning None would make a successful write of an empty
    report indistinguishable from a failure - the same confusion US33 avoided
    by refusing to return an empty list.

    **Append, never overwrite.** There is no mode argument and no way to ask
    this function to replace a file. A history is the point of the story, a
    truncating write with the wrong argument loses every past review, and
    nothing in the backlog needs one. Deleting a history is the user's job in
    their own shell.

    **Every line is written with a trailing newline, including the last.** US33
    returns lines without terminators on purpose - "writing the file is US36's
    job, not this one's" - so the terminator is added here and only here. That
    is what makes appending safe: a file this function wrote always ends in a
    newline, so the next append cannot join two records onto one line.

    It is the one thing a careless implementation gets wrong, because
    `"\n".join(lines)` works perfectly on an empty file and corrupts the
    second write. The random suite's accumulation identity is the test that
    catches it.

    **Reviews are concatenated with no separator.** The structure is carried
    entirely by the tags: a REPORT line starts a review and the FUNC and ISSUE
    lines after it belong to it until the next REPORT. That is the contract
    `load_history` reads against, and the reason US33 chose a tag per line over
    a header declaring counts.

    The report is validated before the file is touched, so a rejected report
    leaves no file behind.
    """
    lines = serialise_report(report)       # raises before anything is opened
    with open(path, "a", encoding="utf-8") as handle:
        for line in lines:
            handle.write(line + "\n")      # the terminator that makes append safe
    return len(lines)


#: the fields a FUNC line does not carry, in FunctionRecord's positional order.
#: A stored record keeps the seven values a reader of a history needs; the
#: counts the complexity stage consumed to produce them are not stored, because
#: nothing reads a history to re-run a review. They come back as zero, and a
#: recovered record is therefore a report of a review, not an input to one.
_UNSTORED_COUNTS = (0, 0, 0, 0, 0, 0)


def _report_from(values):
    """One empty ReviewReport from a parsed REPORT line's values."""
    from model.review_report import ReviewReport

    file_name, code, comment, blank, score, grade, timestamp = values
    return ReviewReport(file_name, code, comment, blank, [], [], score, grade,
                        timestamp=timestamp)


def _record_from(values):
    """One FunctionRecord from a parsed FUNC line's values."""
    from model.function_record import FunctionRecord

    name, start_line, loc, param_count, max_depth, cc, rating = values
    return FunctionRecord(name, start_line, loc, param_count, max_depth,
                          *_UNSTORED_COUNTS, cc=cc, rating=rating)


def _issue_from(values):
    """One Issue from a parsed ISSUE line's values."""
    from model.issue import Issue

    code, severity, line, message = values
    return Issue(code, severity, line, message)


def load_history(path):
    """Read a history file back into reports - US36b.

    Returns `(reports, rejected)`: the reviews that could be read, in file
    order, and a count of the lines that could not. US34's docstring said
    *"counting and reporting the rejected lines is US36's job"*, and this is
    where that is paid. A caller comparing the count against what `save_review`
    told it it had written can tell whether a history has decayed.

    **A corrupt line costs its own record and nothing else.** That is the whole
    purpose of the story and the argument US33 made for a tag per line over a
    header declaring counts: the damage is bounded by the tag structure. A bad
    FUNC line loses one function and the report keeps the rest.

    **A `REPORT` line starts a new review**, and the FUNC and ISSUE lines after
    it belong to it until the next `REPORT`. There is no separator and no
    count, exactly as `save_review` writes it. So a FUNC line appearing before
    any REPORT has no review to join: it is reported as rejected rather than
    silently dropped, because a reader comparing counts should see it.

    **A rejected line whose tag field says REPORT ends the current review.**
    The review it would have started cannot be built, so the lines after it
    have nothing to attach to and become orphans. A rejected line with any
    other tag leaves the current review open, which is what keeps a damaged
    FUNC line from costing its siblings.

    That distinction can only be drawn as far as the tag field survives. **A
    line damaged beyond recognising its tag leaves the current review open**,
    so if that line was a REPORT, the FUNC and ISSUE lines that followed it are
    attached to the *previous* review instead of being rejected. The line
    accounting still balances - every line is either in a report or counted as
    rejected - but the history is quietly wrong. It is the same shape of fault
    as the FUNC-to-REPORT tag asymmetry recorded at US34, and it has the same
    cause: the tag is the only thing in the format that is not checked against
    anything else.

    **A missing file is an empty history, not an error.** On first run there is
    no `reviews.dat`, and a user who has never saved a review has an empty
    history rather than a broken one. That is the opposite of `scan_file`,
    which raises `OSError` for a missing path, and the two are right for
    different reasons: `scan_file`'s path is named by the user, so its absence
    means they mistyped something and silence would hide it, while this path is
    the tool's own and its absence is the ordinary state of a fresh install.

    Every other `OSError` still propagates. A directory where a file should be,
    or a permission failure, is a real fault and must not be reported as "no
    history yet".
    """
    try:
        with open(path, "r", encoding="utf-8") as handle:
            lines = handle.read().splitlines()
    except FileNotFoundError:              # the first-run case, not a fault
        return ([], 0)

    reports = []
    rejected = 0
    current = None                         # the review the next line joins
    for line in lines:
        parsed = parse_record_line(line)
        if parsed is None:
            rejected = rejected + 1
            if line.split(DELIMITER)[0] == TAG_REPORT:
                current = None             # its followers have nothing to join
            continue
        tag, values = parsed
        if tag == TAG_REPORT:
            current = _report_from(values)
            reports.append(current)
        elif current is None:              # a FUNC or ISSUE with no review
            rejected = rejected + 1
        elif tag == TAG_FUNC:
            current.records.append(_record_from(values))
        else:                              # implicit else: TAG_ISSUE
            current.issues.append(_issue_from(values))
    return (reports, rejected)
