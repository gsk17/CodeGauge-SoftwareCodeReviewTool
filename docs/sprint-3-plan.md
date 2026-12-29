# Sprint 3 — proposed plan

**7–20 December 2026 · 9 working days · the last sprint before hardening**

> **Status: a recommendation, not an agreed backlog.** Nothing here is decided
> until the Sprint 2 review on Sunday 6 December and planning on Monday 7
> December. Story points below are estimates used to produce the hours
> arithmetic; **planning poker sets the real ones**, as it has every sprint, so
> that the estimate is evidence rather than agreement with a number someone
> wrote down first.
>
> This file is deliberately untracked. The agreed outcome belongs in
> `docs/scrum/sprint-3-backlog.md`.

---

## 1. The recommendation in one line

**Commit 55 points. Add Task 9 to the backlog as three stories, split US36 in
two, move US36 to Harshita, and drop the six COULD stories plus US25.**

Forecast **≈77 hours against 80 of capacity**, and it delivers a tool that
actually runs.

---

## 2. Why the obvious options do not work

### Full scope — 77 points, ≈105 hours

Over capacity by a third. The figure everyone has been quoting, "77 points
against 48 of measured capacity", **understates the problem**, because it treats
all points as equal and Sprint 3's are not.

| | Points that are *first of their kind* |
|---|---|
| Delivered so far | 27 of 119 — **23%** |
| Sprint 3, full scope | 40 of 77 — **52%** |

Sprint 2's measurement produced the rates that make this calculable:

| Group | Stories | Points | Hours | h/point |
|---|---|---|---|---|
| First of its kind | 6 | 27 | 44.0 | **1.63** |
| Another instance of a shape | 18 | 92 | 100.5 | **1.09** |

Mean h/point by *size* across the same 24 stories is flat — 1.27 at 3 points,
1.19 at 5, 1.22 at 8. **Size explains almost nothing; novelty explains a factor
of 1.5.**

So: 40 × 1.63 + 37 × 1.09 = **≈105 hours**.

### A clean MoSCoW tier drop — 50 points, ≈66–70 hours

Fits on hours and fails on substance, because **Task 9 is not in the backlog at
all.** Sprint 3 would end with 161 points of tested functions and
`python main.py` still printing a banner.

It also rebalances badly: every one of Harshita's Sprint 3 stories is COULD, so
a clean tier drop leaves her with nothing while Gunjan holds both MUSTs
including the 13-point `save_review`/`load_history`.

### MUST + SHOULD + Task 9 — ≈86 hours

7% over. A stretch worth taking in Sprint 1; not on the last sprint, with the
report and video behind it.

### So one SHOULD has to go

**US25 `rule_duplication` is the right one.** The cost is contained: US17 still
computes the duplication percentage and the report still shows it — it is simply
not raised as a finding. A visible number instead of a flagged issue is a real
loss, and a small one beside having no CLI.

It is the **first stretch item back in** if cycles 1 and 2 run to plan.

---

## 3. Three backlog changes to agree at planning

### 3.1 Task 9 becomes three stories

The implementation plan specifies it fully — `review_file`, `format_report`,
`run()`, four sample files, and failing tests already drafted — and calls it
*"group plumbing, thin by design"*. Thin or not, it is the integration layer,
and it currently has **no story, no points, no owner and no sprint slot.**

| New | Function | Module | Est. | Owner |
|---|---|---|---|---|
| US37 | `review_file(path, thresholds) -> ReviewReport` | `cli/` | 5 | Gunjan |
| US38 | `format_report(report) -> str` | `cli/formatter.py` | 3 | Saaket |
| US39 | `run()` — the menu loop | `cli/menu.py` | 5 | Saaket |

US08 merging on 4 December removed the last blocker on `scan_file`, which is
what all three consume. The dependency is clear; only the decision is missing.

### 3.2 US36 splits in two

13 points is the largest story in the project, and it is two distinct
functions — appending a report's lines to `reviews.dat`, and reading the file
back, parsing each line and assembling reports while reporting the rejected
ones.

