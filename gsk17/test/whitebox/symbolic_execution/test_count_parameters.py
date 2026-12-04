"""White-box tests for count_parameters - US08, Gunjan (gsk17).

Technique: symbolic execution with bounded loop unrolling.
Function under test: core.scanner.count_parameters(line).

**Symbolic inputs.** One symbolic string, the line. Unlike every arithmetic
function in this project, the path condition is not a constraint on the inputs
alone: the branches test *derived state* that the loop builds up.

    Symbolic state     Meaning
    ---------------    -------------------------------------------------
    depth              brackets open, as an integer
    closed             whether the parameter list ended
    current            the characters accumulated for one parameter
    parameters         the list split off so far

Each character's branch depends on `depth`, which depends on every character
before it. That is what makes this the first function since US02
`count_leading_spaces` whose loop carries state, and the first in the project
where **the unrolling bound is provably necessary rather than conventional**.

### Finding 1 - k = 2 is the minimum bound that reaches every branch, and it is provable

b3 is `depth == 1` immediately after an opening bracket raised it. Its FALSE
outcome requires `depth >= 2` after the increment, which requires **two
opening brackets before any closing one**. One iteration of the character loop
cannot produce it, and neither can any number of iterations that each see at
most one bracket.

So `k = 1` leaves b3 FALSE and b5 FALSE unreachable, and the smallest input
that reaches them is a nested bracket - `def f(a, b=(1, 2)):`. **k = 2 is
forced by the control flow, not chosen by convention.**

Contrast US33 `serialise_report`, where finding 3 proved the opposite: neither
loop body carried state, iteration *j* was independent of *j*, and nothing
emerged at k = 3 that k = 2 did not already show. The project's bound is
honoured in both places and earns its keep in only one.

Nothing new appears at k = 3 here either, for a different reason: depth 3
takes the same branch as depth 2 at every decision. The behaviour is
**depth-insensitive above 1**, so two is both necessary and sufficient.

### Finding 2 - b6 is a conjunction, and its two FALSE routes are different faults

    if depth == 1 and character == ","

MC/DC needs each operand shown to decide the outcome on its own:

    depth == 1   character == ","   outcome   witness
    TRUE         TRUE               split     `def f(a, b):`          the comma
    FALSE        TRUE               accumulate `def f(x=(1, 2)):`     inner comma
    TRUE         FALSE              accumulate `def f(ab):`           the `b`
    FALSE        FALSE              accumulate `def f(x=(ab)):`       inner `b`

Three of these are required for MC/DC - TT, FT and TF - and all three are
reachable, so the decision is fully MC/DC covered. The FT row is the one the
whole story exists for: **the same character, at a different depth, must not
split.** An implementation written as `line.split(",")` collapses TT and FT
into one outcome and is wrong exactly there.

### Finding 3 - `closed` is redundant with `depth`, and is kept anyway

`depth` is raised only by b2 and lowered only by b4, and b4 breaks the loop the
moment it reaches 0. The first character walked is always `(` - the walk starts
at `stripped.index("(")` and `is_function_header` guarantees one exists - so
`depth` is at least 1 from the first iteration onward.

Therefore after the loop, `depth == 0` **if and only if** the loop broke, and
`not closed` is exactly `depth != 0`. The flag carries no information the
counter does not.

It is kept because the two express different things to a reader: `depth` is
where the scan got to, `closed` is whether the thing being scanned was
well-formed. Collapsing them would make b7 read `if depth != 0`, which is true
and says nothing about why that is an error. **Recorded as a deliberate
redundancy rather than left for a reviewer to find and remove**, since removing
it would not change a single outcome and would lose the intent.

### Finding 4 - bracket kinds are not matched, and mismatched brackets are accepted

`_OPENING` and `_CLOSING` are tested as sets, so nothing checks that a `]`
closes a `[` rather than a `(`:

    def f(a]        counted as 1
    def f(a, b}     counted as 2

`depth` falls to 0 on the mismatched closer, b5 fires, and the list is treated
as well-formed. Matching kinds needs a stack of the opening characters rather
than a counter, which is parsing rather than scanning.

**No valid Python reaches this**, and a reviewed file containing it would not
import, so the scanner's answer for such a line is of no consequence. Pinned so
that the behaviour is known rather than discovered, which is the same treatment
the lambda limitation gets - and the second limitation in this one function
traceable to the no-`ast` constraint.

### Finding 5 - the name extraction only has to be right about a prefix

    name = text.lstrip("*").split(":")[0].split("=")[0].strip()

Three operations in a fixed order, and the order looks fragile: a default value
may contain a colon, an annotation may contain an equals sign, and splitting on
the wrong one first would take the wrong half.

It is not fragile, and the reason is that **the parameter name is always the
prefix before the first colon or equals sign, whichever comes first**. Splitting
on `:` and taking `[0]` either removes an annotation or leaves a default
untouched; splitting that result on `=` finishes the job. Neither split can
reach past a separator that belongs to the name, because the name contains
neither character.

Checked below against annotations holding equals signs, defaults holding
colons, and both at once.

### Finding 6 - a parameter genuinely named `self` is indistinguishable from a receiver

`_RECEIVERS` is matched against the extracted name, so:

    def f(a, self=2)        counted as 1, not 2

The exclusion cannot tell a receiver from an ordinary parameter that happens to
be called `self`, because the only evidence either way is the name. Positional
information would not settle it either: a receiver is always first, but so is
the `self` in `def f(self=2)`.

Pathological and not worth code. Recorded because the exclusion is the one part
of this function that is a *policy* rather than a measurement, and a policy
implemented by name match has exactly this blind spot.
"""

