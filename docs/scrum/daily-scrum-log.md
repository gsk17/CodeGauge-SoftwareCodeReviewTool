# Daily Scrum Log

One entry per member per working day, written at the fifteen-minute stand-up and
committed the same day. Sprint 1 runs 9–22 November 2026.

Two conventions, so the dates in this file can be reconciled with the sprint
backlogs and the burndown:

- **"day N" is the same day N the burndown uses.** Day 0 is the sprint planning
  day, day 1 the first development day, day 9 the last working day. Sprint 1 adds
  a day 10, Sunday 22 November, because the sprint was defined as running to its
  planned review.
- **Two planning days carry no stand-up entry**: Monday 9 November (Sprint 1) and
  Monday 7 December (Sprint 3). Both were spent on planning rather than
  development — for Sprint 1 the repository, the board and the twelve issues were
  created that day — and in each case the next day's entry reports the work under
  "Yesterday". Sprint 2 did hold a stand-up on its planning day and it is recorded
  here as day 0 (23 November).

Sessions outside the working week are labelled rather than numbered: the unplanned
Sunday session of 15 November and the recovery session of Saturday 19 December.

---

## 2026-11-10 (Sprint 1, day 1)

**Gunjan**
- Yesterday: sprint planning; repository created, project board set up with the Sprint,
  Story Points, Start date and End date fields; 12 Sprint 1 issues created
- Today: US01 `classify_line` — failing tests written and observed failing, then the
  implementation
- Impediments: none

**Kasam, Saaket, Harshita**
- Not available today
- Impediments: awaiting repository collaborator access

---

## 2026-11-11 (Sprint 1, day 2)

**Gunjan**
- Yesterday: US01 implementation complete
- Today: US01 white-box, symbolic and concolic cases; reviewed and merged Kasam's US10;
  US01 merged by Kasam
- Impediments: none

**Kasam**
- Yesterday: repository access received, clone set up
- Today: US10 `decision_points` — three commits complete, merged by Saaket. Removed two
  write-ups committed in error that belonged to Saaket and Harshita
- Impediments: branch was cut from the US01 branch rather than `main`, so the pull request
  initially carried US01's commits. Resolved by merging US01 first

**Saaket**
- Yesterday: repository access received
- Today: US26 `classify_severity` — three commits complete, merged by Harshita. Reviewed
  and merged Kasam's US10
- Impediments: none

**Harshita**
- Yesterday: repository access received
- Today: US28 `weighted_penalty` — three commits complete, merged by Gunjan. Reviewed and
  merged Saaket's US26
- Impediments: US28 imports the severity constants from US26, so the implementation
  commit had to wait for Saaket's merge. Sequenced rather than blocked

**Sprint status at end of day 2:** 4 of 12 stories done, 18 of 56 points.
38 remaining against an ideal of 44.8 — ahead of the line.

---

## 2026-11-12 (Sprint 1, day 3)

**Saaket**
- Yesterday: US26 `classify_severity` complete and merged; reviewed and merged Kasam's US10
- Today: US11 `cyclomatic_complexity` — failing tests written and observed failing, then
  the implementation. This is the first story to carry both black-box packages
- Impediments: none. US11 edits `core/complexity.py`, which is Kasam's module, so the two
  of us agreed the boundary before starting - ownership is per function, not per file

**Gunjan**
- Yesterday: US01 merged; pushed the Sprint 0 planning artifacts and the poker evidence
- Today: adopted the round 2 poker values across every document — 196 points, sprint
  totals 56/63/77, EVM baseline 392 person-hours. Added the random-based black-box tests
  the brief requires and that the first four stories had shipped without
- Impediments: the Definition of Done said only "black-box test cases" and did not name
  both required strategies, which is how the omission reached four merged stories. Both
  it and the story workflow now name the two packages explicitly

**Kasam**
- Yesterday: US10 merged
- Today: no story work; US12 starts tomorrow
- Impediments: none

**Harshita**
- Yesterday: US28 merged; reviewed and merged Saaket's US26
- Today: no story work; US30 starts tomorrow
- Impediments: none

**Sprint status at end of day 3:** 4 of 12 stories done, 18 of 56 points. 38 remaining
against an ideal of 39.2 — level with the line. US11 is in progress and due 17 Nov.

---

## 2026-11-13 (Sprint 1, day 4)

**No stand-up held and no story work on any branch.**

US11's implementation commit, which was due this day, did not happen, and the
planned starts for US02 (Gunjan), US12 (Kasam) and US30 (Harshita) did not
happen either. The last commit on any branch remains `2bd851c`, US11's failing
tests, dated 12 November.

**Sprint status at end of day 4:** 4 of 12 stories done, 18 of 56 points.
38 remaining against an ideal of 33.6 — **4.4 points behind the line**, the
first time this sprint the actual has been worse than ideal.

*This entry was written on 15 November, not on the day. It is recorded rather
than back-dated because the commit history shows the gap plainly and a
stand-up minute claiming otherwise would contradict it. The corrective action
is in the 15 November entry below: the day was recovered by working the
Sunday rather than by moving a story into Sprint 2.*

---

## 2026-11-15 (Sprint 1, unplanned Sunday session)

**Saaket**
- Since Thursday: US11 failing tests committed and observed failing; nothing on
  Friday
- Today: US11 `cyclomatic_complexity` — implementation commit, then the
  white-box, symbolic and concolic cases. Pull request #41 reviewed by
  Harshita and merged to `main` with a merge commit, two days ahead of the
  17 November date on the board. Then started US19 `rule_complexity`:
  failing tests written in both black-box packages and observed failing on
  `ModuleNotFoundError: No module named 'core.rules'`
- Impediments: none. The function lives in `core/complexity.py`, Kasam's module,
  under the per-function ownership agreed on 12 November

**Gunjan**
- Today: recorded the 13 November gap in the burndown and in this log; re-cut
  the remaining Sprint 1 work. Started US02 `count_leading_spaces`: failing
  tests written in both black-box packages and observed failing
- Impediments: none

**Kasam**
- Since Thursday: US10 merged on Wednesday; no work Friday
- Today: started US12 `max_nesting_depth`: failing tests written in both
  black-box packages and observed failing
- Impediments: none

**Harshita**
- Since Thursday: US28 merged on Wednesday; no work Friday
- Today: reviewed and merged Saaket's US11 pull request #41. Started US30
  `grade_band`: failing tests written in both black-box packages and
  observed failing
- Impediments: none

**Why a weekend session.** Friday's loss put the sprint behind the ideal line
for the first time. Two options were considered: move one story to Sprint 2, or
recover the day. Sprint 2 is already 63 points against Sprint 1's 56, and
Sprint 3 is 77, so pushing work downstream makes the heaviest sprints heavier.
Recovering the day was chosen instead, and US11 — whose implementation was
already specified and whose tests were already written — was the cheapest story
to finish on a Sunday.

**The re-cut plan.** Rather than wait for Monday, all four members took their
next story today and committed its failing tests, which is the cheapest step in
the ten-step workflow and the one that unblocks Monday entirely. That pulls the
whole week forward by a day and gives the sprint two days of slack at the end
instead of none.

| Day | Gunjan | Kasam | Saaket | Harshita |
|---|---|---|---|---|
| **Sun 15** | **US02 c1** | **US12 c1** | **US11 c2+c3 → merged** · **US19 c1** | **US30 c1** |
| Mon 16 | US02 c2 | US12 c2 | US19 c2 | US30 c2 |
| Tue 17 | US02 c3 → merge | US12 c3 → merge | US19 c3 → merge | US30 c3 → merge |
| Wed 18 | US07 c1 | US20 c1 | — three stories done | US29 c1 |
| Thu 19 | US07 c2 | US20 c2 | — | US29 c2 |
| Fri 20 | US07 c3 → merge | US20 c3 → merge | — | US29 c3 → merge |
| Sat 21 | slack | slack | slack | slack |
| Sun 22 | sprint review and retrospective | | | |

By the end of Tuesday 17 that is **42 of 56 points** closed, leaving US07 (3),
US20 (3) and US29 (8) for the back half of the week — 14 points across three
days, against three members. Saaket finishes his three Sprint 1 stories on
Tuesday because US11 absorbed his Sunday, so he carries no Wednesday start.

**`core/rules.py` does not exist yet**, which is why US19 commit 1 fails on
`ModuleNotFoundError` rather than `ImportError`. US19 (Saaket) and US20 (Kasam)
both need the module. Agreed today: **Saaket creates it** with `rule_complexity`
in his US19 implementation commit, and Kasam adds `rule_nesting` to it on
Wednesday, after US19 has merged. Sequenced rather than blocked, the same way
US28 waited on US26 last Wednesday.

**Sprint status at end of 15 November:** 5 of 12 stories **done**, 26 of 56
points, 30 remaining. Four more stories are **in progress** with their failing
tests committed, worth a further 16 points; under the 0/100 rule they earn
nothing until they merge, so the burndown still reads 30.

Friday's 4.4-point deficit is cleared and the sprint is ahead of the line again.

---

## 2026-11-16 (Sprint 1, day 5)

**Gunjan**
- Yesterday: recorded the 13 November gap; US02 failing tests committed and
  observed failing
- Today: US02 `count_leading_spaces` implemented, `86e9034`. Tests went from
  `ImportError` to green
- Impediments: none

**Kasam**
- Yesterday: US12 failing tests committed and observed failing
- Today: US12 `max_nesting_depth` implemented, `582b03b`
- Impediments: none

**Saaket**
- Yesterday: US11 merged by pull request #41; US19 failing tests committed and
  observed failing on `ModuleNotFoundError`
- Today: US19 `rule_complexity` implemented, `33ebcc0`, which **creates
  `core/rules.py`** — the module Kasam needs on Wednesday for US20
- Impediments: none

**Harshita**
- Yesterday: reviewed and merged US11; US30 failing tests committed and observed
  failing
- Today: US30 `grade_band` implemented, `a95d826`
- Impediments: none

**Notes from today.**

`core/rules.py` now exists with `rule_complexity` and the `CODE_COMPLEXITY`
constant. Kasam adds `rule_nesting` and a `CODE_NESTING` constant to the same
module on Wednesday, once US19 has merged — the sequencing agreed yesterday, and
the same pattern as US28 waiting on US26 last Wednesday.

`rule_complexity` delegates its severity to `classify_severity` rather than
banding the value itself. That is why 11 against a limit of 10 reports MINOR
while 20 against the same limit reports CRITICAL, without the rule knowing
anything about the bands. It is the clearest dependency between two members'
modules in the project so far, and both the US19 symbolic write-up and the
sprint review should say so.

Four implementations landed on four different files, so the four branches did
not collide. That was deliberate when the sprint was planned, and it is the
reason four people could work the same day without blocking each other.

**Verification run on all four branches together:** 206 tests pass, and
statement coverage of `core/` is 100% across all five modules.

**Sprint status at end of day 5:** 5 of 12 stories done, 26 of 56 points, 30
remaining against an ideal of 28.0 — 2 points behind, and all four stories in
progress merge tomorrow. Under the 0/100 rule none of their 16 points count
until then.

---

## 2026-11-17 (Sprint 1, day 6)

**Gunjan**
- Yesterday: US02 `count_leading_spaces` implemented
- Today: US02 white-box, symbolic and concolic cases; pull request #42 reviewed
  by Kasam and merged. Reviewed and merged Harshita's US30 (#45)
- Hours on US02: 5.0 against a 6 hour budget
- Impediments: none

**Kasam**
- Yesterday: US12 `max_nesting_depth` implemented
- Today: US12 white-box, symbolic and concolic cases; pull request #43 reviewed
  by Saaket and merged. Reviewed and merged Gunjan's US02 (#42)
- Hours on US12: 6.0 against a 10 hour budget
- Impediments: none. US20 `rule_nesting` starts tomorrow and needs
  `core/rules.py`, which reached `main` with US19 this afternoon

**Saaket**
- Yesterday: US19 `rule_complexity` implemented, creating `core/rules.py`
- Today: US19 white-box, symbolic and concolic cases; pull request #44 reviewed
  by Harshita and merged. Reviewed and merged Kasam's US12 (#43).
  **All three Sprint 1 stories complete**
- Hours on US19: 4.5 against a 10 hour budget
- Impediments: none

**Harshita**
- Yesterday: US30 `grade_band` implemented
- Today: US30 white-box, symbolic and concolic cases; pull request #45 reviewed
  by Gunjan and merged. Reviewed and merged Saaket's US19 (#44)
- Hours on US30: 3.5 against a 6 hour budget
- Impediments: none

**Four stories merged, one per member, 16 points in a day.** Each member both
gave and received exactly one review, following the rotation in
`story-workflow.md`, so the peer-review evidence for the day is complete.

**Notes from today.**

`core/rules.py` is now on `main` with `rule_complexity` and the
`CODE_COMPLEXITY` constant. **Kasam is unblocked for US20**, which adds
`rule_nesting` and a `CODE_NESTING` constant to the same module tomorrow. This
is the second time a story has been sequenced behind another member's merge
rather than blocked by it - US28 waited on US26 the same way last Wednesday -
and in both cases the dependency was identified at planning and ordered around,
not discovered during the work.

**Two symbolic analyses found something the black-box tests could not.**

US19 is the first analysis in the project whose tree crosses a call boundary.
Inlining `classify_severity` showed that its INFO branch is guarded by
`cc <= limit`, which `rule_complexity` has already consumed by returning None -
so the conjunction is unsatisfiable and **this rule can never emit an INFO
issue**. Composed with the US26 finding that a limit of 1 collapses MINOR and
MAJOR, it follows that **at a limit of 1 the rule emits only CRITICAL**. The
number of severities the tool can report therefore depends on how it is
configured. Neither function shows this alone; it took the composed tree.

US12 is the first looping function analysed, so the tree is infinite and the
unrolling had to be bounded at k = 2. The analysis found that three path
conditions have a *unique* solution rather than an interval: `deepest` starts at
0 and validation forces depths non-negative, so the false branch of the scan
comparison on the first iteration requires exactly 0. The random-based test
samples depths in 0..20 and would reach that branch roughly once in twenty-one
lists, by chance.

Both findings go in the sprint review. They are the clearest evidence so far
that the white-box work is doing something the black-box work does not.

**Two honest limitations recorded rather than smoothed over.** The concolic walk
for US12 reaches 9 of its 10 bounded paths and the walk for US02 reaches 6 of
11, because loop length is not a branch condition and the solver cannot change
it. Both write-ups say so and point at the symbolic analysis that covers the
rest. A coverage table claiming 100% in both cases would have been easy to write
and worth less.

**Measurement.** Nine stories closed, 49.0 hours against an 84 hour budget, CPI
**1.71**. With nine data points the pattern is no longer ambiguous: fitting the
group means gives `hours = 3.0 + 0.5 x points`, so roughly **three hours of
every story is fixed process cost** - branch, five test packages, write-up, pull
request, review - and only about half an hour per point is the function itself.
That is why four of the five 5-point stories cost exactly 6.0 hours despite
being different functions in different modules written by three different
people. Recorded in `time-log.md` for the Sprint 1 review, where the rate
decision is due.

**Sprint status at end of day 6:** **9 of 12 stories done, 42 of 56 points.**
14 remaining against an ideal of 22.4 - **8.4 points ahead of the line**, the
largest lead of the sprint and a full recovery from the 13 November gap.

Remaining: US07 (Gunjan, 3), US20 (Kasam, 3), US29 (Harshita, 8). Saaket has
finished Sprint 1 two days early and will review the other three rather than
take new work, since pulling a Sprint 2 story forward would distort the velocity
figure the next sprint is planned from.

