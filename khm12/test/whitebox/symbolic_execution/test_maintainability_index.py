"""White-box tests for maintainability_index - US16, Kasam (khm12).

Technique: symbolic execution.
Function under test: core.complexity.maintainability_index(cc, loc,
comment_ratio_percent).

**Symbolic inputs.** Three symbolic integers: C for cc, N for loc, R for the
comment ratio. Writing I for the computed index,

    I = 100 - 2C - N//5 + R//2

    Path  Path condition                   Witness        Returns
    P1    C < 0                            (-1, 10, 10)   ValueError, cc
    P2    C >= 0, N < 0                    (5, -1, 10)    ValueError, loc
    P3    C,N >= 0, R < 0                  (5, 10, -1)    ValueError, ratio
    P4    C,N,R >= 0, R > 100              (5, 10, 101)   ValueError, ratio
    P5    valid, I > 100                   (1, 5, 20)     100
    P6    valid, I < 0                     (60, 200, 0)   0
    P7    valid, 0 <= I <= 100             (5, 50, 20)    I

**Seven leaves, seven feasible.** Third function in the project with no
infeasible leaf, after US18 and US06, and the same cause: nothing is inlined.

### Finding 1 - the two clamps are reachable from disjoint regions, and one is far smaller

P5 needs `R//2 > 2C + N//5`. Since `R <= 100`, the credit is at most 50, so

    2C + N//5 < 50   =>   **C <= 24**

A function with 25 or more decision points **can never be clamped high**,
whatever its documentation. P6 needs `2C + N//5 - R//2 > 100`, which at the
most generous ratio needs `2C + N//5 > 150`.

| Leaf | Requires | Smallest witness |
|---|---|---|
| P5 | `2C + N//5 < R//2 <= 50` | `(0, 0, 2)` |
| P6 | `2C + N//5 > 100 + R//2` | `(51, 0, 0)` |

So the high clamp sits in a bounded corner of the space and the low clamp in an
unbounded one. **The asymmetry is the formula's opinion made arithmetic**:
documentation is capped at 50 points of credit, and complexity is uncapped.

### Finding 2 - the function is many-to-one, and the collapse is measurable

Over `C` in 0..60, `N` in 0..400 and `R` in 0..100 there are 2,470,561
distinct inputs and **101 possible outputs**. Two separate mechanisms do it:
the clamps, which map unbounded regions onto 0 and 100, and the two floors.

`N//5` makes five consecutive lengths indistinguishable; `R//2` makes two
consecutive ratios indistinguishable. So the smallest change in `loc` that can
ever move the index is 5 lines, and in the ratio, 2 percentage points -
**which is a statement about what the measure can and cannot detect**, and it
belongs in a report that quotes the index.

A reader comparing two functions whose lengths differ by 4 lines learns
nothing from this number, and the function is right not to pretend otherwise.

### Finding 3 - monotonicity is a consequence of three signs, proved not sampled

`I` is linear in each argument with coefficients -2, -1/5 and +1/2, and the
clamps are monotone, so the composition is monotone in each argument. That is
the whole proof, and it holds for every input rather than for 300 sampled ones.

The random suite checks it over ranges; the argument settles it. This is the
second function in the project where the symbolic analysis proves what the
random suite samples, after US18's scale invariance - and the pair is worth
noting because **both are properties a reader assumes without being told.** An
index that was not monotone in complexity would be worse than no index.

### Finding 4 - nothing calls it

`FunctionRecord.maintainability` has existed since Sprint 0 and no code fills
it. `review_file` completes six fields per record and this is not one of them,
so **US16 is unreachable from `main`**: not a dead branch but a dead function.

The same is true of US06 and US32, the other two stories reinstated in this
cycle. All three were written to fill fields the model has always carried, and
until something fills them the fields read as defaults. Six lines in
`review_file` would change that, and the review's action list carries it.
"""

import pytest

from core.complexity import (
    MAX_MAINTAINABILITY,
    MIN_MAINTAINABILITY,
    maintainability_index,
)

WITNESSES = (
    ("P1", (-1, 10, 10), ValueError, "cc"),
    ("P2", (5, -1, 10), ValueError, "loc"),
    ("P3", (5, 10, -1), ValueError, "comment_ratio_percent"),
    ("P4", (5, 10, 101), ValueError, "comment_ratio_percent"),
    ("P5", (1, 5, 20), None, 100),
    ("P6", (60, 200, 0), None, 0),
    ("P7", (5, 50, 20), None, 90),
)


def test_every_witness_takes_its_path():
    for name, args, raises, expected in WITNESSES:
        if raises is None:
            assert maintainability_index(*args) == expected, name
        else:
            with pytest.raises(raises) as caught:
                maintainability_index(*args)
            assert expected in str(caught.value), name


# --------------------------------------------------------------------------
# Finding 1 - where each clamp can be reached from.
# --------------------------------------------------------------------------


