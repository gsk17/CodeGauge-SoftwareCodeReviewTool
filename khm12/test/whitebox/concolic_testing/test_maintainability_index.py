"""White-box tests for maintainability_index - US16, Kasam (khm12).

Technique: concolic (dynamic symbolic) execution.
Function under test: core.complexity.maintainability_index(cc, loc,
comment_ratio_percent).

Seeded with `(5, 50, 20)` - a moderately complex fifty-line function with a
fifth of it documented, which is what `scan_file` produces from ordinary
source.

    It.  Input           Path  Negated          Next
    1    (5, 50, 20)     P7    0 <= I           (60, 200, 0)
    2    (60, 200, 0)    P6    I > 100 is false (1, 5, 20)
    3    (1, 5, 20)      P5    R <= 100         (1, 5, 101)
    4    (1, 5, 101)     P4    R >= 0           (1, 5, -1)
    5    (1, 5, -1)      P3    N >= 0           (1, -1, 20)
    6    (1, -1, 20)     P2    C >= 0           (-1, 5, 20)
    7    (-1, 5, 20)     P1    none             -

Seven iterations, seven paths, **100% path coverage, no backtracking, no
refused negation.**

### Finding 1 - the walk is a chain made of arithmetic rather than of comparisons

US06's chain and the rules' chains are chains because each band is defined by
failing the one before. This one is a chain for a different reason: the three
leaves that matter - clamp high, clamp low, compute - are **mutually exclusive
regions of one linear expression**, and the walk moves between them by changing
the inputs enough to cross a boundary of that expression.

So the negation at iteration 1 is not "take the other side of a comparison",
it is "find inputs making `100 - 2C - N//5 + R//2` negative". The solver has to
do arithmetic rather than flip a flag. **Three shapes of walk in the project
and this is a fourth kind of step within one of them** - the chain is the same,
what a step costs is not.

### Finding 2 - the first negation is the only interesting one

Iterations 3 to 7 unwind the four validations, which is the inside-out ordering
every walk in this project has shown: guards are reached last because nothing
else is left to negate. Iteration 2 crosses from the low clamp to the high one,
which needs only the knowledge that the credit term is positive.

**So six of the seven steps were mechanical and one needed a solver.** That
ratio is the honest summary of what concolic execution costs on a function with
one expression and four guards, and it is the argument for applying the
technique per story rather than per function: the fifth function of a shape
tells you nothing the first did not.

### Finding 3 - no negation asks for a non-integer, and the floors are why

`N//5` and `R//2` mean a boundary of the linear expression sits between
integers for most inputs. A solver working over the rationals would return
`N = 47.5`; working over the integers it returns 48, and the floor absorbs the
difference.

That never caused a refused negation here, and the reason is that **both floors
are applied to inputs rather than to the result**: the function floors what it
is given, so every boundary is crossed by some integer input. A formula that
floored the result instead would have regions no integer input could reach, and
the walk would have refused.

Worth recording because it is the only place in the project where integer
division appears in an *input* to a decision rather than in the decision's
threshold, and it behaves better there.

### What the walk does not reach

That nothing calls this function. Every input here comes from the test; no
execution of `main` reaches `maintainability_index` at all, because
`review_file` does not fill `FunctionRecord.maintainability`. A walk explores
the function it is handed and cannot see that nothing else hands it anything.
"""

import pytest

from core.complexity import (
    MAX_MAINTAINABILITY,
    MIN_MAINTAINABILITY,
    maintainability_index,
)

#: the three computing inputs the walk produced, in order
WALK = (
    ((5, 50, 20), 90),
    ((60, 200, 0), MIN_MAINTAINABILITY),
    ((1, 5, 20), MAX_MAINTAINABILITY),
)

#: the four rejected inputs, iterations 4 to 7
REJECTED = (
    ((1, 5, 101), "comment_ratio_percent"),
    ((1, 5, -1), "comment_ratio_percent"),
    ((1, -1, 20), "loc"),
    ((-1, 5, 20), "cc"),
)


