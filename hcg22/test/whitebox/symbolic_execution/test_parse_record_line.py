"""White-box tests for parse_record_line - US34, Harshita (hcg22).

Technique: symbolic execution, inter-procedural by inlining `_is_count`.
Function under test: core.storage.parse_record_line(line).

**Symbolic inputs.** One symbolic string, the line, with the derived terms
`fields = line.split("|")`, `tag = fields[0]`, and `n = len(fields)`.

    Path  Path condition                              Witness              Returns
    P1    line is None                                None                 ValueError
    P2    tag not in FIELD_COUNTS                     "SUMMARY|..."        None
    P3    tag valid, n != FIELD_COUNTS[tag]           "FUNC|a|1|2|3|4|5"   None
    P4    tag valid, n correct, some count empty      "FUNC|a||2|3|4|5|OK" None
    P5    tag valid, n correct, some count non-digit  "FUNC|a|x|2|3|4|5|OK" None
    P6    tag valid, n correct, all counts digits     "FUNC|a|1|2|3|4|5|OK" (tag, values)

Six leaves. P4 and P5 are one leaf of the parser reached through the two
different leaves of `_is_count`.

### Finding 1 - the loop bound comes from a table, not from the input

Every other loop analysed in this project is bounded by the length of
something the caller passed: US02 walks the characters of a line, US08 walks a
parameter list, US33 iterates a report's records. **This loop is bounded by
`len(NUMERIC_FIELDS[tag])`, which is 1, 4 or 5 depending on which of three
literal tags the data names.**

So the unrolling bound is per-tag and structural:

    ISSUE   1 iteration   a second is unreachable for any input
    REPORT  4 iterations
    FUNC    5 iterations

An ISSUE line cannot reach a second iteration however it is corrupted, because
the table says there is one numeric field and the table is not data. That makes
the k = 2 convention meaningless for one third of this function's inputs and
exceeded for the other two thirds - the only loop in the project where the
bound is neither a convention nor an input property.

The consequence for testing is that **a rejection at the fifth numeric field is
a different path from a rejection at the first**, and only a FUNC line can
reach it. The branch-coverage file exercises every position of every tag for
exactly that reason.

### Finding 2 - `str.isdigit()` would have turned a rejection into a crash

`_is_count` tests characters against the literal `"0123456789"` rather than
calling `str.isdigit()`. The two differ, and the difference is a defect:

    "2".isdigit()   True    int("2")   == 2
    "٣".isdigit()   True    int("٣")   == 3        Arabic-Indic, accepted
    "²".isdigit()   True    int("²")   raises      superscript, refused

`str.isdigit()` is true for characters with a Unicode digit property that
`int()` does not accept, superscripts among them. An implementation using it
would pass the guard and then raise inside the conversion, **breaking the one
promise this function makes** - that no stored line can make it raise.

A file containing `FUNC|f|¹|2|3|4|5|OK` is not plausible, but it does not have
to be: the promise is unconditional because `load_history` depends on it
unconditionally. A guard that holds for plausible inputs and fails for
implausible ones is not a guard, it is a hope.

**This is the second time in the project that two apparently equivalent
spellings of a guard turned out to differ** - US03 finding 2 was the first,
where `== 0` and `< 1` diverged on a negative divisor. Both were caught by
asking what the path condition actually admits rather than what the author
intended.

### Finding 3 - `!=` on the field count is what contains the delimiter damage

b3 compares `n` to the expected count with `!=`, so it rejects in both
directions. Written `<` it would accept a long line, and a long line is exactly
how US33's unescaped delimiter arrives: a `|` inside a message makes an ISSUE
line six fields, and the extra field would be silently dropped while the
message came back truncated at the pipe.

So the strictness is not defensive tidiness. **It is the mechanism by which
US33's documented limitation becomes a contained failure instead of silent data
corruption**, and it is the reason the tagged format is better than a header
declaring counts: one bad line is refused, and the rest of the file is read.

### Finding 4 - the numeric mask disambiguates REPORT from FUNC, but only one way round

REPORT and FUNC both carry eight fields, so the field count cannot tell them
apart. Their numeric masks differ:

    REPORT  positions 2,3,4,5      code, comment, blank, score
    FUNC    positions 2,3,4,5,6    start_line, loc, params, depth, cc

**A REPORT line relabelled FUNC is rejected**, because position 6 holds the
grade - a letter - where FUNC expects `cc`:

    FUNC|a.py|40|8|5|85|B|2026-12-04T09:00:00     ->  None, "B" is not a count

**A FUNC line relabelled REPORT is accepted**, because every position REPORT
checks is numeric in a FUNC line too:

    REPORT|withdraw|12|20|3|2|5|OK  ->  (REPORT, ("withdraw", 12, 20, 3, 2, "5", "OK"))

The record comes back as a report whose file is called `withdraw`, whose score
is 2, whose grade is `"5"` and whose timestamp is `"OK"`. Nothing raises and
nothing is reported.

So a single corrupted byte in a tag is caught in one direction and silently
mis-parsed in the other. **The asymmetry is a property of which fields the two
tags happen to type**, not of any decision anyone made, and it would be closed
by validating the grade against `A`-`F` or the timestamp against a shape -
neither of which this story requires.

**Flagged for US36.** `load_history` reads a whole file; if it assembles
records by tag it will put that mis-parsed line in the wrong list, and the
report it reconstructs will be wrong rather than incomplete. That is a worse
outcome than a rejection, and it is the one case where this function's
"reject, do not raise" contract does not protect the caller.

### Finding 5 - the None/empty distinction is the story's substance, and it is one branch

`parse_record_line(None)` raises; `parse_record_line("")` returns None. The two
are adjacent in the code - b1 then b2 - and they encode the decision taken on 2
December: data faults return, caller faults raise.

Symbolically they are the same shape of input, a value the caller supplied that
is not a stored line. **The split is a policy, not a consequence of the
arithmetic**, which is why it is the only thing in this function a reader could
reasonably have expected to go the other way, and why the docstring argues for
it rather than stating it.
"""

