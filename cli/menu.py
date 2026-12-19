"""The text menu - member M3 (ssl21, Saaket).

**The last story in the backlog, and the only interactive code in the project.**
Everything else is a function of its arguments; this reads from a person and
writes back to them.

### The console is a parameter

    run(read=input, write=print, history_path=DEFAULT_HISTORY)

`main.main()` calls `run()` with nothing and gets the real console. The tests
pass a scripted list and a collecting list, which is what makes a session
reproducible.

The implementation plan's draft tests assumed `capsys` and a monkeypatched
`stdin`. Two reasons this went the other way. A test that replaces a built-in
tests the harness as much as the program - and, the reason that actually
decided it, **`run` is the only function in this project that cannot be called
twice with the same arguments and behave the same way** unless its input is one
of those arguments. Every suite in this repository relies on that property, and
there was no reason for the last story to be the exception.

`print` still appears exactly once in the codebase: as this function's default.

### Where the decisions live

`run` itself dispatches on a string. The two things that can actually be got
wrong are separate functions, so each can be partitioned on its own without
driving the loop:

| Function | Promise |
|---|---|
| `handle_review_choice(path, thresholds)` | returns text, never raises |
| `apply_threshold_change(thresholds, name, text)` | returns a bool, and changes nothing unless it returns True |

**`review_file` raises `OSError` for a path that is not there, and that is
right for a library and wrong for a menu.** A mistyped path should cost a line
of output, not the session. `handle_review_choice` is the boundary between the
two conventions, and it is the only place in the project that converts an
exception into a sentence.

### Why the value arrives as text

`apply_threshold_change` takes what the person typed rather than an `int`,
because converting it is part of deciding whether to accept it.
`Thresholds.validate` takes an `int` and refuses a `bool`, so `"4"` has to
become `4` before it can be judged - and `"abc"`, `"4.5"`, `"1e3"`, `"0x10"`,
`"+"` and `""` all have to be refused without raising.

**Nothing is written until the value has been judged.** The validator decides,
then the attribute is set, never the other way round, which is the property the
random suite states as "no sequence of menu input can produce a configuration
`Thresholds.validate` would reject".

One consequence is worth recording rather than fixing. `int()` accepts digits
outside ASCII, so a threshold typed as an Arabic-Indic numeral is accepted and
stored as the integer it denotes. US34's `_is_count` deliberately refuses those
characters when *reading a stored line*, because `str.isdigit()` is true for
characters `int()` would reject and a history must never crash on its own file.
The two are not inconsistent in effect - a value accepted here is stored by
`str()` as ASCII and read back by `_is_count` without complaint - but the two
layers do disagree about what a digit is, and a later story that compares them
should know that.
"""

from core.history import compare_scores
from core.storage import load_history, save_review
from cli.formatter import format_report
from cli.review import review_file
from model.thresholds import Thresholds

#: where a history is kept when the caller does not say. Git-ignored: it is
#: data the tool produces, not source.
DEFAULT_HISTORY = "reviews.dat"

#: the menu, written once. No line of it contains the words the invalid-choice
#: message uses, so a test can count that message without matching the menu.
MENU = (
    "",
    "CO7095 CODE REVIEW TOOL",
    "  1) Review a file",
    "  2) Change a threshold",
    "  3) Show the review history",
    "  4) Show the current thresholds",
    "  5) Quit",
)

CHOICE_REVIEW = "1"
CHOICE_THRESHOLD = "2"
CHOICE_HISTORY = "3"
CHOICE_THRESHOLDS = "4"
CHOICE_QUIT = "5"


def _ask(read, prompt):
    """One answer from the person, or None when the input has ended.

    `EOFError` is not an error here. A piped session ends, and a session that
    ends is a session that is over - so it is reported as "no answer" and every
    caller treats that as a quit. The alternative is a traceback at the end of
    every `echo 5 | python main.py`.
    """
    try:
        return read(prompt).strip()
    except EOFError:
        return None


def _attempt_review(path, thresholds):
    """`(report, text)` - the report when there is one, and what to show.

    `run` needs the report, to save it and to compare it against the last one;
    `handle_review_choice` needs only the text. Rather than have the tested
    helper return a pair whose first half its own callers ignore, the pair is
    produced here and the helper drops it.

    **Two kinds of failure, two messages.** `OSError` means the file could not
    be read - a typo, a directory, a permission. `ValueError` means it was read
    and could not be measured, which today means a multi-line signature from
    `count_parameters`. They are distinguished because they tell the person to
    do different things: check the path, or look at the file.
    """
    try:
        report = review_file(path, thresholds)
    except OSError:
        return (None, "Cannot read file: %s" % (path,))
    except ValueError as error:
        return (None, "Cannot review file: %s (%s)" % (path, error))
    return (report, format_report(report))


