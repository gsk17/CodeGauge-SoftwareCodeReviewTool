# Sprint 2 Retrospective

**Date:** 6 December 2026
**Attending:** Gunjan, Kasam, Saaket, Harshita

The retrospective inspects the **process**, not the product - how the team worked,
and what one change it will make next sprint. Keep it honest: a retrospective that
records nothing to improve is evidence of nothing.

## 1. What went well

- **The three-day cycle held, and it made the burndown legible.** Three cycles of
  four stories — failing tests, implementation, then white-box cases and the
  merges — returned the actual line to within one point of the ideal twice, on
  day 3 (−0.1) and day 6 (+0.8). Sprint 1's chart has a lost Friday and an
  unplanned Sunday session in it; this one has neither.

- **Every member landed their commitment exactly full**, and the split was far
  more even than Sprint 1's: 11/11, 18/18, 13/13, 21/21.

- **Symbolic execution found things no test suite would have.** Three defects
  this sprint change the answer without changing the path, so no coverage
  measure is deficient while any is missing — the lambda default in US08, the
  unsatisfiable `comment_ratio_min` in US23, the tag asymmetry in US34. A fourth
  was caught before it shipped: `str.isdigit()` would have broken
  `parse_record_line`'s only promise.

- **Writing decisions down at the point of decision paid off twice.** US13's cap
  operator and US33's missing escaping were both recorded as deliberate choices
  with their reasoning; when US34 needed to reject an unescaped delimiter, the
  argument was already written and did not have to be rediscovered.

## 2. What did not go well

- **The sprint goal was never checked against the backlog.** "The rule set is
  complete and a review can be written to and read back from the history file"
  described a state two sprints' worth of stories away from what we committed —
  `rule_line_length`, `rule_duplication` and `save_review`/`load_history` have
  all been Sprint 3 stories since Sprint 0. We delivered 63 of 63 points and did
  not meet the goal, **and no measure we track would ever have told us**: the
  burndown, velocity, CPI and SPI all look at points, not at the goal.

- **Four commits landed on the wrong branch on 3 December.** A modified file left
  in the working tree blocked three `git checkout` calls; the errors scrolled
  past inside pasted command blocks and each commit ran on whichever branch was
  current. Recovery was three cherry-picks, a `reset --hard` and one
  `--force-with-lease` push. It cost about forty minutes and was only safe
  because no pull request was open on that branch yet.

- **The board was out of step with the repository for eight days.** US31 sat in
  *In Review* from 26 November and US33 in *Backlog* from 1 December, both
  merged. The root cause was a wrong issue number in a `Closes` line: PR #57
  closed #32 — a Sprint 3 story — and left US33's #27 open. **The Definition
  of Done requires both** (line 45), so two stories were merged without meeting
  it and nobody noticed for eight days.

- **The burndown is kept twice and only one copy was maintained.**
  `burndown-data.csv` is appended by `scripts/daily_scrum.sh` at each stand-up
  and stopped after day 1. The daily record survived in
  `burndown-and-velocity.md`, whose commit history proves it, but the CSV's rows
  for days 2–10 were reconstructed on 4 December — so the chart is accurate and
  not contemporaneous, and the README says so.

## 3. What we learned from the measurement

**CPI moved for the first time: 1.70 → 1.65.** Since the budget is a flat 2
h/point, CPI here is exactly `2 ÷ h/point`, so any CPI movement is an h/point
movement. The per-cycle figures show a trend rather than noise: **1.77, 1.64,
1.49.**

**It is not slowing down. It is the novelty mix.** Splitting all twenty-four
closed stories by whether each was the first of its kind:

| Group | Stories | Points | Hours | h/point |
|---|---|---|---|---|
| First of its kind | 6 | 27 | 44.0 | **1.63** |
| Another instance of a shape | 18 | 92 | 100.5 | **1.09** |

Mean h/point by *size* is flat — 1.27 / 1.19 / 1.22 at three, five and eight
points. **Size explains almost nothing; novelty explains a factor of 1.5.**

**The implication is that CPI is healthy and irrelevant to our actual
constraint.** The project is at 61% of budget and, at full Sprint 3 scope, 131%
of capacity. `BAC / CPI` gives an EAC of 238 hours; pricing the remaining work
by novelty gives 250, because the standard formula assumes the remaining work
resembles the completed work and Sprint 3 is **52% firsts against 23% so far.**

CPI compares actual against *budget*. The binding constraint is *capacity*, and
no EVM index measures it. **That is a finding about the framework, not about the
project**, and it is worth a paragraph in the report.

**Two predictions were made in-sprint and both are on record.** The rule cluster
predicted US23 at 4.5 hours on 1 December and it came in at 4.5 — the project's
first successful hours prediction. Against that, the day-7 reading that US17
"has the shape of a three-pointer" was wrong: its eight-point estimate was
right, at the project rate. **Shape predicts the code; novelty predicts the
cost.**

## 4. Action for Sprint 3

| Action | Owner | How we will know it worked |
|---|---|---|
| **At planning, classify every story as a *first of its kind* or *another instance of a shape*, name the precedent for the repeats, and price firsts at 1.63 h/point and repeats at 1.09.** Then commit to the hours, not to the points. | **Gunjan** (runs planning) | At the Sprint 3 retrospective, compare forecast hours against actual hours per story. Sprint 2's forecast error at the sprint level was unmeasurable because no hours forecast was made. If the per-story forecast lands within ±25% for two-thirds of the stories, the action worked. |

**Why this one.** It is the direct successor to Sprint 1's action and it fixes
that action's measured failure mode (§5). It is the only candidate that responds
to a measured finding, and the only one checkable with a number.