---

## 2026-11-18 (Sprint 1, day 7)

**Gunjan**
- Yesterday: US02 merged by pull request #42
- Today: US07 `is_function_header` — failing tests written in both black-box
  packages and observed failing, `4e1c706`
- Impediments: `.git/config.lock` could not be renamed when `git push -u` tried
  to record the upstream branch. The push itself reached GitHub; only the local
  tracking entry failed. Resolved by deleting the stale lock and setting the
  upstream separately. **`push -u` is now split into `git push` followed by
  `git branch --set-upstream-to` for everyone**, which closes the window where
  another process can hold `.git/config` open

**Kasam**
- Yesterday: US12 merged by pull request #43
- Today: US20 `rule_nesting` — failing tests written in both black-box packages
  and observed failing, `2ec1772`
- Impediments: none. The branch was cut from `main`, which already carried
  `core/rules.py` from Saaket's US19 merge yesterday, so the dependency
  identified at planning never became a block

**Harshita**
- Yesterday: US30 merged by pull request #45
- Today: US29 `score_from_issues` — failing tests written in both black-box
  packages and observed failing, `8c4bc45`
- Impediments: none

**Saaket**
- Yesterday: US19 merged; all three Sprint 1 stories complete
- Today: no story work — Sprint 1 allocation finished. Wrote the README's
  **Known limitations** section, twelve entries, six of them derived from the
  symbolic execution analyses rather than observed. Then corrected one of his
  own entries and recorded a defect found while checking it
- Impediments: none

### A defect found by analysis, not by testing

Checking a claim in the limitations section against `model/thresholds.py` turned
up the following chain:

1. The symbolic execution of `classify_severity` (US26) showed that a limit of 1
   makes the MINOR and MAJOR bands unsatisfiable — `actual <= 1 + floor(1/2)` is
   consumed by INFO, and `actual > 1 and actual < 2` has no integer solution.
2. The inter-procedural analysis of `rule_complexity` (US19) showed that no rule
   can emit INFO, because `actual > limit and actual <= limit` is
   unsatisfiable.
3. Composing them: **at a limit of 1 every finding any rule raises is
   CRITICAL.** Three of the four severity bands are unreachable.
4. `Thresholds.validate` rejects 0 and below, and **permits 1**.

So a user can set, from the menu, precisely the configuration at which the
severity scale collapses, and nothing warns them.

**Every test in the project passes and coverage is 100%.** No black-box test
would find this — each function is correct in isolation. It took reasoning about
path conditions across two members' modules to reach a line of validation code
in a third file that nobody owns.

The validator has **not** been changed. `model/thresholds.py` is shared
scaffolding rather than a graded story, it has its own tests, and the fix is a
one-character change whose justification is three pages of path conditions.
Changing it quietly would discard the only part of it worth anything. It goes to
the Sprint 1 review on Sunday as a finding with a decision attached — tighten
the validator to 2, or warn at 1 and allow it — and the decision will be
recorded in the retrospective either way.

This is the clearest answer the project has so far to "what did the measurement
tell us", and it should lead the sprint review.

### A correction to yesterday's own work

The first version of limitation 2 said `tab_width` was "configurable, defaulting
to 4". Neither half was true: `tab_width` is a required parameter of
`count_leading_spaces`, `Thresholds` does not carry it, and no default exists
anywhere in the source. The entry advised users to set it to 8, which they
cannot do.

Corrected the same day, in `e082e3b`'s successor. Recorded here rather than
silently amended, because the README is the document the markers read first and
a wrong claim in it is worse than a missing one. Adding `tab_width` to
`Thresholds` is now a Sprint 3 candidate.

### Notes from today

**US29 has the only genuinely subtle specification in Sprint 1.** The score is
capped at 40 when three or more critical issues are present, and floored at 0.
The two interact, and the order matters: with ten critical issues the raw score
is `100 - 150 = -50`. A cap written as an assignment — "if critical >= 3 then
score = 40" — returns 40, so ten critical issues would score *better* than five.
The cap has to be a minimum against the running score, applied before the floor.
`(3,0,0,0) == 40` and `(10,0,0,0) == 0` are the only pair of cases that
distinguishes the two readings, and both are in the partition tests Harshita
committed today.

**US20 is deliberately almost identical to US19**, and the last partition test
turns that into evidence: it asserts the two rules produce identical severities
for identical numbers while carrying different codes. That is the test that
fails if either story re-implements the bands instead of delegating to
`classify_severity`. It imports `rule_complexity`, which is Saaket's function —
as a consumer, not a change, and agreed at this stand-up so that ownership is
not in doubt.

**Sprint status at end of day 7:** 9 of 12 stories done, 42 of 56 points.
14 remaining against an ideal of 16.8 — **2.8 points ahead of the line**. The
three stories in progress are worth exactly the 14 that remain, and all three
merge on Friday.

Saaket has finished his Sprint 1 allocation and is not taking a Sprint 2 story
forward: velocity is the figure Sprint 2 gets planned from, and borrowing
against it now would make that forecast worse rather than better. He reviews the
three remaining pull requests on Friday instead, and drafts the sprint review
and retrospective before Sunday.

---

## 2026-11-19 (Sprint 1, day 8)

> Written on 20 November, not on the day. The work itself is in the commit
> history dated the 19th — `bce23cd`, `b6937a7`, `5b7022d` and `0a67f8a` — so
> only this entry was late, not the work. Recorded rather than back-dated.

**Gunjan**
- Yesterday: US07 failing tests committed and observed failing
- Today: US07 `is_function_header` implemented, `bce23cd`
- Impediments: none

**Kasam**
- Yesterday: US20 failing tests committed and observed failing
- Today: US20 `rule_nesting` implemented, `b6937a7`
- Impediments: none

**Harshita**
- Yesterday: US29 failing tests committed and observed failing
- Today: US29 `score_from_issues` implemented, `5b7022d`
- Impediments: none. The cap and the floor interact and the ordering had to be
  reasoned out before the code went in — see the note below

**Saaket**
- Yesterday: wrote the README Known limitations section and recorded the
  validator defect
- Today: no story work, Sprint 1 allocation complete. Prepared the sprint review
  and the retrospective, `0a67f8a`, so that Sunday can inspect the evidence
  rather than spend the meeting gathering it
- Impediments: none

### The cap-before-floor ordering in US29

`score_from_issues` caps the score at 40 when there are three or more critical
issues, and floors it at 0. With ten critical issues the raw score is
`100 - 150 = -50`. A cap written as an assignment — "if critical >= 3 then score
= 40" — returns 40, so **ten critical issues would score better than five**. The
cap has to be a minimum against the running score, applied before the floor.

`(3,0,0,0) -> 40` and `(10,0,0,0) -> 0` is the only pair of inputs that
distinguishes the two readings, and both were already in the failing tests
committed on the 18th. The ordering was settled by the test before the
implementation was written, which is the whole point of committing the test
first.

### A capacity gap found while preparing the retrospective

`cocomo.md` records the team's available capacity as **192 person-hours** across
the project — four members at roughly 8 hours each per week over six weeks. That
figure was written to explain why COCOMO over-estimates. Put next to Sprint 1's
actual hours it says something sharper.

At the observed rate of 1.18 hours per story point:

| Sprint | Points | Hours implied | Available | Hours/person/week needed |
|---|---|---|---|---|
| 1 | 56 | 66.0 actual | 64 | 8.3 |
| 2 | 63 | 74.3 | 64 | 9.3 |
| 3 | 77 | 90.9 | 64 | **11.4** |
| **Total** | **196** | **231** | **192** | |

**Sprint 1 landed almost exactly on the 8-hour assumption** — 66 hours against
64 available — which is the closest thing to a validated planning figure this
project has produced, and it means the 1.18 rate can be trusted for forecasting.

It also means **Sprint 3 needs 42% more hours per person per week than Sprint 1
actually took**, in the two weeks ending 20 December. The total overruns
available capacity by about 39 hours, or 20%.

The sprint totals were never set by capacity. They came out of where the
planning poker round 2 values fell once the per-member balance was fixed —
56 / 63 / 77, rising 38% across the project — and nobody checked that against
hours, because until Sprint 1 closed there was no rate to check it with. There
is now. Three options are set out in the retrospective for Sunday.

**Sprint status at end of day 8:** 9 of 12 stories done, 42 of 56 points. 14
remaining against an ideal of 11.2 — 2.8 behind, with all three remaining
stories at commit 2 of 3 and merging tomorrow.

---

## 2026-11-20 (Sprint 1, day 9 — final working day)

**Gunjan**
- Yesterday: US07 implemented
- Today: US07 white-box, symbolic and concolic cases, `3029ead`; pull request
  #46 reviewed by Kasam and merged. Reviewed and merged Harshita's US29 (#48).
  **Sprint 1 allocation complete — US01, US02, US07, 9 points**
- Hours on US07: 5.0 against a 6 hour budget
- Impediments: none

**Kasam**
- Yesterday: US20 implemented
- Today: US20 white-box, symbolic and concolic cases, `6a33683`; pull request
  #47 reviewed by Saaket and merged. Reviewed and merged Gunjan's US07 (#46).
  **Sprint 1 allocation complete — US10, US12, US20, 13 points**
- Hours on US20: 2.5 against a 6 hour budget — the cheapest story of the sprint
- Impediments: none

**Harshita**
- Yesterday: US29 implemented
- Today: US29 white-box, symbolic and concolic cases, `5ec7e46`; pull request
  #48 reviewed by Gunjan and merged. Reviewed and merged Saaket's… no pull
  request from Saaket this cycle, so the rotation ran Gunjan → Kasam → Saaket →
  Gunjan for the three PRs. **Sprint 1 allocation complete — US28, US30, US29,
  16 points**
- Hours on US29: 9.5 against a 16 hour budget — the most expensive story of the
  sprint
- Impediments: none

**Saaket**
- Yesterday: prepared the review and retrospective
- Today: reviewed and merged Kasam's US20 (#47). Added the two findings from
  today's analyses to the README Known limitations — the vestigial score cap and
  the nesting band collapse, `a3e4af4`. Fourteen entries now, eight of them
  derived from symbolic execution rather than observed
- Impediments: none

### Sprint 1 is complete: 12 of 12 stories, 56 of 56 points

| Member | Stories | Points |
|---|---|---|
| Gunjan | US01, US02, US07 | 9 |
| Kasam | US10, US12, US20 | 13 |
| Saaket | US26, US11, US19 | 18 |
| Harshita | US28, US30, US29 | 16 |
| **Total** | **12** | **56** |

**492 tests passing. 100% statement coverage of all five `core` modules.**
Twelve feature branches on the remote, none deleted. Every story merged through
a reviewed pull request with a merge commit, never a squash, so the three-commit
test-first order survives on every branch.

### Two findings from today, both invisible to the black-box tests

**The score cap is very nearly vestigial.** US29's symbolic analysis shows the
cap can only fire when there are **exactly three** critical issues. `score > 40`
requires `15C + rest < 60`; with `C >= 4` that needs `rest < 0`, which is
impossible for non-negative counts. Four critical issues cost `4 × 15 = 60`,
putting the raw score at exactly 40 — the cap value itself. Above three, the
weighted penalty has already done everything the cap was designed to do.

The black-box tests cannot detect this: they assert the score stays at or below
40 when `critical >= 3`, which holds whether the cap or the weights produced it.

**The nesting severity bands collapse at small limits.** US20's analysis shows
that at a limit of 2 the MAJOR band is **empty** — it needs
`depth > 3 and depth < 4` — and that at the project default of 3, the MINOR and
MAJOR bands hold a single integer each: depth 4 is the only possible MINOR
finding, 5 the only MAJOR, and everything from 6 up is CRITICAL. So **3 is the
smallest limit at which all three reachable bands exist**, which the default
happens to be by luck rather than by analysis.

Both are now in the README. Added to the two found earlier in the sprint — INFO
unreachable through any rule, and every finding CRITICAL at a limit of 1 — that
is four configuration hazards found by reasoning about path conditions, none of
which any test would have surfaced.

### The one uncovered line in the project

`model/thresholds.py` line 43 is the only statement in `core/` or `model/` with
no test exercising it, and it sits inside `Thresholds.validate` — the function
carrying the open defect found on 18 November.

Untested code and a latent defect in the same three lines is the correlation
quality assurance exists to predict, and it is worth saying at the review rather
than hoping nobody notices the 99% next to the 100%.

### Sprint close

Remaining work before Sunday 22 November: tag `v0.1.0`, take the board
screenshot with all twelve stories in Done, and hold the review and
retrospective using the documents prepared on the 19th. Two decisions are queued
and neither has been taken — the EVM baseline, and what to do about
`Thresholds.validate`.

**Sprint status at end of day 9:** **0 points remaining.** Ideal was 5.6, so the
sprint finished one working day ahead of its own burn line, having been 4.4
points behind it a week earlier.

---

## 2026-11-22 (Sprint 1, day 10 — planned review day)

**No meeting held.** Sprint 1 itself finished on schedule — all twelve stories
merged on Friday 20 November and the sprint close was committed the same day,
`722c822`. What slipped was the review and the retrospective, which were held on
Tuesday 24 November instead.

**Sprint 1 final position, unchanged from the 20th:** 12 of 12 stories, 56 of 56
points, 0 remaining against an ideal of 0.0. Velocity 56, nothing carried over.

*Written on 24 November. The gap is visible in the commit history between
`722c822` on the 20th and the next commit on the 24th, so it is recorded rather
than back-dated.*

---

## 2026-11-23 (Sprint 2, day 0 — sprint planning)

**Sprint planning held. Nothing committed.**

The session reviewed the Sprint 2 backlog and agreed it unchanged: 63 points
across 12 stories, three per member, with the sprint goal as drafted. Because
[sprint-2-backlog.md](sprint-2-backlog.md) was written at Sprint 0 and committed
on 11 November in `32ff60c`, confirming it produced no edit and therefore no
commit.

**That is a gap in the evidence trail, and it is the process observation from
today.** A meeting that changes nothing leaves no trace in the repository, so
from the Sprint 3 planning session onward the team commits a short confirmation
note at planning — even when the backlog is agreed unchanged — so that the
session is evidenced rather than merely asserted. CMMI Project Planning expects
the plan to be reviewed and agreed; a review with no artifact is hard to
demonstrate.

### The backlog schedules story work on the planning day, and it should not

Four stories carry a start date of 23 November in the backlog — US04 (Gunjan),
US14 (Kasam), US22 (Saaket), US31 (Harshita). None of them started.

That is a defect in the plan rather than a slip by the team. **Sprint 1 did not
work that way**: its backlog starts US01 on 10 November, day 1, and the burndown
records Monday 9 November as "sprint planning" with no story work at all. No
sprint in this project has begun story work on its planning day, and Sprint 2's
dates assume it will.

The dates were drafted at Sprint 0, two weeks before the sprint, and the
off-by-one was not noticed until the stand-up on 24 November.

**The backlog dates are deliberately not edited.** They are the baseline, and
re-cutting them to match what happened would erase the variance — the same
argument applied to the EVM baseline at yesterday's retrospective. Sprint 2
therefore runs one working day later than the backlog states throughout, and
that is recorded here and in a note added to the backlog itself.

### What it costs

Each member has **exactly one spare working day** across Sprint 2, and it sits
*inside* their third story rather than between stories:

| Member | Stories and planned days | Spare |
|---|---|---|
| Gunjan | US04 3 days, US03 3, US08 4 | 1 |
| Kasam | US14 2, US13 3, US17 5 | 1 |
| Saaket | US22 2, US21 4, US23 4 | 2 |
| Harshita | US31 3, US33 3, US34 4 | 1 |

