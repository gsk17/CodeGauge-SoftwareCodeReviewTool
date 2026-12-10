"""Black-box tests for scan_file - US09, Gunjan (gsk17).

Technique: equivalence partitioning with boundary value analysis.
Function under test: core.scanner.scan_file(path).

**The keystone of the project.** Everything built in Sprints 1 and 2 consumes
integers; nothing until now produced them from a file. `scan_file` reads a
source file once and returns the measurements every later stage works on.

    R1  one function                  -> one record, counts for the whole file
    R2  several functions             -> one record each, in file order
    R3  no function definitions       -> no records, file counts still correct
    R4  an empty file                 -> no records, all counts zero
    R5  comments only                 -> no records, comment_lines only
    R6  a method                      -> param_count excludes self
    R7  a nested definition           -> its own record, line-based
    R8  the path does not exist       -> OSError
    R9  the path is a directory       -> OSError

### What it returns, and why it is not a ReviewReport

    (records, code_lines, comment_lines, blank_lines)

A four-tuple, not a half-filled `ReviewReport`. The report also needs issues, a
score and a grade, and inventing empty values for them here would make a report
that looks complete and is not - the argument US34 made for returning
`(tag, values)` rather than a partly-built object. **US37 `review_file`
assembles the report; this function supplies the numbers.**

### Which FunctionRecord fields this fills

The eleven the scanner can measure by reading lines:

    name, start_line, loc, param_count, max_depth, decision_points,
    bool_operators, comment_lines, blank_lines, longest_line, duplicate_lines

`cc`, `rating` and the derived metrics keep their defaults. `FunctionRecord`
has said since Sprint 0 that those are "filled in by the complexity stage",
and US37 is that stage. **A record out of `scan_file` is deliberately
incomplete, and the fields it leaves alone are the ones another story owns.**

### Where a function ends

A function's body runs from its `def` line to the line before the next line at
or below the `def`'s own indentation. That is the only rule a line-based
scanner can apply, and it has two consequences worth naming.

**A nested definition is its own record (R7).** `scan_file` does not know that
an inner `def` belongs to an outer one, so both are measured and the outer
one's `loc` includes the inner one's lines. Reporting a nested function
separately is defensible - it has its own complexity and its own parameters -
and double-counting its lines in the parent is not something a line-based scan
can avoid.

**Trailing blank lines belong to the function above them.** A blank line is not
"at or below" any indentation, so the body extends to the last non-blank line
before the next definition. R4's counts and the boundary tests below pin this.

### Two limitations inherited from the functions it calls

`is_function_header` does not track string state, so a line inside a
triple-quoted block that looks like a definition is read as one. And
`count_parameters` raises on an unbalanced parameter list, so **a signature
split across lines stops the scan** rather than being counted.

Both are documented in `is_function_header` and `count_parameters` and neither
is new here. What is new is that this is the first function that meets real
source, where a multi-line signature is ordinary rather than hypothetical.
**R10 pins the behaviour** so it is known rather than discovered.
"""

import pytest

from core.scanner import scan_file


def _write(tmp_path, text, name="sample.py"):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return str(path)


def test_r1_one_function_gives_one_record(tmp_path):
    source = (
        "def withdraw(account, amount):\n"
        "    # take money out\n"
        "    if amount > 0:\n"
        "        return amount\n"
        "    return 0\n"
    )
    records, code, comments, blanks = scan_file(_write(tmp_path, source))
    assert len(records) == 1
    assert records[0].name == "withdraw"
    assert records[0].start_line == 1
    assert (code, comments, blanks) == (4, 1, 0)


def test_r2_several_functions_in_file_order(tmp_path):
    source = (
        "def alpha():\n"
        "    return 1\n"
        "\n"
        "def beta(a, b):\n"
        "    return a + b\n"
        "\n"
        "def gamma(a, b, c):\n"
        "    return a\n"
    )
    records, _, _, _ = scan_file(_write(tmp_path, source))
    assert [r.name for r in records] == ["alpha", "beta", "gamma"]
    assert [r.start_line for r in records] == [1, 4, 7]
    assert [r.param_count for r in records] == [0, 2, 3]


def test_r3_a_file_with_no_definitions(tmp_path):
    source = "x = 1\ny = 2\n# a note\n\n"
    records, code, comments, blanks = scan_file(_write(tmp_path, source))
    assert records == []
    assert (code, comments, blanks) == (2, 1, 1)


def test_r4_an_empty_file(tmp_path):
    records, code, comments, blanks = scan_file(_write(tmp_path, ""))
    assert records == []
    assert (code, comments, blanks) == (0, 0, 0)


def test_r5_comments_only(tmp_path):
    source = "# one\n# two\n# three\n"
    records, code, comments, blanks = scan_file(_write(tmp_path, source))
    assert records == []
    assert (code, comments, blanks) == (0, 3, 0)


def test_r6_a_method_does_not_count_its_receiver(tmp_path):
    source = (
        "class Account:\n"
        "    def withdraw(self, amount):\n"
        "        return amount\n"
    )
    records, _, _, _ = scan_file(_write(tmp_path, source))
    assert len(records) == 1
    assert records[0].name == "withdraw"
    assert records[0].param_count == 1


