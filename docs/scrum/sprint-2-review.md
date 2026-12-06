# Sprint 2 Review

**Date:** 6 December 2026
**Attending:** Gunjan, Kasam, Saaket, Harshita

The sprint review inspects the **increment**: what was actually built, demonstrated
against the Definition of Done. It is not a status meeting - a story is either
demonstrated working or it is not Done.

## 1. Sprint goal

> The rule set is complete and a review can be written to and read back from the
> history file.

**Met in part — and neither clause was reachable by the backlog we committed.**

This is the review's main finding, and it is uncomfortable because every other
number is good. All 63 committed points were delivered, nothing was carried
over, and the goal is still not met.

**Clause 1 — "the rule set is complete".** `core/rules.py` holds five rules
after this sprint: `rule_complexity` and `rule_nesting` from Sprint 1, plus
`rule_params`, `rule_length` and `rule_comment_ratio`. Two remain —
**US24 `rule_line_length` and US25 `rule_duplication`, both in the Sprint 3
backlog since Sprint 0.** The rule set could not have been completed this sprint
whatever we did.

**Clause 2 — "written to and read back from the history file".** US33
`serialise_report` turns a report into text lines and US34 `parse_record_line`
reads one line back. **Nothing in the runtime opens a file.** `grep -rn "open("
core/ model/ cli/ main.py` returns nothing. The file I/O is US36
`save_review`/`load_history`, also a Sprint 3 story since Sprint 0.

So the goal described a state two sprints' worth of backlog apart from what was
committed. **It was written at planning without being checked against the twelve
stories underneath it**, and nobody noticed for ten days because the burndown,
the velocity and the CPI were all healthy — none of those measures looks at the
goal.

Carried to the retrospective as a planning-quality action, not as a delivery
failure.

**What the increment can honestly be said to do:** five of seven rules, a report
serialised to tagged text lines, and a single line parsed back with corrupt ones
rejected. That is real progress toward the goal and it is not the goal.

## 2. Increment demonstrated

Demonstrated by `python -m pytest -v` per member's package, and by reading the
white-box write-ups for the three findings in §6.

| ID | Owner | Points | Done? | Demonstrated | Notes |
|---|---|---|---|---|---|
| US04 | Gunjan | 3 | ✅ | `comment_ratio_percent` | PR #49, 26 Nov |
| US14 | Kasam | 5 | ✅ | `parameter_count_rating` | PR #50, 26 Nov |
| US22 | Saaket | 3 | ✅ | `rule_params` | PR #51, 26 Nov |
| US31 | Harshita | 8 | ✅ | `compare_scores` | PR #52, 26 Nov |
| US03 | Gunjan | 3 | ✅ | `depth_from_indent` | PR #54, 1 Dec |
| US13 | Kasam | 5 | ✅ | `nesting_penalty` | PR #55, 1 Dec |
| US21 | Saaket | 5 | ✅ | `rule_length` | PR #56, 1 Dec |
| US33 | Harshita | 5 | ✅ | `serialise_report` | PR #57, 1 Dec |
| US08 | Gunjan | 5 | ✅ | `count_parameters` | PR #58, 4 Dec |
| US17 | Kasam | 8 | ✅ | `duplicate_block_score` | PR #59, 4 Dec |
| US23 | Saaket | 5 | ✅ | `rule_comment_ratio` | PR #60, 4 Dec |
| US34 | Harshita | 8 | ✅ | `parse_record_line` | PR #61, 4 Dec |

**Not a user story, delivered alongside:** the `Thresholds.validate` defect fix,
PR #53, 30 November. No points, deliberately excluded from velocity.

## 3. Stories not Done

**None.** Twelve of twelve committed stories merged; nothing carried over, for
the second sprint running.

## 4. Measurement