Three commits per story over nine working days is nine commits in nine days.
**Starting on day 1 consumes the whole buffer.** The sprint still fits — the
last merges land on Friday 4 December as planned — but a second lost day pushes
a story past the sprint boundary, costing its points from velocity under the
0/100 rule.

Saturday 5 December is the only remaining slack in the sprint.

*Written on 24 November, the day after the session.*

---

## 2026-11-24 (Sprint 2, day 1)

### Sprint 1 review and retrospective, held today

Two days later than planned. Both documents had been prepared on 19 November, so
the meetings inspected evidence rather than gathering it. **Three decisions were
taken, and all three are recorded in
[sprint-1-retrospective.md](sprint-1-retrospective.md) section 5.**

**1. The EVM baseline is held at 392 hours, not re-cut.** CPI is 1.70 and the
2 h/point rate is wrong by roughly 70%, but a baseline is frozen by definition —
re-cutting it mid-project means Sprint 1 is measured against one baseline and
Sprint 2 against another, and the variance between sprints stops meaning
anything. `EAC = BAC / CPI` already gives 231 hours without a figure being
edited. **1.2 h/point is adopted for forward planning of Sprints 2 and 3 only.**

**2. `Thresholds.validate` will be tightened to reject limits below 2.** Owner
Saaket, during Sprint 2. There is no CLI yet to put a warning in, nothing is
lost by forbidding a configuration no user wants, and the justification goes in
the commit message rather than only in a one-character diff. It is a defect fix,
not a user story, and its points do not count toward velocity.

**3. Capacity: no stories moved, a measurable trigger set instead.** The project
needs about 231 hours against 192 assumed available, and Sprint 3 as committed
needs 11.4 hours per person per week in the fortnight before Christmas.

> At the Sprint 2 review on 6 December, Sprint 2's actual hours are compared
> against **80**. At or under, with all 63 points delivered, Sprint 3 stands and
> the 8 h/person/week assumption in `cocomo.md` is revised upward. Over 80, or
> with points carried over, the COULD-priority stories come out of Sprint 3 into
> the hardening week.

Rebalancing was rejected because moving points between Sprints 2 and 3 flattens
the profile but leaves the total unchanged, and would re-cut the PV milestones
days after deciding to hold the baseline. Cutting scope was rejected because the
192-hour figure is an assumption written to explain COCOMO's over-estimate, not
a measurement — Sprint 1 ran at 8.3 hours per person per week, and whether 10 is
sustainable is exactly what Sprint 2 will answer.

**The Sprint 2 action**, owned by Gunjan: at planning, name for each story the
merged function it most resembles and let that inform the estimate. Checked at
the Sprint 2 retrospective by comparing the hours-per-point spread *within* each
point value against Sprint 1's — where the three-point stories ranged 2.5 to 5.0
hours, a factor of two.

`v0.1.0` tagged on `722c822`, and the board screenshot taken with all twelve
stories in Done and the four poker point corrections applied.

### Sprint 2 begins — 63 points, 12 stories

> **The rule set is complete and a review can be written to and read back from
> the history file.**

| Member | Stories | Points |
|---|---|---|
| Gunjan | US03, US04, US08 | 11 |
| Kasam | US13, US14, US17 | 18 |
| Saaket | US21, US22, US23 | 13 |
| Harshita | US31, US33, US34 | 21 |

**Gunjan**
- Since Friday: US07 merged, Sprint 1 complete
- Today: US04 `comment_ratio_percent` — failing tests written in both black-box
  packages and observed failing. One day later than the backlog date of 23 Nov
- Impediments: none

**Kasam**
- Since Friday: US20 merged, Sprint 1 complete
- Today: US14 `parameter_count_rating` — failing tests in both black-box
  packages, observed failing
- Impediments: none

**Saaket**
- Since Friday: the two derived limitations committed
- Today: US22 `rule_params` — failing tests in both black-box packages, observed
  failing. The third rule in `core/rules.py` and the third to use the shape US19
  established
- Impediments: none. The `Thresholds.validate` fix agreed at today's
  retrospective is his, and is scheduled after US22 merges rather than
  interleaved with it, so the defect fix has its own commit and its own
  justification

**Harshita**
- Since Friday: US29 merged, Sprint 1 complete
- Today: US31 `compare_scores` — failing tests in both black-box packages,
  observed failing
- Impediments: none. **Harshita carries 21 of Sprint 2's 63 points**, the
  heaviest single-member load of the project so far, against Gunjan's 11. Flagged
  at planning; no reallocation was made because the stories are within her slice
  and moving one would cross a member boundary that the individual marks depend
  on. Watched rather than acted on

### Note on the estimation action, applied today

The Sprint 2 action was applied at this stand-up rather than waiting for the
next planning session. For each story started today, the merged function it most
resembles:

| Story | Most resembles | Expectation |
|---|---|---|
| US04 `comment_ratio_percent` | US02 `count_leading_spaces` — arithmetic over a counted quantity | cheaper than US02's 5.0 h, since the loop pattern is settled |
| US14 `parameter_count_rating` | US30 `grade_band` — a banding function with thresholds | close to US30's 3.5 h |
| US22 `rule_params` | US20 `rule_nesting` — the same rule shape again | at or below US20's 2.5 h, the cheapest story so far |
| US31 `compare_scores` | nothing merged yet — first story to classify a *change* rather than a value | expect high, like US29's 9.5 h |

Recorded now so that the comparison at the Sprint 2 retrospective is against a
prediction rather than a memory.

### The Sprint 2 commit schedule, agreed at this stand-up

Nine commits per member over nine working days, in three three-day cycles, with
every member merging on the same day:

| Day | Date | Gunjan | Kasam | Saaket | Harshita |
|---|---|---|---|---|---|
| 1 | Tue 24 Nov | US04 c1 | US14 c1 | US22 c1 | US31 c1 |
| 2 | Wed 25 Nov | US04 c2 | US14 c2 | US22 c2 | US31 c2 |
| 3 | Thu 26 Nov | US04 c3 → merge | US14 c3 → merge | US22 c3 → merge | US31 c3 → merge |
| 4 | Fri 27 Nov | US03 c1 | US13 c1 | US21 c1 · **validate fix** | US33 c1 |
| 5 | Mon 30 Nov | US03 c2 | US13 c2 | US21 c2 | US33 c2 |
| 6 | Tue 1 Dec | US03 c3 → merge | US13 c3 → merge | US21 c3 → merge | US33 c3 → merge |
| 7 | Wed 2 Dec | US08 c1 | US17 c1 | US23 c1 | US34 c1 |
| 8 | Thu 3 Dec | US08 c2 | US17 c2 | US23 c2 | US34 c2 |
| 9 | Fri 4 Dec | US08 c3 → merge | US17 c3 → merge | US23 c3 → merge | US34 c3 → merge |
| — | Sat 5 Dec | *the only remaining buffer* | | | |
| 10 | Sun 6 Dec | sprint review and retrospective, tag `v0.2.0` | | | |

Expected remaining points: **44** after day 3, **26** after day 6, **0** after
day 9. Flat between merges, because the 0/100 rule pays nothing until a story
closes.

The uniform three-day cycle also fixes a second problem in the backlog dates:
US14 and US22 were each allocated **two** working days for three commits, which
would have forced two commits into one day regardless of when the sprint
started.

Saaket carries two commits on Friday 27 November — US21 c1 and the
`Thresholds.validate` fix agreed at yesterday's retrospective. The fix is
scheduled after US22 merges so that it gets its own commit and its own
justification in the message rather than being folded into story work.

**Sprint 2 status at end of day 1:** 0 of 12 stories done, 0 of 63 points. 63
remaining against an ideal of 56.7 — 6.3 points behind, which is the arithmetic
consequence of the ideal line assuming work closes on day 1 when the smallest
story is worth 3 points and needs three commits to close.

---

## 2026-11-25 (Sprint 2, day 2)

### Implementations written. No story closed, so the burndown does not move.

Commit 2 of three for all four stories in flight: the failing tests from
yesterday now pass.

**Two of the four created a new module**, which is the first time two have
landed on one day:

| Member | Story | Module | New? |
|---|---|---|---|
| Gunjan | US04 `comment_ratio_percent` | `core/line_metrics.py` | **new** |
| Kasam | US14 `parameter_count_rating` | `core/complexity.py` | appended |
| Saaket | US22 `rule_params` | `core/rules.py` | appended |
| Harshita | US31 `compare_scores` | `core/history.py` | **new** |

`core/line_metrics.py` exists so that `core/scanner.py` stays the only module
that reads characters; everything in it consumes the integers the scanner hands
back, which is what keeps it analysable by hand.
`core/history.py` takes scores rather than reports, so it never touches a file —
reading and writing the history belongs to US33 and US34 later this sprint.

**Sprint 2 status at end of day 2:** 0 of 12 stories done, 0 of 63 points. 63
remaining against an ideal of 50.4 — 12.6 points behind, and the gap is the
0/100 rule rather than a slip. Four stories are two thirds complete and worth
nothing until they merge tomorrow.

### Stand-up

**Gunjan**
- Since yesterday: US04 implementation. The empty-file case returns 0 rather
  than raising `ZeroDivisionError`, and the percentage is floored rather than
  rounded so that a reported figure never overstates the documentation present
- Today: US04 commit 3 tomorrow — white-box, symbolic and concolic
- Impediments: none

**Kasam**
- Since yesterday: US14 implementation. Three bands relative to the configured
  limit rather than fixed numbers, so the rating means the same thing whatever
  limit a project sets
- Today: US14 commit 3 tomorrow
- Impediments: none

**Saaket**
- Since yesterday: US22 implementation, the third rule in `core/rules.py` and
  the third to use the shape US19 established. The docstring now states that
  shape as a contract — validate, treat the limit as inclusive, return None
  rather than an INFO issue, carry a code and decide nothing about severity —
  so that a fourth rule has something to conform to
- Today: US22 commit 3 tomorrow. The `Thresholds.validate` fix is scheduled
  after US22 merges rather than interleaved with it, so it gets its own commit
  and its own justification
- Impediments: none

**Harshita**
- Since yesterday: US31 implementation. The difference carries its sign the
  whole way through instead of banding `abs(after - before)` and attaching the
  direction afterwards, so a gain and a loss of the same size take different
  branches rather than the same branch with a label on it
- Today: US31 commit 3 tomorrow
- Impediments: none

---

## 2026-11-26 (Sprint 2, day 3)

### Four stories merged. 19 points closed, the first points of Sprint 2.

| Member | Story | Points | PR |
|---|---|---|---|
| Gunjan | US04 `comment_ratio_percent` | 3 | #49 |
| Kasam | US14 `parameter_count_rating` | 5 | #50 |
| Saaket | US22 `rule_params` | 3 | #51 |
| Harshita | US31 `compare_scores` | 8 | #52 |

**Sprint 2 status at end of day 3:** 4 of 12 stories done, 19 of 63 points. 44
remaining against an ideal of 44.1 — **on the ideal line for the first time this
sprint**, and the first time any sprint in this project has been level on the
burndown. Sprint 1 ran behind the ideal from day 1 to day 9 and only met it at
the close.

That is a consequence of the three-day commit cycle agreed at Tuesday's
stand-up rather than of working faster: four stories closing on the same day
moves the actual line in one 19-point step, and the step happens to land where
the ideal line is. It will diverge again tomorrow and meet the ideal again on
day 6. **The flat-then-step shape is the 0/100 rule, not a reporting error**,
and the burndown note records it so that the chart in the report does not need
explaining in the video.

The four stories added **128 white-box tests** between them across the three
techniques, on top of the black-box cases committed on days 1 and 2. The full
suite on main is now **725 tests, all passing**, with `core/` at 100% statement
coverage - 199 statements across seven modules, none missed.

### Two findings from today's symbolic work, and one of them changes tomorrow

**1. The `Thresholds.validate` fix agreed at the retrospective rejects one
limit too few.** Saaket's inter-procedural analysis of `rule_params` solved the
severity band expressions for small limits:

| limit | MINOR | MAJOR | CRITICAL | reachable severities |
|---|---|---|---|---|
| 1 | `{ }` | `{ }` | `{2, …}` | CRITICAL only |
| 2 | `{3}` | `{ }` | `{4, …}` | MINOR, CRITICAL |
| 3 | `{4}` | `{5}` | `{6, …}` | all three |

The retrospective agreed on Tuesday to **reject limits below 2**. At a limit of
2 the MAJOR band is still empty by construction, so the agreed fix leaves the
defect in place for one configuration. **The smallest sound limit is 3.**

> **Decision needed at tomorrow's stand-up, before the fix is written.** The
> argument against simply changing 2 to 3 is that a limit of 2 is a legitimate
> setting for a nesting depth — a project insisting on at most two levels of
> indentation is strict, not misconfigured — and refusing it to keep a band
> non-empty fixes a reporting artefact by rejecting a reasonable configuration.
> The alternative is to change the banding arithmetic in `classify_severity`,
> which touches every rule and every existing test and is not a Sprint 2 job.
> Owner Saaket either way; the fix is still scheduled for tomorrow.

Recorded as a finding rather than silently applied, because the retrospective
took a decision on evidence that was incomplete and the correction belongs in
the same log as the decision.

**2. `parameter_count_rating` and `classify_severity` disagree at exactly twice
the limit, for every limit.** Kasam's analysis substituted `P = 2L` into both
and found the count is simultaneously `MANY` — the kindest over-limit rating —
and `CRITICAL`. At the default limit of 4 that is an eight-parameter signature.
The whole `MANY` band spans all three reachable severities.

Neither function is wrong against its own documented contract; they are two
independent gradings of one measurement, and **a report showing both would
appear to contradict itself for one parameter count in every configuration.**

Deferred to the Sprint 2 review on 6 December rather than acted on, because the
cheap fix is not free: changing b4 to `param_count < 2 * limit` aligns the
boundaries and shrinks the `MANY` band to `limit - 1` values, which empties it
at a limit of 1 and recreates in `complexity.py` exactly the collapse that
`severity.py` already has. The honest options are to drop the rating from the
report or to accept the overlap and document it.

### What the three techniques each contributed today

Worth recording once while four examples are fresh, because the report needs
the comparison and the stand-up is where the evidence is:

| | Found today |
|---|---|
| Branch coverage | the leaf counts, and in US31 the first case where branch and condition coverage differ — 7 tests against an honest 11 |
| Symbolic execution | **every finding above.** All four came from solving path conditions, none from running anything |
| Concolic testing | the walks, and in each case an explicit statement of what path exploration structurally cannot reach |

The concolic walks were unanimous on their own limitation. US04's findings all
sit *inside* one arithmetic path; US14's and US22's all depend on the
configured limit, and a different limit is a different band width rather than a
different path; US31's walk reached 7 of 9 condition-paths and **cannot** reach
the other two, because asking for them means asking for a second input to a
path already covered. In all four cases the walk reported 100% path coverage.

**That is the single clearest result of the sprint so far**, and it is the
answer to the obvious question about why three techniques are applied to every
function instead of one.

### Stand-up

**Gunjan**
- Since yesterday: US04 commit 3 — branch coverage, symbolic and concolic for
  `comment_ratio_percent`, plus the US04 section of the symbolic write-up.
  Merged in #49
- Today: US04 closed. US03 `depth_from_indent` starts tomorrow
- Impediments: none

**Kasam**
- Since yesterday: US14 commit 3 and merge #50. The cross-module finding above
- Today: US14 closed. US13 `nesting_penalty` starts tomorrow
- Impediments: none