def test_the_high_clamp_is_unreachable_past_twenty_four_decisions():
    # at cc = 25 the raw value is exactly 100, which takes neither clamp;
    # above it the raw value is always below 100, so b5 is never true
    for cc in range(25, 60):
        for loc in (0, 50, 200):
            raw = 100 - 2 * cc - loc // 5 + 50
            assert raw <= MAX_MAINTAINABILITY
            assert maintainability_index(cc, loc, 100) == max(raw, 0)
    for cc in range(26, 60):
        assert maintainability_index(cc, 0, 100) < MAX_MAINTAINABILITY


def test_the_high_clamp_is_reachable_below_it():
    assert maintainability_index(24, 0, 100) == MAX_MAINTAINABILITY
    assert maintainability_index(0, 0, 2) == MAX_MAINTAINABILITY


def test_the_smallest_witness_for_each_clamp():
    assert maintainability_index(0, 0, 2) == MAX_MAINTAINABILITY   # raw 101
    assert maintainability_index(51, 0, 0) == MIN_MAINTAINABILITY  # raw -2


def test_the_low_clamp_needs_more_than_fifty_decisions_at_no_cost_elsewhere():
    assert maintainability_index(50, 0, 0) == MIN_MAINTAINABILITY  # exactly 0
    assert maintainability_index(49, 0, 0) == 2


# --------------------------------------------------------------------------
# Finding 2 - the collapse, and what the measure cannot detect.
# --------------------------------------------------------------------------


def test_five_consecutive_lengths_are_indistinguishable():
    for base in (0, 5, 40, 195):
        values = {maintainability_index(5, base + offset, 20)
                  for offset in range(0, 5)}
        assert len(values) == 1


def test_two_consecutive_ratios_are_indistinguishable():
    for base in (0, 2, 40, 98):
        values = {maintainability_index(5, 50, base + offset)
                  for offset in range(0, 2)}
        assert len(values) == 1


def test_the_smallest_detectable_change_in_each_argument():
    base = maintainability_index(10, 50, 50)
    assert maintainability_index(11, 50, 50) != base        # 1 decision
    assert maintainability_index(10, 54, 50) == base        # 4 lines: nothing
    assert maintainability_index(10, 55, 50) != base        # 5 lines
    assert maintainability_index(10, 50, 51) == base        # 1 point: nothing
    assert maintainability_index(10, 50, 52) != base        # 2 points


def test_the_output_space_is_one_hundred_and_one_values():
    seen = set()
    for cc in range(0, 61, 3):
        for loc in range(0, 401, 20):
            for ratio in range(0, 101, 5):
                seen.add(maintainability_index(cc, loc, ratio))
    assert seen <= set(range(MIN_MAINTAINABILITY, MAX_MAINTAINABILITY + 1))
    assert len(seen) > 50                      # a wide spread, bounded at 101


# --------------------------------------------------------------------------
# Finding 3 - monotonicity, from the three signs.
# --------------------------------------------------------------------------


def test_monotone_in_each_argument_over_the_whole_range():
    for loc, ratio in ((0, 0), (50, 20), (200, 100)):
        previous = MAX_MAINTAINABILITY + 1
        for cc in range(0, 80):
            current = maintainability_index(cc, loc, ratio)
            assert current <= previous
            previous = current
    for cc, ratio in ((0, 0), (10, 50), (30, 100)):
        previous = MAX_MAINTAINABILITY + 1
        for loc in range(0, 400):
            current = maintainability_index(cc, loc, ratio)
            assert current <= previous
            previous = current
    for cc, loc in ((0, 0), (10, 50), (30, 200)):
        previous = MIN_MAINTAINABILITY - 1
        for ratio in range(0, 101):
            current = maintainability_index(cc, loc, ratio)
            assert current >= previous
            previous = current


def test_the_formula_holds_wherever_no_clamp_applies():
    for cc in range(0, 40, 3):
        for loc in range(0, 300, 17):
            for ratio in range(0, 101, 7):
                raw = 100 - 2 * cc - loc // 5 + ratio // 2
                if MIN_MAINTAINABILITY <= raw <= MAX_MAINTAINABILITY:
                    assert maintainability_index(cc, loc, ratio) == raw


# --------------------------------------------------------------------------
# Finding 4 - nothing calls it.
# --------------------------------------------------------------------------


def test_no_module_in_the_runtime_calls_this_function():
    import os

    callers = []
    for folder in ("core", "cli", "model"):
        for name in os.listdir(folder):
            if name.endswith(".py") and name != "complexity.py":
                source = open(os.path.join(folder, name), encoding="utf-8").read()
                if "maintainability_index(" in source:
                    callers.append(name)
    assert callers == []


def test_the_field_it_would_fill_is_still_at_its_default():
    from model.function_record import FunctionRecord

    record = FunctionRecord("f", 1, 10, 2, 1, 0, 0, 0, 0, 40, 0)
    assert record.maintainability == 0         # the default, not a measure
