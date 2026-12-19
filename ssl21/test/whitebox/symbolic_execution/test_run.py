"""White-box tests for the menu - US39, Saaket (ssl21).

Technique: symbolic execution, inter-procedural by inlining.
Functions under test: cli.menu.run and the helpers it dispatches to.

**Symbolic inputs.** A symbolic sequence of answers - the keystrokes - and the
`Thresholds` the session carries. Writing S for the answer sequence and T for
the thresholds, the body of one iteration has seven leaves:

    Path  Path condition                       Witness             Effect
    P1    head(S) = exhausted                  ()                  return
    P2    head(S) = "5"                        ("5",)              "Goodbye.", return
    P3    head(S) = "1"                        ("1", path, "5")    a review
    P4    head(S) = "2"                        ("2", name, value)  a threshold change
    P5    head(S) = "3"                        ("3", "5")          the history
    P6    head(S) = "4"                        ("4", "5")          the thresholds
    P7    otherwise                            ("x", "5")          a refusal

and P3 and P4 branch again on the answers that follow them - a path that is not
given, a file that cannot be read, a value that cannot be used.

**Seven leaves per iteration, and the number of iterations is not bounded by
anything in the program.**

### Finding 1 - the first function in the project whose termination is a
property of its input

Every loop analysed in thirty-two stories runs over a sequence that is already
in memory: characters in a line, commas in a signature, lines in a file,
records in a report. Each terminates because the sequence is finite, which is a
fact about the program.

`while True:` terminates because **the person quits, or the answers run out.**
That is a fact about the input. The proof obligation is different in kind, and
it is discharged like this:

    every path through the body either returns, or consumes at least one answer
    `_ask` returns None when the answers are exhausted
    every caller of `_ask` returns when it gets None

So for a finite answer sequence of length n, the loop runs at most n + 1 times
and then returns. **For an infinite one - a person at a terminal - it does not
terminate, and that is the specification**, not a defect. A menu that stopped
on its own would be a menu with a bug.

The practical consequence for the suite is that the tests supply finite
sequences, and the property "every session ends" is checked over generated
sequences in the black-box random suite rather than asserted here. This is the
only function in the project where that split was necessary.

### Finding 2 - two more dead branches, and the same proof as US36b's

`Thresholds.validate` refuses a value that is not an `int`, and refuses a
`bool` specifically - the `bool` guard is there because `True` is an `int` in
Python and a caller passing it would otherwise set a threshold to 1.

Through `apply_threshold_change` **neither can be reached.** The value is
produced by `int(text.strip())`, whose postcondition is an `int` that is not a
`bool`. So:

| Guard | Reachable from the menu? | Why |
|---|---|---|
| `name not in NAMES` | yes | the person types the name |
| `not isinstance(value, int)` | **no** | `int()` returns an `int` |
| `isinstance(value, bool)` | **no** | `int()` never returns a `bool` |
| `value < 1` | yes | `"0"`, `"-1"` |
| a severity limit `< 2` | yes | `"1"` |

That makes four and five of the project's dead branches, both proved from a
postcondition rather than from an unsatisfiable system - the same argument as
US36b's `line is None`, and for the same underlying reason: **a value produced
by a function cannot violate that function's postcondition, and no amount of
input can make it.**

They are not wrong. `Thresholds.validate` is public and the menu is not its only
possible caller; the guard is what would catch a caller passing `True`
directly, which the suite checks by doing exactly that. The finding is that
**the project now has two kinds of dead code** - guards that no input can reach
because the arithmetic forbids it, and guards that no input can reach because a
callee's type forbids it - and the second kind is cheaper to prove and more
likely to be correct to keep.

### Finding 3 - the weakest oracle in the project, and this time it is not close

US38's write-up claimed the weakest oracle, because `format_report` returns
prose and prose has no exact answer. `run` returns **nothing**. Its entire
observable behaviour is

    what it wrote, in order, and what it left in the history file

so the oracle is a list of strings plus a side effect, and there is no value to
compare against anything. The suites assert three things instead: that the
right phrases appear, that the counts of those phrases are right - the
invalid-choice message once per invalid choice, exactly - and that the history
file afterwards parses back through `load_history` with nothing rejected.

**The third is the only hard oracle this story has**, and it exists only because
US34 and US36b built a reader for the format US33 wrote. A menu whose output
nothing could parse would be untestable except by reading it.

### Finding 4 - the dispatch is a chain, which completes the project's set

Seven mutually exclusive string comparisons: at most one is true, so there is
nothing to combine and the tree is a line. The six rules produced chains;
US18 and US38 produced cubes; US37 produced an accumulation.

**Three shapes, four stories, one procedure.** The shape of the exploration has
tracked the shape of the program every time, and never the technique - which is
the single most useful thing this project learned from applying the same four
techniques to thirty-three functions.

### Finding 5 - the session is the only state in the project

`thresholds` is created once and carried across iterations. Everything else in
this codebase is a function of its arguments; a threshold changed at option 2
is in force at option 1 afterwards, and that is the story's entire point -
*"without editing code"*.

So `k = 2` on the outer loop is **necessary**, for the same reason it was
necessary at US36b: one iteration cannot show that state persists. Two can, and
the test that does it changes a limit and then watches an issue not appear.
"""