| Split | Function | Est. |
|---|---|---|
| US36a | `save_review` | 5 |
| US36b | `load_history` | 8 |

Eight points is the largest size this project has evidence behaves well: the
five closed 8-pointers range 0.88–1.63 h/point, where the single 13-pointer has
never been attempted.

### 3.3 US36 moves from Gunjan to Harshita

It lives in `core/storage.py` — the module Harshita built through US33
`serialise_report` and US34 `parse_record_line`, whose format she designed and
whose tag asymmetry she documented. **Gunjan writing read-and-write for a format
he did not design is the wrong split**, and it is also what makes the per-member
hours work.

---

## 4. The plan

### 4.1 Cycles

Three cycles of three days, the rhythm that produced 19, 18 and 26 points in
Sprint 2 — failing tests, implementation, then white-box cases and the merges.

| Cycle | Days | Dates | Gunjan | Kasam | Saaket | Harshita | Pts |
|---|---|---|---|---|---|---|---|
| **1** | 1–3 | Tue 8 – Thu 10 | US09 `scan_file` (8) | US15 `function_length_rating` (8) | US24 `rule_line_length` (5) | US36a `save_review` (5) | **26** |
| **2** | 4–6 | Fri 11 – Tue 15 | US37 `review_file` (5) | US18 `complexity_rating` (8) | US38 `format_report` (3) | US36b `load_history` (8) | **24** |
| **3** | 7–9 | Wed 16 – Fri 18 | end-to-end verification | end-to-end verification | US39 `run()` menu (5) | end-to-end verification | **5** |

**55 points.**

### 4.2 Hours, by member

Capacity is 80 hours a sprint, 20 per member.

| Member | Cycle 1 | Cycle 2 | Cycle 3 | Total | vs 20 h |
|---|---|---|---|---|---|
| Gunjan | 13.0 | 8.2 | — | **21.2** | +1.2 |
| Harshita | 8.2 | 13.0 | — | **21.2** | +1.2 |
| Saaket | 4.5 | 4.9 | 8.2 | **17.6** | −2.4 |
| Kasam | 8.7 | 8.7 | — | **17.4** | −2.6 |
| | | | | **77.4** | **−2.6 of 80** |

Derived from the measured rates: firsts at 1.63 h/point, repeats at 1.09, and
the rule cluster at 0.90 for a five-point rule — a rate that predicted US23 at
4.5 hours and was right to the half hour.

| Story | Pts | Kind | Rate | Hours |
|---|---|---|---|---|
| US09 `scan_file` | 8 | first | 1.63 | 13.0 |
| US36a `save_review` | 5 | first | 1.63 | 8.2 |
| US36b `load_history` | 8 | first | 1.63 | 13.0 |
| US37 `review_file` | 5 | first | 1.63 | 8.2 |
| US38 `format_report` | 3 | first | 1.63 | 4.9 |
| US39 `run()` | 5 | first | 1.63 | 8.2 |
| US15 `function_length_rating` | 8 | repeat | 1.09 | 8.7 |
| US18 `complexity_rating` | 8 | repeat | 1.09 | 8.7 |
| US24 `rule_line_length` | 5 | rule | 0.90 | 4.5 |
| | **55** | | | **77.4** |

**Six of the nine are firsts** — 34 of 55 points, 62%. That is higher than the
full scope's 52%, because the cheap repeats were in the COULD tier. The sprint
is smaller in points than Sprint 2's 63 and comparable in hours, and that is the
whole shape of it.

### 4.3 Burndown

Ideal 5.5 points a day over 10 days.

| Day | Date | Ideal | Planned actual | |
|---|---|---|---|---|
| 0 | Mon 7 Dec | 55.0 | 55 | planning |
| 1 | Tue 8 | 49.5 | 55 | cycle 1 opens |
| 2 | Wed 9 | 44.0 | 55 | |
| 3 | Thu 10 | 38.5 | **29** | cycle 1 merges, 26 pts |
| 4 | Fri 11 | 33.0 | 29 | cycle 2 opens |
| 5 | Mon 14 | 27.5 | 29 | |
| 6 | Tue 15 | 22.0 | **5** | cycle 2 merges, 24 pts |
| 7 | Wed 16 | 16.5 | 5 | cycle 3 opens |
| 8 | Thu 17 | 11.0 | 5 | |
| 9 | Fri 18 | 5.5 | **0** | sprint complete |
| 10 | Sun 20 | 0.0 | 0 | review and retrospective |

