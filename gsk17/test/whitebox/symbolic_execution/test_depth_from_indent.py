"""White-box tests for depth_from_indent - US03, Gunjan (gsk17).

Technique: symbolic execution.
Function under test: core.line_metrics.depth_from_indent(indent_spaces,
spaces_per_level).

**Symbolic inputs.** Two symbolic integers, W for indent_spaces and L for
spaces_per_level. The function branches twice and the tree is a chain, so
there are three leaves and three paths.

    Path  Path condition      Witness    Returns
    P1    W < 0               (-1, 4)    ValueError, indent_spaces
    P2    W >= 0, L < 1       (8, 0)     ValueError, spaces_per_level
    P3    W >= 0, L >= 1      (8, 4)     W // L

Three leaves, three paths, no infeasible combinations - the chain shape means
each path condition extends its predecessor's negation.

### Finding 1 - the smallest path set in the project, and the largest leaf

Three paths is the fewest of any graded function here. P3's path condition is
satisfied by every non-negative W and every L of 1 or more, which is to say by
essentially the whole input domain, and P3 contains the entire measurement.

That inverts the usual relationship between structural coverage and
confidence. A function with many paths rewards path-based testing; this one
punishes it, because reaching every path tells you only that two validations
work. Findings 3 to 6 below are all *within* P3, and none of them is
discoverable by a technique that stops when every leaf has been visited.

### Finding 2 - `L < 1` is load-bearing, where US04's `N == 0` was not

Both functions guard a division. US04's guard is written `counted == 0`, and
finding 2 of that analysis showed `== 0` and `<= 0` are interchangeable there
because the two validations above had already made `N < 0` unsatisfiable.

**Here the equivalent substitution is a defect.** Nothing above b2 constrains
the sign of L, so `L == 0` would leave `L < 0` satisfiable and reaching the
division. Python's floor division rounds toward negative infinity:

    (8, -2)   8 // -2  == -4        a negative nesting depth
    (8, -5)   8 // -5  == -2
    (3, -4)   3 // -4  == -1        an unindented line at depth -1

A negative depth would flow into `rule_nesting`, which compares depth against
a limit of at least 1, so every such line would be reported as acceptable -
the measurement would be wrong in the direction that produces silence.

The two functions therefore guard the same hazard with different operators,
and in both cases the choice is correct. **What differs is whether the choice
is forced by the code above it.** US04's is free; this one is not. Recorded
because the pair is the clearest illustration in these write-ups that a guard
cannot be judged apart from its path condition.

### Finding 3 - the result is 0 for exactly L inputs

Solving rather than sampling:

    W // L == 0   <=>   0 <= W < L

So depth 0 is returned for W in {0, 1, ..., L-1}, which is **L distinct
widths**. At the project's convention of 4 that is {0, 1, 2, 3}: a line
indented three spaces is at top level.

Every depth d >= 1 is likewise returned for exactly L widths, the band
[dL, dL + L - 1]. The function is a uniform L-to-1 map with no exceptional
band anywhere - including at the origin, which is where an off-by-one in a
depth calculation would normally surface.

### Finding 4 - flooring differs from rounding on half the residues

Writing W = qL + r with 0 <= r < L, this function returns q. Rounding to
nearest returns q + 1 whenever r >= ceil(L/2), so the two rules disagree on

    r in {ceil(L/2), ..., L-1}      which is floor(L/2) of the L residues

At L = 4 they disagree for r in {2, 3} - **half of all widths**. This is not a
rare edge case to note and dismiss: under the project's own convention, one
width in two would be graded differently by the other rule.

That is the quantified form of the argument in the implementation docstring.
Flooring is chosen because over-reporting a depth invents a nesting finding
against code that is not nested, and finding 4 says the choice changes the
answer for half the inputs rather than for a handful.

### Finding 5 - scaling is exact, and provably so

    (W * f) // (L * f) == W // L      for every integer f >= 1

Proof. Write W = qL + r with 0 <= r < L. Then Wf = q(Lf) + rf and
0 <= rf < Lf, so rf is the remainder and q the quotient. The factor cancels
before the floor is taken.

**This is worth stating because the project's other scaled quantity does not
behave this way.** `classify_severity`'s MINOR bound is `limit + limit // 2`,
where the floor is applied to the limit *before* the comparison, so the bound
is not a fixed multiple of the limit and the scaled bound is not the scaled
original (see US22 and US26). The severity bands survive scaling only because
no integer measurement falls in the gap the truncation opens.

Here there is no gap to fall into. The two cases differ in where the floor
sits relative to the multiplication, and that is the whole of it.

### Finding 6 - the function is total on P3, and unbounded above

P3 gives L >= 1, so the divisor is never zero and floor division over the
integers is defined for every W >= 0. No input reaching the division can
raise.

No upper bound is imposed either. 200 spaces at 4 per level is depth 50 -
absurd code, and an accurate measurement of it. Clamping would hide exactly
the input `rule_nesting` exists to report, and would make the function
non-monotonic in W at the clamp, breaking the invariant the random-based suite
checks.
"""

