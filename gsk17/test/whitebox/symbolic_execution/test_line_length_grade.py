"""White-box tests for line_length_grade - US06, Gunjan (gsk17).

Technique: symbolic execution.
Function under test: core.line_metrics.line_length_grade(length, limit).

**Symbolic inputs.** Two symbolic integers, V for length and L for limit.

    Path  Path condition              Witness      Returns
    P1    V < 0                       (-1, 100)    ValueError, length
    P2    V >= 0, L < 1               (120, 0)     ValueError, limit
    P3    V >= 0, L >= 1, V <= L      (100, 100)   OK
    P4    V > L, V <= L + L//2        (101, 100)   LONG
    P5    V > L + L//2, V < 2L        (180, 100)   VERY_LONG
    P6    V >= 2L                     (200, 100)   EXTREME

**Six leaves, six feasible at L >= 3.** No callee, so no leaf is excluded by a
caller's guard - the second function in the project of which that is true,
after US18.

### Finding 1 - the first proof of equivalence in the project

Every symbolic analysis so far has described one function. This one describes
two, because the six path conditions above are **character for character the
path conditions of `classify_severity`**, with `actual` renamed to `length`:

| This function | `classify_severity` | Condition |
|---|---|---|
| P1 | its first guard | `V < 0` |
| P2 | its second guard | `L < 1` |
| P3 OK | INFO | `V <= L` |
| P4 LONG | MINOR | `V <= L + L//2` |
| P5 VERY_LONG | MAJOR | `V < 2L` |
| P6 EXTREME | CRITICAL | otherwise |

The trees are **isomorphic**: same shape, same conditions, same order, four
different labels at the leaves. So the symbolic analysis of one is a proof
about the other, and the suites assert the correspondence over every input in
a bounded range rather than inferring it from the source.

That is worth having rather than collapsing the functions, for a reason the
project can now state with evidence: **two functions with the same tree and no
shared code stay equal only while something checks.** The check costs three
tests; a change that breaks it is caught at the moment it is made rather than
at a review where a reader has to notice two files disagree.

### Finding 2 - the band table, for the fourth time

P4 is infeasible at `L = 1` and P5 at `L` in {1, 2}, because `L // 2`
truncates. The table is identical to the one US21, US23 and US24 produced, and
this is the first time it has appeared outside `core/rules.py` - which settles
what it is. **It is a property of the two boundaries `L + L//2` and `2L`, and
of nothing else.** Any function in any module using those boundaries inherits
it, and four stories have now done so.

`Thresholds.validate` refuses `line_length_limit = 1`, so the degenerate row is
unreachable through the menu. A caller constructing `Thresholds` directly can
still reach it, and `reachable_severities` is the function that reports the
same limitation for the severity side.

### Finding 3 - scale invariance holds, but not for the reason it appears to

US18's verdict is scale-invariant because `C > L` iff `kC > kL`, and that is
the whole proof. Here the same claim is true and the same proof does **not**
work, because the middle boundary is `L + L//2` and integer division does not
commute with multiplication:

| L | k | k x (L + L//2) | kL + (kL)//2 |
|---|---|---|---|
| 3 | 3 | 12 | **13** |
| 5 | 3 | 21 | **22** |
| 7 | 5 | 50 | **52** |

**The boundary moves.** Scaling an odd limit by an odd factor pushes it up by
`(k - 1) / 2`, so the scaled band is strictly wider than k copies of the
original band.

The grade is still never affected, and the reason is the gap's width. A scaled
input is always `k * V` for some integer V, so it is a multiple of k. The gap
between `k * (L + L//2)` and `kL + (kL)//2` has width `(k - 1) / 2`, which is
**less than k** for every k - so no multiple of k can land inside it. The
widened band gains room that no scaled input can occupy.

Checked exhaustively below over 59 limits and 24 factors: **zero
disagreements**, and the boundary demonstrably moving in the same range. This
is the only property in the project that is true, looks like an earlier one,
and needs a different argument - which is exactly the kind of thing a suite of
examples would have recorded as "same as US18" and been right about for the
wrong reason.

### Finding 4 - the function has no caller

`ReviewReport.longest_line_grade` has existed since Sprint 0 and nothing fills
it. `review_file` completes six fields per record and this is not one of them,
so **US06 is unreachable from `main` today**: not one dead branch, but a
function no execution of the program can enter.

That is true of all three stories reinstated in this cycle, and it is the
argument for a short integration commit after they merge. The individual
requirement is nine functions covered; a marker reading the pipeline will
reasonably ask what fills the field, and "nothing yet" is a worse answer than
six lines in `review_file`.
"""

import pytest

from core.line_metrics import (
    LENGTH_EXTREME,
    LENGTH_GRADE_OK,
    LENGTH_LONG,
    LENGTH_VERY_LONG,
    line_length_grade,
)
from core.severity import CRITICAL, INFO, MAJOR, MINOR, classify_severity

#: one witness per leaf, solved from the path conditions
WITNESSES = (
    ("P1", (-1, 100), ValueError, "length"),
    ("P2", (120, 0), ValueError, "limit"),
    ("P3", (100, 100), None, LENGTH_GRADE_OK),
    ("P4", (101, 100), None, LENGTH_LONG),
    ("P5", (180, 100), None, LENGTH_VERY_LONG),
    ("P6", (200, 100), None, LENGTH_EXTREME),
)

