"""White-box tests for duplicate_block_score - US17, Kasam (khm12).

Technique: concolic (dynamic symbolic) execution.
Function under test: core.complexity.duplicate_block_score(duplicate_lines,
total_lines).

Seeded with `(6, 100)` - six duplicated lines in a hundred, which is exactly
the project's default `duplicate_limit`, so the first concrete run sits on the
boundary `rule_duplication` will band either side of.

Writing D for duplicate_lines and T for total_lines:

    It.  Input       Path  Collected PC                  Negated   Next
    1    (6, 100)    P5    D>=0, T>=0, D<=T, T>0         T>0       (0, 0)
    2    (0, 0)      P4    D>=0, T>=0, D<=T, T==0        D<=T      (1, 0)
    3    (1, 0)      P3    D>=0, T>=0, D>T               T>=0      (0, -1)
    4    (0, -1)     P2    D>=0, T<0                     D>=0      (-1, 100)
    5    (-1, 100)   P1    D<0                           none      -

Five iterations, five paths, **100% path coverage with no backtracking.** The
tree is a chain, so negating the most recently evaluated branch always lands on
a fresh leaf.

### The step that had no choice, for the second time in the project

Iteration 1 negates `T > 0` and hands the solver:

    D >= 0  and  T >= 0  and  D <= T  and  T == 0

**This system has exactly one model, `(0, 0)`.** T is pinned by the equality,
and `D >= 0 and D <= 0` pins D.

US04's iteration 2 was the first step in this project with a unique model, and
recorded that it was the clearest illustration of what a solver actually does -
it reports a model of a constraint system, and when the system pins the model
there is no room for the tool's taste to enter. **This is the second, and it
confirms the pattern rather than the coincidence**: both are the
division-by-zero guard of a floored percentage, and both guards are reachable
by exactly one input.

The seed is irrelevant to this step's output. A walk seeded with `(1, 2)` or
`(4999, 5000)` produces the same `(0, 0)`.

### The step where the prefix must drop a sibling term

Iteration 2 negates `D <= T` while **dropping** `T == 0`, which belonged to the
negated branch's sibling rather than to the prefix. The system is

    D >= 0  and  T >= 0  and  D > T

and the witness is `(1, 0)`, the smallest model.

A solver that carried `T == 0` forward would be handed
`D >= 0 and T == 0 and D > T`, which is **satisfiable** - `(1, 0)` models it
too - and would produce a test reaching the same leaf and passing. So the
mistake is available here and invisible in the outcome, as in US04 and US03,
rather than caught by unsatisfiability as in US13.

The witness happens to satisfy both prefixes, so unlike US03's iteration 2 the
test data cannot distinguish them. **Recorded as a case where the usual
safeguard does not apply**: three walks in this project can make this error
silently, one cannot, and in this one even the data does not reveal which
constraint it came from. The only protection is the derivation being written
down, which is what this docstring is.

### The step where the boundary and the smallest model coincide

Iteration 3 negates `T >= 0` and is handed `D >= 0 and T < 0`, which has
infinitely many models. `(0, -1)` is chosen because `T = -1` is the boundary of
the negated predicate - the largest invalid total - and `D = 0` is the smallest
valid duplicate count.

Same reasoning as US03's iteration 2 and US13's iteration 1: path exploration
says which constraint to satisfy, and only boundary analysis says which model
of it is worth keeping. A walk returning `(40, -900)` would reach the same leaf
and would sit nowhere near the edge.

### What the walk does not reach

Everything inside P5, which is where the measurement lives. P5's path
condition admits every pair with a positive total and an ordered count, and
findings 3 to 6 of the symbolic analysis are all within it - the exact
condition for 100, the band that returns 0, the resolution being the function's
length, the scaling law.

**Five iterations is complete path coverage of a function whose behaviour path
coverage cannot see**, which is the same conclusion US03 and US04 reached and
the reason the random-based suite sampling P5 exists alongside this one.

The cases appended after the walk are taken from those solved results rather
than from any negation.
"""

import pytest

from core.complexity import duplicate_block_score


def test_iteration_1_the_seed_sits_on_the_default_limit():
    # six duplicated lines in a hundred is exactly duplicate_limit
    assert duplicate_block_score(6, 100) == 6


def test_iteration_2_the_forced_model():
    # negating T > 0 under the prefix admits exactly one input
    assert duplicate_block_score(0, 0) == 0


def test_iteration_2_no_seed_produces_any_other_answer_here():
    # the model is pinned by the constraints, not chosen
    assert duplicate_block_score(0, 0) == 0
    for total in (1, 2, 5000):
        assert duplicate_block_score(0, total) == 0      # a different path


def test_iteration_3_the_prefix_must_drop_the_sibling_term():
    # negating D <= T carries D >= 0 and T >= 0 forward and drops T == 0
    with pytest.raises(ValueError) as caught:
        duplicate_block_score(1, 0)
    assert "duplicate_lines" in str(caught.value)


def test_iteration_3_the_wrong_prefix_is_satisfiable_and_indistinguishable():
    # (1, 0) models the incorrect prefix too, so the data does not reveal
    # which constraint it was derived from. A larger model distinguishes the
    # leaf but not the derivation.
    with pytest.raises(ValueError):
        duplicate_block_score(1, 0)        # satisfies both prefixes
    with pytest.raises(ValueError):
        duplicate_block_score(9, 4)        # satisfies only the correct one


def test_iteration_4_the_boundary_model_of_an_invalid_total():
    with pytest.raises(ValueError) as caught:
        duplicate_block_score(0, -1)
    assert "total_lines" in str(caught.value)


def test_iteration_5_the_last_leaf():
    # D < 0 alone; T is unconstrained, so the witness carries a valid total
    with pytest.raises(ValueError) as caught:
        duplicate_block_score(-1, 100)
    assert "duplicate_lines" in str(caught.value)


# ---------------------------------------------------------------------------
# Not produced by the walk. Solved results of the symbolic analysis, all of
# which lie inside P5 and are therefore invisible to path exploration.
# ---------------------------------------------------------------------------


def test_outside_the_walk_one_hundred_requires_every_line():
    assert duplicate_block_score(100, 100) == 100
    assert duplicate_block_score(99, 100) == 99


def test_outside_the_walk_the_band_that_returns_zero():
    # a 500-line function needs five duplicated lines to register 1%
    for duplicates in range(0, 5):
        assert duplicate_block_score(duplicates, 500) == 0
    assert duplicate_block_score(5, 500) == 1


def test_outside_the_walk_the_resolution_of_a_short_function():
    assert {duplicate_block_score(d, 3) for d in range(0, 4)} == {0, 33, 66, 100}


def test_outside_the_walk_the_boundary_around_the_default_limit():
    # the pair rule_duplication will band either side of
    assert duplicate_block_score(6, 100) == 6
    assert duplicate_block_score(7, 100) == 7


def test_outside_the_walk_the_exact_scaling_law():
    for factor in (2, 3, 5, 7):
        assert duplicate_block_score(6 * factor, 100 * factor) == 6
        assert duplicate_block_score(1 * factor, 3 * factor) == 33
