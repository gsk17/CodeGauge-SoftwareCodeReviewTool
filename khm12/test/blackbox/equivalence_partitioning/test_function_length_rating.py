"""Black-box tests for function_length_rating - US15, Kasam (khm12).

Technique: equivalence partitioning with boundary value analysis.
Function under test: core.complexity.function_length_rating(loc, limit).

Describes a function's length in words, so the report can say something about
every function rather than only about the ones that break a rule.

    R1  an empty body        (0, 50)    -> SHORT
    R2  a short function     (1, 50)    -> OK
    R3  on the limit         (50, 50)   -> OK
    R4  over the limit       (51, 50)   -> LONG
    R5  twice the limit      (100, 50)  -> LONG
    R6  beyond twice         (101, 50)  -> VERY_LONG
    R7  loc negative                    -> ValueError
    R8  limit below 1                   -> ValueError

### The fourth rating of the same shape, with one band added

`parameter_count_rating` (US14) bands at `limit` and `2 * limit` into OK, MANY
and EXCESSIVE. This one uses the identical boundaries and adds **SHORT** below
them, so the scale is four bands rather than three.

**SHORT is `loc == 0` and nothing else.** A function with no body lines is a
`def` the scanner found with nothing under it - a stub, or a signature whose
body never got written. A one-line function is not a problem: a getter, a
delegation or a `return` are all legitimately one line, and calling them SHORT
would make the band fire on good code.

So SHORT is a **singleton band** - one input out of an infinite domain. That is
the third singleton in the project, after `comment_ratio_percent`'s empty-file
guard and `duplicate_block_score`'s, and like those it means the test below is
not a representative of its partition, it *is* the partition.

### Why this complements `rule_length` rather than duplicating it

US21 `rule_length` answers "is this function too long" and raises an Issue when
it is. It deliberately returns `None` for a zero-line function, because a rule
that fired on both too much code and no code would produce the message
*"function is 0 lines, exceeds limit 50"*, which is nonsense.

**US21's docstring names this story as where that case belongs**, and R1 is it.
The rule reports one thing; the rating describes the whole spectrum, including
the end the rule cannot speak about.

### The band names collide with US14's, deliberately

`RATING_OK` is already `"OK"` for parameter counts, and `LENGTH_OK` is `"OK"`
too. Two scales, one word for "fine". They live in different `FunctionRecord`
fields - `param_rating` and `length_rating` - so nothing is ambiguous in the
data, and a report that said "OK" without naming the field would be the
report's bug rather than this function's.
"""

import pytest

from core.complexity import (
    LENGTH_LONG,
    LENGTH_OK,
    LENGTH_SHORT,
    LENGTH_VERY_LONG,
    RATING_OK,
    function_length_rating,
)


def test_r1_an_empty_body_is_short():
    assert function_length_rating(0, 50) == LENGTH_SHORT


def test_r2_a_short_function_is_ok():
    # one line is a legitimate function, not a stub
    assert function_length_rating(1, 50) == LENGTH_OK


def test_r3_exactly_on_the_limit_is_ok():
    # the limit is inclusive, as everywhere else in the project
    assert function_length_rating(50, 50) == LENGTH_OK


def test_r4_over_the_limit_is_long():
    assert function_length_rating(51, 50) == LENGTH_LONG


def test_r5_twice_the_limit_is_still_long():
    assert function_length_rating(100, 50) == LENGTH_LONG


def test_r6_beyond_twice_the_limit_is_very_long():
    assert function_length_rating(101, 50) == LENGTH_VERY_LONG
    assert function_length_rating(400, 50) == LENGTH_VERY_LONG


def test_r7_a_negative_length_is_rejected():
    with pytest.raises(ValueError) as caught:
        function_length_rating(-1, 50)
    assert "loc" in str(caught.value)


def test_r8_a_limit_below_one_is_rejected():
    with pytest.raises(ValueError) as caught:
        function_length_rating(10, 0)
    assert "limit" in str(caught.value)


# --------------------------------------------------------------------------
# Boundary value analysis, at the default function_loc_limit of 50.
# --------------------------------------------------------------------------


def test_the_boundary_between_short_and_ok():
    # the sharpest boundary in the function: one line apart, and the only
    # place SHORT appears
    assert function_length_rating(0, 50) == LENGTH_SHORT
    assert function_length_rating(1, 50) == LENGTH_OK


def test_the_boundary_between_ok_and_long():
    assert function_length_rating(50, 50) == LENGTH_OK
    assert function_length_rating(51, 50) == LENGTH_LONG


def test_the_boundary_between_long_and_very_long():
    assert function_length_rating(100, 50) == LENGTH_LONG
    assert function_length_rating(101, 50) == LENGTH_VERY_LONG


def test_short_is_a_singleton_at_every_limit():
    # no input other than 0 is ever SHORT
    for limit in range(1, 40):
        for loc in range(0, 4 * limit + 4):
            if function_length_rating(loc, limit) == LENGTH_SHORT:
                assert loc == 0


def test_the_smallest_valid_limit():
    # limit 1: OK holds exactly one value, and LONG exactly one
    assert function_length_rating(0, 1) == LENGTH_SHORT
    assert function_length_rating(1, 1) == LENGTH_OK
    assert function_length_rating(2, 1) == LENGTH_LONG
    assert function_length_rating(3, 1) == LENGTH_VERY_LONG


def test_no_band_is_ever_empty():
    # unlike the severity bands, which collapse at small limits, every band
    # here holds at least one value for every valid limit
    for limit in range(1, 40):
        seen = {function_length_rating(loc, limit)
                for loc in range(0, 4 * limit + 4)}
        assert seen == {LENGTH_SHORT, LENGTH_OK, LENGTH_LONG, LENGTH_VERY_LONG}


def test_the_rating_never_improves_as_the_function_grows():
    order = {LENGTH_SHORT: 0, LENGTH_OK: 1, LENGTH_LONG: 2, LENGTH_VERY_LONG: 3}
    for limit in (1, 5, 20, 50):
        previous = -1
        for loc in range(0, 4 * limit + 4):
            current = order[function_length_rating(loc, limit)]
            assert current >= previous
            previous = current


def test_it_shares_its_boundaries_with_the_parameter_rating():
    # US14 bands at limit and 2 * limit into OK / MANY / EXCESSIVE; this one
    # uses the same two boundaries with SHORT added below
    from core.complexity import RATING_EXCESSIVE, RATING_MANY, parameter_count_rating
    pairs = {LENGTH_OK: RATING_OK, LENGTH_LONG: RATING_MANY,
             LENGTH_VERY_LONG: RATING_EXCESSIVE}
    for limit in range(1, 20):
        for value in range(1, 4 * limit + 4):      # 0 is SHORT here and OK there
            assert pairs[function_length_rating(value, limit)] == \
                parameter_count_rating(value, limit)


def test_the_two_scales_share_the_word_ok():
    assert LENGTH_OK == RATING_OK == "OK"


def test_the_zero_case_is_the_one_rule_length_cannot_report():
    # US21 returns None for a zero-line function by design; this is where that
    # case is described instead
    from core.rules import rule_length
    assert rule_length(0, 50, 7) is None
    assert function_length_rating(0, 50) == LENGTH_SHORT
