"""White-box tests for load_history - US36b, Harshita (hcg22).

Technique: concolic (dynamic symbolic) execution, inter-procedural by inlining.
Function under test: core.storage.load_history(path).

Seeded with **a file `save_review` actually wrote** - one review of `a.py` with
two function records and one issue, four lines - rather than with a contrived
one. That choice is the first finding.

    It.  Input file                              Leaves        Negated          Next
    1    REPORT, FUNC, FUNC, ISSUE               Q3 Q5 Q5 Q6   tag = FUNC       make the last line FUNC
    2    REPORT, FUNC, FUNC, FUNC                Q3 Q5 Q5 Q5   C != none        drop the REPORT
    3    FUNC                                    Q4            R                make it unreadable
    4    junk                                    Q2            F = "REPORT"     retag it
    5    REPORT|a.py|x|8|5|85|B|                 Q1 (d2)        a digit field    empty it
    6    REPORT|a.py||8|5|85|B|                  Q1 (d1)        the arity        shorten it
    7    REPORT|a.py|40|8|5                      Q1 (c3)        tag is known     unknown tag
    8    SUMMARY|1|2|3                           Q2 (c2)        a line exists    empty the file
    9    (empty file)                            P3, no lines   open succeeds    remove the file
    10   (missing path)                          P1             FileNotFound     a directory
    11   (a directory)                           P2             none             -

Eleven iterations, **every feasible leaf, no backtracking, and one negation
refused.**

### Finding 1 - the solver's output is a document, not a tuple

Every concolic walk in this project so far has negated a condition and asked
for an integer: a longer line, a deeper function, a smaller limit. Here each
negation asks for **a file**, and a file has to stay consistent with the
conditions the earlier lines already decided.

That changes the cost of a step. Negating line 4's `tag == TAG_FUNC` leaves
lines 1 to 3 fixed, so the new input is the old file with one line rewritten -
cheap. Negating line 4's `current is none` cannot be done by editing line 4 at
all: it requires that **no earlier line left a review open**, so the prefix has
to change too, and iteration 3 drops to a single-line file because that is the
smallest input satisfying the new prefix.

**A path condition over a sequence constrains the whole sequence**, and that is
the first structural difference between this walk and the ten before it. It is
also why the walk shrinks rather than grows: the shortest file satisfying a
prefix is usually the easiest one to write down.

### Finding 2 - the seed is in the only region `save_review` can produce, and
every other iteration leaves it

Iteration 1 is a file this project wrote. Iterations 2 to 11 are files **no part
of this project can produce**: `save_review` emits a REPORT line before its
records, always terminates each line, and never writes a non-digit into a count.

So ten of the eleven inputs are outside the range of the only writer. That is
not a criticism of the walk - it is the function's purpose. `load_history`
exists to survive files that `save_review` did not write: hand-edited ones,
truncated ones, ones a crash left half-flushed.

Stated as a property of the pair: **`save_review` and `load_history` are
inverse on a vanishingly small part of this function's input space, and the
whole of the story's value is in the rest of it.** The round-trip tests in the
black-box suite cover the small part; this walk covers the rest.

### Finding 3 - the one refused negation, and the third dead branch

Iteration 3 reaches `parsed is None` and negating `R` asks for an unreadable
line, which is satisfiable four ways. Negating **c1** - asking for a line that
*is* None - is not satisfiable at all: the lines come from `splitlines()`, which
returns strings.

The solver refuses, no input is produced, and the branch is proved dead through
this caller. It joins US13 `nesting_penalty`'s dead guard and US09
`scan_file`'s `relative > 0`, making **three refused negations in the
project** - but it is the first proved by a postcondition rather than by an
unsatisfiable system of inequalities.

Concolic testing cannot normally prove a negative. It can here for the usual
reason - the per-line tree is finite and loop-free - and the argument costs one
sentence rather than a solver call, which is worth noticing: **the cheapest
proof in the project is the one that did not need arithmetic.**

### Finding 4 - iterations 5 to 8 walk the callee, not the caller

Four consecutive iterations change nothing about `load_history`'s own
decisions: all four lines are unreadable, and the walk is exploring *why*
inside `parse_record_line`. The caller cannot tell them apart - Finding 3 of
the symbolic suite - so from the caller's point of view iterations 5 to 8 are
one leaf visited four times.

That is what inter-procedural analysis by inlining buys and what it costs. It
finds the four causes, and it spends four iterations on a distinction the
program deliberately discards. Recorded because the hours matter: **roughly a
third of this walk explored a difference the function is designed not to
report.**

### Finding 5 - the walk unwinds outward, as every walk in this project has

Iterations 9, 10 and 11 leave the loop, then the file, then the call: an empty
file, a missing path, a directory. The outermost guards are negated last
because nothing else is left, which is the same inside-out ordering US18 and
US38 recorded on the same day.

Three functions with nothing in common, three walks that reach their guards in
the final iterations. **The guards are never the hard part**; they are simply
the last thing a systematic walk gets to.

### What the walk does not reach

The tag asymmetry. A FUNC line retagged REPORT takes Q3 - a correct leaf, by a
correct path, producing a wrong history. There is no condition to negate,
because nothing in the program disagrees with anything, so no number of
iterations finds it. Pinned in the black-box suite instead.
"""

