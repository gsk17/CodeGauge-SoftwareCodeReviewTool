"""Black-box tests for the menu - US39, Saaket (ssl21).

Technique: random testing against invariants.
Functions under test: cli.menu.run(read, write), cli.menu.handle_review_choice,
cli.menu.apply_threshold_change.

Input sequences are generated rather than written out, and the tests assert
properties every session must satisfy whatever a person types. The seed is
fixed so a failure replays exactly.

**This is the only suite in the project whose input is a person.** Every other
random suite generates integers or source lines; this one generates
keystrokes - valid choices, invalid choices, blank lines, paths that exist and
paths that do not, threshold names real and invented, and values that are
numbers, nearly numbers and nothing like numbers.

The invariants are the four promises a menu has to keep:

    it always terminates
    it never raises, whatever is typed
    the thresholds are valid at every moment
    a rejected input changes nothing

The third is the one worth having. `Thresholds.validate` decides what is
acceptable and `apply_threshold_change` is the only caller that acts on it, so
the property "no sequence of menu input can produce a configuration the
validator would reject" is a statement about the pair - and it is exactly the
property that would fail if the menu ever wrote the value before judging it.

The fourth is why the tests check the whole object rather than the one field
being changed: a rejection that reset an unrelated threshold would satisfy
"the previous value is kept" for the field under test and still be wrong.
"""

import io
import os
import random

import pytest

from cli.menu import apply_threshold_change, handle_review_choice, run
from core.storage import load_history
from model.thresholds import Thresholds

SEED = 20261216
TRIALS = 60

CHOICES = ("1", "2", "3", "4", "5", "6", "0", "", " ", "quit", "banana", "-1")
NAMES = Thresholds.NAMES + ("", "banana", "COMPLEXITY_LIMIT", "complexity",
                            "__class__", "validate")
VALUES = ("0", "1", "2", "3", "4", "7", "10", "100", "500", "-1", "-99",
          "abc", "", " ", "4.5", "1e3", "True", "+6", "  8  ", "0x10", "٣")


def _snapshot(thresholds):
    return tuple(getattr(thresholds, name) for name in Thresholds.NAMES)


def _is_valid(thresholds):
    for name in Thresholds.NAMES:
        if not Thresholds.validate(name, getattr(thresholds, name)):
            return False
    return True


def _script(lines):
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


def _module(tmp_path, name, functions=2):
    lines = ["# a generated module"]
    for index in range(functions):
        lines.append("def f%d(%s):"
                     % (index, ", ".join("p%d" % i for i in range(index + 1))))
        lines.append("    return p0")
    path = tmp_path / name
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)


def _keystrokes(rng, tmp_path, length=12):
    """A random session: choices, paths, names and values, in any order."""
    real = _module(tmp_path, "real%d.py" % rng.randint(0, 10 ** 6))
    pool = list(CHOICES) + [real, str(tmp_path / "gone.py"), str(tmp_path)] \
        + list(NAMES) + list(VALUES)
    return [rng.choice(pool) for _ in range(rng.randint(0, length))]


# --------------------------------------------------------------------------
# It always terminates, and never raises.
# --------------------------------------------------------------------------