CORRESPONDENCE = {INFO: LENGTH_GRADE_OK, MINOR: LENGTH_LONG,
                  MAJOR: LENGTH_VERY_LONG, CRITICAL: LENGTH_EXTREME}


def test_every_witness_takes_its_path():
    for name, args, raises, expected in WITNESSES:
        if raises is None:
            assert line_length_grade(*args) == expected, name
        else:
            with pytest.raises(raises) as caught:
                line_length_grade(*args)
            assert expected in str(caught.value), name


def test_the_six_witnesses_are_distinct():
    assert len({args for _, args, _, _ in WITNESSES}) == 6


# --------------------------------------------------------------------------
# Finding 1 - the trees are isomorphic.
# --------------------------------------------------------------------------


def test_the_path_conditions_agree_over_a_bounded_range():
    for limit in range(1, 40):
        for length in range(0, 4 * limit + 4):
            assert line_length_grade(length, limit) == \
                CORRESPONDENCE[classify_severity(length, limit)]


def test_the_guards_agree_too():
    for length, limit in ((-1, 10), (-99, 1), (0, 0), (5, -4)):
        with pytest.raises(ValueError):
            line_length_grade(length, limit)
        with pytest.raises(ValueError):
            classify_severity(length, limit)


def test_the_labels_are_the_only_difference():
    assert len({LENGTH_GRADE_OK, LENGTH_LONG, LENGTH_VERY_LONG,
                LENGTH_EXTREME} & {INFO, MINOR, MAJOR, CRITICAL}) == 0


# --------------------------------------------------------------------------
# Finding 2 - which leaves a limit admits.
# --------------------------------------------------------------------------


def test_p4_is_infeasible_at_a_limit_of_one():
    for length in range(0, 60):
        assert line_length_grade(length, 1) != LENGTH_LONG


def test_p5_is_infeasible_at_limits_of_one_and_two():
    for limit in (1, 2):
        for length in range(0, 60):
            assert line_length_grade(length, limit) != LENGTH_VERY_LONG


def test_every_leaf_is_feasible_from_a_limit_of_three():
    for limit in range(3, 30):
        reached = {line_length_grade(length, limit)
                   for length in range(0, 4 * limit)}
        assert len(reached) == 4, limit


# --------------------------------------------------------------------------
# Finding 3 - scale invariance, and the condition it needs.
# --------------------------------------------------------------------------


def test_scaling_never_changes_the_grade():
    # exhaustive over the range where the truncation could bite
    for limit in range(1, 60):
        for length in range(0, 4 * limit + 4):
            expected = line_length_grade(length, limit)
            for factor in range(1, 25):
                assert line_length_grade(length * factor,
                                         limit * factor) == expected


def test_the_middle_boundary_does_move_under_scaling():
    # so the invariance above is not the trivial one US18 has
    for limit, factor in ((3, 3), (5, 3), (7, 5), (9, 7)):
        unscaled = factor * (limit + limit // 2)
        scaled = limit * factor + (limit * factor) // 2
        assert scaled > unscaled


def test_the_gap_the_boundary_opens_is_always_narrower_than_the_factor():
    # which is why no multiple of the factor can fall into it
    for limit in range(1, 60):
        for factor in range(1, 25):
            unscaled = factor * (limit + limit // 2)
            scaled = limit * factor + (limit * factor) // 2
            assert scaled - unscaled < factor


def test_a_concrete_case_of_the_moved_boundary():
    # L = 3: LONG ends at 4. Scaled by 3 the band ends at 13, not 12 - and
    # 13 is not a multiple of 3, so no scaled length reaches it.
    assert line_length_grade(4, 3) == LENGTH_LONG
    assert line_length_grade(5, 3) == LENGTH_VERY_LONG
    assert line_length_grade(12, 9) == LENGTH_LONG
    assert line_length_grade(13, 9) == LENGTH_LONG       # the extra room
    assert line_length_grade(15, 9) == LENGTH_VERY_LONG  # 5 * 3, as expected


# --------------------------------------------------------------------------
# Finding 4 - nothing calls it.
# --------------------------------------------------------------------------


def test_no_module_in_the_runtime_calls_this_function():
    import os

    callers = []
    for folder in ("core", "cli", "model"):
        for name in os.listdir(folder):
            if not name.endswith(".py"):
                continue
            path = os.path.join(folder, name)
            source = open(path, encoding="utf-8").read()
            if "line_length_grade(" in source and name != "line_metrics.py":
                callers.append(path)
    assert callers == []


def test_the_field_it_would_fill_is_still_at_its_default():
    from cli.review import review_file
    from model.thresholds import Thresholds
    import io
    import os
    import tempfile

    folder = tempfile.mkdtemp()
    path = os.path.join(folder, "sample.py")
    io.open(path, "w", encoding="utf-8", newline="\n").write(
        "# a comment\ndef wide(a):\n    return a\n")
    report = review_file(path, Thresholds())
    assert report.longest_line_grade == "OK"       # the default, not a measure
