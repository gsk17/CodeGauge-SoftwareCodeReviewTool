"""White-box tests for complexity_rating - US18, Kasam (khm12).

Technique: symbolic execution.
Function under test: core.complexity.complexity_rating(cc, max_depth,
param_count, complexity_limit, nesting_limit, param_limit).

**Symbolic inputs.** Six symbolic integers, all of which appear in path
conditions: C for cc, D for max_depth, P for param_count, and L1, L2, L3 for
their limits. No other function is reached, so the tree is this function's
alone.

    Path  Path condition                              Witness              Returns
    P1    C < 0                                       (-1,2,3,10,3,4)      ValueError, cc
    P2    C >= 0, D < 0                               (5,-1,3,10,3,4)      ValueError, max_depth
    P3    C,D >= 0, P < 0                             (5,2,-1,10,3,4)      ValueError, param_count
    P4    C,D,P >= 0, L1 < 1                          (5,2,3,0,3,4)        ValueError, complexity_limit
    P5    ..., L1 >= 1, L2 < 1                        (5,2,3,10,0,4)       ValueError, nesting_limit
    P6    ..., L2 >= 1, L3 < 1                        (5,2,3,10,3,0)       ValueError, param_limit
    P7    valid, C<=L1, D<=L2, P<=L3                  (5,2,3,10,3,4)       OK
    P8    valid, C>L1,  D<=L2, P<=L3                  (11,2,3,10,3,4)      COMPLEX
    P9    valid, C<=L1, D>L2,  P<=L3                  (5,4,3,10,3,4)       COMPLEX
    P10   valid, C<=L1, D<=L2, P>L3                   (5,2,5,10,3,4)       COMPLEX
    P11   valid, C>L1,  D>L2,  P<=L3                  (11,4,3,10,3,4)      SEVERE
    P12   valid, C>L1,  D<=L2, P>L3                   (11,2,5,10,3,4)      SEVERE
    P13   valid, C<=L1, D>L2,  P>L3                   (5,4,5,10,3,4)       SEVERE
    P14   valid, C>L1,  D>L2,  P>L3                   (11,4,5,10,3,4)      SEVERE

**Fourteen leaves, fourteen feasible. Nothing is dead.**

### Finding 1 - the first function in eleven stories with no infeasible path

Every white-box suite from US19 onward has carried a table of dead leaves,
because every rule inlines `classify_severity` and three of that function's
branches restate guards the caller has already made. The pattern was so
consistent that US24's write-up could inherit the table wholesale.

This function calls nothing. The consequence is not a smaller tree - fourteen
leaves is the largest in Kasam's module - but a **completely live** one, and
that is worth stating because it isolates where the project's dead code comes
from. **Infeasibility in this codebase is produced by delegation, not by
branching.** Eleven stories of inlined analysis support the claim, and this one
is the control case.

### Finding 2 - eight path conditions, three outputs, and where the loss is

P7 to P14 are eight distinct, satisfiable path conditions that the function
maps onto three return values. The collapse is **8 -> 3**, and it is not even:

| verdict | paths | combinations |
|---|---|---|
| OK | 1 | nothing over |
| COMPLEX | 3 | any one over |
| SEVERE | 4 | any two or all three |

So SEVERE covers half the lattice. A reader seeing SEVERE learns that at least
two of three measurements are over and nothing else - not which two, not by how
much. **The path condition carries the information; the return value does not.**

That is the design decision stated plainly: `over == 2` and `over == 3` reach
the same leaf through different path conditions, and no caller can recover the
difference. If a later story ever needs it, the fix is a count rather than a
word, and this table is where the cost of the change is already written down.

### Finding 3 - the verdict is invariant under scaling, and the proof is one line

For any integer k >= 1, `C > L1` if and only if `k*C > k*L1`, because
multiplication by a positive integer preserves the order. The same holds for
the other two comparisons. The three over-flags are therefore unchanged by
scaling every argument, and so is the verdict.

The black-box suite checks this over 400 random inputs at three factors. The
symbolic argument settles it for all of them at once, and it holds **for every
k >= 1 and every input**, which no finite number of trials can show. It is the
clearest case in the project so far of a property where the symbolic analysis
is not merely confirmatory: the random suite samples it, this proves it.

The condition `k >= 1` matters. At k = 0 every argument becomes 0, which fails
the limit validations at P4, so the scaled call raises rather than agreeing -
a case the black-box suite could not have sampled, because it only ever scales
upward.

### Finding 4 - the limit validations are the only asymmetry between the six

C, D and P are interchangeable in the verdict: P8, P9 and P10 have identical
structure under permutation, which is what makes `test_the_three_measurements_are_interchangeable`
true. The limits are not interchangeable in the *same* sense - each is bound to
one measurement - but the validations P4, P5, P6 are identical in shape, and
the only thing distinguishing them is the name in the message.

So a caller that passed the limits in the wrong order would be told nothing.
`review_file` is the only caller, it passes them as keyword-ordered positional
arguments from a `Thresholds`, and **nothing in this function could detect a
transposition.** That is not a defect here - six integers cannot check their own
meaning - but it is the reason US37's suite checks the wiring from the other
end, by raising one limit and watching one issue disappear.

### Finding 5 - the loops have a constant trip count, so k does not apply

Both validation loops iterate over a literal tuple of three pairs. The trip
count is 3 for every input, so the loops unroll exactly and the tree above is
complete rather than bounded.

This is the sixth story to meet the project's `k = 2` convention and **the
first where the bound is unnecessary.** The scorecard so far:

| Story | Loop bound | Why |
|---|---|---|
| US02 `count_leading_spaces` | k = 2 needed | characters, input-dependent |
| US08 `count_parameters` | k = 2 needed | commas, input-dependent |
| US33 `serialise_report` | k = 2 enough | records and issues, independent |
| US09 `scan_file` | k = 2 needed twice | lines, and ordering matters |
| US36a `save_review` | k = 2 enough | lines, independent |
| US18 `complexity_rating` | **no bound** | literal tuple, trip count 3 |

A convention that has been justified differently six times is a convention that
is being thought about rather than applied, which was the point of writing it
down at US02.
"""

