"""Black-box tests for the menu - US39, Saaket (ssl21).

Technique: equivalence partitioning with boundary value analysis.
Functions under test: cli.menu.run(read, write), and the two helpers it is
built from, cli.menu.handle_review_choice(path, thresholds) and
cli.menu.apply_threshold_change(thresholds, name, text).

**The last story in Sprint 3, and the first interactive code in the project.**
Everything built so far is a function of its arguments; this one reads from a
person and writes back to them.

    R1   quit immediately                 -> the menu is shown, nothing else
    R2   an unrecognised choice           -> a message, and the loop continues
    R3   review a readable file           -> the report text is written
    R4   review a path that does not exist -> a message, and no exception
    R5   a valid threshold change         -> accepted, the value changes
    R6   an invalid threshold change      -> rejected, the previous value kept
    R7   show an empty history            -> says so rather than printing nothing
    R8   show a history with a review in it -> the review is listed
    R9   show the thresholds              -> all seven names and values
    R10  the input stream ends            -> quits without raising

### `run` takes its input and output as arguments

`run(read=input, write=print)` defaults to the real pair, so `main.main()` calls
`run()` with nothing. The tests pass a scripted list and a collecting list.

The alternative is `capsys` and a monkeypatched `stdin`, which the
implementation plan's draft tests assumed. Two reasons against it. A test that
replaces a built-in tests the harness as much as the program, and - the reason
that actually decided it - **`run` is the only function in this project that
cannot be called twice with the same arguments and behave the same way** unless
its input is a parameter. Everything else in the codebase is a function of its
arguments and the suites rely on that; making the console a parameter keeps
`run` in the same family.

`print` still appears exactly once in the codebase, as `run`'s default.

### The helpers are where the decisions live

`run` itself dispatches on a string. The two things that can be got wrong -
reading a file that may not be there, and accepting a value a person typed -
are separate functions, so they can be partitioned without driving the loop.

**`handle_review_choice` returns text and never raises.** `review_file` raises
`OSError` for a missing path, which is right for a library and wrong for a
menu: a typo should not end the session. The boundary between the two is this
function, and R4 is the partition that pins it.

**`apply_threshold_change` returns a bool.** It takes the value as the *text*
the person typed, because that is what a menu has, and converting it is part of
deciding whether it is acceptable. `Thresholds.validate` takes an `int` and
rejects a `bool`, so "4" has to become 4 before it can be judged - and "abc",
"4.5", "" and "-1" have to be refused without an exception.

### R6 is the partition the story exists for

A rejected change must leave the previous value in place. A menu that accepted
`complexity_limit = 0` would make every rule fire on every function, and a menu
that crashed on `abc` would lose the session. Both are rejections, and the
previous value survives either way.
"""

import io

import pytest

from cli.menu import apply_threshold_change, handle_review_choice, run
from model.thresholds import Thresholds


def _script(*lines):
    """A read function returning each line in turn, then raising EOFError."""
    remaining = list(lines)

    def read(prompt=""):
        if not remaining:
            raise EOFError
        return remaining.pop(0)

    return read


def _collector():
    """A write function that appends to a list, and the list."""
    written = []

    def write(text=""):
        written.append(str(text))

    return write, written


def _module(tmp_path, lines, name="sample.py"):
    path = tmp_path / name
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)


CLEAN = ["# a small, well-behaved module", "# two comments keep it healthy",
         "def add(a, b):", "    # add two numbers", "    return a + b"]

WIDE = ["# a comment", "def wide(a, b, c, d, e, f):", "    return a"]


def test_r1_quit_immediately(tmp_path):
    write, written = _collector()
    run(_script("5"), write)
    output = "\n".join(written)
    assert "1" in output and "5" in output           # the menu was shown
    assert "Traceback" not in output


def test_r2_an_unrecognised_choice_is_reported_and_the_loop_continues():
    write, written = _collector()
    run(_script("9", "banana", "", "5"), write)
    output = "\n".join(written).lower()
    assert output.count("not a valid choice") == 3


def test_r3_reviewing_a_readable_file(tmp_path):
    path = _module(tmp_path, WIDE)
    write, written = _collector()
    run(_script("1", path, "5"), write)
    output = "\n".join(written)
    assert "wide" in output
    assert "PAR001" in output


def test_r4_a_path_that_does_not_exist(tmp_path):
    missing = str(tmp_path / "gone.py")
    write, written = _collector()
    run(_script("1", missing, "5"), write)            # must not raise
    output = "\n".join(written)
    assert "Cannot read" in output
    assert missing in output


def test_r5_a_valid_threshold_change():
    thresholds = Thresholds()
    assert apply_threshold_change(thresholds, "complexity_limit", "15") is True
    assert thresholds.complexity_limit == 15


def test_r6_an_invalid_threshold_change_keeps_the_previous_value():
    thresholds = Thresholds()
    for text in ("0", "abc", "", "-1", "4.5", " ", "1"):
        assert apply_threshold_change(thresholds, "complexity_limit", text) is False
        assert thresholds.complexity_limit == 10


def test_r7_an_empty_history(tmp_path):
    write, written = _collector()
    run(_script("3", "5"), write, history_path=str(tmp_path / "reviews.dat"))
    assert "no reviews" in "\n".join(written).lower()


def test_r8_a_history_with_a_review_in_it(tmp_path):
    history = str(tmp_path / "reviews.dat")
    path = _module(tmp_path, WIDE)
    write, written = _collector()
    run(_script("1", path, "3", "5"), write, history_path=history)
    output = "\n".join(written)
    assert output.count("sample.py") >= 2             # reviewed, then listed


