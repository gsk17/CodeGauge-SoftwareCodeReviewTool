# Sprint 3 Backlog

**Sprint:** Mon 7 Dec 2026 to Sun 20 Dec 2026 (2 weeks, 10 working days)
**Committed:** 55 story points across 9 stories, forecast **77.4 hours** against
80 of capacity

> **The dates below are correct, and that is a change.** Sprint 2's backlog was
> drafted at Sprint 0 with every story starting a day early, scheduling work on
> the planning day itself. It was left uncorrected so the variance stayed
> visible, and it ran one working day later than the table said throughout.
>
> This backlog is written on the planning day from the agreed cycle plan, so day
> 1 is **Tuesday 8 December** and no story starts on day 0.

## Sprint goal

A reviewer can run the tool, point it at a Python file, read the findings, and
have the review saved and read back after a restart.

> **Checked against the nine stories below before it was agreed**, which Sprint
> 2's goal was not. Sprint 2 committed to "the rule set is complete and a review
> can be written to and read back from the history file" and delivered 63 of 63
> points without meeting it, because two rules and all the file I/O had been
> Sprint 3 stories since Sprint 0. Every clause above maps to a committed story:
> `run()` to US39, `scan_file` and `review_file` to US09 and US37,
> `format_report` to US38, and saving and reloading to US36a and US36b.

## Sprint backlog

| ID | Owner | Story | Points | Function | Status | Start | End |
|---|---|---|---|---|---|---|---|
| US09 | Gunjan | As a reviewer I want a source file reduced to a record per function so that every later stage works on numbers instead of text | 8 | `scan_file` | To do | 08 Dec | 10 Dec |
| US15 | Kasam | As a reviewer I want a function's length rated so that over-long functions can be described in words | 8 | `function_length_rating` | To do | 08 Dec | 10 Dec |
| US24 | Saaket | As a reviewer I want over-long lines reported so that I know which lines to wrap | 5 | `rule_line_length` | To do | 08 Dec | 10 Dec |
| US36a | Harshita | As a reviewer I want a review appended to a history file so that it survives restarting the tool | 5 | `save_review` | To do | 08 Dec | 10 Dec |
| US37 | Gunjan | As a reviewer I want a source file reviewed end to end so that I get one report from one command | 5 | `review_file` | To do | 11 Dec | 15 Dec |
| US18 | Kasam | As a reviewer I want complexity, nesting and parameters combined into one rating so that the report has a single per-function verdict | 8 | `complexity_rating` | To do | 11 Dec | 15 Dec |
| US38 | Saaket | As a reviewer I want a report rendered as readable text so that I can read the findings in the terminal | 3 | `format_report` | To do | 11 Dec | 15 Dec |
| US36b | Harshita | As a reviewer I want my review history read back so that past reviews are available after a restart | 8 | `load_history` | To do | 11 Dec | 15 Dec |
| US39 | Saaket | As a reviewer I want a text menu so that I can review files, change thresholds and see my history without editing code | 5 | `run()` | To do | 16 Dec | 18 Dec |


## Outcome

**9 of 9 stories done, 55 of 55 points. Nothing carried.** The review was brought
forward a day to Saturday 19 December because everything was closed, with the
suite at 1997 tests and 747 statements at 100%. Tagged `v0.3.0`. The hours
forecast below was the first in the project built from measured rates: **77.4
forecast against 81.0 actual, 4.6% low**. Figures in
[sprint-3-review.md](sprint-3-review.md).

> **The Status, Start and End columns above are as agreed at planning on
> 7 December and were not updated as stories closed**, the same convention as
> Sprints 1 and 2. They are the plan; the burndown and the daily scrum log are
> the record of what happened.

## Capacity per member

| Member | Stories | Points | Forecast hours |
|---|---|---|---|
| Gunjan | 2 | 13 | 21.2 |
| Kasam | 2 | 16 | 17.4 |
| Saaket | 3 | 13 | 17.5 |
| Harshita | 2 | 13 | 21.2 |
| **Total** | **9** | **55** | **77.4** |

Ideal burn: 5.5 points per working day over 10 days.

## Hours forecast — new this sprint

The Sprint 2 retrospective agreed that planning also produces an hours forecast,
and that **the sprint commits to the scope that fits 80 hours rather than to a
point total.** Sprint 2's measurement is what makes this possible:

| Group | Stories | Points | Hours | h/point |
|---|---|---|---|---|
| First of its kind | 6 | 27 | 44.0 | **1.63** |
| Another instance of a shape | 18 | 92 | 100.5 | **1.09** |

Mean h/point by *size* over the same 24 stories is flat — 1.27, 1.19 and 1.22 at
three, five and eight points. **Size explains almost nothing; novelty explains a
factor of 1.5.**

