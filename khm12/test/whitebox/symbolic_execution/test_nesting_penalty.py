"""White-box tests for nesting_penalty - US13, Kasam (khm12).

Technique: symbolic execution.
Function under test: core.complexity.nesting_penalty(depth, limit).

**Symbolic inputs.** Two symbolic integers, D for depth and L for limit, with
the derived term `C = (D - L) * 5` for the charge. The function branches four
times and the tree is a chain, so there are five leaves and five paths.

    Path  Path condition                           Witness   Returns
    P1    D < 0                                    (-1, 3)   ValueError, depth
    P2    D >= 0, L < 1                            (5, 0)    ValueError, limit
    P3    D >= 0, L >= 1, D <= L                   (3, 3)    0
    P4    D >= 0, L >= 1, D > L, C > 25            (10, 3)   25
    P5    D >= 0, L >= 1, D > L, C <= 25           (8, 3)    C

Five leaves, five paths, no infeasible combinations.

### Finding 1 - P4's path condition reduces to a single integer inequality

    (D - L) * 5 > 25   <=>   D - L > 5   <=>   D - L >= 6

the last step because D and L are integers. So **the cap binds from exactly
six levels over, and P5 holds the overshoots 1 through 5.** The constant 25 in
the source and the constant 6 in the behaviour are not the same number, and
nothing in the code states the second one.

That matters for reading the specification. "Capped at twenty-five" describes
the output; the input at which capping starts is `limit + 6`, derived. A
reader checking the implementation against the story has to do this division
to find out where the behaviour changes.

### Finding 2 - P5 can return the cap value, so the result does not identify the path

At D - L == 5 the arithmetic gives exactly 25, and b4 is FALSE. At D - L >= 6
it gives 30 or more, and b4 is TRUE. **Both leaves return 25**, and P5 reaches
it without the cap being involved.

The consequence is that no assertion on the return value can establish which
branch ran. A test suite asserting `== 25` for inputs it believes to be capped
may be exercising P5 throughout and never entering P4 at all. This is the
finding the black-box suite records as a limitation it cannot resolve; branch
coverage resolves it by selecting inputs from the path conditions instead.

It is also the reason the two partitions were kept separate in the black-box
analysis rather than merged on the grounds of returning the same number.
Partitions are sets of inputs treated alike by the specification, and these
two are treated differently by the code.

### Finding 3 - `>` and `>=` at b4 are observationally equivalent and structurally different

Substituting `C >= 25` for `C > 25` moves one input between leaves:

    operator   P5 holds             P4 holds
    `>`        D - L in {1..5}      D - L >= 6
    `>=`       D - L in {1..4}      D - L >= 5

**Every input returns the same number under both.** Under `>` the overshoot of
five is served by the arithmetic; under `>=` it is served by the cap; the
arithmetic at that point produces exactly the cap value. There is no input
that distinguishes the two, so no black-box test can prefer one, and no
mutation of this operator would be caught by any assertion on output.

What does change is the partition of the input space, and therefore the branch
counts. Under `>=`, P4 absorbs an input that is not an overshoot of the cap -
it is an exact hit - and P5 shrinks from five overshoots to four.

The implementation uses `>` so that P5 covers the whole uncapped range and P4
covers only genuine excess. **The choice is unobservable in behaviour and
load-bearing in structure**, which is an unusual combination and the reason it
is written into the implementation docstring rather than left as style.

### Finding 4 - on P4 and P5 the function depends on one variable, not two

C = (D - L) * 5 mentions D and L only through their difference, and b4 tests C
alone. So across both charging leaves the two-dimensional input space collapses
onto the line D - L = k:

    nesting_penalty(D + s, L + s) == nesting_penalty(D, L)   for every shift s
                                                              keeping L + s >= 1

This is an exact algebraic property, not an approximation, which is what makes
the random-based suite's `test_only_the_overshoot_matters` a proof obligation
rather than a sampling heuristic. It also means a defect in which the penalty
depended on the absolute depth - charging more for depth 9 against limit 3 than
for depth 16 against limit 10 - would be caught by one invariant rather than
needing a grid of cases.

P3 breaks the collapse at its edge: shifting out of P3 into P5 changes the
answer from 0 to 5, so the property holds only while both inputs stay in the
charging region or both stay within their limits.

### Finding 5 - the reachable range is six values out of an infinite domain

Solving the leaves: P3 gives 0, P5 gives 5(D - L) for D - L in {1..5}, P4
gives 25. So the function's entire image is

    {0, 5, 10, 15, 20, 25}

The map is massively non-injective, and deliberately so: every overshoot of
six or more collapses onto 25. A function nested nine levels deep and one
nested thirty levels deep are charged identically, which is information
discarded on the ground that past some depth the exact figure stops being
actionable and the nesting *issue* rather than the penalty is what a reviewer
should read.

The cap value is also comparable with the issue weights it will be combined
with - 25 against a CRITICAL issue's 15 - so the ceiling is of the same order
as the other penalties in `score_from_issues` rather than dominating them.

### Finding 6 - P3's extent depends on the limit, and is never empty

P3's condition is `0 <= D <= L`, so it covers L + 1 depths. At the smallest
limit `validate` now permits, L = 2, that is {0, 1, 2}; at L = 10 it is eleven
depths. P3 is non-empty for every valid limit, because D = 0 always satisfies
it - an unnested function is free whatever the configuration.
"""

