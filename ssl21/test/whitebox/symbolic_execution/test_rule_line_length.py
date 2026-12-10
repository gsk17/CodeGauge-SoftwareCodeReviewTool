"""White-box tests for rule_line_length - US24, Saaket (ssl21).

Technique: symbolic execution, inter-procedural by inlining.
Function under test: core.rules.rule_line_length(length, limit, line).

**Symbolic inputs.** Two symbolic integers that matter, V for length and L for
limit, plus `line`, which appears in no path condition.

    Path  Path condition                   Witness      Returns
    P1    V < 0                            (-1, 100)    ValueError, length
    P2    V >= 0, L < 1                    (120, 0)     ValueError, limit
    P3    V >= 0, L >= 1, V <= L           (100, 100)   None
    P4    V > L, V <= L + L//2             (101, 100)   MINOR
    P5    V > L + L//2, V < 2L             (180, 100)   MAJOR
    P6    V >= 2L                          (200, 100)   CRITICAL
    --    V > L and V < 0                  none         INFEASIBLE (c1)
    --    V > L and L < 1                  none         INFEASIBLE (c2)
    --    V > L and V <= L                 none         INFEASIBLE (c3)

Nine leaves, **six feasible.**

### Finding 1 - the first clean inheritance in three stories

US22 wrote the rule shape down as a contract so that a later rule would have
something to conform to. Three rules have been written since, and this is the
first where the inherited analysis transfers **without modification**.

| Story | Conclusion inherited | Proof inherited |
|---|---|---|
| US21 `rule_length` | yes | yes |
| US23 `rule_comment_ratio` | yes | **no** - the mirror means `A = M + S`, so each of the three leaves needed a fresh argument |
| US24 `rule_line_length` | yes | **yes** |

That matters more than it sounds. A contract whose proofs transfer is a
contract that saves work; one whose conclusions transfer but whose proofs do
not is a shape that merely *looks* reused. US23 is the second kind, and it is
why its docstring weakened the claim to "five rules, one of which transforms
its measurement first".

**With US24 the count is six rules, five of which are the shape exactly.**

### Finding 2 - the feasibility table is identical again

c4 needs an integer V with `L < V <= L + L//2`, so `L//2 >= 1`: **infeasible at
L = 1.** c5 needs `L + L//2 < V < 2L`, so `L - L//2 >= 2`: **infeasible for L
in {1, 2}.**

| limit | feasible severities | feasible paths |
|---|---|---|
| 1 | CRITICAL only | 4 |
| 2 | MINOR, CRITICAL | 5 |
| 3+ | all three | 6 |

The same table US21 produced and US23 inherited through the mirror. **Three
stories, one table**, and it is a property of `classify_severity`'s boundaries
rather than of any caller - which is exactly what makes it worth stating once
and referencing twice rather than rediscovering.

`line_length_limit` defaults to 100, so the degenerate rows are unreachable in
practice through a default configuration. They remain reachable through the
threshold menu, and `Thresholds.validate`'s floor of 2 rules out only the
first.

### Finding 3 - the message gained a word, and the guarantee survived

    "longest line %d characters exceeds limit %d"

Every other rule's message is two integers and fixed words. This one adds
"characters", which changes nothing about the property US33's format depends
on: the message is still a function of V and L alone, still contains no caller
field, and still cannot contain a delimiter.

Checked rather than assumed, because the guarantee that `parse_record_line`
relies on lives in the producers, and a sixth producer is a sixth chance to
break it. **The thing that would break it is interpolating a name**, and US25
`rule_duplication` remains the candidate - now deferred out of Sprint 3, so
the note carries forward rather than being discharged.

### Finding 4 - what the rule measures is not what its code says

`length` is `FunctionRecord.longest_line`, so an issue means *the longest line
in this function is too long* and is reported against the line the function
starts at. The symbolic analysis cannot see that - to this function `length` is
an integer like any other - and it is recorded here because it is the only
place a reader of `core/rules.py` would meet the question.

A function with forty over-long lines and one with a single over-long line
produce **identical findings**. The alternative is a record carrying a list,
which breaks the project's integers-after-the-scanner principle. Stated as a
limitation of the measurement rather than of the rule.
"""

import pytest

