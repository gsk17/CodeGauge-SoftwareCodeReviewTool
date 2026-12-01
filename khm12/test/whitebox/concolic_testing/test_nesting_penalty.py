"""White-box tests for nesting_penalty - US13, Kasam (khm12).

Technique: concolic (dynamic symbolic) execution.
Function under test: core.complexity.nesting_penalty(depth, limit).

Seeded with `(6, 3)` - three levels past the project's default nesting limit,
which is the kind of function the rule actually fires on, so the first
concrete run is a real measurement rather than a contrived one.

Writing D for depth, L for limit and C for the charge `(D - L) * 5`:

    It.  Input     Path  Collected PC                      Negated   Next
    1    (6, 3)    P5    D>=0, L>=1, D>L, C<=25            C<=25     (9, 3)
    2    (9, 3)    P4    D>=0, L>=1, D>L, C>25             D>L       (3, 3)
    3    (3, 3)    P3    D>=0, L>=1, D<=L                  L>=1      (3, 0)
    4    (3, 0)    P2    D>=0, L<1                         D>=0      (-1, 3)
    5    (-1, 3)   P1    D<0                               none      -

Five iterations, five paths, **100% path coverage with no backtracking.** The
tree is a chain, so negating the most recently evaluated branch always lands
on a fresh leaf and the stack is never unwound.

### The step where an incorrect prefix fails loudly

Iteration 2 negates `D > L`. The prefix is what the *path* asserted before
that branch - `D >= 0` and `L >= 1` - and the term `C > 25` must be
**dropped**, because it belonged to the negated branch's sibling rather than
to the prefix.

This is the trap US04's and US03's walks both recorded, and here it resolves
differently. A solver that carried the cap term forward would be handed

    D >= 0  and  L >= 1  and  D <= L  and  (D - L) * 5 > 25

which is **unsatisfiable**: D <= L gives D - L <= 0, so C <= 0, which cannot
exceed 25. The incorrect prefix has no model at all.

That is a materially better failure mode than the one US04 documented. There,
the wrong prefix was satisfiable, produced a passing test, and left a walk
that looked correct while resting on a constraint the program never asserted.
Here the mistake cannot be made silently - the solver returns UNSAT and the
walk stops.

**Whether a prefix error is caught therefore depends on the function's
geometry, not on the method.** Three walks in this project make the same
mistake available; one of them refuses it. Recorded because it would be easy
to conclude from this walk alone that the technique is self-checking.

### The step where the solver had to reason about the multiplication

Iteration 1 negates `C <= 25` and hands the solver

    D >= 0  and  L >= 1  and  D > L  and  (D - L) * 5 > 25

The last conjunct is the only non-trivial constraint in the walk. Dividing
through gives `D - L >= 6` over the integers, and with L fixed at the seed's 3
the smallest model is `(9, 3)`. Any larger overshoot models it equally well.

`(9, 3)` is chosen because it is the boundary of the negated predicate - the
first input at which the cap actually binds. The same reasoning as US03's
iteration 2: path exploration says which constraint to satisfy, and boundary
value analysis says which model of it is worth keeping. A walk returning
`(40, 3)` would reach the same leaf and would never test the input where the
behaviour changes.

### What the walk reaches that nothing else does

Iteration 1 and the seed together are the only place in this story's tests
where **P4 and P5 are entered deliberately rather than incidentally**.

The two leaves return the same number, so the black-box suite cannot tell them
apart and says so. The branch-coverage file distinguishes them by choosing
inputs from the path conditions. This walk does something slightly stronger:
the negation *derives* the boundary rather than being told it, so `(9, 3)`
arrives as the solver's answer to "what input makes the cap bind" rather than
as the author's belief about where the cap binds.

That is the one case in the project where the concolic step produced a
boundary the author had not written down first. The constant in the source is
25; the input at which behaviour changes is `limit + 6`; and the walk found
the second from the first.

### What the walk does not reach

Path coverage is complete, and the walk says nothing about the intermediate
charges. P5 admits five distinct overshoots returning 5, 10, 15, 20 and 25,
and the walk visits exactly one of them. Findings 4 to 6 of the symbolic
analysis - the collapse onto the difference, the six-value image, P3's extent
- are all properties *within* leaves rather than between them.

The cases appended after the walk are taken from those solved results rather
than from any negation.
"""

import pytest

from core.complexity import NESTING_PENALTY_CAP, nesting_penalty


def test_iteration_1_the_seed_a_real_measurement():
    # Seed (6, 3): three levels past the default nesting limit -> P5
    assert nesting_penalty(6, 3) == 15


def test_iteration_2_the_solver_derived_the_cap_boundary():
    # Negating C <= 25 gives D - L >= 6. With L = 3 the smallest model is
    # (9, 3) - the first input at which the cap actually binds.
    assert nesting_penalty(9, 3) == NESTING_PENALTY_CAP
    assert (9 - 3) * 5 == 30                   # before the cap


def test_iteration_2_the_boundary_is_not_where_the_constant_is():
    # The source says 25; the behaviour changes at limit + 6. The input one
    # below the derived boundary reaches the other leaf with the same result.
    assert nesting_penalty(8, 3) == 25         # P5, by arithmetic
    assert nesting_penalty(9, 3) == 25         # P4, by the cap


def test_iteration_3_the_prefix_must_drop_the_sibling_term():
    # Negating D > L carries D >= 0 and L >= 1 forward and drops C > 25.
    assert nesting_penalty(3, 3) == 0


def test_iteration_3_the_wrong_prefix_is_unsatisfiable():
    # Keeping C > 25 alongside D <= L has no model: D <= L forces C <= 0.
    # Shown by exhausting the region rather than asserted.
    for limit in range(1, 15):
        for depth in range(0, limit + 1):          # the D <= L region
            charged = (depth - limit) * 5
            assert charged <= 0                     # so C > 25 cannot hold
            assert nesting_penalty(depth, limit) == 0


def test_iteration_4_negating_the_limit_validation():
    # Negating L >= 1 carries D >= 0 forward and drops D <= L
    with pytest.raises(ValueError) as caught:
        nesting_penalty(3, 0)
    assert "limit" in str(caught.value)


def test_iteration_5_the_last_leaf():
    # Negating D >= 0 leaves D < 0 alone; L is unconstrained, so the witness
    # carries a valid limit and distinguishes the correct prefix from the
    # plausible wrong one.
    with pytest.raises(ValueError) as caught:
        nesting_penalty(-1, 3)
    assert "depth" in str(caught.value)


# ---------------------------------------------------------------------------
# Not produced by the walk. These lie inside leaves rather than between them
# and are therefore invisible to path exploration.
# ---------------------------------------------------------------------------


def test_outside_the_walk_the_four_charges_the_walk_skipped():
    # P5 holds five overshoots; the walk visited one of them
    assert nesting_penalty(4, 3) == 5
    assert nesting_penalty(5, 3) == 10
    assert nesting_penalty(7, 3) == 20
    assert nesting_penalty(8, 3) == 25


def test_outside_the_walk_the_collapse_onto_the_difference():
    for shift in (1, 4, 9, 30):
        assert nesting_penalty(6 + shift, 3 + shift) == 15


def test_outside_the_walk_the_six_value_image():
    seen = {nesting_penalty(d, 3) for d in range(0, 100)}
    assert seen == {0, 5, 10, 15, 20, 25}


def test_outside_the_walk_the_cap_once_reached_is_never_left():
    for depth in range(9, 60):
        assert nesting_penalty(depth, 3) == NESTING_PENALTY_CAP
