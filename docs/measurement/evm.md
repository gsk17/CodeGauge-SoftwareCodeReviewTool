# Earned Value Management

Project: CodeGauge - CO7095 project #17, Software Code Review Tool

## 1. The value unit

Story points are the unit of work; **person-hours** are the unit of value, converted at the
team's agreed rate of **1 story point = 2 person-hours**. That rate was set at the Sprint 1
planning session from the planning-poker reference story (US01 `classify_line`, 3 points,
estimated at 6 person-hours including its tests).

A notional labour rate of £15/hour is also carried so that the figures can be read in
money, as the rubric asks for cost. It changes nothing in the ratios: CPI and SPI are
dimensionless.

| Quantity | Value |
|---|---|
| Total story points | 196 planned at Sprint 0, **174 measured across the three sprints**, **190 delivered** once the three reinstated stories merged on 22 December |
| Hours per story point | 2 |
| **Budget at Completion (BAC)** | **392 person-hours (£5,880) as baselined; 348 h (£5,220) as re-based on 6 December for the 174 points the sprints measured; 380 h for the 190 points delivered** |
| Sprint 1 planned points | 56 → 112 h |
| Sprint 2 planned points | 63 → 126 h |
| Sprint 3 planned points | 55 → 110 h (re-cut from 77 on 6 December) |

The tables below are stated against the **re-based BAC of 348 hours**, with the
original figures kept wherever they were reported at the time.

## 2. The formulas

| Measure | Formula | Meaning |
|---|---|---|
| PV — Planned Value | planned points to date x 2 h | what we said we would have done by now |
| EV — Earned Value | completed points to date x 2 h | what we have actually finished, valued at plan |
| AC — Actual Cost | person-hours actually logged | what it actually took |
| CV — Cost Variance | `EV - AC` | negative means over budget |
| SV — Schedule Variance | `EV - PV` | negative means behind schedule |
| CPI — Cost Performance Index | `EV / AC` | below 1.0 means over budget |
| SPI — Schedule Performance Index | `EV / PV` | below 1.0 means behind schedule |
| EAC — Estimate at Completion | `BAC / CPI` | what the whole project will cost at this efficiency |
| ETC — Estimate to Complete | `EAC - AC` | what remains to be spent |
| VAC — Variance at Completion | `BAC - EAC` | positive is an expected underspend, negative an overspend |
| TCPI — To-Complete Performance Index | `(BAC - EV) / (BAC - AC)` | the efficiency needed from here to hit BAC |

## 3. Baseline — planned value curve

Cumulative PV at each sprint boundary. This is the S-curve the burndown and the EVM table
are measured against. **The rate was never re-baselined; the scope changed once.**

| Date | Milestone | Points planned (cum.) | PV (h, cum.) | PV (£, cum.) |
|---|---|---|---|---|
| 8 Nov 2026 | Sprint 0 complete | 0 | 0 | 0 |
| 22 Nov 2026 | Sprint 1 complete | 56 | 112 | 1,680 |
| 6 Dec 2026 | Sprint 2 complete | 119 | 238 | 3,570 |
| 20 Dec 2026 | Sprint 3 complete, as planned at Sprint 0 | 196 | 392 | 5,880 |
| 20 Dec 2026 | Sprint 3 complete, **as re-cut on 6 December** | **174** | **348** | **5,220** |

The last two rows are the same milestone against the two scopes. The Sprint 2
review cut 35 points and added 13, so Sprint 3's own planned value fell from
154 hours to 110 and the cumulative from 392 to 348. Every table below uses the
re-cut figure.

## 4. Measurement table

**How each row was produced.** At each sprint review the points of the user stories whose
issues were *closed* were counted — partially-done stories earn nothing, the 0/100 rule,
which is what keeps the measurement honest — and multiplied by 2 for EV. AC is the total of
each member's logged hours, recorded per story in `docs/measurement/time-log.md`, which
states for each sprint whether they were logged at the point of work or reconstructed at
the close.

### All three sprints — cumulative, measured at each review

| Sprint | PV (h) | EV (h) | AC (h) | CV | SV | CPI | SPI | EAC (h) | VAC (h) |
|---|---|---|---|---|---|---|---|---|---|
| **1** | **112** | **112** | **66.0** | **+46.0** | **0.0** | **1.70** | **1.00** | **205** | **+143** |
| **2** | **238** | **238** | **144.5** | **+93.5** | **0.0** | **1.65** | **1.00** | **211** | **+137** |
| **3** | **348** | **348** | **225.5** | **+122.5** | **0.0** | **1.54** | **1.00** | **226** | **+122** |

