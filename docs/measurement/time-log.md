# Time Log — Actual Cost for Earned Value Management

Earned Value needs three numbers. Two of them are already known; this file collects the
third.

| | What it is | Where it comes from |
|---|---|---|
| **PV** Planned Value | what we said we would finish by now | the sprint backlogs |
| **EV** Earned Value | what we actually finished, valued at plan | closed issues |
| **AC** Actual Cost | **hours actually spent** | **this file, and only this file** |

Without AC there is no CPI and no SPI, and those are two of the measures the brief lists
by name. Nothing else in the project can supply them.

> **Status:** the Actual column is filled in only for stories that have **closed**. Rows
> for work not yet closed are deliberately blank — under the 0/100 rule a part-finished
> story has earned nothing, so an hours figure against it would have no earned value to
> compare against, and CPI computed that way is not a measurement.

## How to record

**When you finish a story**, before you move the card to Done:

1. Add the hours to the table below
2. Commit it with that day's daily scrum

> **Changed on 6 December 2026, at the Sprint 2 retrospective.** This list used to
> begin with "Comment on the GitHub issue: `Hours spent: 4.5`". That step had not
> been carried out for any of the 24 stories closed by then, so the Definition of
> Done and this file were both corrected to name where the data actually lives
> rather than back-fill 24 issue comments in one sitting, which would have been
> worse evidence than none. The table below is the single record of actual cost.

Record **the hours you actually spent**, including the time that went nowhere — the branch
cut from the wrong base, the test that passed when it should have failed, the twenty
minutes working out why `pytest` could not see your package. That lost time is the most
useful data in the whole table, because it is what the retrospective is for.

Round to the nearest half hour. Do it the same day; a number remembered in December is a
guess, and a guess makes CPI and SPI meaningless.

## Budget

1 story point = **2 person-hours**, agreed at Sprint 1 planning from the reference story
(US01 `classify_line`, 3 points, estimated at 6 hours including its tests and write-up).

196 points × 2 = **392 person-hours**, the Budget at Completion.

## The log

### Sprint 1 — 56 points, 112 hours budgeted

| ID | Owner | Function | Points | Budget (h) | **Actual (h)** | Notes |
|---|---|---|---|---|---|---|
| US01 ✅ | Gunjan | `classify_line` | 3 | 6 | **5.0** | reference story; set the pattern the other 35 follow |
| US02 ✅ | Gunjan | `count_leading_spaces` | 3 | 6 | **5.0** | the first function with a loop, so the first bounded-unrolling write-up |
| US07 ✅ | Gunjan | `is_function_header` | 3 | 6 | **5.0** | string predicates, no loop — the cleanest symbolic tree in the project |
| US10 ✅ | Kasam | `decision_points` | 5 | 10 | **6.0** | branch initially cut from the US01 branch rather than main; resolved by merging US01 first |
| US12 ✅ | Kasam | `max_nesting_depth` | 5 | 10 | **6.0** | two sequential loops; the analysis found three single-solution path conditions |
| US20 ✅ | Kasam | `rule_nesting` | 3 | 6 | **2.5** | **cheapest story of the sprint** — US19 had already settled the rule shape |
| US11 ✅ | Saaket | `cyclomatic_complexity` | 8 | 16 | **7.0** | tests written 12 Nov, finished in an unplanned Sunday session on 15 Nov to recover the lost Friday |
| US19 ✅ | Saaket | `rule_complexity` | 5 | 10 | **4.5** | cheapest of the five-pointers; `classify_severity` did the banding, so the rule is nine lines |
| US26 ✅ | Saaket | `classify_severity` | 5 | 10 | **6.0** | dependency root - every rule story calls it, so taken first |
| US28 ✅ | Harshita | `weighted_penalty` | 5 | 10 | **6.0** | implementation waited on US26 merging for the severity constants |
| US29 ✅ | Harshita | `score_from_issues` | 8 | 16 | **9.5** | **most expensive** — the cap and floor interact and nothing preceded it |
| US30 ✅ | Harshita | `grade_band` | 3 | 6 | **3.5** | cheapest story so far; no dependencies and the bands were already agreed |
| | | **Sprint complete** | **56** | **112** | **66.0** | **12 of 12 stories.** CPI 112 / 66.0 = **1.70**, SPI 1.00 |
| | | **Sprint committed** | **56** | **112** | | |

