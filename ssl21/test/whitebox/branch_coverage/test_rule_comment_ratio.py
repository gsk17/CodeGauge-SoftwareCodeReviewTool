"""White-box tests for rule_comment_ratio - US23, Saaket (ssl21).

Technique: branch coverage and condition coverage, inter-procedural by inlining.
Function under test: core.rules.rule_comment_ratio(ratio, minimum, line).

`rule_comment_ratio` delegates its severity to `classify_severity`, so the
callee is **inlined** as in US19 through US22. Unlike those four, this caller
transforms its measurement first.

The rule's own decisions:

    b1  ratio < 0 or ratio > 100   -> ValueError      a disjunction
    b2  minimum < 1                -> ValueError
    b3  ratio >= minimum           -> None

`classify_severity`'s decisions, as reached through this caller:

    c1  actual < 0                       -> ValueError   INFEASIBLE
    c2  limit < 1                        -> ValueError   INFEASIBLE
    c3  actual <= limit                  -> INFO         INFEASIBLE
    c4  actual <= limit + limit // 2     -> MINOR
    c5  actual < 2 * limit               -> MAJOR
    (implicit else)                      -> CRITICAL

Six reachable leaves, so six tests give full branch coverage:

    test                   b1     b2     b3     c4     c5
    ratio_too_low          TRUE   -      -      -      -
    zero_minimum           FALSE  TRUE   -      -      -
    at_the_minimum         FALSE  FALSE  TRUE   -      -
    minor                  FALSE  FALSE  FALSE  TRUE   -
    major                  FALSE  FALSE  FALSE  FALSE  TRUE
    critical               FALSE  FALSE  FALSE  FALSE  FALSE

**b1 is the first compound decision in the project's rule engine, so branch
coverage is not enough for it.** Decision coverage needs b1 TRUE and FALSE, and
one input each way satisfies that. Condition coverage needs each operand both
TRUE and FALSE, which takes a third input:

    ratio   ratio < 0   ratio > 100   b1      covers
    -1      TRUE        FALSE         TRUE    operand 1 TRUE
    101     FALSE       TRUE          TRUE    operand 2 TRUE
    50      FALSE       FALSE         FALSE   both FALSE

**The TRUE/TRUE row does not exist.** No integer is both below 0 and above 100,
so that operand combination is unsatisfiable - which means condition coverage
here is achieved by three inputs rather than the four a disjunction usually
needs, and MC/DC by the same three. The analysis is in
`symbolic_execution/test_rule_comment_ratio.py` finding 1.

**c4 and c5 are not reachable for every minimum.** At `minimum = 1` both are
infeasible and CRITICAL is the only severity; at `minimum = 2`, c5 is
infeasible and MAJOR cannot occur. The witnesses below use `minimum = 10`, the
project default, where all three bands are populated. That dependency of
structural feasibility on an input value is the same one US21 found, inherited
here through the mirror - finding 3.

**`line` appears in no decision**, as in all five rules.
"""

import pytest

from core.rules import CODE_COMMENTS, rule_comment_ratio
from core.severity import CRITICAL, INFO, MAJOR, MINOR


def test_b1_true_by_its_first_operand():
    # ratio < 0 TRUE, ratio > 100 FALSE
    with pytest.raises(ValueError) as caught:
        rule_comment_ratio(-1, 10, 7)
    assert "ratio" in str(caught.value)


def test_b1_true_by_its_second_operand():
    # ratio < 0 FALSE, ratio > 100 TRUE - the input the first test cannot cover
    with pytest.raises(ValueError) as caught:
        rule_comment_ratio(101, 10, 7)
    assert "ratio" in str(caught.value)


def test_b1_false_with_both_operands_false():
    # the third input condition coverage needs
    assert rule_comment_ratio(50, 10, 7) is None


def test_b2_true_a_minimum_below_one():
    # b1 FALSE, b2 TRUE
    with pytest.raises(ValueError) as caught:
        rule_comment_ratio(5, 0, 7)
    assert "minimum" in str(caught.value)


def test_b3_true_at_or_above_the_minimum():
    # b1 FALSE, b2 FALSE, b3 TRUE - the floor is inclusive, so the callee is
    # never entered
    assert rule_comment_ratio(10, 10, 7) is None


def test_c4_true_minor():
    # b3 FALSE, c4 TRUE - a shortfall of at most minimum // 2
    issue = rule_comment_ratio(9, 10, 7)
    assert issue.severity == MINOR
    assert issue.code == CODE_COMMENTS


def test_c5_true_major():
    # c4 FALSE, c5 TRUE
    assert rule_comment_ratio(4, 10, 7).severity == MAJOR


def test_all_decisions_false_critical():
    # every decision FALSE - the implicit else of the inlined callee
    assert rule_comment_ratio(0, 10, 7).severity == CRITICAL


def test_b1_takes_precedence_over_b2():
    # both arguments invalid; the caller learns about the ratio only
    with pytest.raises(ValueError) as caught:
        rule_comment_ratio(-1, 0, 7)
    assert "minimum" not in str(caught.value)


def test_the_boundaries_of_b1():
    # 0 and 100 are valid; -1 and 101 are not
    assert rule_comment_ratio(0, 10, 7) is not None
    assert rule_comment_ratio(100, 10, 7) is None
    for bad in (-1, 101):
        with pytest.raises(ValueError):
            rule_comment_ratio(bad, 10, 7)


def test_the_boundary_of_b3():
    assert rule_comment_ratio(10, 10, 7) is None       # on the floor
    assert rule_comment_ratio(9, 10, 7) is not None    # the first finding


def test_the_boundary_of_c4():
    # MINOR ends where the shortfall exceeds minimum // 2 = 5
    assert rule_comment_ratio(5, 10, 7).severity == MINOR
    assert rule_comment_ratio(4, 10, 7).severity == MAJOR


def test_the_boundary_of_c5():
    # CRITICAL requires the shortfall to reach the minimum, so ratio 0
    assert rule_comment_ratio(1, 10, 7).severity == MAJOR
    assert rule_comment_ratio(0, 10, 7).severity == CRITICAL


def test_c3_is_unreachable_through_this_caller():
    # INFO requires actual <= limit, and the mirror always produces
    # actual = minimum + shortfall with shortfall >= 1
    for minimum in range(1, 30):
        for ratio in range(0, minimum):
            assert rule_comment_ratio(ratio, minimum, 7).severity != INFO


def test_line_appears_in_no_decision():
    first = rule_comment_ratio(4, 10, 1)
    second = rule_comment_ratio(4, 10, 9999)
    assert first.severity == second.severity
    assert (first.line, second.line) == (1, 9999)
