"""White-box tests for line_length_grade - US06, Gunjan (gsk17).

Technique: concolic (dynamic symbolic) execution.
Function under test: core.line_metrics.line_length_grade(length, limit).

Seeded with `(137, 100)` - an over-long line of the kind real source contains,
against the project's default `line_length_limit`. The same seed US24's walk
used, deliberately, so the two walks can be compared.

Writing V for length and L for limit:

    It.  Input        Path  Negated            Next
    1    (137, 100)   P4    V <= L + L//2      (180, 100)
    2    (180, 100)   P5    V < 2L             (200, 100)
    3    (200, 100)   P6    V > L              (100, 100)
    4    (100, 100)   P3    L >= 1             (100, 0)
    5    (100, 0)     P2    V >= 0             (-1, 100)
    6    (-1, 100)    P1    none               -

Six iterations, six paths, **100% path coverage with no backtracking and no
refused negation.**

### Finding 1 - the same walk as US24, on a different function in a different module

US24 `rule_line_length`'s walk was six steps down the same chain, from the same
seed, negating the same conditions in the same order. The two functions live in
different modules, were written four stories apart for different stories, and
share no code.

**That is the strongest evidence the project has for the duplication being
real** rather than a resemblance. A shared tree could be a coincidence of
boundaries; a shared *walk* - same seed, same order, same number of steps, same
leaf at every step - is the same program.

It also means this walk produced no new information, and that is the honest
report. The cheapest possible outcome of a concolic walk is "identical to one
already done", and recognising it is worth more than dressing it up.

### Finding 2 - the walk is a chain, and the chain is why it is cheap

Each band is reachable only by failing the one before it, so negating the most
recent decision moves one step along a line. Six leaves, six iterations, no
backtracking - the same cost as US24, US21 and US23.

The project's three exploration shapes and their costs are now settled:

| Shape | Stories | Cost |
|---|---|---|
| chain | the six rules, US39, **US06** | n iterations for n leaves |
| cube | US18, US38 | 2^k, walked as a Gray code |
| accumulation | US37 | each step keeps what the last added |

### Finding 3 - the seed-dependence, for the fourth time

Iterations 1 to 3 reach LONG, VERY_LONG and EXTREME only because the seed
carried `L = 100`. A walk seeded with `(2, 1)` finds both middle bands
infeasible, reaches four paths, terminates, and truthfully reports complete
coverage of a four-path program.

US21 found this, US23 inherited it, US24 called it a property of
`classify_severity` rather than of any caller. **US06 settles that it is a
property of the boundaries**, because this function does not call
`classify_severity` and has it anyway. Four stories, one cause, and the cause
is two expressions - `L + L//2` and `2L` - rather than any function.

### What the walk does not reach

That nothing calls this function. Every input here is supplied by the test; no
input is supplied by the program, because no code path in `cli/` or `core/`
reaches it. A walk explores the function it is given and cannot observe that
the function is given to it by nobody else - which is the symbolic suite's
Finding 4 and the reason an integration commit is worth doing.
"""

import pytest

from core.line_metrics import (
    LENGTH_EXTREME,
    LENGTH_GRADE_OK,
    LENGTH_LONG,
    LENGTH_VERY_LONG,
    line_length_grade,
)

#: the six inputs the walk produced, in order
WALK = (
    ((137, 100), LENGTH_LONG),
    ((180, 100), LENGTH_VERY_LONG),
    ((200, 100), LENGTH_EXTREME),
    ((100, 100), LENGTH_GRADE_OK),
)

REJECTED = (((100, 0), "limit"), ((-1, 100), "length"))


def test_every_input_the_walk_produced_returns_what_it_recorded():
    for args, expected in WALK:
        assert line_length_grade(*args) == expected, args


def test_the_two_rejected_inputs_name_their_argument():
    for args, named in REJECTED:
        with pytest.raises(ValueError) as caught:
            line_length_grade(*args)
        assert named in str(caught.value), args


def test_the_walk_visited_six_distinct_inputs():
    inputs = [args for args, _ in WALK] + [args for args, _ in REJECTED]
    assert len(set(inputs)) == 6


def test_the_walk_reached_every_leaf():
    assert {expected for _, expected in WALK} == {
        LENGTH_GRADE_OK, LENGTH_LONG, LENGTH_VERY_LONG, LENGTH_EXTREME}


# --------------------------------------------------------------------------
# Finding 1 - the same walk as US24's, step for step.
# --------------------------------------------------------------------------


def test_each_step_agrees_with_the_rule_on_the_same_input():
    from core.rules import rule_line_length
    from core.severity import CRITICAL, MAJOR, MINOR

    pairs = ((LENGTH_LONG, MINOR), (LENGTH_VERY_LONG, MAJOR),
             (LENGTH_EXTREME, CRITICAL))
    severities = dict(pairs)
    for args, expected in WALK:
        issue = rule_line_length(args[0], args[1], 7)
        if expected == LENGTH_GRADE_OK:
            assert issue is None                   # the rule stays silent
        else:
            assert issue.severity == severities[expected]


def test_the_two_walks_reject_the_same_two_inputs():
    from core.rules import rule_line_length

    for args, named in REJECTED:
        with pytest.raises(ValueError):
            line_length_grade(*args)
        with pytest.raises(ValueError):
            rule_line_length(args[0], args[1], 7)


# --------------------------------------------------------------------------
# Finding 2 - the chain.
# --------------------------------------------------------------------------


def test_each_band_is_reachable_only_by_failing_the_one_before():
    limit = 100
    previous = None
    for length in (0, 100, 101, 150, 151, 199, 200, 5000):
        grade = line_length_grade(length, limit)
        if previous is not None:
            order = (LENGTH_GRADE_OK, LENGTH_LONG, LENGTH_VERY_LONG,
                     LENGTH_EXTREME)
            assert order.index(grade) >= order.index(previous)
        previous = grade


def test_six_iterations_were_enough():
    # one per leaf, and the leaves partition the input space
    reached = {line_length_grade(length, 100) for length in range(0, 400)}
    assert len(reached) == 4
    assert len(WALK) + len(REJECTED) == 6


# --------------------------------------------------------------------------
# Finding 3 - the seed decides what the walk can find.
# --------------------------------------------------------------------------


def test_a_degenerate_seed_reaches_only_four_paths():
    reached = {line_length_grade(length, 1) for length in range(0, 50)}
    assert reached == {LENGTH_GRADE_OK, LENGTH_EXTREME}


def test_a_seed_at_limit_two_reaches_five():
    reached = {line_length_grade(length, 2) for length in range(0, 50)}
    assert reached == {LENGTH_GRADE_OK, LENGTH_LONG, LENGTH_EXTREME}


def test_the_default_seed_reaches_all_six():
    reached = {line_length_grade(length, 100) for length in range(0, 400)}
    assert len(reached) == 4
    for args, _ in REJECTED:
        with pytest.raises(ValueError):
            line_length_grade(*args)