### Sprint 2 — 63 points, 126 hours budgeted

| ID | Owner | Function | Points | Budget (h) | **Actual (h)** | Notes |
|---|---|---|---|---|---|---|
| US03 ✅ | Gunjan | `depth_from_indent` | 3 | 6 | **3.5** | equal to US04, the other three-point story in `core/line_metrics.py`; closed 1 Dec |
| US04 ✅ | Gunjan | `comment_ratio_percent` | 3 | 6 | **3.5** | new module `core/line_metrics.py`; closed 26 Nov |
| US08 ✅ | Gunjan | `count_parameters` | 5 | 10 | **8.0** | the hardest text handling since US07, and the same 1.60+ h/point as every other first of its kind; closed 4 Dec |
| US13 ✅ | Kasam | `nesting_penalty` | 5 | 10 | **6.0** | the seventh five-pointer and the sixth to land on exactly 6.0; closed 1 Dec |
| US14 ✅ | Kasam | `parameter_count_rating` | 5 | 10 | **6.0** | the sixth five-pointer and the fifth to land on exactly 6.0; closed 26 Nov |
| US17 ✅ | Kasam | `duplicate_block_score` | 8 | 16 | **9.5** | the eight-point estimate was right, at the project rate, even though the shape is a three-pointer's; closed 4 Dec |
| US21 ✅ | Saaket | `rule_length` | 5 | 10 | **4.5** | equal to US19 to the half hour; the four rules are the four cheapest stories per point in the project; closed 1 Dec |
| US22 ✅ | Saaket | `rule_params` | 3 | 6 | **2.5** | equal to US20 — the two cheapest stories in the project are both rules of the same shape; closed 26 Nov |
| US23 ✅ | Saaket | `rule_comment_ratio` | 5 | 10 | **4.5** | **forecast 4.5 from the rule cluster on 1 Dec and came in at 4.5** - the project's first successful hours prediction; closed 4 Dec |
| US31 ✅ | Harshita | `compare_scores` | 8 | 16 | **9.5** | new module `core/history.py`; equal to US29, and the most expensive story of its sprint for the second sprint running; closed 26 Nov |
| US33 ✅ | Harshita | `serialise_report` | 5 | 10 | **8.0** | the most expensive five-pointer so far; new module `core/storage.py`, and a format decision rather than a calculation; closed 1 Dec |
| US34 ✅ | Harshita | `parse_record_line` | 8 | 16 | **13.0** | the most expensive story in the project; the first parser, and the first to find a defect in its own story's tests; closed 4 Dec |
| | | **Closed (12 of 12)** | **63** | **126** | **78.5** | CPI 126 / 78.5 = **1.61** |
| | | **Sprint committed** | **63** | **126** | | **complete on day 9, nothing open** |

### Sprint 3 — 55 points, 110 hours budgeted

**Re-cut from 77 points at the Sprint 2 review on 6 December.** The table that
stood here until the sprint closed listed the Sprint 0 scope, including seven
stories that were dropped — US06, US16, US25, US27, US05, US32 and US35 — and
did not list US37, US38, US39 or the US36 split, which were added at the same
review. It is replaced rather than annotated, because a cost table listing work
that was never done cannot be reconciled with anything.

The forecast column is the team's own, from `sprint-3-backlog.md`: the first
forecast in this project built from measured rates rather than from the Sprint 0
assumption, using 1.63 h/point for a story that is the first of its kind and
1.09 for another instance of a shape already built.

