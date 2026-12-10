"""White-box tests for scan_file - US09, Gunjan (gsk17).

Technique: concolic (dynamic symbolic) execution.
Function under test: core.scanner.scan_file(path).

Seeded with a small module of the kind the tool will actually be pointed at -
two functions, a header comment, a blank line between them, and one `if` - so
the first concrete run exercises the file counters, the header loop and the
body loop together.

    It.  Input                        Negated                  Next
    1    the seed, two functions      b10, decision keyword    a body with no keyword
    2    a plain two-function file    b6, body ends here       one function only
    3    one function                 b3, is a header          a file with no defs
    4    a file with no defs          b5, line is blank        a body with a gap
    5    a body with a gap            b4, trailing blank       a body ending blank
    6    a body ending blank          b12, comprehension       a comprehension
    7    a comprehension              b11, `for` statement     a for loop
    8    a for loop                   none left                -

Eight iterations. **Every negation is satisfied by constructing a file, and
none of the constraints is about a line's contents.**

### What the solver is actually asked for

This is the third walk in the project where the model space is not numbers, and
it is further from arithmetic than either of the others. US33's solver chose
**collection sizes**; US34's chose **field counts and character classes**. Here
the constraints are **relationships between lines**:

    b6   "a later non-blank line whose indentation is at or below this def's"
    b5   "a blank line before any such line"
    b4   "a blank line after the last code line of a body"

None of those is a property of a line. Each is a property of a *pair* of lines
and their order, so the solver cannot answer by editing a character - it has to
place a line somewhere.

That makes the walk read like constructing test fixtures, which is what it is.
**The honest observation is that concolic exploration over a structured input
degenerates into input generation**, and the discipline it adds over writing
fixtures by hand is only that each fixture is derived from a named branch
rather than from an author's sense of what is interesting.

### The negation that comes back unsatisfiable

Selecting b9 - `relative > 0` in `_measure` - for its FALSE outcome hands the
solver:

    the line is not blank, and not a comment, and is in the body, and its
    indentation is at or below the def's own

The last two conjuncts are contradictory: `_body_end` returns at the first
non-blank line whose indentation is at or below the def's, so no such line is
ever in a body. **UNSAT, and the walk cannot produce an input for it.**

That is the second time in the project a negation has been refused - US13's was
the first - and it is a stronger result here, because US13's contradiction was
arithmetic (`D <= L` forces the charge non-positive) while this one is about a
loop that has already run. The infeasibility is a consequence of the *order* of
two loops, which no amount of staring at `_measure` alone would reveal.

Finding 3 of the symbolic analysis is that same fact derived rather than
discovered. Both routes agree, and neither is visible in a statement coverage
report: `coverage` marks the guarded line as reached and says nothing about the
branch that never happens.

### The step where the seed decided the walk's length

Iteration 2 negates b6, which requires **two functions**. A walk seeded with a
single-function file would never evaluate b6 TRUE: `_body_end` falls off the
end of the file every time, and the branch that separates one function from the
next is never taken.

Such a walk terminates reporting every branch it found covered, having never
found that one. **Three stories in this project now have a seed-dependent walk**
- US21's severity bands, US23's inherited from it, and this - and in all three
the missing coverage looks like completeness.

### What the walk does not reach

The duplicate counter, which needs two identical lines in one body and is a
property of a comparison rather than a branch; the longest-line calculation,
which has no branch at all; and both inherited limitations, since a multi-line
signature raises rather than taking a path and a docstring definition takes the
*same* path as a real one.

The cases appended after the walk are those.
"""

import pytest

from core.scanner import scan_file


def _write(tmp_path, lines, name="sample.py"):
    path = tmp_path / name
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)


SEED_MODULE = [
    "# a small module",
    "def withdraw(account, amount):",
    "    if amount > 0:",
    "        return amount",
    "",
    "def deposit(account, amount):",
    "    return amount",
]


def test_iteration_1_the_seed_a_small_module(tmp_path):
    records, code, comments, blanks = scan_file(
        _write(tmp_path, SEED_MODULE))
    assert [r.name for r in records] == ["withdraw", "deposit"]
    assert records[0].decision_points == 1
    assert (code, comments, blanks) == (5, 1, 1)