Every story is classified before it is priced, which is the Sprint 3 action:

| ID | Function | Pts | Classification | Precedent, where one exists | Rate | Hours |
|---|---|---|---|---|---|---|
| US09 | `scan_file` | 8 | **first** | none — first to read a file | 1.63 | 13.0 |
| US36a | `save_review` | 5 | **first** | none — first file write | 1.63 | 8.2 |
| US36b | `load_history` | 8 | **first** | none — first file read and assemble | 1.63 | 13.0 |
| US37 | `review_file` | 5 | **first** | none — first orchestrator | 1.63 | 8.2 |
| US38 | `format_report` | 3 | **first** | none — first presentation code | 1.63 | 4.9 |
| US39 | `run()` | 5 | **first** | none — first interactive loop | 1.63 | 8.2 |
| US15 | `function_length_rating` | 8 | repeat | US14 `parameter_count_rating`, 1.20 | 1.09 | 8.7 |
| US18 | `complexity_rating` | 8 | repeat | US14, US15 — the fourth rating | 1.09 | 8.7 |
| US24 | `rule_line_length` | 5 | repeat | the rule cluster, 0.90 | 0.90 | 4.5 |
| | | **55** | | | | **77.4** |

**Six of nine are firsts — 34 of 55 points, 62%.** Higher than the full 77-point
scope's 52%, because the cheap repeats were in the COULD tier that was dropped.
This is why Sprint 3 commits fewer points than Sprint 2's 63 for comparable
hours.

**The rates are provisional.** They come from six stories and eighteen, and the
Sprint 2 retrospective agreed to re-check them at the Sprint 3 retrospective,
when Sprint 3's six firsts will roughly double the sample.

**Success test for the action:** if the per-story forecast lands within ±25% for
two-thirds of the stories, the action worked.

## Cycles

Three cycles of three days — failing tests, implementation, then white-box cases
and the merges. The rhythm that produced 19, 18 and 26 points in Sprint 2.

| Cycle | Days | Dates | Gunjan | Kasam | Saaket | Harshita | Pts |
|---|---|---|---|---|---|---|---|
| 1 | 1–3 | Tue 8 – Thu 10 | US09 | US15 | US24 | US36a | 26 |
| 2 | 4–6 | Fri 11 – Tue 15 | US37 | US18 | US38 | US36b | 24 |
| 3 | 7–9 | Wed 16 – Fri 18 | verification | verification | US39 | verification | 5 |

**Cycle 3 is light by dependency, not by slack.** `run()` cannot be written
until `review_file`, `format_report`, `save_review` and `load_history` all
exist, so the menu is pinned to the last cycle and only one person is on a
story.

The other three spend it on **end-to-end verification against the sample
files**, which no story has ever covered. The implementation plan's Review Focus
items are all end-to-end behaviours and none has ever been executed, because
until cycle 2 closes there is nothing to execute them against:

1. a non-existent or unreadable path at menu item 1 — prints
   `Cannot read file: <path>` and returns to the menu, does not raise
2. an empty source file — returns 0 functions and score 100
3. a file with no function definitions — a valid report, empty record list,
   score 100, grade `A`
4. a negative, zero or non-numeric threshold at menu item 4 — rejected with a
   message, previous value kept

Cycle 3 is also the slack. If cycles 1 or 2 overrun it absorbs them; if they run
to plan, **US25 `rule_duplication` is the first stretch item back in.**

## Backlog changes agreed at the Sprint 2 review

Recorded as deliberate changes rather than silent drift.

| # | Change | Why |
|---|---|---|
| 1 | **Task 9 becomes three stories** — US37, US38, US39 | fully specified in the implementation plan as "group plumbing", with no story, points, owner or slot. Without them `python main.py` prints a banner and there is no tool to demonstrate |
| 2 | **US36 splits** into US36a `save_review` (5) and US36b `load_history` (8) | 13 points is the largest story in the project; 8 is the largest size this project has evidence behaves well |
| 3 | **US36 moves from Gunjan to Harshita** | it lives in `core/storage.py`, the module she built through US33 and US34 and whose format she designed |
| 4 | **US25 and the six COULD stories are dropped** — 35 points | full scope forecasts at ≈105 hours against 80 |
| 5 | **`format_report` and `run()` go to Saaket**, where the plan puts the formatter under M1 and the menu under M4 | capacity — Gunjan carries `scan_file` and `review_file`, Harshita both storage stories |

US37, US38 and US39 need GitHub issues creating. Existing numbers: US09 #34,
US15 #35, US18 #37, US24 #38, US36 #32. **Issues are not in `stories.tsv` row
order** — deriving them from it is what caused PR #57 to close the wrong issue.

## Not in this sprint

