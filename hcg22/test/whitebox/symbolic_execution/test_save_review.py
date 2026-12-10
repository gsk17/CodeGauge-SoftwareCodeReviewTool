"""White-box tests for save_review - US36a, Harshita (hcg22).

Technique: symbolic execution with bounded loop unrolling, inter-procedural.
Function under test: core.storage.save_review(report, path).

**Symbolic inputs.** A symbolic reference R for the report, a symbolic string
for the path, and the derived sizes n and m for the report's records and
issues. Plus something no earlier story had: **the state of the filesystem**,
which is an input the signature does not mention.

    Path  Path condition                              Returns
    P1    R is None                                   ValueError
    P2    R valid, path not openable for append       OSError
    P3    R valid, path openable, n=0, m=0            1
    P4    R valid, path openable, 1 <= n+m <= 2       2 or 3
    P5    R valid, path openable, n+m >= 3            1 + n + m

Five paths at `k = 2` on the write loop, which is bounded by `1 + n + m` and
therefore never zero.

### Finding 1 - the first function whose path condition includes the world

Every function analysed before this one is a pure function of its arguments.
Two calls with the same arguments took the same path and returned the same
value, and that is what made the path conditions complete.

`save_review` breaks it twice over. **P2 depends on whether a directory exists
and is writable**, which no argument carries; and the *same call* with the
*same arguments* produces a different file depending on whether that file
already existed - the first append creates, the second extends.

So the function is deterministic in its return value and not in its effect.
`len(lines)` is a pure function of R; the file is not. **That split is the
whole of what makes this story different from the twenty-six before it**, and
it is why its random suite checks the file rather than the return.

### Finding 2 - the loop has no zero-iteration path, by a decision made in US33

`serialise_report` returns at least the REPORT line for any report it accepts,
so `lines` is never empty and the write loop always runs. There is no "wrote
nothing" path to test.

That is US33's "never an empty list" decision reaching two stories forward. Had
it returned `[]` for an empty report, this function would return 0, and **a
successful write of an empty review would be indistinguishable from a failure
that returned 0** - which is exactly the confusion US33 avoided, now paying off
somewhere its author could not see.

### Finding 3 - there is no exception handling, and that is the design

`open` can raise `OSError` for a missing directory, a directory given as a
path, a permission failure or a full disk. None is caught.

Catching would mean returning something - 0, or None - and a caller could not
then distinguish a failed write from a successful one, because the success
value is already a count. The alternatives are an exception or a sentinel, and
a sentinel that collides with a legitimate return value is worse than an
exception.

**This is the opposite decision to US34's**, taken by the same member a week
apart, and the pair is worth reading together. `parse_record_line` returns
`None` for a corrupt line **because one bad line must not destroy a history**;
`save_review` raises **because one failed write must not look like a success**.
Both protect `load_history`; they protect it from different things.

### Finding 4 - the trailing newline is the whole of the append contract

The loop writes `line + "\\n"` for every line including the last, so a file
this function wrote always ends in a newline, so the next append starts on a
fresh line.

Symbolically: let `F` be the file content before a call and `W` the lines
written. The postcondition is `F' = F + concat(w + "\\n" for w in W)`, and the
line count of `F'` is the line count of `F` plus `|W|` **if and only if `F` is
empty or ends in a newline.** The invariant is self-sustaining - every write
preserves the precondition for the next - but it is not self-starting: it holds
for an empty file by vacuity.

**A file this function did not write can break it.** If a user appends a line
without a terminator by hand, the next `save_review` joins its REPORT line onto
that line, and `parse_record_line` rejects the result. One corrupt line, which
is the failure mode the format was designed for - so the damage is contained,
but it is contained by US34 rather than prevented here.

### Finding 5 - `k = 2` on the write loop buys nothing, and the reason is familiar

The loop body is `handle.write(line + "\\n")`. No state crosses iterations: no
accumulator, no comparison with a previous line, no index arithmetic. Iteration
*j* is independent of *j*.

So nothing emerges at `k = 3` that `k = 2` does not show, exactly as US33 found
for its two loops. **Four loops have now been analysed in the storage and
scanner modules and the bound was necessary in two and conventional in two**,
which is the argument for justifying it per loop rather than citing it as a
project rule.

The interesting multiplicity here is not within one call but **across calls** -
the accumulation identity - and that is a property no unrolling bound reaches.
"""

import pytest

from core.severity import MAJOR
from core.storage import (
    DELIMITER,
    TAG_REPORT,
    parse_record_line,
    save_review,
    serialise_report,
)
from model.function_record import FunctionRecord
from model.issue import Issue
from model.review_report import ReviewReport


def _record(name="withdraw", start=12):
    return FunctionRecord(name, start, 20, 3, 2, 4, 1, 2, 1, 70, 0,
                          cc=5, rating="OK")


