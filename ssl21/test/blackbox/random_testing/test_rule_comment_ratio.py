"""Black-box tests for rule_comment_ratio - US23, Saaket (ssl21).

Technique: random testing against invariants.
Function under test: core.rules.rule_comment_ratio(ratio, minimum, line).

No expected severity is computed by hand - that would reimplement
`classify_severity` and the mirror in the test. Each test states a property
every rule of this shape must satisfy, and samples the space randomly. The seed
is fixed so a failure replays exactly.

The strongest invariant available is **agreement with the max-rules through the
mirror**:

    rule_comment_ratio(m - k, m, line).severity
        == rule_params(m + k, m, line).severity          for 1 <= k <= m

If the transformation is what the implementation claims, then a shortfall of k
below a minimum of m must grade exactly as an overshoot of k above a limit of m.
Sampling that over the whole plane is a far sharper test than checking this rule
alone, because a rule tested in isolation is self-consistent whatever bands it
uses - the divergence only shows up in the comparison.

The second invariant is **monotonicity in the right direction**. All four
existing rules get worse as their measurement rises; this one gets worse as its
measurement *falls*. An implementation that forgot to invert would pass almost
every other test in this file and fail that one immediately.
"""

import random

import pytest

from core.rules import (
    CODE_COMMENTS,
    rule_comment_ratio,
    rule_complexity,
    rule_length,
    rule_nesting,
    rule_params,
)
from core.severity import CRITICAL, INFO, MAJOR, MINOR, RANK_ORDER

SEED = 20261202
TRIALS = 400


def test_at_or_above_the_minimum_is_always_none():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        minimum = rng.randint(1, 100)
        ratio = rng.randint(minimum, 100)          # inclusive of the minimum
        assert rule_comment_ratio(ratio, minimum, rng.randint(1, 5000)) is None


def test_below_the_minimum_always_produces_an_issue():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        minimum = rng.randint(1, 100)
        ratio = rng.randint(0, minimum - 1)
        assert rule_comment_ratio(ratio, minimum, 7) is not None


def test_the_severity_is_always_one_of_the_three_reachable_bands():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        minimum = rng.randint(1, 100)
        ratio = rng.randint(0, minimum - 1)
        severity = rule_comment_ratio(ratio, minimum, 7).severity
        assert severity in (MINOR, MAJOR, CRITICAL)
        assert severity != INFO
        assert severity in RANK_ORDER


def test_the_mirror_grades_a_shortfall_as_the_max_rules_grade_an_overshoot():
    # The sharpest property in this file, and the one that checks the
    # transformation rather than the bands.
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        minimum = rng.randint(1, 60)
        shortfall = rng.randint(1, minimum)
        mine = rule_comment_ratio(minimum - shortfall, minimum, 7).severity
        theirs = rule_params(minimum + shortfall, minimum, 7).severity
        assert mine == theirs


def test_the_mirror_agrees_with_all_four_max_rules():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        minimum = rng.randint(1, 60)
        shortfall = rng.randint(1, minimum)
        mine = rule_comment_ratio(minimum - shortfall, minimum, 7).severity
        for rule in (rule_params, rule_nesting, rule_complexity, rule_length):
            assert rule(minimum + shortfall, minimum, 7).severity == mine


def test_the_severity_never_improves_as_the_comments_thin_out():
    # the inverted monotonicity - the property an implementation that forgot
    # to invert would fail and almost nothing else would catch
    rank = {CRITICAL: 0, MAJOR: 1, MINOR: 2}
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        minimum = rng.randint(2, 60)
        previous = 99
        for ratio in range(minimum - 1, -1, -1):      # thinning out
            current = rank[rule_comment_ratio(ratio, minimum, 7).severity]
            assert current <= previous
            previous = current


def test_raising_the_minimum_never_improves_the_outcome():
    # with the ratio fixed, a stricter minimum must give a harsher result
    rank = {CRITICAL: 0, MAJOR: 1, MINOR: 2, None: 3}
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        ratio = rng.randint(0, 60)
        previous = 99
        for minimum in range(1, ratio + 40):
            issue = rule_comment_ratio(ratio, minimum, 7)
            current = rank[issue.severity if issue else None]
            assert current <= previous
            previous = current


def test_the_issue_always_carries_the_line_it_was_given():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        minimum = rng.randint(1, 100)
        line = rng.randint(1, 100000)
        assert rule_comment_ratio(0, minimum, line).line == line


def test_the_issue_always_carries_its_own_code():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        minimum = rng.randint(1, 100)
        ratio = rng.randint(0, minimum - 1)
        assert rule_comment_ratio(ratio, minimum, 7).code == CODE_COMMENTS


def test_the_message_always_contains_both_numbers():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        minimum = rng.randint(1, 100)
        ratio = rng.randint(0, minimum - 1)
        message = rule_comment_ratio(ratio, minimum, 7).message
        assert str(ratio) in message
        assert str(minimum) in message


def test_no_message_contains_the_storage_delimiter():
    # US33's format has no escaping, and the guarantee comes from the
    # producers. This rule is the fifth producer.
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        minimum = rng.randint(1, 100)
        ratio = rng.randint(0, minimum - 1)
        assert "|" not in rule_comment_ratio(ratio, minimum, 7).message


def test_critical_is_always_exactly_the_zero_ratio():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        minimum = rng.randint(1, 80)
        assert rule_comment_ratio(0, minimum, 7).severity == CRITICAL
        for ratio in range(1, minimum):
            assert rule_comment_ratio(ratio, minimum, 7).severity != CRITICAL


def test_scaling_the_shortfall_and_the_minimum_preserves_the_severity():
    # the same scaling property the max-rules have, inherited through the
    # mirror. Holds despite `minimum // 2` truncating.
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        minimum = rng.randint(1, 20)
        shortfall = rng.randint(1, minimum)
        expected = rule_comment_ratio(minimum - shortfall, minimum, 7).severity
        for factor in (2, 3, 4, 5):
            scaled_min = minimum * factor
            if scaled_min > 100:
                continue
            scaled = rule_comment_ratio(scaled_min - shortfall * factor,
                                        scaled_min, 7)
            assert scaled.severity == expected


def test_ratios_outside_zero_to_one_hundred_are_always_rejected():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        with pytest.raises(ValueError):
            rule_comment_ratio(-rng.randint(1, 400), rng.randint(1, 100), 7)
        with pytest.raises(ValueError):
            rule_comment_ratio(100 + rng.randint(1, 400), rng.randint(1, 100), 7)


def test_minimums_below_one_are_always_rejected():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        with pytest.raises(ValueError):
            rule_comment_ratio(rng.randint(0, 100), -rng.randint(0, 50), 7)