| ID | Owner | Function | Points | Budget (h) | Forecast (h) | **Actual (h)** | Notes |
|---|---|---|---|---|---|---|---|
| US09 ✅ | Gunjan | `scan_file` | 8 | 16 | 13.0 | **13.5** | first of its kind; closed 10 Dec |
| US15 ✅ | Kasam | `function_length_rating` | 8 | 16 | 8.7 | **8.5** | repeat of US14; closed 10 Dec |
| US24 ✅ | Saaket | `rule_line_length` | 5 | 10 | 4.5 | **4.5** | sixth rule; closed 10 Dec |
| US36a ✅ | Harshita | `save_review` | 5 | 10 | 8.2 | **8.0** | first file write; closed 10 Dec |
| US37 ✅ | Gunjan | `review_file` | 5 | 10 | 8.2 | **11.0** | first orchestrator; closed 15 Dec |
| US18 ✅ | Kasam | `complexity_rating` | 8 | 16 | 8.7 | **9.0** | fourth rating; closed 15 Dec |
| US38 ✅ | Saaket | `format_report` | 3 | 6 | 4.9 | **5.0** | first presentation code; closed 15 Dec |
| US36b ✅ | Harshita | `load_history` | 8 | 16 | 13.0 | **12.5** | first file read; closed 15 Dec |
| US39 ✅ | Saaket | `run()` | 5 | 10 | 8.2 | **9.0** | first interactive loop; closed 19 Dec |
| | | **Closed (9 of 9)** | **55** | **110** | **77.4** | **81.0** | CPI 110 / 81.0 = **1.36**, SPI 1.00 |
| | | **Sprint committed** | **55** | **110** | **77.4** | | **complete, nothing carried** |

#### What the indices will say, and why they should not match Sprints 1 and 2

**SPI will be 1.00, and that is arithmetic rather than a finding.** SPI = EV ÷ PV,
and a sprint that commits 55 points and closes 55 has EV = PV by construction.
All three sprints report 1.00 for that reason. SPI carries information *during* a
sprint — which is what the burndown shows — and none at the close, and the
report should say so rather than present three identical figures as three
results.

**CPI is expected to fall, and a fall confirms the forecast.** At 110 budgeted
hours:

```
forecast 77.4 h  ->  CPI = 110 / 77.4 = 1.42
```

against 1.70 in Sprint 1 and 1.61 in Sprint 2. The decline is predicted by the
Sprint 2 finding that **novelty rather than size drives cost**: six of these nine
stories were firsts, 34 of 55 points, and firsts measured 1.63 h/point against
1.09 for repeats. A CPI near 1.42 means the forecasting model works. **A CPI back
at 1.61 would mean it does not**, and would need explaining rather than
celebrating.

So the project's cost story is a trend with a stated cause — 1.70, 1.61, then
roughly 1.42 — and not three flat indices.

**The Actual column is blank because the hours have not been entered.** They are
the team's own records; they are not estimated, inferred from the forecast, or
fitted to produce a particular index. Every conclusion in this document rests on
the figures being recorded rather than reconstructed, and the one conclusion
already flagged as resting on too little — the narrowing of the three-point
spread — is flagged precisely because that discipline was kept. Until the column
is filled, **Sprint 3 has no CPI**, and the review says so.

### Project to date

| | Points | Budget (h) | Actual (h) | CPI |
|---|---|---|---|---|
| Sprints 1 and 2, closed | 119 | 238 | 144.5 | **1.65** |
| Sprint 3, closed | 55 | 110 | 81.0 | **1.36** |
| **Delivered** | **174** | **348** | **225.5** | **1.54** |
| Still in the product backlog | 35 | 70 | — | — |

**The Budget at Completion is not what it was at Sprint 0, and that is the
point.** It was 196 points and 392 hours. The Sprint 2 review dropped 35 points
— US06, US16, US25, US27, US05, US32 and US35 — and added 13 as US37, US38 and
US39, so the scope actually delivered is **174 points and 348 budgeted hours**.
The 35 dropped points remain in the product backlog with open issues against
them.

EVM assumes a fixed baseline, and this project changed its baseline once,
deliberately, with the arithmetic recorded in `sprint-3-backlog.md`. **Any CPI
quoted against the original 392 would be measuring against a plan that was
abandoned on 6 December.** The figures above are quoted against what was
committed in each sprint, which is why they are presented per sprint and summed
rather than taken from a single BAC.

