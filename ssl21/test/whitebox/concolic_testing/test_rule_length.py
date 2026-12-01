"""White-box tests for rule_length - US21, Saaket (ssl21).

Technique: concolic (dynamic symbolic) execution, inter-procedural by inlining.
Function under test: core.rules.rule_length(loc, limit, line).

Seeded with `(80, 50, 7)` - an 80-line function against the project's default
`function_loc_limit` of 50, which is the measurement this rule was written to
report, so the first concrete run is a real finding rather than a contrived
one.

Writing V for loc and L for limit:

    It.  Input          Path  Collected PC                        Negated        Next
    1    (80, 50, 7)    P5    V>=0, L>=1, V>L, V>L+L//2, V<2L     V<2L           (100, 50, 7)
    2    (100, 50, 7)   P6    ..., V>=2L                          V>L+L//2       (75, 50, 7)
    3    (75, 50, 7)    P4    V>=0, L>=1, V>L, V<=L+L//2          V>L            (50, 50, 7)
    4    (50, 50, 7)    P3    V>=0, L>=1, V<=L                    L>=1           (50, 0, 7)
    5    (50, 0, 7)     P2    V>=0, L<1                           V>=0           (-1, 50, 7)
    6    (-1, 50, 7)    P1    V<0                                 none           -

Six iterations, six paths, **100% coverage of the feasible paths with no
backtracking.** The inlined tree is a chain, so each negation lands on a fresh
leaf.

### The walk proves the three infeasible leaves are unreachable

Inlining `classify_severity` produces nine leaves; three of them - the
callee's two validations and its INFO branch - are dead through this caller.

**The walk demonstrates this rather than assuming it.** Every branch in the
inlined program is negated exactly once over the six iterations, and no
negation produces an input that reaches those three leaves. There is no step at
which the solver was handed a constraint system reaching them and chose not to
solve it; the systems are unsatisfiable, so no model exists.

That is a stronger statement than the branch-coverage file can make. There the
argument is "no test covers these, and here is why"; here it is "the
exploration is exhaustive and they did not appear." Concolic testing cannot
normally prove a negative, and it can here only because the tree is finite and
loop-free.

### The step where the solver had to divide

Iteration 2 negates `V > L + L // 2` while carrying `V >= 0, L >= 1, V > L`
forward and **dropping** `V < 2L`, which belonged to the negated branch's
sibling. The system is

    V >= 0  and  L >= 1  and  V > L  and  V <= L + L // 2

With L fixed at the seed's 50 the bound is 75, and the model chosen is
`(75, 50, 7)` - the largest V satisfying it, which is the boundary of the
MINOR band. Any V in {51, ..., 75} models the system equally well.

The boundary is chosen for the same reason as in US03's and US13's walks: path
exploration says which constraint to satisfy, and only boundary value analysis
says which model of it is worth keeping. `(60, 50, 7)` would reach the same
leaf and would not sit on the edge where the severity changes.

### The step that depended on an input value, not on the code

Iterations 1 to 3 explore P4, P5 and P6. **That exploration is only possible
because the seed carried L = 50.**

A walk seeded with `(3, 1, 7)` would have L = 1 throughout the first
iterations, and at L = 1 both P4 and P5 are infeasible - there is no integer
strictly between 1 and 2, and none satisfying `1 < V <= 1`. The walk would
reach four paths and terminate, reporting complete coverage of a four-path
program. A walk seeded with L = 2 would reach five.

So the *number of paths this technique can discover is a function of the seed*,
and a seed that looks harmless produces a smaller program to explore. Nothing
in the method warns about this, and no coverage figure computed from such a
walk would look deficient.

**This is the most consequential thing either white-box technique found in this
story**, and it is the same fact the defect fix merged on 30 November reports:
`reachable_severities(1)` returns `(CRITICAL,)` and
`reachable_severities(2)` omits MAJOR. The symbolic analysis derives it from
the bounds; this walk shows what it costs a tester who does not know it.

### What the walk does not reach

Path coverage is complete, and the walk visits one input per severity band. The
bands themselves are intervals - MINOR holds 25 values at L = 50 - and the
walk says nothing about the interiors, nor about the scaling invariance, nor
about agreement with the other three rules.

The cases appended after the walk are taken from the solved results of the
symbolic analysis rather than from any negation.
"""

