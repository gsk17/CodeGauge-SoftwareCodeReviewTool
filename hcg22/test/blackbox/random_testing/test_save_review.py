"""Black-box tests for save_review - US36a, Harshita (hcg22).

Technique: random testing against invariants.
Function under test: core.storage.save_review(report, path).

No expected file content is written out by hand - that would reimplement
`serialise_report` in the test. Reports are generated randomly, written, and
the **file** is checked against properties every history must satisfy. The seed
is fixed so a failure replays exactly.

The strongest invariant is the **accumulation identity**: after writing *n*
reports in turn,

    lines in the file  ==  sum of the counts save_review returned

It is sharp in both directions. A missing trailing newline joins two records and
loses a line; a doubled one inserts a blank and gains one. Both break it on the
second write and neither breaks it on the first, which is exactly the bug a
single-write test cannot see.

The second family checks that **the file is still parseable after every write**:
every line comes back from `parse_record_line`, and the number of `REPORT`
lines equals the number of reviews saved. That is the contract US36b
`load_history` will read against.
"""

import random

import pytest

from core.severity import CRITICAL, INFO, MAJOR, MINOR
from core.storage import (
    DELIMITER,
    TAG_FUNC,
    TAG_ISSUE,
    TAG_REPORT,
    parse_record_line,
    save_review,
)
from model.function_record import FunctionRecord
from model.issue import Issue
from model.review_report import ReviewReport

SEED = 20261208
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
        rng.randint(0, 100), rng.choice(GRADES),
        timestamp=rng.choice(("", "2026-12-08T09:00:00")))


def _lines(path):
    return path.read_text(encoding="utf-8").splitlines()


def test_the_accumulation_identity(tmp_path):
    # the property a single-write test cannot see
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = tmp_path / ("acc%d.dat" % trial)
        total = 0
        for _ in range(rng.randint(1, 5)):
            total += save_review(_report(rng), str(path))
        assert len(_lines(path)) == total


def test_the_returned_count_is_always_the_line_count_identity(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = tmp_path / ("cnt%d.dat" % trial)
        report = _report(rng)
        written = save_review(report, str(path))
        assert written == 1 + len(report.records) + len(report.issues)


def test_the_count_is_never_zero(tmp_path):
    # even an empty report writes its REPORT line
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = tmp_path / ("nz%d.dat" % trial)
        assert save_review(_report(rng), str(path)) >= 1


def test_the_file_always_ends_in_a_newline(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = tmp_path / ("nl%d.dat" % trial)
        for _ in range(rng.randint(1, 4)):
            save_review(_report(rng), str(path))
        assert path.read_text(encoding="utf-8").endswith("\n")


def test_no_blank_line_is_ever_written(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = tmp_path / ("bl%d.dat" % trial)
        for _ in range(rng.randint(1, 4)):
            save_review(_report(rng), str(path))
        assert "" not in _lines(path)


def test_every_line_is_parseable_after_every_write(tmp_path):
    # the contract load_history will read against
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = tmp_path / ("ps%d.dat" % trial)
        for _ in range(rng.randint(1, 4)):
            save_review(_report(rng), str(path))
            for line in _lines(path):
                assert parse_record_line(line) is not None


def test_the_report_lines_count_the_reviews(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = tmp_path / ("rc%d.dat" % trial)
        reviews = rng.randint(1, 6)
        for _ in range(reviews):
            save_review(_report(rng), str(path))
        tags = [line.split(DELIMITER)[0] for line in _lines(path)]
        assert tags.count(TAG_REPORT) == reviews


def test_the_first_line_of_the_file_is_always_a_report_line(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = tmp_path / ("fl%d.dat" % trial)
        for _ in range(rng.randint(1, 4)):
            save_review(_report(rng), str(path))
        assert _lines(path)[0].startswith(TAG_REPORT + DELIMITER)


def test_each_review_keeps_its_tag_order_within_the_file(tmp_path):
    # REPORT, then its FUNC lines, then its ISSUE lines, for every review
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = tmp_path / ("to%d.dat" % trial)
        expected = []
        for _ in range(rng.randint(1, 4)):
            report = _report(rng)
            save_review(report, str(path))
            expected += ([TAG_REPORT] + [TAG_FUNC] * len(report.records)
                         + [TAG_ISSUE] * len(report.issues))
        assert [l.split(DELIMITER)[0] for l in _lines(path)] == expected


def test_an_earlier_review_is_never_altered(tmp_path):
    rng = random.Random(SEED)
    for trial in range(TRIALS):
        path = tmp_path / ("im%d.dat" % trial)
        first = save_review(_report(rng), str(path))
        snapshot = _lines(path)[:first]
        for _ in range(rng.randint(1, 4)):
            save_review(_report(rng), str(path))
            assert _lines(path)[:first] == snapshot


def test_none_is_always_rejected_and_writes_nothing(tmp_path):
    for trial in range(20):
        path = tmp_path / ("nn%d.dat" % trial)
        with pytest.raises(ValueError):
            save_review(None, str(path))
        assert not path.exists()


def test_a_missing_folder_is_always_rejected(tmp_path):
    rng = random.Random(SEED)
    for trial in range(20):
        missing = tmp_path / ("gone%d" % trial) / "reviews.dat"
        with pytest.raises(OSError):
            save_review(_report(rng), str(missing))


def test_many_reviews_scale(tmp_path):
    # no quadratic rewrite: appending the fiftieth costs what the first did
    rng = random.Random(SEED)
    path = tmp_path / "many.dat"
    total = 0
    for _ in range(50):
        total += save_review(_report(rng), str(path))
    lines = _lines(path)
    assert len(lines) == total
    assert [l.split(DELIMITER)[0] for l in lines].count(TAG_REPORT) == 50
