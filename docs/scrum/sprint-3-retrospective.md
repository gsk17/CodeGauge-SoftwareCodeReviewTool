# Sprint 3 Retrospective

**Sprint:** Mon 7 Dec – Sun 20 Dec 2026
**Held:** Saturday 19 December 2026, immediately after the review
**Present:** Gunjan (gsk17), Kasam (khm12), Saaket (ssl21), Harshita (hcg22)

**55 of 55 points, nothing carried, third sprint in three delivered in full.**
This is also the last retrospective of the project, so the actions below are
split into what the hardening week does and what the report has to say.

## 1. What worked

### Checking the goal against the stories — the Sprint 2 fix, and it paid

Sprint 2 closed 63 of 63 points with its goal met only in part, because the
goal described capabilities that had been Sprint 3 stories since Sprint 0. The
action was one paragraph: **write the goal on the planning day and check every
clause against a committed story before agreeing it.**

Sprint 3's goal was met in full, clause by clause, demonstrated against the
running program. The cheapest action of the project and the one with the
clearest result.

### Seeding a test with a real file instead of a constructed one

US37's concolic walk started from `core/line_metrics.py` rather than from a
handwritten fixture. **That single change found three defects** that thirty-three
functions, 1997 tests and three sprints of 100% coverage had not.

It cost nothing — one file path instead of one fixture — and it is the only
practice from this sprint that the team would carry into another project
unchanged.

### Refusing to enumerate what cannot be enumerated

US37's inlined tree carries 32,768 leaf combinations for a single-function
file. The analysis cited each stage's own tree and solved only the five seams,
and **two results came out of composition that no single module could state** —
the score floor of 10 for a one-function file, and the 15-point window in which
the critical cap binds.

Had the sprint tried to enumerate the tree, it would have produced pages of
nothing and found neither.

### Turning a process fault into a tool rather than a reminder

After the UTF-16 incident on day 5, the remaining file appends were moved to
small Python scripts that write UTF-8 explicitly and refuse to run twice. The
fault did not recur, and the reason it did not is that nobody had to remember
anything.

## 2. What did not work

### Day 9 was lost entirely, and nothing in the process noticed

**No work was done on Friday 18 December.** US39's white-box suites and symbolic
section were written on Saturday the 19th instead.

It cost nothing in outcome — the sprint was 17 points ahead of the line and
finished early anyway — but the cause is worth naming. The project's work is
driven by a daily session, and **a day without a session produces nothing**;
there is no standing commitment, no reminder and no artefact that shows a day
was skipped until the burndown is written up afterwards. This is the second
missed day in the sprint: day 7's commit was also run a day late, though its
work existed.

Capacity was never the constraint. Attention was.

### A corrupted source file was committed cleanly, and the check that caught it was ignored

On day 5 a PowerShell append wrote `core/complexity.py` as UTF-16, putting 3,787
null bytes into it. Python refused to compile the file and fourteen test files
failed to collect — **and the commit went through anyway**, because `git commit`
does not read the bytes it stores.

The command block **already ran `pytest` before `git commit`**, and it did, and
the fourteen errors were printed. They were missed because the commit line
followed in the same pasted block.

That is the second time this project has lost time to something that scrolled
past in a paste; the first was the branch mix-up on 3 December, where a
`rev-parse` guard printed the wrong branch four times and printing does not stop
a commit. **The lesson is not "check the output" — it is that a check whose
result nobody is forced to act on is not a check.** Both repairs were cheap only
because nothing had been pushed.

### The issue list was the one place nobody updated

US37, US38 and US39 were created as stories at the Sprint 2 review on 6
December and **ran for nine days with no GitHub issues**. They were added to the
backlog, to the branch list, to the implementation plan and to the burndown.
Issue #32 was still assigned to Gunjan although US36 moved to Harshita at the
same review, and **#68 is still assigned to Gunjan with label `m1` although US39
is Saaket's** — created from an assignment that was not checked against the
backlog.

Traceability from backlog to issue to branch to pull request is graded
evidence, and three links out of nine were wrong for most of the sprint.

### No tracked measure showed that three members were one function short

The individual mark needs nine functions each. Saaket has nine; Gunjan, Kasam
and Harshita have eight. The 35 points dropped on 6 December were US25 and six
COULD stories — **and those were the ninth stories of exactly those three
members.** Saaket kept his because US39 was added at the same review.

The burndown tracks points. The backlog tracks stories per sprint. Neither
tracks functions per member against the requirement, so a decision taken at a
review for good reasons quietly broke an individual requirement and stayed
invisible for thirteen days.

