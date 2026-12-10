"""White-box tests for scan_file - US09, Gunjan (gsk17).

Technique: branch coverage, inter-procedural by inlining the four helpers.
Function under test: core.scanner.scan_file(path).

**The deepest control flow in the project**: three loops, two of them nested
inside a third, with state carried across all of them. The helpers are inlined
because none is reachable except through `scan_file`.

`scan_file`'s own decisions:

    b1  classify_line(line) == "code"        file counter
    b2  classify_line(line) == "comment"     file counter
    b3  is_function_header(line)             start a record
    b4  body and body[-1] is blank           trim a trailing blank

`_body_end`:

    b5  the line is blank                    skip, do not end the body
    b6  indentation <= the def's own         end the body here
    (falls off the end)                      the body runs to the file's end

`_measure`:

    b7  the body line is blank
    b8  the body line is a comment
    b9  relative > 0                         **always TRUE - see finding 3**
    b10 the first word is a decision keyword

`_comprehensions`:

    b11 the first word is `for`              a statement, not a comprehension
    b12 an opener exists and ` for ` follows it

Twelve decisions. The table below is what each test contributes; a dash means
the decision is not reached.

    test                        b3  b4  b5  b6  b7  b8  b10 b11 b12
    no_definitions              F   -   -   -   -   -   -   -   -
    one_function                T   F   F   F   F   F   F   F   F
    blank_inside_a_body         T   F   T   F   T   F   F   F   F
    trailing_blanks             T   T   T   F   F   F   F   F   F
    two_functions               T   -   F   T   F   F   F   F   F
    a_comment_in_the_body       T   F   F   F   F   T   F   F   F
    an_if_statement             T   F   F   F   F   F   T   F   F
    a_for_statement             T   F   F   F   F   F   T   T   -
    a_comprehension             T   F   F   F   F   F   F   F   T

**b5 and b4 are two mechanisms for one behaviour**, and they are easy to
confuse. b5 is why a blank line *inside* a body does not end it; b4 is why a
blank line *after* the last code line belongs to no function at all. A single
file with a gap in the middle and a gap at the end exercises both, and an
implementation with only one of them passes most of this suite.

**b6 FALSE on the last function is the fall-off-the-end path.** `_body_end`
returns `len(lines)` when no later line is at or below the def's indentation,
which is the only way the final function in a file gets a body.

**b9 has no FALSE outcome and cannot be given one.** See
`symbolic_execution/test_scan_file.py` finding 3 - every non-blank body line
is strictly deeper than its header by construction, because `_body_end` would
otherwise have stopped there.
"""

import pytest

from core.scanner import scan_file


def _write(tmp_path, lines, name="sample.py"):
    path = tmp_path / name
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)


def test_b3_false_a_file_with_no_definitions(tmp_path):
    records, code, comments, blanks = scan_file(
        _write(tmp_path, ["x = 1", "# note", ""]))
    assert records == []
    assert (code, comments, blanks) == (1, 1, 1)


def test_b3_true_one_function_every_other_decision_false(tmp_path):
    # the shortest walk that starts a record: one code line, no blanks, no
    # comments, no keywords, no comprehensions
    records, _, _, _ = scan_file(
        _write(tmp_path, ["def one():", "    a = 1"]))
    assert records[0].loc == 1
    assert records[0].blank_lines == 0
    assert records[0].comment_lines == 0
    assert records[0].decision_points == 0


def test_b5_true_a_blank_inside_a_body_does_not_end_it(tmp_path):
    records, _, _, _ = scan_file(
        _write(tmp_path, ["def one():", "    a = 1", "", "    b = 2"]))
    assert len(records) == 1
    assert records[0].loc == 2
    assert records[0].blank_lines == 1


