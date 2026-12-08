"""Black-box tests for rule_line_length - US24, Saaket (ssl21).

Technique: random testing against invariants.
Function under test: core.rules.rule_line_length(length, limit, line).

No expected severity is computed by hand - that would reimplement
`classify_severity` in the test. Each test states a property every rule of this
shape must satisfy and samples the space randomly. The seed is fixed so a
failure replays exactly.

The strongest invariant is **agreement with the other four ceiling rules**.
`rule_line_length`, `rule_length`, `rule_params`, `rule_nesting` and
`rule_complexity` are structurally identical after renaming the measurement, so
for any pair of numbers all five must produce the same severity while carrying
five different codes. Sampling that over the whole plane is sharper than
checking this rule alone - a rule tested in isolation is self-consistent
whatever bands it uses, and the divergence only shows in the comparison.

`rule_comment_ratio` is deliberately absent from that set. It compares against
a floor and mirrors its measurement before delegating, so it agrees with these
five **through the mirror** rather than directly, and its own suite is where
that is checked.
"""

import random

import pytest

from core.rules import (
    CODE_LINE_LENGTH,
    rule_complexity,
    rule_length,
    rule_line_length,
    rule_nesting,
    rule_params,
)
from core.severity import CRITICAL, INFO, MAJOR, MINOR, RANK_ORDER

SEED = 20261208
TRIALS = 400

CEILING_RULES = (rule_line_length, rule_length, rule_params,
                 rule_nesting, rule_complexity)


def test_within_the_limit_is_always_none():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(1, 200)
        length = rng.randint(0, limit)            # inclusive of the limit
        assert rule_line_length(length, limit, rng.randint(1, 5000)) is None


def test_over_the_limit_always_produces_an_issue():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(1, 200)
        length = limit + rng.randint(1, 600)
        assert rule_line_length(length, limit, 7) is not None


def test_the_severity_is_always_one_of_the_three_reachable_bands():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(1, 200)
        length = limit + rng.randint(1, 600)
        severity = rule_line_length(length, limit, 7).severity
        assert severity in (MINOR, MAJOR, CRITICAL)
        assert severity != INFO
        assert severity in RANK_ORDER


def test_all_five_ceiling_rules_always_agree_on_severity():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(1, 200)
        measurement = limit + rng.randint(1, 600)
        severities = {rule(measurement, limit, 7).severity
                      for rule in CEILING_RULES}
        assert len(severities) == 1


def test_all_five_ceiling_rules_always_carry_distinct_codes():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(1, 200)
        measurement = limit + rng.randint(1, 600)
        codes = {rule(measurement, limit, 7).code for rule in CEILING_RULES}
        assert len(codes) == 5


def test_the_issue_always_carries_its_own_code():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(1, 200)
        assert rule_line_length(limit + 1, limit, 7).code == CODE_LINE_LENGTH


def test_the_issue_always_carries_the_line_it_was_given():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(1, 200)
        line = rng.randint(1, 100000)
        assert rule_line_length(limit + 1, limit, line).line == line


def test_the_message_always_contains_both_numbers():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(1, 200)
        length = limit + rng.randint(1, 600)
        message = rule_line_length(length, limit, 7).message
        assert str(length) in message
        assert str(limit) in message


def test_no_message_contains_the_storage_delimiter():
    # US33's format has no escaping and the guarantee comes from the
    # producers. This rule is the sixth producer.
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(1, 200)
        length = limit + rng.randint(1, 600)
        assert "|" not in rule_line_length(length, limit, 7).message


def test_the_severity_never_improves_as_the_line_grows():
    rank = {CRITICAL: 0, MAJOR: 1, MINOR: 2}
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(1, 80)
        previous = 99
        for length in range(limit + 1, limit * 3 + 2):
            current = rank[rule_line_length(length, limit, 7).severity]
            assert current <= previous
            previous = current


def test_raising_the_limit_never_worsens_the_outcome():
    rank = {CRITICAL: 0, MAJOR: 1, MINOR: 2, None: 3}
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        length = rng.randint(2, 300)
        previous = -1
        for limit in range(1, length + 2):
            issue = rule_line_length(length, limit, 7)
            current = rank[issue.severity if issue else None]
            assert current >= previous
            previous = current


def test_scaling_both_numbers_preserves_the_severity():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        limit = rng.randint(1, 60)
        length = limit + rng.randint(1, 200)
        expected = rule_line_length(length, limit, 7).severity
        for factor in (2, 3, 4, 5, 6, 7):
            assert rule_line_length(length * factor,
                                    limit * factor, 7).severity == expected


def test_negative_lengths_are_always_rejected():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        with pytest.raises(ValueError):
            rule_line_length(-rng.randint(1, 500), rng.randint(1, 200), 7)


def test_limits_below_one_are_always_rejected():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        with pytest.raises(ValueError):
            rule_line_length(rng.randint(0, 500), -rng.randint(0, 60), 7)