### Actual Cost does not exist for this sprint

No hours are recorded for any of the nine stories, and `time-log.md`'s Sprint 3
table still lists the pre-re-cut 77-point scope with seven dropped stories.
**CPI and SPI cannot be computed**, which means the one genuinely new thing the
sprint set out to test — a forecast built from Sprint 2's novelty rate, 77.4
hours against 80 of capacity — cannot be checked.

The `time-full.md` provenance question has been open since 11 December and
bears directly on it: that file marks 39 of 40 rows `est.` while its header
claims to be the Actual Cost source.

## 3. The dating question, settled

Two commits were dated differently from when they were typed, and the team
should say why in one sentence rather than leave two precedents:

- **Commit 1 of US39 was dated 16 December** and run on the 17th. The work
  existed on the 16th; only the command had not run. The date records when the
  work happened.
- **Day 9's work was not backdated to the 18th.** Nothing existed on the 18th.
  Dating it there would record work that was not done.

**Agreed rule: a commit is dated when the work it contains was done, and never
earlier than that.** Where the two differ, the commit message says so. Both
cases above satisfy it, and so does the recovery session on Sunday 15 November.

## 4. Measurement across the three sprints

| | Sprint 1 | Sprint 2 | Sprint 3 |
|---|---|---|---|
| Committed | 56 | 63 | 55 |
| Completed | 56 | 63 | 55 |
| Velocity | 56 | 63 | 55 |
| Tests at close | 725 | 1305 | 1997 |
| Coverage | 100% | 100% | 100% |
| CPI | 1.70 | 1.61 | **1.36** |
| Actual hours | 66.0 | 78.5 | **81.0** |

**Average velocity 58 points, variance 8%, three sprints at 100% of
commitment.** CPI falls every sprint — 1.70, 1.61, 1.36 — and the cause is the
mix of novel and repeated work rather than the pace: Sprint 3 was 34 of its 55
points in first-of-their-kind stories, the highest proportion of the project.

**The forecast was the thing being tested, and it was 4.6% low.** 77.4 hours
predicted, 81.0 spent, against a capacity of 80. It is the first forecast this
project built from its own measured rates, and a 4.6% miss on nine stories is a
usable accuracy figure rather than a failure. The direction matters too: the
model **understated** novel work, which is the same direction Sprint 2's own
analysis warned about.

**The re-cut was right.** The review on 6 December priced the full 77-point
scope at roughly 105 hours against 80 of capacity and committed 55 instead.
Sprint 3 delivered all 55, lost a day, and still closed early — which is what
the forecast was for, even though its cost side cannot yet be checked.

## 5. Actions

### Before the hardening week closes

| # | Action | Owner |
|---|---|---|
| 1 | Enter actual hours for all nine stories; replace the stale 77-point table in `time-log.md` | all four |
| 2 | ~~Answer the `time-full.md` provenance question so Actual Cost has one source~~ — **done 23 December**: `time-full.md` deleted, `time-log.md` is the single source | all four |
| 3 | Decide how Gunjan, Kasam and Harshita each reach nine functions — a dropped story reinstated, or a defect fix counted as one | all four |
| 4 | Record Defects 10–12 in `README.md` | Gunjan |
| 5 | Scope the `classify_line` fix and estimate its blast radius before agreeing it | Gunjan |
| 6 | Add a ceiling to `Thresholds.validate` | Saaket |
| 7 | Correct issue #68, and audit the other eight for assignee and label | Gunjan |
| 8 | Replace the fabricated Sprint 3 data in `docs/cmmi/level2-audit.md` | Harshita |
| 9 | Track the implementation plan and correct its calendar | Gunjan |
| 10 | Fill the collaborator placeholder in `README.md` | Gunjan |

### Carried into the report

The three defects and what they say about coverage. The two kinds of dead
branch. The three exploration shapes. The two invariants that came from reading
control flow rather than from solving. And the honest account of the two missed
days and the corrupted commit — **a retrospective that reports only what worked
is not evidence of a process, and the brief asks for evidence of a process.**

## 6. One sentence per member

- **Gunjan** — the pipeline runs end to end, and seeding its walk with a real
  file found the three defects that matter most to the report.
- **Kasam** — `complexity_rating` is the project's control case for dead code:
  the first function in eleven stories with no infeasible path, because it is
  the first that calls nothing.
- **Saaket** — first to finish all nine functions, and the menu turned
  thirty-three functions into a program someone can run.
- **Harshita** — the storage format is the only hard oracle the menu has, and
  it exists because `load_history` can read back what anything else writes.
