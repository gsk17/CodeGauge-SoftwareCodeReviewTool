"""White-box tests for trend_direction - US32, Harshita (hcg22).

Technique: symbolic execution.
Function under test: core.history.trend_direction(scores).

**Symbolic inputs.** A symbolic sequence S of symbolic integers. Writing n for
its length, F for S[0], L for S[-1] and M for the multiset S[1:-1]:

    Path  Path condition                              Witness          Returns
    P1    some s in S has s < 0 or s > 100            [50, 101]        ValueError
    P2    all valid, n = 0                            []               NO_DATA
    P3    all valid, n = 1                            [62]             SINGLE
    P4    all valid, n >= 2, L > F                    [62, 70, 81]     RISING
    P5    all valid, n >= 2, L < F                    [81, 70, 62]     FALLING
    P6    L = F, some m in M has |m - F| > 10         [62, 90, 62]     VOLATILE
    P7    L = F, every m in M has |m - F| <= 10       [62, 62, 62]     FLAT

**Seven leaves, seven feasible.** No callee, so nothing is excluded by a
caller's guard - the fourth function in the project of which that is true,
after US18, US06 and US16, all three of them written in this cycle.

### Finding 1 - the only function in the project whose answer depends on a set rather than a value

Every other graded function in this project reads a fixed number of integers.
This one reads a sequence of unknown length, and **two of its seven path
conditions quantify over that sequence**: P6 is existential ("some middle score
swings") and P7 universal ("every middle score is steady").

That changes what a witness is. For P1 to P5 a witness is a short list and the
condition is a comparison; for P6 and P7 the witness must establish something
about *all* the elements, and no single input proves P7 in general - only that
P7 holds for that input.

The suite handles it the way the technique allows: exhaustively over a bounded
domain. Every three-element history with equal ends and middle scores from 0 to
100 is enumerated below - 101 inputs - and each is checked against the
quantifier directly. **Bounded exhaustion is the honest substitute for a proof
when the path condition has a quantifier in it**, and this is the only place in
the project that needed one.

### Finding 2 - P6 is empty for n = 2, and so VOLATILE needs three reviews

`M` is `S[1:-1]`, which is empty when n is 2. An existential over an empty set
is false, so P6 is unreachable and P7 is vacuously true: **a two-review history
with equal scores is always FLAT.**

That is a reachability result rather than a defect - two reviews have nothing
between them to be volatile about - and it is invisible to the black-box suite,
which has no case that turns on it.

### Finding 3 - the reversal symmetry, proved from the path conditions

Reversing S exchanges F and L and leaves M unchanged as a set. So:

| Path | Under reversal |
|---|---|
| P4 `L > F` | becomes `F > L`, which is P5 |
| P5 | becomes P4 |
| P6 `L = F` and some m swings | `L = F` still, M unchanged: P6 |
| P7 | P7 |

**RISING and FALLING swap; the other five leaves are fixed points.** The random
suite checks this over 300 generated histories; the argument settles it for
every history, and it would fail immediately for an implementation comparing
consecutive scores or fitting a slope rather than reading the two ends.

### Finding 4 - validation quantifies over the whole sequence, and that is a cost

P1's condition is "some score is out of range", checked over every element
before any other decision is reached. So the function is O(n) even when the
answer depends on three elements, and a thousand-entry history with one bad
score raises rather than answering.

The alternative - validate only F, L and the elements the loop actually reads -
would be faster and would let a partially corrupt history produce a plausible
answer. **For a function whose input comes from a file `load_history` may have
recovered in part, checking everything is the right call**, and it is the same
instinct that made `parse_record_line` reject a line rather than guess at it.

### Finding 5 - nothing calls it

`trend_direction` has no caller in `core/`, `cli/` or `model/`. The menu's
option 3 lists a history and does not describe it, and nothing else reads a
sequence of scores.

The same is true of US06 and US16, the other two stories reinstated in this
cycle: three functions written to fill gaps the model and the menu have always
had, and three fields and one display that nothing yet fills. One short
integration commit closes all three, and the review's action list carries it.
"""

import pytest

from core.history import (
    FALLING,
    FLAT,
    LARGE_CHANGE,
    NO_DATA,
    RISING,
    SINGLE,
    VOLATILE,
    trend_direction,
)

WITNESSES = (
    ("P1", [50, 101], ValueError, "score"),
    ("P2", [], None, NO_DATA),
    ("P3", [62], None, SINGLE),
    ("P4", [62, 70, 81], None, RISING),
    ("P5", [81, 70, 62], None, FALLING),
    ("P6", [62, 90, 62], None, VOLATILE),
    ("P7", [62, 62, 62], None, FLAT),
)