**Saaket**
- Since yesterday: US22 commit 3 and merge #51. The third rule of the shape, and
  the first inter-procedural analysis to treat the shape as a contract — nine
  infeasible leaves identified across the three rules, and INFO proved
  unreachable through any rule rather than observed to be
- Today: US22 closed. US21 `rule_length` starts tomorrow, **and the
  `Thresholds.validate` fix**, pending the decision above
- Impediments: the decision above blocks the exact constant, not the fix

**Harshita**
- Since yesterday: US31 commit 3 and merge #52. The project's first compound
  decision, and with it the first place condition coverage is a different
  number from branch coverage
- Today: US31 closed — 8 points, the largest single story closed in the project
  so far. US33 `serialise_report` starts tomorrow
- Impediments: none. Still carries 21 of Sprint 2's 63 points; 13 remain after
  today against Gunjan's 8, so the imbalance narrows rather than widens

---

## 2026-11-27 (Sprint 2, day 4)

### Cycle 2 opens. Four commit-1s, and the defect fix closes the last uncovered line in the project.

Nothing merged, so **44 points remain against an ideal of 37.8** - 6.2 behind,
which is the 0/100 rule rather than a slip. Four stories are a third complete.

| Member | Story | Points | Module |
|---|---|---|---|
| Gunjan | US03 `depth_from_indent` | 3 | `core/line_metrics.py` |
| Kasam | US13 `nesting_penalty` | 5 | `core/complexity.py` |
| Saaket | US21 `rule_length` | 5 | `core/rules.py` |
| Harshita | US33 `serialise_report` | 5 | `core/storage.py` [corrected 30 Nov - this entry said `core/history.py`, which the day-5 entry explains] |

Eight failing black-box test files committed, all observed failing on
`ImportError` for the function that does not exist yet.

### The `Thresholds.validate` decision, taken today

The retrospective on 24 November agreed to **reject severity limits below 2**.
Saaket's US22 analysis then showed that a limit of 2 still produces an empty
MAJOR band, and that **3** is the smallest sound limit. Harshita argued in her
review of #51 against raising the floor again. **Her position was adopted.**

> **Decision.** The floor stays at **2**, as the retrospective agreed. A limit
> of 2 is a legitimate strict setting - a project insisting on at most two
> levels of nesting is not misconfigured - and refusing it to keep a band
> non-empty would trade a real capability for a cosmetic one. The limitation is
> **reported instead of forbidden**: `core.severity.reachable_severities(limit)`
> returns which severities a rule can actually emit at a given limit, so a
> configuration that empties a band can be surfaced to the person who chose it.

Two things came out of writing the fix that the decision had not anticipated.

**The floor must not apply to every threshold.** `comment_ratio_min` is in
`Thresholds.NAMES` but is a minimum *percentage* compared directly, never passed
to `classify_severity` and never banded. A single floor across all seven names
would have refused `comment_ratio_min = 1` - a project asking for at least 1%
comments, which is a sensible request. The fix therefore carries a new
`SEVERITY_LIMITS` tuple naming the six thresholds the floor applies to, and is
seven lines rather than the one character the retrospective imagined.

**`reachable_severities` asks `classify_severity` rather than restating the
bands.** It loops the measurement from `limit + 1` to `2 * limit` and collects
what comes back. US22 found that three independent copies of one banding
decision is already one risk too many; a fourth copy inside a function whose
whole purpose is to describe the bands would have been the worst place to put
it. If the banding arithmetic ever changes, this function changes with it rather
than silently disagreeing.

### A Sprint 0 test had encoded the defect

`tests/test_model.py` asserted `validate("complexity_limit", 1) is True`. That
line was written at Sprint 0, passed for three weeks, and was **asserting the
bug**. It is corrected rather than deleted, so the change is visible in the
diff, with a comment saying why.

Worth recording because it is the clearest instance in the project of a test
passing while being wrong. Coverage was 100% on that function the whole time;
every branch ran; the assertion simply described behaviour nobody had analysed
yet. **The defect was found by symbolic execution and could not have been found
by adding tests**, because the tests agreed with the code.

### `model/thresholds.py` reaches 100%

Line 43 of `model/thresholds.py` - inside `validate` - had been **the only
uncovered line in the project** since Sprint 1, and it sat in the same function
as the defect. The fix and its twenty new tests closed it.

The suite is now **745 tests, all passing**, with `core/` and `model/` both at
100% statement coverage.

### Stand-up

**Gunjan**
- Since yesterday: US04 merged in #49. US03 `depth_from_indent` - failing tests
  in both black-box packages, observed failing
- Today: US03 implementation tomorrow
- Impediments: none

**Kasam**
- Since yesterday: US14 merged in #50. US13 `nesting_penalty` - failing tests in
  both black-box packages, observed failing. The penalty is charged per level
  past the limit and capped at 25, so that a function six levels deep costs more
  than one four levels deep - which the severity bands cannot express, because
  both land in the same band at most limits
- Today: US13 implementation tomorrow
- Impediments: none

**Saaket**
- Since yesterday: US22 merged in #51. US21 `rule_length` - failing tests in
  both black-box packages, observed failing. The fourth rule of the shape, so
  the black-box suite now asserts all four band identically for identical
  numbers while carrying four distinct codes. **The `Thresholds.validate` fix
  committed separately**, with its own justification, no story points, and not
  counted toward velocity
- Today: US21 implementation tomorrow
- Impediments: none

**Harshita**
- Since yesterday: US31 merged in #52. US33 `serialise_report` - failing tests in
  both black-box packages, observed failing. The storage format is settled:
  tagged pipe-delimited lines, `REPORT` then one `FUNC` per record then one
  `ISSUE` per issue
- Today: US33 implementation tomorrow
- Impediments: none. **The format has no escaping**, so a `|` inside an issue
  message would produce a line US34 cannot parse. No message this project
  generates can contain one - every message is built by a `rule_*` function from
  a measurement and a limit - and the black-box suite asserts that rather than
  assuming it. The note for whoever writes US25 `rule_duplication` is that a
  message formatted from a *function name* would break the format

### Why the round-trip test is not written yet

US33 serialises and US34 parses, and the property that matters is that parsing
the output reconstructs the report. US34 starts on 2 December, so the invariant
cannot be asserted today. The random-based suite says so explicitly and checks
everything a parser would need instead - stable field counts per tag, no stray
delimiters, every value recoverable as text. **The round-trip test is the first
thing US34's suite should contain**, and it is recorded here so that it is
written as a requirement rather than remembered as an afterthought.

---

## 2026-11-30 (Sprint 2, day 5)

### Four implementations written. No story closed, so the burndown does not move.

All four cycle-2 functions implemented against the tests written on day 4:
`depth_from_indent`, `nesting_penalty`, `rule_length` and `serialise_report`.
Every suite passes on its own branch — 25, 28, 31 and 31 tests respectively,
with the full suite green on all four branches and no regressions anywhere.

Nothing merged, so under the 0/100 rule the sprint earns nothing today. The
burndown stays at 44 points remaining against an ideal of 31.5, which is the
same shape day 2 had before four stories closed together on day 3.

### `serialise_report` was in the wrong module, and the backlog said so

The day-4 tests imported it from `core/history.py`. `scripts/stories.tsv` has
always placed it in `core/storage.py`, and `core/history.py`'s own module
docstring — written at US31, before this story started — says that reading and
writing `reviews.dat` belongs to `core/storage.py`. The tests were wrong against
two independent records of the intended design, and nothing caught it on day 4
because an import that resolves is an import that passes.

`core/storage.py` now exists and owns the text format: US33 `serialise_report`
today, US34 `parse_record_line` on 2 December, US36 `save_review` and
`load_history` in Sprint 3. `core/history.py` keeps the functions that reason
*about* a history — `compare_scores`, and later `trend_direction` and
`history_statistics` — and never touches a file.

**The split is worth stating because it is a testability decision, not a
filing one.** Everything that can fail because of a malformed file is now in one
module, and everything that takes integers and cannot fail is in the other. US34
has to reject a corrupt line without destroying a history; keeping that beside
the trend arithmetic would have made the trend functions harder to test than
they need to be.

Caught on day 5 rather than day 4, which cost two import lines. Caught after
US34 had been written against `core.history` it would have cost a story.

### The comparison in `nesting_penalty` that no test can see

The cap is applied with `charged > NESTING_PENALTY_CAP`, not `>=`. **Both
operators return the same number for every possible input**, because the only
value that distinguishes them is exactly 25, and 25 is what the uncapped
arithmetic produces at five levels over.

It still matters. With `>`, five levels over returns 25 from the arithmetic and
six levels over returns it from the cap — two inputs, two branches, one value.
With `>=`, the cap branch would absorb a case that is not an overshoot, and the
branch counts in tomorrow's coverage report would shift without any test
changing. The black-box suite records that it cannot tell the two apart
(`test_r5_and_r6_are_indistinguishable_from_the_result`) rather than merging the
partitions, and tomorrow's white-box commit is where the distinction becomes
observable.

This is the second time in two days that a decision invisible to black-box
testing has turned out to matter. The first was `Thresholds.validate` on day 4,
where a test had asserted the defect for three weeks.

### Flooring is now a project convention, not a per-story choice

`depth_from_indent` floors a partial indentation level down, for the same reason
`comment_ratio_percent` floors its percentage: a derived measure must never
overstate what it measured. Depth feeds `rule_nesting`, so rounding 6 spaces up
to depth 2 under a 4-space convention would let a hand-aligned continuation line
raise a nesting finding against code that is not nested.

Under-reporting risks missing a finding; over-reporting invents one. **An
invented finding is the worse failure** — it costs a reviewer's time and
credibility, where a missed one merely saves none. Three functions now floor on
that argument, and it should be written into the report as a design principle
rather than restated in each docstring.

### The integration layer is not in the backlog

Raised today because it affects the 6 December review and not this sprint.

All 36 stories are leaf functions in `core/` modules. There is no story, and
therefore no estimate, no points and no sprint slot, for the CLI menu, for an
orchestrator that runs scan → rules → scoring → report, or for formatting a
report for a user. `main.py` prints its banner and returns, and its own comment
points at "the CLI user story (plan Task 9)", which is not in the backlog.
`cli/` contains one empty `__init__.py`.

196 points of backlog, all of it computation. The brief asks for a working tool
and the layer that makes it one is unbudgeted. `scan_file` (US09, 8 points,
Sprint 3) is the keystone — until it exists, the scanner's three functions have
nothing driving them and every function downstream is waiting on records nobody
produces.

**This is a scope finding, not a slip**, and it belongs on the 6 December review
agenda as a deliberate backlog change rather than something discovered in the
last week of Sprint 3. Sprint 3 holds 77 points against 48 of measured capacity,
which is the number the decision has to be made against.

### Stand-up

**Gunjan**
- Since yesterday: US03 `depth_from_indent` implemented, 25 tests passing.
  Flooring follows US04's argument, which is now a third instance and worth
  promoting to a stated convention
- Today: US03 white-box, symbolic and concolic cases; merge tomorrow
- Impediments: none. Raised the unbudgeted integration layer for the 6 December
  review — `scan_file` is mine in Sprint 3 and is the keystone for all of it

**Kasam**
- Since yesterday: US13 `nesting_penalty` implemented, 28 tests passing. The cap
  uses a strict `>` so that five levels over returns 25 from the arithmetic and
  six returns it from the cap; both operators give identical results for every
  input, and only the branch counts differ
- Today: US13 white-box cases, where that distinction becomes observable
- Impediments: none

**Saaket**
- Since yesterday: US21 `rule_length` implemented, 31 tests passing. The fourth
  rule of the shape and it adds nothing to it, which is the point — the test
  that matters for this story lives in the cross-rule assertion, not in the
  story
- Today: US21 white-box cases. The `Thresholds.validate` fix is awaiting review
  on `fix/ssl21-thresholds-validate-floor` and should merge before US21, since
  US21's tests exercise limits at the new floor
- Impediments: none

**Harshita**
- Since yesterday: US33 `serialise_report` implemented in `core/storage.py`,
  31 tests passing. The module was wrong in the day-4 tests and right in the
  backlog; corrected today, before US34 could be written against the wrong
  import
- Today: US33 white-box cases
- Impediments: none. US34 starts 2 December and opens with the round-trip test,
  which is the invariant day 4 recorded as unassertable

---

## 2026-12-01 (Sprint 2, day 6)

### Cycle 2 closed. 18 points, and the whole runtime reaches 100% coverage.

Four stories merged in rotation — PRs #54 to #57 — closing US03, US13, US21 and
US33. **37 of Sprint 2's 63 points are now closed and 26 remain against an
ideal of 25.2**, level with the burn line for the second time this sprint.

| Member | Story | Points | Module | Merged by |
|---|---|---|---|---|
| Gunjan | US03 `depth_from_indent` | 3 | `core/line_metrics.py` | Kasam, #54 |
| Kasam | US13 `nesting_penalty` | 5 | `core/complexity.py` | Saaket, #55 |
| Saaket | US21 `rule_length` | 5 | `core/rules.py` | Harshita, #56 |
| Harshita | US33 `serialise_report` | 5 | `core/storage.py` | Gunjan, #57 |

Commit 3 added twelve white-box files — branch coverage, symbolic execution and
a concolic walk per story — plus a section in each member's
`docs/symbolic/` write-up. **The suite went from 745 to 994 tests**, and
`core/` and `model/` together reach **315 statements at 100%, every file**.

The 100% figure is worth stating precisely, because it is easy to overclaim.
It is statement coverage of the runtime packages, reached mid-sprint with a
commit history showing when each line was first covered, not reconstructed at
the end. It is **not** a claim that the functions are correct: US33's analysis
below is a case where every statement runs and the technique still cannot see
what the function is for.

### Four findings, and the pattern across them

Every one of today's four analyses found something a test written from the
specification could not have found. They are not the same kind of finding.

**US21 — the number of feasible paths depends on an input value.** Inlining
`classify_severity` gives nine leaves. MINOR needs an integer in
`(L, L + L//2]`, which requires `L >= 2`; MAJOR needs one in
`(L + L//2, 2L)`, which requires `L >= 3`. So:

| limit | feasible severities | feasible paths |
|---|---|---|
| 1 | CRITICAL only | 4 |
| 2 | MINOR, CRITICAL | 5 |
| 3+ | all three | 6 |

A structurally identical program has four, five or six feasible paths depending
on one argument. **A concolic walk seeded with `limit = 1` would explore four
paths, terminate, and report complete coverage of a four-path program** — and
no coverage figure computed from it would look deficient.

This is the same gap yesterday's `validate` fix reports at runtime, derived
independently from the band inequalities rather than from the retrospective's
argument. Two routes to the same fact in two days is the strongest evidence
this project has that the symbolic work is doing something the tests cannot.

**US13 — an operator choice invisible to every possible black-box test.**
`charged > CAP` and `charged >= CAP` return the identical number for every input
in the domain; verified by running both side by side over limits 1–14 and depths
0–59. What differs is which leaf claims `depth - limit == 5`. **No mutation of
that operator would be caught by any assertion on output.**

The walk also produced the one boundary a solver derived rather than confirmed:
the source says 25, the input where behaviour changes is `limit + 6`, and the
negation found the second from the first.

**US03 — the same hazard as US04, with the opposite freedom.** Both guard a
division. US04's `counted == 0` is interchangeable with `<= 0`, because its
earlier validations make the alternative unsatisfiable. US03's
`spaces_per_level < 1` is not: substituting `== 0` lets `(8, -2)` reach the
division and return depth −4, which `rule_nesting` would silently accept as
acceptable. **A guard cannot be judged apart from the path condition above it**,
and the pair is the clearest demonstration of it in the project.