import io
import os

import pytest

from core.severity import MAJOR
from core.storage import load_history, save_review
from model.function_record import FunctionRecord
from model.issue import Issue
from model.review_report import ReviewReport


def _record(name="withdraw", start=12):
    return FunctionRecord(name, start, 20, 3, 2, 4, 1, 2, 1, 70, 0,
                          cc=5, rating="OK")


def _issue():
    return Issue("CC001", MAJOR, 12, "complexity 14 exceeds limit 10")


def _seed_file(tmp_path):
    """Iteration 1: a file save_review wrote, not one written by hand."""
    path = str(tmp_path / "reviews.dat")
    report = ReviewReport("a.py", 40, 8, 5,
                          [_record("alpha", 1), _record("beta", 30)],
                          [_issue()], 85, "B", timestamp="2026-12-15T09:00:00")
    written = save_review(report, path)
    return path, written


def _write(tmp_path, lines, name):
    path = tmp_path / name
    text = "" if not lines else "\n".join(lines) + "\n"
    io.open(str(path), "w", encoding="utf-8", newline="\n").write(text)
    return str(path)


#: iterations 2 to 9, as files of lines
WALK = (
    ("2", ["REPORT|a.py|40|8|5|85|B|", "FUNC|alpha|1|20|3|2|5|OK",
           "FUNC|beta|30|20|3|2|5|OK", "FUNC|gamma|60|20|3|2|5|OK"], 1, 0),
    ("3", ["FUNC|alpha|1|20|3|2|5|OK"], 0, 1),
    ("4", ["junk"], 0, 1),
    ("5", ["REPORT|a.py|x|8|5|85|B|"], 0, 1),
    ("6", ["REPORT|a.py||8|5|85|B|"], 0, 1),
    ("7", ["REPORT|a.py|40|8|5"], 0, 1),
    ("8", ["SUMMARY|1|2|3"], 0, 1),
    ("9", [], 0, 0),
)


def test_iteration_1_the_seed_is_a_file_save_review_wrote(tmp_path):
    path, written = _seed_file(tmp_path)
    reports, rejected = load_history(path)
    assert rejected == 0
    assert len(reports) == 1
    assert len(reports[0].records) == 2
    assert len(reports[0].issues) == 1
    assert 1 + 2 + 1 == written


def test_every_iteration_the_walk_produced(tmp_path):
    for name, lines, expected_reports, expected_rejected in WALK:
        path = _write(tmp_path, lines, "it%s.dat" % name)
        reports, rejected = load_history(path)
        assert len(reports) == expected_reports, name
        assert rejected == expected_rejected, name