| Measure | Value | How it was obtained |
|---|---|---|
| Committed points | 63 | `sprint-2-backlog.md` |
| Completed points (velocity) | **63** | closed issues, 12 of 12 |
| Carried over | 0 | |
| Tests passing | **1305** | `python -m pytest -q` |
| Statement coverage | **100%**, 401 statements | `python -m coverage report -m` |
| PV / EV / AC | 126 / 126 / **78.5** | `docs/measurement/time-log.md` |
| CPI / SPI | **1.61** / **1.00** | EV ÷ AC, EV ÷ PV |
| Sprint closed on | day 9 of 10 | `burndown-and-velocity.md` |

Project to date: 119 of 196 points, PV 238, EV 238, AC 144.5, **CPI 1.65, SPI
1.00**.

Burndown: `python docs/measurement/scripts/burndown.py 2`

**Per member, every commitment landed exactly full:**

| Member | Sprint 1 | Sprint 2 | Project |
|---|---|---|---|
| Gunjan | 9/9 | **11/11** | 20/46 |
| Kasam | 13/13 | **18/18** | 31/55 |
| Saaket | 18/18 | **13/13** | 31/47 |
| Harshita | 16/16 | **21/21** | 37/48 |

## 5. What the measurement said that the plan did not

**The hours-per-point rate moved for the first time.** It had been 1.18 at nine,
twelve, sixteen and twenty stories. Twenty-four stories give **1.21**, and
cycle 3 alone ran at 1.35.

The cause is not slowing down. Splitting all twenty-four stories by whether each
was **the first of its kind** rather than another instance of an established
shape:

| Group | Stories | Points | Hours | h/point |
|---|---|---|---|---|
| First of its kind | 6 | 27 | 44.0 | **1.63** |
| Another instance of a shape | 18 | 92 | 100.5 | **1.09** |

Mean h/point by *size* over the same stories is flat — 1.27 at three points,
1.19 at five, 1.22 at eight. **Size explains almost nothing; novelty explains a
factor of 1.5.**

US17 is the clearest case. Its implementation is ten lines of validated floored
division — the shape of a three-point story — and it took 9.5 hours, which is
the project rate for its eight points. The time went into deciding it takes two
counts rather than two blocks of text, and into seven findings in the symbolic
analysis. **The code was the cheap part.**

**The capacity trigger did not fire, by ninety minutes.** The Sprint 1
retrospective set 80 hours of Sprint 2 actuals as the trigger for reopening
Sprint 3's scope. Sprint 2 came in at **78.5**. That is evidence, not an
all-clear: the margin is ninety minutes on a self-reported figure accurate to
the half hour, and §7 reopens the scope anyway for a reason the trigger was not
designed to catch.

## 6. Three defects that change the answer without changing the path

The sharpest result of the sprint, and it is about the techniques rather than
the code. All three were found by **solving a path condition for what it
admits**, not by exploring where control can go — and no coverage measure looks
deficient while any of them is missing.

| Story | The defect | Why no coverage measure sees it |
|---|---|---|
| US08 | `def f(a, key=lambda x, y: x)` counts 3, not 2 | takes the identical path to a correct two-parameter header |
| US23 | `comment_ratio_min = 150` is accepted, satisfiable by no file, and reports every file as MINOR | an ordinary configuration taking an ordinary path |
| US34 | a `FUNC` line whose tag is corrupted to `REPORT` parses successfully with **wrong semantics** | every branch outcome matches a correct REPORT line |

Each is caught by a black-box test written from the specification. **That is the
project's answer to "why both families of technique", and it belongs in the
report.**

A fourth, caught before it shipped: `_is_count` in `core/storage.py` tests
characters against the literal `"0123456789"` rather than `str.isdigit()`,
because `"²".isdigit()` is `True` while `int("²")` raises. Using `isdigit` would
have passed the guard and crashed in the conversion, **breaking the one promise
`parse_record_line` makes** — that no stored line can make it raise.

## 7. Backlog adaptation — Sprint 3 scope

The review is where the Product Backlog is adjusted, so the scope decision is
taken here and planning on 7 December implements it.

**Decision: commit 55 points, not 77.**

| Scope | Points | Forecast hours | vs 80 capacity |
|---|---|---|---|
| Full | 77 | ≈105 | over by a third |
| MUST + SHOULD + Task 9 | 63 | ≈86 | over by 7% |
| **Agreed** | **55** | **≈77** | **fits** |