**Why not the other two candidates.** Adding the board line to the Definition of
Done is worth doing and is done below — it is a rule change, not a change in how
the team works. Driving the burndown markdown from the CSV is a tooling fix that
one person does once.

## 5. Previous sprint's action

| Action from Sprint 1 | Did it work? | Evidence |
|---|---|---|
| At Sprint 2 planning, name for each story the merged function it most resembles, and let that inform the estimate. Owner: Gunjan. Success test: does it narrow the hours-per-point spread *within* each point value? | **Partly — and the failure is informative** | below |

Applied at the day-1 stand-up on 24 November to cycle 1's four stories: **three
of four correct.** US14 was compared to `grade_band`, a sound comparison of
shape, but `grade_band` is a three-point story and US14 a five-pointer, so the
prediction imported an hours figure from a story of a different size and came in
71% low. *When the analogy and the point value disagreed, the point value won.*

The agreed success test was the within-size spread:

| Point value | Sprint 1 range | Sprint 2 range | |
|---|---|---|---|
| 3 | 2.5–5.0, factor **2.0** | 2.5–3.5, factor **1.40** | narrowed ✅ |
| 5 | 4.5–6.0, factor **1.33** | 4.5–8.0, factor **1.78** | widened ❌ |
| 8 | 7.0–9.5, factor **1.36** | 9.5–13.0, factor **1.37** | unchanged |

**The five-point widening is entirely US33 and US08, both at 8.0 hours and both
firsts of their kind.** There was no merged function to name as a precedent,
because nothing like either had been built. The analogy did not fail — it was
unavailable, and we estimated them as if it were.

So the action works where a precedent exists and is silent where one does not,
**which is exactly the gap Sprint 3's action closes** by classifying the story
first and only then looking for a precedent.

## 6. Definition of Done

**No. Three lines were skipped, and the Definition of Done already required all
three.**

The first draft of this section said the DoD was silent on the issue and the
board and needed a new line. That was wrong, and checking the file rather than
trusting the memory is what caught it. The lines exist:

| Line | Text | Met? |
|---|---|---|
| 44 | *Hours spent are logged as a comment on the issue, feeding the EVM actual cost.* | **No** — hours live only in `time-full.md` and `time-log.md` |
| 45 | *The issue is closed and the board card moved to Done.* | **No** for US31 and US33 |
| 53 | *The burndown data has a row for every working day.* | **No** — `burndown-data.csv` stopped at day 1 |

> **Note added 23 December.** `time-full.md`, named in the row above and below,
> no longer exists. It was deleted once the provenance question it raised was
> settled: it was untracked, had no commit history and marked 39 of its 40 rows
> `est.`, so it could not evidence point-of-work logging. Actual Cost now has a
> single source, [time-log.md](../measurement/time-log.md). The rows above are
> left as they were written on 6 December.

So the problem is worse than a missing rule and easier to fix: **we have a
thirteen-item per-story checklist that nobody walks.**

### Why it was skipped

The Definition of Done sections in our pull request bodies are a **paraphrase**
of the real checklist, written from the code rather than copied from
`definition-of-done.md` — and the paraphrase dropped lines 44 and 45. Every PR
this sprint carried a DoD block that looked complete and was missing two items,
so a reviewer checking the PR against its own checklist would pass it.

That is a documentation-drift failure, not a discipline failure, and it is the
kind that gets worse silently.

### Agreed, effective Sprint 3

1. **The PR body's Definition of Done is copied from `definition-of-done.md`,
   not written from the code.** If the checklist is long, that is the
   checklist's problem, not the PR's.
2. **Before merging, check the pull request sidebar shows the linked issue under
   *Development*.** If it is blank or names something unexpected, the number is
   wrong and it costs nothing to fix at that point. The real issue-number
   mapping is in `docs/sprint-3-plan.md` §12 — deriving it from
   `scripts/stories.tsv` row order is what caused the error, because the issues
   are not in that order.
3. **Line 44 is retrospectively unmeetable for the 24 closed stories** and
   should not be back-filled. Twenty-four issue comments written in one sitting
   on 6 December would be worse evidence than none: the hours are recorded, in
   `time-full.md` at the point of work and in `time-log.md` at each close, and
   the commit history of the second shows when. **Amend line 44 to name those
   files as the record**, rather than pretend the issue comments happened.

No new line is added. One line is corrected to match where the data actually
lives, and two are enforced by a habit rather than by hope.

## 7. Decisions taken at this meeting

### 7.1 The EVM baseline — held at 392 hours for the second time

CPI is 1.65 and the 2 h/point rate is wrong by roughly 65%. The baseline stays,
for the reason the Sprint 1 retrospective gave and one new one: **re-baselining
now would hide the only interesting thing the cost data has shown.** A baseline
re-cut to 1.2 h/point would put CPI near 1.0 and the novelty effect would vanish
into the noise, where against a fixed baseline it is visible as a 1.77 → 1.49
drift across three cycles.

### 7.2 Hours forecasting is added to planning, alongside points

Points stay — they are what the burndown and velocity are built on. From Sprint
3, planning also produces an **hours forecast per story** from the novelty
classification, and the sprint commits to the scope that fits 80 hours rather
than to a point total.

This is what reopened Sprint 3's scope. The 80-hour capacity trigger did not
fire — Sprint 2 came in at 78.5 — and the scope was reopened anyway, because the
trigger measures the sprint that has finished and the forecast measures the one
about to start.

### 7.3 The novelty rates are provisional

1.63 and 1.09 h/point come from six stories and eighteen. They are the best
estimates available and they are six data points. **To be re-checked at the
Sprint 3 retrospective**, when Sprint 3's six firsts will have roughly doubled
the sample.