def handle_review_choice(path, thresholds):
    """Review a file and return what to show for it - US39.

    **Never raises, for any path.** That is the whole of its contract and the
    reason it exists as its own function.
    """
    return _attempt_review(path, thresholds)[1]


def apply_threshold_change(thresholds, name, text):
    """Set one threshold from typed text, or refuse to - US39.

    Returns True when the value was accepted and written, False when it was
    not. **A False result leaves every threshold exactly as it was** - not only
    the one named, which is why the random suite compares the whole object.

    The order is: convert, validate, then write. A value that cannot be
    converted is refused before the validator sees it, and a value the
    validator refuses is never written.
    """
    try:
        value = int(text.strip())
    except ValueError:                     # "abc", "4.5", "1e3", "+", ""
        return False
    if not Thresholds.validate(name, value):
        return False
    setattr(thresholds, name, value)       # only ever after validate agrees
    return True


def _previous_score(history_path, file_name):
    """The score of the last stored review of this file, or None.

    Read before the new review is saved, so "the last review" means the one
    before this one rather than this one.
    """
    reports, _ = load_history(history_path)
    for report in reversed(reports):
        if report.file_name == file_name:
            return report.score
    return None


def _history_summary(history_path):
    """The stored history as text, including when there is none.

    **An empty history says so**, rather than printing nothing - the decision
    US33 and US38 both took, for the reason both recorded: an empty output
    cannot be told apart from a failure.

    The count of unreadable lines is on the same line as the count of reviews
    whether it is zero or not. A reader comparing a history against what was
    written needs the number every time, and a message that appears only on
    damage is a message nobody learns to look for.
    """
    reports, rejected = load_history(history_path)
    if not reports:
        return "History: no reviews yet."
    lines = ["History: %d reviews, %d unreadable lines."
             % (len(reports), rejected)]
    for report in reports:
        lines.append("  %s  score %d  grade %s  %s"
                     % (report.file_name, report.score, report.grade,
                        report.timestamp))
    return "\n".join(lines)


def _record(report, history_path, write):
    """Save a review and say how it compares with the last one."""
    previous = _previous_score(history_path, report.file_name)
    save_review(report, history_path)
    if previous is not None:
        write("Compared with the last review: %s"
              % (compare_scores(previous, report.score),))


def run(read=input, write=print, history_path=DEFAULT_HISTORY):
    """The menu loop - US39.

    Five options, repeated until the person quits or the input ends. Returns
    None: the tool's result is what it wrote and what it saved.

    **The menu is shown before the first answer is read**, so a session that
    ends immediately still produced something - which is what a person piping
    input and a test checking an empty script both need.

    The `Thresholds` live for the length of the session. A change made at
    option 2 is in force for every later review, which is the point of the
    story: *"without editing code"*.
    """
    thresholds = Thresholds()
    while True:
        for line in MENU:
            write(line)
        choice = _ask(read, "Choice: ")
        if choice is None:                 # the input ended
            return
        if choice == CHOICE_QUIT:
            write("Goodbye.")
            return
        if choice == CHOICE_REVIEW:
            path = _ask(read, "Path of the file to review: ")
            if path is None:
                return
            report, text = _attempt_review(path, thresholds)
            write(text)
            if report is not None:         # nothing is stored for a failure
                _record(report, history_path, write)
        elif choice == CHOICE_THRESHOLD:
            name = _ask(read, "Threshold to change: ")
            if name is None:
                return
            value = _ask(read, "New value: ")
            if value is None:
                return
            if apply_threshold_change(thresholds, name, value):
                write("%s is now %d" % (name, getattr(thresholds, name)))
            else:
                write("Rejected: %r is not a usable value for %r"
                      % (value, name))
        elif choice == CHOICE_HISTORY:
            write(_history_summary(history_path))
        elif choice == CHOICE_THRESHOLDS:
            for name in Thresholds.NAMES:
                write("  %-20s %d" % (name, getattr(thresholds, name)))
        else:
            write("%r is not a valid choice." % (choice,))