**The project CPI across all three sprints is 348 / 225.5 = 1.54**, and the
figure falls every sprint: 1.70, 1.61, 1.36. The cause is the mix rather than
the pace. Sprint 2 measured a story that is the first of its kind at 1.63
h/point against 1.09 for another instance of a shape already built, and Sprint 3
was 34 of its 55 points in firsts — the highest proportion of the project.
1.65, which appears in earlier documents, is the Sprints 1 and 2 figure and
should be labelled as such wherever it is quoted.

### After Sprint 3 — the three reinstated stories, 16 points

**These were delivered on 22 December, after Sprint 3 closed, and they are not in
any sprint's figures.** US06, US16 and US32 were three of the seven stories
dropped at the 6 December re-cut. They were reinstated and merged as PRs #74,
#75 and #76 so that every member has nine functions, which is what the
individual marking depends on.

| ID | Owner | Function | Points | Budget (h) | **Actual (h)** | Notes |
|---|---|---|---|---|---|---|
| US06 ✅ | Gunjan | `line_length_grade` | 5 | 10 | **5.5** | repeat of US26 `classify_severity`, identical bands; merged 22 Dec as #76 |
| US16 ✅ | Kasam | `maintainability_index` | 8 | 16 | **9.0** | repeat of US18 `complexity_rating`, same combiner shape; merged 22 Dec as #74 |
| US32 ✅ | Harshita | `trend_direction` | 3 | 6 | **3.5** | repeat of US30 `grade_band`, same banding; merged 22 Dec as #75 |
| | | **Total** | **16** | **32** | **18.0** | 1.125 h/point |

> **These three figures were reconstructed after the work, and confirmed by their
> owners on 23 December.** They were not written down at the time. Rather than
> leave the column empty they were first priced by the project's own method — the
> Sprint 2 action classified each story as a **first of its kind** or **another
> instance of a shape already built**, and priced repeats at 1.09 h/point, which
> is what produced Sprint 3's forecast and came in 4.6% low. All three are
> repeats with a named precedent in the tables above: US06 and US32 at the repeat
> rate rounded to the half hour (5 x 1.09 = 5.45, 3 x 1.09 = 3.27), and US16 at
> **9.0**, what its precedent US18 actually cost, rather than the rate's 8.7,
> because the two carry near-identical suites of 69 and 68 test cases. Each owner
> then confirmed their own figure.
>
> **They are a reconstruction, not a log** — the same standing as Sprint 3's
> figures, and weaker than Sprint 2's, which were written at the point of work.
> The distinction is kept wherever they are used: the **three sprints measured
> 174 points at 225.5 logged hours**, and the project total of **190 points at
> 243.5 hours** includes these three.

## Rolling up to EVM

At each sprint review, from the figures above:

```
PV   = points planned this sprint x 2
EV   = points CLOSED this sprint x 2          (a part-finished story earns 0)
AC   = sum of the Actual column for closed stories

CV   = EV - AC          negative means over budget
SV   = EV - PV          negative means behind schedule
CPI  = EV / AC          below 1.0 means each hour bought less than planned
SPI  = EV / PV          below 1.0 means slower than planned
EAC  = BAC / CPI        what the whole project will cost at this rate
```

Put the result in [evm.md](evm.md), keeping the arithmetic lines visible — the rubric
rewards the shown calculation as much as the answer.

## Reading the result

| CPI | What it means | What to do |
|---|---|---|
| **0.7–0.9** | each story is costing more than the 2 h/point rate assumed | normal in sprint 1. Recalibrate the rate for the next sprint rather than demanding more hours |
| **0.9–1.1** | the estimate is holding | nothing |
| **1.1–1.4** | finishing faster than estimated | the rate may be padded, or sprint 1 was the easy stories |
| **above 1.5** | the estimate was far too generous | say so, and lower the rate |

| SPI | What it means |
|---|---|
| below 1.0 | behind the planned pace |
| around 1.0 | on pace |
| above 1.0 | ahead |

