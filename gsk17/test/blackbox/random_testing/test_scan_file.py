"""Black-box tests for scan_file - US09, Gunjan (gsk17).

Technique: random testing against invariants.
Function under test: core.scanner.scan_file(path).

No expected record is written out by hand. Instead each test **generates a
source file from a known specification** - so many functions, with so many
parameters, so many body lines each - and asserts that the scan recovers that
specification. The oracle is the generator's own knowledge of what it wrote.
The seed is fixed so a failure replays exactly.

That construction is what makes random testing worth doing on a function whose
input is a file. Writing expected `FunctionRecord`s by hand would be
reimplementing the scanner in the test; building a file from a plan and
checking the plan comes back is a different computation from the one under
test.

The strongest invariant is the **line-accounting identity**:

    code_lines + comment_lines + blank_lines == the number of lines in the file

Every line is exactly one of the three - `classify_line` is total and returns
one of three values - so the three counts must partition the file. It is sharp
in both directions: a line counted twice or skipped breaks it immediately, and
it holds whatever the file contains.

The second family checks that **a record's fields are consistent with the
lines it claims**: `start_line` within the file, `loc` non-negative, the body
not overlapping the next function's.
"""

import random

import pytest

from core.scanner import scan_file

SEED = 20261208
TRIALS = 120

NAMES = ("alpha", "beta", "withdraw", "deposit", "scan", "a", "very_long_name")
BODY = (
    "    return 1",
    "    x = x + 1",
    "    # a comment inside the body",
    "    if x > 0:",
    "        x = x - 1",
    "    for item in items:",
    "        total = total + item",
)


def _plan(rng, max_functions=5, max_body=6):
    """A list of (name, params, body_lines) the generated file will contain."""
    return [
        (rng.choice(NAMES) + str(index),
         rng.randint(0, 5),
         rng.randint(1, max_body))
        for index in range(rng.randint(0, max_functions))
    ]


def _render(plan, leading_comments=0, trailing_blanks=0):
    lines = ["# header"] * leading_comments
    for name, params, body in plan:
        signature = ", ".join("p%d" % i for i in range(params))
        lines.append("def %s(%s):" % (name, signature))
        lines.extend(BODY[i % len(BODY)] for i in range(body))
        lines.append("")
    lines.extend([""] * trailing_blanks)
    return "\n".join(lines) + "\n"


def _write(tmp_path, text, name="generated.py"):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return str(path)


def test_every_generated_function_is_found(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        plan = _plan(rng)
        path = _write(tmp_path, _render(plan), "f%d.py" % trial)
        records, _, _, _ = scan_file(path)
        assert [r.name for r in records] == [name for name, _, _ in plan]


def test_the_parameter_counts_round_trip(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        plan = _plan(rng)
        path = _write(tmp_path, _render(plan), "p%d.py" % trial)
        records, _, _, _ = scan_file(path)
        assert [r.param_count for r in records] == [p for _, p, _ in plan]


def test_the_line_accounting_identity(tmp_path):
    # every line is exactly one of code, comment or blank
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        text = _render(_plan(rng), rng.randint(0, 3), rng.randint(0, 4))
        path = _write(tmp_path, text, "a%d.py" % trial)
        _, code, comments, blanks = scan_file(path)
        assert code + comments + blanks == len(text.splitlines())


def test_the_counts_are_never_negative(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = _write(tmp_path, _render(_plan(rng)), "n%d.py" % trial)
        records, code, comments, blanks = scan_file(path)
        assert min(code, comments, blanks) >= 0
        for record in records:
            assert record.loc >= 0
            assert record.start_line >= 1
            assert record.param_count >= 0
            assert record.max_depth >= 0


def test_start_lines_are_strictly_increasing(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = _write(tmp_path, _render(_plan(rng)), "s%d.py" % trial)
        records, _, _, _ = scan_file(path)
        starts = [r.start_line for r in records]
        assert starts == sorted(starts)
        assert len(set(starts)) == len(starts)


def test_no_record_starts_past_the_end_of_the_file(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        text = _render(_plan(rng))
        path = _write(tmp_path, text, "e%d.py" % trial)
        records, _, _, _ = scan_file(path)
        total = len(text.splitlines())
        for record in records:
            assert record.start_line <= total


def test_the_bodies_do_not_overlap(tmp_path):
    # function j's body must end before function j+1 begins
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = _write(tmp_path, _render(_plan(rng)), "o%d.py" % trial)
        records, _, _, _ = scan_file(path)
        for first, second in zip(records, records[1:]):
            assert first.start_line + first.loc < second.start_line


def test_leading_comments_do_not_change_the_records(tmp_path):
    # the same plan with a header block: the same functions, shifted down
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        plan = _plan(rng, 3, 4)
        if not plan:
            continue
        bare = _write(tmp_path, _render(plan), "b%d.py" % trial)
        headed = _write(tmp_path, _render(plan, leading_comments=3), "h%d.py" % trial)
        first, _, _, _ = scan_file(bare)
        second, c2, _, _ = scan_file(headed)
        assert [r.name for r in first] == [r.name for r in second]
        assert [r.loc for r in first] == [r.loc for r in second]
        assert [r.start_line + 3 for r in first] == [r.start_line for r in second]


def test_trailing_blank_lines_change_only_the_blank_count(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        plan = _plan(rng, 3, 4)
        if not plan:
            continue
        tight = _write(tmp_path, _render(plan), "t%d.py" % trial)
        padded = _write(tmp_path, _render(plan, trailing_blanks=5), "d%d.py" % trial)
        first, c1, m1, b1 = scan_file(tight)
        second, c2, m2, b2 = scan_file(padded)
        assert [r.loc for r in first] == [r.loc for r in second]
        assert (c1, m1) == (c2, m2)
        assert b2 == b1 + 5


def test_scanning_twice_gives_the_same_answer(tmp_path):
    # no hidden state, and the file is not consumed by reading it
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = _write(tmp_path, _render(_plan(rng)), "i%d.py" % trial)
        first = scan_file(path)
        second = scan_file(path)
        assert [r.name for r in first[0]] == [r.name for r in second[0]]
        assert first[1:] == second[1:]


def test_a_file_of_only_blank_lines(tmp_path):
    rng = random.Random(SEED)
    for count in range(0, 12):
        path = _write(tmp_path, "\n" * count, "z%d.py" % count)
        records, code, comments, blanks = scan_file(path)
        assert records == []
        assert (code, comments) == (0, 0)
        assert blanks == count


def test_a_missing_path_always_raises(tmp_path):
    rng = random.Random(SEED)
    for trial in range(20):
        missing = str(tmp_path / ("gone%d.py" % rng.randint(1, 10 ** 6)))
        with pytest.raises(OSError):
            scan_file(missing)


def test_a_large_file_scales(tmp_path):
    # no quadratic behaviour and no truncation at size
    plan = [("f%d" % i, i % 6, 3) for i in range(200)]
    path = _write(tmp_path, _render(plan), "big.py")
    records, _, _, _ = scan_file(path)
    assert len(records) == 200
    assert [r.param_count for r in records] == [i % 6 for i in range(200)]
