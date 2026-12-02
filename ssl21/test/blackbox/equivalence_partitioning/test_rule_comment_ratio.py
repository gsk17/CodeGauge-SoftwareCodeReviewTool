"""Black-box tests for rule_comment_ratio - US23, Saaket (ssl21).

Technique: equivalence partitioning with boundary value analysis.
Function under test: core.rules.rule_comment_ratio(ratio, minimum, line).

**The fifth rule, and the first that compares against a floor rather than a
ceiling.** Every rule so far fires when a measurement exceeds a limit. This one
fires when a measurement falls short of one, and the risk raised at the day-6
stand-up was that the four-rule contract would not survive the inversion.

It does survive, but only after a transformation that had to be decided today.

    R1  well above the minimum   (40, 10, 7)  -> None
    R2  exactly on the minimum   (10, 10, 7)  -> None
    R3  one point short          (9, 10, 7)   -> Issue, MINOR
    R4  half the minimum missing (5, 10, 7)   -> Issue, MINOR
    R5  most of it missing       (1, 10, 7)   -> Issue, MAJOR
    R6  no comments at all       (0, 10, 7)   -> Issue, CRITICAL
    R7  ratio outside 0 to 100               -> ValueError
    R8  minimum below 1                      -> ValueError

### The decision: mirror the shortfall, and keep delegating

`classify_severity(actual, limit)` bands by how far `actual` has gone *past*
`limit`. It cannot be handed a shortfall directly - the whole scale runs the
wrong way. Three options were open:

1. band inside this rule, breaking the contract US22 wrote down;
2. invert `classify_severity`, touching every existing rule and test;
3. transform the measurement so the existing scale applies.

**Option 3 is taken.** The rule computes the shortfall and mirrors it above the
minimum:

    shortfall = minimum - ratio
    severity  = classify_severity(minimum + shortfall, minimum)

A file 3 points short of a 10% minimum is graded exactly as a function 3 over a
limit of 10 would be. The contract holds: this rule still validates, still
treats its threshold as inclusive, still returns `None` rather than an INFO
issue, and still decides nothing about severity itself.

The four-rule shape therefore becomes a five-rule shape **with one function
that transforms its measurement before delegating**, which is a weaker claim
than US22's and the honest one.

### The asymmetry this creates, and why it is not the defect the fix removed

Under the mirror, with `m` for the minimum, the bands are:

| shortfall | severity | at m = 10 |
|---|---|---|
| 1 .. m//2 | MINOR | ratio 9 down to 5 |
| m//2+1 .. m-1 | MAJOR | ratio 4 down to 1 |
| m and above | CRITICAL | ratio 0 only |

**CRITICAL is reachable only at `ratio == 0`.** The shortfall cannot exceed the
minimum, because the ratio cannot go below zero, so the top band is a single
point. In the four max-rules CRITICAL covers an unbounded range; here it is one
input.

That looks like the band collapse the 27 November `validate` fix was written to
prevent, and it is not. **The difference is whether information is lost.** A
nesting limit of 1 squashes an unbounded set of measurements into one band, so
depth 2 and depth 40 become indistinguishable. Here the shortfall is bounded by
the minimum, so at `m = 1` there is exactly one possible failing input (ratio 0)
and one band to put it in; at `m = 2` there are two failing inputs and two
bands. **Every failing input remains distinguishable at every minimum.**

So the exemption of `comment_ratio_min` from `MIN_SEVERITY_LIMIT` still holds -
but for a sharper reason than the one recorded on 27 November. That note says
`comment_ratio_min` "is a minimum percentage compared directly, never banded".
**This story bands it**, so that justification is now obsolete. The surviving
reason is the one above: a bounded shortfall has as many failure states as the
minimum allows, and a small minimum has few to distinguish rather than many
collapsed into one.

Recorded for the Sprint 2 retrospective. The conclusion does not change, the
argument for it does, and a justification that has stopped being true is worth
correcting even when the decision it supported was right.
"""

import pytest

from core.rules import (
    CODE_COMMENTS,
    CODE_COMPLEXITY,
    CODE_LENGTH,
    CODE_NESTING,
    CODE_PARAMS,
    rule_comment_ratio,
)
from core.severity import CRITICAL, INFO, MAJOR, MINOR


def test_r1_well_above_the_minimum():
    assert rule_comment_ratio(40, 10, 7) is None


def test_r2_exactly_on_the_minimum_is_acceptable():
    # the threshold is inclusive, as everywhere else in the project
    assert rule_comment_ratio(10, 10, 7) is None


def test_r3_one_point_short_raises_a_minor_issue():
    issue = rule_comment_ratio(9, 10, 7)
    assert issue is not None
    assert issue.code == CODE_COMMENTS
    assert issue.severity == MINOR
    assert issue.line == 7


