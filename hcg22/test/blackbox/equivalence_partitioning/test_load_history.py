"""Black-box tests for load_history - US36b, Harshita (hcg22).

Technique: equivalence partitioning with boundary value analysis.
Function under test: core.storage.load_history(path).

Reads `reviews.dat` back into reports, **rejecting corrupt lines rather than
failing on them**. The other half of US36, and the story the whole storage
format was designed for.

    R1  one review                    -> one report, 0 rejected
    R2  several reviews               -> one report each, in file order
    R3  a corrupt line among good ones -> the rest survive, 1 rejected
    R4  an empty file                 -> ([], 0)
    R5  the file does not exist       -> ([], 0), not an error
    R6  a FUNC line before any REPORT -> rejected as an orphan
    R7  every line corrupt            -> ([], n)
    R8  the path is a directory       -> OSError

### What it returns

    (reports, rejected)

A list and a count. US34's docstring said *"counting and reporting the rejected
lines is US36's job"*, and this is where that is paid. A caller comparing the
count against the number of lines it wrote with `save_review` can tell whether a
history has decayed.

### R5 is the decision worth arguing about

**A missing history file is not an error.** On first run there is no
`reviews.dat`, and a user who has never saved a review has an empty history
rather than a broken one.

That is the opposite of `scan_file`, which raises `OSError` for a missing path -
and the two are right for different reasons. `scan_file`'s path is **named by
the user**, so a missing file means they mistyped something and silence would
hide it. `load_history`'s path is **the tool's own**, and its absence is the
ordinary state of a fresh installation.

Other `OSError`s still propagate. A directory where a file should be, or a
permission failure, is a real fault and R8 pins that the distinction is
specific to the file simply not being there.

### How reviews are separated

**A `REPORT` line starts a new review.** The `FUNC` and `ISSUE` lines after it
belong to it until the next `REPORT`. There is no separator and no count
header, which is exactly what US33 chose the tagged format for.

So R6 is a real case: a `FUNC` line appearing before any `REPORT` has no report
to join. It is rejected rather than silently dropped, because a reader
comparing counts should see it.

### R3 is the story's whole purpose

A corrupt line must cost its own record and nothing else. If the line is a
`FUNC`, its report loses one function and keeps the rest; if it is a `REPORT`,
the lines after it become orphans until the next good `REPORT`. **The damage is
bounded by the tag structure**, which is the argument US33 made for tags over a
header declaring counts.
"""

import pytest

from core.severity import MAJOR
from core.storage import load_history, save_review
from model.function_record import FunctionRecord
from model.issue import Issue
from model.review_report import ReviewReport


def _record(name="withdraw", start=12):
    return FunctionRecord(name, start, 20, 3, 2, 4, 1, 2, 1, 70, 0,
                          cc=5, rating="OK")


def _issue():
    return Issue("CC001", MAJOR, 12, "cyclomatic complexity 14 exceeds limit 10")


def _report(name="a.py", records=None, issues=None, score=85, grade="B"):
    return ReviewReport(name, 40, 8, 5, records or [], issues or [],
                        score, grade)


def test_r1_one_review(tmp_path):
    path = tmp_path / "reviews.dat"
    save_review(_report(records=[_record()], issues=[_issue()]), str(path))
    reports, rejected = load_history(str(path))
    assert rejected == 0
    assert len(reports) == 1
    assert reports[0].file_name == "a.py"
    assert len(reports[0].records) == 1
    assert len(reports[0].issues) == 1


def test_r2_several_reviews_in_file_order(tmp_path):
    path = tmp_path / "reviews.dat"
    for index in range(3):
        save_review(_report(name="f%d.py" % index, records=[_record()]),
                    str(path))
    reports, rejected = load_history(str(path))
    assert rejected == 0
    assert [r.file_name for r in reports] == ["f0.py", "f1.py", "f2.py"]


def test_r3_a_corrupt_line_costs_only_itself(tmp_path):
    path = tmp_path / "reviews.dat"
    save_review(_report(records=[_record("alpha", 1), _record("beta", 30)]),
                str(path))
    lines = path.read_text(encoding="utf-8").splitlines()
    lines[1] = "FUNC|alpha|x|20|3|2|5|OK"          # a non-numeric start_line
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    reports, rejected = load_history(str(path))
    assert rejected == 1
    assert len(reports) == 1
    assert [r.name for r in reports[0].records] == ["beta"]


