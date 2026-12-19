"""White-box tests for the menu - US39, Saaket (ssl21).

Technique: branch coverage, inter-procedural by inlining.
Functions under test: cli.menu.run, cli.menu.handle_review_choice,
cli.menu.apply_threshold_change and the three private helpers they are built
from.

**The last story in the project, and the first with an unbounded loop.** Every
loop analysed so far runs over a finite sequence that is already in memory -
characters, commas, lines, records. `run`'s loop ends when a person says so.

`run`'s own decisions:

    h1   choice is None           -> return        (the input ended)
    h2   choice == "5"            -> return        (quit)
    h3   choice == "1"            -> review
    h3a    path is None           -> return
    h3b    report is None         -> nothing is saved
    h4   choice == "2"            -> change a threshold
    h4a    name is None           -> return
    h4b    value is None          -> return
    h4c    the change was accepted -> the new value, else a refusal
    h5   choice == "3"            -> the history
    h6   choice == "4"            -> the thresholds
    h7   anything else            -> not a valid choice

The helpers':

    a1   read raises EOFError     -> None                     (_ask)
    b1   OSError                  -> "Cannot read file"       (_attempt_review)
    b2   ValueError               -> "Cannot review file"
    b3   neither                  -> the formatted report
    c1   int() raises             -> False        (apply_threshold_change)
    c2   validate refuses         -> False
    c3   both pass                -> True
    e1   a stored review matches  -> its score    (_previous_score)
    e2   none matches             -> None
    f1   no reports               -> "no reviews yet"  (_history_summary)
    f2   some reports             -> one line each
    g1   no previous score        -> no comparison      (_record)
    g2   a previous score         -> the comparison

and `Thresholds.validate`, inlined through `apply_threshold_change`:

    d1   the name is unknown                 -> False
    d2   the value is not an int, or is bool -> False   INFEASIBLE
    d3   the value is below 1                -> False
    d4   a severity limit below 2            -> False
    d5   everything passes                   -> True

**d2 cannot be reached through this caller.** `int()` returns an `int` and never
a `bool`, so the guard US-level validation needs when a caller passes a value
directly is dead when the value arrives as text. Proved below rather than
asserted, and it is the same kind of proof as US36b's dead branch: a
postcondition, not an unsatisfiable system.

### The dispatch is a chain, not a cube

Seven mutually exclusive string comparisons. Only one can be true, so there is
no combination to enumerate and the exploration walks a line - the shape the
six rules produced, rather than the cube US18 and US38 produced. The project
has now seen all three shapes its procedures can make, and each came from the
structure of the program rather than from the technique.

### Two loops have a constant trip count and two do not

`MENU` and `Thresholds.NAMES` are literal sequences of seven, so those loops
unroll exactly, as US18's validations did. The listing loop in
`_history_summary` and the search loop in `_previous_score` are bounded at the
project's `k = 2`.

**The outer loop is bounded by nothing.** It is analysed separately in the
symbolic suite, because its termination is a property of the input rather than
of the program.
"""

import io

import pytest

from cli.menu import (
    CHOICE_HISTORY,
    CHOICE_QUIT,
    CHOICE_REVIEW,
    CHOICE_THRESHOLD,
    CHOICE_THRESHOLDS,
    MENU,
    apply_threshold_change,
    handle_review_choice,
    run,
)
from model.thresholds import Thresholds


def _script(*lines):
    remaining = list(lines)

    def read(prompt=""):
        if not remaining:
            raise EOFError
        return remaining.pop(0)

    return read


def _collector():
    written = []

    def write(text=""):
        written.append(str(text))

    return write, written


def _module(tmp_path, lines, name="sample.py"):
    path = tmp_path / name
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)


WIDE = ["# a comment", "def wide(a, b, c, d, e, f):", "    return a"]


def _history(tmp_path, name="reviews.dat"):
    return str(tmp_path / name)


# --------------------------------------------------------------------------
# run's own branches.
# --------------------------------------------------------------------------


def test_h1_true_the_input_ended_at_the_menu(tmp_path):
    write, written = _collector()
    run(_script(), write, history_path=_history(tmp_path))
    assert "\n".join(written).strip() != ""      # the menu was shown first


