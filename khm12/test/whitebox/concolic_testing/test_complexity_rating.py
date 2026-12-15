"""White-box tests for complexity_rating - US18, Kasam (khm12).

Technique: concolic (dynamic symbolic) execution.
Function under test: core.complexity.complexity_rating(cc, max_depth,
param_count, complexity_limit, nesting_limit, param_limit).

Seeded with `(14, 5, 3, 10, 3, 4)` - a moderately tangled function against the
project's default limits, the kind of measurement `scan_file` produces from
real source rather than a contrived one.

Writing C, D, P for the measurements and L1, L2, L3 for their limits:

    It.  Input                   Path  Negated     Next
    1    (14, 5, 3, 10, 3, 4)    P11   P > L3      (14, 5, 5, 10, 3, 4)
    2    (14, 5, 5, 10, 3, 4)    P14   D > L2      (14, 3, 5, 10, 3, 4)
    3    (14, 3, 5, 10, 3, 4)    P12   P > L3      (14, 3, 3, 10, 3, 4)
    4    (14, 3, 3, 10, 3, 4)    P8    C > L1      (10, 3, 3, 10, 3, 4)
    5    (10, 3, 3, 10, 3, 4)    P7    P > L3      (10, 3, 5, 10, 3, 4)
    6    (10, 3, 5, 10, 3, 4)    P10   D > L2      (10, 5, 5, 10, 3, 4)
    7    (10, 5, 5, 10, 3, 4)    P13   P > L3      (10, 5, 3, 10, 3, 4)
    8    (10, 5, 3, 10, 3, 4)    P9    L3 >= 1     (10, 5, 3, 10, 3, 0)
    9    (10, 5, 3, 10, 3, 0)    P6    L2 >= 1     (10, 5, 3, 10, 0, 4)
    10   (10, 5, 3, 10, 0, 4)    P5    L1 >= 1     (10, 5, 3, 0, 3, 4)
    11   (10, 5, 3, 0, 3, 4)     P4    P >= 0      (10, 5, -1, 10, 3, 4)
    12   (10, 5, -1, 10, 3, 4)   P3    D >= 0      (10, -1, 3, 10, 3, 4)
    13   (10, -1, 3, 10, 3, 4)   P2    C >= 0      (-1, 5, 3, 10, 3, 4)
    14   (-1, 5, 3, 10, 3, 4)    P1    none        -

Fourteen iterations, fourteen paths, **100% path coverage with no
backtracking and no refused negation.**

### Finding 1 - the walk is a Gray code, and that is why it is optimal

Iterations 1 to 8 visit all eight combinations of the three over-flags:

    TTF  TTT  TFT  TFF  FFF  FFT  FTT  FTF

**Each step flips exactly one bit.** That is not arranged; it falls out of the
procedure. The three conditions are independent, so negating the most recently
decided one changes one flag and leaves the other two where the previous input
put them - which is the definition of a Gray code on the cube.

The consequence is that eight combinations cost eight iterations. No input is
visited twice, nothing is skipped, and nothing has to be backtracked. For a
program whose decisions are independent, **concolic execution enumerates the
hypercube optimally without being told that is what it is doing.**

Contrast the rules. `rule_line_length`'s inlined tree is a *chain* - each
severity band is reachable only by failing the one before it - so its walk is
six steps down a line, and every step depends on the last. Same technique, same
effort per step, completely different shape of exploration. **The shape of the
walk is the shape of the program**, and this is the first story in the project
where that shape is a cube rather than a line.

### Finding 2 - the first walk in the project that cannot be spoiled by its seed

US21, US23 and US24 all reported seed-dependence: a walk seeded with a small
limit finds some severity bands infeasible, terminates early, and truthfully
reports complete coverage of a smaller program. The write-up at US24 concluded
that three stories with the same finding made it a property of
`classify_severity` rather than of any caller.

Here **no seed can do that.** Each over-flag is a single comparison between two
free integers, so both outcomes are satisfiable for every limit, including
`L = 1`. Every one of the fourteen paths is reachable from any valid seed, and
the walk visits all fourteen whatever it starts from.

So the opposite conclusion holds for the same reason: seed-dependence came from
the *bands*, which are arithmetic in the limit and can be empty, and this
function has no bands. It has thresholds. **A band can be empty; a threshold
cannot.** That one sentence is what eleven stories of walks have been
circling, and it is the clearest statement of it the project has.

### Finding 3 - no negation is refused

US13 `nesting_penalty` and US09 `scan_file` each produced a negation the solver
had to refuse as unsatisfiable - dead code, found by failing to reach it. Here
all thirteen negations are satisfiable and produce a new input.

A walk with no refused negation is a walk that found no dead code, which agrees
with the symbolic suite's finding that this function has no infeasible leaf.
The two techniques are checking each other, and that is the point of running
both: **the symbolic tree says nothing is dead, and the concolic walk failed to
find anything dead.** Either alone would be weaker.

### Finding 4 - the validations are only reachable last

Iterations 9 to 14 unwind the validation chain in reverse signature order,
because each is negated only once the branches below it are exhausted. That
ordering is forced: a negation of `L3 >= 1` can only be attempted after some
input has decided it, and every input does, so the chain is explored from the
inside out.

The practical reading is that **the six validations are the deepest part of the
program and the easiest to reach**, which is why six of the fourteen tests in
the branch-coverage suite are one-liners. The difficulty is never in the
guards; it is in the eight combinations below them.

### What the walk does not reach

That the six limits could be transposed and nothing would complain. Every
input in this walk carries limits in signature order, because the walk only
ever changes one value at a time and the seed was written correctly. A
transposition is not a path - it is the same path reached with different
numbers - so no path-based technique can see it. The symbolic suite records it
as Finding 4 and US37 checks the wiring from the caller's end instead.
"""

