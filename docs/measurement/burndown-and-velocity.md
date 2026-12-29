# Burndown Charts and Velocity

Project: CodeGauge - CO7095 project #17, Software Code Review Tool

Burndown must be recorded **daily, as the sprint runs**. A chart reconstructed at the end of
a sprint is visible in the commit history of this file, and the rubric asks for evidence.

**The data is recorded at the daily scrum.** The three stand-up answers go into
`docs/scrum/daily-scrum-log.md` and the remaining-points figure into the sprint table below
and into `docs/measurement/burndown-data.csv`, by hand, and both are committed the same day
so the commit date matches the day being recorded.

**The evidence that this happened is this file's own commit history**, which carries
**21 commits on 20 separate dates** between 11 November and 22 December. A burndown reconstructed
at the end of a sprint would be a single commit, and the difference is visible in
`git log -- docs/measurement/burndown-and-velocity.md`.

The CSV is the weaker of the two records and the README says so: for Sprint 2 it was kept
only to day 1, and the rows for days 2 to 10 were reconstructed from this file on
4 December. The markdown table is the contemporaneous record; the CSV is a convenience for
the plotting script.

To draw the chart and fill the tables below:

```bash
python docs/measurement/scripts/burndown.py 1
```

It prints an ASCII chart and a Day/Date/Ideal/Actual/Variance table, and writes
`burndown-sprint<N>.png` if matplotlib is installed.

**Unplanned weekend sessions are recorded but not numbered.** A sprint runs Monday to
Friday over two weeks and is reviewed on the final Sunday, so the last row of each table is
legitimately a weekend date. Two sessions fell outside that calendar — Sunday 15 November,
recovering a lost Friday in Sprint 1, and Saturday 19 December, closing US39 in Sprint 3 —
and both appear as unnumbered rows marked `—`. The plotting script applies the same rule,
so the chart and the table always show the same eleven days.

## 1. How the ideal line is computed

A sprint of P points over D working days burns `P / D` points per day. The ideal remaining
on day *n* is `P - n x (P / D)`. Sprint 1 is 56 points over 10 working days, so the ideal
burn is 5.6 points per day.

## 2. Sprint 1 — 9 to 22 November 2026, 56 points

| Day | Date | Ideal remaining | Actual remaining | Closed that day | Note |
|---|---|---|---|---|---|
| 0 | Mon 9 Nov | 56.0 | 56 | — | sprint planning |
| 1 | Tue 10 Nov | 50.4 | 56 | — | US01 started; three members awaiting repo access |
| 2 | Wed 11 Nov | 44.8 | 38 | US01 US10 US26 US28 | four stories merged, one per member |
| 3 | Thu 12 Nov | 39.2 | 38 | — | US11 started; random-based black-box tests added to the four closed stories |
| 4 | Fri 13 Nov | 33.6 | 38 | — | no work on any story; US11's implementation and the planned starts for US02, US12 and US30 all slipped |
| — | Sun 15 Nov | — | 30 | US11 | unplanned weekend session to recover Friday; US11 merged, and US02, US12, US19 and US30 all started. Not a planned working day, so no ideal figure |
| 5 | Mon 16 Nov | 28.0 | 30 | — | US02, US12, US19 and US30 all implemented; none merged yet, so the 0/100 rule earns them nothing |
| 6 | Tue 17 Nov | 22.4 | 14 | US02 US12 US19 US30 | four stories merged, one per member; 16 points in a day |
| 7 | Wed 18 Nov | 16.8 | 14 | — | US07, US20 and US29 all started; the last three Sprint 1 stories, worth exactly the 14 that remain |
| 8 | Thu 19 Nov | 11.2 | 14 | — | US07, US20 and US29 all implemented; none merged, so the 0/100 rule earns them nothing |
| 9 | Fri 20 Nov | 5.6 | **0** | US07 US20 US29 | all three merged; **sprint complete, 56 of 56 points**, one working day ahead of the burn line |
| 10 | Sun 22 Nov | 0.0 | **0** | — | sprint already closed on day 9; the review and retrospective slipped to 24 Nov |