MIRROR = {RISING: FALLING, FALLING: RISING, FLAT: FLAT, VOLATILE: VOLATILE,
          SINGLE: SINGLE, NO_DATA: NO_DATA}


def test_every_witness_takes_its_path():
    for name, scores, raises, expected in WITNESSES:
        if raises is None:
            assert trend_direction(scores) == expected, name
        else:
            with pytest.raises(raises) as caught:
                trend_direction(scores)
            assert expected in str(caught.value), name


# --------------------------------------------------------------------------
# Finding 1 - the two quantified conditions, over a bounded domain.
# --------------------------------------------------------------------------


def test_the_existential_condition_exhaustively_at_three_elements():
    first = 50
    for middle in range(0, 101):
        scores = [first, middle, first]
        swings = abs(middle - first) > LARGE_CHANGE
        expected = VOLATILE if swings else FLAT
        assert trend_direction(scores) == expected, middle


def test_the_universal_condition_needs_every_element_to_be_steady():
    first = 50
    for position in range(0, 4):
        middle = [52, 48, 55, 45]
        assert trend_direction([first] + middle + [first]) == FLAT
        middle[position] = 90                   # one element breaks it
        assert trend_direction([first] + middle + [first]) == VOLATILE


def test_the_quantifiers_are_over_the_middle_only():
    # the ends can be any distance apart without making it volatile
    assert trend_direction([0, 100]) == RISING
    assert trend_direction([100, 0]) == FALLING


# --------------------------------------------------------------------------
# Finding 2 - P6 is empty at two elements.
# --------------------------------------------------------------------------


def test_p6_is_unreachable_for_every_two_element_history():
    for score in range(0, 101):
        assert trend_direction([score, score]) == FLAT


def test_p6_becomes_reachable_at_three():
    assert trend_direction([50, 50, 50]) == FLAT
    assert trend_direction([50, 90, 50]) == VOLATILE


def test_the_shortest_volatile_history_is_three_long():
    volatile = [scores for scores in ([50, 50], [50, 90, 50])
                if trend_direction(scores) == VOLATILE]
    assert len(volatile) == 1
    assert len(volatile[0]) == 3


# --------------------------------------------------------------------------
# Finding 3 - reversal, path by path.
# --------------------------------------------------------------------------


def test_reversal_exchanges_p4_and_p5():
    assert trend_direction([62, 70, 81]) == RISING
    assert trend_direction([81, 70, 62]) == FALLING


def test_reversal_fixes_the_other_five_leaves():
    for scores in ([], [62], [62, 62, 62], [62, 90, 62]):
        assert trend_direction(list(reversed(scores))) == \
            MIRROR[trend_direction(scores)]


def test_reversal_over_every_witness():
    for name, scores, raises, expected in WITNESSES:
        if raises is not None:
            with pytest.raises(ValueError):
                trend_direction(list(reversed(scores)))
            continue
        assert trend_direction(list(reversed(scores))) == MIRROR[expected], name


def test_reversal_exhaustively_at_three_elements():
    for first in (0, 25, 50, 100):
        for middle in range(0, 101, 7):
            for last in (0, 25, 50, 100):
                scores = [first, middle, last]
                assert trend_direction(list(reversed(scores))) == \
                    MIRROR[trend_direction(scores)]


# --------------------------------------------------------------------------
# Finding 4 - validation is over the whole sequence.
# --------------------------------------------------------------------------


def test_a_bad_score_anywhere_raises_before_any_answer():
    for position in range(0, 6):
        scores = [50] * 6
        scores[position] = 101
        with pytest.raises(ValueError):
            trend_direction(scores)


def test_a_bad_score_the_answer_would_never_have_read():
    # the ends decide RISING; the bad score is in the middle and still raises
    with pytest.raises(ValueError):
        trend_direction([10, 900, 90])


def test_a_long_valid_history_is_accepted():
    assert trend_direction([50] * 1000) == FLAT


# --------------------------------------------------------------------------
# Finding 5 - nothing calls it.
# --------------------------------------------------------------------------


def test_no_module_in_the_runtime_calls_this_function():
    import os

    callers = []
    for folder in ("core", "cli", "model"):
        for name in os.listdir(folder):
            if name.endswith(".py") and name != "history.py":
                source = open(os.path.join(folder, name), encoding="utf-8").read()
                if "trend_direction(" in source:
                    callers.append(name)
    assert callers == []