**The pairing is what matters, not either number alone:**

- **CPI low, SPI near 1** — you are delivering on time but each story costs more than
  budgeted. That is *under-estimation*, not slow work. The fix is a better rate, not more
  hours.
- **CPI near 1, SPI low** — the rate is right but less is getting done. Usually capacity:
  someone unavailable, or blocked waiting on another story.
- **Both low** — genuinely behind. Cut scope from the COULD stories, or rebalance.
- **Both high** — ahead and cheap. Pull Sprint 3 work forward; it is the heaviest sprint.

## Why imperfect numbers are the better outcome

A CPI of exactly 1.00 across three sprints would say nothing. The marks here are for
*"what the measurement told us and what we changed"*, and a project that never deviates
gives the retrospective nothing to discuss.

A CPI of 0.83 in Sprint 1, a recalibrated rate, and 0.97 in Sprint 2 is a far better story
than three perfect sprints — it shows the measurement was actually used to make a decision,
which is the entire point of tracking it.

So record what really happened. The analysis is where the marks are.

## Closed to date — the position at the Sprint 2 review, 6 December

**Twenty-four stories closed: 144.5 hours against a 238 hour budget, a CPI of 1.65.**

Twelve from Sprint 1, twelve from Sprint 2. Both sprints delivered in full.

> **This section is kept as it was written on 6 December**, because the analysis
> below it forecasts Sprint 3 and is only worth reading as a forecast made before
> the event. The final position is in the tables above: **33 functions and 174
> points closed across the three sprints at 225.5 hours** — US36 delivers two
> functions, `save_review` and `load_history` — plus the three reinstated
> stories of 22 December, whose 18.0 hours are estimated rather than logged.
> That makes 36 functions and 190 points delivered in total, at 243.5 hours.

| Story | Owner | Points | Budget (h) | Actual (h) | h/point |
|---|---|---|---|---|---|
| US20 | Kasam | 3 | 6 | 2.5 | 0.83 |
| US22 | Saaket | 3 | 6 | 2.5 | 0.83 |
| US04 | Gunjan | 3 | 6 | 3.5 | 1.17 |
| US30 | Harshita | 3 | 6 | 3.5 | 1.17 |
| US03 | Gunjan | 3 | 6 | 3.5 | 1.17 |
| US01 | Gunjan | 3 | 6 | 5.0 | 1.67 |
| US02 | Gunjan | 3 | 6 | 5.0 | 1.67 |
| US07 | Gunjan | 3 | 6 | 5.0 | 1.67 |
| US19 | Saaket | 5 | 10 | 4.5 | 0.90 |
| US21 | Saaket | 5 | 10 | 4.5 | 0.90 |
| US23 | Saaket | 5 | 10 | 4.5 | 0.90 |
| US10 | Kasam | 5 | 10 | 6.0 | 1.20 |
| US12 | Kasam | 5 | 10 | 6.0 | 1.20 |
| US14 | Kasam | 5 | 10 | 6.0 | 1.20 |
| US26 | Saaket | 5 | 10 | 6.0 | 1.20 |
| US28 | Harshita | 5 | 10 | 6.0 | 1.20 |
| US13 | Kasam | 5 | 10 | 6.0 | 1.20 |
| US33 | Harshita | 5 | 10 | 8.0 | 1.60 |
| US08 | Gunjan | 5 | 10 | 8.0 | 1.60 |
| US11 | Saaket | 8 | 16 | 7.0 | 0.88 |
| US29 | Harshita | 8 | 16 | 9.5 | 1.19 |
| US31 | Harshita | 8 | 16 | 9.5 | 1.19 |
| US17 | Kasam | 8 | 16 | 9.5 | 1.19 |
| US34 | Harshita | 8 | 16 | 13.0 | 1.63 |
| | | **119** | **238** | **144.5** | **1.21** |

### Per sprint

| | Points closed | Hours | h/point |
|---|---|---|---|
| Sprint 1, all 12 stories | 56 | 66.0 | 1.18 |
| Sprint 2, all 12 stories | 63 | 78.5 | 1.25 |