**The baseline changed once, and the table is stated against the final one.**
BAC was 392 hours for the 196 points planned at Sprint 0. The Sprint 2 review
on 6 December re-cut Sprint 3 from 77 points to 55 and added three CLI stories,
so the three sprints measure **174 points and BAC = 348 hours** (174 x 2).

**174 is the measured scope, not the delivered scope.** Three of the dropped
stories - US06, US16 and US32, 16 points - were reinstated and merged on
22 December, after Sprint 3 closed, so the project delivered **190 points and 36
functions**. Their hours were not written down at the time; they were
reconstructed by the same first/repeat method that produced Sprint 3's forecast
and **confirmed by their owners on 23 December** at 5.5, 9.0 and 3.5 hours, as
[time-log.md](time-log.md) records.

**Two sets of figures therefore run through this document, and they are kept
apart.** Every per-sprint index below — PV, EV, AC, CV, SV, CPI, SPI — is stated
against the **174 points the sprints measured at 225.5 logged hours**, and none
of it depends on a reconstructed figure. The **project-complete** position,
which does include the three, is 190 points at **243.5 hours**, a BAC of 380 and
a CPI of **1.56**. Where a conclusion rests on the estimated hours it says so. EVM assumes a
fixed baseline; this project changed its scope once, deliberately, with the
arithmetic recorded in `sprint-3-backlog.md`. Sprint 1's EAC and VAC were
originally computed against 392 and reported as 231 and +161 at that review;
they are restated here against 348 so that one table does not mix two
baselines.

**Per-sprint rather than cumulative**, for the CPI trend quoted in the report:

| Sprint | PV (h) | EV (h) | AC (h) | CPI |
|---|---|---|---|---|
| 1 | 112 | 112 | 66.0 | **1.70** |
| 2 | 126 | 126 | 78.5 | **1.61** |
| 3 | 110 | 110 | 81.0 | **1.36** |

The fall is the mix of work rather than the pace: Sprint 2's own data measures a
first-of-its-kind story at 1.63 hours per point against 1.09 for a repeat, and
Sprint 3 carried 34 of its 55 points in firsts.

**The arithmetic, shown.** All twelve Sprint 1 stories closed, so EV is the full
planned value of the sprint.

```
PV    = 56 planned points x 2 h                      = 112 h
EV    = 56 completed points x 2 h                    = 112 h
AC    = sum of the Actual column in time-log.md      =  66.0 h

CV    = EV - AC   = 112 - 66.0                       = +46.0 h   (under budget)
SV    = EV - PV   = 112 - 112                        =   0.0 h   (exactly on schedule)
CPI   = EV / AC   = 112 / 66.0                       =  1.697 -> 1.70
SPI   = EV / PV   = 112 / 112                        =  1.00

EAC   = BAC / CPI = 348 / 1.697                      = 205.1 h
ETC   = EAC - AC  = 205.1 - 66.0                     = 139.1 h
VAC   = BAC - EAC = 348 - 205.1                      = +142.9 h  (expected underspend)
TCPI  = (BAC - EV) / (BAC - AC) = 236 / 282          =  0.837
```

In money, at the notional £15/hour: EV £1,680, AC £990, **CV +£690**, EAC
£3,077 against a BAC of £5,220.

### What the pair of indices says

**SPI exactly 1.00 with CPI 1.70** is the cleanest reading EVM can give. The
sprint delivered precisely what it committed, on the day it committed to, using
**41% fewer hours than budgeted**.

That combination has one interpretation and it is not "the team is fast": the
schedule was met, so capacity was not the constraint, and the hours came in far
under, so **the rate was wrong**. CPI above 1.5 means the estimate was far too
generous, which is what `time-log.md` says at length — the 2 h/point rate was
set from a single reference story before any story had been built.

An SPI of exactly 1.00 is also worth not over-reading. It is 1.00 because every
committed story closed, not because the work tracked the plan day by day. The
burndown was 4.4 points *behind* on 13 November and 8.4 points *ahead* on 17
November. SPI measured at a sprint boundary cannot see either.

**TCPI of 0.837** is the figure that makes the baseline problem concrete: to
spend exactly the remaining budget, the team would have to become **16% less
efficient** than it has been. A TCPI below 1 means the baseline has more room in
it than the work needs.

### The baseline is deliberately not re-cut

**Two different things could be re-baselined, and only one of them was.** The
*rate* — 2 hours per story point — was held for the whole project, and this
section explains why. The *scope* changed once, on 6 December, when the Sprint 2
review cut 35 points and added 13: that moves BAC from 392 hours to 348 purely
because there are fewer points to multiply, with the rate untouched. The tables
above are stated against 348 for that reason and no other.

