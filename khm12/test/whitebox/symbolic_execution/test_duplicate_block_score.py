"""White-box tests for duplicate_block_score - US17, Kasam (khm12).

Technique: symbolic execution.
Function under test: core.complexity.duplicate_block_score(duplicate_lines,
total_lines).

**Symbolic inputs.** Two symbolic integers, D for duplicate_lines and T for
total_lines. The function branches four times and the tree is a chain, so there
are five leaves and five paths.

    Path  Path condition                   Witness     Returns
    P1    D < 0                            (-1, 100)   ValueError, duplicate_lines
    P2    D >= 0, T < 0                    (0, -1)     ValueError, total_lines
    P3    D >= 0, T >= 0, D > T            (1, 0)      ValueError, duplicate_lines
    P4    D >= 0, T >= 0, D <= T, T == 0   (0, 0)      0
    P5    D >= 0, T >= 0, D <= T, T > 0    (6, 100)    D * 100 // T

Five leaves, five paths, no infeasible combinations.

### Finding 1 - P4's path condition has exactly one solution

    D >= 0  and  T >= 0  and  D <= T  and  T == 0

T is pinned to 0, and `D >= 0 and D <= 0` pins D to 0 as well. **The empty-
function branch is reachable by precisely one input out of an infinite
domain**, and every other leaf is reachable by infinitely many.

This is the second time this shape has appeared. US04's b3 had the same
property, for the same reason: two non-negative integers constrained to sum or
order to zero are both zero. **Two of the project's five floored percentages
have a singleton guard**, and in both the guard is the division-by-zero
protection.

The consequence is the one US04 recorded. Equivalence partitioning normally
picks a representative and accepts the risk that it is untypical; here the
partition is a singleton, so the test is exhaustive over it and no boundary
analysis is possible because there is no interior. It also means the branch
cannot be reached by accident in production - a caller that miscounts cannot
stumble into it, only a genuinely empty function arrives.

### Finding 2 - three guards make the fourth one's equality safe

b4 is `T == 0`, which reads like a deliberately narrow test where a defensive
programmer would write `T <= 0`. Symbolically the two are equivalent, because
the path condition reaching b4 already contains `T >= 0`, which makes `T < 0`
unsatisfiable. The branch `T <= 0 and T != 0` is an **infeasible path**.

**The equivalence is inherited, not intrinsic.** Delete b2 and the two forms
diverge at once:

    (0, -5)    `== 0` divides: 0 * 100 // -5 == 0        agree by luck
    (3, -5)    `== 0` divides: 300 // -5 == -60          a negative percentage
               `<= 0` returns 0

Python floors toward negative infinity, so a negative total produces a negative
percentage rather than an error - and `duplication` feeds a report, where a
negative figure is worse than a wrong positive one because no reader can
interpret it.

b3 carries its own weight too: without it, `(1, 0)` reaches b4 and returns 0,
reporting *no duplication* for a function that has a duplicate line and no
lines. So the guard order matters and each guard protects a different fault
below it - the same structure US04 found, with one more layer.

### Finding 3 - 100 is returned if and only if D == T and T > 0

Solving the leaf rather than sampling it:

    D * 100 // T == 100
      <=>  D * 100 >= 100 * T          (floor division)
      <=>  D >= T

and `D <= T` holds on P5 by b3, so `D == T`. With `T > 0` from b4, the answer
is exact: **100 means every line of a non-empty function is duplicated, and
nothing else.**

That is what flooring buys. Under rounding, `D * 100 / T >= 99.5` would also
report 100, so a 199-line function with 198 duplicated lines would read as
entirely duplicated. Flooring keeps the top of the scale meaning exactly one
thing.

### Finding 4 - 0 is returned for a band of inputs that do contain duplication

    D * 100 // T == 0   <=>   D * 100 < T   <=>   D <= (T - 1) // 100

So 0 covers `D` from 0 to `(T - 1) // 100`, which is **more than one input
whenever T exceeds 100**. A 500-line function needs five duplicated lines
before the figure moves off zero; four duplicated lines report as none.

The report therefore cannot distinguish "no duplication" from "duplication
below the metric's resolution", and `rule_duplication` (US25) will compare that
figure against `duplicate_limit`, so the same blindness reaches the findings.
The honest reading of a 0 is "below 1%", not "none" - the same conclusion US04
reached about its own zero.

### Finding 5 - the resolution is the function's length

D ranges over 0 to T inclusive, which is T + 1 inputs, and the map into
0 to 100 is monotone. So the number of distinct figures a function of T lines
can produce is

    min(T + 1, 101)

A three-line function can report only 0, 33, 66 or 100 - four values. Nothing
between 1% and 32% exists for it. A 200-line function can reach all 101.

**Percentages of small denominators are coarse, and the report shows them to
the same precision as percentages of large ones.** That is a property of the
measure rather than a defect, and it is worth stating because a reviewer
comparing a 3-line function's 33% against a 300-line function's 33% is
comparing a single line against a hundred.

### Finding 6 - scaling is exact, and provably so

    (D * f) * 100 // (T * f) == D * 100 // T      for every integer f >= 1

Proof. Write `D * 100 = qT + r` with `0 <= r < T`. Then
`D * 100 * f = q(Tf) + rf` with `0 <= rf < Tf`, so `rf` is the remainder and
`q` the quotient; the factor cancels before the floor is taken.

The same proof as US03 finding 5, and the same contrast with
`classify_severity`'s `limit + limit // 2`, where the floor is applied *before*
the comparison and the invariance survives only because no integer can occupy
the gap. **Three functions in this project floor after dividing and one floors
before comparing**, and only the latter needs its scaling checked
exhaustively rather than proved.

### Finding 7 - no path can raise ZeroDivisionError, and that is provable

Every path reaching the division carries `T >= 0` from b2 and `T != 0` from b4,
so `T >= 1`. Floor division over the integers is total there. The function has
no undefined input: every member of the domain either returns an integer or
raises a `ValueError` naming which argument was wrong.
"""