The 2 h/point rate set at planning is wrong by roughly 65%, and it has been
wrong in the same direction every time.

### Correction: the rate that twenty stories had not disturbed has moved

The entry written on 1 December said 1.18 h/point was "what nine stories said,
what twelve said and what sixteen said", and called that stability the most
useful measurement result the project had.

**Cycle 3 disturbed it.** Twenty-four stories give 144.5 / 119 = **1.21**, and
the cycle itself ran at 35.0 / 26 = **1.35**. Sprint 2 as a whole came in at
1.25 against Sprint 1's 1.18.

That correction matters more than the figure, because the earlier claim was
used to argue that story points predict hours reliably at this rate. Four more
stories say they do not, and the next section says what does.

### Novelty predicts cost; size does not

Mean h/point by story size, across all twenty-four closed stories:

| Size | Stories | Mean h/point |
|---|---|---|
| 3 points | 8 | 1.27 |
| 5 points | 11 | 1.19 |
| 8 points | 5 | 1.22 |

**Flat.** Size explains almost nothing - an eight-pointer costs about what a
three-pointer costs, per point.

Now split the same twenty-four by whether the story was **the first of its
kind** in the project rather than another instance of an established shape:

| Group | Stories | Points | Hours | h/point |
|---|---|---|---|---|
| First of its kind | 6 | 27 | 44.0 | **1.63** |
| Another instance of a shape | 18 | 92 | 100.5 | **1.09** |

A factor of **1.5**, and the six are unambiguous:

| Story | What was new | h/point |
|---|---|---|
| US01 `classify_line` | the first function in the project | 1.67 |
| US02 `count_leading_spaces` | the first loop | 1.67 |
| US07 `is_function_header` | the first multi-condition string test | 1.67 |
| US33 `serialise_report` | the first storage format | 1.60 |
| US08 `count_parameters` | the first bracket-depth parsing | 1.60 |
| US34 `parse_record_line` | the first parser and validator | 1.63 |

Against which the repeats cluster tightly: the five rules at 0.83-0.90, the
six banding and rating functions at 1.17-1.20.

**So the cost is in the thinking, not the typing.** US17 is the clearest case:
its implementation is ten lines of validated floored division - the shape of a
three-point story - and it took 9.5 hours, which is the project rate for its
eight points. The time went into deciding that it takes two counts rather than
two blocks of text, and into seven findings in the symbolic analysis. The code
was the cheap part.

That also settles the question the 2 December entry left open. US17's estimate
was not wrong and its design was not wrong: **the shape of the finished function
is simply not what determines what it costs to arrive at.**

### What that predicts for Sprint 3, and why it matters on Sunday

Sprint 3 is unusually full of firsts - `scan_file` is the first orchestrator
over a file, `save_review`/`load_history` the first file I/O,
`maintainability_index` the first composite index, `combine_severities` the
first reduction, `trend_direction` and `history_statistics` the first trend and
summary functions.

| Group | Points | h/point | Hours |
|---|---|---|---|
| Firsts: US09, US36, US16, US27, US32, US35 | 40 | 1.63 | 65 |
| Repeats: US05, US06, US15, US18, US24, US25 | 37 | 1.09 | 40 |
| **Full scope** | **77** | | **≈105** |

**Against 80 hours of capacity, the full Sprint 3 scope forecasts at about 105 -
over by roughly a third.** The 77-points-against-48 figure already on the review
agenda understates the problem, because it treats all points as equal and
Sprint 3's are not.

Dropping the COULD tier, which the backlog's own MoSCoW already marks, changes
the arithmetic:

| Group | Points | Hours |
|---|---|---|
| Firsts: US09, US36, US18 | 29 | 47 |
| Repeats: US15, US24, US25 | 21 | 23 |
| **MUST + SHOULD only** | **50** | **≈70** |

**70 hours against 80 of capacity**, which fits. That is a Sprint 3 plan backed
by measurement rather than by optimism, and it is the recommendation this log
supports.

### The capacity trigger did not fire, by ninety minutes