def test_r4_an_empty_file(tmp_path):
    path = tmp_path / "reviews.dat"
    path.write_text("", encoding="utf-8")
    assert load_history(str(path)) == ([], 0)


def test_r5_a_missing_file_is_an_empty_history(tmp_path):
    # the first-run case: no history is not a broken history
    reports, rejected = load_history(str(tmp_path / "never-written.dat"))
    assert reports == []
    assert rejected == 0


def test_r6_a_func_line_before_any_report_is_an_orphan(tmp_path):
    path = tmp_path / "reviews.dat"
    path.write_text("FUNC|withdraw|12|20|3|2|5|OK\n", encoding="utf-8")
    reports, rejected = load_history(str(path))
    assert reports == []
    assert rejected == 1


def test_r7_every_line_corrupt(tmp_path):
    path = tmp_path / "reviews.dat"
    path.write_text("junk\nmore junk\nSUMMARY|1|2|3\n", encoding="utf-8")
    reports, rejected = load_history(str(path))
    assert reports == []
    assert rejected == 3


def test_r8_a_directory_is_rejected(tmp_path):
    with pytest.raises(OSError):
        load_history(str(tmp_path))


# --------------------------------------------------------------------------
# Boundary value analysis, and the round trip the format exists for.
# --------------------------------------------------------------------------


def test_the_round_trip_recovers_what_was_saved(tmp_path):
    path = tmp_path / "reviews.dat"
    original = _report(name="src/core/scanner.py",
                       records=[_record("alpha", 1), _record("beta", 30)],
                       issues=[_issue()], score=42, grade="E")
    save_review(original, str(path))
    reports, rejected = load_history(str(path))

    assert rejected == 0
    recovered = reports[0]
    assert recovered.file_name == original.file_name
    assert recovered.score == original.score
    assert recovered.grade == original.grade
    assert [r.name for r in recovered.records] == ["alpha", "beta"]
    assert [i.code for i in recovered.issues] == ["CC001"]


def test_the_counts_add_up_against_what_was_written(tmp_path):
    # the check a caller makes to see whether a history has decayed
    path = tmp_path / "reviews.dat"
    written = 0
    for index in range(4):
        written += save_review(_report(name="f%d.py" % index,
                                       records=[_record()], issues=[_issue()]),
                               str(path))
    reports, rejected = load_history(str(path))
    recovered = sum(1 + len(r.records) + len(r.issues) for r in reports)
    assert recovered + rejected == written


def test_a_corrupt_report_line_orphans_the_lines_after_it(tmp_path):
    path = tmp_path / "reviews.dat"
    save_review(_report(name="first.py", records=[_record()]), str(path))
    save_review(_report(name="second.py", records=[_record()]), str(path))
    lines = path.read_text(encoding="utf-8").splitlines()
    lines[2] = "REPORT|second.py|x|8|5|85|B|"      # the second REPORT, broken
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    reports, rejected = load_history(str(path))
    assert len(reports) == 1                       # only the first survives
    assert reports[0].file_name == "first.py"
    assert rejected == 2                           # the REPORT and its orphan


def test_a_report_with_no_functions_round_trips(tmp_path):
    path = tmp_path / "reviews.dat"
    save_review(_report(name="clean.py", score=100, grade="A"), str(path))
    reports, rejected = load_history(str(path))
    assert rejected == 0
    assert reports[0].records == []
    assert reports[0].issues == []
    assert reports[0].score == 100


def test_a_blank_line_in_the_file_is_rejected(tmp_path):
    path = tmp_path / "reviews.dat"
    save_review(_report(), str(path))
    path.write_text(path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    reports, rejected = load_history(str(path))
    assert len(reports) == 1
    assert rejected == 1


def test_us34s_tag_asymmetry_reaches_this_function(tmp_path):
    # A FUNC line whose tag is corrupted to REPORT parses successfully with
    # wrong semantics, so it starts a new review here. Recorded at US34 as a
    # design input to this story; pinned so the consequence is known.
    path = tmp_path / "reviews.dat"
    save_review(_report(records=[_record()]), str(path))
    lines = path.read_text(encoding="utf-8").splitlines()
    lines[1] = "REPORT" + lines[1][len("FUNC"):]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    reports, rejected = load_history(str(path))
    assert rejected == 0                           # nothing looks wrong
    assert len(reports) == 2                       # and the history is wrong
    assert reports[1].file_name == "withdraw"