The figures in this section are the originals, as reported at the Sprint 1
review against the 392-hour baseline.

The 2 h/point rate is wrong by roughly 70%, and it is **not** being changed.

| | Re-baseline to ~1.2 h/point | Hold the baseline |
|---|---|---|
| BAC | 235 h | **392 h** |
| CPI | ~1.03 | **1.70** |
| Comparability across sprints | **lost** | kept |
| What the forecast says | 228 h | **EAC 231 h** |

Three reasons for holding it:

1. **A baseline is frozen by definition.** Re-cutting it mid-project means
   Sprint 1 is measured against one baseline and Sprint 2 against another, and
   the variance between sprints — the thing being measured — stops meaning
   anything. Section 3 of this document already states the baseline is not
   re-baselined; honouring that is the point of having written it.
2. **`EAC = BAC / CPI` already applies the correction.** It gives 231 hours
   without a single figure being edited. That is what the forecast formula is
   *for*: the baseline records what was planned, EAC records what it will
   actually cost, and the gap between them is the finding rather than an error
   to be tidied away.
3. **A CPI of 1.70 with an explanation is worth more than a CPI of 1.03 with
   none.** The marks here are for what the measurement told us and what we
   changed, and "we found the rate was 70% generous, held the baseline so the
   sprints stay comparable, and re-planned forward at 1.2" is a decision. A
   baseline quietly adjusted until the index reads 1.00 is the absence of one.

**The revised rate of 1.2 h/point is adopted for forward planning of Sprints 2
and 3 only.** It sits between the observed 1.18 (66.0 / 56) and the independent
forward estimate's 1.24.

> **Outcome, recorded 22 December 2026, corrected 23 December.** The three
> sprints closed **174 points at 225.5 hours — 1.296 h/point**. Measured over the
> two sprints this revised rate was actually used to plan, Sprints 2 and 3 closed
> 118 points at 159.5 hours, **1.352 h/point**, so the adopted 1.2 was **11% low**.
>
> This note previously read "225.5 hours for 190 points — 1.187 h/point", and
> called the rate accurate to 1.1%. That paired the hours measured at the Sprint 3
> close on 19 December with the 190-point scope that did not exist until
> 22 December; the 1.1% was an artefact of mixing the two dates. The argument for
> holding the baseline and re-planning forward is unchanged, and a rate 11% low is
> still a large improvement on the Sprint 0 rate it replaced, which Sprint 1
> measured as 70% high. But this is no longer the best-validated number in the
> document, and it should not be quoted as one.

### The underlying cause is reuse, not a flat rate

The retrospective sets this out in full; the figure that matters to EVM is that
**hours are not proportional to points**:

| Story | Points | Hours | h/point |
|---|---|---|---|
| US20 `rule_nesting` | 3 | **2.5** | 0.83 |
| US02 `count_leading_spaces` | 3 | **5.0** | 1.67 |
| US29 `score_from_issues` | 8 | 9.5 | 1.19 |
| US11 `cyclomatic_complexity` | 8 | 7.0 | 0.88 |

US20 cost **half** what US02 cost for the same three points, because US19 had
already settled the rule shape, the delegation to `classify_severity`, the code
constant and the message format. US29 was expensive because nothing preceded it.

So a single hours-per-point rate — any rate — will mis-estimate individual
stories even when it gets the sprint total close. For EVM at sprint granularity
that is acceptable, because the errors offset: four of the five 5-point stories
landed at exactly 6.0 hours. For estimating a *single* story it is not, and
Sprint 2 planning should name, for each story, the merged function it most
resembles.

### Capacity, which EVM does not measure and should

EVM compares cost against budget. It says nothing about whether the hours are
*available*. `cocomo.md` puts the team at **192 person-hours** across the
project — four members at roughly 8 hours each per week over six weeks.

**Projected at the Sprint 1 review, against the original 196-point scope.** The
outcome is in the next section.

| Sprint | Points | Hours implied at 1.18 | Available | h/person/week |
|---|---|---|---|---|
| 1 | 56 | **66.0 actual** | 64 | 8.3 |
| 2 | 63 | 74.3 | 64 | 9.3 |
| 3 | 77 | 90.9 | 64 | **11.4** |
| **Total** | **196** | **231** | **192** | |