| Story | Pts | MoSCoW | What is lost |
|---|---|---|---|
| US25 `rule_duplication` | 8 | SHOULD | duplication measured and shown, never flagged |
| US16 `maintainability_index` | 8 | COULD | no single composite per-function index |
| US06 `line_length_grade` | 5 | COULD | long lines reported by rule, not graded in words |
| US35 `history_statistics` | 5 | COULD | no min/max/mean across a file's history |
| US05 `comment_ratio_band` | 3 | COULD | comment density as a number, not a word |
| US27 `combine_severities` | 3 | COULD | no single worst-severity per function |
| US32 `trend_direction` | 3 | COULD | history compares two reviews, no trend across many |

**Every drop is reporting enrichment; none is needed for the tool to work.**

Final position if this sprint delivers: **174 of 209 points** on a backlog that
grew by 13 for Task 9 — both MUST stories, three of four SHOULDs, every drop
from the COULD tier bar one.

## Dependencies

```
US08 count_parameters  (merged 4 Dec)   ──┐
US03 depth_from_indent (merged 1 Dec)   ──┤
US01/US02/US07 scanner (Sprint 1)       ──┴──>  US09 scan_file
                                                      │
US33 serialise_report  (merged 1 Dec)  ──┐            │
US34 parse_record_line (merged 4 Dec)  ──┴──> US36a/US36b
                                                      │
                     rule_* ×5, score_from_issues, grade_band
                                                      │
                                                      v
                                        US37 review_file ──> US38 format_report
                                                      │
                                                      v
                                                US39 run()
```

- **US09 must land in cycle 1.** Everything in cycles 2 and 3 consumes it.
- **US15, US18 and US24 are independent of all of it** and sit alongside the
  critical path rather than on it.
- **US34's tag asymmetry is a design input to US36b**, not a separate defect: a
  `FUNC` line whose tag is corrupted to `REPORT` parses successfully with wrong
  semantics, so a mis-tagged line would land in the wrong list and the
  reconstructed report would be wrong rather than incomplete.

## Risks

**`scan_file` is the single point of failure.** First function to read a file
rather than consume integers, everything downstream waits on it, and it is where
the two documented scanner limitations meet real source for the first time — the
multi-parameter lambda default counted one too high, and the unmatched bracket
kind accepted. Neither occurs in importable Python, so the risk is a *sample
file* tripping one.

**Gunjan and Harshita have no slack**, both at 21.2 hours against 20, and both
on the critical path.

**The menu is pinned to cycle 3** by dependency. If cycle 2 slips, the mitigation
is to reduce `format_report` to a plain listing and keep the menu, not the
reverse — a tool that runs with ugly output demonstrates; a pretty formatter
with no menu does not.

**End-to-end verification has never been done.** Three sprints of unit-level
confidence say nothing about whether the pipeline composes.

## Events

| Event | When | Output |
|---|---|---|
| Sprint planning | Mon 7 Dec 2026 | this sprint backlog, agreed points, hours forecast |
| Daily scrum | each working day, 15 minutes | entry in `daily-scrum-log.md`, burndown row the same day |
| Sprint review | Sun 20 Dec 2026 | increment demonstrated, `sprint-3-review.md` |
| Sprint retrospective | Sun 20 Dec 2026 | `sprint-3-retrospective.md` |

Review rotation, unchanged: `gsk17` → Kasam, `khm12` → Saaket, `ssl21` →
Harshita, `hcg22` → Gunjan.

## Definition of Done — two changes in force this sprint

Agreed at the Sprint 2 retrospective after three lines were found skipped, all
of which already existed.

1. **The pull request's Definition of Done block is copied from
   `definition-of-done.md`, not written from the code.** Sprint 2's blocks were
   a paraphrase that dropped two lines, so a reviewer checking a PR against its
   own block would pass it.
2. **Before merging, check the PR sidebar shows the linked issue under
   *Development*.** If it is blank or names something unexpected, the number is
   wrong and it costs nothing to fix at that point.

Line 44 was amended to name where the hours are actually recorded. **An open
question remains** on where the figures are first written down between the work
happening and the story closing — `docs/measurement/time-full.md` is untracked,
has no commit history, and marks 39 of its 40 rows `est.`, so it cannot
currently evidence point-of-work logging. To be resolved before the hardening
week.

> **Resolved 23 December.** `time-full.md` was deleted. Keeping two files that
> each claimed to be the Actual Cost source was the problem, and the one with no
> commit history and 39 estimated rows was the one to drop.
> [time-log.md](../measurement/time-log.md) is now the single record, and the
> provenance is its own commit history — which `burndown-and-velocity.md` already
> relies on for the same purpose.

## Increment

Tagged `v0.3.0` at the sprint review, per the configuration management strategy
in `docs/cmmi/level2-audit.md`.
