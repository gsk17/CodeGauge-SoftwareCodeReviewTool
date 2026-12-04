"""White-box tests for count_parameters - US08, Gunjan (gsk17).

Technique: concolic (dynamic symbolic) execution.
Function under test: core.scanner.count_parameters(line).

Seeded with `def withdraw(self, amount, currency='GBP'):` - a method signature
of the kind the tool will actually meet, carrying a receiver to exclude and a
default to step over, so the first concrete run exercises the story's two
policies rather than a bare `def f(a)`.

**This is the first walk in the project where the solver must construct a
string rather than solve for a number.** Every previous walk negated an
arithmetic predicate and reported a model; here the negated predicates are
about characters and about derived state, so each step asks "what line would
take the other branch", and the answer is built rather than computed.

    It.  Input                                        Path  Negated      Next
    1    `def withdraw(self, amount, currency='GBP'):` P3    b6 at d=1   `def f(x=(1, 2)):`
    2    `def f(x=(1, 2)):`                            P4    b3          `def f(a, b):`
    3    `def f(a, b):`                                P3    b5          `def f(a,`
    4    `def f(a,`                                    P2    b1          `x = 1`
    5    `x = 1`                                       P1    none        -

Five iterations, four paths, **100% path coverage at k = 2 with no
backtracking.** Iterations 1 and 3 land on the same path by different
negations, which is why there are five steps for four leaves.

### The step where the negation named a state, not an input

Iteration 1 negates b6, `depth == 1 and character == ","`, on its *first*
operand. The constraint is not "pick a different character" but **"reach a
comma while depth is 2"**, and depth is not an input - it is a function of
every character before the comma.

So the solver cannot answer by changing one byte. It has to construct a prefix
that raises depth, which means inserting an opening bracket before the comma
and a closing one after it. `def f(x=(1, 2)):` is the shortest line that does
it.

That is the difference between solving a path condition over inputs and solving
one over derived state. US04's iteration 2 had a unique model and no room for
taste; US03's had infinitely many and the boundary was the informative one.
**Here the model space is every line whose bracket depth reaches 2 at a comma,
and the useful one is the shortest, because a long one would also satisfy
constraints nobody negated.**

### The step that reached a leaf already visited

Iteration 3 negates b5 - the closing bracket that ends the parameter list - and
lands back on P3, which iteration 1's seed had already reached. The walk still
gains from it: the negation is of a *different branch*, so a branch outcome is
covered that the seed did not reach, even though no new leaf appears.

**Path coverage and branch coverage come apart here in the opposite direction
to US33.** There, the walk reached every branch and only six of ten paths. Here
it reaches every path in four steps and still needs a fifth for a branch
outcome. Neither measure implies the other, and reporting only one of them
would overstate what five iterations bought.

### What the walk cannot reach

The two recorded limitations, because neither is a branch.

The lambda default - `def f(a, key=lambda x, y: x)` - takes **exactly the same
path** as a correct two-parameter header: every branch outcome is identical and
only the count differs. No negation can produce it, because there is no
predicate to negate. The same is true of the mismatched bracket `def f(a]`,
which walks P3 and returns 1.

**A defect that changes the answer without changing the path is invisible to
path-based exploration**, and these two are the clearest examples in the
project. They are reachable only by a test written from the specification,
which is where they live - in `blackbox/equivalence_partitioning/`.

The cases appended after the walk are those two, plus the name-extraction
results solved in the symbolic analysis.
"""

import pytest

from core.scanner import count_parameters


def test_iteration_1_the_seed_a_real_method_signature():
    # self excluded, the default stepped over: 2 parameters, not 3
    assert count_parameters("def withdraw(self, amount, currency='GBP'):") == 2


def test_iteration_2_the_negation_that_required_a_constructed_prefix():
    # "reach a comma at depth 2" cannot be met by changing one character
    assert count_parameters("def f(x=(1, 2)):") == 1


def test_iteration_2_the_shortest_model_is_the_informative_one():
    # a longer line satisfies the same constraint and more besides
    assert count_parameters("def f(x=(1, 2), y=[3, 4], z={5: 6}):") == 3


def test_iteration_3_negating_the_closing_bracket():
    assert count_parameters("def f(a, b):") == 2


def test_iteration_4_negating_the_list_ever_closing():
    with pytest.raises(ValueError) as caught:
        count_parameters("def f(a,")
    assert "unbalanced" in str(caught.value)


def test_iteration_5_the_last_leaf():
    with pytest.raises(ValueError) as caught:
        count_parameters("x = 1")
    assert "not a function definition header" in str(caught.value)


def test_the_walk_covers_four_paths_in_five_steps():
    # iterations 1 and 3 share a leaf; the fifth step adds a branch outcome
    # rather than a path
    assert count_parameters("def withdraw(self, amount, currency='GBP'):") == 2
    assert count_parameters("def f(a, b):") == 2
    assert count_parameters("def f(x=(1, 2)):") == 1
    with pytest.raises(ValueError):
        count_parameters("def f(a,")
    with pytest.raises(ValueError):
        count_parameters("x = 1")


# ---------------------------------------------------------------------------
# Not produced by the walk, and not producible by it: defects that change the
# answer without changing the path.
# ---------------------------------------------------------------------------


def test_outside_the_walk_the_lambda_default_takes_a_correct_path():
    # Every branch outcome matches a two-parameter header; only the count
    # differs. There is no predicate to negate.
    assert count_parameters("def f(a, key=lambda x, y: x):") == 3
    assert count_parameters("def f(a, key=lambda x: x):") == 2


def test_outside_the_walk_the_mismatched_bracket_takes_a_correct_path():
    assert count_parameters("def f(a]") == 1
    assert count_parameters("def f(a):") == 1        # the same path, the right line


def test_outside_the_walk_the_name_extraction_cases():
    assert count_parameters("def f(a: int = 1, b):") == 2
    assert count_parameters("def f(a={1: 2}):") == 1
    assert count_parameters('def f(a="x:y", b):') == 2
    assert count_parameters("def f(a: Dict[str, int] = {1: 2}, b):") == 2


def test_outside_the_walk_the_receiver_policy():
    assert count_parameters("def f(self, a):") == 1
    assert count_parameters("def f(selfish, a):") == 2
    assert count_parameters("def f(a, self=2):") == 1