Closes on day 9, as Sprint 1 and Sprint 2 both did. The sawtooth is the 0/100
rule, as before.

---

## 5. Why cycle 3 looks light, and why that is deliberate

**The sprint is front-loaded by dependency.** `run()` cannot be written until
`review_file`, `format_report`, `save_review` and `load_history` all exist, so
the menu is pinned to the last cycle and only one person is on a story.

The other three are not idle. **Cycle 3 is where the tool is run against the
four sample files**, which is work no story has ever covered. The
implementation plan's Review Focus items are all end-to-end behaviours:

1. a non-existent or unreadable path at menu item 1 — must print
   `Cannot read file: <path>` and return to the menu, not raise
2. an empty source file — `comment_ratio_percent(0, 0)` returns 0, the report
   shows 0 functions and score 100
3. a source file with no function definitions — a valid `ReviewReport` with an
   empty record list, score 100, grade `A`
4. a negative, zero or non-numeric threshold at menu item 4 — rejected with a
   message, previous value kept

None has ever been executed, because until cycle 2 closes there is nothing to
execute them against.

Cycle 3 is also the slack. If cycles 1 or 2 overrun, it absorbs them; if they
run to plan, **US25 `rule_duplication` comes back in.**

---

## 6. Sequencing and dependencies

```
US08 count_parameters  (merged 4 Dec)
US03 depth_from_indent (merged 1 Dec)   ──┐
US01/US02/US07 scanner (Sprint 1)       ──┴──>  US09 scan_file
                                                      │
US33 serialise_report  (merged 1 Dec)  ──┐            │
US34 parse_record_line (merged 4 Dec)  ──┴──> US36a/b storage
                                                      │
                     rule_* ×5, score_from_issues, grade_band
                                                      │
                                                      v
                                   US37 review_file ──> US38 format_report
                                                      │
                                                      v
                                                US39 run() menu
```

- **US09 must land in cycle 1.** Everything in cycles 2 and 3 consumes it.
- **US36a before US36b** is natural but not required; both depend only on the
  format US33 and US34 already fixed.
- **US15, US18 and US24 are independent of all of it** and can run in any cycle,
  which is why they sit alongside the critical path rather than on it.
- **Correction to an earlier note:** US06 `line_length_grade` does *not* have to
  precede US24 `rule_line_length`. The rules take a measurement and a limit; the
  grade is a parallel presentation, exactly as `max_nesting_depth` sits beside
  `rule_nesting`. Dropping US06 does not block US24.

---

## 7. Deviations from the implementation plan, with reasons

| Plan says | Proposed | Why |
|---|---|---|
| Sprint 3 is 65 points | 77 in the backlog, 55 committed | the plan's calendar is stale; `scripts/stories.tsv` is what the project has worked to since Sprint 0 |
| US36 is M1's (Gunjan) | Harshita | `core/storage.py` is hers through US33 and US34 |
| Formatter tests under M1 | Saaket | capacity — Gunjan carries `scan_file` and `review_file`, the two heaviest integration pieces |
| Menu tests under M4 | Saaket | capacity — Harshita carries both storage stories at 21.2 h |
| Task 9 is a task, not stories | three stories with points | plumbing without a slot arrives last or not at all |

**The plan's calendar needs correcting before it is quoted in the review.** Its
table says Sprint 3 is 65 points and its project total is 192; the backlog says
77 and 196.

---

## 8. What this leaves undelivered

Seven stories, 35 points:

| Story | Pts | MoSCoW | Owner | What is lost |
|---|---|---|---|---|
| US25 `rule_duplication` | 8 | SHOULD | Saaket | duplication measured and shown, never flagged |
| US16 `maintainability_index` | 8 | COULD | Kasam | no single composite per-function index |
| US06 `line_length_grade` | 5 | COULD | Gunjan | long lines reported by rule, not graded in words |
| US35 `history_statistics` | 5 | COULD | Harshita | no min/max/mean across a file's history |
| US05 `comment_ratio_band` | 3 | COULD | Harshita | comment density as a number, not a word |
| US27 `combine_severities` | 3 | COULD | Saaket | no single worst-severity per function |
| US32 `trend_direction` | 3 | COULD | Harshita | history compares two reviews, no trend across many |

**Every drop is reporting enrichment. None is needed for the tool to work.**

Final position: **174 of 209 points** on a backlog that grew by 13 for Task 9 —
161 of the original 196 plus all 13 new. Both MUST stories delivered, three of
four SHOULDs, every drop from the COULD tier bar one, under measured capacity
pressure with the arithmetic recorded.

That is **MoSCoW working as designed**, which is stronger evidence than a sprint
that silently misses, and it is the requirements-management story for the CMMI
pack.

---

## 9. Risks

**`scan_file` is the single point of failure.** It is the first function that
reads a file rather than consuming integers, everything downstream waits on it,
and it is where the two documented scanner limitations meet real source for the
first time — the multi-parameter lambda default counted one too high, and the
unmatched bracket kind accepted. Neither occurs in importable Python, so the
risk is that a *sample file* trips one.

**62% of committed points are firsts**, against 23% across everything delivered.
The 1.63 h/point rate comes from six stories; it is the best estimate available
and it is six data points.

**Gunjan and Harshita have no slack**, both at 21.2 hours against 20, and both
are on the critical path. Kasam and Saaket carry the spare capacity, and neither
can take storage or scanner work without the context cost that makes it slower
than doing it in-module.

**The menu is pinned to cycle 3** by dependency, so a cycle-2 overrun pushes it
into the last two days of the sprint. If cycle 2 slips, the mitigation is to
drop `format_report` to a plain listing and keep the menu, not the reverse — a
tool that runs with ugly output demonstrates; a pretty formatter with no menu
does not.

**End-to-end verification has never been done.** Three sprints of unit-level
confidence say nothing about whether the pipeline composes. The four Review
Focus behaviours are the first integration tests the project will have.

---

## 10. Definition of Done — no addition; three lines to actually follow

Sprint 2 ended with two cards in the wrong column and one issue closed by the
wrong pull request. **The Definition of Done already required both** — line 45,
*"The issue is closed and the board card moved to Done."*

An earlier draft of this plan said the DoD was silent on it and proposed adding
a line. That was wrong. Checking the file rather than trusting the memory found
three lines skipped, all of which already existed:

| Line | Text | Met in Sprint 2? |
|---|---|---|
| 44 | hours logged as a comment on the issue | **No** — amended at the retrospective to name the time-log files, which is where the hours have always been |
| 45 | the issue is closed and the card moved to Done | **No** for US31 and US33 |
| 53 | the burndown data has a row for every working day | **No** — the CSV stopped at day 1 |

The root cause is documentation drift, not indiscipline: **the Definition of
Done blocks in our pull request bodies are a paraphrase written from the code
rather than a copy of the checklist**, and the paraphrase dropped lines 44 and
45. A reviewer checking a PR against its own block would pass it.

**For Sprint 3:**

1. The PR body's Definition of Done is **copied from `definition-of-done.md`**,
   not written from the code.
2. Before merging, check the PR sidebar shows the linked issue under
   **Development**. If it is blank or names something unexpected the number is
   wrong, and it costs nothing to fix at that point. The real issue numbers are
   in §12.
3. One person owns the burndown CSV each day — or it is generated from the
   markdown table and one of the two is deleted.

---

## 11. Open items carried into Sprint 3

From Sprint 2's analysis, none of them blocking:

1. **`Thresholds.validate` has a floor and no ceiling.** `comment_ratio_min =
   150` is accepted, cannot be satisfied by any file, and reports every file as
   MINOR rather than announcing itself. Found by US23's symbolic execution.