## 3. Sprint 2 — 23 November to 6 December 2026, 63 points

Ideal burn 6.3 points per day.

| Day | Date | Ideal remaining | Actual remaining | Closed that day | Note |
|---|---|---|---|---|---|
| 0 | Mon 23 Nov | 63.0 | 63 | — | sprint planning; backlog confirmed unchanged from Sprint 0, so nothing committed |
| 1 | Tue 24 Nov | 56.7 | 63 | — | US04, US14, US22, US31 started on day 1, as Sprint 1 did; the backlog's 23 Nov start dates assume work on the planning day. Sprint 1 review and retrospective held today |
| 2 | Wed 25 Nov | 50.4 | 63 | 0 | all four implementations written; nothing closed, so the 0/100 rule pays nothing |
| 3 | Thu 26 Nov | 44.1 | 44 | 19 | US04, US14, US22, US31 merged. **Level with the ideal line for the first time in any sprint** - the step is four stories closing together, not a change of pace |
| 4 | Fri 27 Nov | 37.8 | 44 | 0 | cycle 2 opens - US03, US13, US21, US33 started; the `Thresholds.validate` defect fix committed separately, no points |
| 5 | Mon 30 Nov | 31.5 | 44 | 0 | all four cycle-2 implementations written; nothing merged, so the 0/100 rule pays nothing. `serialise_report` moved to `core/storage.py`, where the backlog had always placed it |
| 6 | Tue 1 Dec | 25.2 | 26 | 18 | US03, US13, US21, US33 merged in #54-#57. **Level with the ideal line for the second time this sprint**; the whole runtime reaches 100% statement coverage, 315 statements |
| 7 | Wed 2 Dec | 18.9 | 26 | 0 | cycle 3 opens - US08, US17, US23, US34 started, 26 points and the heaviest cycle of the sprint; nothing merged, so the 0/100 rule pays nothing |
| 8 | Thu 3 Dec | 12.6 | 26 | 0 | all four cycle-3 implementations written, each module at 100% from its own story's tests; nothing merged, so the 0/100 rule pays nothing. The largest gap of the sprint |
| 9 | Fri 4 Dec | 6.3 | **0** | 26 | US08, US17, US23, US34 merged in #58-#61. **Sprint complete, 63 of 63 points**, one working day ahead of the burn line as Sprint 1 was; suite at 1305 tests, `core/` and `model/` at 401 statements and 100% |
| 10 | Sun 6 Dec | 0.0 | **0** | — | sprint already closed on day 9; review and retrospective held today |

## 4. Sprint 3 — 7 to 20 December 2026, 55 points

Ideal burn 5.5 points per day.

**Re-scaled from 77 points at the Sprint 2 review on 6 December.** The row
ideals below were drafted at Sprint 0 against the full 77-point backlog. The
review priced that scope at roughly 105 hours against 80 of capacity and
committed 55 points instead, adding Task 9 as three stories and dropping US25
and the six COULD stories — 35 points in all. The arithmetic is in
`sprint-3-backlog.md`; the 77-point line is not kept here because the sprint
was never run against it.