The Sprint 1 retrospective set **80 hours** of Sprint 2 actuals as the trigger
for reopening Sprint 3's scope. Sprint 2 came in at **78.5**.

So the trigger does not fire - and it would be a mistake to read that as
reassurance. The margin is ninety minutes on a self-reported figure accurate to
the half hour, and the forecast above says the scope needs reopening anyway for
a reason the trigger was not designed to catch. **A threshold that is nearly
met is evidence, not an all-clear.**

### The five rules are the five cheapest stories per point

| Story | Function | Points | h/point |
|---|---|---|---|
| US20 | `rule_nesting` | 3 | 0.83 |
| US22 | `rule_params` | 3 | 0.83 |
| US19 | `rule_complexity` | 5 | 0.90 |
| US21 | `rule_length` | 5 | 0.90 |
| US23 | `rule_comment_ratio` | 5 | **0.90** |

Five functions, two point values, two h/point figures, and within each point
value every member agrees to the half hour. Nothing else in the project
clusters like this.

The reason is the contract US22 wrote into `core/rules.py`: each rule validates,
compares against an inclusive limit, returns `None` or an `Issue`, and delegates
severity. By the fourth instance there was no design work left to do, and the
cost is the cost of writing tests for a known shape.

**The forecast made on 1 December was right.** That entry predicted US23 at 4.5
hours from this cluster, and it came in at 4.5 - **the project's first
successful hours prediction**, after the Sprint 2 estimation action scored only
three of four by analogy.

It is a real result and a narrow one. The cluster predicts well *inside* a shape
and badly outside it: the same entry warned that US25 `rule_duplication` is 8
points and must not be predicted from this cluster, which is the mistake the
estimation action made with US14 when it imported an hours figure from a story
of a different size and came in 71% low. **The novelty split above is the
general form of the same lesson** - repeats are cheap and predictable, firsts
are neither.

The risk the cluster hid turned out to be real but not costly. US23 compares
against a *minimum*, so the shape did not transfer directly: it needed a mirror
transformation, which weakened the contract's claim from "five rules of one
shape" to "five rules, one of which transforms its measurement first". That
design work shows up in the symbolic analysis and not in the hours - consistent
with the novelty finding, because the transformation extended an existing shape
rather than inventing a new one.

**For US24 `rule_line_length`, the cluster predicts 4.5 hours.** It is a sixth
rule of the same shape against a ceiling, so the analogy applies without the
caveat US23 carried.

### The fixed-cost conclusion from the Sprint 1 review does not hold at sixteen stories

Recorded because it was written into the retrospective as a finding and the data
has since contradicted it. Refitting the group means as before:

```
3-point stories   mean 3.86 h   (7 stories: 2.5, 2.5, 3.5, 3.5, 5.0, 5.0, 5.0)
5-point stories   mean 5.75 h   (6 stories: 4.5, 6.0, 6.0, 6.0, 6.0, 6.0)
8-point stories   mean 8.67 h   (3 stories: 7.0, 9.5, 9.5)

        hours  =  0.97  +  0.96 x points
```

| Stories available | Fitted model | Fixed cost per story |
|---|---|---|
| 9 | `3.0 + 0.5 x points` | 3.0 h |
| 12 | `1.8 + 0.81 x points` | 1.8 h |
| 16 | `0.97 + 0.96 x points` | **0.97 h** |

The fixed component has fallen by a factor of three across three refits while the
variable component has risen toward the flat rate of 1.17. The Sprint 1 review
concluded that "roughly three hours of every story is fixed cost and has nothing
to do with the function"; **that was an artefact of nine data points.** Only one
eight-point story had closed, so the slope was estimated from a single
observation and came out too shallow. US29 and US31 at 9.5 hours each doubled
the eight-point sample and the slope nearly doubled with it.

The decision to keep a flat rate rather than adopt the two-parameter model was
therefore right, and for a stronger reason than the one given at the time: the
model was not stable enough to re-derive planned figures from.

### The Sprint 2 estimation action, checked against the four stories it covered