import io

import pytest

from cli.menu import (
    CHOICE_HISTORY,
    CHOICE_QUIT,
    CHOICE_REVIEW,
    CHOICE_THRESHOLD,
    CHOICE_THRESHOLDS,
    apply_threshold_change,
    run,
)
from core.storage import load_history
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


def _module(tmp_path, name="sample.py"):
    path = tmp_path / name
    path.write_text("# a comment\ndef wide(a, b, c, d, e, f):\n    return a\n",
                    encoding="utf-8")
    return str(path)


#: one witness per leaf of a single iteration
WITNESSES = (
    ("P1", ()),
    ("P2", (CHOICE_QUIT,)),
    ("P3", (CHOICE_REVIEW, "<path>", CHOICE_QUIT)),
    ("P4", (CHOICE_THRESHOLD, "param_limit", "9", CHOICE_QUIT)),
    ("P5", (CHOICE_HISTORY, CHOICE_QUIT)),
    ("P6", (CHOICE_THRESHOLDS, CHOICE_QUIT)),
    ("P7", ("x", CHOICE_QUIT)),
)


def test_every_leaf_of_one_iteration_has_a_witness(tmp_path):
    path = _module(tmp_path)
    for name, answers in WITNESSES:
        answers = tuple(path if a == "<path>" else a for a in answers)
        write, written = _collector()
        run(_script(*answers), write,
            history_path=str(tmp_path / ("%s.dat" % name)))
        assert written != [], name


def test_the_seven_leaves_are_mutually_exclusive(tmp_path):
    # a chain, not a cube: at most one comparison is true for any answer
    choices = (CHOICE_REVIEW, CHOICE_THRESHOLD, CHOICE_HISTORY,
               CHOICE_THRESHOLDS, CHOICE_QUIT)
    assert len(set(choices)) == len(choices)
    for choice in choices:
        assert sum(1 for other in choices if other == choice) == 1


# --------------------------------------------------------------------------
# Finding 1 - termination is a property of the input.
# --------------------------------------------------------------------------


def test_a_finite_answer_sequence_always_ends_the_session(tmp_path):
    # at most n + 1 iterations for n answers, then a return
    for length in range(0, 12):
        answers = ["banana"] * length
        write, written = _collector()
        run(_script(*answers), write, history_path=str(tmp_path / "t.dat"))
        assert written != []


def test_every_prompt_treats_an_exhausted_sequence_as_a_quit(tmp_path):
    # the three prompts that are not the menu: a path, a name, a value
    for answers in ((CHOICE_REVIEW,), (CHOICE_THRESHOLD,),
                    (CHOICE_THRESHOLD, "param_limit")):
        write, written = _collector()
        run(_script(*answers), write, history_path=str(tmp_path / "e.dat"))
        assert "Goodbye." not in written      # ended, rather than quit


def test_quitting_ends_the_session_whatever_follows(tmp_path):
    write, written = _collector()
    run(_script(CHOICE_QUIT, *["banana"] * 50), write,
        history_path=str(tmp_path / "q.dat"))
    assert written.count("Goodbye.") == 1
    assert "not a valid choice" not in "\n".join(written)


# --------------------------------------------------------------------------
# Finding 2 - the two dead guards in the inlined validator.
# --------------------------------------------------------------------------