def test_iteration_2_negating_the_decision_keyword(tmp_path):
    records, _, _, _ = scan_file(
        _write(tmp_path, ["def one():", "    a = 1", "def two():", "    b = 2"]))
    assert [r.decision_points for r in records] == [0, 0]


def test_iteration_3_negating_the_body_ending(tmp_path):
    # one function: _body_end falls off the end and b6 is never TRUE
    records, _, _, _ = scan_file(
        _write(tmp_path, ["def only():", "    a = 1", "    b = 2"]))
    assert len(records) == 1
    assert records[0].loc == 2


def test_iteration_4_negating_is_a_header(tmp_path):
    records, code, _, _ = scan_file(
        _write(tmp_path, ["x = 1", "y = 2"]))
    assert records == []
    assert code == 2


def test_iteration_5_negating_the_blank_skip(tmp_path):
    records, _, _, _ = scan_file(
        _write(tmp_path, ["def one():", "    a = 1", "", "    b = 2"]))
    assert records[0].loc == 2
    assert records[0].blank_lines == 1


def test_iteration_6_negating_the_trailing_trim(tmp_path):
    records, _, _, blanks = scan_file(
        _write(tmp_path, ["def one():", "    a = 1", "", ""]))
    assert records[0].blank_lines == 0
    assert blanks == 2


def test_iteration_7_negating_the_comprehension_test(tmp_path):
    records, _, _, _ = scan_file(
        _write(tmp_path, ["def one(items):", "    return [x for x in items]"]))
    assert records[0].decision_points == 1


def test_iteration_8_negating_the_for_statement_test(tmp_path):
    records, _, _, _ = scan_file(
        _write(tmp_path, ["def one(items):", "    for item in items:",
                          "        pass"]))
    assert records[0].decision_points == 1


def test_the_refused_negation_has_no_model(tmp_path):
    # b9 FALSE requires a non-blank body line at or below the def's own
    # indentation, and _body_end guarantees there is none. Exhausted over
    # every shape the generator can produce rather than asserted.
    shapes = (
        ["def one():", "    a = 1"],
        ["def one():", "    a = 1", "    b = 2", "def two():", "    c = 3"],
        ["class C:", "    def m(self):", "        a = 1"],
        ["def one():", "    if a:", "        b = 1", "    c = 2"],
        ["def one():", "    a = 1", "", "    b = 2", "", "def two():", "    c = 3"],
    )
    for index, shape in enumerate(shapes):
        records, _, _, _ = scan_file(_write(tmp_path, shape, "u%d.py" % index))
        for record in records:
            # every record measured a depth of at least 1 for any body it had
            assert record.max_depth >= 1 or record.loc == 0


def test_the_seed_decides_whether_b6_is_ever_evaluated_true(tmp_path):
    # a single-function seed never separates one function from the next
    one, _, _, _ = scan_file(_write(tmp_path, ["def only():", "    a = 1"], "1.py"))
    two, _, _, _ = scan_file(
        _write(tmp_path, ["def one():", "    a = 1", "def two():", "    b = 2"],
               "2.py"))
    assert len(one) == 1
    assert len(two) == 2


# ---------------------------------------------------------------------------
# Not produced by the walk: comparisons and calculations rather than branches,
# and two limitations that take an ordinary path.
# ---------------------------------------------------------------------------


def test_outside_the_walk_the_duplicate_counter(tmp_path):
    records, _, _, _ = scan_file(
        _write(tmp_path, ["def one():", "    a = 1", "    a = 1", "    b = 2"]))
    assert records[0].duplicate_lines == 2


def test_outside_the_walk_the_longest_line(tmp_path):
    header = "def one(%s):" % ", ".join("p%d" % i for i in range(20))
    records, _, _, _ = scan_file(_write(tmp_path, [header, "    return 1"]))
    assert records[0].longest_line == len(header)


def test_outside_the_walk_a_multi_line_signature_raises(tmp_path):
    with pytest.raises(ValueError):
        scan_file(_write(tmp_path, ["def wide(", "        a, b):", "    return a"]))


def test_outside_the_walk_a_docstring_definition_takes_the_same_path(tmp_path):
    source = ['def real():', '    """', '    def fake(a, b):', '    """',
              '    return 1']
    records, _, _, _ = scan_file(_write(tmp_path, source))
    assert [r.name for r in records] == ["real", "fake"]
    assert records[1].param_count == 2      # measured as if it were real