2. **The justification beside `MIN_SEVERITY_LIMIT` is now false.** It says
   `comment_ratio_min` is exempt because it is "compared directly, never
   banded"; US23 bands it. The exemption still holds — a bounded shortfall loses
   no information — but the note needs correcting on `main` in its own commit.
3. **US23's band sizes are inverted relative to the max-rules.** CRITICAL is
   `1/minimum` of failing inputs here and the commonest severity there, and
   `score_from_issues` weights them identically.
4. **US34's tag asymmetry affects US36b directly.** A `FUNC` line whose tag is
   corrupted to `REPORT` parses successfully with wrong semantics. If
   `load_history` assembles records by tag, that line lands in the wrong list
   and the reconstructed report is **wrong rather than incomplete** — the one
   case where "reject, do not raise" does not protect the caller. **This is a
   design input to US36b, not a defect to fix separately.**
5. **The burndown is kept twice** — `burndown-data.csv` and
   `burndown-and-velocity.md` — and only one was updated daily in Sprint 2.
   Drive one from the other, or delete one.

Outside the sprint and overdue:

6. **`README.md:6` still carries the collaborator placeholder.** Highest-risk,
   lowest-effort item in the project: if a marker cannot open the repository,
   none of the 1305 tests count.
7. **The implementation plan is untracked** — 55 KB governing sixteen tasks, not
   in git, in a module assessed on process.
8. **`docs/cmmi/level2-audit.md` needs rewriting** before it is submitted; it
   describes a finished project with fabricated Sprint 3 data.

---

## 12. Reference — Sprint 3 issue numbers

Issues are **not** in `scripts/stories.tsv` row order. The real mapping:

| Story | Issue | | Story | Issue |
|---|---|---|---|---|
| US05 | #29 | | US09 | #34 |
| US32 | #30 | | US15 | #35 |
| US35 | #31 | | US16 | #36 |
| US36 | #32 | | US18 | #37 |
| US06 | #33 | | US24 | #38 |
| | | | US25 | #39 |
| | | | US27 | #40 |

US37, US38 and US39 will need issues creating at planning. **#13–#16 are pull
requests, not issues** — GitHub shares one number space between them, which is
why they are absent from any issue listing.

---

## 13. Ceremonies

| When | What |
|---|---|
| Sun 6 Dec | Sprint 2 review and retrospective — the four decisions in §3 plus §11 items 1–5 |
| Mon 7 Dec | Sprint 3 planning: poker on the nine committed stories including the three new ones, then the backlog written to `docs/scrum/sprint-3-backlog.md` |
| Daily | Stand-up note in the scrum log, burndown updated the same day |
| Thu 10, Tue 15, Fri 18 | Merge days — four pull requests each, reviewed in rotation |
| Sun 20 Dec | Sprint 3 review and retrospective |

Review rotation, unchanged: `gsk17` → Kasam, `khm12` → Saaket, `ssl21` →
Harshita, `hcg22` → Gunjan.

---

## 14. After Sprint 3

| Phase | Dates | Days |
|---|---|---|
| Hardening — coverage gate, symbolic write-ups, measurement artifacts, CMMI pack | Mon 21 – Sun 27 Dec | 5 |
| Report (≤5000 words), video, packaging, lab verification | Mon 28 Dec – Sun 3 Jan | 5 |
| **Submit** | **Mon 4 Jan 2027, 17:00** | |

The hardening week is the exposure. If Sprint 3 overruns it eats that week, and
the CMMI pack and the symbolic write-ups are what get squeezed — both assessed,
both hard to do quickly. **Committing 55 points rather than 77 is what protects
it.**

---

## 15. Summary of what to take to planning

1. **Scope 55 points, not 77.** Forecast 77.4 hours against 80.
2. **Add Task 9 as US37, US38 and US39**, and record it as a tracked backlog
   change rather than a silent one.
3. **Split US36** into `save_review` (5) and `load_history` (8).
4. **Move US36 to Harshita**; move the formatter and menu to Saaket.
5. **Drop US25 and the six COULD stories** — 35 points, all reporting
   enrichment, with US25 named as the first stretch item back in.
6. **Correct the implementation plan's calendar** before it is quoted.
7. **Add the board line to the Definition of Done.**