def test_the_type_guards_are_unreachable_from_typed_text():
    for text in ("0", "1", "4", "100", "-7", "+6", " 8 ", "007"):
        value = int(text.strip())
        assert isinstance(value, int) and not isinstance(value, bool)


def test_the_type_guards_are_reachable_by_a_direct_caller():
    assert Thresholds.validate("param_limit", True) is False
    assert Thresholds.validate("param_limit", False) is False
    assert Thresholds.validate("param_limit", 4.0) is False


def test_a_true_literal_never_becomes_a_threshold_of_one():
    # what the bool guard protects against, prevented here one step earlier
    thresholds = Thresholds()
    assert apply_threshold_change(thresholds, "param_limit", "True") is False
    assert thresholds.param_limit == 4


def test_the_three_live_guards_are_each_reachable():
    thresholds = Thresholds()
    assert apply_threshold_change(thresholds, "nope", "4") is False
    assert apply_threshold_change(thresholds, "param_limit", "0") is False
    assert apply_threshold_change(thresholds, "nesting_limit", "1") is False


# --------------------------------------------------------------------------
# Finding 3 - the only hard oracle this story has.
# --------------------------------------------------------------------------


def test_whatever_the_session_writes_to_the_history_parses_back(tmp_path):
    history = str(tmp_path / "reviews.dat")
    write, written = _collector()
    run(_script(CHOICE_REVIEW, _module(tmp_path, "a.py"),
                CHOICE_REVIEW, _module(tmp_path, "b.py"),
                CHOICE_REVIEW, str(tmp_path / "gone.py"),
                CHOICE_QUIT), write, history_path=history)
    reports, rejected = load_history(history)
    assert rejected == 0
    assert [r.file_name.endswith("a.py") for r in reports][0] is True
    assert len(reports) == 2                 # the failed review stored nothing


def test_the_invalid_choice_message_appears_once_per_invalid_answer(tmp_path):
    write, written = _collector()
    run(_script("9", "banana", "", " ", CHOICE_QUIT), write,
        history_path=str(tmp_path / "c.dat"))
    assert "\n".join(written).count("not a valid choice") == 4


def test_nothing_the_session_writes_contains_the_storage_delimiter(tmp_path):
    history = str(tmp_path / "reviews.dat")
    write, written = _collector()
    run(_script(CHOICE_REVIEW, _module(tmp_path), CHOICE_HISTORY, CHOICE_QUIT),
        write, history_path=history)
    for line in io.open(history, encoding="utf-8").read().splitlines():
        assert line.count("|") in (4, 7)     # the arity each tag declares


# --------------------------------------------------------------------------
# Finding 5 - the session carries the only state in the project.
# --------------------------------------------------------------------------


def test_a_threshold_set_in_one_iteration_holds_in_the_next(tmp_path):
    path = _module(tmp_path)
    write, written = _collector()
    run(_script(CHOICE_REVIEW, path, CHOICE_THRESHOLD, "param_limit", "10",
                CHOICE_REVIEW, path, CHOICE_QUIT), write,
        history_path=str(tmp_path / "s.dat"))
    assert "\n".join(written).count("PAR001") == 1


def test_the_thresholds_start_at_the_defaults_every_session(tmp_path):
    path = _module(tmp_path)
    for _ in range(2):
        write, written = _collector()
        run(_script(CHOICE_THRESHOLD, "param_limit", "10", CHOICE_THRESHOLDS,
                    CHOICE_QUIT), write, history_path=str(tmp_path / "d.dat"))
        assert "param_limit is now 10" in "\n".join(written)
    # a fresh session shows 4 again: nothing is carried between sessions
    write, written = _collector()
    run(_script(CHOICE_THRESHOLDS, CHOICE_QUIT), write,
        history_path=str(tmp_path / "d.dat"))
    shown = [line for line in written if line.strip().startswith("param_limit")]
    assert shown and shown[-1].split()[-1] == "4"


def test_the_history_is_the_only_thing_that_outlives_a_session(tmp_path):
    history = str(tmp_path / "reviews.dat")
    path = _module(tmp_path)
    write, written = _collector()
    run(_script(CHOICE_REVIEW, path, CHOICE_QUIT), write, history_path=history)
    write, written = _collector()
    run(_script(CHOICE_HISTORY, CHOICE_QUIT), write, history_path=history)
    assert "1 reviews" in "\n".join(written)