**US33 — branch coverage and path coverage come apart.** The concolic walk
reaches every branch in six steps and only six of the ten bounded paths. The
four it misses differ from visited leaves in *both* loop counts, and no sequence
of single-branch negations can reach them. Path coverage there is complete by
enumeration, not by walk — so **the two techniques are not substitutes even for
coverage**, which is a sharper statement than the usual one about them finding
different defects.

### Flooring is now a project convention

Three functions floor a derived measure on the same argument:
`comment_ratio_percent`, the `classify_severity` bands, and today's
`depth_from_indent`. The argument is that a derived measure must never overstate
what it measured, because over-reporting invents a finding while under-reporting
merely misses one, and an invented finding costs a reviewer's credibility.

US03 quantified it: at a 4-space convention, flooring and rounding disagree for
**half of all widths**. That moves the convention from a defensible preference
to a decision that changes the answer most of the time, and it should be stated
once in the report rather than restated in each docstring.

### What `k = 2` bought, and what it did not

US33 is the first loop since US02 and the first where the unrolling bound is
honoured as a convention rather than a necessity. Neither loop body carries
state — no accumulator, no comparison with a previous element, no index
arithmetic — so iteration *j* behaves independently of *j*, and nothing emerges
at `k = 3` that `k = 2` does not show. Proved by serialising each record alone
and in a batch and asserting the lines are identical.

Contrast US02 `count_leading_spaces`, where the loop maintained a running column
count and `k = 1` would have missed the interaction. **Reporting "100% path
coverage at k = 2" without that argument would overstate what the bound
bought**, and the write-up says so.

### Cycle 3 opens tomorrow, and it is the heavy one

The last four Sprint 2 stories are **26 points against cycle 2's 18**, and the
character of the work changes:

| Member | Story | Points | Why it is not more of the same |
|---|---|---|---|
| Gunjan | US08 `count_parameters` | 5 | the last scanner piece before `scan_file` |
| Kasam | US17 `duplicate_block_score` | 8 | the first function comparing across blocks rather than measuring one |
| Saaket | US23 `rule_comment_ratio` | 5 | the first rule on a *minimum* rather than a maximum |
| Harshita | US34 `parse_record_line` | 8 | must reject a corrupt line without destroying a history |

Three working days remain — 2, 3 and 4 December — and the sprint closes on day
9 as Sprint 1 did. **There is no slack.** Sprint 1 absorbed a completely lost
day and still finished early, but that sprint averaged three points a story;
cycle 3 averages 6.5.

**US23 is the one to watch for a surprise.** Every rule so far fires when a
measurement exceeds a limit. `comment_ratio_min` is a floor, so the comparison
inverts, and `comment_ratio_min` is also the one threshold the `validate` fix
deliberately exempted from the severity floor — because it is compared directly
and never banded. Whether `rule_comment_ratio` can use `classify_severity` at
all is an open question, and if it cannot, the four-rule shape stops being
universal in its fifth instance.

### US34 opens with the round-trip test

Recorded on day 4 as an invariant that could not be asserted, and repeated here
because tomorrow is when it becomes writable. `serialise_report` produces lines;
`parse_record_line` consumes them; the property that matters is that parsing the
output reconstructs the report.

**It is the first thing US34's random suite should contain**, and the precondition
is already documented: `join` is invertible by `split` if and only if no field
contains the delimiter, which holds today only because every message is built by
a `rule_*` function from two integers. The guarantee lives three modules from the
format that depends on it.

### Stand-up

**Gunjan**
- Since yesterday: US03 merged in #54. 53 tests, `core/line_metrics.py` at 100%.
  Reviewed and merged Harshita's US33
- Tomorrow: US08 `count_parameters` — failing tests in both black-box packages,
  opening cycle 3
- Impediments: none. US08 is the last piece `scan_file` needs, and `scan_file`
  is the keystone for Task 9, which still has no story and no sprint slot

**Kasam**
- Since yesterday: US13 merged in #55. 61 tests, `core/complexity.py` at 100%.
  The cap operator is pinned as equivalent over the whole domain, so a future
  reader does not have to re-derive why it is `>` and not `>=`. Reviewed and
  merged Gunjan's US03
- Tomorrow: US17 `duplicate_block_score` — failing tests
- Impediments: none flagged, but US17 is the first function that has to compare
  one block of lines against another rather than measure a single thing, so the
  black-box partitions will not follow the shape of the previous eight

**Saaket**
- Since yesterday: US21 merged in #56. 69 tests, `core/rules.py` at 100%. The
  symbolic analysis derived the small-limit band collapse from the inequalities,
  independently of the retrospective argument that produced yesterday's fix.
  Reviewed and merged Kasam's US13
- Tomorrow: US23 `rule_comment_ratio` — failing tests
- Impediments: none yet. US23 compares against a minimum, so the rule shape may
  not transfer and `classify_severity` may not apply; raising it today rather
  than discovering it in the implementation

**Harshita**
- Since yesterday: US33 merged in #57 from `core/storage.py`, the module the
  backlog had always specified. 66 tests, 100%. Reviewed and merged Saaket's
  US21 — the band collapse his analysis found is the same one my review of #51
  argued about, reached from the other direction
- Tomorrow: US34 `parse_record_line`, opening with the round-trip test against
  US33
- Impediments: none

---

## 2026-12-02 (Sprint 2, day 7)

### Cycle 3 opens. Eight failing test files, and four decisions the stories did not make.

The last four Sprint 2 stories are started: **26 points, the heaviest cycle of
the sprint**, and the first with two eight-pointers in it. Nothing merged, so
under the 0/100 rule the burndown stays at 26 against an ideal of 18.9.

| Member | Story | Points | Module | Tests |
|---|---|---|---|---|
| Gunjan | US08 `count_parameters` | 5 | `core/scanner.py` | 410 lines |
| Kasam | US17 `duplicate_block_score` | 8 | `core/complexity.py` | 332 lines |
| Saaket | US23 `rule_comment_ratio` | 5 | `core/rules.py` | 430 lines |
| Harshita | US34 `parse_record_line` | 8 | `core/storage.py` | 482 lines |

All eight files observed failing on `ImportError` for the function that does not
exist yet, which is what a commit 1 is for.

**Each of these four stories required a decision the story text did not
contain**, and all four are recorded in the test docstrings rather than left to
the implementation, so that the tests are the specification. Two of them turned
out to matter beyond their own story.

### US23 and the justification that stopped being true

