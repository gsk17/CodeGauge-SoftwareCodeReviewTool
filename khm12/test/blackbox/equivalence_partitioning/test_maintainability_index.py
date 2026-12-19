"""Black-box tests for maintainability_index - US16, Kasam (khm12).

Technique: equivalence partitioning with boundary value analysis.
Function under test: core.complexity.maintainability_index(cc, loc,
comment_ratio_percent).

Reinstated from the product backlog after the 6 December re-cut dropped it. It
is Kasam's ninth function, and `FunctionRecord.maintainability` has carried the
field since Sprint 0 waiting for it.

    index = 100 - 2 * cc - loc // 5 + comment_ratio_percent // 2,
            clamped to 0 .. 100

    R1  an ordinary function      (5, 50, 20)    -> 90
    R2  a tiny well-documented one (1, 5, 20)    -> 100, clamped high
    R3  a large tangled one       (30, 200, 0)   -> 0
    R4  nothing but comments      (0, 0, 100)    -> 100, clamped high
    R5  an empty function         (1, 0, 0)      -> 98
    R6  a negative argument                      -> ValueError
    R7  a ratio above 100                        -> ValueError

### The first function in this module that weighs rather than counts

Every other function Kasam has written answers one question about one
measurement: how many decision points, how deep, how many parameters, how long.
This one **trades three measurements against each other**, and the trade is
visible in the coefficients rather than hidden in a table:

| Term | Weight | What it says |
|---|---|---|
| `2 * cc` | 2 points per decision | complexity is the most expensive thing a function can have |
| `loc // 5` | 1 point per 5 lines | length matters, at a fifth of the rate |
| `ratio // 2` | 1 point per 2% | documentation earns back, at half rate |

A function with complexity 10 and 50 lines loses 30 points and can recover at
most 50 by being entirely comments. **Documentation can offset complexity but
never fully outrun it**, which is the single opinion this function expresses
and the reason it is a story rather than a formula in a report.

### Both clamps are reachable, and they are not symmetric

The high clamp is reached easily - R2 scores 107 before clamping - because the
documentation term is unbounded above at 50 while the penalties start from 100.
The low clamp needs a genuinely bad function: 30 decision points and 200 lines
reaches exactly 0 without clamping, and anything worse is clamped.

**R3 sits exactly on the floor rather than below it.** That is the input that
tells a reading of "clamp to 0" apart from one that only applies when the value
is negative, and both are correct here - which is why the suite also carries an
input that goes genuinely negative.

### Flooring, twice, in the same expression

`loc // 5` and `ratio // 2` both floor, and they floor in opposite directions
for the reader: flooring the penalty is generous to the function, and flooring
the credit is harsh. The project's other derived measures floor on the argument
that a measure must never overstate what it measured; here the two uses cancel
rather than agree, and the tests pin both so that neither can be changed by
accident.
"""

import pytest

from core.complexity import MAX_MAINTAINABILITY, MIN_MAINTAINABILITY, maintainability_index


def test_r1_an_ordinary_function():
    assert maintainability_index(5, 50, 20) == 90          # 100 - 10 - 10 + 10


def test_r2_a_small_well_documented_function_is_clamped_high():
    assert maintainability_index(1, 5, 20) == 100          # 107 before clamping


def test_r3_a_large_tangled_function_reaches_zero():
    assert maintainability_index(30, 200, 0) == 0          # exactly 0


def test_r4_nothing_but_comments_is_clamped_high():
    assert maintainability_index(0, 0, 100) == 100         # 150 before clamping


def test_r5_an_empty_function():
    assert maintainability_index(1, 0, 0) == 98


def test_r6_a_negative_argument_is_rejected():
    for args, named in (((-1, 10, 10), "cc"), ((5, -1, 10), "loc"),
                        ((5, 10, -1), "comment_ratio_percent")):
        with pytest.raises(ValueError) as caught:
            maintainability_index(args[0], args[1], args[2])
        assert named in str(caught.value)


def test_r7_a_ratio_above_one_hundred_is_rejected():
    with pytest.raises(ValueError) as caught:
        maintainability_index(1, 1, 101)
    assert "comment_ratio_percent" in str(caught.value)


# --------------------------------------------------------------------------
# The two clamps.
# --------------------------------------------------------------------------


def test_the_result_is_never_above_one_hundred():
    assert maintainability_index(0, 0, 100) == MAX_MAINTAINABILITY
    assert maintainability_index(0, 0, 0) == MAX_MAINTAINABILITY


def test_the_result_is_never_below_zero():
    assert maintainability_index(100, 1000, 0) == MIN_MAINTAINABILITY
    assert maintainability_index(50, 500, 0) == MIN_MAINTAINABILITY


def test_the_boundary_of_the_low_clamp():
    # 30 decisions and 200 lines is exactly 0; one more decision is below it
    assert maintainability_index(30, 200, 0) == 0
    assert maintainability_index(31, 200, 0) == 0
    assert maintainability_index(29, 200, 0) == 2


def test_the_boundary_of_the_high_clamp():
    assert maintainability_index(1, 0, 4) == 100           # 100 - 2 + 2
    assert maintainability_index(1, 0, 2) == 99            # 100 - 2 + 1


# --------------------------------------------------------------------------
# The three terms, each on its own.
# --------------------------------------------------------------------------


def test_complexity_costs_two_points_each():
    assert maintainability_index(0, 0, 0) == 100
    assert maintainability_index(1, 0, 0) == 98
    assert maintainability_index(2, 0, 0) == 96
    assert maintainability_index(10, 0, 0) == 80


def test_length_costs_one_point_per_five_lines():
    assert maintainability_index(0, 4, 0) == 100           # 4 // 5 == 0
    assert maintainability_index(0, 5, 0) == 99
    assert maintainability_index(0, 9, 0) == 99            # floored
    assert maintainability_index(0, 10, 0) == 98


def test_documentation_earns_one_point_per_two_percent():
    assert maintainability_index(10, 0, 0) == 80
    assert maintainability_index(10, 0, 1) == 80           # 1 // 2 == 0
    assert maintainability_index(10, 0, 2) == 81
    assert maintainability_index(10, 0, 100) == 100        # 130, clamped


def test_documentation_cannot_fully_outrun_complexity():
    # 50 decision points costs 100; the most documentation can return is 50
    assert maintainability_index(50, 0, 100) == 50
    assert maintainability_index(60, 0, 100) == 30
    assert maintainability_index(75, 0, 100) == 0


# --------------------------------------------------------------------------
# Boundaries of the two floors.
# --------------------------------------------------------------------------


def test_both_divisions_floor():
    assert maintainability_index(0, 14, 0) == 98           # 14 // 5 == 2
    assert maintainability_index(0, 15, 0) == 97
    assert maintainability_index(0, 0, 99) == 100          # 99 // 2 == 49
    assert maintainability_index(50, 0, 99) == 49          # 100 - 100 + 49


def test_a_ratio_of_exactly_one_hundred_is_accepted():
    assert maintainability_index(50, 0, 100) == 50


def test_zero_everywhere_is_a_perfect_score():
    # a function with no decisions and no lines cannot be unmaintainable
    assert maintainability_index(0, 0, 0) == 100
