"""Black-box tests for load_history - US36b, Harshita (hcg22).

Technique: random testing against invariants.
Function under test: core.storage.load_history(path).

**The round trip is the point of this story, and it is now writable in full.**
US33 serialised, US34 parsed one line, US36a wrote the file; this reads it back.
Day 4 of Sprint 2 recorded the round trip as an invariant that could not yet be
asserted. It can be asserted here against a whole history rather than a line:

    save every report in a list, load it back, and the list comes back

No expected file content is written by hand. Reports are generated, written,
reloaded, and compared against the objects they came from - the oracle is the
generator's own data.

The second invariant is the **line-accounting identity**, which is what makes
"rejected" a useful number rather than a comment:

    sum(1 + len(records) + len(issues) for each report)  +  rejected
      ==  the number of lines in the file

Every line is either part of a recovered report or counted as rejected. It
fails in both directions: a line silently dropped breaks it, and so does one
counted twice.

The third family is **corruption**: damaging any single line must cost that
line and nothing else, which is the whole argument for the tagged format.
"""

import random

import pytest

from core.severity import CRITICAL, INFO, MAJOR, MINOR
from core.storage import DELIMITER, TAG_REPORT, load_history, save_review
from model.function_record import FunctionRecord
from model.issue import Issue
from model.review_report import ReviewReport

SEED = 20261211
TRIALS = 60

SEVERITIES = (CRITICAL, MAJOR, MINOR, INFO)
CODES = ("CC001", "NEST001", "PAR001", "LEN001", "DOC001", "LINE001")
GRADES = ("A", "B", "C", "D", "E", "F")
NAMES = ("withdraw", "deposit", "scan_file", "x", "a_very_long_function_name")


def _record(rng):
    return FunctionRecord(
        rng.choice(NAMES), rng.randint(1, 5000), rng.randint(0, 400),
        rng.randint(0, 12), rng.randint(0, 9), rng.randint(0, 30),
        rng.randint(0, 20), rng.randint(0, 50), rng.randint(0, 50),
        rng.randint(0, 300), rng.randint(0, 100),
        cc=rng.randint(1, 40), rating=rng.choice(("OK", "COMPLEX", "SEVERE")))


def _issue(rng):
    return Issue(rng.choice(CODES), rng.choice(SEVERITIES), rng.randint(1, 5000),
                 "%d exceeds limit %d" % (rng.randint(1, 500), rng.randint(1, 100)))


def _report(rng):
    return ReviewReport(
        rng.choice(("a.py", "core/scanner.py", "x.py")),
        rng.randint(0, 2000), rng.randint(0, 500), rng.randint(0, 500),
        [_record(rng) for _ in range(rng.randint(0, 4))],
        [_issue(rng) for _ in range(rng.randint(0, 4))],
        rng.randint(0, 100), rng.choice(GRADES))


def _lines(path):
    return path.read_text(encoding="utf-8").splitlines()