import pytest

from core.storage import (
    DELIMITER,
    FIELD_COUNTS,
    NUMERIC_FIELDS,
    TAG_FUNC,
    TAG_ISSUE,
    TAG_REPORT,
    parse_record_line,
    serialise_report,
)
from core.severity import MAJOR
from model.function_record import FunctionRecord
from model.issue import Issue
from model.review_report import ReviewReport

VALID_REPORT = "REPORT|a.py|40|8|5|85|B|2026-12-04T09:00:00"
VALID_FUNC = "FUNC|withdraw|12|20|3|2|5|OK"
VALID_ISSUE = "ISSUE|CC001|MAJOR|12|complexity 14 exceeds limit 10"


def test_p1_none_raises():
    with pytest.raises(ValueError) as caught:
        parse_record_line(None)
    assert "line" in str(caught.value)


def test_p2_an_unknown_tag():
    assert parse_record_line("SUMMARY|a|1|2|3|4|5|6") is None


def test_p3_a_wrong_field_count():
    assert parse_record_line("FUNC|a|1|2|3|4|5") is None


def test_p4_an_empty_count():
    assert parse_record_line("FUNC|a||2|3|4|5|OK") is None


def test_p5_a_non_digit_count():
    assert parse_record_line("FUNC|a|x|2|3|4|5|OK") is None


def test_p6_a_valid_line():
    assert parse_record_line(VALID_FUNC) == (TAG_FUNC,
                                             ("withdraw", 12, 20, 3, 2, 5, "OK"))


def test_finding_1_the_loop_bound_is_a_table_lookup():
    assert len(NUMERIC_FIELDS[TAG_ISSUE]) == 1
    assert len(NUMERIC_FIELDS[TAG_REPORT]) == 4
    assert len(NUMERIC_FIELDS[TAG_FUNC]) == 5


def test_finding_1_an_issue_line_cannot_reach_a_second_iteration():
    # however it is corrupted, there is one numeric field to check
    fields = VALID_ISSUE.split(DELIMITER)
    for position in range(1, len(fields)):
        damaged = list(fields)
        damaged[position] = "x"
        result = parse_record_line(DELIMITER.join(damaged))
        # only position 3 is numeric, so only that corruption rejects
        if position == 3:
            assert result is None
        else:
            assert result is not None


def test_finding_1_a_rejection_at_the_fifth_field_is_its_own_path():
    # only a FUNC line reaches it
    assert parse_record_line("FUNC|a|1|2|3|4|x|OK") is None
    assert parse_record_line("FUNC|a|1|2|3|4|5|OK") is not None


def test_finding_2_isdigit_would_have_crashed_where_this_rejects():
    # the characters that separate the two spellings of the guard
    assert "²".isdigit() is True            # superscript two
    with pytest.raises(ValueError):
        int("²")                             # what isdigit would have allowed
    # and the function rejects it instead of raising
    assert parse_record_line("ISSUE|CC001|MAJOR|²|m") is None


def test_finding_2_the_promise_holds_for_implausible_input_too():
    for odd in ("²", "¹", "٣", "⅕", "1²"):
        assert parse_record_line("ISSUE|CC001|MAJOR|%s|m" % odd) is None


def test_finding_3_a_long_line_is_rejected_not_truncated():
    report = ReviewReport("a.py", 1, 1, 1, [],
                          [Issue("CC001", MAJOR, 7, "complexity 12 | limit 10")],
                          80, "B")
    line = serialise_report(report)[1]
    assert len(line.split(DELIMITER)) == 6
    assert parse_record_line(line) is None


def test_finding_4_a_report_line_relabelled_func_is_rejected():
    relabelled = TAG_FUNC + VALID_REPORT[len(TAG_REPORT):]
    assert len(relabelled.split(DELIMITER)) == FIELD_COUNTS[TAG_FUNC]
    assert parse_record_line(relabelled) is None


def test_finding_4_a_func_line_relabelled_report_is_accepted():
    # the asymmetry, pinned so US36 knows about it
    relabelled = TAG_REPORT + VALID_FUNC[len(TAG_FUNC):]
    parsed = parse_record_line(relabelled)
    assert parsed is not None
    assert parsed == (TAG_REPORT, ("withdraw", 12, 20, 3, 2, "5", "OK"))


def test_finding_4_the_masks_are_what_cause_the_asymmetry():
    # every position REPORT types is also typed by FUNC; the reverse is false
    assert set(NUMERIC_FIELDS[TAG_REPORT]) < set(NUMERIC_FIELDS[TAG_FUNC])


def test_finding_5_none_raises_and_empty_returns():
    with pytest.raises(ValueError):
        parse_record_line(None)
    assert parse_record_line("") is None
    assert parse_record_line("   ") is None


def test_the_function_never_raises_on_a_string():
    # exhaustive over every single-field corruption of all three tags
    for line in (VALID_REPORT, VALID_FUNC, VALID_ISSUE):
        fields = line.split(DELIMITER)
        for position in range(0, len(fields)):
            for bad in ("", "x", "1.5", " ", "-1", "²", "a|b"):
                damaged = list(fields)
                damaged[position] = bad
                result = parse_record_line(DELIMITER.join(damaged))
                assert result is None or isinstance(result, tuple)