def test_h2_true_quit(tmp_path):
    write, written = _collector()
    run(_script(CHOICE_QUIT), write, history_path=_history(tmp_path))
    assert "Goodbye." in written


def test_h3_true_review_a_file(tmp_path):
    write, written = _collector()
    run(_script(CHOICE_REVIEW, _module(tmp_path, WIDE), CHOICE_QUIT), write,
        history_path=_history(tmp_path))
    assert "PAR001" in "\n".join(written)


def test_h3a_true_the_input_ended_at_the_path_prompt(tmp_path):
    write, written = _collector()
    run(_script(CHOICE_REVIEW), write, history_path=_history(tmp_path))
    assert "Goodbye." not in written             # it ended, it did not quit


def test_h3b_true_a_failed_review_saves_nothing(tmp_path):
    history = _history(tmp_path)
    write, written = _collector()
    run(_script(CHOICE_REVIEW, str(tmp_path / "gone.py"), CHOICE_QUIT), write,
        history_path=history)
    assert "Cannot read file" in "\n".join(written)
    with pytest.raises(OSError):
        io.open(history, "r", encoding="utf-8")   # never created


def test_h4_and_h4c_true_an_accepted_change(tmp_path):
    write, written = _collector()
    run(_script(CHOICE_THRESHOLD, "param_limit", "9", CHOICE_QUIT), write,
        history_path=_history(tmp_path))
    assert "param_limit is now 9" in "\n".join(written)


def test_h4c_false_a_refused_change(tmp_path):
    write, written = _collector()
    run(_script(CHOICE_THRESHOLD, "param_limit", "0", CHOICE_QUIT), write,
        history_path=_history(tmp_path))
    assert "Rejected" in "\n".join(written)


def test_h4a_true_the_input_ended_at_the_name_prompt(tmp_path):
    write, written = _collector()
    run(_script(CHOICE_THRESHOLD), write, history_path=_history(tmp_path))
    assert "Goodbye." not in written


def test_h4b_true_the_input_ended_at_the_value_prompt(tmp_path):
    write, written = _collector()
    run(_script(CHOICE_THRESHOLD, "param_limit"), write,
        history_path=_history(tmp_path))
    assert "Goodbye." not in written


def test_h5_true_the_history(tmp_path):
    write, written = _collector()
    run(_script(CHOICE_HISTORY, CHOICE_QUIT), write,
        history_path=_history(tmp_path))
    assert "no reviews" in "\n".join(written).lower()


def test_h6_true_the_thresholds(tmp_path):
    write, written = _collector()
    run(_script(CHOICE_THRESHOLDS, CHOICE_QUIT), write,
        history_path=_history(tmp_path))
    output = "\n".join(written)
    for name in Thresholds.NAMES:
        assert name in output


def test_h7_true_an_unrecognised_choice(tmp_path):
    write, written = _collector()
    run(_script("banana", CHOICE_QUIT), write, history_path=_history(tmp_path))
    assert "not a valid choice" in "\n".join(written)


# --------------------------------------------------------------------------
# The helpers' branches, reached directly.
# --------------------------------------------------------------------------


def test_b1_true_a_path_that_cannot_be_read(tmp_path):
    assert "Cannot read file" in handle_review_choice(
        str(tmp_path / "gone.py"), Thresholds())


def test_b2_true_a_file_that_cannot_be_measured(tmp_path):
    path = _module(tmp_path, ["def wide(", "        a, b):", "    return a"])
    assert "Cannot review file" in handle_review_choice(path, Thresholds())


def test_b3_true_a_file_that_reviews(tmp_path):
    text = handle_review_choice(_module(tmp_path, WIDE), Thresholds())
    assert "wide" in text and "PAR001" in text


def test_c1_true_a_value_that_is_not_a_number():
    assert apply_threshold_change(Thresholds(), "param_limit", "abc") is False


def test_c2_true_a_number_the_validator_refuses():
    assert apply_threshold_change(Thresholds(), "param_limit", "0") is False


def test_c3_true_a_value_that_is_accepted():
    thresholds = Thresholds()
    assert apply_threshold_change(thresholds, "param_limit", "9") is True
    assert thresholds.param_limit == 9


