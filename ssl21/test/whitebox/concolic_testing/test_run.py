"""White-box tests for the menu - US39, Saaket (ssl21).

Technique: concolic (dynamic symbolic) execution, inter-procedural by inlining.
Functions under test: cli.menu.run and the helpers it dispatches to.

Seeded with **the session a person would actually have on their first run**:
review a file, see the report, quit.

    It.  Session                                   Negated            Next
    1    1, a real file, 5                         choice = "5"       a second option
    2    1, file, 3, 5                             reports is empty   look first
    3    3, 1, file, 5                             choice = "1"       change a limit
    4    2, param_limit, 10, 5                     accepted           a bad value
    5    2, param_limit, 0, 5                      int() succeeds     a bad word
    6    2, param_limit, abc, 5                    choice = "2"       show the limits
    7    4, 5                                      choice = "4"       a wrong key
    8    x, 5                                      choice is a key    nothing at all
    9    (no answers)                              answers remain     a path prompt
    10   1 (and nothing after)                     path is readable   a missing path
    11   1, no_such_file.py, 5                     OSError            an unmeasurable file
    12   1, multi-line signature, 5                a previous review  review it twice
    13   1, file, 1, file, 5                       none               -

Thirteen iterations, every leaf of the body, **no backtracking and one negation
refused.**

### Finding 1 - the walk grows the session rather than changing a value

Every earlier walk in this project negated a condition and asked for a
different *number*: a longer line, a deeper function, a smaller limit. US36b's
asked for a different *file*. This one asks for **a different conversation** -
and a conversation is a sequence whose later answers only exist if the earlier
ones chose the option that prompts for them.

So negating `choice == "1"` at iteration 3 does not edit an answer; it replaces
a whole branch of the session, because the path prompt that followed has no
meaning under the new choice. The walk therefore grows: thirteen sessions, each
one a few answers longer or differently shaped than the last, rather than
thirteen variations on one input.

**Three kinds of solver output across thirty-three stories** - a tuple of
integers, a document, and now a dialogue. The technique did not change; what
counts as an input did.

### Finding 2 - the refused negation is the loop itself

At iteration 9 the session is empty and the walk reaches the outermost
condition - the answers are exhausted, so `run` returns. Negating it asks for a
session in which the answers are **never** exhausted and the person never quits.

That is satisfiable in the real world and not in a test: it is a person sitting
at a terminal. There is no finite input the solver can produce, so the negation
is refused - **and unlike the project's other refused negations, the refusal
does not prove anything is dead.** The path is reachable; it is simply not
reachable by any terminating input.

It is the clearest limit of the technique the project has found. Concolic
execution explores what a finite input can reach, and the one thing a menu must
do - keep going until told to stop - is exactly the thing a finite input cannot
demonstrate. The property is stated and checked in the black-box random suite
instead, as "every finite session terminates", which is the contrapositive and
the best a test can do.

### Finding 3 - iteration 2 is the only one the seed could not have reached

Reviewing a file and then asking for the history shows the review that was just
saved. Asking for the history **first** shows "no reviews yet" - and no session
that begins with a review can reach that message, because the save happens
before control returns to the menu.

So the empty-history leaf is reachable only as the *first* thing a session does,
or in a session that never reviews anything. The walk found it by negating
"reports is empty" the wrong way round and then having to reorder the session,
which is the only reordering in thirteen iterations.

**That is what a first run looks like**, and it is worth knowing that the
project's own demo script has to show it before anything else or not at all.

### Finding 4 - four iterations spent on the same leaf, again

Iterations 4, 5 and 6 all exercise option 2, and iterations 10, 11 and 12 all
exercise option 1's failure modes. From `run`'s point of view each trio is one
leaf visited three times; the differences are inside
`apply_threshold_change` and `_attempt_review`.

US36b's walk reported the same shape - a third of it spent on a distinction the
caller discards. Here the caller does **not** discard it: each of the three
threshold outcomes and each of the three review outcomes produces a different
message, so the iterations are earning something. The contrast is the useful
part: **inlining costs iterations, and whether they are wasted depends on
whether the caller can tell the callee's outcomes apart.**

### What the walk does not reach

The two dead guards in `Thresholds.validate` - the type check and the `bool`
check - are never negated, because no answer can produce a value that is not an
`int`. They are recorded in the symbolic write-up and proved there from
`int()`'s postcondition rather than by exploration.
"""

import io

import pytest