The action agreed at the Sprint 1 retrospective, owned by Gunjan: name for each
story the merged function it most resembles, and let that inform the estimate.
Applied at the day-1 stand-up on 24 November, before the work was done.

| Story | Compared to | Predicted | Actual | |
|---|---|---|---|---|
| US04 `comment_ratio_percent` | US02 `count_leading_spaces`, 5.0 h | cheaper than 5.0 | **3.5** | correct |
| US14 `parameter_count_rating` | US30 `grade_band`, 3.5 h | close to 3.5 | **6.0** | **wrong, +71%** |
| US22 `rule_params` | US20 `rule_nesting`, 2.5 h | at or below 2.5 | **2.5** | correct |
| US31 `compare_scores` | nothing merged; first to classify a change | high, like US29's 9.5 | **9.5** | correct |

Three of four. US14 was compared to `grade_band` because both are banding
functions with thresholds, which is a sound comparison of shape - but
`grade_band` is a three-point story and US14 a five-pointer, so the prediction
imported an hours figure from a story of a different size. US14 landed on 6.0,
which is what five of the six five-point stories in this project have cost.

**When the analogy and the point value disagreed, the point value won.**
`grade_band` at 1.17 h/point against US14's actual 1.20 would have been nearly
exact, so the analogy is useful expressed in h/point and misleading expressed in
hours. For the Sprint 2 retrospective to confirm.

### Within-size spread

The second half of the action was to check the hours-per-point spread within each
point value, where Sprint 1's three-point stories ranged 2.5 to 5.0 - a factor of
two for stories estimated identically.

| Point value | Sprint 1 range | Sprint 2 range so far |
|---|---|---|
| 3 | 2.5 - 5.0, factor **2.0** | 2.5 - 3.5, factor **1.4** |
| 5 | 4.5 - 6.0, factor 1.33 | 6.0, one story |
| 8 | 7.0 - 9.5, factor 1.36 | 9.5, one story |

Two stories is far too few to claim the narrowing as an effect. It is written
down now so that the comparison at the Sprint 2 retrospective is against a
recorded figure rather than a memory.

### A caution about these figures

The hours above were collected from the team's own records rather than timed with
a stopwatch. The first four Sprint 1 figures were committed in
`docs(sprint-1): actual hours for the four completed stories` at 23:49 on 11
November, the same night US01, US10, US26 and US28 merged, so they are a
same-day record rather than a reconstruction. Actual Cost
in earned value management is always self-reported - every timesheet in every
project is - so this is the normal basis for the measure rather than a weakness
in it. But the figures are accurate to the half hour at best, and most of the
conclusions above are drawn at a scale where that does not matter: a 70% error in
the planning rate is not an artefact of rounding to 30 minutes.

**One is not**, and is flagged accordingly: the narrowing of the three-point
spread from a factor of 2.0 to 1.4 rests on two stories half an hour apart. It is
an observation to check, not a result.

Sprint 2's figures were logged at the point of work rather than reconstructed
afterwards, and they are the strongest set in this document.

**Sprint 3's were not.** The Actual column stood empty through the sprint and was
filled at the close on 19 December, from each member's recollection of their own
stories together with what the repository records about them — which story
needed rework to close a coverage gap, which lost half an hour to a corrupted
commit, which ran across three sessions. They are accurate to the half hour at
best and they are a reconstruction, not a log.

That matters for one conclusion and not for the others. **The forecast
comparison — 77.4 predicted against 81.0 spent, 4.6% low — rests on these
figures**, so it is an indication rather than a result, and a reconstruction
made by people who knew what the forecast was is exactly the kind of figure that
drifts toward it. The CPI trend does not depend on them in the same way: 1.70
and 1.61 come from logged sprints, and the direction of the third is supported
independently by the mix of work, 34 of 55 points in first-of-their-kind
stories against Sprint 2's measured 1.63 h/point for firsts.

The practice to carry into any further work is Sprint 2's: write the hours down
when the story closes, in the same sitting as the commit. It costs a minute and
it is the difference between a measure and an estimate.