import pytest

from core.rules import rule_complexity, rule_length, rule_nesting, rule_params
from core.severity import CRITICAL, INFO, MAJOR, MINOR


def test_iteration_1_the_seed_a_real_finding():
    # Seed (80, 50, 7): an 80-line function against the default limit of 50.
    # 80 > 75 and 80 < 100, so P5 - MAJOR.
    issue = rule_length(80, 50, 7)
    assert issue.severity == MAJOR
    assert issue.line == 7


def test_iteration_2_negating_the_critical_bound():
    # V >= 2L, the smallest model with L = 50
    assert rule_length(100, 50, 7).severity == CRITICAL


def test_iteration_3_the_boundary_model_of_the_minor_band():
    # Negating V > L + L//2 under V > L admits {51..75}; 75 is the boundary
    assert rule_length(75, 50, 7).severity == MINOR
    assert rule_length(76, 50, 7).severity == MAJOR


def test_iteration_3_a_lazier_model_would_also_have_passed():
    # (60, 50, 7) models the same system, reaches the same leaf, and sits
    # nowhere near the edge where the severity changes
    assert rule_length(60, 50, 7).severity == MINOR


def test_iteration_4_negating_the_rules_own_comparison():
    # V <= L, so the callee is never entered
    assert rule_length(50, 50, 7) is None


def test_iteration_5_negating_the_limit_validation():
    with pytest.raises(ValueError) as caught:
        rule_length(50, 0, 7)
    assert "limit" in str(caught.value)


def test_iteration_6_the_last_leaf():
    # V < 0 alone; L is unconstrained, so the witness carries a valid limit
    with pytest.raises(ValueError) as caught:
        rule_length(-1, 50, 7)
    assert "loc" in str(caught.value)


def test_the_walk_never_reaches_the_three_infeasible_leaves():
    # Exhaustive over the range: no input produces an INFO issue, and no call
    # from this rule can violate the callee's preconditions.
    for limit in range(1, 30):
        for loc in range(0, 130):
            issue = rule_length(loc, limit, 7)
            if issue is not None:
                assert issue.severity in (MINOR, MAJOR, CRITICAL)
                assert issue.severity != INFO


def test_the_seed_decides_how_many_paths_exist_to_find():
    # A walk seeded with L = 1 explores a four-path program; L = 2, five;
    # L >= 3, six. The code is identical in all three cases.
    def bands(limit):
        return {rule_length(v, limit, 7).severity
                for v in range(limit + 1, 4 * limit + 8)}

    assert bands(1) == {CRITICAL}
    assert bands(2) == {CRITICAL, MINOR}
    assert bands(3) == {CRITICAL, MAJOR, MINOR}
    assert bands(50) == {CRITICAL, MAJOR, MINOR}


# ---------------------------------------------------------------------------
# Not produced by the walk. Solved results of the symbolic analysis, all of
# which lie inside leaves rather than between them.
# ---------------------------------------------------------------------------


def test_outside_the_walk_the_interiors_of_the_bands():
    # the walk visited one input per band; these are the edges of each
    assert rule_length(51, 50, 7).severity == MINOR      # first MINOR
    assert rule_length(75, 50, 7).severity == MINOR      # last MINOR
    assert rule_length(76, 50, 7).severity == MAJOR      # first MAJOR
    assert rule_length(99, 50, 7).severity == MAJOR      # last MAJOR
    assert rule_length(100, 50, 7).severity == CRITICAL  # first CRITICAL


def test_outside_the_walk_the_scaling_invariance():
    for factor in (2, 3, 5, 7):
        assert rule_length(80 * factor, 50 * factor, 7).severity == MAJOR
        assert rule_length(51 * factor, 50 * factor, 7).severity == MINOR


def test_outside_the_walk_all_four_rules_agree():
    # the property no single-rule walk can observe
    for limit in range(1, 12):
        for measurement in range(limit + 1, limit * 3 + 4):
            severities = {
                rule_length(measurement, limit, 7).severity,
                rule_params(measurement, limit, 7).severity,
                rule_nesting(measurement, limit, 7).severity,
                rule_complexity(measurement, limit, 7).severity,
            }
            assert len(severities) == 1