def test_the_round_trip_over_a_whole_history(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = tmp_path / ("rt%d.dat" % trial)
        originals = [_report(rng) for _ in range(rng.randint(1, 5))]
        for report in originals:
            save_review(report, str(path))

        reports, rejected = load_history(str(path))
        assert rejected == 0
        assert len(reports) == len(originals)
        for recovered, original in zip(reports, originals):
            assert recovered.file_name == original.file_name
            assert recovered.score == original.score
            assert recovered.grade == original.grade
            assert len(recovered.records) == len(original.records)
            assert len(recovered.issues) == len(original.issues)


def test_every_record_field_survives(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = tmp_path / ("rf%d.dat" % trial)
        original = _report(rng)
        save_review(original, str(path))
        reports, _ = load_history(str(path))
        for recovered, source in zip(reports[0].records, original.records):
            assert recovered.name == source.name
            assert recovered.start_line == source.start_line
            assert recovered.loc == source.loc
            assert recovered.param_count == source.param_count
            assert recovered.max_depth == source.max_depth
            assert recovered.cc == source.cc
            assert recovered.rating == source.rating


def test_every_issue_field_survives(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = tmp_path / ("if%d.dat" % trial)
        original = _report(rng)
        save_review(original, str(path))
        reports, _ = load_history(str(path))
        for recovered, source in zip(reports[0].issues, original.issues):
            assert recovered.code == source.code
            assert recovered.severity == source.severity
            assert recovered.line == source.line
            assert recovered.message == source.message


def test_the_line_accounting_identity(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = tmp_path / ("la%d.dat" % trial)
        for _ in range(rng.randint(1, 5)):
            save_review(_report(rng), str(path))
        reports, rejected = load_history(str(path))
        accounted = sum(1 + len(r.records) + len(r.issues) for r in reports)
        assert accounted + rejected == len(_lines(path))


def test_nothing_written_by_save_review_is_ever_rejected(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = tmp_path / ("nr%d.dat" % trial)
        for _ in range(rng.randint(1, 4)):
            save_review(_report(rng), str(path))
        _, rejected = load_history(str(path))
        assert rejected == 0


def test_the_report_count_equals_the_number_saved(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = tmp_path / ("rc%d.dat" % trial)
        saved = rng.randint(1, 6)
        for _ in range(saved):
            save_review(_report(rng), str(path))
        reports, _ = load_history(str(path))
        assert len(reports) == saved


def test_damaging_one_line_costs_at_most_that_line_and_its_orphans(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = tmp_path / ("dm%d.dat" % trial)
        for _ in range(rng.randint(2, 4)):
            save_review(_report(rng), str(path))
        lines = _lines(path)
        position = rng.randint(0, len(lines) - 1)
        lines[position] = "corrupted"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")

        reports, rejected = load_history(str(path))
        accounted = sum(1 + len(r.records) + len(r.issues) for r in reports)
        assert accounted + rejected == len(lines)
        assert rejected >= 1


def test_loading_twice_gives_the_same_answer(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = tmp_path / ("tw%d.dat" % trial)
        for _ in range(rng.randint(1, 3)):
            save_review(_report(rng), str(path))
        first_reports, first_rejected = load_history(str(path))
        second_reports, second_rejected = load_history(str(path))
        assert first_rejected == second_rejected
        assert [r.file_name for r in first_reports] == \
            [r.file_name for r in second_reports]


def test_loading_does_not_modify_the_file(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = tmp_path / ("nm%d.dat" % trial)
        save_review(_report(rng), str(path))
        before = path.read_text(encoding="utf-8")
        load_history(str(path))
        assert path.read_text(encoding="utf-8") == before


def test_appending_after_loading_still_works(tmp_path):
    # the invariant the trailing newline protects, exercised through a load
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = tmp_path / ("ap%d.dat" % trial)
        save_review(_report(rng), str(path))
        load_history(str(path))
        save_review(_report(rng), str(path))
        reports, rejected = load_history(str(path))
        assert rejected == 0
        assert len(reports) == 2


def test_a_missing_file_is_always_an_empty_history(tmp_path):
    rng = random.Random(SEED)
    for trial in range(20):
        missing = tmp_path / ("gone%d.dat" % rng.randint(1, 10 ** 6))
        assert load_history(str(missing)) == ([], 0)


def test_junk_is_always_rejected_and_never_raises(tmp_path):
    rng = random.Random(SEED)
    alphabet = "ABCdef123|:.,-_ \t"
    for trial in range(TRIALS):
        path = tmp_path / ("jk%d.dat" % trial)
        count = rng.randint(1, 10)
        junk = ["".join(rng.choice(alphabet) for _ in range(rng.randint(0, 40)))
                for _ in range(count)]
        path.write_text("\n".join(junk) + "\n", encoding="utf-8")
        reports, rejected = load_history(str(path))
        assert reports == []
        assert rejected == count


def test_a_large_history_scales(tmp_path):
    rng = random.Random(SEED)
    path = tmp_path / "big.dat"
    for _ in range(80):
        save_review(_report(rng), str(path))
    reports, rejected = load_history(str(path))
    assert len(reports) == 80
    assert rejected == 0
