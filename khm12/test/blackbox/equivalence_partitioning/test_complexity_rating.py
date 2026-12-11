"""Black-box tests for complexity_rating - US18, Kasam (khm12).

Technique: equivalence partitioning with boundary value analysis.
Function under test: core.complexity.complexity_rating(cc, max_depth,
param_count, complexity_limit, nesting_limit, param_limit).

Combines three measurements into **one per-function verdict**, so the report
can say something short about every function instead of making a reader
assemble three numbers themselves.

    R1  nothing over its limit        (5, 2, 3, 10, 3, 4)    -> OK
    R2  complexity alone over         (11, 2, 3, ...)        -> COMPLEX
    R3  nesting alone over            (5, 4, 3, ...)         -> COMPLEX
    R4  parameters alone over         (5, 2, 5, ...)         -> COMPLEX
    R5  two over                      (11, 4, 3, ...)        -> SEVERE
    R6  all three over                (11, 4, 5, ...)        -> SEVERE
    R7  everything exactly on its limit (10, 3, 4, ...)      -> OK
    R8  a negative measurement                               -> ValueError
    R9  a limit below 1                                      -> ValueError

### The rating counts how many ways, not how far

**0 over is OK, 1 over is COMPLEX, 2 or 3 over is SEVERE.** It deliberately
ignores *magnitude*. A function with a cyclomatic complexity of 11 against a
limit of 10 and one with a complexity of 90 both rate COMPLEX if nothing else
is over.

That is not an oversight. **How far past a limit something is already has three
expressions in this project** - `classify_severity`'s bands, `nesting_penalty`'s
per-level charge, and the issue list itself. None of them says how many
*different* things are wrong with one function, and that is the question a
single-word verdict can answer and the others cannot.

So the rating and the issues are complementary: the issue list tells a reader
what to fix, and the rating tells them whether this function has one problem or
several. A reader who wants severity reads the issues; a reader scanning a
table of thirty functions wants to know which have more than one.

### R7 is inclusive, as every limit in the project is

Sitting exactly on a limit is acceptable, so `(10, 3, 4)` against the default
limits is OK rather than SEVERE. Each of the three comparisons is the same
`<=` every rule and rating in the project uses.

### Why six parameters, and the joke it creates

The function takes three measurements and their three limits rather than a
`Thresholds` object, because `core/complexity.py` depends on nothing in
`model/` and adding that import to get one field would invert the dependency.
Every other function in this module takes its limit the same way.

**The consequence is that `complexity_rating` has six parameters, and
`param_limit` defaults to 4.** This is the first function in the project that
its own `rule_params` would report - a MINOR `PAR001`. The test at the bottom
pins it, because it is the sharpest thing the project can say about its own
thresholds being real rather than decorative.
"""

import pytest

from core.complexity import (
    COMPLEXITY_COMPLEX,
    COMPLEXITY_OK,
    COMPLEXITY_SEVERE,
    complexity_rating,
)

# the project defaults, from model/thresholds.py
CC, NEST, PARAM = 10, 3, 4


def test_r1_nothing_over_its_limit():
    assert complexity_rating(5, 2, 3, CC, NEST, PARAM) == COMPLEXITY_OK


def test_r2_complexity_alone_over():
    assert complexity_rating(11, 2, 3, CC, NEST, PARAM) == COMPLEXITY_COMPLEX


def test_r3_nesting_alone_over():
    assert complexity_rating(5, 4, 3, CC, NEST, PARAM) == COMPLEXITY_COMPLEX


def test_r4_parameters_alone_over():
    assert complexity_rating(5, 2, 5, CC, NEST, PARAM) == COMPLEXITY_COMPLEX


def test_r5_two_over_is_severe():
    assert complexity_rating(11, 4, 3, CC, NEST, PARAM) == COMPLEXITY_SEVERE
    assert complexity_rating(11, 2, 5, CC, NEST, PARAM) == COMPLEXITY_SEVERE
    assert complexity_rating(5, 4, 5, CC, NEST, PARAM) == COMPLEXITY_SEVERE