Priced at the rates §5 measured: Sprint 3 is **52% first-of-its-kind work
against 23% for everything delivered so far**, which is why "77 points against
48 of capacity" understated the problem — it treats all points as equal.

Four changes, all recorded as deliberate backlog changes rather than silent
drift:

**7.1 Task 9 becomes three stories.** `review_file`, `format_report` and
`run()` are fully specified in the implementation plan, described as "group
plumbing, thin by design", and carry **no story, no points, no owner and no
sprint slot.** Without them `python main.py` prints a banner and returns: there
is no tool to demonstrate in the video. US08 merging on 4 December removed the
last blocker on `scan_file`, which all three consume. **New: US37, US38, US39.**

**7.2 US36 splits** into `save_review` and `load_history`. Thirteen points is the
largest story in the project and it is two distinct functions. Eight is the
largest size this project has evidence behaves well.

**7.3 US36 moves from Gunjan to Harshita.** It lives in `core/storage.py`, the
module she built through US33 and US34 and whose format she designed.

**7.4 US25 and the six COULD stories are dropped** — 35 points, all reporting
enrichment. US25 `rule_duplication` is named as the first stretch item back in
if cycles 1 and 2 run to plan. US17 still computes the duplication percentage
and the report still shows it; it is simply not raised as a finding.

Final position if Sprint 3 delivers as planned: **174 of 209 points** on a
backlog that grew by 13 for Task 9. Both MUSTs, three of four SHOULDs, every
drop from the COULD tier bar one.

**This is MoSCoW working as designed**, which is stronger evidence than a sprint
that silently misses.

Detail, including the cycle plan and per-member hours, in
`docs/sprint-3-plan.md`.

## 8. Items carried out of this review

| # | Item | Owner | When |
|---|---|---|---|
| 1 | `Thresholds.validate` has a floor and no ceiling — `comment_ratio_min = 150` accepted | Saaket | Sprint 3, own commit |
| 2 | The justification beside `MIN_SEVERITY_LIMIT` is now false — US23 bands what it says is never banded | Saaket | Sprint 3, own commit |
| 3 | US23's band sizes are inverted relative to the max-rules; `score_from_issues` weights them identically | Harshita | decide before US37 |
| 4 | US34's tag asymmetry is a **design input to US36b**, not a separate defect | Harshita | US36b |
| 5 | The implementation plan's calendar says Sprint 3 is 65 points; the backlog says 77 | Gunjan | before it is quoted again |
| 6 | `README.md:6` still carries the collaborator placeholder | Gunjan | **immediately** |
| 7 | The implementation plan is untracked — 55 KB governing sixteen tasks | Gunjan | immediately |
| 8 | `docs/cmmi/level2-audit.md` describes a finished project with fabricated Sprint 3 data | all | hardening week |

## 9. Increment tagged

```bash
git tag -a v0.2.0 -m "Sprint 2 increment: 63 of 63 points, 1305 tests, core/ and model/ at 100%"
git push origin v0.2.0
```

## 10. Board screenshot

Saved to `docs/measurement/board-sprint2.png`, showing the twelve stories, their
owners, and their start and end dates.

**Taken after a correction.** On the morning of 4 December the board showed
10 of 12 Done, with US31 in *In Review* and US33 in *Backlog* — both merged, on
26 November and 1 December. The cause was an issue-number error: PR #57's
`Closes` line named #32 (US36, a Sprint 3 story) instead of #27, so GitHub closed
the wrong issue and left US33's open. #32 has been reopened and #27 and #26
closed, each with a comment naming the pull request that delivered it.

Recorded rather than quietly fixed, because **the board was out of step with the
repository for eight days and only a screenshot caught it.**

The Definition of Done already required both the issue closed and the card in
Done — line 45. It was skipped, not missing, and the retrospective traces that
to the Definition of Done blocks in our pull request bodies being a paraphrase
of the real checklist rather than a copy of it.