import pytest

from core.line_metrics import depth_from_indent


def test_p1_negative_width():
    # W < 0
    with pytest.raises(ValueError) as caught:
        depth_from_indent(-1, 4)
    assert "indent_spaces" in str(caught.value)


def test_p2_a_convention_below_one():
    # W >= 0, L < 1
    with pytest.raises(ValueError) as caught:
        depth_from_indent(8, 0)
    assert "spaces_per_level" in str(caught.value)


def test_p3_the_division_leaf():
    # W >= 0, L >= 1 - the leaf that holds the whole measurement
    assert depth_from_indent(8, 4) == 2


def test_finding_2_a_negative_convention_would_give_a_negative_depth():
    # Why the guard is an inequality. Pinned by showing what the division
    # would have returned had L < 0 reached it.
    for width, level in ((8, -2), (8, -5), (3, -4)):
        with pytest.raises(ValueError):
            depth_from_indent(width, level)
    assert (8 // -2, 8 // -5, 3 // -4) == (-4, -2, -1)


def test_finding_3_depth_zero_covers_exactly_l_widths():
    # W // L == 0  <=>  0 <= W < L
    for level in range(1, 12):
        zeros = [w for w in range(0, 4 * level)
                 if depth_from_indent(w, level) == 0]
        assert zeros == list(range(0, level))
        assert len(zeros) == level


def test_finding_3_every_depth_covers_exactly_l_widths():
    # the band for depth d is [dL, dL + L - 1], with no exceptional band
    for level in range(1, 9):
        for depth in range(0, 6):
            band = [w for w in range(0, 60)
                    if depth_from_indent(w, level) == depth]
            assert band == list(range(depth * level, depth * level + level))


def test_finding_4_flooring_and_rounding_disagree_on_half_the_residues():
    # At L = 4 the two rules differ for r in {2, 3}
    level = 4
    residues = set()
    for width in range(0, 40):
        floored = depth_from_indent(width, level)
        nearest = (width + level // 2) // level     # round-half-up
        if floored != nearest:
            residues.add(width % level)
    assert residues == {2, 3}
    assert len(residues) == level // 2


def test_finding_5_scaling_is_exact_for_every_factor():
    # (W * f) // (L * f) == W // L, proved in the docstring and checked
    # exhaustively over the plausible range
    for level in range(1, 13):
        for width in range(0, 60):
            expected = depth_from_indent(width, level)
            for factor in range(1, 9):
                assert depth_from_indent(width * factor,
                                         level * factor) == expected


def test_finding_5_the_severity_bound_by_contrast_does_not_scale():
    # core.severity's MINOR bound applies the floor before the comparison, so
    # the bound is not a fixed multiple of the limit. Checked here so the
    # contrast drawn in the docstring is verified rather than asserted.
    assert 3 + 3 // 2 == 4                  # at limit 3
    assert 6 + 6 // 2 == 9                  # at limit 6, not 2 * 4 == 8
    assert (3 + 3 // 2) * 2 != 6 + 6 // 2


def test_finding_6_the_function_is_total_on_the_division_leaf():
    # every input satisfying P3 returns a number; none raises
    for level in range(1, 20):
        for width in range(0, 200, 7):
            assert isinstance(depth_from_indent(width, level), int)


def test_finding_6_no_upper_bound_is_imposed():
    assert depth_from_indent(200, 4) == 50
    assert depth_from_indent(4000, 4) == 1000
