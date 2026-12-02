"""Black-box tests for count_parameters - US08, Gunjan (gsk17).

Technique: equivalence partitioning with boundary value analysis.
Function under test: core.scanner.count_parameters(line).

Counts the parameters in a function definition header, so that
`rule_params` has a number to compare against its limit. Takes the header
line itself, because `core/scanner.py` is the only module in the project that
reads characters.

    R1  no parameters            `def f():`                      -> 0
    R2  one parameter            `def f(a):`                      -> 1
    R3  several                  `def f(a, b, c):`                -> 3
    R4  a method                 `def f(self, a):`                -> 1
    R5  a default holding commas `def f(a, b=(1, 2)):`            -> 2
    R6  an annotation with commas `def f(a, c: Dict[str, int]):`  -> 2
    R7  star args                `def f(a, *args, **kwargs):`     -> 3
    R8  a keyword-only marker    `def f(a, *, b):`                -> 2
    R9  a positional-only marker `def f(a, b, /, c):`             -> 3
    R10 not a definition         `x = 1`                          -> ValueError
    R11 an unbalanced header     `def f(a,`                       -> ValueError

### The decisions taken today

The story says only "the parameters in a definition counted". Four things it
does not say had to be settled, and they are settled here rather than in the
implementation so that the tests are the specification.

**`self` and `cls` are excluded.** `FunctionRecord.param_count` has carried the
comment "parameters, excluding self/cls" since Sprint 0, so the data model had
already decided this and the story inherits it. The reason is that
`rule_params` flags signatures a caller has to satisfy, and a method's receiver
is not one of them - counting it would make every two-argument method look like
a three-argument function.

**`*args` and `**kwargs` each count as one.** They are one parameter each from
the definition's point of view, even though each stands for any number of
arguments. The alternative - counting them as zero, on the grounds that they
impose nothing on the caller - would report `def f(*args)` as taking no
parameters, which is the opposite of what a reviewer reading the report needs.

**The bare `*` and `/` markers count as zero.** They are separators, not
parameters: nothing is passed for them. R8 and R9 are the partitions that pin
this, and they are the two a naive comma-counting implementation gets wrong.

**A non-header raises rather than returning 0.** `scan_file` (US09) will only
call this on lines `is_function_header` accepted, so a non-header reaching it
is a caller bug and a silent 0 would hide it. This is the same argument
`Thresholds.validate` makes for rejecting a limit below 1 rather than clamping.

### Why a comma is not a separator

A header has as many commas as it likes inside brackets, and those commas
separate nothing:

    def f(a, b=(1, 2), c: Dict[str, int] = None, *args, **kwargs):

Five parameters, eight commas. Only the commas at bracket depth 1 - inside the
header's own parentheses and inside nothing else - divide one parameter from
the next. The implementation has to track bracket depth across `()`, `[]` and
`{}`, and the brief forbids `ast`, so this is the most involved piece of text
handling in the project since US07.

### R12 - a known limitation, pinned rather than worked around

A `lambda` with more than one parameter as a default value breaks the count:

    def f(a, key=lambda x, y: x):      counted as 3, correct answer is 2

The comma inside the lambda sits at the same bracket depth as the parameter
separators, so depth tracking alone cannot tell them apart. Distinguishing
them means tracking `lambda` scope, which is parsing rather than scanning and
costs more than the problem is worth.

**Nothing in this project uses such a default**, and the test below records the
behaviour rather than asserting the answer we would prefer - the same treatment
US33 gives a pipe inside an issue message. If a reviewed file does use one, the
parameter count for that function is one too high and the report may carry a
spurious `PAR001`.
"""

import pytest

from core.scanner import count_parameters


def test_r1_no_parameters():
    assert count_parameters("def f():") == 0


def test_r1_whitespace_inside_the_parentheses_is_still_none():
    assert count_parameters("def f(   ):") == 0


def test_r2_one_parameter():
    assert count_parameters("def f(a):") == 1


def test_r3_several_parameters():
    assert count_parameters("def f(a, b, c):") == 3


def test_r4_a_method_does_not_count_its_receiver():
    # the data model has said "excluding self/cls" since Sprint 0
    assert count_parameters("def f(self, a):") == 1
    assert count_parameters("def f(cls, a):") == 1
    assert count_parameters("def f(self):") == 0