def test_r9_showing_the_thresholds():
    write, written = _collector()
    run(_script("4", "5"), write)
    output = "\n".join(written)
    for name in Thresholds.NAMES:
        assert name in output
    assert "10" in output and "100" in output


def test_r10_the_input_stream_ending_quits_without_raising():
    write, written = _collector()
    run(_script(), write)                              # EOF on the first read
    assert written != []


def test_r10_the_input_can_end_part_way_through_an_option(tmp_path):
    # A second partition, not the same as ending at the menu: the stream can
    # end at any prompt, and each one has to treat "no answer" as a quit.
    for script in (("1",), ("2",), ("2", "complexity_limit")):
        write, written = _collector()
        run(_script(*script), write, history_path=str(tmp_path / "h.dat"))
        assert written != []


# --------------------------------------------------------------------------
# handle_review_choice, partitioned on its own.
# --------------------------------------------------------------------------


def test_the_helper_returns_text_for_a_readable_file(tmp_path):
    text = handle_review_choice(_module(tmp_path, CLEAN), Thresholds())
    assert "add" in text
    assert "100" in text


def test_the_helper_returns_a_message_for_a_missing_path(tmp_path):
    missing = str(tmp_path / "gone.py")
    text = handle_review_choice(missing, Thresholds())
    assert "Cannot read" in text
    assert missing in text


def test_the_helper_returns_a_message_for_a_directory(tmp_path):
    text = handle_review_choice(str(tmp_path), Thresholds())
    assert "Cannot read" in text


def test_the_helper_reports_a_file_it_cannot_measure(tmp_path):
    # a multi-line signature raises ValueError from count_parameters, which is
    # not an OSError and must not end the session either
    path = _module(tmp_path, ["def wide(", "        a, b):", "    return a"])
    text = handle_review_choice(path, Thresholds())
    assert "Cannot review" in text


def test_the_helper_never_raises_for_any_path(tmp_path):
    for path in (str(tmp_path / "gone.py"), str(tmp_path), "", "   ",
                 "no/such/directory/at/all.py"):
        assert isinstance(handle_review_choice(path, Thresholds()), str)


# --------------------------------------------------------------------------
# apply_threshold_change, partitioned on its own.
# --------------------------------------------------------------------------


def test_every_threshold_name_can_be_changed():
    for name in Thresholds.NAMES:
        thresholds = Thresholds()
        assert apply_threshold_change(thresholds, name, "7") is True
        assert getattr(thresholds, name) == 7


def test_an_unknown_name_is_rejected():
    thresholds = Thresholds()
    assert apply_threshold_change(thresholds, "not_a_threshold", "7") is False
    assert not hasattr(thresholds, "not_a_threshold")


def test_the_boundary_of_a_severity_limit():
    # MIN_SEVERITY_LIMIT is 2: one is refused, two is accepted
    thresholds = Thresholds()
    assert apply_threshold_change(thresholds, "nesting_limit", "1") is False
    assert thresholds.nesting_limit == 3
    assert apply_threshold_change(thresholds, "nesting_limit", "2") is True
    assert thresholds.nesting_limit == 2


def test_the_boundary_of_the_comment_minimum():
    # comment_ratio_min is exempt from the floor, so 1 is accepted
    thresholds = Thresholds()
    assert apply_threshold_change(thresholds, "comment_ratio_min", "1") is True
    assert thresholds.comment_ratio_min == 1


def test_a_value_with_surrounding_space_is_accepted():
    thresholds = Thresholds()
    assert apply_threshold_change(thresholds, "param_limit", "  6  ") is True
    assert thresholds.param_limit == 6


def test_a_plus_sign_is_accepted_and_a_lone_sign_is_not():
    thresholds = Thresholds()
    assert apply_threshold_change(thresholds, "param_limit", "+6") is True
    assert thresholds.param_limit == 6
    assert apply_threshold_change(thresholds, "param_limit", "+") is False
    assert thresholds.param_limit == 6


def test_a_true_literal_is_not_a_number():
    # Thresholds.validate rejects bool; "True" is not an int either way
    thresholds = Thresholds()
    assert apply_threshold_change(thresholds, "param_limit", "True") is False
    assert thresholds.param_limit == 4


# --------------------------------------------------------------------------
# What the loop does with a review, end to end.
# --------------------------------------------------------------------------


def test_a_review_is_saved_to_the_history(tmp_path):
    history = str(tmp_path / "reviews.dat")
    path = _module(tmp_path, WIDE)
    write, written = _collector()
    run(_script("1", path, "5"), write, history_path=history)
    stored = io.open(history, encoding="utf-8").read().splitlines()
    assert stored != []
    assert stored[0].startswith("REPORT|")


def test_a_second_review_of_the_same_file_is_compared(tmp_path):
    history = str(tmp_path / "reviews.dat")
    path = _module(tmp_path, WIDE)
    write, written = _collector()
    run(_script("1", path, "1", path, "5"), write, history_path=history)
    output = "\n".join(written)
    assert "UNCHANGED" in output


def test_a_threshold_change_reaches_the_next_review(tmp_path):
    path = _module(tmp_path, WIDE)
    write, written = _collector()
    run(_script("1", path, "2", "param_limit", "10", "1", path, "5"), write,
        history_path=str(tmp_path / "reviews.dat"))
    output = "\n".join(written)
    assert output.count("PAR001") == 1          # fired once, then silenced
