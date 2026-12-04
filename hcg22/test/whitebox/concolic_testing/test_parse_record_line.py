"""White-box tests for parse_record_line - US34, Harshita (hcg22).

Technique: concolic (dynamic symbolic) execution, inter-procedural by inlining.
Function under test: core.storage.parse_record_line(line).

Seeded with a real `FUNC` line - `serialise_report`'s own output for a method
the tool would meet - so the first concrete run is the round trip the story was
waiting for rather than a hand-written string.

    It.  Input                            Path  Negated          Next
    1    `FUNC|withdraw|12|20|3|2|5|OK`   P6    b4 via b6        `...|x|OK`
    2    `FUNC|withdraw|12|20|3|x|5|OK`   P5    b5 (the other
                                                route to b4)     `...||5|OK`
    3    `FUNC|withdraw|12|20|3||5|OK`    P4    b3               drop a field
    4    `FUNC|withdraw|12|20|3|2|5`      P3    b2               `SUMMARY|...`
    5    `SUMMARY|withdraw|12|20|3|2|5|OK` P2   b1               `None`
    6    `None`                           P1    none             -

Six iterations, six paths, **100% path coverage with no backtracking.**

### The step that negated a helper's branch, not the caller's

Iteration 1 negates b4, `not _is_count(fields[position])`. b4 is not a
predicate over the input - it is the return value of a call, and the call has
two leaves of its own. So the solver has to choose **which of the helper's
branches to satisfy**:

    b5   the field is empty                model `...|20|3||5|OK`
    b6   the field holds a non-digit        model `...|20|3|x|5|OK`

Both make b4 TRUE and both reach the same leaf of the parser. Iterations 1 and
2 take one each, which is why six iterations cover six paths rather than five.

This is the same situation US23's iteration 5 met from the other direction.
There a single decision was a disjunction and negating it offered two models;
here a single decision is a *call* and satisfying it offers two. **In both
cases path coverage of the caller is reached while a branch of the condition
stays unevaluated**, and in both the fix is to spend an extra iteration rather
than to declare the walk complete.

### The step where the solver had to shorten the input

Iteration 3 negates b3, `len(fields) != FIELD_COUNTS[tag]`. The constraint is
on a *derived length*, so the solver cannot answer by changing a character - it
has to add or remove a field.

Both directions model it. Removing one is chosen because it is the corruption a
truncated write produces, and a truncated write is the failure `load_history`
exists to survive; adding one is the corruption an unescaped delimiter
produces, and that is covered where it arises, in the delimiter tests. **The
negated predicate does not say which direction matters - the story does.**

### The step the walk could not take, and why it is iteration 5 and not iteration 4

Negating b2 needs a tag outside the table. The table holds three literal
strings, so the models are every other string in the world, and nothing in the
path condition narrows them. `SUMMARY` is chosen because it is a *plausible*
tag - the sort of thing a future story might add - rather than random junk,
which makes the test read as "an unrecognised record kind" instead of "a
corrupt byte".

That choice is not forced and not boundary-shaped: unlike US03's `L = 0` or
US13's `limit + 6`, there is no edge to sit on. **The first negation in the
project whose model space has no natural representative**, and the reason the
selection is argued in a comment rather than derived.

### What the walk does not reach

The tag asymmetry of finding 4, which is the most consequential thing the
symbolic analysis found. A `FUNC` line relabelled `REPORT` **takes P6** - the
valid path - and returns a well-formed tuple with wrong semantics. Every branch
outcome is identical to a correct REPORT line's, so no negation can produce it
and no coverage measure is deficient while it is missing.

It joins US08's lambda default and US23's unsatisfiable minimum: **three
defects in this sprint that change the answer without changing the path.** All
three were found by solving the path condition for what it admits rather than
by exploring where control can go, and that contrast is the clearest result
Sprint 2 produced about the techniques themselves.

The cases appended after the walk are those solved results.
"""

import pytest

