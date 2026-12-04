"""White-box tests for count_parameters - US08, Gunjan (gsk17).

Technique: branch coverage.
Function under test: core.scanner.count_parameters(line).

**The most branched function in the project**, and the first since US02 whose
loops carry state. Nine decisions across two loops:

    b1  not is_function_header(stripped)   -> ValueError
    b2  character in _OPENING              -> depth + 1
    b3  depth == 1 (after b2)              -> continue, skip the outer bracket
    b4  character in _CLOSING              -> depth - 1
    b5  depth == 0 (after b4)              -> closed, break
    b6  depth == 1 and character == ","    -> a separator
    b7  not closed                         -> ValueError
    b8  text == "" or text in _MARKERS     -> skip, not a parameter
    b9  name in _RECEIVERS                 -> skip, self or cls

b3, b5, b6, b8 and b9 each need both outcomes, and **no single input covers
them all**. The table below is what each test contributes:

    test                        b1  b2  b3  b4  b5  b6  b7  b8  b9
    not_a_header                 T   -   -   -   -   -   -   -   -
    no_parameters                F   T   T   T   T   -   T*  T   -
    one_parameter                F   T   T   T   T   F   F   F   F
    several_parameters           F   T   T   T   T   T   F   F   F
    nested_bracket               F   T   F   T   F   F   F   F   F
    unbalanced                   F   T   T   -   -   T   T   -   -
    a_method                     F   T   T   T   T   T   F   F   T
    a_marker                     F   T   T   T   T   T   F   T   -

    * no_parameters reaches b7 with closed TRUE, so b7 is FALSE there; the
      TRUE outcome of b7 comes from `unbalanced` alone.

**b3 FALSE and b5 FALSE need a nested bracket.** They are the decisions that
make this function more than a comma split: b3 FALSE means an opening bracket
that is *not* the parameter list's own, and b5 FALSE means a closing bracket
that does not end it. Only an input like `def f(a, b=(1, 2)):` reaches them,
which is why `nested_bracket` is in the table and why a suite built from
"one parameter, two parameters, three parameters" would leave two outcomes
uncovered while looking thorough.

**b6 is a conjunction, and both operands matter.** `depth == 1 and character
== ","` is FALSE for two different reasons - a comma at depth 2, and a
non-comma at depth 1 - and the two take the same path. Condition coverage and
MC/DC for it are in `symbolic_execution/test_count_parameters.py`; this file
covers the decision only.

**b9 needs an exact-match miss.** `selfish` is a parameter whose name begins
with `self`, so it exercises b9 FALSE on an input that a `startswith`
implementation would wrongly skip.
"""

import pytest

from core.scanner import count_parameters


def test_b1_true_not_a_function_header():
    # b1 TRUE - neither loop is entered
    with pytest.raises(ValueError) as caught:
        count_parameters("x = 1")
    assert "not a function definition header" in str(caught.value)


def test_b2_b3_b4_b5_true_no_parameters():
    # the shortest walk through both loops: open bracket at depth 1 (b3 TRUE),
    # close bracket at depth 0 (b5 TRUE), one empty parameter (b8 TRUE)
    assert count_parameters("def f():") == 0


def test_b6_false_one_parameter():
    # b6 FALSE on every character: no comma is ever seen at depth 1
    assert count_parameters("def f(a):") == 1


def test_b6_true_several_parameters():
    # b6 TRUE twice
    assert count_parameters("def f(a, b, c):") == 3


def test_b3_false_and_b5_false_a_nested_bracket():
    # The decisions a comma-splitting implementation never reaches. The inner
    # "(" takes b2 TRUE with b3 FALSE; the inner ")" takes b4 TRUE with
    # b5 FALSE; the comma inside takes b6 FALSE on its first operand.
    assert count_parameters("def f(a, b=(1, 2)):") == 2


def test_b7_true_an_unbalanced_parameter_list():
    # the loop runs out of characters before b5 ever fires
    with pytest.raises(ValueError) as caught:
        count_parameters("def f(a, b,")
    assert "unbalanced" in str(caught.value)


def test_b8_true_an_empty_parameter():
    # a trailing comma leaves an empty string in the list
    assert count_parameters("def f(a, b,):") == 2


def test_b8_true_a_marker():
    # `*` and `/` are separators, not parameters
    assert count_parameters("def f(a, *, b):") == 2
    assert count_parameters("def f(a, b, /, c):") == 3


def test_b9_true_a_receiver():
    assert count_parameters("def f(self, a):") == 1
    assert count_parameters("def f(cls, a):") == 1


def test_b9_false_a_name_that_merely_starts_with_self():
    # the match is exact; a `startswith` implementation would return 1
    assert count_parameters("def f(selfish, a):") == 2


# --------------------------------------------------------------------------
# Decisions whose two outcomes are easy to conflate.
# --------------------------------------------------------------------------


def test_b3_true_only_for_the_outer_bracket():
    # Three opening brackets, one of which takes b3 TRUE. If b3 were TRUE for
    # all of them the inner commas would split and the count would be 4.
    assert count_parameters("def f(a, b: Dict[str, int], c={1: 2}):") == 3


def test_b5_true_only_for_the_bracket_that_ends_the_list():
    # a return annotation after the list is never reached, because b5 breaks
    assert count_parameters("def f(a, b) -> Dict[str, int]:") == 2


def test_b6_false_for_a_comma_at_depth_two():
    # same character, different depth, different outcome
    assert count_parameters("def f(a, b):") == 2          # comma at depth 1
    assert count_parameters("def f(a_b):") == 1           # no comma at all
    assert count_parameters("def f(x=(1, 2)):") == 1      # comma at depth 2


def test_b7_false_whenever_the_list_closes():
    # b7 FALSE is reached by every valid header, including the empty one
    for line in ("def f():", "def f(a):", "def f(a, b=(1, 2)):"):
        assert isinstance(count_parameters(line), int)


def test_b1_rejects_each_kind_of_near_miss():
    # is_function_header's own three tests, exercised through this caller
    for line in ("# def f(a):", "default = 1", "def no_parens:", "call(a, b)"):
        with pytest.raises(ValueError):
            count_parameters(line)


def test_the_two_loops_are_independent():
    # the character loop can run long with the parameter loop running once
    assert count_parameters("def f(a: Dict[str, List[Tuple[int, int]]]):") == 1
    # and the parameter loop can run long with few brackets
    assert count_parameters("def f(a, b, c, d, e, f, g):") == 7