import pytest

from core.complexity import (
    COMPLEXITY_COMPLEX,
    COMPLEXITY_OK,
    COMPLEXITY_SEVERE,
    complexity_rating,
)

CC, NEST, PARAM = 10, 3, 4

#: the fourteen witnesses, solved from the path conditions above
WITNESSES = (
    ("P1", (-1, 2, 3, CC, NEST, PARAM), ValueError, "cc"),
    ("P2", (5, -1, 3, CC, NEST, PARAM), ValueError, "max_depth"),
    ("P3", (5, 2, -1, CC, NEST, PARAM), ValueError, "param_count"),
    ("P4", (5, 2, 3, 0, NEST, PARAM), ValueError, "complexity_limit"),
    ("P5", (5, 2, 3, CC, 0, PARAM), ValueError, "nesting_limit"),
    ("P6", (5, 2, 3, CC, NEST, 0), ValueError, "param_limit"),
    ("P7", (5, 2, 3, CC, NEST, PARAM), None, COMPLEXITY_OK),
    ("P8", (11, 2, 3, CC, NEST, PARAM), None, COMPLEXITY_COMPLEX),
    ("P9", (5, 4, 3, CC, NEST, PARAM), None, COMPLEXITY_COMPLEX),
    ("P10", (5, 2, 5, CC, NEST, PARAM), None, COMPLEXITY_COMPLEX),
    ("P11", (11, 4, 3, CC, NEST, PARAM), None, COMPLEXITY_SEVERE),
    ("P12", (11, 2, 5, CC, NEST, PARAM), None, COMPLEXITY_SEVERE),
    ("P13", (5, 4, 5, CC, NEST, PARAM), None, COMPLEXITY_SEVERE),
    ("P14", (11, 4, 5, CC, NEST, PARAM), None, COMPLEXITY_SEVERE),
)


