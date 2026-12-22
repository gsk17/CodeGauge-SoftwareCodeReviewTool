"""White-box tests for trend_direction - US32, Harshita (hcg22).

Technique: concolic (dynamic symbolic) execution.
Function under test: core.history.trend_direction(scores).

Seeded with `[62, 70, 81]` - three improving reviews of one file, which is
what a history looks like when someone is acting on the tool's findings.

    It.  Input              Path  Negated              Next
    1    [62, 70, 81]       P4    L > F                [62, 70, 62]
    2    [62, 70, 62]       P7    every m is steady    [62, 90, 62]
    3    [62, 90, 62]       P6    L = F                [81, 70, 62]
    4    [81, 70, 62]       P5    n >= 2               [62]
    5    [62]               P3    n = 1                []
    6    []                 P2    n = 0                [50, 101]
    7    [50, 101]          P1    none                 -

Seven iterations, seven paths, **100% path coverage, no backtracking, no
refused negation.**

### Finding 1 - the solver's output is a sequence, and the walk shortens it

US36b's walk asked for files and US39's for dialogues; this one asks for
**histories**. Like those, the input is a sequence rather than a tuple, and
like US36b's the walk shrinks rather than grows: iterations 4 to 6 go from
three elements to two, to one, to none, because the shortest sequence
satisfying each new prefix is the easiest one to write down.

**Four kinds of solver output across the project now** - a tuple of integers,
a document, a dialogue, and a sequence of measurements. The technique never
changed; what counts as an input kept changing, and the write-ups have tracked
it each time.

### Finding 2 - iteration 2 is the only negation that needed the middle

Negating `L > F` at iteration 1 changes the last element and nothing else.
Negating `L = F` at iteration 3 changes it back. Those are edits to one
position.

Iteration 2 is different: the path condition is **universal** - every middle
score is within 10 of the ends - and negating a universal needs an existential
witness, so the solver has to choose a *position* as well as a value. It picked
the only middle position there was.

With a longer seed it would have had a choice, and any choice works. **A
negated universal has many witnesses and a negated comparison has one**, which
is the clearest instance in the project of the shape of a path condition
deciding how much freedom the solver has.

### Finding 3 - two leaves the walk could not have reached by editing one element

P2 and P3 are reached by **deleting** elements, not by changing them. No
assignment to any position of `[81, 70, 62]` produces an empty list or a
one-element list, so iterations 5 and 6 change the length rather than the
contents.

That is the same structural point US36b made about prefixes - a path condition
over a sequence constrains the whole sequence - arriving here from the other
direction. There it forced the walk to rewrite earlier lines; here it forces
the walk to change how many there are.

### Finding 4 - the walk never produced a two-element history, and that matters

Every input above has three elements, one, or none. **A two-element history is
the one case where P6 is unreachable** - the middle is empty, so a level pair
is always FLAT - and the walk never generated one, because nothing in the
chain of negations required it.

So the walk achieved complete *path* coverage while missing a documented
reachability result. The symbolic suite states it and the black-box suite pins
it. **Path coverage is not case coverage**, and this is the project's cleanest
example: seven of seven paths, and a case the technique had no reason to find.

### What the walk does not reach

That nothing calls this function. Every history here is supplied by a test;
`load_history` returns reports and nobody extracts their scores into a list for
this function to read. A walk explores what it is handed.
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

#: the six valid inputs the walk produced, in order
WALK = (
    ([62, 70, 81], RISING),
    ([62, 70, 62], FLAT),
    ([62, 90, 62], VOLATILE),
    ([81, 70, 62], FALLING),
    ([62], SINGLE),
    ([], NO_DATA),
)

#: iteration 7
REJECTED = [50, 101]


def test_every_input_the_walk_produced_returns_what_it_recorded():
    for scores, expected in WALK:
        assert trend_direction(scores) == expected, scores


def test_the_last_iteration_is_rejected():
    with pytest.raises(ValueError) as caught:
        trend_direction(REJECTED)
    assert "score" in str(caught.value)


def test_the_walk_reached_every_leaf():
    assert {expected for _, expected in WALK} == {
        RISING, FALLING, FLAT, VOLATILE, SINGLE, NO_DATA}


def test_the_walk_visited_seven_distinct_inputs():
    seen = [tuple(scores) for scores, _ in WALK] + [tuple(REJECTED)]
    assert len(set(seen)) == 7


# --------------------------------------------------------------------------
# Finding 1 - the walk shortens the sequence.
# --------------------------------------------------------------------------


def test_the_sequence_shortens_across_the_last_three_iterations():
    lengths = [len(scores) for scores, _ in WALK]
    assert lengths == [3, 3, 3, 3, 1, 0]
    assert lengths[3] > lengths[4] > lengths[5]


def test_the_first_three_negations_changed_one_element_each():
    first, second, third = WALK[0][0], WALK[1][0], WALK[2][0]
    assert sum(1 for a, b in zip(first, second) if a != b) == 1
    assert sum(1 for a, b in zip(second, third) if a != b) == 1


# --------------------------------------------------------------------------
# Finding 2 - negating a universal needs a position as well as a value.
# --------------------------------------------------------------------------


def test_any_middle_position_is_a_valid_witness():
    # with a longer history the solver could have picked any of them
    for position in range(0, 4):
        middle = [62, 62, 62, 62]
        middle[position] = 90
        assert trend_direction([62] + middle + [62]) == VOLATILE


def test_the_smallest_witness_for_the_negated_universal():
    assert trend_direction([62, 62 + LARGE_CHANGE, 62]) == FLAT
    assert trend_direction([62, 62 + LARGE_CHANGE + 1, 62]) == VOLATILE


def test_negating_a_comparison_has_one_witness_shape():
    # the last element alone decides P4 and P5
    assert trend_direction([62, 70, 63]) == RISING
    assert trend_direction([62, 70, 61]) == FALLING
    assert trend_direction([62, 70, 62]) == FLAT


# --------------------------------------------------------------------------
# Finding 3 - two leaves need a shorter list, not a different one.
# --------------------------------------------------------------------------


def test_no_assignment_to_a_three_element_history_reaches_single_or_no_data():
    for first in (0, 50, 100):
        for middle in (0, 50, 100):
            for last in (0, 50, 100):
                answer = trend_direction([first, middle, last])
                assert answer not in (SINGLE, NO_DATA)


def test_those_two_leaves_need_a_length_change():
    assert trend_direction([62]) == SINGLE
    assert trend_direction([]) == NO_DATA


# --------------------------------------------------------------------------
# Finding 4 - the case the walk had no reason to generate.
# --------------------------------------------------------------------------


def test_the_walk_produced_no_two_element_history():
    assert all(len(scores) != 2 for scores, _ in WALK)


def test_the_case_it_missed_is_real():
    # a level pair is always FLAT, because the middle is empty
    for score in (0, 50, 100):
        assert trend_direction([score, score]) == FLAT
    assert trend_direction([50, 90, 50]) == VOLATILE


def test_path_coverage_was_complete_anyway():
    reached = {trend_direction(scores) for scores, _ in WALK}
    assert len(reached) == 6
    with pytest.raises(ValueError):
        trend_direction(REJECTED)
