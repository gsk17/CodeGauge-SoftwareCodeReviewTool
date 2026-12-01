"""White-box tests for rule_length - US21, Saaket (ssl21).

Technique: branch coverage, inter-procedural by inlining.
Function under test: core.rules.rule_length(loc, limit, line).

`rule_length` delegates its severity to `classify_severity`, so branch
coverage of the rule alone leaves most of the observable behaviour unreached.
Following the project's convention since US19, the callee is **inlined** and
the combined decision set covered.

`rule_length`'s own decisions:

    b1  loc < 0                  -> ValueError
    b2  limit < 1                -> ValueError
    b3  loc <= limit             -> None
    (implicit else)              -> build an Issue, severity from the callee

`classify_severity`'s decisions, as reached through this caller:

    c1  actual < 0               -> ValueError      INFEASIBLE
    c2  limit < 1                -> ValueError      INFEASIBLE
    c3  actual <= limit          -> INFO            INFEASIBLE
    c4  actual <= limit + limit // 2   -> MINOR
    c5  actual < 2 * limit             -> MAJOR
    (implicit else)                    -> CRITICAL

Six reachable leaves, so six tests give full branch coverage of the inlined
program:

    test                   b1     b2     b3     c4     c5
    negative_loc           TRUE   -      -      -      -
    zero_limit             FALSE  TRUE   -      -      -
    within_the_limit       FALSE  FALSE  TRUE   -      -
    minor                  FALSE  FALSE  FALSE  TRUE   -
    major                  FALSE  FALSE  FALSE  FALSE  TRUE
    critical               FALSE  FALSE  FALSE  FALSE  FALSE

**Three of the callee's leaves are unreachable through this caller**, and no
input can cover them. c1 and c2 restate validations the caller has already
made, and c3 is excluded because the caller only calls at all when
`loc > limit`. Covering them requires calling `classify_severity` directly,
which US26's own tests do; they are not coverage debt for this story. See
`symbolic_execution/test_rule_length.py` findings 1 and 2.

**c4 and c5 are not reachable for every limit either.** At `limit = 1` both
are infeasible and CRITICAL is the only severity the rule can produce; at
`limit = 2`, c5 is infeasible and MAJOR cannot occur. The witnesses below use
`limit = 50`, where all three bands are populated. That dependency of
*structural* feasibility on an input value is finding 3 of the symbolic
analysis, and it is the same fact `reachable_severities` reports and
`MIN_SOUND_LIMIT` names.

**`line` appears in no decision.** It is carried into the Issue untouched and
never compared, so it cannot affect coverage. One of the three arguments is
invisible to this analysis.
"""

import pytest

from core.rules import CODE_LENGTH, rule_length
from core.severity import CRITICAL, INFO, MAJOR, MINOR


def test_b1_true_negative_loc():
    # b1 TRUE - returns before b2, so the equally invalid limit is never
    # looked at and never named in the message
    with pytest.raises(ValueError) as caught:
        rule_length(-1, 0, 7)
    assert "loc" in str(caught.value)


def test_b2_true_a_limit_below_one():
    # b1 FALSE, b2 TRUE
    with pytest.raises(ValueError) as caught:
        rule_length(60, 0, 7)
    assert "limit" in str(caught.value)


def test_b3_true_within_the_limit():
    # b1 FALSE, b2 FALSE, b3 TRUE - the limit is inclusive, so a function
    # sitting exactly on it raises nothing and the callee is never entered
    assert rule_length(50, 50, 7) is None


def test_c4_true_minor():
    # b3 FALSE, c4 TRUE - MINOR runs to limit + limit // 2, which is 75 here
    issue = rule_length(51, 50, 7)
    assert issue.severity == MINOR
    assert issue.code == CODE_LENGTH


def test_c5_true_major():
    # c4 FALSE, c5 TRUE - above 75 and below 2 * 50
    assert rule_length(90, 50, 7).severity == MAJOR


def test_all_decisions_false_critical():
    # every decision FALSE - the implicit else of the inlined callee
    assert rule_length(100, 50, 7).severity == CRITICAL


def test_b1_takes_precedence_over_b2():
    # both arguments invalid; the caller learns about one fault only
    with pytest.raises(ValueError) as caught:
        rule_length(-5, -5, 7)
    assert "limit" not in str(caught.value)


def test_the_boundary_of_b3():
    assert rule_length(50, 50, 7) is None        # on the limit
    assert rule_length(51, 50, 7) is not None    # the first finding


def test_the_boundary_of_c4():
    # MINOR ends at limit + limit // 2 = 75
    assert rule_length(75, 50, 7).severity == MINOR
    assert rule_length(76, 50, 7).severity == MAJOR


def test_the_boundary_of_c5():
    # CRITICAL begins at 2 * limit = 100
    assert rule_length(99, 50, 7).severity == MAJOR
    assert rule_length(100, 50, 7).severity == CRITICAL


def test_c3_is_unreachable_through_this_caller():
    # INFO requires loc <= limit, and b3 has already returned None for every
    # such input, so no call to the rule can produce an INFO issue. Exhausted
    # over the range rather than asserted.
    for limit in range(1, 30):
        for loc in range(0, 120):
            issue = rule_length(loc, limit, 7)
            assert issue is None or issue.severity != INFO


def test_line_appears_in_no_decision():
    # the same two measurements with different line numbers take the same
    # path and differ only in the field that was never compared
    first = rule_length(90, 50, 1)
    second = rule_length(90, 50, 9999)
    assert first.severity == second.severity
    assert (first.line, second.line) == (1, 9999)