The risk raised at yesterday's stand-up was real. `classify_severity(actual,
limit)` bands by how far a measurement has gone *past* a limit, and
`comment_ratio_min` is a floor, so the scale runs the wrong way. Three options
were open: band inside the rule and break the contract US22 wrote down; invert
`classify_severity` and touch every existing rule; or transform the measurement.

**The transformation is taken.** The rule mirrors the shortfall above the
minimum:

    shortfall = minimum - ratio
    severity  = classify_severity(minimum + shortfall, minimum)

A file three points short of a 10% minimum grades exactly as a function three
over a limit of 10. The contract survives - validate, inclusive threshold,
`None` rather than INFO, severity delegated - but the claim weakens from "five
rules of one shape" to **"five rules, one of which transforms its measurement
first"**, and that is the honest version to put in the report.

**The consequence is a correction to last week's decision, not to its
outcome.** Under the mirror, CRITICAL is reachable only at `ratio == 0`, because
the shortfall cannot exceed the minimum. That resembles the band collapse the
27 November `validate` fix was written to prevent - and the fix's own comment
exempts `comment_ratio_min` on the ground that it "is a minimum percentage
compared directly, **never banded**".

US23 bands it. So that justification is now false.

The exemption still holds, for a sharper reason: **the difference is whether
information is lost.** A nesting limit of 1 squashes an unbounded set of
measurements into one band, so depth 2 and depth 40 become indistinguishable.
Here the shortfall is bounded by the minimum, so at `minimum = 1` there is
exactly one failing input and one band for it; at `minimum = 2`, two of each.
Every failing input stays distinguishable at every minimum, and the suite
asserts that over minimums 1 to 25.

**Raised for the Sprint 2 retrospective.** The decision was right and the
argument recorded for it has been overtaken by a story written six days later.
A justification that has stopped being true is worth correcting even when the
conclusion it supported survives - otherwise the next person to read
`model/thresholds.py` inherits a reason that no longer applies.

### US08 and a limitation that cannot be scanned away

A comma is not a parameter separator:

    def f(a, b=(1, 2), c: Dict[str, int] = None, *args, **kwargs):

Five parameters, eight commas. Only commas at the header's own bracket depth
divide one parameter from the next, so this needs depth tracking across `()`,
`[]` and `{}` - the most involved text handling since US07, and all of it
without `ast`.

**One case cannot be handled by depth tracking at all.** A `lambda` with more
than one parameter as a default value puts a comma at exactly the separators'
depth:

    def f(a, key=lambda x, y: x):      counted as 3, correct answer is 2

Telling them apart means tracking `lambda` scope, which is parsing rather than
scanning. Nothing in this project uses such a default, and the test **records
the behaviour rather than asserting the answer we would prefer** - the same
treatment US33 gives a pipe inside an issue message. If a reviewed file does use
one, that function's parameter count is one too high and the report may carry a
spurious `PAR001`.

Two limitations now documented this way, both in line-based scanning, both
costing more to fix than the problem is worth. Worth a paragraph in the report
as a consequence of the no-`ast` constraint rather than four separate caveats.

### US17 was estimated at eight points and has the shape of a three

The story said "duplication expressed as a percentage", which at Sprint 0
planning poker could have meant comparing blocks of text. It does not:
`core/scanner.py` is the only module that reads characters, and
`FunctionRecord.duplicate_lines` has existed since Sprint 0 as the integer the
scanner produces.

So the function converts a count into a floored percentage - **the fifth
function in the project to floor a derived measure**, and structurally
`comment_ratio_percent`, which is a three-point story.

Recorded in the test docstring rather than argued now, because **the hours will
say whether the estimate or the design was the thing that was wrong**. The four
rules clustering at 0.83-0.90 h/point is the precedent: a shape repeated becomes
cheap, and an estimate made before the shape existed does not know that. If
US17 comes in near 3.5 hours it is an estimation finding; if it comes in near
9.5 the 8 points were right and the shape is harder than it looks.

### US34 opens with the round-trip test, as day 4 said it should

Recorded on 27 November as the invariant US33 could not assert, with the note
that it belonged in this suite and should be the first thing written in it. It
is the first thing in the file.

    for every report R:
        parse_record_line(serialise_report(R)[i])  recovers R's own values

**It is the only test in either story that constrains both functions at once.**
US33 had to settle for a line-count identity and stable field counts, which are
consequences of the round trip rather than the thing itself.

Two decisions were needed. **A corrupt line returns `None` and does not raise**,
because the story is "corrupt ones rejected so that one bad line does not
destroy my history" - raising would make corruption fatal by default and
`load_history` would abort on the first bad line, which is the outcome the story
exists to prevent. **A `None` line raises**, because that is not corrupt data
but a caller passing something it never read from a file, and returning `None`
would make a programmer error indistinguishable from a genuinely damaged line.

Data faults return, caller faults raise. It is the only function in the project
that splits the difference, and the split is the story's substance.

The corruption tests are generated by **mutating lines the project actually
produces** - dropping a field, adding one, damaging the tag, putting text where
a number belongs, truncating at a random offset - which is sharper than writing
corrupt lines by hand because the mutations apply to real output. And a `|`
inside a message now *rejects* rather than silently mis-parsing, so the US33
limitation is contained to one line. **That is the strongest argument for the
tagged format**: a header declaring the field counts would have let the same
input destroy the whole file.

### Where the sprint stands

37 of 63 points closed, 26 open, two working days left - 3 and 4 December - and
the sprint closes on day 9 as Sprint 1 did. **There is no slack.** Cycle 3
averages 6.5 points a story against Sprint 1's three, and the merge day is the
last working day before the review.

### Stand-up

**Gunjan**
- Since yesterday: US08 `count_parameters` - failing tests in both black-box
  packages, observed failing. Bracket-depth tracking is needed because a comma
  inside a default or an annotation separates nothing; the multi-parameter
  lambda default is documented as a limitation rather than solved
- Tomorrow: US08 implementation
- Impediments: none. US08 is the last piece `scan_file` needs, and `scan_file`
  is what Task 9 waits on - still no story, no points, no sprint slot

**Kasam**
- Since yesterday: US17 `duplicate_block_score` - failing tests in both
  packages, observed failing. The function takes two counts rather than two
  blocks of text, so it belongs to the floored-percentage shape rather than to
  anything new
- Tomorrow: US17 implementation
- Impediments: none, but the eight-point estimate looks high for the shape and
  I have flagged it for the retrospective rather than re-estimating mid-sprint

**Saaket**
- Since yesterday: US23 `rule_comment_ratio` - failing tests in both packages,
  observed failing. The inversion risk I raised yesterday is real and is solved
  by mirroring the shortfall above the minimum, so `classify_severity` still
  decides the severity. **The exemption of `comment_ratio_min` from
  `MIN_SEVERITY_LIMIT` now needs a different justification than the one I wrote
  on 27 November**, and I have put the new one in the test docstring and on the
  retrospective agenda
- Tomorrow: US23 implementation
- Impediments: none

**Harshita**
- Since yesterday: US34 `parse_record_line` - failing tests in both packages,
  observed failing, opening with the round-trip test against US33. A corrupt
  line returns `None`; a `None` line raises
- Tomorrow: US34 implementation
- Impediments: none. US36 `save_review`/`load_history` is mine in Sprint 3 and
  depends on this, so the rejection contract settled today is what that story
  will build on

---

## 2026-12-03 (Sprint 2, day 8)

### Four implementations written. No story closed, so the burndown does not move.

All four cycle-3 functions implemented against the tests written on day 7:
`count_parameters`, `duplicate_block_score`, `rule_comment_ratio` and
`parse_record_line`. Each module reached **100% from its own story's tests
alone** - 68, 57, 58 and 38 statements respectively.

Nothing merged, so the 0/100 rule pays nothing and 26 points remain against an
ideal of 12.6. That is the largest gap of the sprint and it closes tomorrow.

### A branch mix-up, and what caused it

**All four implementation commits landed on Harshita's branch.** The cause was a
modified file left in the working tree after a verification run: a tracked file
that does not exist on the target branch blocks `git checkout`, so three
checkouts failed, the errors scrolled past inside a pasted command block, and
each `git add` and `git commit` ran on whichever branch was current.

The commits themselves were correct - right author, right file, right message -
so the recovery was three cherry-picks onto the proper branches and a
`reset --hard` plus one cherry-pick on the fourth, followed by a single
`--force-with-lease` push.

**The force-push was safe only because of where we were in the cycle**: the
branch had no pull request open and nobody had pulled it. Had a PR existed, the
correct repair would have been three `git revert` commits instead, leaving the
mistake and its correction both visible. Recorded because the choice between
rewriting and reverting is a judgement about who else has the history, not
about which is tidier.

**The process change, applied from day 9 onward.** Every command block that
changes branches now opens with `git rev-parse --abbrev-ref HEAD`, so a failed
checkout prints the wrong branch name before anything is staged. The deeper
lesson is that a working tree with branch-local modifications is not safe to
hand a multi-branch script, and checking that is cheaper than recovering from
it.

### `str.isdigit()` was nearly a defect

`parse_record_line` promises that no stored line can make it raise - the whole
point of returning `None` for a corrupt line is that `load_history` survives a
damaged file. The obvious way to check a numeric field is `str.isdigit()`, and
it would have broken that promise:

| text | `isdigit()` | `int()` |
|---|---|---|
| `"2"` | True | 2 |
| `"٣"` Arabic-Indic | True | 3 - accepted |
| `"²"` superscript | True | **raises** |

`str.isdigit()` is true for characters with a Unicode digit property that
`int()` refuses. The guard would have passed and the conversion would have
crashed.

A stored line containing a superscript is not plausible. **The promise is
unconditional anyway, because `load_history` depends on it unconditionally** -
a guard that holds for plausible inputs and fails for implausible ones is not a
guard. `_is_count` therefore tests characters against the literal
`"0123456789"`.

**Second time in this project that two apparently equivalent spellings of a
guard turned out to differ**, after US03's `== 0` versus `< 1` on a negative
divisor. Both were caught by asking what the path condition actually admits
rather than what the author intended, which is the habit the symbolic work has
built.

### Stand-up

**Gunjan**
- Since yesterday: US08 implemented, `core/scanner.py` at 100% from 38 tests.
  Bracket-depth tracking across `()`, `[]` and `{}`; the multi-parameter lambda
  default and the mismatched bracket are both documented rather than solved
- Tomorrow: US08 white-box, symbolic and concolic cases; merge
- Impediments: none

**Kasam**
- Since yesterday: US17 implemented, `core/complexity.py` at 100% from 31
  tests. Two counts rather than two blocks of text, so it joins the
  floored-percentage shape as its fifth instance
- Tomorrow: US17 white-box cases; merge
- Impediments: none

**Saaket**
- Since yesterday: US23 implemented, `core/rules.py` at 100% from 36 tests. The
  mirror works and the contract holds; the claim is now "five rules, one of
  which transforms its measurement first"
- Tomorrow: US23 white-box cases, with MC/DC on the new compound guard; merge
- Impediments: none

**Harshita**
- Since yesterday: US34 implemented, `core/storage.py` at 100% from 36 tests.
  A corrupt line returns `None`, a `None` line raises. **One of my own day-7
  tests was wrong** - it claimed truncation always rejects, and cutting inside
  the last text field leaves a well-formed line - so commit 2 carries the
  correction alongside the implementation
- Tomorrow: US34 white-box cases; merge
- Impediments: none

---

## 2026-12-04 (Sprint 2, day 9)

### Sprint 2 complete. 63 of 63 points, one working day early.

Four stories merged in rotation - PRs #58 to #61 - closing US08, US17, US23 and
US34. **26 points, and the sprint finishes on day 9 as Sprint 1 did**, with the
review and retrospective on Sunday 6 December.

| Member | Story | Points | Module | Merged by |
|---|---|---|---|---|
| Gunjan | US08 `count_parameters` | 5 | `core/scanner.py` | Kasam, #58 |
| Kasam | US17 `duplicate_block_score` | 8 | `core/complexity.py` | Saaket, #59 |
| Saaket | US23 `rule_comment_ratio` | 5 | `core/rules.py` | Harshita, #60 |
| Harshita | US34 `parse_record_line` | 8 | `core/storage.py` | Gunjan, #61 |

Commit 3 added twelve white-box files and a section in each member's
`docs/symbolic/` write-up, which now carry six stories each. **The suite went
from 994 to 1305 tests**, and `core/` and `model/` together reach **401
statements at 100%, every file.**

Every member landed their commitment exactly full: Gunjan 11/11, Kasam 18/18,
Saaket 13/13, Harshita 21/21.

### Three defects that change the answer without changing the path

The sharpest result this sprint produced, and it is about the techniques rather
than the code. All three were found by **solving a path condition for what it
admits**, not by exploring where control can go - and no coverage measure looks
deficient while any of them is missing.

**US08.** `def f(a, key=lambda x, y: x)` takes the identical path to a correct
two-parameter header and returns 3 instead of 2. The comma inside the lambda
sits at the parameter separators' own bracket depth, so depth tracking cannot
distinguish them.

**US23.** `Thresholds.validate("comment_ratio_min", 150)` returns `True`, and a
minimum above 100 cannot be satisfied by any file. The misconfiguration does
not announce itself: at `minimum = 150` a perfectly commented file is reported
**MINOR**, so every file in the project carries a plausible-looking minor
finding. The 27 November fix added a floor because a small limit collapsed the
bands; the opposite failure has no ceiling.

**US34.** A `FUNC` line whose tag is corrupted to `REPORT` **parses
successfully with wrong semantics** - the record comes back as a report named
`withdraw` with score 2, grade `"5"` and timestamp `"OK"`. The reverse
corruption is caught. The asymmetry exists because every field REPORT
type-checks is also numeric in a FUNC line, so `NUMERIC_FIELDS[REPORT]` is a
strict subset of `NUMERIC_FIELDS[FUNC]`.

**Each is invisible to branch, path and concolic coverage**, because the program
does exactly what its branches say and the branches are not where the problem
is. Each is caught by a black-box test written from the specification. That is
the clearest evidence the project has that the two families of technique are
not substitutes, and it belongs in the report as the answer to "why both".

### `k = 2` earns its keep in one place and not the other

US08's b3 has a FALSE outcome only when `depth >= 2` after an increment, which
needs two opening brackets before any closing one. **One iteration cannot
produce it**, so `k = 1` leaves two branch outcomes unreachable and the bound is
forced by the control flow.

US33 proved the opposite three days earlier: neither loop body carried state,
iteration *j* was independent of *j*, and nothing emerged at `k = 3`.

And US34 is neither. Its loop is bounded by `len(NUMERIC_FIELDS[tag])` - a
**table lookup**, 1 for ISSUE, 4 for REPORT, 5 for FUNC - so an ISSUE line
cannot reach a second iteration however it is corrupted. `k = 2` is meaningless
for one third of its inputs and exceeded for the other two thirds.

**Three loops, three different relationships to the same convention.**
"100% path coverage at k = 2" therefore means three different things in three
stories, and the write-ups say which each time. Reporting the figure without
that argument would overstate what the bound bought.

### MC/DC arrived from the exploration side

US23's b1 is `ratio < 0 or ratio > 100`, the rule engine's first compound
decision. Its TRUE/TRUE row is **unsatisfiable** - no integer is both below 0
and above 100 - so three inputs give condition coverage and MC/DC together,
where the usual advice would send a tester looking for a fourth that does not
exist.

The concolic walk found the same thing from the other direction: negating a
disjunction offers **two models of one leaf**, and a walk taking only the first
reports complete path coverage while the second operand was never evaluated
TRUE. US34's b4 does it again with a different mechanism - the decision is a
*call*, and satisfying it offers the helper's two leaves.

**So a compound condition and a called predicate are the same hazard for path
exploration**, and both need a step spent on the route the walk would otherwise
skip.

### Stand-up

**Gunjan**
- Since yesterday: US08 merged in #58. 81 tests for the story, `core/scanner.py`
  at 100%. Reviewed and merged Harshita's US34
- Today: sprint-close documentation. **US08 was the last blocker on `scan_file`
  (US09), which is what Task 9 waits on** - and Task 9 still has no story, no
  points and no sprint slot. On Sunday's agenda
- Impediments: none

**Kasam**
- Since yesterday: US17 merged in #59. 69 tests, `core/complexity.py` at 100%.
  Reviewed and merged Gunjan's US08
- Today: nothing open
- Impediments: none. My eight-point estimate came in at 9.5 hours, which is the
  project rate - so the estimate was right and the shape being simple did not
  make the story cheap. That is worth discussing on Sunday rather than treating
  as a miss

**Saaket**
- Since yesterday: US23 merged in #60. 81 tests, `core/rules.py` at 100%. The
  rule cluster predicted 4.5 hours and it took 4.5. Reviewed and merged Kasam's
  US17
- Today: nothing open
- Impediments: none. Two items for Sunday: `validate` needs a ceiling as well
  as a floor, and the stale justification I wrote beside
  `MIN_SEVERITY_LIMIT` on 27 November needs correcting on `main` in its own
  commit

**Harshita**
- Since yesterday: US34 merged in #61. 80 tests, `core/storage.py` at 100%. The
  round-trip test against US33 is written and passing - the invariant day 4
  recorded as unassertable. Reviewed and merged Saaket's US23
- Today: nothing open
- Impediments: none. **The tag asymmetry is a note for US36**: `load_history`
  assembles records by tag, so a mis-tagged line would go in the wrong list and
  the reconstructed report would be wrong rather than incomplete - the one case
  where "reject, do not raise" does not protect the caller

---

## 2026-12-08 (Sprint 3, day 1)

### Cycle 1 opens. Four failing test files, and the burndown re-scaled to 55.

The last sprint's first cycle is started: **US09 `scan_file`, US15
`function_length_rating`, US24 `rule_line_length` and US36a `save_review`** —
26 of the sprint's 55 points. All eight black-box files observed failing on the
name that does not exist yet, which is what a commit 1 is for.

**The burndown was re-scaled from 77 points to 55**, and the row ideals with
it. They were drafted at Sprint 0 against the full backlog; the Sprint 2 review
priced that scope at roughly 105 hours against 80 of capacity and committed 55
instead. `scripts/burndown.py` carried the same stale figure and now reads 55
too, so the chart and the table agree.

The 77-point line is not kept. The sprint was never run against it, and a chart
showing a baseline nobody worked to would be a worse record than one showing
the baseline they did.

### Four decisions the stories did not make

**US09 returns a four-tuple, not a `ReviewReport`.** `(records, code_lines,
comment_lines, blank_lines)`. A report also needs issues, a score and a grade,
and inventing empty values for them would produce something that looks complete
and is not — the argument US34 made for returning `(tag, values)` rather than a
partly-built object. **US37 `review_file` assembles the report; this supplies
the numbers.**

It fills the eleven `FunctionRecord` fields a line-based scan can measure and
leaves `cc` and `rating` alone. The data model has said since Sprint 0 that
those are "filled in by the complexity stage", and US37 is that stage, so a
record out of `scan_file` is deliberately incomplete and the gaps are fields
another story owns.

**US15's SHORT band is `loc == 0` and nothing else.** A one-line function is a
getter or a delegation, not a stub, and a band that fired on it would fire on
good code. So SHORT is a **singleton partition — the third in the project**,
after `comment_ratio_percent`'s empty-file guard and `duplicate_block_score`'s.
Both of those were division-by-zero guards; this one is a deliberate
description, which makes it the first singleton that exists because the
specification says so rather than because the arithmetic forces it.

It is also precisely the case US21's docstring deferred here. `rule_length`
returns `None` for a zero-line function by design, because a rule firing on
both too much code and no code produces *"function is 0 lines, exceeds limit
50"*. The rule reports one thing; the rating describes the spectrum, including
the end the rule cannot speak about.

**US24 measures the longest line in a function, not every long line.** One
issue per function, naming the line the function starts at. A function with
forty over-long lines and one with a single over-long line produce the same
finding.

The alternative is a `FunctionRecord` carrying a list of offending line
numbers, which makes every downstream function take a list where it currently
takes an integer. **The project's design principle is that everything after the
scanner works on integers**, and keeping it is worth more than the precision.
Recorded in the tests because a reader will reasonably assume `LINE001` means
"a line is too long" rather than "the longest line is too long", and the two
differ when they go looking.

**US36a appends and cannot overwrite.** No mode argument, by design: a
truncating write with the wrong argument loses every past review, and nothing
in the backlog needs one. It returns the number of lines appended, so a caller
can check the write succeeded and `load_history` has something to compare its
rejection count against.

### A three-sprint-old limitation goes live today

`count_parameters` raises on an unbalanced parameter list, because joining
logical lines is parsing rather than scanning. That has been a documented
limitation since 2 December and entirely theoretical, because nothing read
files.

**From today `scan_file` meets real source, where a signature split across
lines is ordinary rather than hypothetical**, and such a file stops the scan
rather than being counted. US09's R10 pins the behaviour so it is known rather
than discovered.

The same is true of `is_function_header` not tracking string state: a line
inside a triple-quoted block that looks like a definition is read as one. Both
are inherited, neither is new, and both are now reachable by a file a user
hands us. **This is the risk most likely to trip on a sample file in cycle 3**,
and the mitigation is to choose sample files that avoid it rather than to
pretend it is fixed.

### Stand-up

**Gunjan**
- Since planning: US09 `scan_file` — failing tests in both black-box packages,
  observed failing. Returns a four-tuple and fills eleven of `FunctionRecord`'s
  fields; `cc` and `rating` are US37's
- Tomorrow: US09 implementation
- Impediments: none. US09 is the keystone — everything in cycles 2 and 3
  consumes it — and it is the first function in the project to open a file

**Kasam**
- Since planning: US15 `function_length_rating` — failing tests in both
  packages, observed failing. Four bands, sharing US14's two boundaries with
  SHORT added below at exactly `loc == 0`
- Tomorrow: US15 implementation
- Impediments: none

**Saaket**
- Since planning: US24 `rule_line_length` — failing tests in both packages,
  observed failing. The sixth rule and the first in two stories to add nothing
  to the shape; US23 needed a mirror, this one does not
- Tomorrow: US24 implementation
- Impediments: none. The cross-rule test now covers five ceiling rules;
  `rule_comment_ratio` is deliberately outside that set because it agrees
  through the mirror rather than directly

**Harshita**
- Since planning: US36a `save_review` — failing tests in both packages,
  observed failing. Appends, never overwrites, and returns the line count
- Tomorrow: US36a implementation
- Impediments: none. The sharp invariant is the **accumulation identity** —
  after *n* writes the file's line count equals the sum of the returned counts.
  It catches the bug a single-write test structurally cannot see: joining lines
  without a trailing newline works perfectly the first time and silently joins
  two records on the second write

---

## 2026-12-09 (Sprint 3, day 2)

### Four implementations written. No story closed, so the burndown does not move.

All four cycle-1 functions implemented against day 1's tests: **`scan_file`,
`function_length_rating`, `rule_line_length` and `save_review`.** Each module
reached 100% from its own story's tests alone — `core/scanner.py` 149
statements, `core/complexity.py` 73, `core/rules.py` 69, `core/storage.py` 44.

Nothing merged, so the 0/100 rule pays nothing and 55 points remain against an
ideal of 44.0.

### `scan_file` found a gap in its own tests

The first coverage run came back at **98%** — three uncovered lines in
`core/scanner.py`. Not a defect in the implementation: nothing in day 1's
eight files had **a blank line inside a function body** or **a comprehension**.

Both are ordinary Python and both are specification-level partitions, so they
belong in the black-box suite rather than the white-box one. Three tests were
added at commit 2 and the module went back to 100%:

- a blank line inside a body, which must not end the function
- a comprehension, which must count as a decision point
- a `for` statement, which must **not** also count as a comprehension

The third is the one the implementation had to get right. `_comprehensions`
checks the first word of the line, so `for item in items:` is a keyword and
`[x for x in items]` is a comprehension, and neither is counted twice.

**Same shape as US34's truncation correction on 3 December**: the
implementation revealed a partition the tests had missed, the tests were
corrected rather than the coverage excused, and the change is visible in the
diff. Twice in two sprints, both caught by a coverage figure rather than by a
failing test.

### Stand-up

**Gunjan**
- Since yesterday: US09 implemented, `core/scanner.py` at 100% from 173 tests.
  Three partitions added that day 1 missed
- Tomorrow: US09 white-box cases; merge
- Impediments: none

**Kasam**
- Since yesterday: US15 implemented, `core/complexity.py` at 100%. SHORT is
  `loc == 0` and the guard precedes the limit comparison, which is what keeps
  the band reachable at all
- Tomorrow: US15 white-box cases; merge
- Impediments: none

**Saaket**
- Since yesterday: US24 implemented, `core/rules.py` at 100%. The sixth rule
  and the first in two stories to add nothing to the shape
- Tomorrow: US24 white-box cases; merge
- Impediments: none

**Harshita**
- Since yesterday: US36a implemented, `core/storage.py` at 100%. Appends,
  never overwrites, validates before opening, and writes a trailing newline on
  every line including the last
- Tomorrow: US36a white-box cases; merge
- Impediments: none

---

## 2026-12-10 (Sprint 3, day 3)

### Cycle 1 closed. 26 points, and the burndown goes below the line for the first time.

Four stories merged in rotation, closing US09, US15, US24 and US36a. **29
points remain against an ideal of 38.5 — 9.5 ahead**, which is the first time
in three sprints the actual line has been *below* the ideal at a cycle close
rather than level with it.

That is a consequence of how this sprint was cut rather than of pace. Cycle 1
carries 26 of 55 points because the dependency order forced the two heaviest
firsts — `scan_file` and the storage work — into the opening cycle. Cycles 2
and 3 carry 24 and 5, so the line will flatten and the margin will narrow.

| Member | Story | Points | Module |
|---|---|---|---|
| Gunjan | US09 `scan_file` | 8 | `core/scanner.py` |
| Kasam | US15 `function_length_rating` | 8 | `core/complexity.py` |
| Saaket | US24 `rule_line_length` | 5 | `core/rules.py` |
| Harshita | US36a `save_review` | 5 | `core/storage.py` |

Commit 3 added twelve white-box files and a section in each member's
`docs/symbolic/` write-up, which now carry seven stories each. **The suite went
from 1305 to 1591**, and `core/` and `model/` stay at 100% across 515
statements.

### The project can read a file for the first time

`scan_file` is the first function in three sprints to open one. Everything
before it consumed integers that nobody produced; from today the pipeline has a
source.

It is also where **two limitations stopped being theoretical.**
`is_function_header` does not track string state, so a definition-shaped line
inside a triple-quoted block is read as a header — and the white-box suite pins
that a docstring containing `def fake(a, b):` yields a record named `fake` with
two parameters. `count_parameters` raises on an unbalanced parameter list, so a
signature split across lines **stops the scan** rather than being skipped.

The second is the sharper one: not a wrong measurement but a refusal to
measure, propagating to the user as an exception. **The mitigation for cycle
3's sample files is to avoid multi-line signatures, and to say so in the
README** rather than to pretend it is fixed.

### A dead branch, proved two ways

`_measure` guards its depth calculation with `if relative > 0`. **That guard
has no FALSE outcome and cannot be given one**: every line reaching it is a
non-blank, non-comment body line, and `_body_end` returned at the first
non-blank line whose indentation was at or below the function's. So every
surviving body line is strictly deeper.

The symbolic analysis derived it; the concolic walk refused the negation as
UNSAT. **Second refused negation in the project after US13's**, and a stronger
one — US13's contradiction was arithmetic, this one is a consequence of the
*order of two loops*, which no amount of reading `_measure` alone would reveal.

It is **invisible in a coverage report**, which marks the guarded line as
reached and says nothing about the branch that never happens. The guard is kept
anyway: `depth_from_indent` raises on a negative width, and the guard makes
"this cannot be negative" a local statement rather than a fact a reader
reconstructs from thirty lines away.

### The unrolling bound, now justified four times and differently each time

| Story | Loop | `k = 2` necessary? | Why |
|---|---|---|---|
| US02 | character walk | yes | a running column count |
| US08 | bracket walk | yes | depth must reach 2 |
| US33 | two append loops | **no** | no state crosses iterations |
| US09 | header + body | **yes, twice** | b6 needs two functions; duplicates need two lines |
| US36a | write loop | **no** | one `write`, no state |

**Five loops, and the bound earns its keep in three.** That is the project's
answer to "why bound at two": the bound is cheap, and the justification has to
be made per loop rather than cited as a rule.

### Two decisions that live in statement order, not in a branch

**US15's SHORT band is reachable only because its guard precedes the limit
comparison.** `V == 0` implies `V <= L` for every valid limit, so the two
conditions overlap on exactly one input and the order decides which leaf claims
it. Reversed, `LENGTH_SHORT` becomes a public constant no input can produce.

**US36a leaves no file behind when it rejects a report**, because
`serialise_report` runs before `open`. Reversed, every `save_review(None, path)`
creates a zero-byte `reviews.dat`, and `load_history` later reads an empty
history where there should be none.

Neither is a branch, so **no coverage measure sees either** and no concolic
negation produces them. Both are pinned by a test that asserts the consequence.

### Stand-up

**Gunjan**
- Since yesterday: US09 merged. **80 tests for the story**, `core/scanner.py`
  at 100% across 149 statements. Reviewed and merged Harshita's US36a
- Today: cycle 2 opens tomorrow with US37 `review_file`
- Impediments: none. US09 was the last blocker on everything in cycles 2 and 3

**Kasam**
- Since yesterday: US15 merged. **70 tests**, `core/complexity.py` at 100%
- Today: cycle 2 opens tomorrow with US18 `complexity_rating`
- Impediments: none

**Saaket**
- Since yesterday: US24 merged. **73 tests**, `core/rules.py` at 100%. The walk
  was identical to US21's, which is the cheapest outcome a concolic walk can
  have and the point of writing the shape down as a contract at US22
- Today: cycle 2 opens tomorrow with US38 `format_report`
- Impediments: none. **The seed-dependence found at US21 has now recurred
  three times and is a property of `classify_severity`, not of any rule** — it
  should be stated once in that function's write-up during hardening

**Harshita**
- Since yesterday: US36a merged. **63 tests**, `core/storage.py` at 100%
- Today: cycle 2 opens tomorrow with US36b `load_history`
- Impediments: none. US36a raises on a failed write where US34 returns `None`
  for a corrupt line — opposite decisions a week apart, both protecting
  `load_history`, from different things. US36b is where both contracts are
  consumed

---

## 2026-12-11 (Sprint 3, day 4)

### Cycle 2 opens. Four failing test files, and the tool starts to become a tool.

The middle cycle is started: **US37 `review_file`, US18 `complexity_rating`,
US38 `format_report` and US36b `load_history`** — 24 of the sprint's 55 points.
All eight black-box files observed failing on the name that does not exist yet.

Nothing merged, so the 0/100 rule pays nothing: **29 points remain against an
ideal of 33.0**, and the margin narrows from 9.5 ahead to 4.0. That is the
expected shape — cycle 1 carried 26 points because the dependency order
front-loaded the heaviest firsts, and cycles 2 and 3 carry 24 and 5.

**Three of the four stories are new modules.** `cli/review.py`,
`cli/formatter.py` and the second half of `core/storage.py`. After this cycle
the pipeline runs end to end for the first time.

### Four decisions the stories did not make

**US37 lives in `cli/review.py`, which the plan does not name.** Task 9 lists
`cli/formatter.py` and `cli/menu.py` and says nothing about where the
orchestrator goes. It is the pipeline — not presentation, not interaction — so
it gets its own module. That leaves US38 and US39 owning one file each, and it
means a later batch mode could call the pipeline without importing a menu.
Recorded as a deliberate deviation from the plan.

**US18 counts how many ways, not how far.** Zero limits exceeded is OK, one is
COMPLEX, two or three is SEVERE. Magnitude is ignored on purpose.

*How far* past a limit something is already has three expressions in this
project — `classify_severity`'s bands, `nesting_penalty`'s per-level charge,
and the issue list itself. **None of them answers how many different things are
wrong with one function**, and that is the question a single-word verdict can
answer and the others cannot. A reader wanting severity reads the issues; a
reader scanning thirty functions wants to know which have more than one
problem.

The consequence is pinned rather than hidden: a function at complexity 11 and
one at 500 both rate COMPLEX, and a barely-SEVERE function outranks a
badly-COMPLEX one.

**US18 takes six parameters, and that is the joke it creates.** Three
measurements and three limits rather than a `Thresholds` object, because
`core/complexity.py` depends on nothing in `model/` and importing it for one
field would invert the dependency — every other function in the module takes
its limit the same way.

`param_limit` defaults to 4. **So `complexity_rating` is the first function in
the project that its own `rule_params` would report**, a MINOR `PAR001`. The
test pins it, because it is the sharpest evidence the project can offer that
its thresholds are real rather than decorative.

**US36b treats a missing history file as an empty history, not an error.** That
is the opposite of `scan_file`, and both are right for different reasons.
`scan_file`'s path is **named by the user**, so a missing file means they
mistyped something and silence would hide it. `load_history`'s path is **the
tool's own**, and its absence is the ordinary state of a fresh installation.
Other `OSError`s still propagate — a directory where a file should be is a real
fault.

### The round trip is finally writable in full

Day 4 of Sprint 2 recorded it as the invariant US33 could not assert and noted
it belonged in US34's suite. US34 asserted it for **one line**. US36b asserts
it for a **whole history**:

    save every report in a list, load it back, and the list comes back

with a **line-accounting identity** beside it —
`recovered + rejected == lines in the file` — which is what makes "rejected" a
checkable number rather than a comment. A line silently dropped breaks it, and
so does one counted twice.

**That closes a thread opened seventeen days ago**, across four stories and two
sprints, and nothing was lost in between because each story wrote down what the
next one would need.

### US34's tag asymmetry arrives where it matters

A `FUNC` line whose tag is corrupted to `REPORT` parses cleanly and **starts a
new review**. So `load_history` returns an extra report named `withdraw`, with
`rejected == 0`: nothing looks wrong and the history is wrong.

US34 recorded this on 4 December as a design input to US36b rather than a
defect to fix separately, and it is pinned in US36b's tests as the consequence.
**The open question for the reviewer is whether US36b validates the grade and
timestamp shapes to close it**, or whether a mis-tagged line should be caught
by context when a whole file is read.

### US38 has the weakest oracle in the project, and says so

`format_report` returns prose. For a function returning a number there is an
exact answer to check; for one returning text there is not.

So its tests assert **completeness and structure** — every value in the report
appears somewhere in the output, one line per function, one per issue, plus a
fixed header and footer — and deliberately **do not** assert column widths,
padding, or the words around a number. A test asserting the exact rendering
fails whenever anyone improves the wording, and tests the author's taste rather
than the program's behaviour.

One exception is pinned exactly: **a score of 0 and a grade of F must both
appear.** Those are the values a naive implementation drops, because
`if report.score:` is false for 0 and a falsy check is the easiest way to write
"only show this when it matters".

### Stand-up

**Gunjan**
- Since yesterday: US37 `review_file` — failing tests in both black-box
  packages, observed failing. New module `cli/review.py`; it completes each
  record's `cc`, `rating`, `penalty`, `length_rating`, `param_rating` and
  `duplication`, which `scan_file` left at their defaults
- Tomorrow: US37 implementation
- Impediments: none. **Its random suite is the first in the project to
  exercise more than one module** — the properties are about twenty-seven
  functions composing, and most cannot be stated about any single one

**Kasam**
- Since yesterday: US18 `complexity_rating` — failing tests in both packages,
  observed failing. Counts exceeded limits rather than weighing them
- Tomorrow: US18 implementation
- Impediments: none

**Saaket**
- Since yesterday: US38 `format_report` — failing tests in both packages,
  observed failing. Returns a string rather than printing, so `run()` stays
  the only place in the codebase that calls `print`
- Tomorrow: US38 implementation
- Impediments: none

**Harshita**
- Since yesterday: US36b `load_history` — failing tests in both packages,
  observed failing. Returns `(reports, rejected)`, which is the count US34's
  docstring said was this story's job
- Tomorrow: US36b implementation
- Impediments: none. The tag asymmetry is a design decision to take, not a bug
  to fix — flagged for the reviewer rather than settled unilaterally

## 2026-12-14 (Sprint 3, day 5)

### Four implementations, and a file that committed cleanly while being unreadable

Commit 2 on all four cycle-2 branches: `complexity_rating` in
`core/complexity.py`, `format_report` in a new `cli/formatter.py`,
`load_history` in `core/storage.py`, and `review_file` in a new
`cli/review.py`. Every branch green against its own story's black-box suite —
1621, 1624, 1618 and 1650 tests respectively — and the runtime grew from 515
statements to **657, still at 100%**.

Nothing merged, so the 0/100 rule pays nothing: **29 points remain against an
ideal of 27.5**, and the margin narrows from 4.0 ahead to 1.5 behind for the
first time this sprint. That is the expected shape of a cycle's middle day and
not a signal; the 24 points land when the PRs land.

### US37 depends on US18, and the branch says so

`review_file` fills `record.rating` from `complexity_rating`, which is Kasam's
story in the same cycle. Three options were open: delay US37's implementation
until US18 merged, commit US37 with a failing import, or merge Kasam's branch
into Gunjan's.

**The merge was taken**, as commit `4cf5183` with a message naming the reason.
It keeps every commit green, it makes the dependency visible in the history
rather than implicit in the order, and it costs one instruction to the
reviewer: merge US18's pull request first and US37's diff reduces to its own
two files. The alternative — a commit whose tests do not run — would have put a
red commit in a repository whose whole evidence is that every commit is green.

The stand-up's job tomorrow is to make sure the PR order follows: Kasam's
first, then the other three.

### A fixture that could not test what it claimed

`test_every_rule_can_fire_through_the_pipeline`, written at commit 1 to prove
no rule is silently unwired, **cannot fire `CC001`**. Its fixture carries four
`if` statements and one `and`, so the cyclomatic complexity is 6 against a limit
of 10, and the one assertion the test exists for was passing vacuously — the
other five codes were present and the sixth was asserted on its own line.

Corrected at commit 2 with ten further decisions and the reason in the commit
message. Changing a commit-1 test at commit 2 is a deviation from the
three-commit order, recorded here rather than quietly done: **the alternative
was to leave a test in the suite whose name is a claim it does not check.**

Worth noting what caught it. Not review, not coverage — the fixture is fully
covered either way — but running the test against a working implementation for
the first time. A test written before the code can be wrong in a way only the
code reveals.

### Process defect: PowerShell wrote the source file as UTF-16

The commands append a function to an existing module. Run in PowerShell, `>>`
encodes as UTF-16, which put **3,787 null bytes** into `core/complexity.py`.
Python refused to compile it, and all fourteen `khm12` black-box files failed
to collect with `SyntaxError: source code string cannot contain null bytes`.

**The commit succeeded anyway**, because `git commit` does not read the bytes it
stores. The repair was to rebuild the file as UTF-8 with LF endings and amend;
the commit had not been pushed, so no force-push was needed and the
three-commit order survived intact.

Two things are worth taking from it. First, the remaining append was moved to a
short Python script that writes UTF-8 explicitly and refuses to run twice —
the fix is a tool, not a reminder. Second, **the command block already runs
`pytest` before `git commit`, and it did, and the fourteen errors were
ignored** because the commit line followed in the same paste. The check was in
the right place and was not read. That is the second time this project has lost
time to something that scrolled past in a pasted block — the first was the
branch mix-up on 3 December — and the pattern is now worth a line in the
retrospective: **output that is not read is not a check.**

### Stand-up

**Gunjan**
- Since yesterday: US37 `review_file` implemented — the pipeline runs end to
  end for the first time. Merged Kasam's US18 branch first, because the rating
  comes from it
- Tomorrow: US37 white-box suites and symbolic section
- Impediments: none. Flagging the PR order for tomorrow — US18 must merge
  before US37 or the diff carries Kasam's commits

**Kasam**
- Since yesterday: US18 `complexity_rating` implemented. Lost about half an
  hour to the UTF-16 append and the amend
- Tomorrow: US18 white-box suites and symbolic section
- Impediments: none, now. The append is scripted so it cannot recur

**Saaket**
- Since yesterday: US38 `format_report` implemented. Eight fixed lines plus one
  per function and one per issue, with the empty cases carried on the headings
  so a report's shape never depends on its content
- Tomorrow: US38 white-box suites and symbolic section
- Impediments: none

**Harshita**
- Since yesterday: US36b `load_history` implemented. A rejected line whose tag
  field still reads `REPORT` ends the current review, which is what stops a
  damaged review's records joining the one before it
- Tomorrow: US36b white-box suites and symbolic section
- Impediments: none. The limitation is recorded in the docstring: a line
  damaged past recognising its tag cannot be handled that way

## 2026-12-15 (Sprint 3, day 6)

### Cycle 2 closes at 24 points, and the tool fails its own review

Commit 3 on all four branches — **180 white-box tests** across branch coverage,
symbolic execution and concolic testing, and four sections added to the
symbolic-execution documents — then four pull requests, reviewed on the
rotation and merged in dependency order: `#69` US18, `#70` US38, `#71` US36b,
`#72` US37.

