# CO7095 Software Code Review Tool — Implementation Plan

> **Status: the Sprint 0 implementation plan, written 4 November 2026, kept as
> written.** The story point figures below are the team's **seed estimates**, made
> before planning poker. They are deliberately not the agreed values: the seeds were
> kept out of the GitHub issues so that nobody estimated against a number already
> written down, which `docs/scrum/issue-sheet.md` sets out. Planning poker then agreed
> **196 points** against these 192, and 55 for Sprint 3 against the 65 here. The agreed
> values are the ones every other document uses; see
> [docs/measurement/planning-poker.md](../../measurement/planning-poker.md). The seeds
> are kept because the 2% gap between them and the poker outcome is itself evidence
> that the session was estimating rather than ratifying.

**Goal:** Build a Python command-line tool that statically reviews Python source files and reports metrics, issues and a quality score, developed across three documented Scrum sprints so that all six rubric categories are evidenced.

**Architecture:** A crude line-based scanner reduces each function in the target file to a record of integers; every stage after the scanner (metrics, complexity, rules, severity, scoring) is a pure function over those integers, so each graded function has a clean symbolic execution tree with linear integer path conditions. String handling is confined to the thin `scanner` and `formatter` modules. Persistence is a hand-rolled pipe-delimited text file.

**Tech Stack:** Python 3 standard library only, PyCharm, pytest + `coverage`, Git/GitHub (Projects, branches, PR review).

**Spec:** [docs/design/specs/2026-11-04-code-review-tool-design.md](../specs/2026-11-04-code-review-tool-design.md)

---

## Placeholders — resolve before Task 2

Every occurrence of these tokens in this plan must be replaced with a real value before any test file is created. They become directory names, so changing them later rewrites every test path.

| Token | Meaning | Resolved by |
|---|---|---|
| `<M1_ID>` … `<M4_ID>` | the four student user IDs, e.g. `jw333` | the team, immediately |
| `<BB_SPEC_1>`, `<BB_SPEC_2>` | taught specification-based black-box technique names (e.g. `category_partition`, `boundary_value`) | Lectures 8–10 |
| `<BB_RANDOM>` | taught random-based black-box technique name | Lectures 8–10 |
| `<WB_1>`, `<WB_2>` | taught white-box coverage technique names (e.g. `statement_coverage`, `branch_coverage`) | Lectures 8–10 |
| `<WB_SYM>` | taught name for symbolic execution test cases | Lectures 8–10 |
| `<WB_CONCOLIC>` | taught name for concolic testing test cases | Lectures 8–10 |

Member-to-ID mapping (M1 = scanner, M2 = complexity, M3 = rules, M4 = scoring) must be agreed in the same sitting and recorded in the README.

## Global Constraints

- Python only. No other language anywhere in the submission.
- **Standard library only.** No third-party runtime dependencies. `pytest` and `coverage` are development tools, not imports in `core/`, `cli/` or `model/`.
- **The `ast` module is forbidden** — not taught in the module. Scanning is line-based.
- No GUI, no database, no web framework. Text menu + serialised text file (`reviews.dat`).
- No wrapping of pylint, flake8, mypy or any other linter.
- Only techniques and tools introduced in CO7095.
- The project must open in **PyCharm** on a Percy Gee lab machine and run with no errors.
- GitHub is mandatory for project management: GitHub Project board, one branch per user story, branches **never deleted after merge**, Professor and all TAs added to the repository, repository public.
- At least 3 sprints, each 1–2 weeks. ≥9 user stories per member, ≥3 per member per sprint. Story points via planning poker, Fibonacci 1/3/5/8/13/21, max 3 rounds, evidence captured.
- Test packages: `<student_id>/test/blackbox/<technique>/` and `<student_id>/test/whitebox/<technique>/`. Symbolic and concolic test cases follow the same convention.
- Every function written by a member must have black-box tests, white-box tests, and a symbolic + concolic analysis. Average coverage target ≥85%; ≥85% of test cases passing.
- Report ≤5000 words, fixed structure from the brief, academic integrity cover sheet signed by all four. Submission zip <50MB. Turnitin similarity target <10%.
- **Testing, symbolic/concolic research and code quality are individually marked** (40 of 100 marks). Each member writes their own functions, their own tests and their own symbolic execution write-up.

## Review Focus

Five input classes the spec implies but does not specify. Each has a test pinned to the task that owns the code.

1. **Non-existent or unreadable file path** at menu item 1 — the menu must print `Cannot read file: <path>` and return to the menu, not raise. (Task 9)
2. **Empty source file (0 lines)** — `comment_ratio_percent(0, 0)` must return `0`, not divide by zero; the report shows 0 functions and score 100. (Task 5 US04, Task 9)
3. **Source file containing no function definitions** — a valid `ReviewReport` with an empty record list, score 100, grade `A`. (Task 5 US09, Task 9)
4. **Corrupt or truncated line in `reviews.dat`** — `parse_record_line` must raise `ValueError`, and `load_history` must skip that line and continue loading the rest. (Task 8 US34, US36)
5. **Negative, zero or non-numeric threshold entered at menu item 4** — rejected with a message, previous value kept. (Task 9)

---

## Sprint calendar

Anchored on the 4 January 2027, 17:00 UK deadline. All dates 2026 unless stated.

| Phase | Start | End | Working days | Planned points |
|---|---|---|---|---|
| Sprint 0 (setup: repo, board, poker, skeleton, data model) | Thu 5 Nov | Sun 8 Nov | 4 | — |
| **Sprint 1** | Mon 9 Nov | Sun 22 Nov | 10 | 64 |
| **Sprint 2** | Mon 23 Nov | Sun 6 Dec | 10 | 63 |
| **Sprint 3** | Mon 7 Dec | Sun 20 Dec | 10 | 65 |
| Hardening: coverage gate, symbolic/concolic write-ups, measurement artifacts, CMMI pack | Mon 21 Dec | Sun 27 Dec | 5 | — |
| Report, video, packaging, lab verification | Mon 28 Dec | Sun 3 Jan 2027 | 5 | — |
| **Submit** | — | Mon 4 Jan 2027, 17:00 | — | — |

Total 192 story points, target velocity ~64 per sprint. Sprint ceremonies: planning on day 1, daily stand-up note in the GitHub Project, review + retrospective on the final day, burndown updated **daily** (reconstructing it at the end is visible in the commit history and loses marks).

---

## User story backlog

36 stories, 9 per member, 48 points per member. Points below are the pre-seeded estimates to bring **into** the planning poker session — the session must actually be played, the rounds recorded, and these numbers replaced by the agreed values (photo or screenshot per story is the required evidence). Keep the per-member totals within ±5 points of each other after poker.

Branch name convention: `feature/<student_id>-us<NN>-<slug>`. Issue title convention: `US<NN> As a reviewer I want <behaviour> so that <value>`.

### M1 — `<M1_ID>` — scanning, line metrics, 48 pts

| ID | Story / function | Sprint | Pts |
|---|---|---|---|
| US01 | `classify_line` — classify a source line as blank, comment or code | 1 | 3 |
| US02 | `count_leading_spaces` — measure a line's indentation | 1 | 3 |
| US07 | `is_function_header` — recognise a function definition line | 1 | 8 |
| US03 | `depth_from_indent` — convert indentation to a nesting depth | 2 | 5 |
| US08 | `count_parameters` — count parameters in a definition line | 2 | 8 |
| US04 | `comment_ratio_percent` — comment density as a percentage | 2 | 3 |
| US05 | `comment_ratio_band` — band the comment density | 3 | 5 |
| US06 | `line_length_grade` — grade a line's length against a limit | 3 | 5 |
| US09 | `scan_file` — reduce a source file to FunctionRecords + file totals | 3 | 8 |

