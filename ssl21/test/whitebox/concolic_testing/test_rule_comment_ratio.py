"""White-box tests for rule_comment_ratio - US23, Saaket (ssl21).

Technique: concolic (dynamic symbolic) execution, inter-procedural by inlining.
Function under test: core.rules.rule_comment_ratio(ratio, minimum, line).

Seeded with `(3, 10, 7)` - a file 3% commented against the project's default
`comment_ratio_min` of 10, which is the kind of file this rule was written to
report.

Writing R for ratio, M for minimum and A for the mirrored measurement `2M - R`:

    It.  Input          Path  Negated              Next
    1    (3, 10, 7)     P5    A < 2M               (0, 10, 7)
    2    (0, 10, 7)     P6    A > M + M//2         (5, 10, 7)
    3    (5, 10, 7)     P4    R < M                (10, 10, 7)
    4    (10, 10, 7)    P3    M >= 1               (10, 0, 7)
    5    (10, 0, 7)     P2    b1, operand 1        (-1, 10, 7)
    6    (-1, 10, 7)    P1    b1, operand 2        (101, 10, 7)
    7    (101, 10, 7)   P1    none                 -

Seven iterations, six feasible paths. **Iterations 6 and 7 reach the same
leaf**, which is the whole point of the last two steps.

### The step where negating one predicate offered two models, and taking one was not enough

Iteration 5 negates b1, `R < 0 or R > 100`. A negated disjunction is satisfied
by making **either** operand true, so the solver is handed a choice the other
six steps never offered:

    R < 0        model R = -1
    R > 100      model R = 101

Both reach P1. Both raise the same `ValueError` naming the same argument. **A
walk that took only the first would report complete path coverage, and the
second operand of b1 would never have been evaluated TRUE.**

That is the motivation for condition coverage and MC/DC, arrived at from the
exploration side rather than from the definition. Path coverage counts leaves;
a compound condition can have several ways to reach one leaf, and the ways are
distinct faults - `R = -1` is a counter that went negative, `R = 101` is a
percentage computed wrongly. The walk is extended to seven steps to take both,
and `branch_coverage/test_rule_comment_ratio.py` records the three-input MC/DC
set that results.

The TRUE/TRUE model does not exist: no integer is both below 0 and above 100,
so the usual fourth combination of a disjunction is unsatisfiable and three
inputs give MC/DC rather than four.

### The step where the solver had to invert the mirror

Iteration 1 negates `A < 2M` and hands the solver

    0 <= R <= 100  and  M >= 1  and  R < M  and  2M - R >= 2M

The last conjunct reduces to `R <= 0`, and with `R >= 0` that pins **`R = 0`**
- a unique model for the ratio, with M free. The solver cannot choose a
"badly commented" file here; the only file that reaches CRITICAL is one with no
comments at all.

That is finding 4 of the symbolic analysis arrived at by negation: CRITICAL is
one input per minimum, not a range. US13's walk derived a boundary the author
had not written down; this one derives a *band size*, which no previous walk in
the project has done.

### The step that depended on the seed, as US21's did

Iterations 1 to 3 explore P4, P5 and P6, and that is only possible because the
seed carried `M = 10`. At `M = 1` both P4 and P5 are infeasible - there is no
integer strictly between 1 and 2, and none satisfying `1 < A <= 1` - so a walk
seeded with `(0, 1, 7)` would reach four paths, terminate, and report complete
coverage of a four-path program.

**Identical to US21's finding, inherited through the mirror**, which was not
obvious in advance: the transformation moves the measurement without moving the
band bounds, so it changes which inputs land where and not how many bands
exist.

### What the walk does not reach

The band sizes beyond the one it derived, the inherited-but-reproved
infeasibility of the callee's three leaves, and the unsatisfiable-minimum
finding - a `comment_ratio_min` above 100 takes an ordinary path and produces
an ordinary MINOR, so no negation distinguishes it from a correct
configuration.

**That last one is a configuration fault invisible to path exploration**, in
the same way US08's lambda default is a data fault invisible to it: the program
does exactly what its branches say, and the branches are not where the problem
is.

The cases appended after the walk are those solved results.
"""

import pytest