**24 points closed. 5 points remain against an ideal of 22.0 — 17.0 ahead of
the line**, with only US39 `run()` left. The suite stands at **1890 tests**,
up from 1591 at the start of the cycle, and `core/`, `cli/` and `model/` remain
at **100% of 657 statements**.

### The finding of the sprint: three defects, found by reviewing one real file

US37's concolic walk was seeded with a file from this repository —
`core/line_metrics.py` — because every previous walk in the project started
from a constructed input. It answers a question the constructed seeds cannot:
**does the tool stay quiet on its own code?**

It does not. The file scores **59, grade C**, and all four of its issues are
false.

| Reported | Reality | Cause |
|---|---|---|
| comment ratio 1% | one of the best-documented files in the repo | docstrings are classified as code |
| cyclomatic complexity 14 | two `if` statements, real complexity 3 | English *and* / *or* in docstrings counted as boolean operators |
| nesting depth 6, twice | nothing nested deeper than two | a continuation line aligned under an opening parenthesis |

The third was **predicted in writing**. `depth_from_indent`'s own docstring, from
Sprint 1, says *"a continuation line, a hand-aligned argument list or a file
mixing conventions all produce widths that are not whole levels"*. US03 recorded
the hazard, US09 wired a measurement to it, and nothing between the two noticed
— because no test before today measured a file written in the project's own
house style.