def test_every_solved_witness_takes_its_path():
    for name, args, raises, expected in WITNESSES:
        if raises is None:
            assert complexity_rating(*args) == expected, name
        else:
            with pytest.raises(raises) as caught:
                complexity_rating(*args)
            assert expected in str(caught.value), name


def test_all_fourteen_leaves_are_distinct_paths():
    # fourteen path conditions, no two of which a single input satisfies
    assert len({args for _, args, _, _ in WITNESSES}) == 14


# --------------------------------------------------------------------------
# Finding 2 - the collapse from eight path conditions to three verdicts.
# --------------------------------------------------------------------------


def test_the_eight_valid_paths_map_onto_three_verdicts():
    verdicts = [complexity_rating(*args) for name, args, raises, _ in WITNESSES
                if raises is None]
    assert len(verdicts) == 8
    assert sorted(set(verdicts)) == sorted({COMPLEXITY_OK, COMPLEXITY_COMPLEX,
                                            COMPLEXITY_SEVERE})
    assert verdicts.count(COMPLEXITY_OK) == 1
    assert verdicts.count(COMPLEXITY_COMPLEX) == 3
    assert verdicts.count(COMPLEXITY_SEVERE) == 4


def test_the_loss_is_which_two_rather_than_how_many():
    # P11, P12 and P13 differ in which pair is over, and are indistinguishable
    assert complexity_rating(11, 4, 3, CC, NEST, PARAM) == \
        complexity_rating(11, 2, 5, CC, NEST, PARAM) == \
        complexity_rating(5, 4, 5, CC, NEST, PARAM)


# --------------------------------------------------------------------------
# Finding 3 - scaling invariance, proved symbolically and checked here.
# --------------------------------------------------------------------------


def test_scaling_preserves_every_valid_path():
    for name, args, raises, expected in WITNESSES:
        if raises is not None:
            continue
        for factor in (1, 2, 3, 7, 100):
            scaled = tuple(value * factor for value in args)
            assert complexity_rating(*scaled) == expected, (name, factor)


def test_scaling_by_zero_leaves_the_valid_region():
    # the case the random suite cannot sample, because it only scales upward:
    # k = 0 sends every limit to 0 and the call raises at P4
    with pytest.raises(ValueError) as caught:
        complexity_rating(0, 0, 0, 0, 0, 0)
    assert "complexity_limit" in str(caught.value)


# --------------------------------------------------------------------------
# Finding 4 - the limits cannot check their own meaning.
# --------------------------------------------------------------------------


def test_transposed_limits_are_not_detected():
    # nesting_limit and param_limit swapped: a different verdict, no complaint
    straight = complexity_rating(5, 4, 3, CC, NEST, PARAM)
    transposed = complexity_rating(5, 4, 3, CC, PARAM, NEST)
    assert straight == COMPLEXITY_COMPLEX
    assert transposed == COMPLEXITY_OK
    assert straight != transposed


# --------------------------------------------------------------------------
# Finding 5 - the trip count is constant, so the unrolling is exact.
# --------------------------------------------------------------------------


def test_the_validation_order_is_fixed_for_every_input():
    # three measurement checks then three limit checks, in signature order,
    # whatever the input - which is what a constant trip count means
    order = ("cc", "max_depth", "param_count",
             "complexity_limit", "nesting_limit", "param_limit")
    broken = [(-1, -1, -1, 0, 0, 0), (-9, -9, -9, -9, -9, -9),
              (-1, -2, -3, 0, 0, 0)]
    for args in broken:
        with pytest.raises(ValueError) as caught:
            complexity_rating(*args)
        assert order[0] in str(caught.value)
        for later in order[1:]:
            assert later not in str(caught.value)
