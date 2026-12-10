"""White-box tests for scan_file - US09, Gunjan (gsk17).

Technique: symbolic execution with bounded loop unrolling, inter-procedural.
Function under test: core.scanner.scan_file(path).

**Symbolic inputs.** A symbolic list of lines, each a symbolic string. The
derived state is what the branches actually test:

| State | Meaning |
|---|---|
| `kind` | the three-way classification of a line |
| `indent` | the `def` line's own indentation |
| `relative` | a body line's indentation minus `indent` |
| `code_lines` | the body's code lines, stripped, for duplicate counting |

Three loops, each bounded at the project's `k = 2`: the file-counting loop, the
header loop, and the body loop inside `_measure`. Plus `_body_end`'s search
loop and `_is_count`-style character scans in the helpers.

### Finding 1 - the unrolling bound is necessary twice and for different reasons

**The header loop needs k = 2** because `_body_end` is what separates one
function from the next, and a single function never exercises it: with one
`def` in the file the search falls off the end every time. Two functions is the
smallest input where b6 can be TRUE.

**The body loop needs k = 2** for the duplicate counter. `code_lines.count(text)
> 1` is false for every line of a one-line body whatever that line is, so the
whole duplicate mechanism is unreachable at k = 1.

So both bounds are forced, and by different mechanisms - one by a *relationship
between* iterations of the outer loop, one by a *comparison across* iterations
of the inner. US08 needed k = 2 for a third reason again (bracket depth
accumulating), and US33 did not need it at all.

**Four loops in this project, four different relationships to one convention.**
That is worth stating in the report as the answer to "why bound at two": the
bound is cheap and the justification has to be made per loop.

### Finding 2 - two mechanisms produce one behaviour, and only one file shows both

`_body_end` skips blank lines rather than ending on them (b5). `scan_file`
trims trailing blanks off the body afterwards (b4). Together they mean a blank
line belongs to the function above it **if and only if** a code line follows it
within the same body.

Neither mechanism alone gives that. With only the skip, trailing blanks would
be counted in the last function's `blank_lines`; with only the trim, a gap in
the middle of a body would end the function early and the rest would be lost.

**A file with a gap in the middle and a gap at the end is the only input that
distinguishes an implementation with both from one with either**, and it is
`test_b4_and_b5_together_in_one_file` in the branch-coverage suite. A suite
that tests the two cases in separate files passes against an implementation
missing one of them.

### Finding 3 - `relative > 0` has no FALSE outcome and cannot be given one

In `_measure`:

    relative = count_leading_spaces(line, DEFAULT_TAB_WIDTH) - indent
    if relative > 0:
        max_depth = max(max_depth, depth_from_indent(relative, ...))

**The guard is dead.** Every line that reaches it is a non-blank, non-comment
body line, and `_body_end` returned at the first non-blank line whose
indentation was at or below `indent`. So every surviving body line has
indentation strictly greater, and `relative >= 1` always.

That is provable rather than observed, and it is not visible in a statement
coverage report - `coverage` counts the guarded line, which is reached, and
says nothing about the branch that never happens.

**It is kept rather than removed.** `depth_from_indent` raises on a negative
width, and the guard is what makes "this cannot be negative" a local statement
rather than a fact a reader must reconstruct from `_body_end` thirty lines
away. Recorded as a deliberate redundancy, like US08's `closed` flag - the
second in the project, and both in this member's module.

### Finding 4 - the duplicate counter satisfies US17's precondition by construction

`duplicate_block_score(duplicate_lines, total_lines)` raises when
`duplicate_lines > total_lines`, and US17's analysis called that input
impossible because a duplicate line is one of the function's own.

Here is why it is impossible. `duplicates` counts entries of `code_lines`
appearing more than once, so `duplicates <= len(code_lines)`, and
`len(code_lines) == loc` because both are incremented on the same branch.
Therefore **`duplicate_lines <= loc` on every record this function produces.**

So the guard US17 wrote can never fire on real data, and it is still right to
have: it is a check on *callers*, and `scan_file` is one caller out of however
many the project ends up with.

Note that each occurrence counts, not each repeated value: two identical lines
give 2, not 1. Both lines are duplicates of something, which is what the
percentage is meant to express.

### Finding 5 - the duplicate counter is quadratic in the body length

`code_lines.count(text)` is a linear scan, run once per line, so the counter is
O(n squared) in a function's code lines. For the 50-line functions the
`function_loc_limit` default contemplates that is 2500 comparisons and
invisible; for a 400-line function it is 160,000.

Acceptable, and stated rather than discovered: a reviewer running the tool on a
file full of enormous functions is running it on exactly the code the tool
exists to complain about, and the complaint arrives either way. **If it ever
matters the fix is a dictionary of counts**, which is one line and was not
written because the project's style is that the obvious implementation stands
until a measurement says otherwise.

### Finding 6 - the longest line includes the signature

    longest = max([len(header)] + [len(line) for line in body])

so a function whose `def` line is 200 characters and whose body is short is
still reported by `rule_line_length`. That is the intended reading of "the
longest line in a function" and it is worth pinning, because a signature is the
line most likely to be long and the one a reader would forget to include.

### Finding 7 - two limitations become reachable here, and neither is new

`is_function_header` does not track string state, so a definition-shaped line
inside a triple-quoted block is read as a header. `count_parameters` raises on
an unbalanced parameter list, so a signature split across lines **stops the
scan** rather than being skipped.

Both were documented when nothing read files. The second is the sharper one:
it is not a wrong measurement but a refusal to measure, and it propagates all
the way to the user as an exception from `review_file`. The mitigation for
cycle 3's sample files is to avoid multi-line signatures, and to say so.
"""

import pytest

from core.scanner import scan_file