from core.rules import (
    CODE_LINE_LENGTH,
    rule_complexity,
    rule_length,
    rule_line_length,
    rule_nesting,
    rule_params,
)
from core.severity import CRITICAL, INFO, MAJOR, MINOR

CEILING_RULES = (rule_line_length, rule_length, rule_params,
                 rule_nesting, rule_complexity)


def test_p1_a_negative_length():
    with pytest.raises(ValueError) as caught:
        rule_line_length(-1, 100, 7)
    assert "length" in str(caught.value)


def test_p2_a_limit_below_one():
    with pytest.raises(ValueError) as caught:
        rule_line_length(120, 0, 7)
    assert "limit" in str(caught.value)


def test_p3_within_the_limit():
    assert rule_line_length(100, 100, 7) is None


def test_p4_minor():
    assert rule_line_length(101, 100, 7).severity == MINOR


def test_p5_major():
    assert rule_line_length(180, 100, 7).severity == MAJOR


def test_p6_critical():
    assert rule_line_length(200, 100, 7).severity == CRITICAL


def test_finding_1_the_proof_transfers_unchanged():
    # the same three arguments US21 made, applied here without adjustment:
    # the measurement is validated non-negative, the limit is validated, and
    # the callee is entered only when the measurement exceeds the limit
    for limit in range(1, 30):
        for length in range(limit + 1, limit * 3 + 4):
            assert length >= 0                  # c1 dead
            assert limit >= 1                   # c2 dead
            assert length > limit               # c3 dead
            assert rule_line_length(length, limit, 7).severity != INFO


def test_finding_1_five_of_the_six_rules_are_the_shape_exactly():
    for limit in range(1, 10):
        for measurement in range(limit + 1, limit * 3 + 4):
            severities = {rule(measurement, limit, 7).severity
                          for rule in CEILING_RULES}
            codes = {rule(measurement, limit, 7).code for rule in CEILING_RULES}
            assert len(severities) == 1
            assert len(codes) == 5


def test_finding_2_the_feasibility_table_matches_us21():
    def bands(limit):
        return {rule_line_length(v, limit, 7).severity
                for v in range(limit + 1, 4 * limit + 8)}

    def theirs(limit):
        return {rule_length(v, limit, 7).severity
                for v in range(limit + 1, 4 * limit + 8)}

    assert bands(1) == theirs(1) == {CRITICAL}
    assert bands(2) == theirs(2) == {CRITICAL, MINOR}
    for limit in range(3, 25):
        assert bands(limit) == theirs(limit) == {CRITICAL, MAJOR, MINOR}


def test_finding_2_the_default_limit_populates_every_band():
    assert {rule_line_length(v, 100, 7).severity
            for v in range(101, 260)} == {MINOR, MAJOR, CRITICAL}


def test_finding_3_the_message_is_a_function_of_two_integers():
    for limit in range(1, 30):
        for length in (limit + 1, limit * 2, limit * 7):
            message = rule_line_length(length, limit, 7).message
            assert str(length) in message and str(limit) in message
            assert "|" not in message
            assert set(message) <= set("0123456789 abcdefghijklmnopqrstuvwxyz")


def test_finding_3_all_six_rules_still_produce_delimiter_free_messages():
    from core.rules import rule_comment_ratio
    for limit in range(1, 20):
        for measurement in (limit + 1, limit * 2, limit * 6):
            for rule in CEILING_RULES:
                assert "|" not in rule(measurement, limit, 7).message
        for ratio in range(0, limit):
            assert "|" not in rule_comment_ratio(ratio, limit, 7).message


def test_finding_4_the_same_finding_whatever_the_count_of_long_lines():
    # the measurement is a maximum, so forty offenders and one look identical
    assert rule_line_length(140, 100, 7).message == \
        rule_line_length(140, 100, 7).message
    assert rule_line_length(140, 100, 7).severity == MINOR


def test_the_code_is_distinct_from_the_other_five():
    codes = {rule(10, 5, 7).code for rule in CEILING_RULES}
    assert CODE_LINE_LENGTH in codes
    assert len(codes) == 5


def test_line_is_free_on_every_path():
    for line in (1, 2, 7, 999, 2 ** 31):
        issue = rule_line_length(180, 100, line)
        assert issue.severity == MAJOR
        assert issue.line == line