def test_b4_true_a_trailing_blank_belongs_to_no_function(tmp_path):
    records, _, _, blanks = scan_file(
        _write(tmp_path, ["def one():", "    a = 1", "", "", "def two():",
                          "    b = 2"]))
    assert [r.loc for r in records] == [1, 1]
    assert records[0].blank_lines == 0      # trimmed, not counted here
    assert blanks == 2


def test_b4_and_b5_together_in_one_file(tmp_path):
    # a gap in the middle and a gap at the end - the file that distinguishes
    # the two mechanisms
    records, _, _, blanks = scan_file(
        _write(tmp_path, ["def one():", "    a = 1", "", "    b = 2", "", "",
                          "def two():", "    c = 3"]))
    assert records[0].loc == 2
    assert records[0].blank_lines == 1      # the middle gap
    assert blanks == 3                      # all three blanks in the file


def test_b6_true_a_line_at_the_same_indentation_ends_the_body(tmp_path):
    records, _, _, _ = scan_file(
        _write(tmp_path, ["def one():", "    a = 1", "def two():", "    b = 2"]))
    assert [r.loc for r in records] == [1, 1]


def test_b6_never_fires_for_the_last_function(tmp_path):
    # the fall-off-the-end path: the body runs to the end of the file
    records, _, _, _ = scan_file(
        _write(tmp_path, ["def only():", "    a = 1", "    b = 2", "    c = 3"]))
    assert records[0].loc == 3


def test_b8_true_a_comment_in_the_body(tmp_path):
    records, _, _, _ = scan_file(
        _write(tmp_path, ["def one():", "    # explain", "    a = 1"]))
    assert records[0].loc == 1
    assert records[0].comment_lines == 1


def test_b10_true_a_decision_keyword(tmp_path):
    records, _, _, _ = scan_file(
        _write(tmp_path, ["def one(x):", "    if x:", "        return x"]))
    assert records[0].decision_points == 1


def test_b10_true_for_each_keyword(tmp_path):
    for keyword, line in (("if", "    if x:"), ("elif", "    elif x:"),
                          ("for", "    for x in y:"), ("while", "    while x:"),
                          ("except", "    except ValueError:")):
        records, _, _, _ = scan_file(
            _write(tmp_path, ["def one(x):", line, "        pass"],
                   "%s.py" % keyword))
        assert records[0].decision_points == 1


def test_b11_true_a_for_statement_is_not_a_comprehension(tmp_path):
    records, _, _, _ = scan_file(
        _write(tmp_path, ["def one(items):", "    for item in items:",
                          "        pass"]))
    assert records[0].decision_points == 1      # counted once, not twice


def test_b12_true_a_comprehension(tmp_path):
    records, _, _, _ = scan_file(
        _write(tmp_path, ["def one(items):", "    return [x for x in items]"]))
    assert records[0].decision_points == 1


def test_b12_false_a_bracket_with_no_for_in_it(tmp_path):
    records, _, _, _ = scan_file(
        _write(tmp_path, ["def one(items):", "    return [1, 2, 3]"]))
    assert records[0].decision_points == 0


def test_b1_b2_and_the_blank_case_at_file_level(tmp_path):
    # the three-way classification, exercised in one file
    _, code, comments, blanks = scan_file(
        _write(tmp_path, ["x = 1", "# note", "", "y = 2"]))
    assert (code, comments, blanks) == (2, 1, 1)


def test_the_bool_operator_counter(tmp_path):
    records, _, _, _ = scan_file(
        _write(tmp_path, ["def one(a, b):", "    return a and b or a"]))
    assert records[0].bool_operators == 2


def test_an_empty_file_reaches_no_loop_body(tmp_path):
    path = tmp_path / "empty.py"
    path.write_text("", encoding="utf-8")
    records, code, comments, blanks = scan_file(str(path))
    assert records == []
    assert (code, comments, blanks) == (0, 0, 0)


def test_a_missing_file_raises_before_any_decision(tmp_path):
    with pytest.raises(OSError):
        scan_file(str(tmp_path / "gone.py"))
