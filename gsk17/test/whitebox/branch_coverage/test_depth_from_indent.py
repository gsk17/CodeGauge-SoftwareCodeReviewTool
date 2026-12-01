"""White-box tests for depth_from_indent - US03, Gunjan (gsk17).

Technique: branch coverage.
Function under test: core.line_metrics.depth_from_indent(indent_spaces,
spaces_per_level).

Two decisions, each raising immediately when true:

    b1  indent_spaces < 0      -> ValueError
    b2  spaces_per_level < 1   -> ValueError
    (implicit else)            -> indent_spaces // spaces_per_level

Three leaves, so three tests give full branch coverage:

    test                        b1     b2
    negative_width              TRUE   -
    zero_convention             FALSE  TRUE
    ordinary_line               FALSE  FALSE

A dash means the decision is not reached on that path.

**The whole measurement lives on one leaf.** Branch coverage is satisfied by
three inputs, and two of them are error cases. Everything this function exists
to do - converting a width to a depth, flooring a partial level, scaling with
the convention - happens on the implicit else, where no further branching
occurs. Three tests is full branch coverage and tells you almost nothing about
the function, which is the same shape US04 has and the reason both stories
carry a symbolic analysis that works *inside* the final leaf.

**b2 is `< 1` and not `== 0`, and the difference is a defect.** US04's
equivalent guard could have been written either way because its own
validations had already excluded negatives. Here nothing excludes a negative
convention, and Python's floor division rounds toward negative infinity, so
`== 0` would let `(8, -2)` through and return -4. The tests at the bottom of
this file pin that, because the two forms look equally defensive and only one
is correct. See `symbolic_execution/test_depth_from_indent.py` finding 2.
"""

import pytest

from core.line_metrics import DEFAULT_SPACES_PER_LEVEL, depth_from_indent


def test_b1_true_negative_width():
    # b1 TRUE - returns before b2 is evaluated, so the equally invalid
    # convention is never looked at and never named in the message
    with pytest.raises(ValueError) as caught:
        depth_from_indent(-1, 0)
    assert "indent_spaces" in str(caught.value)


def test_b2_true_a_zero_width_convention():
    # b1 FALSE, b2 TRUE - the division-by-zero case the guard exists for
    with pytest.raises(ValueError) as caught:
        depth_from_indent(8, 0)
    assert "spaces_per_level" in str(caught.value)


def test_all_decisions_false_an_ordinary_line():
    # every decision FALSE - the implicit else, the only leaf that divides
    assert depth_from_indent(8, 4) == 2


def test_b1_takes_precedence_over_b2():
    # Both arguments are invalid. The order of the two validations decides
    # which fault is reported, and the caller learns about one of the two
    # only. Pinned because a reader fixing the reported fault and re-running
    # would meet the second error rather than a result.
    with pytest.raises(ValueError) as caught:
        depth_from_indent(-4, -4)
    assert "spaces_per_level" not in str(caught.value)


def test_b2_must_be_an_inequality_not_an_equality():
    # The reason the guard is `< 1`. A negative convention is rejected here;
    # had the guard been `== 0` this input would have reached the division
    # and returned -4, because Python floors toward negative infinity.
    with pytest.raises(ValueError):
        depth_from_indent(8, -2)
    assert 8 // -2 == -4          # what `== 0` would have produced


def test_the_boundary_of_b2():
    # 1 is the smallest accepted convention, and 0 the largest rejected one
    assert depth_from_indent(4, 1) == 4
    with pytest.raises(ValueError):
        depth_from_indent(4, 0)


def test_the_division_leaf_is_total():
    # Every input reaching the division has spaces_per_level >= 1, so the
    # floor division cannot fail there. Smallest and largest plausible:
    assert depth_from_indent(0, 1) == 0
    assert depth_from_indent(200, 4) == 50


def test_the_default_convention_is_the_one_the_project_uses():
    # The default is exercised by no other test in this file, so it is pinned
    # here rather than left to the caller's assumption.
    assert DEFAULT_SPACES_PER_LEVEL == 4
    assert depth_from_indent(12) == 3
    assert depth_from_indent(12) == depth_from_indent(12, 4)