def test_any_input_sequence_terminates_without_raising(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        write, written = _collector()
        history = str(tmp_path / ("h%d.dat" % trial))
        run(_script(_keystrokes(rng, tmp_path)), write, history_path=history)
        assert isinstance(written, list)


def test_a_session_of_only_invalid_choices_terminates(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        noise = [rng.choice(("banana", "", " ", "0", "9", "-1"))
                 for _ in range(rng.randint(1, 20))]
        write, written = _collector()
        run(_script(noise), write, history_path=str(tmp_path / "n.dat"))
        assert written != []


def test_quitting_always_ends_the_session(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        before = _keystrokes(rng, tmp_path, 4)
        write, written = _collector()
        # "5" quits, so nothing after it is ever read
        read = _script(before + ["5"] + ["banana"] * 50)
        run(read, write, history_path=str(tmp_path / ("q%d.dat" % trial)))
        assert written != []


# --------------------------------------------------------------------------
# The thresholds are valid at every moment.
# --------------------------------------------------------------------------


def test_no_sequence_of_changes_makes_a_configuration_invalid():
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        thresholds = Thresholds()
        for _ in range(rng.randint(1, 30)):
            apply_threshold_change(thresholds, rng.choice(NAMES),
                                   rng.choice(VALUES))
            assert _is_valid(thresholds)


def test_a_rejected_change_changes_nothing_at_all():
    rng = random.Random(SEED)
    for trial in range(TRIALS * 4):
        thresholds = Thresholds()
        before = _snapshot(thresholds)
        name, text = rng.choice(NAMES), rng.choice(VALUES)
        if apply_threshold_change(thresholds, name, text) is False:
            assert _snapshot(thresholds) == before, (name, text)


def test_an_accepted_change_changes_exactly_one_field():
    rng = random.Random(SEED)
    for trial in range(TRIALS * 4):
        thresholds = Thresholds()
        before = _snapshot(thresholds)
        name, text = rng.choice(NAMES), rng.choice(VALUES)
        if apply_threshold_change(thresholds, name, text) is True:
            after = _snapshot(thresholds)
            differing = [index for index in range(len(before))
                         if before[index] != after[index]]
            assert len(differing) <= 1      # setting a value to itself is 0
            if differing:
                assert Thresholds.NAMES[differing[0]] == name


def test_the_result_is_always_a_bool():
    rng = random.Random(SEED)
    for trial in range(TRIALS * 4):
        result = apply_threshold_change(Thresholds(), rng.choice(NAMES),
                                        rng.choice(VALUES))
        assert result is True or result is False


def test_an_accepted_value_always_satisfies_the_validator():
    rng = random.Random(SEED)
    for trial in range(TRIALS * 4):
        thresholds = Thresholds()
        name, text = rng.choice(NAMES), rng.choice(VALUES)
        if apply_threshold_change(thresholds, name, text):
            assert Thresholds.validate(name, getattr(thresholds, name))


def test_a_session_of_random_changes_leaves_a_usable_configuration(tmp_path):
    # the end-to-end form of the same property: drive option 2 repeatedly and
    # then review a file, which would raise if any limit were below 1
    rng = random.Random(SEED)
    for trial in range(20):
        keys = []
        for _ in range(rng.randint(1, 8)):
            keys += ["2", rng.choice(NAMES), rng.choice(VALUES)]
        path = _module(tmp_path, "after%d.py" % trial)
        keys += ["1", path, "5"]
        write, written = _collector()
        run(_script(keys), write,
            history_path=str(tmp_path / ("c%d.dat" % trial)))
        assert "Traceback" not in "\n".join(written)


# --------------------------------------------------------------------------
# The history only ever grows, and everything in it parses.
# --------------------------------------------------------------------------


def test_every_line_the_menu_writes_can_be_read_back(tmp_path):
    rng = random.Random(SEED)
    for trial in range(20):
        history = str(tmp_path / ("rt%d.dat" % trial))
        keys = []
        for _ in range(rng.randint(1, 4)):
            keys += ["1", _module(tmp_path, "m%d_%d.py" % (trial, len(keys)))]
        keys.append("5")
        write, written = _collector()
        run(_script(keys), write, history_path=history)
        reports, rejected = load_history(history)
        assert rejected == 0
        assert len(reports) >= 1


def test_a_failed_review_never_writes_to_the_history(tmp_path):
    rng = random.Random(SEED)
    for trial in range(20):
        history = str(tmp_path / ("f%d.dat" % trial))
        keys = []
        for _ in range(rng.randint(1, 5)):
            keys += ["1", rng.choice((str(tmp_path / "gone.py"),
                                      str(tmp_path), "", "   "))]
        keys.append("5")
        write, written = _collector()
        run(_script(keys), write, history_path=history)
        assert load_history(history) == ([], 0)


def test_the_history_never_shrinks(tmp_path):
    rng = random.Random(SEED)
    history = str(tmp_path / "grow.dat")
    previous = 0
    for trial in range(20):
        write, written = _collector()
        run(_script(["1", _module(tmp_path, "g%d.py" % trial), "5"]), write,
            history_path=history)
        lines = len(io.open(history, encoding="utf-8").read().splitlines())
        assert lines >= previous
        previous = lines


# --------------------------------------------------------------------------
# handle_review_choice, over generated paths.
# --------------------------------------------------------------------------


def test_the_review_helper_always_returns_text(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = rng.choice((_module(tmp_path, "ok%d.py" % trial),
                           str(tmp_path / "gone.py"), str(tmp_path), "",
                           "no/such/place.py", "   "))
        text = handle_review_choice(path, Thresholds())
        assert isinstance(text, str)
        assert text.strip() != ""


def test_a_readable_file_always_mentions_its_own_name(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        name = "named%d.py" % rng.randint(0, 10 ** 6)
        text = handle_review_choice(_module(tmp_path, name), Thresholds())
        assert name in text


def test_an_unreadable_path_always_says_so(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = str(tmp_path / ("missing%d.py" % rng.randint(0, 10 ** 6)))
        assert "Cannot read" in handle_review_choice(path, Thresholds())


def test_nothing_is_printed_by_either_helper(tmp_path):
    import contextlib

    captured = io.StringIO()
    rng = random.Random(SEED)
    with contextlib.redirect_stdout(captured):
        for trial in range(TRIALS):
            handle_review_choice(_module(tmp_path, "p%d.py" % trial),
                                 Thresholds())
            apply_threshold_change(Thresholds(), rng.choice(NAMES),
                                   rng.choice(VALUES))
    assert captured.getvalue() == ""