def _write(tmp_path, lines, name="sample.py"):
    path = tmp_path / name
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)


def test_finding_1_the_header_loop_needs_two_functions(tmp_path):
    # with one def, _body_end always falls off the end; b6 TRUE needs two
    one, _, _, _ = scan_file(_write(tmp_path, ["def only():", "    a = 1"], "a.py"))
    two, _, _, _ = scan_file(
        _write(tmp_path, ["def one():", "    a = 1", "def two():", "    b = 2"],
               "b.py"))
    assert len(one) == 1
    assert [r.loc for r in two] == [1, 1]


def test_finding_1_the_body_loop_needs_two_lines_for_duplicates(tmp_path):
    # a one-line body can never have a duplicate, whatever the line is
    single, _, _, _ = scan_file(
        _write(tmp_path, ["def one():", "    a = 1"], "s.py"))
    doubled, _, _, _ = scan_file(
        _write(tmp_path, ["def one():", "    a = 1", "    a = 1"], "d.py"))
    assert single[0].duplicate_lines == 0
    assert doubled[0].duplicate_lines == 2


def test_finding_2_both_blank_mechanisms_in_one_file(tmp_path):
    records, _, _, blanks = scan_file(
        _write(tmp_path, ["def one():", "    a = 1", "", "    b = 2", "",
                          "def two():", "    c = 3"]))
    assert len(records) == 2                # the middle gap did not split it
    assert records[0].loc == 2
    assert records[0].blank_lines == 1      # the middle gap belongs here
    assert blanks == 2                      # both gaps counted at file level


def test_finding_2_a_gap_only_in_the_middle(tmp_path):
    records, _, _, _ = scan_file(
        _write(tmp_path, ["def one():", "    a = 1", "", "    b = 2"]))
    assert records[0].blank_lines == 1


def test_finding_2_a_gap_only_at_the_end(tmp_path):
    records, _, _, _ = scan_file(
        _write(tmp_path, ["def one():", "    a = 1", "", ""]))
    assert records[0].blank_lines == 0      # trimmed


def test_finding_3_every_body_line_is_deeper_than_its_header(tmp_path):
    # the property that makes `relative > 0` dead
    source = ["def outer(a):", "    if a:", "        for x in a:",
              "            return x", "    return 0", "def next_one():",
              "    pass"]
    records, _, _, _ = scan_file(_write(tmp_path, source))
    assert records[0].max_depth == 3        # 4, 8, 12 columns -> depths 1, 2, 3
    assert records[1].max_depth == 1


def test_finding_3_a_method_body_is_measured_relative_to_its_own_def(tmp_path):
    # the def is indented, so absolute depth would be wrong and relative is right
    source = ["class C:", "    def m(self):", "        if True:",
              "            return 1"]
    records, _, _, _ = scan_file(_write(tmp_path, source))
    assert records[0].max_depth == 2        # not 3


def test_finding_4_duplicates_never_exceed_loc(tmp_path):
    # US17's precondition, satisfied by construction
    bodies = (
        ["    a = 1"],
        ["    a = 1", "    a = 1"],
        ["    a = 1", "    a = 1", "    a = 1"],
        ["    a = 1", "    b = 2", "    a = 1", "    b = 2"],
        ["    a = 1", "    b = 2", "    c = 3"],
    )
    for index, body in enumerate(bodies):
        records, _, _, _ = scan_file(
            _write(tmp_path, ["def one():"] + body, "dup%d.py" % index))
        record = records[0]
        assert record.duplicate_lines <= record.loc


def test_finding_4_each_occurrence_counts(tmp_path):
    records, _, _, _ = scan_file(
        _write(tmp_path, ["def one():", "    a = 1", "    a = 1", "    b = 2"]))
    assert records[0].duplicate_lines == 2      # both copies, not one
    assert records[0].loc == 3


def test_finding_4_the_result_feeds_us17_without_raising(tmp_path):
    from core.complexity import duplicate_block_score
    source = ["def one():", "    a = 1", "    a = 1", "    b = 2", "    b = 2"]
    records, _, _, _ = scan_file(_write(tmp_path, source))
    record = records[0]
    assert duplicate_block_score(record.duplicate_lines, record.loc) == 100


def test_finding_5_a_long_body_still_completes(tmp_path):
    # quadratic, and tolerable at the sizes this tool contemplates
    body = ["    line_%d = %d" % (i, i) for i in range(400)]
    records, _, _, _ = scan_file(_write(tmp_path, ["def big():"] + body))
    assert records[0].loc == 400
    assert records[0].duplicate_lines == 0


def test_finding_6_the_longest_line_includes_the_signature(tmp_path):
    long_signature = "def one(%s):" % ", ".join("p%d" % i for i in range(30))
    records, _, _, _ = scan_file(
        _write(tmp_path, [long_signature, "    return 1"]))
    assert records[0].longest_line == len(long_signature)


def test_finding_6_and_the_body_when_the_body_is_longer(tmp_path):
    body_line = "    # " + "x" * 100
    records, _, _, _ = scan_file(
        _write(tmp_path, ["def one():", body_line, "    return 1"]))
    assert records[0].longest_line == len(body_line)


def test_finding_7_a_multi_line_signature_stops_the_scan(tmp_path):
    with pytest.raises(ValueError):
        scan_file(_write(tmp_path, ["def wide(", "        a, b):", "    return a"]))


def test_finding_7_a_definition_shaped_line_in_a_docstring_is_read_as_one(tmp_path):
    # inherited from is_function_header, which does not track string state
    source = ['def real():', '    """', '    def fake(a, b):', '    """',
              '    return 1']
    records, _, _, _ = scan_file(_write(tmp_path, source))
    assert [r.name for r in records] == ["real", "fake"]