| Day | Date | Ideal remaining | Actual remaining | Closed that day | Note |
|---|---|---|---|---|---|
| 0 | Mon 7 Dec | 55.0 | 55 | — | sprint planning; scope re-cut from 77 to 55 |
| 1 | Tue 8 Dec | 49.5 | 55 | 0 | cycle 1 opens — US09, US15, US24, US36a started; nothing merged, so the 0/100 rule pays nothing |
| 2 | Wed 9 Dec | 44.0 | 55 | 0 | all four cycle-1 implementations written, each module at 100% from its own story's tests; nothing merged, so the 0/100 rule pays nothing |
| 3 | Thu 10 Dec | 38.5 | **29** | 26 | US09, US15, US24, US36a merged. **9.5 points ahead of the line** - the first cycle close in three sprints to land below the ideal rather than level with it, because the dependency order front-loaded 26 of 55 points into cycle 1 |
| 4 | Fri 11 Dec | 33.0 | 29 | 0 | cycle 2 opens - US37, US18, US38, US36b started, 24 points; nothing merged, so the 0/100 rule pays nothing and the margin narrows from 9.5 to 4.0 ahead |
| 5 | Mon 14 Dec | 27.5 | 29 | 0 | commit 2 - the four implementations; nothing merged, so the 0/100 rule pays nothing and the margin goes from 4.0 ahead to 1.5 behind. A PowerShell append wrote `core/complexity.py` as UTF-16; rebuilt as UTF-8 and the commit amended before any push |
| 6 | Tue 15 Dec | 22.0 | **5** | 24 | cycle 2 closes - US18, US38, US36b and US37 merged as `#69` to `#72`. **17.0 points ahead of the line**, with only US39 left. Suite at 1890 tests, 657 statements at 100%. Three defects found by reviewing a real file through the finished pipeline |
| 7 | Wed 16 Dec | 16.5 | 5 | 0 | cycle 3 opens - US39 `run()`, the last story; 41 black-box tests observed failing. Nothing merged, so the 0/100 rule pays nothing and the margin is 11.5 ahead |
| 8 | Thu 17 Dec | 11.0 | 5 | 0 | commit 2 - the menu, and `main` wired to it. `python main.py` is a working program for the first time; suite at 1932, runtime from 657 to 747 statements at 100%. The coverage gate found a missing equivalence partition at 99% |
| 9 | Fri 18 Dec | 5.5 | 5 | 0 | **no work done and no stand-up held.** US39's white-box suites were written on Saturday 19 December instead, and are dated there rather than backdated - nothing existed today to date. Level with the line for the first time since day 3 |
| - | Sat 19 Dec | - | **0** | 5 | recovery session: commit 3, 65 white-box tests and the ninth symbolic section, PR `#73` merged. **Sprint complete at 55 of 55**; suite at 1997 tests, 747 statements at 100% |
| 10 | Sun 20 Dec | 0.0 | 0 | 0 | sprint review and retrospective, held a day early on 19 December because all 55 points had merged |

## 5. Velocity

Velocity is points **closed** per sprint — the measure used to forecast the next sprint's
capacity. The 0/100 rule applies: a story carried over earns its points in the sprint it
closes in, not the one it started in.

| Sprint | Committed | Completed | Carried over | Velocity |
|---|---|---|---|---|
| 1 | 56 | **56** | **0** | **56** |
| 2 | 63 | **63** | **0** | **63** |
| 3 | 55 | **55** | **0** | **55** |
| **Average** | **58** | **58** | | **58** |

**Three sprints, three delivered in full, average velocity 58, range 55 to 63 —
within 9% of the mean either way.** Sprint 3's committed figure was 65 in this table until the sprint
closed; it was never 65. The scope was 77 at Sprint 0 and re-cut to 55 at the
Sprint 2 review on 6 December, and 65 was a drafting error that survived
because nothing recomputed the row.

**Per-member completion**, which is the figure the individual marks depend on — every member
must finish all nine of their stories:

| Member | Sprint 1 | Sprint 2 | Sprint 3 | Reinstated | Points delivered | Functions |
|---|---|---|---|---|---|---|
| Gunjan (M1, scanner) | **9/9** | **11/11** | **13/13** | US06, 5 | **38** | **9 of 9** |
| Kasam (M2, complexity) | **13/13** | **18/18** | **16/16** | US16, 8 | **55** | **9 of 9** |
| Saaket (M3, rules) | **18/18** | **13/13** | **13/13** | — | **44** | **9 of 9** |
| Harshita (M4, scoring) | **16/16** | **21/21** | **13/13** | US32, 3 | **53** | **9 of 9** |