import pytest

from core.complexity import (
    NESTING_PENALTY_CAP,
    NESTING_PENALTY_PER_LEVEL,
    nesting_penalty,
)


def test_p1_negative_depth():
    with pytest.raises(ValueError) as caught:
        nesting_penalty(-1, 3)
    assert "depth" in str(caught.value)


def test_p2_a_limit_below_one():
    with pytest.raises(ValueError) as caught:
        nesting_penalty(5, 0)
    assert "limit" in str(caught.value)


def test_p3_within_the_limit():
    assert nesting_penalty(3, 3) == 0


def test_p4_the_cap_leaf():
    assert nesting_penalty(10, 3) == NESTING_PENALTY_CAP


def test_p5_the_arithmetic_leaf():
    assert nesting_penalty(8, 3) == 25


def test_finding_1_the_cap_binds_from_exactly_six_levels_over():
    # (D - L) * 5 > 25  <=>  D - L >= 6, solved rather than sampled
    for limit in range(1, 15):
        uncapped = [over for over in range(1, 12)
                    if (over * NESTING_PENALTY_PER_LEVEL) <= NESTING_PENALTY_CAP]
        assert uncapped == [1, 2, 3, 4, 5]
        assert nesting_penalty(limit + 5, limit) == 25
        assert nesting_penalty(limit + 6, limit) == 25
        assert (limit + 6 - limit) * NESTING_PENALTY_PER_LEVEL == 30


def test_finding_2_two_leaves_return_the_cap_value():
    # P5 reaches 25 by arithmetic, P4 by the cap
    for limit in range(1, 15):
        assert nesting_penalty(limit + 5, limit) == NESTING_PENALTY_CAP
        assert nesting_penalty(limit + 6, limit) == NESTING_PENALTY_CAP
        # and the arithmetic distinguishes them even though the results do not
        assert (5 * NESTING_PENALTY_PER_LEVEL) == NESTING_PENALTY_CAP
        assert (6 * NESTING_PENALTY_PER_LEVEL) > NESTING_PENALTY_CAP


def test_finding_3_both_cap_operators_give_identical_results():
    # Exhaustive over the plausible domain. `>` and `>=` partition the inputs
    # differently and agree on every output.
    def with_ge(depth, limit):
        if depth <= limit:
            return 0
        charged = (depth - limit) * NESTING_PENALTY_PER_LEVEL
        if charged >= NESTING_PENALTY_CAP:      # the alternative operator
            return NESTING_PENALTY_CAP
        return charged

    for limit in range(1, 15):
        for depth in range(0, 60):
            assert nesting_penalty(depth, limit) == with_ge(depth, limit)


def test_finding_4_only_the_difference_matters():
    # nesting_penalty(D + s, L + s) == nesting_penalty(D, L)
    for depth, limit in ((4, 3), (8, 3), (10, 3), (12, 5), (3, 3)):
        expected = nesting_penalty(depth, limit)
        for shift in (1, 2, 5, 11, 40):
            assert nesting_penalty(depth + shift, limit + shift) == expected


def test_finding_5_the_image_is_exactly_six_values():
    seen = set()
    for limit in range(1, 15):
        for depth in range(0, 200):
            seen.add(nesting_penalty(depth, limit))
    assert seen == {0, 5, 10, 15, 20, 25}


def test_finding_5_the_cap_discards_information():
    # nine levels and thirty levels are charged identically
    assert nesting_penalty(12, 3) == nesting_penalty(33, 3) == 25


def test_finding_6_p3_covers_l_plus_one_depths_and_is_never_empty():
    for limit in range(1, 15):
        free = [d for d in range(0, 40) if nesting_penalty(d, limit) == 0]
        assert free == list(range(0, limit + 1))
        assert len(free) == limit + 1
        assert nesting_penalty(0, limit) == 0