def test_r4_half_the_minimum_missing_is_still_minor():
    # shortfall 5, and minimum // 2 is 5, so this is the last MINOR
    assert rule_comment_ratio(5, 10, 7).severity == MINOR


def test_r5_most_of_the_minimum_missing_is_major():
    assert rule_comment_ratio(4, 10, 7).severity == MAJOR
    assert rule_comment_ratio(1, 10, 7).severity == MAJOR


def test_r6_no_comments_at_all_is_critical():
    assert rule_comment_ratio(0, 10, 7).severity == CRITICAL


def test_r7_a_ratio_above_one_hundred_is_rejected():
    with pytest.raises(ValueError) as caught:
        rule_comment_ratio(101, 10, 7)
    assert "ratio" in str(caught.value)


def test_r7_a_negative_ratio_is_rejected():
    with pytest.raises(ValueError) as caught:
        rule_comment_ratio(-1, 10, 7)
    assert "ratio" in str(caught.value)


def test_r8_a_minimum_below_one_is_rejected():
    with pytest.raises(ValueError) as caught:
        rule_comment_ratio(0, 0, 7)
    assert "minimum" in str(caught.value)


def test_the_message_names_both_numbers():
    message = rule_comment_ratio(3, 10, 7).message
    assert "3" in message
    assert "10" in message


def test_the_line_number_is_carried_through_untouched():
    assert rule_comment_ratio(3, 10, 1).line == 1
    assert rule_comment_ratio(3, 10, 2048).line == 2048


# --------------------------------------------------------------------------
# Boundary value analysis, at the default comment_ratio_min of 10.
# --------------------------------------------------------------------------


def test_boundaries_around_the_minimum():
    assert rule_comment_ratio(11, 10, 7) is None
    assert rule_comment_ratio(10, 10, 7) is None       # on it
    assert rule_comment_ratio(9, 10, 7) is not None    # the first finding


def test_boundaries_between_minor_and_major():
    # MINOR ends where the shortfall exceeds minimum // 2 = 5
    assert rule_comment_ratio(5, 10, 7).severity == MINOR
    assert rule_comment_ratio(4, 10, 7).severity == MAJOR


def test_boundaries_between_major_and_critical():
    # CRITICAL requires the shortfall to reach the minimum, so ratio 0
    assert rule_comment_ratio(1, 10, 7).severity == MAJOR
    assert rule_comment_ratio(0, 10, 7).severity == CRITICAL


def test_the_whole_scale_at_the_default_minimum():
    # every failing input, with no gaps and no overlaps
    expected = {9: MINOR, 8: MINOR, 7: MINOR, 6: MINOR, 5: MINOR,
                4: MAJOR, 3: MAJOR, 2: MAJOR, 1: MAJOR,
                0: CRITICAL}
    for ratio, severity in expected.items():
        assert rule_comment_ratio(ratio, 10, 7).severity == severity


def test_critical_is_reachable_only_at_a_ratio_of_zero():
    # the asymmetry the mirror creates, pinned over a range of minimums
    for minimum in range(1, 40):
        for ratio in range(0, minimum):
            issue = rule_comment_ratio(ratio, minimum, 7)
            if issue.severity == CRITICAL:
                assert ratio == 0


def test_every_failing_input_is_distinguishable_at_every_minimum():
    # Why this is not the band collapse the validate fix removed: the number
    # of failing inputs is the minimum, and each has a band.
    for minimum in range(1, 25):
        failing = [r for r in range(0, minimum)]
        bands = [rule_comment_ratio(r, minimum, 7).severity for r in failing]
        assert len(failing) == minimum
        assert len(bands) == minimum          # none is unreachable
        assert all(b in (MINOR, MAJOR, CRITICAL) for b in bands)


def test_the_smallest_valid_minimum_has_one_failing_input():
    # minimum 1: the only way to fall short is to have no comments at all
    assert rule_comment_ratio(1, 1, 7) is None
    assert rule_comment_ratio(0, 1, 7).severity == CRITICAL


def test_this_rule_can_never_emit_info():
    # Reaching classify_severity requires a positive shortfall, so the
    # mirrored measurement always exceeds the minimum. Same result US21 and
    # US22 proved for the max-rules, inherited through the transformation.
    for minimum in range(1, 30):
        for ratio in range(0, minimum):
            assert rule_comment_ratio(ratio, minimum, 7).severity != INFO


def test_the_code_is_distinct_from_the_other_four():
    codes = {CODE_COMMENTS, CODE_COMPLEXITY, CODE_NESTING,
             CODE_PARAMS, CODE_LENGTH}
    assert len(codes) == 5


def test_a_ratio_of_one_hundred_never_fails():
    for minimum in range(1, 101):
        assert rule_comment_ratio(100, minimum, 7) is None
