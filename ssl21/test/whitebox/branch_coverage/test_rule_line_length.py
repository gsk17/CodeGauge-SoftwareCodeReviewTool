"""White-box tests for rule_line_length - US24, Saaket (ssl21).

Technique: branch coverage, inter-procedural by inlining.
Function under test: core.rules.rule_line_length(length, limit, line).

The sixth rule, and **the first since US21 whose inlined analysis is identical
to an earlier story's.** US23 broke the pattern by mirroring its measurement;
this one restores it.

The rule's own decisions:

    b1  length < 0    -> ValueError
    b2  limit < 1     -> ValueError
    b3  length <= limit -> None

`classify_severity`'s, as reached through this caller:

    c1  actual < 0                     -> ValueError   INFEASIBLE
    c2  limit < 1                      -> ValueError   INFEASIBLE
    c3  actual <= limit                -> INFO         INFEASIBLE
    c4  actual <= limit + limit // 2   -> MINOR
    c5  actual < 2 * limit             -> MAJOR
    (implicit else)                    -> CRITICAL

Six reachable leaves, six tests:

    test                b1     b2     b3     c4     c5
    negative_length     TRUE   -      -      -      -
    zero_limit          FALSE  TRUE   -      -      -
    within_the_limit    FALSE  FALSE  TRUE   -      -
    minor               FALSE  FALSE  FALSE  TRUE   -
    major               FALSE  FALSE  FALSE  FALSE  TRUE
    critical            FALSE  FALSE  FALSE  FALSE  FALSE

**The three infeasible leaves are the same three, for the same reasons.** c1
and c2 restate validations b1 and b2 have already made; c3 is excluded because
the caller only calls when `length > limit`. US21 proved this; US23 had to
re-prove it because its measurement reaches the callee transformed. Here the
argument transfers unchanged, which is the first time in three stories that has
been true.

**c4 and c5 are not reachable at every limit.** At `limit = 1` both are
infeasible and CRITICAL is the only severity; at `limit = 2`, c5 is infeasible.
The witnesses use `limit = 100`, the project default, where all three bands are
populated.

**`line` appears in no decision**, as in all six rules.
"""

import pytest

from core.rules import CODE_LINE_LENGTH, rule_line_length
from core.severity import CRITICAL, INFO, MAJOR, MINOR


def test_b1_true_a_negative_length():
    with pytest.raises(ValueError) as caught:
        rule_line_length(-1, 0, 7)
    assert "length" in str(caught.value)


def test_b2_true_a_limit_below_one():
    with pytest.raises(ValueError) as caught:
        rule_line_length(120, 0, 7)
    assert "limit" in str(caught.value)


def test_b3_true_within_the_limit():
    # the callee is never entered
    assert rule_line_length(100, 100, 7) is None


def test_c4_true_minor():
    issue = rule_line_length(101, 100, 7)
    assert issue.severity == MINOR
    assert issue.code == CODE_LINE_LENGTH


def test_c5_true_major():
    assert rule_line_length(180, 100, 7).severity == MAJOR


def test_all_decisions_false_critical():
    assert rule_line_length(200, 100, 7).severity == CRITICAL


def test_b1_takes_precedence_over_b2():
    with pytest.raises(ValueError) as caught:
        rule_line_length(-5, -5, 7)
    assert "limit" not in str(caught.value)


def test_the_boundary_of_b3():
    assert rule_line_length(100, 100, 7) is None
    assert rule_line_length(101, 100, 7) is not None


def test_the_boundary_of_c4():
    assert rule_line_length(150, 100, 7).severity == MINOR
    assert rule_line_length(151, 100, 7).severity == MAJOR


def test_the_boundary_of_c5():
    assert rule_line_length(199, 100, 7).severity == MAJOR
    assert rule_line_length(200, 100, 7).severity == CRITICAL


def test_c3_is_unreachable_through_this_caller():
    for limit in range(1, 30):
        for length in range(0, 120):
            issue = rule_line_length(length, limit, 7)
            assert issue is None or issue.severity != INFO


def test_c1_and_c2_are_unreachable_through_this_caller():
    # every call that reaches the callee carries length >= 0 and limit >= 1
    for limit in range(1, 30):
        for length in range(limit + 1, limit * 3 + 4):
            assert length >= 0 and limit >= 1
            assert rule_line_length(length, limit, 7) is not None


def test_line_appears_in_no_decision():
    first = rule_line_length(180, 100, 1)
    second = rule_line_length(180, 100, 9999)
    assert first.severity == second.severity
    assert (first.line, second.line) == (1, 9999)
