"""Per-file line metrics - member M1 (gsk17, Gunjan).

Measurements taken over the counts the scanner produces, rather than over the
source text itself. `core/scanner.py` is the only module that reads characters;
everything here consumes the integers it hands back, which is what keeps these
functions analysable by hand.
"""


def comment_ratio_percent(comment_lines, code_lines):
    """Comment density as a whole-number percentage - US04.

    The denominator is comment lines plus code lines. Blank lines are counted
    as neither by `classify_line` and never reach this function, so a file
    padded with blank lines is not reported as badly documented.

    **An empty file returns 0, not an error.** A file with no comments and no
    code gives a denominator of zero, and the obvious implementation raises
    `ZeroDivisionError` - a crash rather than a measurement. Nothing is
    documented in an empty file, so 0 is the honest answer and the caller is
    not made to special-case it.

    **The result is floored, not rounded.** 28 comments in 170 lines is 16.47%,
    reported as 16. A reported percentage should never overstate the
    documentation actually present, so the fractional part is discarded. That
    also keeps 100 meaningful: a file containing even one line of code can
    never reach it, so 100 means "comments only" and nothing else.
    """
    if comment_lines < 0:
        raise ValueError("comment_lines must not be negative, got %r"
                         % (comment_lines,))
    if code_lines < 0:
        raise ValueError("code_lines must not be negative, got %r"
                         % (code_lines,))
    counted = comment_lines + code_lines
    if counted == 0:                       # an empty file documents nothing
        return 0
    return comment_lines * 100 // counted  # floored, never rounded up


#: the project's indentation convention, in spaces per nesting level
DEFAULT_SPACES_PER_LEVEL = 4


def depth_from_indent(indent_spaces, spaces_per_level=DEFAULT_SPACES_PER_LEVEL):
    """Convert an indentation width into a nesting depth - US03.

    Takes the width `count_leading_spaces` measured and the convention the file
    is written to, and returns how many whole levels of indentation that width
    represents. The convention is an argument rather than a constant because
    the same width means different depths in differently formatted code; four
    spaces is the project's own default and the usual Python one.

    **The result is floored, not rounded.** A width of 6 against a 4-space
    convention is depth 1, not 2. Real source is not always indented in exact
    multiples - a continuation line, a hand-aligned argument list or a file
    mixing conventions all produce widths that are not whole levels - and the
    depth this returns feeds `rule_nesting`, which raises an issue when depth
    exceeds a limit. Rounding up would let a hand-aligned continuation line
    trigger a nesting finding against code that is not nested at all.

    Under-reporting a depth risks missing a finding; over-reporting invents
    one. An invented finding is the worse failure, because it costs a
    reviewer's time and credibility rather than merely saving none. That is the
    same argument `comment_ratio_percent` makes for flooring its percentage,
    and the two functions floor for the same reason: a derived measure must
    never overstate what it measured.

    **A width below one full level is depth 0.** Two spaces against a 4-space
    convention is top level. Returning 1 would be a defensible "something is
    indented here" reading, and it is not what this function means - depth 0 is
    top level, and a line that has not completed a level of indentation is
    still at top level.

    **No upper bound is imposed.** 200 spaces at 4 per level is depth 50, which
    is absurd code and an accurate measurement of it. Clamping here would hide
    the very thing the nesting rule exists to report.

    **A `spaces_per_level` of 0 is rejected, not defaulted.** It would divide by
    zero, and a caller passing it has a bug that a silent substitution of 4
    would hide - the argument `Thresholds.validate` makes for rejecting a limit
    below 1 rather than clamping it.
    """
    if indent_spaces < 0:
        raise ValueError("indent_spaces must not be negative, got %r"
                         % (indent_spaces,))
    if spaces_per_level < 1:
        raise ValueError("spaces_per_level must be at least 1, got %r"
                         % (spaces_per_level,))
    return indent_spaces // spaces_per_level   # floored, never rounded up