import pytest

from core.scanner import count_parameters


def test_finding_1_k_equals_one_cannot_reach_the_nested_branches():
    # One bracket level: b3 is TRUE for the only opening bracket and b5 TRUE
    # for the only closing one. Their FALSE outcomes are unreachable here.
    assert count_parameters("def f(a, b, c):") == 3
    # Two levels: now b3 FALSE and b5 FALSE are reached, and the inner comma
    # must not split.
    assert count_parameters("def f(a, b=(1, 2)):") == 2


def test_finding_1_nothing_new_appears_above_depth_two():
    # depth 2, 3 and 4 take the same branch at every decision
    assert count_parameters("def f(a, b: Dict[str, int]):") == 2
    assert count_parameters("def f(a, b: Dict[str, List[int]]):") == 2
    assert count_parameters("def f(a, b: Dict[str, List[Tuple[int, int]]]):") == 2


def test_finding_2_mc_dc_for_the_separator_conjunction():
    # TT: depth 1 and a comma - the only outcome that splits
    assert count_parameters("def f(a, b):") == 2
    # FT: depth 2 and a comma - must not split
    assert count_parameters("def f(x=(1, 2)):") == 1
    # TF: depth 1 and not a comma - must not split
    assert count_parameters("def f(ab):") == 1
    # FF: depth 2 and not a comma
    assert count_parameters("def f(x=(ab)):") == 1


def test_finding_2_a_split_on_comma_implementation_fails_only_at_ft():
    # Every other row agrees with `len(inside.split(","))`. This is the row
    # that distinguishes the two, and the reason the story is five points.
    naive = len("a, b".split(","))
    assert count_parameters("def f(a, b):") == naive == 2
    assert count_parameters("def f(x=(1, 2)):") == 1
    assert len("x=(1, 2)".split(",")) == 2            # what the naive one gives


def test_finding_3_not_closed_is_exactly_depth_not_zero():
    # Every unbalanced header raises; every balanced one returns. There is no
    # input for which the flag and the counter would disagree.
    for unbalanced in ("def f(", "def f(a", "def f(a,", "def f(a, b=(1,"):
        with pytest.raises(ValueError) as caught:
            count_parameters(unbalanced)
        assert "unbalanced" in str(caught.value)
    for balanced in ("def f():", "def f(a):", "def f(a, b=(1, 2)):"):
        assert isinstance(count_parameters(balanced), int)


def test_finding_4_a_mismatched_bracket_is_accepted():
    # recorded behaviour, not a desired answer. No importable Python reaches it.
    assert count_parameters("def f(a]") == 1
    assert count_parameters("def f(a, b}") == 2


def test_finding_5_an_annotation_holding_an_equals_sign():
    assert count_parameters("def f(a: int = 1, b):") == 2
    assert count_parameters("def f(a: Dict[str, int] = None):") == 1


def test_finding_5_a_default_holding_a_colon():
    assert count_parameters("def f(a={1: 2}):") == 1
    assert count_parameters('def f(a="x:y", b):') == 2


def test_finding_5_both_at_once():
    assert count_parameters("def f(a: Dict[str, int] = {1: 2}, b):") == 2


def test_finding_5_the_name_is_always_the_prefix():
    # the extraction never has to look past the first separator
    assert count_parameters("def f(self: object, a):") == 1      # receiver, annotated
    assert count_parameters("def f(self=None, a):") == 1         # receiver, defaulted
    assert count_parameters("def f(*args: int):") == 1


def test_finding_6_a_parameter_named_self_is_excluded():
    # the blind spot of a name-matched policy
    assert count_parameters("def f(a, self=2):") == 1
    assert count_parameters("def f(a, cls):") == 1


# --------------------------------------------------------------------------
# The paths, enumerated at k = 2.
# --------------------------------------------------------------------------


def test_p1_the_validation_leaf():
    with pytest.raises(ValueError):
        count_parameters("x = 1")


def test_p2_the_exhaustion_leaf():
    with pytest.raises(ValueError):
        count_parameters("def f(a,")


def test_p3_the_counting_leaf_at_one_bracket_level():
    assert count_parameters("def f(a, b):") == 2


def test_p4_the_counting_leaf_at_two_bracket_levels():
    assert count_parameters("def f(a, b=(1, 2)):") == 2


def test_the_count_is_unbounded_and_monotone_in_the_parameter_list():
    for size in (0, 1, 2, 5, 20, 60):
        names = ", ".join("p%d" % i for i in range(size))
        assert count_parameters("def f(%s):" % names) == size