import pytest

from core.complexity import duplicate_block_score


def test_p1_negative_duplicates():
    with pytest.raises(ValueError) as caught:
        duplicate_block_score(-1, 100)
    assert "duplicate_lines" in str(caught.value)


def test_p2_negative_total():
    with pytest.raises(ValueError) as caught:
        duplicate_block_score(0, -1)
    assert "total_lines" in str(caught.value)


def test_p3_more_duplicates_than_lines():
    with pytest.raises(ValueError) as caught:
        duplicate_block_score(1, 0)
    assert "duplicate_lines" in str(caught.value)


def test_p4_the_only_solution_of_its_path_condition():
    assert duplicate_block_score(0, 0) == 0


def test_p5_the_division_leaf():
    assert duplicate_block_score(6, 100) == 6


def test_finding_1_no_other_input_reaches_p4():
    # exhausted over the plausible range: every other input either divides or
    # raises
    for total in range(0, 40):
        for duplicates in range(0, 40):
            if (duplicates, total) == (0, 0):
                assert duplicate_block_score(0, 0) == 0
            elif duplicates > total:
                with pytest.raises(ValueError):
                    duplicate_block_score(duplicates, total)
            else:
                assert duplicate_block_score(duplicates, total) >= 0


def test_finding_2_a_negative_total_would_give_a_negative_percentage():
    # why b2 is load-bearing for the arithmetic, not just hygiene
    with pytest.raises(ValueError):
        duplicate_block_score(3, -5)
    assert 3 * 100 // -5 == -60          # what the division would have returned


def test_finding_2_without_b3_an_impossible_input_would_report_no_duplication():
    # (1, 0) must not reach b4
    with pytest.raises(ValueError):
        duplicate_block_score(1, 0)


def test_finding_3_one_hundred_means_every_line():
    for total in range(1, 40):
        assert duplicate_block_score(total, total) == 100
        if total > 1:
            assert duplicate_block_score(total - 1, total) < 100


def test_finding_3_flooring_keeps_the_top_of_the_scale_exact():
    # under rounding, 198 of 199 would read as 100
    assert duplicate_block_score(198, 199) == 99
    assert duplicate_block_score(199, 199) == 100


def test_finding_4_zero_does_not_mean_none():
    # D * 100 < T  <=>  D <= (T - 1) // 100
    for total in (101, 200, 500, 1000):
        ceiling = (total - 1) // 100
        for duplicates in range(0, ceiling + 1):
            assert duplicate_block_score(duplicates, total) == 0
        assert duplicate_block_score(ceiling + 1, total) >= 1


def test_finding_5_the_resolution_is_the_function_length():
    for total in (1, 2, 3, 7, 50, 100, 200, 500):
        distinct = {duplicate_block_score(d, total) for d in range(0, total + 1)}
        assert len(distinct) == min(total + 1, 101)


def test_finding_5_a_three_line_function_has_four_possible_figures():
    assert {duplicate_block_score(d, 3) for d in range(0, 4)} == {0, 33, 66, 100}


def test_finding_6_scaling_is_exact_for_every_factor():
    for total in range(1, 40):
        for duplicates in range(0, total + 1):
            expected = duplicate_block_score(duplicates, total)
            for factor in range(1, 9):
                assert duplicate_block_score(duplicates * factor,
                                             total * factor) == expected


def test_finding_7_the_function_is_total():
    # every input either returns an integer or raises a ValueError
    for duplicates in range(-5, 30):
        for total in range(-5, 30):
            try:
                result = duplicate_block_score(duplicates, total)
                assert isinstance(result, int)
                assert 0 <= result <= 100
            except ValueError as error:
                assert "lines" in str(error)