def _issue():
    return Issue("CC001", MAJOR, 12, "cyclomatic complexity 14 exceeds limit 10")


def _report(records=None, issues=None, name="a.py"):
    return ReviewReport(name, 40, 8, 5, records or [], issues or [], 85, "B")


def _lines(path):
    return path.read_text(encoding="utf-8").splitlines()


def test_p1_none_is_rejected(tmp_path):
    with pytest.raises(ValueError):
        save_review(None, str(tmp_path / "r.dat"))


def test_p2_an_unopenable_path(tmp_path):
    with pytest.raises(OSError):
        save_review(_report(), str(tmp_path / "nope" / "r.dat"))


def test_p3_the_smallest_write(tmp_path):
    path = tmp_path / "r.dat"
    assert save_review(_report(), str(path)) == 1


def test_p4_and_p5_the_bounded_loop(tmp_path):
    for index, (records, issues) in enumerate((
            ([_record()], []), ([], [_issue()]), ([_record()], [_issue()]),
            ([_record()] * 2, [_issue()] * 2))):
        path = tmp_path / ("p%d.dat" % index)
        assert save_review(_report(records, issues), str(path)) == \
            1 + len(records) + len(issues)


def test_finding_1_the_return_is_pure_and_the_effect_is_not(tmp_path):
    report = _report(records=[_record()])
    first = tmp_path / "one.dat"
    second = tmp_path / "two.dat"
    # same arguments, same return, different file state each time
    assert save_review(report, str(first)) == save_review(report, str(second))
    assert _lines(first) == _lines(second)
    assert save_review(report, str(first)) == 2      # the same return again
    assert len(_lines(first)) == 4                   # and a different file


def test_finding_1_the_filesystem_is_an_input_the_signature_does_not_name(tmp_path):
    report = _report()
    good = tmp_path / "ok.dat"
    bad = tmp_path / "missing" / "ok.dat"
    assert save_review(report, str(good)) == 1
    with pytest.raises(OSError):
        save_review(report, str(bad))        # same report, different world


def test_finding_2_the_loop_never_runs_zero_times(tmp_path):
    # serialise_report never returns an empty list, so there is no such path
    for index, report in enumerate((_report(), _report(records=[_record()]),
                                    _report(issues=[_issue()]))):
        assert len(serialise_report(report)) >= 1
        path = tmp_path / ("nz%d.dat" % index)
        assert save_review(report, str(path)) >= 1


def test_finding_3_an_os_error_propagates_rather_than_returning_a_sentinel(tmp_path):
    # a count of 0 would be ambiguous against a legitimate return
    with pytest.raises(OSError):
        save_review(_report(), str(tmp_path / "gone" / "r.dat"))


def test_finding_3_the_opposite_decision_to_us34_by_the_same_module(tmp_path):
    # parse_record_line returns None for bad data; save_review raises for a
    # bad write. Both protect load_history, from different things.
    assert parse_record_line("JUNK|1|2") is None
    with pytest.raises(OSError):
        save_review(_report(), str(tmp_path / "gone" / "r.dat"))


def test_finding_4_the_invariant_is_self_sustaining(tmp_path):
    path = tmp_path / "r.dat"
    for round_number in range(1, 6):
        save_review(_report(name="f%d.py" % round_number), str(path))
        text = path.read_text(encoding="utf-8")
        assert text.endswith("\n")
        assert len(_lines(path)) == round_number


def test_finding_4_a_file_written_by_hand_can_break_it(tmp_path):
    # the precondition is not self-starting; US34 contains the damage
    path = tmp_path / "r.dat"
    path.write_text("REPORT|hand.py|1|1|1|90|A|", encoding="utf-8")   # no newline
    save_review(_report(name="after.py"), str(path))
    lines = _lines(path)
    assert len(lines) == 1                      # the two joined
    assert parse_record_line(lines[0]) is None  # and US34 rejects the result


def test_finding_5_the_loop_body_carries_no_state(tmp_path):
    # each line written alone equals the same line written in a batch
    report = _report(records=[_record("a", 1), _record("b", 2)],
                     issues=[_issue()])
    batched = tmp_path / "batch.dat"
    save_review(report, str(batched))
    assert _lines(batched) == serialise_report(report)


def test_finding_5_nothing_new_appears_at_a_third_iteration(tmp_path):
    for count in (2, 3, 4):
        path = tmp_path / ("k%d.dat" % count)
        report = _report(records=[_record() for _ in range(count)])
        assert save_review(report, str(path)) == 1 + count
        tags = [l.split(DELIMITER)[0] for l in _lines(path)]
        assert tags[0] == TAG_REPORT
        assert len(tags) == 1 + count