from cli.menu import (
    CHOICE_HISTORY,
    CHOICE_QUIT,
    CHOICE_REVIEW,
    CHOICE_THRESHOLD,
    CHOICE_THRESHOLDS,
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


def _module(tmp_path, name="bank_account.py"):
    path = tmp_path / name
    path.write_text("# a small account module\n"
                    "def withdraw(account, amount, fee, limit, log, notify):\n"
                    "    return amount\n", encoding="utf-8")
    return str(path)


def _unmeasurable(tmp_path):
    path = tmp_path / "wrapped.py"
    path.write_text("def wide(\n        a, b):\n    return a\n",
                    encoding="utf-8")
    return str(path)


def _run(tmp_path, answers, name="h.dat"):
    write, written = _collector()
    run(_script(*answers), write, history_path=str(tmp_path / name))
    return "\n".join(written)


# --------------------------------------------------------------------------
# The thirteen sessions the walk produced.
# --------------------------------------------------------------------------


def test_iteration_1_the_first_run_a_person_would_have(tmp_path):
    output = _run(tmp_path, (CHOICE_REVIEW, _module(tmp_path), CHOICE_QUIT),
                  "it1.dat")
    assert "withdraw" in output
    assert "PAR001" in output
    assert "Goodbye." in output


def test_iteration_2_the_history_after_a_review(tmp_path):
    output = _run(tmp_path, (CHOICE_REVIEW, _module(tmp_path), CHOICE_HISTORY,
                             CHOICE_QUIT), "it2.dat")
    assert "1 reviews, 0 unreadable lines" in output


def test_iteration_3_the_history_before_a_review(tmp_path):
    output = _run(tmp_path, (CHOICE_HISTORY, CHOICE_REVIEW,
                             _module(tmp_path), CHOICE_QUIT), "it3.dat")
    assert "no reviews yet" in output
    assert output.index("no reviews yet") < output.index("withdraw")


def test_iteration_4_an_accepted_threshold(tmp_path):
    output = _run(tmp_path, (CHOICE_THRESHOLD, "param_limit", "10",
                             CHOICE_QUIT), "it4.dat")
    assert "param_limit is now 10" in output


def test_iteration_5_a_number_the_validator_refuses(tmp_path):
    output = _run(tmp_path, (CHOICE_THRESHOLD, "param_limit", "0",
                             CHOICE_QUIT), "it5.dat")
    assert "Rejected" in output and "param_limit" in output


def test_iteration_6_a_value_that_is_not_a_number(tmp_path):
    output = _run(tmp_path, (CHOICE_THRESHOLD, "param_limit", "abc",
                             CHOICE_QUIT), "it6.dat")
    assert "Rejected" in output


def test_iteration_7_the_thresholds(tmp_path):
    output = _run(tmp_path, (CHOICE_THRESHOLDS, CHOICE_QUIT), "it7.dat")
    for name in Thresholds.NAMES:
        assert name in output


def test_iteration_8_a_key_that_is_not_an_option(tmp_path):
    output = _run(tmp_path, ("x", CHOICE_QUIT), "it8.dat")
    assert "not a valid choice" in output


def test_iteration_9_no_answers_at_all(tmp_path):
    output = _run(tmp_path, (), "it9.dat")
    assert output.strip() != ""
    assert "Goodbye." not in output


def test_iteration_10_the_answers_end_at_the_path_prompt(tmp_path):
    output = _run(tmp_path, (CHOICE_REVIEW,), "it10.dat")
    assert "Goodbye." not in output


def test_iteration_11_a_path_that_cannot_be_read(tmp_path):
    missing = str(tmp_path / "no_such_file.py")
    output = _run(tmp_path, (CHOICE_REVIEW, missing, CHOICE_QUIT), "it11.dat")
    assert "Cannot read file" in output
    assert missing in output


def test_iteration_12_a_file_that_cannot_be_measured(tmp_path):
    output = _run(tmp_path, (CHOICE_REVIEW, _unmeasurable(tmp_path),
                             CHOICE_QUIT), "it12.dat")
    assert "Cannot review file" in output


def test_iteration_13_the_same_file_reviewed_twice(tmp_path):
    path = _module(tmp_path)
    output = _run(tmp_path, (CHOICE_REVIEW, path, CHOICE_REVIEW, path,
                             CHOICE_QUIT), "it13.dat")
    assert "Compared with the last review: UNCHANGED" in output


# --------------------------------------------------------------------------
# Finding 1 - the walk grows the session.
# --------------------------------------------------------------------------


def test_each_session_is_a_different_conversation_not_a_different_value(tmp_path):
    # the answers that follow a choice exist only because of that choice
    review = (CHOICE_REVIEW, _module(tmp_path), CHOICE_QUIT)
    change = (CHOICE_THRESHOLD, "param_limit", "10", CHOICE_QUIT)
    assert len(review) == len(change) - 1
    assert _run(tmp_path, review, "g1.dat") != _run(tmp_path, change, "g2.dat")


def test_an_answer_meant_for_one_prompt_is_read_by_another(tmp_path):
    # "5" after option 1 is a path, not a quit - which is why the walk cannot
    # simply append answers to a session and expect the same leaves
    output = _run(tmp_path, (CHOICE_REVIEW, CHOICE_QUIT), "g3.dat")
    assert "Cannot read file: 5" in output


# --------------------------------------------------------------------------
# Finding 2 - the negation the walk cannot satisfy.
# --------------------------------------------------------------------------


def test_every_finite_session_terminates(tmp_path):
    # the contrapositive of the negation that was refused: no finite answer
    # sequence makes the loop run forever
    for length in (0, 1, 2, 5, 13, 40):
        output = _run(tmp_path, tuple(["banana"] * length), "f%d.dat" % length)
        assert output.strip() != ""


def test_the_loop_runs_once_per_answer_at_most(tmp_path):
    # n answers, so at most n menus are shown before the return
    for length in (0, 1, 3, 7):
        write, written = _collector()
        run(_script(*(["banana"] * length)), write,
            history_path=str(tmp_path / "n.dat"))
        menus = sum(1 for line in written if line == "CO7095 CODE REVIEW TOOL")
        assert menus == length + 1


# --------------------------------------------------------------------------
# Finding 3 - the empty history is reachable only first.
# --------------------------------------------------------------------------


def test_the_empty_history_message_cannot_follow_a_successful_review(tmp_path):
    path = _module(tmp_path)
    output = _run(tmp_path, (CHOICE_REVIEW, path, CHOICE_HISTORY, CHOICE_QUIT),
                  "e1.dat")
    assert "no reviews yet" not in output


def test_the_empty_history_message_survives_a_failed_review(tmp_path):
    # nothing was stored, so the history is still empty
    output = _run(tmp_path, (CHOICE_REVIEW, str(tmp_path / "gone.py"),
                             CHOICE_HISTORY, CHOICE_QUIT), "e2.dat")
    assert "no reviews yet" in output


# --------------------------------------------------------------------------
# Finding 4 - three outcomes each, and the caller can tell them apart.
# --------------------------------------------------------------------------


def test_the_three_threshold_outcomes_produce_three_messages(tmp_path):
    accepted = _run(tmp_path, (CHOICE_THRESHOLD, "param_limit", "10",
                               CHOICE_QUIT), "t1.dat")
    refused = _run(tmp_path, (CHOICE_THRESHOLD, "param_limit", "0",
                              CHOICE_QUIT), "t2.dat")
    unparsed = _run(tmp_path, (CHOICE_THRESHOLD, "param_limit", "abc",
                               CHOICE_QUIT), "t3.dat")
    assert "is now 10" in accepted
    assert "'0'" in refused
    assert "'abc'" in unparsed


def test_the_three_review_outcomes_produce_three_messages(tmp_path):
    ok = _run(tmp_path, (CHOICE_REVIEW, _module(tmp_path), CHOICE_QUIT),
              "r1.dat")
    unreadable = _run(tmp_path, (CHOICE_REVIEW, str(tmp_path / "gone.py"),
                                 CHOICE_QUIT), "r2.dat")
    unmeasurable = _run(tmp_path, (CHOICE_REVIEW, _unmeasurable(tmp_path),
                                   CHOICE_QUIT), "r3.dat")
    assert "CodeGauge review" in ok
    assert "Cannot read file" in unreadable
    assert "Cannot review file" in unmeasurable


def test_only_the_successful_review_reaches_the_history(tmp_path):
    history = str(tmp_path / "mixed.dat")
    write, written = _collector()
    run(_script(CHOICE_REVIEW, str(tmp_path / "gone.py"),
                CHOICE_REVIEW, _unmeasurable(tmp_path),
                CHOICE_REVIEW, _module(tmp_path),
                CHOICE_QUIT), write, history_path=history)
    reports, rejected = load_history(history)
    assert (len(reports), rejected) == (1, 0)