from core.storage import (
    DELIMITER,
    FIELD_COUNTS,
    NUMERIC_FIELDS,
    TAG_FUNC,
    TAG_REPORT,
    parse_record_line,
    serialise_report,
)
from model.function_record import FunctionRecord
from model.review_report import ReviewReport


def _seed_line():
    record = FunctionRecord("withdraw", 12, 20, 3, 2, 4, 1, 2, 1, 70, 0,
                            cc=5, rating="OK")
    report = ReviewReport("a.py", 40, 8, 5, [record], [], 85, "B")
    return serialise_report(report)[1]


def test_iteration_1_the_seed_is_the_serialiser_s_own_output():
    line = _seed_line()
    assert line == "FUNC|withdraw|12|20|3|2|5|OK"
    assert parse_record_line(line) == (TAG_FUNC,
                                       ("withdraw", 12, 20, 3, 2, 5, "OK"))


def test_iteration_1_negating_b4_through_the_non_digit_route():
    assert parse_record_line("FUNC|withdraw|12|20|3|x|5|OK") is None


def test_iteration_2_negating_b4_through_the_empty_route():
    # the other leaf of _is_count, reaching the same leaf of the parser
    assert parse_record_line("FUNC|withdraw|12|20|3||5|OK") is None


def test_iteration_2_the_two_routes_are_different_faults():
    # an empty field is a missing value; a non-digit field is a wrong one
    assert parse_record_line("FUNC|withdraw|12|20|3||5|OK") is None
    assert parse_record_line("FUNC|withdraw|12|20|3|x|5|OK") is None


def test_iteration_3_negating_the_field_count_by_shortening():
    # the corruption a truncated write produces
    assert parse_record_line("FUNC|withdraw|12|20|3|2|5") is None


def test_iteration_3_the_other_direction_models_it_too():
    # the corruption an unescaped delimiter produces
    assert parse_record_line("FUNC|withdraw|12|20|3|2|5|OK|extra") is None


def test_iteration_4_negating_the_tag():
    # a plausible unrecognised record kind rather than random junk
    assert parse_record_line("SUMMARY|withdraw|12|20|3|2|5|OK") is None


def test_iteration_4_the_model_space_has_no_natural_boundary():
    # every string outside the table satisfies the constraint equally
    for tag in ("SUMMARY", "RECORD", "funcs", "FUNC ", " FUNC", "FUN", "FUNCX"):
        assert parse_record_line(tag + "|withdraw|12|20|3|2|5|OK") is None


def test_iteration_5_the_last_leaf():
    with pytest.raises(ValueError) as caught:
        parse_record_line(None)
    assert "line" in str(caught.value)


# ---------------------------------------------------------------------------
# Not produced by the walk, and not producible by it: a defect that takes the
# valid path.
# ---------------------------------------------------------------------------


def test_outside_the_walk_a_func_line_relabelled_report_takes_the_valid_path():
    relabelled = TAG_REPORT + _seed_line()[len(TAG_FUNC):]
    parsed = parse_record_line(relabelled)
    assert parsed is not None                       # no branch outcome differs
    assert parsed == (TAG_REPORT, ("withdraw", 12, 20, 3, 2, "5", "OK"))


def test_outside_the_walk_the_reverse_relabelling_is_caught():
    valid_report = "REPORT|a.py|40|8|5|85|B|2026-12-04T09:00:00"
    relabelled = TAG_FUNC + valid_report[len(TAG_REPORT):]
    assert len(relabelled.split(DELIMITER)) == FIELD_COUNTS[TAG_FUNC]
    assert parse_record_line(relabelled) is None


def test_outside_the_walk_the_masks_explain_the_asymmetry():
    assert set(NUMERIC_FIELDS[TAG_REPORT]) < set(NUMERIC_FIELDS[TAG_FUNC])


def test_outside_the_walk_the_isdigit_trap():
    assert "²".isdigit() is True
    with pytest.raises(ValueError):
        int("²")
    assert parse_record_line("ISSUE|CC001|MAJOR|²|m") is None