**Sprint 1 landed on the 8-hour assumption almost exactly**, which validates the
rate. It also means the EAC of 231 hours — comfortably under a BAC of 392 — is
still **20% more than the team has**. A healthy CPI and a healthy VAC can
coexist with a schedule that cannot be staffed, and this is the case where they
do.

That is the limitation of EVM on this project stated plainly: it is measuring
against a budget nobody is constrained by, while the real constraint is
calendar time in the two weeks before Christmas. The decision belongs to the
Sprint 1 retrospective, which sets out three options.

### What happened — recorded 22 December 2026

The table above is the projection made at the Sprint 1 review. It is kept as it
was written, with the outcome beside it:

| | Projected at Sprint 1 | Actual, three sprints | Actual, project complete |
|---|---|---|---|
| Points | 196 | 174 | 190 |
| Total hours | 231 | **225.5** logged | **243.5** incl. 18.0 reconstructed |
| Sprint 3 hours | 90.9 | **81.0** | **81.0** |
| Against 192 available | 20% over | **17% over** | **27% over** |

**The Sprint 1 EAC came within 2.4% of the final hours — but not on a
like-for-like scope.** The 231-hour EAC was the projected cost of the full
196-point baseline. The project delivered 190 points for 243.5 hours, a rate of
1.282 h/point, which puts the 196-point baseline at **251 hours**. Against that
the 231-hour EAC is **8% low**. (This comparison uses the three reconstructed hours;
on logged hours alone, 225.5 for 174 points, the same scaling gives 254 hours
and 9% low. The conclusion does not turn on which is used.)

Eight per cent is the honest figure, and it is still a different order of
accuracy from the alternative. The three COCOMO models, computed from the same codebase,
came in at 4.4 to 7.1 times the actual — errors of 340% to 610%. The difference
is that EAC is calibrated on *this project's own first sprint*, where COCOMO is
calibrated on industrial projects orders of magnitude larger.

**The capacity warning was also correct.** The three sprints cost 225.5 hours,
**17% more** than the 192 the team had planned for, and the project as delivered
cost 243.5, **27% more**. The response at the time was the one the retrospective
chose: the Sprint 2 review re-cut Sprint 3 from 77 points to 55 rather than
asking for hours nobody had. Had the scope not been cut, the full 196 points at
the sprints' CPI of 1.54 would have implied `392 / 1.543 = 254` hours — **32%
over capacity**. The cut held the sprints to 17%; reinstating three stories on
22 December took the project to 27%, which is what getting every member to nine
functions cost.

So the honest summary of EVM on this project is that **CPI measured the
estimation rate well and the budget it measured against was never the binding
constraint.** The constraint was capacity, which no EVM index reports.

### Worked example — the arithmetic to copy, using hypothetical figures

**These are not this project's numbers.** They are a sprint that went badly, worked
through so that every formula is shown against a case where the indices fall below
1.0. This project's real Sprint 1 arithmetic is in §4 above, where CPI is 1.70 and
SPI is 1.00.

Suppose at a review 58 of the 64 planned points are closed, against a 384-hour
baseline, and the team has logged 140 hours:

```
PV   = 64 x 2                    = 128 h
EV   = 58 x 2                    = 116 h
AC   =                             140 h
CV   = EV - AC = 116 - 140       = -24 h      (over budget by 24 h)
SV   = EV - PV = 116 - 128       = -12 h      (behind schedule by 12 h)
CPI  = EV / AC = 116 / 140       = 0.829      (getting 0.83 h of value per hour spent)
SPI  = EV / PV = 116 / 128       = 0.906      (running at 91% of planned pace)
EAC  = BAC / CPI = 384 / 0.829   = 463 h      (projected total at this efficiency)
ETC  = EAC - AC = 463 - 140      = 323 h
VAC  = BAC - EAC = 384 - 463     = -79 h      (projected 79 h overspend)
TCPI = (BAC - EV) / (BAC - AC)
     = (384 - 116) / (384 - 140) = 1.098      (must run 10% more efficiently from here)
```

**Reading it.** CPI 0.83 with SPI 0.91 is the signature of *underestimation*, not of poor
execution: the team is delivering nearly to pace but each point is costing 20% more than
the 2-hour rate assumed. The correct response is to recalibrate the hours-per-point rate
for Sprints 2 and 3 rather than to ask for more hours, and to note that TCPI of 1.10 is
achievable, whereas a TCPI above about 1.25 would mean the plan, not the effort, has to
change.

This block is kept as a worked method rather than replaced, because it shows every
formula against indices below 1.0, which this project never produced. **The project's own
figures are in §4**, computed the same way and with the arithmetic lines shown for the
same reason: the calculation is as much the evidence as the result.