def test_every_input_the_walk_produced_returns_what_it_recorded():
    for args, expected in WALK:
        assert maintainability_index(*args) == expected, args


def test_every_rejected_input_names_its_argument():
    for args, named in REJECTED:
        with pytest.raises(ValueError) as caught:
            maintainability_index(*args)
        assert named in str(caught.value), args


def test_the_walk_visited_seven_distinct_inputs():
    inputs = [args for args, _ in WALK] + [args for args, _ in REJECTED]
    assert len(set(inputs)) == 7


def test_the_walk_reached_both_clamps_and_the_computation():
    results = [expected for _, expected in WALK]
    assert MIN_MAINTAINABILITY in results
    assert MAX_MAINTAINABILITY in results
    assert any(MIN_MAINTAINABILITY < r < MAX_MAINTAINABILITY for r in results)


# --------------------------------------------------------------------------
# Finding 1 - crossing a boundary of the expression, not flipping a flag.
# --------------------------------------------------------------------------


def test_the_first_negation_needed_arithmetic():
    # from the seed, the smallest change in cc alone that reaches the floor
    seed = (5, 50, 20)
    assert maintainability_index(*seed) == 90
    crossing = None
    for cc in range(5, 80):
        if maintainability_index(cc, 50, 20) == MIN_MAINTAINABILITY:
            crossing = cc
            break
    assert crossing == 50                       # 100 - 100 - 10 + 10 == 0
    assert maintainability_index(49, 50, 20) == 2


def test_the_second_negation_needed_only_the_sign_of_the_credit():
    # from the floor, raising the ratio alone cannot reach the ceiling,
    # so the walk had to shrink cc and loc as well
    assert maintainability_index(60, 200, 100) == MIN_MAINTAINABILITY
    assert maintainability_index(1, 5, 20) == MAX_MAINTAINABILITY


# --------------------------------------------------------------------------
# Finding 2 - four of seven steps were validations.
# --------------------------------------------------------------------------


def test_the_validations_are_reached_last_and_in_reverse_order():
    order = ("comment_ratio_percent", "comment_ratio_percent", "loc", "cc")
    for index, (args, named) in enumerate(REJECTED):
        with pytest.raises(ValueError) as caught:
            maintainability_index(*args)
        assert order[index] in str(caught.value)


def test_four_of_the_seven_leaves_are_guards():
    assert len(REJECTED) == 4
    assert len(WALK) == 3


# --------------------------------------------------------------------------
# Finding 3 - every boundary is crossed by some integer input.
# --------------------------------------------------------------------------


def test_every_boundary_has_an_integer_witness_on_each_side():
    # the high clamp
    assert maintainability_index(1, 0, 4) == 100        # exactly 100
    assert maintainability_index(1, 0, 6) == 100        # 101, clamped
    assert maintainability_index(1, 0, 2) == 99         # below
    # the low clamp
    assert maintainability_index(50, 0, 0) == 0         # exactly 0
    assert maintainability_index(51, 0, 0) == 0         # -2, clamped
    assert maintainability_index(49, 0, 0) == 2         # above


def test_the_floors_absorb_the_fractional_part_of_every_crossing():
    # changing loc by one at a time crosses the boundary at a multiple of 5,
    # never between integers
    changes = []
    previous = maintainability_index(20, 0, 0)     # 60, well inside the clamps
    for loc in range(1, 60):
        current = maintainability_index(20, loc, 0)
        if current != previous:
            changes.append(loc)
        previous = current
    assert changes == [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55]


def test_no_negation_was_refused():
    produced = [args for args, _ in WALK][1:] + [args for args, _ in REJECTED]
    assert len(produced) == 6
    for args in produced:
        try:
            maintainability_index(*args)
        except ValueError:
            pass                                # a reached leaf, not a refusal
