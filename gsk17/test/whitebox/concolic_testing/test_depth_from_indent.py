"""White-box tests for depth_from_indent - US03, Gunjan (gsk17).

Technique: concolic (dynamic symbolic) execution.
Function under test: core.line_metrics.depth_from_indent(indent_spaces,
spaces_per_level).

Seeded with `(8, 4)` - a line two levels deep under the project's own
indentation convention, so the first concrete run is an ordinary measurement
rather than a contrived one.

Writing W for indent_spaces and L for spaces_per_level:

    It.  Input    Path  Collected PC      Negated   Next
    1    (8, 4)   P3    W>=0, L>=1        L>=1      (8, 0)
    2    (8, 0)   P2    W>=0, L<1         W>=0      (-1, 4)
    3    (-1, 4)  P1    W<0               none      -

Three iterations, three paths, **100% path coverage with no backtracking.**
The tree is a chain, so negating the most recently evaluated branch always
lands on a fresh leaf and the stack is never unwound. This is the shortest
complete walk in the project.

### The step where the solver had a free choice, and taste mattered

Iteration 1 negates `L >= 1` and hands the solver:

    W >= 0  and  L < 1

This has **infinitely many models** - every L in {0, -1, -2, ...} paired with
any non-negative W. Contrast US04, where the equivalent step had exactly one
model and the solver's preference could not enter.

The witness chosen is `(8, 0)`, and the choice is not arbitrary. **L = 0 is
the division-by-zero case the guard exists to prevent; every other model of
this constraint is merely invalid.** A walk that returned `(8, -5)` would be
just as correct as a path-coverage exercise, would pass, and would leave the
one input that motivated the guard untested.

That is the concolic analogue of boundary value analysis, and it is worth
naming because the two techniques are usually presented as alternatives. Path
exploration tells you *which* constraint to satisfy; it does not tell you
which model of that constraint is worth keeping. Here the boundary of the
negated predicate is the informative model, and nothing in the method says so.

### The step where the prefix must drop a sibling term

Iteration 2 negates `W >= 0` while **dropping** `L < 1`, because that term
belonged to the negated branch's sibling rather than to the prefix. The
constraint handed to the solver is `W < 0` alone, with L unconstrained.

A solver that carried `L < 1` forward would be handed `W < 0 and L < 1`,
which is satisfiable - `(-1, 0)` models it - and would produce a test that
still reaches P1 and still passes. The error would be invisible in the
outcome. The witness below is `(-1, 4)`, with a *valid* convention, so the
test data distinguishes the correct prefix from the plausible wrong one: it
satisfies `W < 0` and violates `L < 1`.

This is the same trap US04's iteration 3 recorded, and it is recorded again
because the two walks resolve it in opposite directions - there the correct
and incorrect prefixes happened to agree, here they visibly disagree.

### What the walk does not reach

Path coverage is complete after three steps, and the walk says nothing about
the quotient beyond the single point `(8, 4)`. P3's path condition admits
essentially the whole input domain, and findings 3 to 6 of the symbolic
analysis all lie *inside* P3 - the band structure, the flooring-versus-
rounding divergence, the exact scaling law.

**Three iterations is complete path coverage of a function whose behaviour
path coverage cannot see.** That is the honest limit of the technique on a
function that is one division wrapped in two validations, and it is why the
random-based black-box suite exists alongside it: those invariant tests sample
P3 hundreds of times per property, which is the coverage this walk
structurally cannot provide.

The cases appended after the walk are taken from the solved results of the
symbolic analysis rather than from any negation.
"""

import pytest

from core.line_metrics import depth_from_indent


def test_iteration_1_the_seed_an_ordinary_measurement():
    # Seed (8, 4): W >= 0, L >= 1 -> P3, the division leaf.
    # Two levels of indentation under the project's own convention.
    assert depth_from_indent(8, 4) == 2


def test_iteration_2_the_boundary_model_of_a_free_choice():
    # Negating L >= 1 admits infinitely many models. L = 0 is the one that
    # exercises the division-by-zero hazard the guard exists for.
    with pytest.raises(ValueError) as caught:
        depth_from_indent(8, 0)
    assert "spaces_per_level" in str(caught.value)


def test_iteration_2_a_lazier_model_would_also_have_passed():
    # (8, -5) models the same negated constraint, reaches the same leaf with
    # the same message, and never touches L == 0. Pinned so that the two are
    # known to be indistinguishable by outcome and distinguishable only by
    # which of them tests the hazard.
    with pytest.raises(ValueError) as caught:
        depth_from_indent(8, -5)
    assert "spaces_per_level" in str(caught.value)


def test_iteration_3_the_prefix_must_drop_the_sibling_term():
    # Negating W >= 0 leaves W < 0 alone; L is unconstrained. The witness
    # carries a valid convention, so it satisfies the correct prefix and
    # violates the incorrect one.
    with pytest.raises(ValueError) as caught:
        depth_from_indent(-1, 4)
    assert "indent_spaces" in str(caught.value)


def test_iteration_3_the_wrong_prefix_would_also_have_passed():
    # (-1, 0) models the incorrect prefix - W < 0 and L < 1 - and reaches the
    # same leaf with the same message. A walk built on it would look correct.
    with pytest.raises(ValueError) as caught:
        depth_from_indent(-1, 0)
    assert "indent_spaces" in str(caught.value)


# ---------------------------------------------------------------------------
# Not produced by the walk. These are results solved in the symbolic
# analysis, all of which lie inside P3 and are therefore invisible to path
# exploration.
# ---------------------------------------------------------------------------


def test_outside_the_walk_the_band_that_returns_zero():
    # depth 0  <=>  0 <= W < L, which is exactly L widths
    assert [w for w in range(0, 12) if depth_from_indent(w, 4) == 0] == [0, 1, 2, 3]


def test_outside_the_walk_the_boundary_of_each_level():
    # the last width at depth d and the first at depth d + 1
    assert depth_from_indent(7, 4) == 1
    assert depth_from_indent(8, 4) == 2
    assert depth_from_indent(11, 4) == 2
    assert depth_from_indent(12, 4) == 3


def test_outside_the_walk_flooring_never_rounds_up():
    # the halfway residue, where flooring and rounding disagree most
    assert depth_from_indent(6, 4) == 1      # 1.5 levels, not 2
    assert depth_from_indent(2, 4) == 0      # 0.5 levels, not 1
    assert depth_from_indent(10, 4) == 2     # 2.5 levels, not 3


def test_outside_the_walk_the_exact_scaling_law():
    # (W * f) // (L * f) == W // L for every f >= 1
    for factor in (2, 3, 5, 7):
        assert depth_from_indent(6 * factor, 4 * factor) == 1
        assert depth_from_indent(8 * factor, 4 * factor) == 2