### M2 — `<M2_ID>` — complexity metrics, 48 pts

| ID | Story / function | Sprint | Pts |
|---|---|---|---|
| US10 | `decision_points` — total decision points from per-keyword counts | 1 | 5 |
| US11 | `cyclomatic_complexity` — CC from decision points and boolean operators | 1 | 8 |
| US12 | `max_nesting_depth` — deepest nesting in a function | 1 | 5 |
| US13 | `nesting_penalty` — penalty points for excess nesting | 2 | 3 |
| US14 | `parameter_count_rating` — rate a parameter count | 2 | 3 |
| US17 | `duplicate_block_score` — duplication as a 0–100 score | 2 | 8 |
| US15 | `function_length_rating` — rate a function's length | 3 | 5 |
| US18 | `complexity_rating` — combined OK/MEDIUM/HIGH/SEVERE rating | 3 | 8 |
| US16 | `maintainability_index` — 0–100 index from CC, LOC, comment ratio | 3 | 3 |

### M3 — `<M3_ID>` — rule engine and severity, 48 pts

| ID | Story / function | Sprint | Pts |
|---|---|---|---|
| US26 | `classify_severity` — severity from actual value vs limit | 1 | 8 |
| US19 | `rule_complexity` — raise an issue for excess cyclomatic complexity | 1 | 5 |
| US20 | `rule_nesting` — raise an issue for excess nesting depth | 1 | 5 |
| US21 | `rule_length` — raise an issue for an over-long function | 2 | 5 |
| US22 | `rule_params` — raise an issue for too many parameters | 2 | 5 |
| US23 | `rule_comment_ratio` — raise an issue for insufficient comments | 2 | 5 |
| US24 | `rule_line_length` — raise an issue for an over-long line | 3 | 5 |
| US25 | `rule_duplication` — raise an issue for duplicated blocks | 3 | 5 |
| US27 | `combine_severities` — reduce a severity list to the worst | 3 | 5 |

### M4 — `<M4_ID>` — scoring, history, persistence, 48 pts

| ID | Story / function | Sprint | Pts |
|---|---|---|---|
| US28 | `weighted_penalty` — penalty points for one severity | 1 | 3 |
| US29 | `score_from_issues` — 0–100 score from issue counts | 1 | 8 |
| US30 | `grade_band` — letter grade from a score | 1 | 3 |
| US33 | `serialise_report` — report to pipe-delimited text lines | 2 | 5 |
| US34 | `parse_record_line` — parse one stored line back to a tuple | 2 | 8 |
| US31 | `compare_scores` — classify the change between two reviews | 2 | 5 |
| US36 | `save_review` / `load_history` — append to and read `reviews.dat` | 3 | 8 |
| US32 | `trend_direction` — trend across a score history | 3 | 5 |
| US35 | `history_statistics` — min, max and mean of a score history | 3 | 3 |

---

## File structure

```
main.py                            entry point; calls cli.menu.run()
cli/
  menu.py                          text menu loop, input handling, threshold editing
  formatter.py                     ReviewReport -> printed text
core/
  scanner.py                       M1: classify_line, count_leading_spaces,
                                   is_function_header, count_parameters, scan_file
  line_metrics.py                  M1: depth_from_indent, comment_ratio_percent,
                                   comment_ratio_band, line_length_grade
  complexity.py                    M2: all nine complexity functions
  rules.py                         M3: the seven rule_* functions
  severity.py                      M3: severity constants, classify_severity,
                                   combine_severities
  scoring.py                       M4: weighted_penalty, score_from_issues, grade_band
  history.py                       M4: compare_scores, trend_direction,
                                   history_statistics
  storage.py                       M4: serialise_report, parse_record_line,
                                   save_review, load_history
model/
  function_record.py               FunctionRecord
  issue.py                         Issue
  review_report.py                 ReviewReport
  thresholds.py                    Thresholds (defaults + validation)
samples/
  bank_account.py                  deliberately flawed sample (deep nesting, high CC)
  clean_module.py                  well-written sample (zero issues, score 100)
  empty_module.py                  zero-byte sample
  no_functions.py                  module-level code only
<M1_ID>/test/blackbox/<BB_SPEC_1>/ ...  per-member test packages (see Task 10)
<M1_ID>/test/whitebox/<WB_1>/      ...
docs/
  measurement/                     PERT, COCOMO, EVM, burndown, velocity artifacts
  cmmi/                            CMMI Level 2 evidence pack
  symbolic/                        per-member symbolic + concolic write-ups
README.md
.gitignore                         reviews.dat, __pycache__, .coverage, .idea/ partials
```

Every directory that holds Python files gets an `__init__.py`, including every technique leaf directory under `test/`, or the packages will not import on the lab machine.

---

## Fixed values

These are decisions the spec left to the builder. They are now fixed; tests assert them.

**Default thresholds** (`model/thresholds.py`): `complexity_limit=10`, `nesting_limit=3`, `line_length_limit=100`, `param_limit=4`, `function_loc_limit=50`, `comment_ratio_min=10`, `duplicate_limit=6`.

**Severity constants** (`core/severity.py`): `CRITICAL = "CRITICAL"`, `MAJOR = "MAJOR"`, `MINOR = "MINOR"`, `INFO = "INFO"`. Rank order worst-first: CRITICAL, MAJOR, MINOR, INFO.

**Penalty weights** (`core/scoring.py`): CRITICAL 15, MAJOR 8, MINOR 3, INFO 1.

**Grade bands** (`core/scoring.py`): `score >= 85` → `A`, `>= 70` → `B`, `>= 60` → `C`, `>= 50` → `D`, else `F`.

**`reviews.dat` format** — one review per group of lines, pipe-delimited, `REVIEW` header then `FUNC` then `ISSUE` lines:

```
REVIEW|<timestamp>|<file_name>|<code_lines>|<comment_lines>|<blank_lines>|<score>|<grade>
FUNC|<name>|<start_line>|<loc>|<param_count>|<max_depth>|<cc>|<rating>
ISSUE|<code>|<severity>|<line>|<message>
```

Fields never contain `|`; `serialise_report` replaces any `|` in a message with `/`.

---

## The TDD cycle

Every user story task below is implemented with the same five steps. The per-story entries give the signature, the behaviour, and the test assertions; the cycle is not repeated for each.

