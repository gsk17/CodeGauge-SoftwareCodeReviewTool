"""White-box tests for rule_line_length - US24, Saaket (ssl21).

Technique: concolic (dynamic symbolic) execution, inter-procedural by inlining.
Function under test: core.rules.rule_line_length(length, limit, line).

Seeded with `(137, 100)` - a 137-character line against the project's default
`line_length_limit`, which is an ordinary over-long line in real source rather
than a contrived one.

Writing V for length and L for limit:

    It.  Input            Path  Negated            Next
    1    (137, 100, 7)    P4    V <= L + L//2      (180, 100, 7)
    2    (180, 100, 7)    P5    V < 2L             (200, 100, 7)
    3    (200, 100, 7)    P6    V > L              (100, 100, 7)
    4    (100, 100, 7)    P3    L >= 1             (100, 0, 7)
    5    (100, 0, 7)      P2    V >= 0             (-1, 100, 7)
    6    (-1, 100, 7)     P1    none               -

Six iterations, six feasible paths, **100% coverage of the feasible paths with
no backtracking.**

### The walk is the same walk, and that is the finding

US21's walk had this shape exactly: six steps down a chain, the same three
leaves proved unreachable by exhausting the negations, the same seed-dependence
on the limit. Re-running it on a differently named measurement produced nothing
new.

**That is a result, not a waste.** The point of writing the shape down as a
contract at US22 was that later rules would cost less, and the cheapest
possible outcome of a concolic walk is "identical to the one before". The hours
agree: the rule cluster predicted 4.5 hours for this story from US19, US21 and
US23's figures, and the forecast is on the sprint backlog to be checked at the
retrospective.

The contrast is US23, where the same technique on the same shape found an
inverted band structure and an unsatisfiable configuration, because the mirror
changed what the path conditions said. **The shape is reusable; what reuse
buys depends on whether the measurement reaches the callee untouched.**

### The three leaves proved unreachable again

Every branch in the inlined program is negated exactly once across the six
iterations, and no negation produces an input reaching c1, c2 or c3. The
systems are unsatisfiable, so no model exists.

Concolic testing cannot normally prove a negative. It can here for the same
reason it could at US21 - the tree is finite and loop-free - and the proof is
worth repeating rather than citing, because it is cheap and because a reader
checking US24 should not have to open US21 to find out whether its three dead
leaves are also dead here.

### The seed-dependence, for the third time

Iterations 1 to 3 explore P4, P5 and P6 only because the seed carried
`L = 100`. A walk seeded with `(2, 1, 7)` would find P4 and P5 infeasible, reach
four paths, terminate, and report complete coverage of a four-path program.

US21 found this, US23 inherited it through the mirror, and it recurs here
unchanged. **Three stories with the same seed-dependence is no longer a finding
about a story - it is a property of `classify_severity`**, and it belongs in
that function's write-up rather than being rediscovered by each caller. Noted
here as the last of the three; US25 would be the fourth if it had stayed in
scope.

### What the walk does not reach

That `length` is a maximum rather than a count, which is invisible to the
function and to every technique applied to it in isolation - the measurement's
meaning lives in `scan_file`, which computes it, and in the report, which
displays it.

The cases appended after the walk are the solved band boundaries.
"""

import pytest

from core.rules import rule_length, rule_line_length
from core.severity import CRITICAL, INFO, MAJOR, MINOR


def test_iteration_1_the_seed_an_ordinary_over_long_line():
    assert rule_line_length(137, 100, 7).severity == MINOR


def test_iteration_2_negating_the_minor_bound():
    assert rule_line_length(180, 100, 7).severity == MAJOR


def test_iteration_3_negating_the_critical_bound():
    assert rule_line_length(200, 100, 7).severity == CRITICAL


def test_iteration_4_negating_the_rules_own_comparison():
    assert rule_line_length(100, 100, 7) is None


def test_iteration_5_negating_the_limit_validation():
    with pytest.raises(ValueError) as caught:
        rule_line_length(100, 0, 7)
    assert "limit" in str(caught.value)


def test_iteration_6_the_last_leaf():
    with pytest.raises(ValueError) as caught:
        rule_line_length(-1, 100, 7)
    assert "length" in str(caught.value)


def test_the_walk_is_identical_to_us21s():
    # the same six steps on a differently named measurement
    for value, limit in ((137, 100), (180, 100), (200, 100), (100, 100)):
        mine = rule_line_length(value, limit, 7)
        theirs = rule_length(value, limit, 7)
        if mine is None:
            assert theirs is None
        else:
            assert mine.severity == theirs.severity
            assert mine.code != theirs.code


def test_the_three_infeasible_leaves_never_appear():
    for limit in range(1, 30):
        for length in range(0, 130):
            issue = rule_line_length(length, limit, 7)
            if issue is not None:
                assert issue.severity in (MINOR, MAJOR, CRITICAL)
                assert issue.severity != INFO


def test_the_seed_decides_how_many_paths_exist_to_find():
    def bands(limit):
        return {rule_line_length(v, limit, 7).severity
                for v in range(limit + 1, 4 * limit + 8)}

    assert bands(1) == {CRITICAL}
    assert bands(2) == {CRITICAL, MINOR}
    assert bands(100) == {CRITICAL, MAJOR, MINOR}


def test_the_seed_dependence_belongs_to_classify_severity_not_to_this_rule():
    # the same table through three different callers
    from core.rules import rule_comment_ratio
    assert {rule_line_length(v, 2, 7).severity for v in range(3, 12)} == \
        {rule_length(v, 2, 7).severity for v in range(3, 12)}
    assert {rule_comment_ratio(r, 2, 7).severity for r in range(0, 2)} == \
        {MINOR, CRITICAL}


# ---------------------------------------------------------------------------
# Not produced by the walk: the solved band boundaries at the default limit.
# ---------------------------------------------------------------------------


def test_outside_the_walk_the_band_edges_at_the_default_limit():
    assert rule_line_length(101, 100, 7).severity == MINOR      # first MINOR
    assert rule_line_length(150, 100, 7).severity == MINOR      # last MINOR
    assert rule_line_length(151, 100, 7).severity == MAJOR      # first MAJOR
    assert rule_line_length(199, 100, 7).severity == MAJOR      # last MAJOR
    assert rule_line_length(200, 100, 7).severity == CRITICAL   # first CRITICAL


def test_outside_the_walk_the_scaling_invariance():
    for factor in (2, 3, 5, 7):
        assert rule_line_length(137 * factor, 100 * factor, 7).severity == MINOR
        assert rule_line_length(180 * factor, 100 * factor, 7).severity == MAJOR


def test_outside_the_walk_a_blank_line_is_never_reported():
    for limit in range(1, 30):
        assert rule_line_length(0, limit, 7) is None