**All four members reached nine functions on 22 December**, 190 points in all.
The Reinstated column is the fix for the gap this table revealed: the
6 December re-cut dropped seven stories worth 35 points, and for three members
those drops took away the ninth story their individual mark needs — Gunjan's
US06, Kasam's US16, and all three of Harshita's. Saaket's ninth survived because US39
was added at the same review. One story each — US06, US16 and US32 — closed
it, and the three sit outside the sprint boundaries because they were done
after the Sprint 3 review.

**The Sprint 3 denominators in this table used to sum to 77**, the scope before
the 6 December re-cut, so the column measured each member against stories that
had been dropped. They are now the scope each member actually committed to and
delivered, and all four delivered it in full.

**Points are not the individual measure; functions are.** The individual mark
needs nine functions covered per member, and the count above comes from the
sections in each member's `docs/symbolic/` document, which is the evidence a
marker reads. Saaket is complete at nine. The other three are at eight, because
the 35 points dropped on 6 December - US25 and six COULD stories - were their
ninth stories, while Saaket's ninth, US39, was added at the same review.
Harshita's eight includes US36a and US36b, which is one story split in two; a
marker counting US36 once would read seven.

Carried to the review as the most consequential item in it.

## 6. Plotting the charts for the report and the video

The numbers above are the evidence; the chart is the presentation. Either is acceptable to
produce it:

- **PyCharm / Python**: a short `matplotlib` script reading these tables. Note that
  `matplotlib` must not be imported by any file in `core/`, `cli/` or `model/` — the runtime
  is standard library only. Keep any plotting script in `docs/measurement/scripts/`.
- **Spreadsheet**: paste the Day / Ideal / Actual columns into Excel or Google Sheets and
  insert a line chart. Export as PNG into `docs/measurement/` and reference it from the
  report.

### Where the charts live

| Path | What it is |
|---|---|
| `burndown-sprint<N>.png` | **the current chart** - overwritten each time the script runs, and the one the README links to, so the README never needs editing |
| `charts/burndown-sprint<N>-<YYYY-MM-DD>.png` | **dated snapshots** kept from a regeneration partway through a sprint |

The dated copies matter for the same reason the daily commits do: a single chart
file shows only the finished sprint, and a sprint that was recorded daily looks
identical to one drawn at the end.

Six snapshots were kept, and they are not evenly spread. Sprint 1 has four
(16, 17, 18 and 20 November, the last marked `-final`) plus an undated
`burndown-sprint1-final.png`; Sprint 2 has one, from 24 November, its opening
day; Sprint 3 has none. The habit held for the first sprint and then lapsed, because
regenerating the chart and copying it are two separate commands and only the
first is needed to update the table.

So the snapshots are not the evidence that the line was plotted as the sprint
ran. The evidence is this file's own history: twenty-one commits touching it on
twenty separate dates between 11 November and 22 December, each adding the row
for that day's stand-up, which `git log --follow docs/measurement/burndown-and-velocity.md`
shows. A chart drawn once at the end of the project could not produce that
history. The snapshots corroborate it for Sprint 1 only.

To keep a snapshot, copy the current chart into `charts/` after a regeneration:

```bash
python docs/measurement/scripts/burndown.py 1
cp docs/measurement/burndown-sprint1.png docs/measurement/charts/burndown-sprint1-$(date +%F).png
```

The same two commands in PowerShell, which is what the Windows machines in the team run:

```powershell
python docs/measurement/scripts/burndown.py 1
Copy-Item docs/measurement/burndown-sprint1.png "docs/measurement/charts/burndown-sprint1-$(Get-Date -Format yyyy-MM-dd).png"
```

Plot the ideal line and the actual line on the same axes, with days on x and remaining
points on y, and keep one chart per sprint as the rubric asks for "Burndown Chart for every
sprint".