def test_r7_a_nested_definition_is_its_own_record(tmp_path):
    source = (
        "def outer(a):\n"
        "    def inner(b):\n"
        "        return b\n"
        "    return inner(a)\n"
    )
    records, _, _, _ = scan_file(_write(tmp_path, source))
    assert [r.name for r in records] == ["outer", "inner"]
    # the outer function's body includes the inner one's lines
    assert records[0].loc >= records[1].loc


def test_r8_a_missing_path_is_rejected(tmp_path):
    with pytest.raises(OSError):
        scan_file(str(tmp_path / "does-not-exist.py"))


def test_r9_a_directory_is_rejected(tmp_path):
    with pytest.raises(OSError):
        scan_file(str(tmp_path))


def test_r10_a_multi_line_signature_stops_the_scan(tmp_path):
    # inherited from count_parameters, which raises on an unbalanced list.
    # Recorded rather than worked around: joining logical lines is parsing.
    source = (
        "def wide(\n"
        "        a, b, c):\n"
        "    return a\n"
    )
    with pytest.raises(ValueError):
        scan_file(_write(tmp_path, source))


# --------------------------------------------------------------------------
# Boundary value analysis - where a function starts and stops.
# --------------------------------------------------------------------------


def test_the_body_stops_at_the_next_line_at_the_same_indentation(tmp_path):
    source = (
        "def one():\n"
        "    a = 1\n"
        "    b = 2\n"
        "def two():\n"
        "    c = 3\n"
    )
    records, _, _, _ = scan_file(_write(tmp_path, source))
    assert [r.loc for r in records] == [2, 1]


def test_trailing_blank_lines_do_not_extend_a_body(tmp_path):
    source = "def one():\n    a = 1\n\n\n\ndef two():\n    b = 2\n"
    records, _, _, blanks = scan_file(_write(tmp_path, source))
    assert [r.loc for r in records] == [1, 1]
    assert blanks == 3


def test_a_function_with_an_empty_body_is_measured_as_zero(tmp_path):
    # the input US15's SHORT band exists for
    source = "def stub():\n\ndef real():\n    return 1\n"
    records, _, _, _ = scan_file(_write(tmp_path, source))
    assert records[0].name == "stub"
    assert records[0].loc == 0


def test_the_last_function_runs_to_the_end_of_the_file(tmp_path):
    source = "def only():\n    a = 1\n    b = 2\n    c = 3\n"
    records, _, _, _ = scan_file(_write(tmp_path, source))
    assert records[0].loc == 3


def test_indentation_depth_is_measured_per_function(tmp_path):
    source = (
        "def flat():\n"
        "    return 1\n"
        "def deep():\n"
        "    if True:\n"
        "        for x in y:\n"
        "            return x\n"
    )
    records, _, _, _ = scan_file(_write(tmp_path, source))
    assert records[0].max_depth < records[1].max_depth


def test_the_file_counts_cover_the_whole_file_not_just_functions(tmp_path):
    source = (
        "# a header comment\n"
        "import os\n"
        "\n"
        "def one():\n"
        "    # inside\n"
        "    return 1\n"
    )
    _, code, comments, blanks = scan_file(_write(tmp_path, source))
    assert (code, comments, blanks) == (3, 2, 1)


def test_an_async_definition_is_scanned_like_any_other(tmp_path):
    source = "async def fetch(url, timeout):\n    return url\n"
    records, _, _, _ = scan_file(_write(tmp_path, source))
    assert records[0].name == "fetch"
    assert records[0].param_count == 2


def test_a_blank_line_inside_a_body_belongs_to_the_function(tmp_path):
    # A blank line does not end a body - only a line at or below the def's own
    # indentation does. So this is one function with a gap in it, not two.
    # Added at commit 2: the first draft of this file tested trailing blanks,
    # which are trimmed before measuring, and never a blank in the middle.
    source = "\n".join([
        "def one():",
        "    a = 1",
        "",
        "    b = 2",
        "def two():",
        "    c = 3",
    ]) + "\n"
    records, _, _, blanks = scan_file(_write(tmp_path, source))
    assert [r.name for r in records] == ["one", "two"]
    assert records[0].loc == 2              # the blank is not a line of code
    assert records[0].blank_lines == 1      # and it belongs to this body
    assert blanks == 1


def test_a_comprehension_counts_as_a_decision_point(tmp_path):
    # A comprehension adds an outgoing edge, so decision_points must see it.
    plain = _write(tmp_path, "\n".join([
        "def one(items):",
        "    total = 0",
        "    return total",
    ]) + "\n", "plain.py")
    comprehension = _write(tmp_path, "\n".join([
        "def one(items):",
        "    total = [x for x in items]",
        "    return total",
    ]) + "\n", "comp.py")
    first, _, _, _ = scan_file(plain)
    second, _, _, _ = scan_file(comprehension)
    assert second[0].decision_points == first[0].decision_points + 1


def test_a_for_statement_is_not_double_counted_as_a_comprehension(tmp_path):
    # A `for` statement starts its line and is counted as a keyword; only a
    # `for` inside brackets is a comprehension. The two must not both fire.
    source = "\n".join([
        "def one(items):",
        "    for item in items:",
        "        pass",
    ]) + "\n"
    records, _, _, _ = scan_file(_write(tmp_path, source))
    assert records[0].decision_points == 1


def test_the_longest_line_is_measured_in_characters(tmp_path):
    source = "def one():\n    return 1\n    # " + ("x" * 60) + "\n"
    records, _, _, _ = scan_file(_write(tmp_path, source))
    assert records[0].longest_line >= 60