**All three are recorded rather than fixed.** The root cause of the first two is
`classify_line`, Sprint 1 code with seven suites of its own, and changing it
moves numbers in every downstream story. They need numbering as Defects 10, 11
and 12 in the README and a scoped slot in the hardening week; today's commits
add tests and must not also change behaviour.

What this establishes is what thirty stories of unit testing could not. **Every
stage of this pipeline satisfies its own contract, and the tool still
mis-measures ordinary Python.** It is the strongest argument in the project for
integration-level testing, and it cost one real file and one walk.

### Two results that came from composing stages, not from any one

**A file with one function can never score 0.** At most `5n + 1` issues are
possible — five per-function rules and one per file — each costing at most 15,
so the floor for one function is exactly 10. `score_from_issues`' zero floor,
which US29's own suite reaches directly with `(10, 0, 0, 0)`, is **unreachable
through the pipeline** until a second function exists. The bound needs the rule
count, the weight and the record structure, and no single module can state it.

**The critical cap binds in a window 15 points wide.** Three criticals already
cost 45, so the cap lowers a score only when everything else costs under 15
further points — which is exactly three criticals on an otherwise nearly clean
file. The decision US29's docstring spends twenty lines defending is correct
and governs a narrow window, and both facts are now written down.

US37's concolic walk reached the first of those from the other direction:
negating `score > 40` with three criticals present had no single-function
answer, so the solver added a function. **Two techniques, one result, neither
borrowed from the other.**

### Two invariants, proved by reading rather than by solving

US38's output is always `8 + len(records) + len(issues)` lines, and US36b
accounts for every line in a history exactly once — a report, a record, an
issue, or a rejection. Neither is a property of any path; both are properties of
the control flow, and enumerating the leaves confirms them without establishing
them.

Two in one cycle, after none in two sprints. The measurement stories had
witnesses; **the orchestration stories have invariants**, and that is worth a
line in the retrospective about what the techniques are for.

### US18 is the project's control case for dead code

Fourteen paths, all feasible — **the first graded function in eleven stories
with no infeasible leaf**, because it is the first that calls nothing. Every
dead branch found so far came from a rule inlining `classify_severity` and
restating a guard its caller had already made.

So: **infeasibility in this codebase is produced by delegation, not by
branching.** Eleven stories support it and this one is the control.

Its concolic walk is also the first that no seed can spoil. US21, US23 and US24
all reported seed-dependence, and the cause reduces to one sentence: **a band
can be empty; a threshold cannot.** Severity bands are arithmetic in the limit
and `limit + limit // 2` truncates; US18 has no bands.

### A requirements-management gap, closed today

US37, US38 and US39 were created as stories at the Sprint 2 review on
6 December and **never had GitHub issues** — nine days of work against three
stories with no issue to trace to. Created today as **#66, #67 and #68**, with
the owner as assignee and the three labels the other 36 carry, and #66 and #67
closed by their pull requests.

Also corrected: **#32 (US36) was still assigned to Gunjan** although the story
moved to Harshita at the same review and both halves are her commits. Reassigned
to `guduru0112`, so the issue and the author now agree.

Neither is a coding fault and both are REQM evidence — traceability from
backlog to issue to branch to pull request is the thing being graded, and two
links were missing. The process question for the retrospective is what should
have caught it: the stories were added to the backlog, the branches, the plan
and the burndown, and the issue list was the one place nobody updated.

### Stand-up

**Gunjan**
- Since yesterday: US37 white-box suites — 58 tests — and its symbolic section.
  PR `#72` merged. Found three defects by seeding the walk with a real file
- Tomorrow: cycle 3 opens — US39 `run()`, the last story, 5 points
- Impediments: none. The three defects need numbering in the README and a slot
  in the hardening week; raising it at the review on 20 December

**Kasam**
- Since yesterday: US18 white-box suites — 38 tests — and its symbolic section.
  PR `#69` merged first, as agreed, so US37's diff stayed clean. Reviewed US37
- Tomorrow: supporting US39; no story of my own this cycle
- Impediments: none

**Saaket**
- Since yesterday: US38 white-box suites — 36 tests — and its symbolic section.
  PR `#70` merged. Reviewed US18
- Tomorrow: supporting US39
- Impediments: none. Recorded honestly in the write-up that the concolic walk
  added nothing over the symbolic tree for this function, because none of its
  decisions carries arithmetic

**Harshita**
- Since yesterday: US36b white-box suites — 48 tests — and its symbolic
  section. PR `#71` merged, closing #32 and completing US36 across both halves.
  Reviewed US38
- Tomorrow: supporting US39
- Impediments: none. US34's `line is None` guard is proved dead through this
  caller — the project's third dead branch, and the first proved from a
  postcondition rather than from an unsatisfiable system

## 2026-12-16 (Sprint 3, day 7)

### Cycle 3 opens with the last story in the backlog

**US39 `run()`, 5 points, Saaket** — the text menu, and the only interactive
code in the project. Forty-one black-box tests written and observed failing on
`ModuleNotFoundError: No module named 'cli.menu'`: 25 in equivalence
partitioning, 16 in random testing.

Nothing merged, so the 0/100 rule pays nothing: **5 points remain against an
ideal of 16.5**, 11.5 ahead.

### Three decisions the plan did not make

The implementation plan names `cli/menu.py` and specifies almost nothing about
it, so three things were settled in the tests before any code existed.

**The console is a parameter.** `run(read=input, write=print, history_path=…)`
defaults to the real pair, so `main.main()` calls `run()` with nothing and the
tests pass a scripted list. The plan's draft tests assumed `capsys` and a
monkeypatched `stdin`; the deciding argument against it is that **`run` is the
only function in this project that cannot be called twice with the same
arguments and behave the same way** unless its input is one of those arguments,
and every suite in the repository relies on that property.

`print` therefore appears exactly once in the codebase, as a default argument.

**`handle_review_choice` returns text and never raises.** `review_file` raises
`OSError` for a path that is not there, which is right for a library and wrong
for a menu — a typo should cost a line of output, not the session. This
function is the boundary between the two conventions and the only place in the
project that turns an exception into a sentence.

**`apply_threshold_change` takes the value as typed text and returns a bool.**
Converting it is part of judging it: `"abc"`, `"4.5"`, `"1e3"`, `"0x10"`, `"+"`
and `""` all have to be refused without raising. The sharpest invariant in the
random suite is that **no sequence of menu input can produce a configuration
`Thresholds.validate` would reject**, which is the property that fails if the
menu ever writes a value before judging it.

### Two things raised and not settled

**Issue #68 is assigned to Gunjan with label `m1`**, although the sprint backlog
assigns US39 to Saaket and the capacity table gives him three stories and 13
points. Created from an assignment that was not checked against the backlog.
The implementation plan files the menu's tests under Harshita, which is a third
answer; the backlog is the sprint commitment and the work follows it.

**Three members have no story this cycle.** All 5 remaining points are
Saaket's, so Gunjan, Kasam and Harshita have nothing assigned for 16–18
December. Raised for the review on 20 December.

### Stand-up

**Saaket**
- Since yesterday: US39 — failing tests in both black-box packages, observed
  failing. 41 tests over a menu whose console is a parameter
- Tomorrow: the implementation, and `main` wired to it
- Impediments: none

**Gunjan, Kasam, Harshita**
- No story this cycle. Available for review and for the hardening items raised
  at cycle 2's close
- Impediments: none, but the idle capacity is a planning question for the
  review rather than a daily one

## 2026-12-17 (Sprint 3, day 8)

### `python main.py` is a program

`cli/menu.py` implemented and `main.main()` wired to `run()`. All 41 of
yesterday's tests pass on the first run against the implementation, and the
suite is at **1932 tests with 747 statements at 100%** — up from 657, the
largest single-commit growth in the runtime this sprint.

Driven by hand through all five options: the thresholds listed, `0` refused for
`param_limit`, `nesting_limit` accepted at 2, a file reviewed, the same file
reviewed twice to produce `Compared with the last review: UNCHANGED`, a missing
path answered with `Cannot read file:` and no end to the session, and EOF
exiting without a traceback.

Nothing merged, so **5 points still remain against an ideal of 11.0**.

### The coverage gate found a missing partition

The implementation landed at 99%: one uncovered line, the `return` taken when
the input ends **while the person is being asked for a new threshold value**.
R10 covered the stream ending at the menu, which is a different equivalence
class from it ending part-way through an option.

One partition added at commit 2, covering all three mid-option prompts, and
recorded in the commit message — the same situation as US09's three partitions
on 9 December, and the second time this sprint that the coverage gate has found
a black-box case the partitioning missed rather than a line of untested code.

### A disagreement between two layers, recorded rather than fixed

`int()` accepts digits outside ASCII, so a threshold typed as an Arabic-Indic
numeral is accepted and stored as the integer it denotes. US34's `_is_count`
deliberately refuses exactly those characters when reading a stored line,
because `str.isdigit()` is true for characters `int()` would reject and a
history must never crash on its own file.

The two are not inconsistent in effect — a value accepted here is written by
`str()` as ASCII and read back without complaint — but **the two layers disagree
about what a digit is**, and that is worth knowing before anyone compares them.

### Stand-up

**Saaket**
- Since yesterday: US39 implemented, `main` wired, all five options driven by
  hand. One equivalence partition added to close a 99% coverage gap
- Tomorrow: the three white-box suites and the symbolic section
- Impediments: none

**Gunjan, Kasam, Harshita**
- Reviewing; no story this cycle
- Impediments: none

## 2026-12-18 (Sprint 3, day 9)

### No work was done, and no stand-up was held

US39's white-box suites and symbolic section were not written. **5 points
remain against an ideal of 5.5**, so the sprint is level with the line for the
first time since day 3 — not through overrun but through a day of nothing.

Recorded as it happened rather than back-filled. The work was written on
Saturday 19 December and is dated there; it was not backdated to today, because
nothing existed today to date. The contrast with day 7 — whose commit was run a
day late but whose work existed, and which is dated 16 December accordingly —
is the whole of the team's dating rule, and it is settled in the retrospective.

Capacity was not the constraint: the sprint was 11 points ahead of the line
yesterday and the remaining work was one session. **The project's work is driven
by a daily session, and a day without a session produces nothing.** Second
missed day of the sprint, and the second item for the retrospective about
attention rather than effort.

## 2026-12-19 (Sprint 3, recovery session and close)

### US39 closes the sprint at 55 of 55

Commit 3 on `feature/ssl21-us39-run`: **65 white-box tests** across branch
coverage, symbolic execution and concolic testing, and the ninth section of
Saaket's symbolic-execution document. PR `#73` reviewed by Harshita and merged.

**Sprint 3 is complete: 55 of 55 points, nothing carried.** The suite stands at
**1997 tests**, up from 1305 at the end of Sprint 2, with 747 statements at
100% statement coverage.

### Three findings from the last story

**The first function in the project whose termination is a property of its
input.** Every loop analysed in thirty-two stories runs over a sequence already
in memory and terminates because that sequence is finite — a fact about the
program. `while True:` terminates because the person quits or the answers run
out, and the obligation is discharged differently: every path through the body
either returns or consumes an answer, so n answers give at most n + 1
iterations. For an infinite sequence it does not terminate, **and that is the
specification** — a menu that stopped on its own would be a menu with a bug.

**Two more dead branches, of the kind US36b introduced.**
`Thresholds.validate` refuses a value that is not an `int` and refuses a `bool`
specifically, and neither guard is reachable through the menu, because the value
comes from `int()` whose postcondition forbids both. That makes five dead
branches in the project, in two kinds — two proved from an unsatisfiable system
and three from a callee's postcondition.

**The one refused negation that proves nothing is dead.** Negating "the answers
are exhausted" asks for a session that never ends, which is satisfiable by a
person and by no finite test. Unlike US13's, US09's and US36b's refusals, this
one does not establish unreachability — the path is reachable, just not by any
terminating input. It is the clearest limit of the technique the project found,
and the property is checked in the black-box suite as its contrapositive.

### Saaket is the first member to finish nine functions

US39 is the ninth section in his document: US11, US19, US21, US22, US23, US24,
US26, US38 and US39. **The other three are at eight each**, and the 35 points
dropped on 6 December were US25 and six COULD stories — the ninth stories of
exactly those three members. Saaket kept his because US39 was added at the same
review.

Raised at the review held immediately after this session, and it is the most
consequential item carried out of it.

### Stand-up

**Saaket**
- Since Thursday: US39's three white-box suites and the symbolic section. PR
  `#73` merged. Nine of nine functions complete
- Next: the hardening items, and the report
- Impediments: none

**Harshita**
- Since Thursday: reviewed US39 and merged it
- Next: the CMMI audit's Sprint 3 figures, which now exist
- Impediments: none

**Gunjan**
- Since Thursday: nothing committed. Day 9 was lost
- Next: Defects 10–12 in the README, and scoping the `classify_line` fix
- Impediments: none. The missed day is a retrospective item, not an impediment

**Kasam**
- Since Thursday: nothing committed
- Next: deciding whether the continuation-line nesting fault is fixed or
  documented
- Impediments: none