def test_r6_all_three_over_is_severe():
    assert complexity_rating(11, 4, 5, CC, NEST, PARAM) == COMPLEXITY_SEVERE


def test_r7_exactly_on_every_limit_is_ok():
    assert complexity_rating(10, 3, 4, CC, NEST, PARAM) == COMPLEXITY_OK


def test_r8_a_negative_measurement_is_rejected():
    for args, named in (((-1, 2, 3), "cc"), ((5, -1, 3), "max_depth"),
                        ((5, 2, -1), "param_count")):
        with pytest.raises(ValueError) as caught:
            complexity_rating(args[0], args[1], args[2], CC, NEST, PARAM)
        assert named in str(caught.value)


def test_r9_a_limit_below_one_is_rejected():
    for limits, named in (((0, NEST, PARAM), "complexity_limit"),
                          ((CC, 0, PARAM), "nesting_limit"),
                          ((CC, NEST, 0), "param_limit")):
        with pytest.raises(ValueError) as caught:
            complexity_rating(5, 2, 3, limits[0], limits[1], limits[2])
        assert named in str(caught.value)


# --------------------------------------------------------------------------
# Boundary value analysis, at the project's default limits.
# --------------------------------------------------------------------------


def test_the_boundary_of_each_measurement():
    assert complexity_rating(10, 2, 3, CC, NEST, PARAM) == COMPLEXITY_OK
    assert complexity_rating(11, 2, 3, CC, NEST, PARAM) == COMPLEXITY_COMPLEX
    assert complexity_rating(5, 3, 3, CC, NEST, PARAM) == COMPLEXITY_OK
    assert complexity_rating(5, 4, 3, CC, NEST, PARAM) == COMPLEXITY_COMPLEX
    assert complexity_rating(5, 2, 4, CC, NEST, PARAM) == COMPLEXITY_OK
    assert complexity_rating(5, 2, 5, CC, NEST, PARAM) == COMPLEXITY_COMPLEX


def test_the_boundary_between_complex_and_severe():
    # one over against two over, with the same total excess
    assert complexity_rating(12, 3, 4, CC, NEST, PARAM) == COMPLEXITY_COMPLEX
    assert complexity_rating(11, 4, 4, CC, NEST, PARAM) == COMPLEXITY_SEVERE


def test_magnitude_is_deliberately_ignored():
    # 11 and 90 are both one limit over, and both COMPLEX
    assert complexity_rating(11, 2, 3, CC, NEST, PARAM) == \
        complexity_rating(90, 2, 3, CC, NEST, PARAM)
    assert complexity_rating(11, 2, 3, CC, NEST, PARAM) == COMPLEXITY_COMPLEX


def test_a_barely_severe_function_outranks_a_badly_complex_one():
    # the deliberate consequence: two small overruns beat one huge one
    barely = complexity_rating(11, 4, 3, CC, NEST, PARAM)
    badly = complexity_rating(500, 2, 3, CC, NEST, PARAM)
    assert barely == COMPLEXITY_SEVERE
    assert badly == COMPLEXITY_COMPLEX


def test_zero_measurements_are_valid_and_ok():
    # an empty function measures zero everywhere
    assert complexity_rating(0, 0, 0, CC, NEST, PARAM) == COMPLEXITY_OK


def test_the_smallest_valid_limits():
    assert complexity_rating(1, 1, 1, 1, 1, 1) == COMPLEXITY_OK
    assert complexity_rating(2, 1, 1, 1, 1, 1) == COMPLEXITY_COMPLEX
    assert complexity_rating(2, 2, 2, 1, 1, 1) == COMPLEXITY_SEVERE


def test_this_function_would_be_reported_by_its_own_rule():
    # six parameters against a default param_limit of 4. Pinned because it is
    # the clearest evidence in the project that the thresholds are real.
    from core.rules import CODE_PARAMS, rule_params
    from core.complexity import RATING_MANY, parameter_count_rating
    issue = rule_params(6, PARAM, 1)
    assert issue is not None
    assert issue.code == CODE_PARAMS
    assert parameter_count_rating(6, PARAM) == RATING_MANY