1. Create the branch: `git checkout -b feature/<id>-us<NN>-<slug>` from `main`.
2. Write the failing black-box tests in the member's `<id>/test/blackbox/<technique>/test_<function>.py` package(s) from the assertions listed.
3. Run `pytest <id>/test/blackbox -v` — expect FAIL with `ImportError` or `AttributeError`.
4. Implement the function at the given signature in the given file. Docstring stating what it does, inline comment on each branch (the rubric's "self-explanatory" criterion). Explicit multi-way branching, not dictionary dispatch.
5. Run `pytest <id>/test -v` — expect PASS — then `git add` + `git commit -m "feat(US<NN>): <summary>"`, push, open a PR, have another member review it, merge, and **do not delete the branch**.

White-box tests (Task 10) and the symbolic/concolic write-up (Task 11) are added for every function after its implementation lands.

---

## Task 1: Repository, PyCharm project and skeleton

**Files:**
- Create: `main.py`, `.gitignore`, `README.md`, `__init__.py` in `cli/`, `core/`, `model/`
- Create: `pytest.ini`, `.coveragerc`

**Interfaces:**
- Produces: an importable package tree; `main.py` exposing `main() -> None`.

- [ ] **Step 1: Create the public GitHub repository** and add the Professor's and every TA's GitHub ID as collaborators. Record the IDs added in `README.md`.

- [ ] **Step 2: Create the directory tree** from the File structure section, with an `__init__.py` in every Python directory. `main.py` contains `def main() -> None:` printing the menu header only, plus the `if __name__ == "__main__":` guard.

- [ ] **Step 3: Add `pytest.ini`** with `testpaths` listing the four member test roots, and `.coveragerc` with `source = core,cli,model` and `omit = */test/*`.

- [ ] **Step 4: Verify the project opens in PyCharm** on a lab machine (or a machine with the same Python version) and that `python main.py` prints the header and exits cleanly.

Run: `python main.py && pytest --version && coverage --version`
Expected: header printed, both tools report versions.

- [ ] **Step 5: Commit**

```bash
git add .
git commit -m "chore: project skeleton, pytest and coverage configuration"
```

## Task 2: GitHub Project board, 36 issues and 36 branches

**Files:** none (process task; evidence lives on GitHub)

- [ ] **Step 1: Resolve every placeholder** from the Placeholders section and replace the tokens throughout this plan and the README. Student IDs cannot change after Task 10 begins.

- [ ] **Step 2: Create the GitHub Project board** with columns Backlog, Sprint Backlog, In Progress, In Review, Done, and three iteration fields matching the sprint calendar dates.

- [ ] **Step 3: Create 36 issues** from the backlog tables — one per story, each with assignee, sprint iteration, start and end date, and story point field set.

- [ ] **Step 4: Create and push a branch per issue** using `feature/<id>-us<NN>-<slug>`, and link each branch to its issue through the GitHub issue's development sidebar.

- [ ] **Step 5: Screenshot the populated board** for each sprint and save to `docs/measurement/board-sprint<N>.png`. Commit.

## Task 3: Planning poker session

**Files:**
- Create: `docs/measurement/planning-poker.md`

- [ ] **Step 1: Play planning poker** on all 36 stories with all four members, Fibonacci 1/3/5/8/13/21, maximum 3 rounds per story. Photograph or screenshot each round.

- [ ] **Step 2: Record the outcome** in `docs/measurement/planning-poker.md`: one row per story with each member's card per round and the agreed value, plus per-member totals.

- [ ] **Step 3: Verify the per-member totals are within ±5 points** of each other; if not, move stories between members and re-estimate the moved ones.

- [ ] **Step 4: Update the GitHub issue point fields** to the agreed values. Commit the evidence file.

## Task 4: Data model

**Files:**
- Create: `model/function_record.py`, `model/issue.py`, `model/review_report.py`, `model/thresholds.py`
- Test: `<M1_ID>/test/blackbox/<BB_SPEC_1>/test_model.py`

**Interfaces:**
- Produces, consumed by every later task:
  - `FunctionRecord(name: str, start_line: int, loc: int, param_count: int, max_depth: int, decision_points: int, bool_operators: int, comment_lines: int, blank_lines: int, longest_line: int, duplicate_lines: int)` — plain attribute holder, no logic.
  - `Issue(code: str, severity: str, line: int, message: str)` — plain holder.
  - `ReviewReport(file_name: str, code_lines: int, comment_lines: int, blank_lines: int, records: list, issues: list, score: int, grade: str)` — plain holder.
  - `Thresholds(...)` with the seven defaults from Fixed values, and `Thresholds.validate(name: str, value: int) -> bool` returning `True` only for a known name and `value >= 1`.

- [ ] **Step 1: Write the failing tests**

```python
def test_thresholds_defaults():
    t = Thresholds()
    assert (t.complexity_limit, t.nesting_limit, t.line_length_limit) == (10, 3, 100)
    assert (t.param_limit, t.function_loc_limit) == (4, 50)
    assert (t.comment_ratio_min, t.duplicate_limit) == (10, 6)

def test_validate_rejects_zero_negative_and_unknown():
    assert Thresholds.validate("complexity_limit", 1) is True
    assert Thresholds.validate("complexity_limit", 0) is False
    assert Thresholds.validate("complexity_limit", -3) is False
    assert Thresholds.validate("not_a_threshold", 5) is False

def test_records_hold_their_fields():
    r = FunctionRecord("withdraw", 38, 24, 4, 5, 10, 1, 3, 2, 118, 0)
    assert (r.name, r.start_line, r.max_depth, r.longest_line) == ("withdraw", 38, 5, 118)
```

- [ ] **Step 2: Run to verify it fails** — `pytest <M1_ID>/test/blackbox/<BB_SPEC_1>/test_model.py -v`, expect `ImportError`.

- [ ] **Step 3: Implement the four model classes** at the signatures above.

- [ ] **Step 4: Run to verify it passes** — same command, expect PASS.

- [ ] **Step 5: Commit** — `git commit -m "feat: data model for records, issues, reports and thresholds"`

## Task 5: M1 — scanning and line metrics (US01–US09)

**Files:**
- Create: `core/scanner.py`, `core/line_metrics.py`
- Test: `<M1_ID>/test/blackbox/<BB_SPEC_1>/`, `<BB_SPEC_2>/`, `<BB_RANDOM>/`

**Interfaces:**
- Consumes: `FunctionRecord`, `Thresholds` (Task 4).
- Produces: `scan_file(path: str) -> tuple[list, int, int, int]` returning `(records, code_lines, comment_lines, blank_lines)`; `comment_ratio_percent(comment_lines: int, code_lines: int) -> int` used by M2's `maintainability_index` and M3's `rule_comment_ratio`.

- [ ] **US01 — `classify_line(line: str) -> str` in `core/scanner.py`.** Returns `"blank"` when the line is empty or only whitespace, `"comment"` when the first non-whitespace character is `#`, otherwise `"code"`.

```python
assert classify_line("") == "blank"
assert classify_line("   \t ") == "blank"
assert classify_line("# a comment") == "comment"
assert classify_line("    # indented comment") == "comment"
assert classify_line("x = 1  # trailing comment") == "code"
assert classify_line("    return x") == "code"
```

- [ ] **US02 — `count_leading_spaces(line: str, tab_width: int) -> int` in `core/scanner.py`.** Counts leading whitespace, each tab counting as `tab_width`. Raises `ValueError` if `tab_width < 1`.

```python
assert count_leading_spaces("x = 1", 4) == 0
assert count_leading_spaces("    x = 1", 4) == 4
assert count_leading_spaces("\tx = 1", 4) == 4
assert count_leading_spaces("  \tx = 1", 4) == 6
assert count_leading_spaces("", 4) == 0
with pytest.raises(ValueError):
    count_leading_spaces("x", 0)
```

- [ ] **US07 — `is_function_header(line: str) -> bool` in `core/scanner.py`.** `True` only when the stripped line starts with `def ` or `async def ` and contains `(`. A line starting with `#` is never a header, and neither is `default = 1`. Known limitation to document: a `def` inside a string literal is misread.

```python
assert is_function_header("def withdraw(self, amount):") is True
assert is_function_header("    async def fetch(url):") is True
assert is_function_header("# def commented_out():") is False
assert is_function_header("default = 1") is False
assert is_function_header("def no_parens:") is False
assert is_function_header("") is False
```

- [ ] **US03 — `depth_from_indent(leading_spaces: int, indent_unit: int) -> int` in `core/line_metrics.py`.** Integer division of `leading_spaces` by `indent_unit`. Raises `ValueError` when `indent_unit < 1` or `leading_spaces < 0`.

```python
assert depth_from_indent(0, 4) == 0
assert depth_from_indent(4, 4) == 1
assert depth_from_indent(7, 4) == 1   # partial indent rounds down
assert depth_from_indent(20, 4) == 5
with pytest.raises(ValueError):
    depth_from_indent(4, 0)
with pytest.raises(ValueError):
    depth_from_indent(-1, 4)
```

- [ ] **US08 — `count_parameters(header_line: str) -> int` in `core/scanner.py`.** Counts comma-separated parameters between the first `(` and the last `)`, ignoring `self` and `cls`, counting `*args` and `**kwargs` as one each, and returning 0 for an empty list. Raises `ValueError` when there is no `(`.

```python
assert count_parameters("def f():") == 0
assert count_parameters("def f(a):") == 1
assert count_parameters("def f(self, a, b):") == 2
assert count_parameters("def f(cls, a):") == 1
assert count_parameters("def f(a, b=2, *args, **kwargs):") == 4
assert count_parameters("def f(a, b):  # comment with, commas") == 2
with pytest.raises(ValueError):
    count_parameters("def f:")
```

- [ ] **US04 — `comment_ratio_percent(comment_lines: int, code_lines: int) -> int` in `core/line_metrics.py`.** Returns `comment_lines * 100 // (comment_lines + code_lines)`, and **0 when both are 0** (Review Focus 2). Raises `ValueError` on a negative argument.

```python
assert comment_ratio_percent(0, 0) == 0        # empty file, no ZeroDivisionError
assert comment_ratio_percent(0, 10) == 0
assert comment_ratio_percent(28, 142) == 16
assert comment_ratio_percent(5, 5) == 50
assert comment_ratio_percent(10, 0) == 100
with pytest.raises(ValueError):
    comment_ratio_percent(-1, 10)
```

- [ ] **US05 — `comment_ratio_band(ratio_percent: int, minimum_percent: int) -> str` in `core/line_metrics.py`.** `"ABSENT"` when ratio is 0; `"LOW"` when below `minimum_percent`; `"RICH"` when at least `3 * minimum_percent`; otherwise `"OK"`. Raises `ValueError` when `ratio_percent` is outside 0–100 or `minimum_percent < 1`.

```python
assert comment_ratio_band(0, 10) == "ABSENT"
assert comment_ratio_band(9, 10) == "LOW"
assert comment_ratio_band(10, 10) == "OK"
assert comment_ratio_band(29, 10) == "OK"
assert comment_ratio_band(30, 10) == "RICH"
with pytest.raises(ValueError):
    comment_ratio_band(101, 10)
```

- [ ] **US06 — `line_length_grade(length: int, limit: int) -> str` in `core/line_metrics.py`.** `"OK"` at or below `limit`; `"LONG"` up to `limit + limit // 2`; `"VERY_LONG"` below `2 * limit`; `"EXTREME"` at or above `2 * limit`. Raises `ValueError` when `length < 0` or `limit < 1`.

```python
assert line_length_grade(80, 100) == "OK"
assert line_length_grade(100, 100) == "OK"
assert line_length_grade(101, 100) == "LONG"
assert line_length_grade(150, 100) == "LONG"
assert line_length_grade(151, 100) == "VERY_LONG"
assert line_length_grade(200, 100) == "EXTREME"
```

- [ ] **US09 — `scan_file(path: str) -> tuple` in `core/scanner.py`.** Reads the file, classifies every line, and builds one `FunctionRecord` per function header, attributing each subsequent line to the open function until a line at or below the header's indentation appears. Per-function it accumulates `loc`, `max_depth`, `decision_points` (count of lines whose first keyword is `if`, `elif`, `for`, `while`, `except`), `bool_operators` (occurrences of ` and ` and ` or `), `comment_lines`, `blank_lines`, `longest_line`, and `duplicate_lines` (count of stripped code lines that appear more than once in the function). Raises `OSError` from the underlying open for an unreadable path — the menu catches it, this function does not (Review Focus 1). Returns `([], 0, 0, 0)` for an empty file and `([], code, comment, blank)` for a file with no functions (Review Focus 3).

```python
def test_scan_empty_file(tmp_path):
    p = tmp_path / "empty.py"; p.write_text("")
    assert scan_file(str(p)) == ([], 0, 0, 0)

def test_scan_file_with_no_functions(tmp_path):
    p = tmp_path / "nofunc.py"; p.write_text("# header\n\nX = 1\nY = 2\n")
    records, code, comment, blank = scan_file(str(p))
    assert records == [] and (code, comment, blank) == (2, 1, 1)

def test_scan_two_functions_separates_their_records(tmp_path):
    # one branchy function and one flat function
    records, code, comment, blank = scan_file(str(write_sample(tmp_path)))
    assert [r.name for r in records] == ["withdraw", "deposit"]
    assert records[0].decision_points >= 3 and records[0].max_depth >= 2
    assert records[1].decision_points == 0

def test_scan_missing_file_raises():
    with pytest.raises(OSError):
        scan_file("does_not_exist.py")
```

## Task 6: M2 — complexity metrics (US10–US18)

**Files:**
- Create: `core/complexity.py`
- Test: `<M2_ID>/test/blackbox/<BB_SPEC_1>/`, `<BB_SPEC_2>/`, `<BB_RANDOM>/`

**Interfaces:**
- Consumes: integer fields of `FunctionRecord` (Task 4).
- Produces: `cyclomatic_complexity(...) -> int` and `complexity_rating(...) -> str`, consumed by M3's rules and the formatter's table.

- [ ] **US10 — `decision_points(if_count: int, elif_count: int, for_count: int, while_count: int, except_count: int, comprehension_count: int) -> int` in `core/complexity.py`.** Sum of all six. Raises `ValueError` if any argument is negative.

```python
assert decision_points(0, 0, 0, 0, 0, 0) == 0
assert decision_points(3, 2, 1, 1, 1, 2) == 10
with pytest.raises(ValueError):
    decision_points(-1, 0, 0, 0, 0, 0)
```

- [ ] **US11 — `cyclomatic_complexity(decision_points: int, bool_operators: int) -> int`.** Returns `decision_points + bool_operators + 1` (the `E - N + 2P` result for a single-entry function). Raises `ValueError` on a negative argument.

```python
assert cyclomatic_complexity(0, 0) == 1
assert cyclomatic_complexity(10, 0) == 11
assert cyclomatic_complexity(7, 3) == 11
with pytest.raises(ValueError):
    cyclomatic_complexity(-1, 0)
```

- [ ] **US12 — `max_nesting_depth(depths: list) -> int`.** Largest value in the list, 0 for an empty list. Raises `ValueError` if any element is negative.

```python
assert max_nesting_depth([]) == 0
assert max_nesting_depth([1, 5, 3, 2]) == 5
assert max_nesting_depth([0]) == 0
with pytest.raises(ValueError):
    max_nesting_depth([1, -2])
```

- [ ] **US13 — `nesting_penalty(depth: int, limit: int) -> int`.** 0 at or below the limit; otherwise `3 * (depth - limit)`, capped at 30. Raises `ValueError` when `depth < 0` or `limit < 1`.

```python
assert nesting_penalty(3, 3) == 0
assert nesting_penalty(4, 3) == 3
assert nesting_penalty(5, 3) == 6
assert nesting_penalty(20, 3) == 30   # cap
```

- [ ] **US14 — `parameter_count_rating(param_count: int, limit: int) -> str`.** `"OK"` at or below the limit, `"MANY"` up to `2 * limit`, `"EXCESSIVE"` above. Raises `ValueError` on `param_count < 0` or `limit < 1`.

```python
assert parameter_count_rating(0, 4) == "OK"
assert parameter_count_rating(4, 4) == "OK"
assert parameter_count_rating(5, 4) == "MANY"
assert parameter_count_rating(8, 4) == "MANY"
assert parameter_count_rating(9, 4) == "EXCESSIVE"
```

- [ ] **US17 — `duplicate_block_score(duplicate_lines: int, total_lines: int) -> int`.** 0 when `total_lines` is 0 or `duplicate_lines` is 0; otherwise `duplicate_lines * 100 // total_lines`, clamped to 100. Raises `ValueError` on a negative argument or `duplicate_lines > total_lines`.

```python
assert duplicate_block_score(0, 0) == 0
assert duplicate_block_score(0, 50) == 0
assert duplicate_block_score(9, 50) == 18
assert duplicate_block_score(50, 50) == 100
with pytest.raises(ValueError):
    duplicate_block_score(51, 50)
```

- [ ] **US15 — `function_length_rating(loc: int, limit: int) -> str`.** `"SHORT"` below `limit // 4`; `"OK"` at or below the limit; `"LONG"` below `2 * limit`; `"VERY_LONG"` at or above `2 * limit`. Raises `ValueError` on `loc < 0` or `limit < 4`.

```python
assert function_length_rating(5, 50) == "SHORT"
assert function_length_rating(12, 50) == "OK"
assert function_length_rating(50, 50) == "OK"
assert function_length_rating(51, 50) == "LONG"
assert function_length_rating(100, 50) == "VERY_LONG"
```

- [ ] **US18 — `complexity_rating(cc: int, depth: int, params: int) -> str`.** Four-way rating from three conditions, explicit branching: `"SEVERE"` when `cc >= 20` or `depth >= 6`; `"HIGH"` when `cc >= 11` or `depth >= 4` or `params >= 9`; `"MEDIUM"` when `cc >= 6` or `depth == 3` or `params >= 5`; otherwise `"OK"`. Raises `ValueError` on a negative argument.

```python
assert complexity_rating(1, 0, 0) == "OK"
assert complexity_rating(3, 2, 2) == "OK"
assert complexity_rating(8, 3, 3) == "MEDIUM"
assert complexity_rating(11, 5, 4) == "HIGH"
assert complexity_rating(2, 4, 2) == "HIGH"      # depth alone
assert complexity_rating(20, 1, 1) == "SEVERE"
assert complexity_rating(1, 6, 1) == "SEVERE"    # depth alone
```

- [ ] **US16 — `maintainability_index(cc: int, loc: int, comment_ratio_percent: int) -> int`.** Starts at 100, subtracts `2 * cc`, subtracts `loc // 5`, adds `comment_ratio_percent // 2`, clamped to 0–100. Raises `ValueError` on a negative argument or a ratio above 100.

```python
assert maintainability_index(5, 50, 20) == 90        # 100 - 10 - 10 + 10
assert maintainability_index(1, 0, 0) == 98
assert maintainability_index(1, 5, 20) == 100        # 107 clamped high
assert maintainability_index(30, 200, 0) == 0       # clamped low
assert maintainability_index(0, 0, 100) == 100      # clamped high
with pytest.raises(ValueError):
    maintainability_index(1, 1, 101)
```

## Task 7: M3 — rule engine and severity (US19–US27)

**Files:**
- Create: `core/rules.py`, `core/severity.py`
- Test: `<M3_ID>/test/blackbox/<BB_SPEC_1>/`, `<BB_SPEC_2>/`, `<BB_RANDOM>/`

**Interfaces:**
- Consumes: `Issue` (Task 4), `Thresholds` (Task 4).
- Produces: the seven `rule_*` functions, each `-> Issue | None`; `classify_severity(actual: int, limit: int) -> str`; `combine_severities(severities: list) -> str`. The scoring task counts the returned issues by severity.

- [ ] **US26 — `classify_severity(actual: int, limit: int) -> str` in `core/severity.py`** (implement first; every rule depends on it). `"INFO"` when `actual <= limit`; `"MINOR"` when `actual <= limit + limit // 2`; `"MAJOR"` when `actual < 2 * limit`; `"CRITICAL"` when `actual >= 2 * limit`. Raises `ValueError` on `actual < 0` or `limit < 1`.

```python
assert classify_severity(10, 10) == "INFO"
assert classify_severity(11, 10) == "MINOR"
assert classify_severity(15, 10) == "MINOR"
assert classify_severity(16, 10) == "MAJOR"
assert classify_severity(19, 10) == "MAJOR"
assert classify_severity(20, 10) == "CRITICAL"
with pytest.raises(ValueError):
    classify_severity(5, 0)
```

- [ ] **US19 — `rule_complexity(cc: int, limit: int, line: int) -> Issue | None` in `core/rules.py`.** `None` when `cc <= limit`. Otherwise an `Issue` with `code="CC001"`, severity from `classify_severity(cc, limit)`, the given line, and message `f"cyclomatic complexity {cc} exceeds limit {limit}"`.

```python
assert rule_complexity(10, 10, 38) is None
issue = rule_complexity(11, 10, 38)
assert (issue.code, issue.severity, issue.line) == ("CC001", "MINOR", 38)
assert issue.message == "cyclomatic complexity 11 exceeds limit 10"
assert rule_complexity(20, 10, 38).severity == "CRITICAL"
```

- [ ] **US20 — `rule_nesting(depth: int, limit: int, line: int) -> Issue | None`.** Code `NEST001`, message `f"nesting depth {depth} exceeds limit {limit}"`, same None-below-limit and `classify_severity` pattern.

```python
assert rule_nesting(3, 3, 44) is None
assert rule_nesting(6, 3, 44).severity == "CRITICAL"
assert rule_nesting(4, 3, 44).message == "nesting depth 4 exceeds limit 3"
```

- [ ] **US21 — `rule_length(loc: int, limit: int, line: int) -> Issue | None`.** Code `LEN001`, message `f"function is {loc} lines, exceeds limit {limit}"`.

```python
assert rule_length(50, 50, 12) is None
assert rule_length(76, 50, 12).severity == "MAJOR"
assert rule_length(100, 50, 12).severity == "CRITICAL"
```

- [ ] **US22 — `rule_params(param_count: int, limit: int, line: int) -> Issue | None`.** Code `PAR001`, message `f"{param_count} parameters exceeds limit {limit}"`.

```python
assert rule_params(4, 4, 38) is None
assert rule_params(5, 4, 38).severity == "MINOR"
assert rule_params(8, 4, 38).severity == "CRITICAL"
```

- [ ] **US23 — `rule_comment_ratio(ratio_percent: int, minimum: int, line: int) -> Issue | None`.** Inverted direction: `None` when `ratio_percent >= minimum`; otherwise `"CRITICAL"` when the ratio is 0, `"MAJOR"` when below `minimum // 2`, else `"MINOR"`. Code `CMT001`, message `f"comment ratio {ratio_percent}% below minimum {minimum}%"`.

```python
assert rule_comment_ratio(10, 10, 1) is None
assert rule_comment_ratio(0, 10, 1).severity == "CRITICAL"
assert rule_comment_ratio(4, 10, 1).severity == "MAJOR"
assert rule_comment_ratio(7, 10, 1).severity == "MINOR"
```

- [ ] **US24 — `rule_line_length(longest: int, limit: int, line: int) -> Issue | None`.** Code `LINE001`, message `f"line length {longest} exceeds limit {limit}"`.

```python
assert rule_line_length(100, 100, 88) is None
assert rule_line_length(118, 100, 88).severity == "MINOR"
assert rule_line_length(220, 100, 88).severity == "CRITICAL"
```

- [ ] **US25 — `rule_duplication(duplicate_lines: int, limit: int, line: int) -> Issue | None`.** Code `DUP001`, message `f"duplicated block of {duplicate_lines} lines"`.

```python
assert rule_duplication(6, 6, 61) is None
assert rule_duplication(9, 6, 61).severity == "MINOR"
assert rule_duplication(12, 6, 61).severity == "CRITICAL"
```

- [ ] **US27 — `combine_severities(severities: list) -> str`.** Returns the worst severity present by the rank order CRITICAL > MAJOR > MINOR > INFO, and `"INFO"` for an empty list. Raises `ValueError` on an unknown severity string.

```python
assert combine_severities([]) == "INFO"
assert combine_severities(["MINOR", "MAJOR", "INFO"]) == "MAJOR"
assert combine_severities(["MINOR", "CRITICAL", "MAJOR"]) == "CRITICAL"
assert combine_severities(["INFO", "INFO"]) == "INFO"
with pytest.raises(ValueError):
    combine_severities(["WARNING"])
```

## Task 8: M4 — scoring, history and persistence (US28–US36)

**Files:**
- Create: `core/scoring.py`, `core/history.py`, `core/storage.py`
- Test: `<M4_ID>/test/blackbox/<BB_SPEC_1>/`, `<BB_SPEC_2>/`, `<BB_RANDOM>/`

**Interfaces:**
- Consumes: `Issue`, `ReviewReport` (Task 4); severity constants (Task 7).
- Produces: `score_from_issues(...) -> int`, `grade_band(score: int) -> str`, `save_review(path: str, report) -> int`, `load_history(path: str) -> list`, consumed by the formatter and the menu.

- [ ] **US28 — `weighted_penalty(severity: str, critical_w: int, major_w: int, minor_w: int, info_w: int) -> int` in `core/scoring.py`.** Returns the weight matching the severity. Raises `ValueError` on an unknown severity or a negative weight.

```python
assert weighted_penalty("CRITICAL", 15, 8, 3, 1) == 15
assert weighted_penalty("MAJOR", 15, 8, 3, 1) == 8
assert weighted_penalty("MINOR", 15, 8, 3, 1) == 3
assert weighted_penalty("INFO", 15, 8, 3, 1) == 1
with pytest.raises(ValueError):
    weighted_penalty("WARNING", 15, 8, 3, 1)
```

- [ ] **US29 — `score_from_issues(critical: int, major: int, minor: int, info: int) -> int`.** 100 when all counts are 0. Otherwise `100 - (15*critical + 8*major + 3*minor + 1*info)`, floored at 0, and **capped at 40 when `critical >= 3`**. Raises `ValueError` on a negative count.

```python
assert score_from_issues(0, 0, 0, 0) == 100
assert score_from_issues(0, 0, 1, 0) == 97
assert score_from_issues(1, 2, 3, 5) == 100 - (15 + 16 + 9 + 5)   # == 55
assert score_from_issues(3, 0, 0, 0) == 40      # cap applies, not 55
assert score_from_issues(10, 0, 0, 0) == 0      # floor
with pytest.raises(ValueError):
    score_from_issues(-1, 0, 0, 0)
```

- [ ] **US30 — `grade_band(score: int) -> str`.** A/B/C/D/F at 85/70/60/50. Raises `ValueError` outside 0–100.

```python
assert grade_band(100) == "A" and grade_band(85) == "A"
assert grade_band(84) == "B" and grade_band(70) == "B"
assert grade_band(69) == "C" and grade_band(60) == "C"
assert grade_band(59) == "D" and grade_band(50) == "D"
assert grade_band(49) == "F" and grade_band(0) == "F"
with pytest.raises(ValueError):
    grade_band(101)
```

- [ ] **US33 — `serialise_report(report) -> list` in `core/storage.py`.** Returns the `REVIEW` / `FUNC` / `ISSUE` lines from the Fixed values format, in that order, with no trailing newlines, replacing any `|` in a message with `/`.

```python
lines = serialise_report(report_with_one_function_and_one_issue)
assert lines[0].startswith("REVIEW|")
assert lines[0].split("|")[2] == "bank_account.py"
assert lines[1].split("|")[:2] == ["FUNC", "withdraw"]
assert lines[2].split("|")[:3] == ["ISSUE", "CC001", "MAJOR"]
assert not lines[0].endswith("\n")

def test_serialise_report_sanitises_pipes_in_a_message():
    report = report_with_issue_message("bad | message")
    assert serialise_report(report)[2].split("|")[4] == "bad / message"
```

- [ ] **US34 — `parse_record_line(line: str) -> tuple`.** Returns `(kind, fields)` where `kind` is `"REVIEW"`, `"FUNC"` or `"ISSUE"` and `fields` is the list of remaining fields. Raises `ValueError` for an unknown kind, a blank line, or a line with the wrong field count for its kind (8, 8 and 5 fields respectively, including the kind).

```python
kind, fields = parse_record_line("REVIEW|2026-11-20T10:00|a.py|142|28|19|62|C")
assert kind == "REVIEW" and fields[1] == "a.py" and fields[5] == "62"
assert parse_record_line("FUNC|withdraw|38|24|4|5|11|HIGH")[0] == "FUNC"
with pytest.raises(ValueError):
    parse_record_line("REVIEW|truncated|line")       # wrong field count
with pytest.raises(ValueError):
    parse_record_line("GARBAGE|1|2|3|4")             # unknown kind
with pytest.raises(ValueError):
    parse_record_line("")
```

- [ ] **US31 — `compare_scores(before: int, after: int) -> str` in `core/history.py`.** `"UNCHANGED"` when equal; `"IMPROVED"` when the gain is 1–9; `"MUCH_IMPROVED"` at 10 or more; `"REGRESSED"` when the loss is 1–9; `"MUCH_REGRESSED"` at 10 or more. Raises `ValueError` if either score is outside 0–100.

```python
assert compare_scores(62, 62) == "UNCHANGED"
assert compare_scores(62, 70) == "IMPROVED"
assert compare_scores(62, 72) == "MUCH_IMPROVED"
assert compare_scores(70, 62) == "REGRESSED"
assert compare_scores(72, 62) == "MUCH_REGRESSED"
```

- [ ] **US36 — `save_review(path: str, report) -> int` and `load_history(path: str) -> list` in `core/storage.py`.** `save_review` appends the serialised lines and returns the number of lines written, creating the file if absent. `load_history` returns one list of parsed records per review, **skipping any line that `parse_record_line` rejects** and continuing (Review Focus 4), and returns `[]` when the file does not exist.

```python
def test_save_then_load_round_trip(tmp_path):
    p = str(tmp_path / "reviews.dat")
    assert save_review(p, report) == 3
    history = load_history(p)
    assert len(history) == 1 and history[0][0][0] == "REVIEW"

def test_load_history_missing_file_returns_empty(tmp_path):
    assert load_history(str(tmp_path / "nothing.dat")) == []

def test_load_history_skips_corrupt_line(tmp_path):
    p = tmp_path / "reviews.dat"
    p.write_text("REVIEW|2026-11-20T10:00|a.py|1|1|1|90|A\nGARBAGE\n"
                 "REVIEW|2026-11-21T10:00|b.py|1|1|1|80|B\n")
    assert len(load_history(str(p))) == 2
```

- [ ] **US32 — `trend_direction(scores: list) -> str` in `core/history.py`.** `"NO_DATA"` for an empty list; `"SINGLE"` for one score; otherwise compares first and last: `"RISING"`, `"FALLING"`, or `"FLAT"`, and `"VOLATILE"` when first and last are equal but some intermediate score differs by more than 10. Raises `ValueError` if any score is outside 0–100.

```python
assert trend_direction([]) == "NO_DATA"
assert trend_direction([62]) == "SINGLE"
assert trend_direction([62, 70, 81]) == "RISING"
assert trend_direction([81, 70, 62]) == "FALLING"
assert trend_direction([62, 62, 62]) == "FLAT"
assert trend_direction([62, 90, 62]) == "VOLATILE"
```

- [ ] **US35 — `history_statistics(scores: list) -> tuple` in `core/history.py`.** Returns `(minimum, maximum, mean)` with the mean as an integer floor; `(0, 0, 0)` for an empty list. Raises `ValueError` if any score is outside 0–100.

```python
assert history_statistics([]) == (0, 0, 0)
assert history_statistics([62]) == (62, 62, 62)
assert history_statistics([62, 70, 81]) == (62, 81, 71)
with pytest.raises(ValueError):
    history_statistics([62, 101])
```

## Task 9: CLI, formatter and samples

Group plumbing — thin by design, but every function here still needs tests and counts toward coverage. Owns Review Focus items 1, 2, 3 and 5.

**Files:**
- Create: `cli/formatter.py`, `cli/menu.py`, `samples/bank_account.py`, `samples/clean_module.py`, `samples/empty_module.py`, `samples/no_functions.py`
- Modify: `main.py`
- Test: `<M1_ID>/test/blackbox/<BB_SPEC_1>/test_formatter.py`, `<M4_ID>/test/blackbox/<BB_SPEC_1>/test_menu.py`

**Interfaces:**
- Consumes: `scan_file` (Task 5), `complexity_rating`/`cyclomatic_complexity` (Task 6), the `rule_*` functions (Task 7), `score_from_issues`/`grade_band`/`save_review`/`load_history` (Task 8).
- Produces: `review_file(path: str, thresholds) -> ReviewReport`; `format_report(report) -> str`; `run() -> None`.

- [ ] **Step 1: Write the failing tests**

```python
def test_review_file_pipeline_produces_scored_report():
    report = review_file("samples/bank_account.py", Thresholds())
    assert report.score < 100 and report.grade in "ABCDF"
    assert any(i.code == "NEST001" for i in report.issues)

def test_review_file_on_clean_sample_scores_100():
    report = review_file("samples/clean_module.py", Thresholds())
    assert (report.issues, report.score, report.grade) == ([], 100, "A")

def test_review_file_on_empty_sample():                      # Review Focus 2
    report = review_file("samples/empty_module.py", Thresholds())
    assert (report.records, report.score) == ([], 100)

def test_review_file_on_module_without_functions():          # Review Focus 3
    report = review_file("samples/no_functions.py", Thresholds())
    assert report.records == []

def test_format_report_lists_every_issue_and_the_score():
    text = format_report(report_with_five_issues)
    assert "ISSUES (5)" in text and "QUALITY SCORE:" in text
    assert text.count("[") >= 5

def test_menu_reports_unreadable_path_without_raising(capsys):   # Review Focus 1
    handle_review_choice("no_such_file.py", Thresholds())
    assert "Cannot read file: no_such_file.py" in capsys.readouterr().out

def test_menu_rejects_bad_threshold_and_keeps_previous():        # Review Focus 5
    t = Thresholds()
    assert apply_threshold_change(t, "complexity_limit", "0") is False
    assert apply_threshold_change(t, "complexity_limit", "abc") is False
    assert t.complexity_limit == 10
    assert apply_threshold_change(t, "complexity_limit", "12") is True
    assert t.complexity_limit == 12
```

- [ ] **Step 2: Run to verify they fail** — `pytest <M1_ID>/test <M4_ID>/test -k "formatter or menu or review_file" -v`.

- [ ] **Step 3: Write the four sample files.** `bank_account.py` must contain a `withdraw` function with nesting depth ≥5 and cyclomatic complexity ≥11, a clean `deposit`, and at least one line over 100 characters, so the demo report shows CRITICAL, MAJOR and MINOR issues. `clean_module.py` must produce zero issues at the default thresholds. `empty_module.py` is zero bytes. `no_functions.py` has module-level statements only.

- [ ] **Step 4: Implement `cli/formatter.py`** — `format_report(report) -> str` producing the layout in spec §7.2 (file totals, the FUNCTION/CC/DEPTH/PARAMS/RATING table, the numbered ISSUES block, the QUALITY SCORE line) — then `cli/menu.py` with `review_file`, `handle_review_choice`, `apply_threshold_change`, and `run()` looping over the five menu options, and wire `main.main()` to `run()`.

- [ ] **Step 5: Run the tests and the tool** — `pytest <M1_ID>/test <M4_ID>/test -v` then `python main.py` through all five menu options including a second review of the same file to exercise history and comparison. Commit.

## Task 10: Test packages and the coverage gate

**Files:**
- Create: `<each_ID>/test/blackbox/<BB_SPEC_1|BB_SPEC_2|BB_RANDOM>/` and `<each_ID>/test/whitebox/<WB_1|WB_2>/` with `__init__.py` in every directory
- Create: `docs/measurement/coverage-sprint<N>.md`

- [ ] **Step 1: Confirm the technique names** from Lectures 8–10 and create the full package tree for all four members. Every leaf directory needs its `__init__.py`, or the packages will not import on a lab machine.

- [ ] **Step 2: Distribute each member's existing tests** into the correct technique directories, and add the missing ones so that every function of theirs has at least one test under each black-box technique and each white-box technique. Every test file opens with a comment naming the technique and the function under test — the rubric checks for this explicitly.

- [ ] **Step 3: Run coverage per member**

Run: `coverage run -m pytest <ID>/test -v && coverage report -m`
Expected: every member's own modules at ≥85% statement coverage, and ≥85% of test cases passing. Any line not covered gets a white-box test added until it is, or an explicit justification in the report.

- [ ] **Step 4: Run the whole suite together**

Run: `coverage run -m pytest && coverage report -m && coverage html`
Expected: average coverage ≥85%, zero failures. Save the report to `docs/measurement/coverage-sprint<N>.md` and keep the HTML output for the video.

- [ ] **Step 5: Commit** the test packages and the coverage evidence.

## Task 11: Symbolic execution and concolic testing write-ups

Individually marked, 20 of 100. Each member covers **every function they wrote** — 9 functions each.

**Files:**
- Create: `docs/symbolic/<each_ID>-symbolic-execution.md`
- Create: `<each_ID>/test/whitebox/<WB_SYM>/`, `<each_ID>/test/whitebox/<WB_CONCOLIC>/`

- [ ] **Step 1: For each of your nine functions, write the symbolic execution section** in your own file: the symbolic inputs, the symbolic execution tree with every branch drawn, the path condition per leaf as a conjunction of linear integer constraints, and the concrete input solving each path condition. The functions were deliberately designed so these are solvable by hand — `classify_severity(actual, limit)`, for instance, has four leaves with conditions `actual <= limit`, `limit < actual <= limit + limit//2`, `limit + limit//2 < actual < 2*limit`, `actual >= 2*limit`.

- [ ] **Step 2: Write the concolic section per function** — the concrete seed input, the path taken, the collected path condition, the negated branch, and the next input derived from it; iterate until all paths are reached, and tabulate the sequence.

- [ ] **Step 3: Turn every solved path condition into a test case** under `<ID>/test/whitebox/<WB_SYM>/test_<function>.py` and `<WB_CONCOLIC>/test_<function>.py`, each test commented with the path condition it covers.

- [ ] **Step 4: Verify path coverage** — `coverage run -m pytest <ID>/test/whitebox -v && coverage report -m` — expect every branch of your nine functions executed, and state the count of paths found versus paths tested in your write-up.

- [ ] **Step 5: Commit** the write-up and the test packages.

## Task 12: Measurement artifacts

Group, 20 of 100. Build these **during** the sprints, not at the end.

**Files:**
- Create: `docs/measurement/pert.md`, `docs/measurement/cocomo.md`, `docs/measurement/evm.md`, `docs/measurement/burndown-sprint<1|2|3>.md`, `docs/measurement/velocity.md`

- [ ] **Step 1: PERT** — list the development activities with their dependencies, give each a three-point estimate, compute the expected duration `(O + 4M + P) / 6`, draw the network diagram, run the forward and backward pass, compute slack per activity, and mark the critical path. Show every number's derivation; the rubric rewards the explanation over the diagram.

- [ ] **Step 2: COCOMO I** — count final KLOC with a documented method, justify the organic/semi-detached/embedded choice, compute Basic effort, duration and staffing, then Intermediate with each cost driver rated and the EAF shown.

- [ ] **Step 3: COCOMO II** — rate the five scale factors (PREC, FLEX, RESL, TEAM, PMAT) and the effort multipliers, and show the effort computation step by step.

- [ ] **Step 4: EVM** — a table per sprint with PV, AC, EV, CV, SV, CPI, SPI, BAC and EAC, using story points as the value unit and a stated cost per point, with the formula shown next to each figure.

- [ ] **Step 5: Burndown and velocity** — a burndown chart per sprint from the daily remaining-points record, and a velocity chart across the three sprints. Commit all five documents.

## Task 13: CMMI Level 2 evidence pack

**Files:**
- Create: `docs/cmmi/level2-audit.md`

- [ ] **Step 1: One section per process area** — REQM, PP, PMC, CM, MA, PPQA — each stating the practice, what the team did, and the evidence.

- [ ] **Step 2: Link every claim to an artifact** — a GitHub issue number, a commit SHA, a board screenshot, a burndown chart, a coverage report, a PR review. Unevidenced claims score nothing.

- [ ] **Step 3: Configuration management section** — the branching model, one branch per user story with branches retained after merge, semantic version tags per sprint release, the code review rule, and the configuration items list.

- [ ] **Step 4: Commit** the audit document.

## Task 14: Report

**Files:**
- Create: `docs/report/CO7095-group-report.md` → exported to PDF

- [ ] **Step 1: Build the skeleton** in the brief's exact structure: Section A (Introduction; Software planning & design; Implementation — Back-End; Testing and Test Coverage Measurement — Black-Box / White-Box / Research Component / Test Coverage; CMMI Level 2 Documentation Audit; Conclusion), Section B (Introduction; Team Structure; Team Contribution & Reflection), Reference, Appendices.

- [ ] **Step 2: Fill Section A** from the artifacts already produced — Tasks 3, 12 and 13 supply planning and measurement; Tasks 10 and 11 supply testing; the user story table must name, for every story, which member owned it **and the full path of the function(s)** it produced.

- [ ] **Step 3: Fill Section B** — team structure and each member's own contribution and reflection, written by that member.

- [ ] **Step 4: Check the constraints** — word count ≤5000 for the main text, the academic integrity cover sheet from brief §6 completed and signed by all four, every figure referenced in the text, and a Turnitin similarity check via an early Blackboard attempt with the result under 10%.

- [ ] **Step 5: Export to PDF and commit.**

## Task 15: Video demonstration

**Files:**
- Create: `docs/video-script.md`, the recorded video file

- [ ] **Step 1: Write the script** covering, in order, every bullet from the brief's deliverable 1: how to compile and run; the product features; each black-box and white-box technique's test cases run separately; the critical path and its calculation; planning poker evidence; COCOMO, COCOMO II and EVM with their calculations; per sprint the board showing stories, owners and start/end dates; the commit history linked to user stories; test results with an explanation for any failure; and the coverage report.

- [ ] **Step 2: Record on a lab machine** — or a machine configured identically — opening the project in PyCharm from the submitted zip.

- [ ] **Step 3: Check against the script** that no bullet is missing; each missing point costs marks directly in the video rubric.

- [ ] **Step 4: Compress if over 50MB** and confirm the whole submission zip stays under 50MB.

## Task 16: Packaging and lab verification

**Files:**
- Modify: `README.md`
- Create: the submission `.zip`

- [ ] **Step 1: Write the final README** — how to uncompress, how to import the project into PyCharm on a Percy Gee lab machine, how to run `main.py`, and the exact command to run **each** test package separately plus the coverage command. Include the public GitHub URL, the four members with IDs, and the project topic (#17).

- [ ] **Step 2: Build the zip** containing the source, all test packages, the samples, the docs, the report PDF and the video, excluding `__pycache__`, `.coverage`, `htmlcov` and `reviews.dat`.

- [ ] **Step 3: Verify on a Percy Gee lab machine** — uncompress the zip from scratch, open it in PyCharm, run `python main.py`, then run every test package named in the README.

Run: `python main.py` then `coverage run -m pytest && coverage report -m`
Expected: menu works end to end; zero import errors; coverage ≥85%.

- [ ] **Step 4: Confirm the GitHub repository is public**, the Professor and all TAs still have access, all 36 branches still exist, and the board shows three completed sprints.

- [ ] **Step 5: Submit** the zip to the Turnitin link in Blackboard — one member only — before 4 January 2027, 17:00 UK, and confirm the receipt.

---

## Self-review notes

- **Spec coverage:** every section of the design doc maps to a task — §7.1 shape → Tasks 4–9; §7.3 work split → Tasks 5–8; §7.5 persistence → Task 8 US33/34/36; §8 process plan → Tasks 2, 3, 12, 13; §9 builder decisions → the Fixed values section; §10 open items → the Placeholders section and Tasks 1–2.
- **Open items still blocking:** student IDs and the Lecture 8–10 technique names must be resolved before Task 10. Tasks 1 and 4–9 can proceed with the IDs alone.
- **Deliberate deviation from clean-code norms:** `complexity_rating`, `classify_severity`, `score_from_issues` and `trend_direction` use explicit multi-way branching rather than lookup tables, because the rubric rewards high cyclomatic complexity and rich symbolic execution trees. Readability is carried by naming, docstrings and per-branch comments.