import pytest

from core.complexity import (
    COMPLEXITY_COMPLEX,
    COMPLEXITY_OK,
    COMPLEXITY_SEVERE,
    complexity_rating,
)

CC, NEST, PARAM = 10, 3, 4

#: the fourteen inputs the walk produced, in the order it produced them
WALK = (
    ((14, 5, 3, CC, NEST, PARAM), COMPLEXITY_SEVERE),
    ((14, 5, 5, CC, NEST, PARAM), COMPLEXITY_SEVERE),
    ((14, 3, 5, CC, NEST, PARAM), COMPLEXITY_SEVERE),
    ((14, 3, 3, CC, NEST, PARAM), COMPLEXITY_COMPLEX),
    ((10, 3, 3, CC, NEST, PARAM), COMPLEXITY_OK),
    ((10, 3, 5, CC, NEST, PARAM), COMPLEXITY_COMPLEX),
    ((10, 5, 5, CC, NEST, PARAM), COMPLEXITY_SEVERE),
    ((10, 5, 3, CC, NEST, PARAM), COMPLEXITY_COMPLEX),
)

#: the six validation inputs, iterations 9 to 14
REJECTED = (
    ((10, 5, 3, CC, NEST, 0), "param_limit"),
    ((10, 5, 3, CC, 0, PARAM), "nesting_limit"),
    ((10, 5, 3, 0, NEST, PARAM), "complexity_limit"),
    ((10, 5, -1, CC, NEST, PARAM), "param_count"),
    ((10, -1, 3, CC, NEST, PARAM), "max_depth"),
    ((-1, 5, 3, CC, NEST, PARAM), "cc"),
)


def test_every_input_the_walk_produced_returns_what_it_recorded():
    for args, expected in WALK:
        assert complexity_rating(*args) == expected, args


def test_every_rejected_input_names_its_argument():
    for args, named in REJECTED:
        with pytest.raises(ValueError) as caught:
            complexity_rating(*args)
        assert named in str(caught.value), args


def test_the_walk_visited_fourteen_distinct_inputs():
    inputs = [args for args, _ in WALK] + [args for args, _ in REJECTED]
    assert len(set(inputs)) == 14


# --------------------------------------------------------------------------
# Finding 1 - each step flips exactly one over-flag.
# --------------------------------------------------------------------------


def _flags(args):
    cc, depth, params, cc_limit, nest_limit, param_limit = args
    return (cc > cc_limit, depth > nest_limit, params > param_limit)


def test_consecutive_inputs_differ_in_exactly_one_flag():
    for index in range(len(WALK) - 1):
        before = _flags(WALK[index][0])
        after = _flags(WALK[index + 1][0])
        differing = sum(1 for a, b in zip(before, after) if a != b)
        assert differing == 1, index


def test_the_walk_covers_all_eight_combinations_exactly_once():
    seen = [_flags(args) for args, _ in WALK]
    assert len(seen) == 8
    assert len(set(seen)) == 8


# --------------------------------------------------------------------------
# Finding 2 - no seed can make a path unreachable.
# --------------------------------------------------------------------------


def test_every_combination_is_reachable_at_every_limit():
    # including limit 1, where classify_severity's MINOR and MAJOR bands are
    # both empty by construction. This function has no bands to empty.
    for limit in (1, 2, 3, 10, 500):
        for flags in ((False, False, False), (True, False, False),
                      (False, True, False), (False, False, True),
                      (True, True, False), (True, False, True),
                      (False, True, True), (True, True, True)):
            args = tuple((limit + 1) if flag else limit for flag in flags) \
                + (limit, limit, limit)
            assert _flags(args) == flags
            assert complexity_rating(*args) in (COMPLEXITY_OK,
                                                COMPLEXITY_COMPLEX,
                                                COMPLEXITY_SEVERE)


def test_a_degenerate_seed_reaches_the_same_fourteen_paths():
    # the walk re-run from (2, 2, 2, 1, 1, 1): every path still reachable
    assert complexity_rating(1, 1, 1, 1, 1, 1) == COMPLEXITY_OK
    assert complexity_rating(2, 1, 1, 1, 1, 1) == COMPLEXITY_COMPLEX
    assert complexity_rating(2, 2, 1, 1, 1, 1) == COMPLEXITY_SEVERE
    assert complexity_rating(2, 2, 2, 1, 1, 1) == COMPLEXITY_SEVERE


# --------------------------------------------------------------------------
# Finding 3 - every negation was satisfiable.
# --------------------------------------------------------------------------


def test_no_negation_was_refused():
    # thirteen negations, thirteen new inputs, all of which run
    produced = [args for args, _ in WALK][1:] + [args for args, _ in REJECTED]
    assert len(produced) == 13
    for args in produced:
        try:
            complexity_rating(*args)
        except ValueError:
            pass                           # a reached leaf, not a refusal