def test_r4_a_parameter_merely_starting_with_self_still_counts():
    # `selfish` is not `self`; the exclusion is an exact match
    assert count_parameters("def f(selfish, a):") == 2
    assert count_parameters("def f(classifier):") == 1


def test_r5_a_default_holding_commas_does_not_split():
    assert count_parameters("def f(a, b=(1, 2)):") == 2
    assert count_parameters("def f(a, b=[1, 2, 3]):") == 2
    assert count_parameters('def f(a, b={"x": 1, "y": 2}):') == 2


def test_r6_an_annotation_holding_commas_does_not_split():
    assert count_parameters("def f(a, c: Dict[str, int]):") == 2
    assert count_parameters("def f(a: Tuple[int, int, int], b):") == 2


def test_r7_star_args_each_count_as_one():
    assert count_parameters("def f(*args):") == 1
    assert count_parameters("def f(**kwargs):") == 1
    assert count_parameters("def f(a, *args, **kwargs):") == 3


def test_r8_a_bare_keyword_only_marker_is_not_a_parameter():
    # `*` separates; nothing is passed for it
    assert count_parameters("def f(a, *, b):") == 2
    assert count_parameters("def f(*, a):") == 1


def test_r9_a_positional_only_marker_is_not_a_parameter():
    assert count_parameters("def f(a, b, /, c):") == 3
    assert count_parameters("def f(a, /):") == 1


def test_r10_a_line_that_is_not_a_definition_is_rejected():
    for line in ("x = 1", "", "    return a, b", "call(a, b)", "class C:"):
        with pytest.raises(ValueError):
            count_parameters(line)


def test_r10_a_commented_out_definition_is_rejected():
    with pytest.raises(ValueError):
        count_parameters("# def f(a, b):")


def test_r11_an_unbalanced_header_is_rejected():
    # a signature continued on the next line. The caller must join the logical
    # line first; this function scans one line. Note for US09 `scan_file`.
    for line in ("def f(a,", "def f(", "def f(a, b=(1,"):
        with pytest.raises(ValueError):
            count_parameters(line)


def test_r12_a_multi_parameter_lambda_default_is_counted_wrongly():
    # A recorded limitation, not an assertion of the answer we would prefer.
    # The comma inside the lambda sits at the parameter separators' depth.
    assert count_parameters("def f(a, key=lambda x, y: x):") == 3
    # a single-parameter lambda has no such comma and is counted correctly
    assert count_parameters("def f(a, key=lambda x: x):") == 2


# --------------------------------------------------------------------------
# Boundary value analysis.
# --------------------------------------------------------------------------


def test_the_boundary_between_zero_and_one_parameter():
    assert count_parameters("def f():") == 0
    assert count_parameters("def f(a):") == 1


def test_a_trailing_comma_adds_no_parameter():
    # the boundary a split-on-comma implementation gets wrong by one
    assert count_parameters("def f(a, b,):") == 2
    assert count_parameters("def f(a,):") == 1


def test_an_async_definition_counts_the_same():
    assert count_parameters("async def f(a, b):") == 2
    assert count_parameters("async def f(self, a):") == 1


def test_indentation_and_trailing_text_do_not_matter():
    assert count_parameters("        def f(a, b):") == 2
    assert count_parameters("def f(a, b):  # three params? no, two") == 2


def test_a_return_annotation_is_not_a_parameter():
    assert count_parameters("def f(a, b) -> Dict[str, int]:") == 2


def test_the_default_limit_boundary_for_the_params_rule():
    # the project's default param_limit is 4, so 4 and 5 are the pair
    # `rule_params` bands either side of
    assert count_parameters("def f(a, b, c, d):") == 4
    assert count_parameters("def f(a, b, c, d, e):") == 5


def test_a_long_signature_is_counted_exactly():
    names = ", ".join("p%d" % i for i in range(20))
    assert count_parameters("def f(%s):" % names) == 20


def test_nested_brackets_three_deep():
    assert count_parameters("def f(a, b: Dict[str, List[Tuple[int, int]]], c):") == 3