from core.rules import rule_comment_ratio
from core.severity import CRITICAL, MAJOR, MINOR
from model.thresholds import Thresholds


def test_iteration_1_the_seed_a_poorly_commented_file():
    # 3% against a 10% minimum: shortfall 7, mirrored to 17, which is above
    # 15 and below 20 - MAJOR
    assert rule_comment_ratio(3, 10, 7).severity == MAJOR


def test_iteration_2_the_negation_pinned_the_ratio_to_zero():
    # A >= 2M reduces to R <= 0, and R >= 0 forces R == 0
    assert rule_comment_ratio(0, 10, 7).severity == CRITICAL


def test_iteration_2_no_other_ratio_reaches_that_leaf():
    for ratio in range(1, 10):
        assert rule_comment_ratio(ratio, 10, 7).severity != CRITICAL


def test_iteration_3_negating_the_minor_bound():
    # A <= M + M//2 admits a shortfall of at most 5, so a ratio of at least 5
    assert rule_comment_ratio(5, 10, 7).severity == MINOR


def test_iteration_4_negating_the_rules_own_comparison():
    assert rule_comment_ratio(10, 10, 7) is None


def test_iteration_5_negating_the_minimum_validation():
    with pytest.raises(ValueError) as caught:
        rule_comment_ratio(10, 0, 7)
    assert "minimum" in str(caught.value)


def test_iteration_6_negating_b1_by_its_first_operand():
    with pytest.raises(ValueError) as caught:
        rule_comment_ratio(-1, 10, 7)
    assert "ratio" in str(caught.value)


def test_iteration_7_negating_b1_by_its_second_operand():
    # the same leaf as iteration 6, reached by the other operand. A walk that
    # stopped at six steps would never evaluate this operand TRUE.
    with pytest.raises(ValueError) as caught:
        rule_comment_ratio(101, 10, 7)
    assert "ratio" in str(caught.value)


def test_the_two_models_of_the_negated_disjunction_are_distinct_faults():
    # -1 is a counter that went negative; 101 is a percentage computed wrongly.
    # Same leaf, same message, different bug upstream.
    for bad in (-1, 101):
        with pytest.raises(ValueError):
            rule_comment_ratio(bad, 10, 7)
    # and the fourth combination has no model at all
    assert not [r for r in range(-200, 300) if r < 0 and r > 100]


def test_the_seed_decides_how_many_paths_exist_to_find():
    def bands(minimum):
        return {rule_comment_ratio(r, minimum, 7).severity
                for r in range(0, minimum)}

    assert bands(1) == {CRITICAL}
    assert bands(2) == {CRITICAL, MINOR}
    assert bands(10) == {CRITICAL, MAJOR, MINOR}


# ---------------------------------------------------------------------------
# Not produced by the walk. Solved results of the symbolic analysis.
# ---------------------------------------------------------------------------


def test_outside_the_walk_the_band_sizes():
    for minimum in (10, 20, 33):
        bands = [rule_comment_ratio(r, minimum, 7).severity
                 for r in range(0, minimum)]
        assert bands.count(MINOR) == minimum // 2
        assert bands.count(MAJOR) == minimum - 1 - minimum // 2
        assert bands.count(CRITICAL) == 1


def test_outside_the_walk_the_whole_scale_at_the_default_minimum():
    expected = {9: MINOR, 8: MINOR, 7: MINOR, 6: MINOR, 5: MINOR,
                4: MAJOR, 3: MAJOR, 2: MAJOR, 1: MAJOR, 0: CRITICAL}
    for ratio, severity in expected.items():
        assert rule_comment_ratio(ratio, 10, 7).severity == severity


def test_outside_the_walk_an_unsatisfiable_minimum_looks_ordinary():
    # a configuration fault that takes a correct path
    assert Thresholds.validate("comment_ratio_min", 150) is True
    assert rule_comment_ratio(100, 150, 7).severity == MINOR
    for ratio in range(0, 101):
        assert rule_comment_ratio(ratio, 150, 7) is not None


def test_outside_the_walk_the_scaling_invariance():
    for factor in (2, 3, 5):
        minimum = 10 * factor
        if minimum > 100:
            continue
        assert rule_comment_ratio(minimum - 7 * factor, minimum, 7).severity == MAJOR