def test_e1_and_g2_a_second_review_is_compared(tmp_path):
    path = _module(tmp_path, WIDE)
    write, written = _collector()
    run(_script(CHOICE_REVIEW, path, CHOICE_REVIEW, path, CHOICE_QUIT), write,
        history_path=_history(tmp_path))
    assert "UNCHANGED" in "\n".join(written)


def test_e2_and_g1_a_first_review_is_not_compared(tmp_path):
    path = _module(tmp_path, WIDE)
    write, written = _collector()
    run(_script(CHOICE_REVIEW, path, CHOICE_QUIT), write,
        history_path=_history(tmp_path))
    assert "Compared with" not in "\n".join(written)


def test_e2_true_with_a_history_of_other_files(tmp_path):
    # the loop runs and matches nothing: a stored review of a different file
    history = _history(tmp_path)
    first = _module(tmp_path, WIDE, "first.py")
    second = _module(tmp_path, WIDE, "second.py")
    write, written = _collector()
    run(_script(CHOICE_REVIEW, first, CHOICE_REVIEW, second, CHOICE_QUIT),
        write, history_path=history)
    assert "Compared with" not in "\n".join(written)


def test_f1_and_f2_an_empty_history_then_a_full_one(tmp_path):
    history = _history(tmp_path)
    path = _module(tmp_path, WIDE)
    write, written = _collector()
    run(_script(CHOICE_HISTORY, CHOICE_REVIEW, path, CHOICE_HISTORY,
                CHOICE_QUIT), write, history_path=history)
    output = "\n".join(written)
    assert "no reviews" in output.lower()
    assert "1 reviews, 0 unreadable lines" in output


# --------------------------------------------------------------------------
# d2 is dead through this caller.
# --------------------------------------------------------------------------


def test_d2_cannot_be_reached_from_typed_text():
    # int() returns an int and never a bool, so validate's type guard is
    # unreachable when the value arrives as text. Checked over every value the
    # black-box suite generates, and over the two literals that would reach it.
    for text in ("0", "1", "2", "7", "100", "-1", "+6", "  8  ", "abc", "",
                 " ", "4.5", "1e3", "True", "False", "0x10"):
        try:
            value = int(text.strip())
        except ValueError:
            continue                        # c1, before validate is called
        assert isinstance(value, int)
        assert not isinstance(value, bool)  # d2's condition is never met


def test_d2_is_reachable_only_by_calling_the_validator_directly():
    assert Thresholds.validate("param_limit", True) is False
    assert Thresholds.validate("param_limit", 4.0) is False
    assert Thresholds.validate("param_limit", "4") is False


def test_d1_d3_and_d4_are_all_reachable_from_typed_text():
    thresholds = Thresholds()
    assert apply_threshold_change(thresholds, "banana", "4") is False      # d1
    assert apply_threshold_change(thresholds, "param_limit", "0") is False  # d3
    assert apply_threshold_change(thresholds, "nesting_limit", "1") is False  # d4
    assert apply_threshold_change(thresholds, "comment_ratio_min", "1") is True


# --------------------------------------------------------------------------
# The loops.
# --------------------------------------------------------------------------


def test_the_menu_loop_has_a_constant_trip_count(tmp_path):
    write, written = _collector()
    run(_script(CHOICE_QUIT), write, history_path=_history(tmp_path))
    assert written[:len(MENU)] == [str(line) for line in MENU]


def test_two_iterations_of_the_outer_loop_share_the_thresholds(tmp_path):
    # k = 2, and two is necessary: a change made in one iteration has to be in
    # force in the next, which one iteration cannot show
    path = _module(tmp_path, WIDE)
    write, written = _collector()
    run(_script(CHOICE_THRESHOLD, "param_limit", "10", CHOICE_REVIEW, path,
                CHOICE_QUIT), write, history_path=_history(tmp_path))
    assert "PAR001" not in "\n".join(written)


def test_two_iterations_of_the_listing_loop(tmp_path):
    history = _history(tmp_path)
    first = _module(tmp_path, WIDE, "first.py")
    second = _module(tmp_path, WIDE, "second.py")
    write, written = _collector()
    run(_script(CHOICE_REVIEW, first, CHOICE_REVIEW, second, CHOICE_HISTORY,
                CHOICE_QUIT), write, history_path=history)
    output = "\n".join(written)
    assert "2 reviews" in output
    assert "first.py" in output and "second.py" in output