def test_iteration_10_a_missing_path():
    assert load_history(os.path.join("no", "such", "history.dat")) == ([], 0)


def test_iteration_11_a_directory(tmp_path):
    with pytest.raises(OSError):
        load_history(str(tmp_path))


# --------------------------------------------------------------------------
# Finding 1 - a negation on one line constrains the lines before it.
# --------------------------------------------------------------------------


def test_negating_the_tag_test_rewrites_one_line(tmp_path):
    # iteration 1 -> 2: the prefix is untouched, one line changes
    before = ["REPORT|a.py|40|8|5|85|B|", "FUNC|alpha|1|20|3|2|5|OK",
              "ISSUE|CC001|MAJOR|12|m"]
    after = ["REPORT|a.py|40|8|5|85|B|", "FUNC|alpha|1|20|3|2|5|OK",
             "FUNC|beta|30|20|3|2|5|OK"]
    first = load_history(_write(tmp_path, before, "before.dat"))
    second = load_history(_write(tmp_path, after, "after.dat"))
    assert first[1] == second[1] == 0
    assert len(first[0][0].issues) == 1 and len(first[0][0].records) == 1
    assert len(second[0][0].issues) == 0 and len(second[0][0].records) == 2


def test_negating_the_state_test_requires_a_different_prefix(tmp_path):
    # iteration 2 -> 3: `current is none` cannot be reached by editing the last
    # line, because every earlier REPORT line leaves a review open
    with_report = ["REPORT|a.py|40|8|5|85|B|", "FUNC|alpha|1|20|3|2|5|OK"]
    without = ["FUNC|alpha|1|20|3|2|5|OK"]
    assert load_history(_write(tmp_path, with_report, "with.dat"))[1] == 0
    assert load_history(_write(tmp_path, without, "without.dat"))[1] == 1


# --------------------------------------------------------------------------
# Finding 2 - only the seed is in save_review's range.
# --------------------------------------------------------------------------


def test_only_the_seed_round_trips(tmp_path):
    path, written = _seed_file(tmp_path)
    reports, rejected = load_history(path)
    accounted = sum(1 + len(r.records) + len(r.issues) for r in reports)
    assert accounted + rejected == written
    assert rejected == 0

    # every later iteration is a file this project cannot write
    for name, lines, _, expected_rejected in WALK[1:]:
        later = _write(tmp_path, lines, "range%s.dat" % name)
        assert load_history(later)[1] == expected_rejected


def test_what_save_review_writes_is_never_rejected(tmp_path):
    path = str(tmp_path / "many.dat")
    written = 0
    for index in range(4):
        written += save_review(
            ReviewReport("f%d.py" % index, 40, 8, 5, [_record()], [_issue()],
                         85, "B"), path)
    reports, rejected = load_history(path)
    assert rejected == 0
    assert sum(1 + len(r.records) + len(r.issues) for r in reports) == written


# --------------------------------------------------------------------------
# Finding 3 - the refused negation.
# --------------------------------------------------------------------------


def test_no_file_produces_a_none_line(tmp_path):
    lines = [line for _, file_lines, _, _ in WALK for line in file_lines]
    path = _write(tmp_path, lines + ["", "|", "REPORT"], "all.dat")
    load_history(path)                              # must not raise
    for line in io.open(path, encoding="utf-8").read().splitlines():
        assert isinstance(line, str)


# --------------------------------------------------------------------------
# Finding 4 - four iterations on a distinction the caller discards.
# --------------------------------------------------------------------------


def test_iterations_five_to_eight_are_one_leaf_to_the_caller(tmp_path):
    answers = set()
    for name, lines, _, _ in WALK[3:7]:
        path = _write(tmp_path, lines, "cause%s.dat" % name)
        reports, rejected = load_history(path)
        answers.add((len(reports), rejected))
    assert answers == {(0, 1)}
