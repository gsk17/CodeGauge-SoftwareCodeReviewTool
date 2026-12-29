# CodeGauge — A Static Code Review Tool for Python

**CO7095 Software Measurement and Quality Assurance — Group Assignment Report**
**Project #17: Software Code Review Tool**
Module: CO7095, 2026-27 Semester 1
Submission: 4 January 2027

---

# Section A

## A.1 Introduction

CodeGauge is a Python backend static analysis tool, created for project #17. It does not
execute the source code, but instead reads it and converts all functions to a list of
integer measurements; applies quality rules that can be configured; rates each finding by
how much it exceeds the quality rule; reports a score out of 100 and a letter grade.
Reviews are added to a serialised text file, and are read back on the next run, allowing
the quality of a file to be monitored across runs.

It is intentionally limited: The front end is a five-option text menu, the history is a
pipe-delimited text file, and the program has no GUI, database or third-party runtime
dependency. The analysis is **line-based rather than syntactic**, and the `ast` module is
not used. The decision was made in Sprint 0 for two reasons: (1) the module doesn't teach
`ast`; and (2) a line-based scanner can have every stage after it take integers instead of
source text. Path conditions of a function over integers can be partitioned for black-box
testing and symbolically executed by hand since they are reduced to linear integer
constraints. The design decision and the assessment requirement is one and the same.

The cost is a set of approximations; nineteen are recorded in the README, four of which
were discovered in the last week by using the finished tool on the project's own source
(A.3).

This report covers planning and estimation (A.2), what was built (A.3), testing and
coverage (A.4), the CMMI Level 2 audit (A.5), and what the measurement told the team
(A.6). The team's organisation is described in section B. The repository, with the full
branch and pull-request history, is at
<https://github.com/gsk17/CodeGauge-SoftwareCodeReviewTool>.

## A.2 Software planning and design

### A.2.1 User stories, ownership and story points

The product backlog has 36 user stories with an estimated 196 points in Sprint 0, each
member owns a vertical slice of the product backlog. The per-member summary is provided in
Table A.1; Appendix A provides each story's ID, owner, points, sprint and full function
path.

**Table A.1 — Planned and delivered work per member**

| Member | Slice | Planned points | Delivered points | Functions |
|---|---|---|---|---|
| Gunjan (M1) | scanning, line metrics, review pipeline | 46 | 38 | 9 |
| Kasam (M2) | complexity metrics | 55 | 55 | 9 |
| Saaket (M3) | rule engine, severity, CLI | 47 | 44 | 9 |
| Harshita (M4) | scoring, history, persistence | 48 | 53 | 9 |
| **Total** | | **196** | **190** | **36** |

The balance check at the end of planning poker results in planned totals within 9 points
of each other on a mean of 49. Delivered totals are broader (17) due to re-cutting of
Sprint 3 at the Sprint 2 review (A.2.3). There are 19 points in the product backlog on
four stories.

It wasn't points that mattered. Each member and each function is evaluated separately, the
last column is nine functions per member. There is no tracking and the consequence is
repeated in A.6.

### A.2.2 Planning poker

Estimation was done using planning poker with a Fibonacci deck (1, 2, 3, 5, 8, 13), a max
of 3 rounds per story, and a reference story set first: `classify_line` at 3 points, where
all members could read the whole story before voting. Where three rounds did not converge,
the story was split rather than averaged — averaging produces a number nobody argued for.

Evidence is in Appendix E. The only significant difference was in the estimate for
`parse_record_line`: round 1 got 3, 5, 8 and 13, with two members estimating the parsing
and two estimating the parsing plus the rejection semantics for a corrupt line. Round 2
converged on 8. The high card was the correct one, and that story took 13.0 hours, which
was the most expensive in the project, so it is worth taking the time to record the
outlier.

### A.2.3 Sprints, burndown and velocity

Three sprints of two weeks duration were conducted from 9 November to 20 December 2026
with each sprint having a backlog, daily stand-ups, review and retrospective. Burndown
charts are included in Appendix D; they are summarised in Table A.2.

**Table A.2 — Velocity and cost per sprint**

| Sprint | Committed | Delivered | Carried | Velocity | Actual hours | CPI | SPI |
|---|---|---|---|---|---|---|---|
| 1 | 56 | 56 | 0 | 56 | 66.0 | 1.70 | 1.00 |
| 2 | 63 | 63 | 0 | 63 | 78.5 | 1.61 | 1.00 |
| 3 | 55 | 55 | 0 | 55 | 81.0 | 1.36 | 1.00 |
| **Mean** | **58** | **58** | **0** | **58** | **75.2** | **1.54** | **1.00** |

![Figure A.2 — velocity against CPI, three sprints](../measurement/velocity-cpi.png)

Three sprints completed in full, with no carry over, all ending on day 9 of 10. There are
two aspects of the charts that should not be smoothed.

The 0/100 rule means that a story is only considered complete when it is merged, and earns
nothing before, so the line is flat for 2 days of a 3 day cycle and drops when 4 pull
requests are merged in the same day. The widest gap from the ideal in Sprint 2 was day 8,
13.4 points behind, with every implementation written and nothing merged — a reader of the
chart alone would see a project in trouble the day before it closed early. **The
worst-looking day of a sprint is a property of the measure, not of the work.**

SPI is 1.00 in all three sprints, which is arithmetic rather than a finding. By
construction, a sprint that commits *n* points and closes *n* has EV = PV. SPI carries
information during a sprint and none at the close.

The retrospectives changed three things: Sprint 1's added random-based
black-box testing to the Definition of Done, after a day was lost retro-fitting
it to four stories; Sprint 2's added an hours forecast to planning, so a sprint
commits to the scope that fits 80 hours rather than to a point total; and
Sprint 3's recorded that a check nobody is forced to act on is not a check.

### A.2.4 PERT network and critical path

Fifteen activities were identified, with their dependencies and estimated with three-point
estimates, where `te = (o + 4m + p) / 6` and `sigma^2 = ((p - o) / 6)^2`. The network is
shown in Figure A.1 and the full forward and backward pass and the slack for each activity
is shown in Appendix D. For activity I, the test packages and coverage gate:

```
te    = (4 + 4 x 6 + 11) / 6 = 6.50 days
var   = ((11 - 4) / 6)^2     = 1.36
ES    = 21.33   EF = 27.83   LS = 21.33   LF = 27.83
slack = LS - ES = 0, so I is on the critical path
```

![Figure A.1 — PERT activity-on-node network, critical path in red](../measurement/pert-network.png)

The critical path is **A → B → C → E → D → H → I → J → M → N → O**, of **46.00 working
days** with a standard deviation of 2.78. The total of all activities is 63.17 days, so
four members working in parallel save 17.17 days compared to working serially.

The analysis revealed a true schedule risk and modified the plan. There are approximately
41 working days in the calendar from 5 November to 3 January. Assume that the critical
path follows a normal distribution:

| Target | Z | Probability of finishing |
|---|---|---|
| 42 days | −1.44 | ~7% |
| 46 days | 0.00 | 50% |
| 50 days | +1.44 | ~93% |

A plan that has a 7% chance of fitting its window is not a plan. The three mitigations
that came from the slack table: the two activities with the highest slack were deferred
outside the critical window, the three-cycle sprint structure meant that four members were
on separate modules in parallel, and the Definition of Done meant that a story could merge
the day its tests passed, not at a sprint boundary. All three sprints were then closed a
day early.

### A.2.5 Cost estimation: COCOMO I, COCOMO II and EVM

Size was not estimated – it was measured from the Sprint 0 throwaway prototype: 2.083
KLOC, with the test packages 2.600 KLOC. That number was used for all three models.

That sizing was half correct when it was submitted: delivered production code is **2.091
KLOC**, a 0.4% error and the best single result in the estimation work. The delivered
total is **22.004 KLOC**, 8.5 times the projection, because five technique packages for
each of 36 functions give a test-to-production ratio of **9.5 : 1** — a property of the
assessment, not of the product.

A small team, familiar problem, no hard interface constraints: COCOMO I Basic, organic
mode:

```
E = 2.4 x 2.600^1.05 = 6.55 person-months
D = 2.5 x 6.55^0.38  = 5.11 months,  staff = 1.28
```

All fifteen cost drivers are rated in the COCOMO I Intermediate. Their product has EAF =
0.788, and is dominated by low required reliability, low database size and very high
programmer capability against high complexity:

```
nominal  E = 3.2 x 2.600^1.05 = 8.73 person-months
adjusted E = 8.73 x 0.788     = 6.88 person-months
```

COCOMO II Early Design, which has five scale factors and seven effort multipliers, yields
the highest of the three, namely 10.51 person-months, due to the fact that the diseconomy
of scale that a 2.6 KLOC project does not have is applied by the scale exponent of 1.1182.
All three over-estimate significantly: the project required 225.5 person-hours, which is
equivalent to 1.48 person-months at COCOMO's 152 person-hours per month.

| Size basis | Basic | Intermediate | COCOMO II | Over-estimate |
|---|---|---|---|---|
| as estimated, 2.600 KLOC | 996 h | 1,045 h | 1,598 h | 4.4x to 7.1x |
| production only, 2.091 KLOC | 791 h | 832 h | 1,252 h | 3.5x to 5.6x |
| all delivered source, 22.004 KLOC | 9,369 h | 9,843 h | 17,402 h | **41x to 77x** |

The final row is interesting to note: a model trained on delivered product, given a
codebase that's 90% test code, over-estimates by two orders of magnitude. The difference
is not in the numbers, it's in the calibration — all three are used for projects that are
one to three orders of magnitude bigger, and where the effort is mostly about
communication and rework between teams. The estimate still got its credit: it established
the earned value budget of 2 hours per point.

Earned value budgeted 2 person-hours per story point, and had a Budget at Completion of
392 hours for the original 196 points. The baseline was changed once, intentionally, when
the Sprint 2 review re-cut Sprint 3: the three sprints measure 174 points against 348
budgeted hours, and the project figure is **348 / 225.5 = 1.54** (Table A.2). Another 16
points (US06, US16, US32) merged on 22 December following the closure of Sprint 3, bring
the delivered scope to 190. Their hours were reconstructed by the first/repeat method at
18.0, and confirmed by their owners, resulting in a 243.5 hours to 380 BAC and a CPI of
1.56. The per-sprint indices are based only on logged hours.

CPI falls every sprint: 1.70, 1.61, 1.36. The cause is the mix of work and not the pace;
Sprint 2's data separates first-of-their-kind stories from repeats of a shape already
built — 1.63 hours per point against 1.09 — while Sprint 3 had 34 of its 55 points in
firsts, the highest percentage of the project. A forecast based on those measured rates
predicted 77.4 hours for Sprint 3; it took 81.0, **4.6% low**. That is the measured
accuracy of the team's own estimation model and the most useful number the project
produced.

There is one caveat to note: The hours logged for Sprint 2 were at the point of work,
whereas the hours logged for Sprint 3 were reconstructed at the close, so the forecast
comparison is an indication and not a result. The CPI trend is not as reliant on them: the
first two sprints were recorded and the third is backed up by the mix of work.

## A.3 Implementation

### A.3.1 Back-End

The product has 36 functions in three packages. Data is unidirectional:

```
file -> scanner -> FunctionRecord -> complexity/metrics -> rules -> severity
     -> scoring -> ReviewReport -> formatter / storage
```

![Figure A.3 — the one-directional data flow](../measurement/architecture.png)

The only module that reads characters is `core/scanner.py`. It classifies every line as
blank, comment or code, identifies function headers, and reduces each function to a
`FunctionRecord` of 11 integers, which are then passed to `core/complexity.py` to
calculate cyclomatic complexity and 4 ratings, to `core/rules.py` to compare each
measurement with a configured limit and return an `Issue` or `None`, to `core/severity.py`
to band every finding on one scale, to `core/scoring.py` to convert issue counts to a
score and a grade, to `core/storage.py` and `core/history.py` to persist and compare
reviews, and to `cli/review.py` to run the pipeline, to `cli/formatter.py` to render a
report, and to `cli/menu.py` for the loop.

All that follows the scanner reads integers. The design decision is for testability not
for elegance, that is, a function over integers has enumerable partitions and path
conditions that are linear integer constraints, which allowed the white-box and research
aspects of the project to be tractable by hand for 36 functions.

Rather than use tables to implement branching, comparisons are made in-line. A severity
band consists of 4 comparisons, as opposed to using an interval map. Increasing the
cyclomatic complexity in this way is intentional. The execution paths through the code in
A.4.3 are of interest, and there would be one path through a table to implement the same
functionality.

**Each record** is on a separate line and fields within a record are separated by pipe
characters. The first field on each line indicates how many fields follow.

```
REPORT|<file>|<code>|<comment>|<blank>|<score>|<grade>|<timestamp>
FUNC|<name>|<start>|<loc>|<params>|<depth>|<cc>|<rating>
ISSUE|<code>|<severity>|<line>|<message>
```

Each tag is on its own line, as opposed to including counts in a header, so **corrupting
one line loses that one record, as opposed to the whole file**. `parse_record_line`
returns `None` if it can't process a line, and `load_history` counts those. There's no way
around this limitation either; a message containing `|` would be split into too many
fields. Since each message is created by one of the rules, based on a measurement and a
limit, none can contain `|`. The black-box tests confirm this for all six rules.

There are seven thresholds the user can set via the menu. Before they are saved, they are
validated. If validation fails, the thresholds are not changed.

**The greatest benefit to this project came from using the tool to analyze its own source
code**. Of the 74 lines in `core/line_metrics.py`, containing two very small, well
documented functions, the tool gave that file a score of **59, C**, with 4 issues, all of
which were false.

| Reported | Reality | Cause |
|---|---|---|
| comment ratio 1% | one of the best-documented files in the repository | docstrings are counted as code |
| cyclomatic complexity 14 | two `if` statements, real complexity 3 | the English words *and* and *or* inside docstrings counted as boolean operators |
| nesting depth 6, twice | nothing nested deeper than two | a continuation line aligned under an opening parenthesis |

There is also a fifth defect: `count_parameters` raises an exception on multi-line `def`
statements, so the tool **can't analyze 9 of its own modules**.

The third was foreseen in `depth_from_indent`'s docstring for Sprint 1: "Various
situations can result in width not being an integer multiple of the indent." Two sprints
later, code was added to detect one of these situations, but until then, no test had
looked at any file in the project to determine its width.

All four are described in the README and have not been corrected. The correction would
have involved more than just changing `classify_line`, since that function has no access
to more than one line at a time, and therefore, no way of knowing if the line it's looking
at is part of a docstring. Approximately 40 lines of code would have to be added to
`scan_file` and `_measure` to implement the fix. During submission week, it would have
been too risky to change the numbers in every affected story.

## A.4 Testing and Test Coverage Measurement

Tests are run using `pytest` with `coverage`. There are currently **2219** tests in the
suite, divided among five test packages each team member has created. Each test file
begins with a docstring identifying the function being tested and the testing technique
employed. The test file is also named after the function. Because of this, it's easy to
see which tests exercise each function.

### A.4.1 Black-Box Testing

Two testing strategies were used to create tests for all 36 functions.

**Equivalence partitioning with boundary value analysis**, in
`<member>/test/blackbox/equivalence_partitioning/`. Each input domain is split into
classes which are treated the same, with a case per class and a case either side of every
boundary. `classify_severity(actual, limit)` has four output bands, so there are four
partitions plus two invalid ones, and the boundary cases are `limit`, `limit + 1`, `limit
+ limit // 2`, one past it, `2 * limit - 1` and `2 * limit`.

**Random testing to check invariants**, in `<member>/test/blackbox/random_testing/`.
Inputs are generated using a fixed seed, and the tests assert properties that should be
true for all inputs, as opposed to specific values for given inputs. Some of the
properties tested are monotonicity, scale invariance, idempotence, and equality of the
result of writing to and then reading back from a file. Using the same seed each time
means a failure replays exactly.

With equivalence partitioning, an error was found one position past a boundary. Using the
invariants, it was determined `save_review` followed by `load_history` should reconstruct
the saved information, which is not stated anywhere in the specification.

**2219 tests run, all passed, with no skips.** The output is in Appendix C.

### A.4.2 White-Box Testing

Of the 36 functions, each was subjected to the three taught white-box techniques, in
`<member>/test/whitebox/`.

**Branch coverage** was achieved for each decision in each function, and tables were
created to show which tests exercised each branch. Since the 6 rule functions include a
call to `classify_severity`, branches of that function are also included in the tables for
those functions. Two other methods of achieving some level of branch coverage, symbolic
execution and concolic testing, are explained in A.4.3.

Coverage is measured with `coverage run -m pytest`: of the **806 statements** in `core/`,
`cli/` and `model/`, 0 are missed, for **100%** coverage. The gate found real gaps rather
than confirming a number. `scan_file` was 98% covered because no test had a blank line
*inside* a function body; `menu.run` was 99% because no test ended the input stream
mid-prompt; and `Thresholds.validate` held the project's only uncovered line for a whole
sprint — the same function as its most serious defect, which A.5 explains is no
coincidence.

### A.4.3 Research Component: Symbolic Execution and Concolic Testing

Each team member analyzed 9 of their functions to create, for each function, sample
inputs, path conditions expressed as conjunctions of linear inequalities on integers, a
solution to each path condition, and a table showing the concolic execution of each path.
Complete trees for these analyses are in Appendix B. Three examples are given below.

One path through `rule_complexity(cc, limit, line)` can't be taken. `classify_severity` is
inlined there. Control can't reach that point unless `cc > limit`, and `classify_severity`
returns INFO when `actual <= limit`. Therefore, the path condition to that leaf is

```
cc > limit  AND  cc <= limit
```

which is unsatisfiable (Figure A.4). No rule in the tool can emit an INFO issue,
regardless of the rule, 'limit', or input.

![Figure A.4 — rule_complexity's tree with classify_severity inlined; the INFO leaf is unreachable](../measurement/symbolic-tree.png)

**Negating the wrong thing.** During concolic execution of `scan_file`, control reached
the condition `relative > 0` in `_measure`, and there is no input that makes it false. The
problem has nothing to do with the arithmetic here. By the time `_measure` is called,
`_body_end` has already terminated the body at the first line not indented beyond the
header, so every line `_measure` sees is indented more. Since it's impossible to negate
the condition to be false, the branch is dead.

**Two types of dead branches were found, totaling five.** Of the five the project found,
they fall into these two categories.

| Kind | Functions | Proof |
|---|---|---|
| arithmetic — no integer satisfies it | `nesting_penalty`, `scan_file` | an unsatisfiable system |
| type — no value of that shape exists | `load_history`, `maintainability_index` (×2) | a callee's postcondition |

Examples of the second type were introduced in the last sprint. `Thresholds.validate`
rejects anything that isn't an `int`, and in particular, a `bool`. Since the value passed
to `validate` by `apply_threshold_change` is the result of calling `int()`, which can't
return either of those types, neither condition can be true. Once again, very little
effort is required to prove this, as compared to the more involved proof required for the
arithmetic cases.

**Variation in the results obtained using this method.** Applying the same process to 36
functions produced 3 different 'shapes' in the exploration. In each case, the shape
reflected the structure of the function, not the method used to explore it. The shapes
were a 'chain', where each condition had to be false to reach the next, a 'cube' of 2^k
independent conditions, and an 'accumulation', where each step added to the previous.

Two interesting properties of the program don't depend on any particular path through the
code. `format_report` always writes `8 + records + issues` lines, and `load_history`
processes each line of the history once and only once. Proofs of these properties involved
examining the control flow of the program. One use of negation, in `menu.run`, to assert
"you won't run out of responses", proves nothing is dead, since a person can follow that
path. Of the limitations of the method used here, this is the most obvious.

### A.4.4 Test Coverage of the individual testing technique

**Table A.3** shows the number of statements and tests each module contains.

| Member | Fn | EP | Random | Branch | Symbolic | Concolic | Total | Statements | Cov. |
|---|---|---|---|---|---|---|---|---|---|
| Gunjan (M1) | 9 | 137 | 94 | 103 | 118 | 95 | 547 | 222 | 100% |
| Kasam (M2) | 9 | 131 | 94 | 99 | 105 | 86 | 515 | 116 | 100% |
| Saaket (M3) | 9 | 160 | 104 | 108 | 106 | 98 | 576 | 222 | 100% |
| Harshita (M4) | 9 | 143 | 103 | 108 | 121 | 100 | 575 | 182 | 100% |
| Shared `model/` | — | — | — | — | — | — | 6 | 64 | 100% |
| **Project** | **36** | **571** | **395** | **418** | **450** | **379** | **2219** | **806** | **100%** |

M1 contains `scanner.py`, `line_metrics.py`, and `review.py`. M2 contains `complexity.py`.
M3 contains `rules.py`, `severity.py`, `formatter.py`, and `menu.py`. M4 contains
`scoring.py`, `history.py`, and `storage.py`. The six shared test cases exercise the four
data classes in `model/`. As A.6 says, since no lines of code are uncovered, there are no
uncovered lines to account for — a weaker statement than it sounds.

## A.5 CMMI Level 2 Documentation Audit

An assessment was done to determine if the project met the requirements of the six Level 2
process areas of CMMI. Details of the assessment, including evidence to support each
practice, are in `docs/cmmi/level2-audit.md`. A summary is given in Table A.4.

**Table A.4 lists the CMMI level 2 process areas.**

| Area | What the project did | Evidence |
|---|---|---|
| REQM | 36 stories traced from backlog to GitHub issue to branch to pull request to function | `stories.tsv`, issue list, branch list |
| PP | Planning poker, PERT with critical path, COCOMO I and II, per-member balance check | `pert.md`, `cocomo.md`, `planning-poker.md` |
| PMC | Daily burndown, velocity per sprint, EVM per sprint, risks re-checked at each review | `burndown-and-velocity.md`, daily scrum log |
| CM | One never-deleted branch per story, merge commits, three tags, reviewed pull requests | branch and tag lists |
| MA | 2219 cases, 100% of 806 statements, 190 points delivered (174 measured across the sprints), 225.5 logged hours against 348 budgeted; 243.5 against 380 project-complete | `coverage report`, `time-log.md` |
| PPQA | Definition of Done enforced per pull request, reviewer rotation, defects recorded not hidden | DoD, 37 merged pull requests |
| SAM | **Not applicable** — no supplier, no acquired component, standard library only | — |

Configuration management is best implemented. Each story has a branch created with the
name `feature/<username>-us<NN>-<slug>` which is never deleted. Three commits are made to
each branch, in test-first order, to add failing tests, implement the functionality, and
do white-box testing. Pull requests are used to merge the branches, with a merge commit,
to preserve this order in the repository's history. Three tags are added to designate each
sprint increment.

Two examples will show some of these practices in use.

**Inconsistencies in the requirements were uncovered** during traceability. US37, 38, and
39 were added at the Sprint 2 review and included in that sprint's backlog, branch list,
plan, and burndown. For 9 days, **no GitHub issues were created** for these user stories.
When a pull request was created to merge one of these user stories, there was no issue to
close. At that point it was realized two other Definition of Done criteria hadn't been
met. Issue 32 was still assigned to the member who had previously worked on that user
story. These errors were corrected and noted in the PMC. The only metric the PMC was
concerned with was functions per member.

**The team created a test to initially pass.** In sprint 3 a test added at commit 1 was
unable to fail as intended at commit 2. It claimed to check if a rule to limit complexity
was triggered. The limit was 10 and the complexity of the fixture was 6. The fix was
included in that commit along with an explanation. Two days were lost that sprint, one due
to a missed meeting and one to a bad commit. Both are noted in the daily scrum log.

## A.6 Conclusion

Overall the project completed 190 of the 196 story points planned. 36 functions were added
during the 3 sprints, each of which finished a day early with no work carried over.
Running `python main.py` reads and writes a file containing a review of that file. There
are 2219 tests that pass and every line of code in `core/`, `cli/` and `model/` is
executed by at least one of those tests. 4 stories totaling 19 points remain in the
product backlog.

**Other than to decorate, what use was the information the team gathered?**

Velocity and SPI decorated: three sprints at 100% of commitment give an SPI of 1.00 by
construction. During a sprint the burndown chart was of some value, but at the close it
said nothing.

CPI decreased each sprint. Using A.2.5 it can be seen that it was not the team's pace that
caused this, but something else. During Sprint 3 the team predicted they would be 4.6%
short, and they were. Of all the measures taken on this project, this is the only one
where the team has any control over both ends of the feedback loop.

From the first sprint to submission the project held 100% statement coverage, and
CodeGauge still mis-measures ordinary Python: it counts docstrings as code, English prose
as boolean operators, and a continuation line as nesting. Those faulty lines were
exercised every time that section ran, from the sprint they were written in. **Coverage
tells you a line has executed, not that it is correct**, and the defects surfaced the
first time the completed pipeline processed a real file rather than a test fixture.

There are three changes the author would make. First, use the coverage tool on some real
code during the first sprint, as opposed to the last week of the project. Second, in
addition to points, each team member should track the number of functions they complete.
Changing the size of stories to better utilize team members' time negatively impacted
three members' goals and went unnoticed for 13 days. Finally, each time a story is
completed the team should record the effort to complete it, as opposed to estimating that
effort at the end of the sprint.

Nineteen limitations were documented as opposed to being discovered. Four of these were
found in the last week. A limitation stated up front is by design, one found by a marker
is a defect.

---

# Section B

## B.1 Introduction

Section B explains how the team was organized to do the work and what each member did.
This division of labor was established prior to writing any code and didn't change, so the
evidence in A.4.4 for each member comes directly from the repository.

## B.2 Team Structure

The team of four divided the product into 'vertical slices' as opposed to layers. M1 did
scanning and line based metrics, M2 did complexity metrics, M3 implemented the rule engine
to determine severity, and M4 did scoring and saved the results. Each member has complete
control over the modules in their slice and doesn't modify any other member's modules.

Vertical slices were chosen for an assessment reason and a technical one. The testing and
research components are marked individually, so each member needed their own set of
branch-heavy numeric functions to partition, cover and symbolically execute; with a
horizontal division one person would have done all the parsing and another all the glue
code. Technically, the one-way flow in A.3.1 lets slices compose using only the integers
in a `FunctionRecord`.

Scrum included all the ceremonies: planning with planning poker, a logged daily stand-up,
a review that demonstrated the increment against the Definition of Done, and a
retrospective producing one owned action. Code review ran on a fixed rotation — M1 for M2,
M2 for M3, M3 for M4, M4 for M1 — so nobody reviewed their own work. Decisions were
documented where they were made: design in the module docstring, process in the
retrospective, scope in the review.

## B.3 Team Contribution and Reflection

Each team member's stories and points, along with the functions they implemented, are in
Tables A.1 and A.4.4.

**Gunjan (M1)** implemented 9 functions in `core/scanner.py`, `core/line_metrics.py`, and
`cli/review.py`, including `scan_file` to read characters, and `review_file` to process a
file. He wrote 547 tests. He did the code review for M2. *Reflection:* It took 11 hours to
implement `review_file`, as compared to the 8.2 hours estimated, the biggest variance of
the sprint. During that time, the first compositional analysis of the project was done,
with 32,768 leaf combinations inlined. Using a real file, as opposed to a fixture, to seed
the concolic walk would have found 3 defects, and should have been done in Sprint 1.

**Kasam (M2)** — nine functions in `core/complexity.py`, including
`cyclomatic_complexity`, four ratings and `maintainability_index`. 515 test cases.
Reviewed for M3. *Reflection:* `complexity_rating` was the first function in the project
with no infeasible path, since it calls no other function. From that point I could see the
source of the dead code was delegation, not branching within a function. The hardest part
was accepting that a function with six parameters is the one its own rule would report.

**Saaket (M3)** — nine functions in `core/rules.py`, `core/severity.py`,
`cli/formatter.py` and `cli/menu.py`, and the first of the team to complete all nine. 576
test cases. Reviewed for M4. *Reflection:* the six rules are the cheapest stories per
point, and the write-ups say so rather than inflating them — very little was gleaned from
the fourth rule's concolic walk that the first had not already shown. The menu was the
opposite: the only function whose termination depends on its input rather than on the
structure of the code.

**Harshita (M4)** — nine functions in `core/scoring.py`, `core/history.py` and
`core/storage.py`, including the serialised format and its reader. 575 test cases.
Reviewed for M1. *Reflection:* `parse_record_line` took 13 hours against an 8-point
estimate and was the most expensive story in the project; the planning-poker outlier that
predicted it was discounted at the time. The format's value showed late: because
`load_history` reads back anything the tool writes, it is the only hard oracle the menu's
tests have.

---

# References

Use a consistent style throughout. Likely sources:

- Boehm, B. W. *Software Engineering Economics*. Prentice Hall, 1981. (COCOMO I)
- Boehm, B. W. et al. *Software Cost Estimation with COCOMO II*. Prentice Hall, 2000.
- CMMI Product Team. *CMMI for Development, Version 1.3*. Carnegie Mellon SEI, 2010.
- Pezzè, M. and Young, M. *Software Testing and Analysis: Process, Principles and
  Techniques*. Wiley, 2008.
- Walkinshaw, N. *Software Quality Assurance: Consistency in the Face of Complexity and
  Change*. Springer, 2017.
- King, J. C. "Symbolic execution and program testing". *Communications of the ACM*, 19(7),
  1976. (the original symbolic execution paper)
- Sen, K., Marinov, D. and Agha, G. "CUTE: a concolic unit testing engine for C". *ESEC/FSE*,
  2005. (the concolic testing paper)
- Module lecture slides, CO7095, University of Leicester, 2026-27.

---

# Appendices

Supporting documentation is in the zip file you submitted, at the locations shown.

---

## Appendix A — Delivered backlog

There were 36 functions to implement in 35 user stories. US36 implemented 2 of them. The
values in parentheses are from planning poker. More detail on each story can be found in
`docs/scrum/product-backlog.md`.

| ID | Sp | Owner | Pts | Function path |
|---|---|---|---|---|
| US01 | 1 | Gunjan | 3 | `core.scanner.classify_line` |
| US02 | 1 | Gunjan | 3 | `core.scanner.count_leading_spaces` |
| US07 | 1 | Gunjan | 3 | `core.scanner.is_function_header` |
| US10 | 1 | Kasam | 5 | `core.complexity.decision_points` |
| US11 | 1 | Saaket | 8 | `core.complexity.cyclomatic_complexity` |
| US12 | 1 | Kasam | 5 | `core.complexity.max_nesting_depth` |
| US19 | 1 | Saaket | 5 | `core.rules.rule_complexity` |
| US20 | 1 | Kasam | 3 | `core.rules.rule_nesting` |
| US26 | 1 | Saaket | 5 | `core.severity.classify_severity` |
| US28 | 1 | Harshita | 5 | `core.scoring.weighted_penalty` |
| US29 | 1 | Harshita | 8 | `core.scoring.score_from_issues` |
| US30 | 1 | Harshita | 3 | `core.scoring.grade_band` |
| US03 | 2 | Gunjan | 3 | `core.line_metrics.depth_from_indent` |
| US04 | 2 | Gunjan | 3 | `core.line_metrics.comment_ratio_percent` |
| US08 | 2 | Gunjan | 5 | `core.scanner.count_parameters` |
| US13 | 2 | Kasam | 5 | `core.complexity.nesting_penalty` |
| US14 | 2 | Kasam | 5 | `core.complexity.parameter_count_rating` |
| US17 | 2 | Kasam | 8 | `core.complexity.duplicate_block_score` |
| US21 | 2 | Saaket | 5 | `core.rules.rule_length` |
| US22 | 2 | Saaket | 3 | `core.rules.rule_params` |
| US23 | 2 | Saaket | 5 | `core.rules.rule_comment_ratio` |
| US31 | 2 | Harshita | 8 | `core.history.compare_scores` |
| US33 | 2 | Harshita | 5 | `core.storage.serialise_report` |
| US34 | 2 | Harshita | 8 | `core.storage.parse_record_line` |
| US06 | 3 | Gunjan | 5 | `core.line_metrics.line_length_grade` |
| US09 | 3 | Gunjan | 8 | `core.scanner.scan_file` |
| US15 | 3 | Kasam | 8 | `core.complexity.function_length_rating` |
| US16 | 3 | Kasam | 8 | `core.complexity.maintainability_index` |
| US18 | 3 | Kasam | 8 | `core.complexity.complexity_rating` |
| US24 | 3 | Saaket | 5 | `core.rules.rule_line_length` |
| US32 | 3 | Harshita | 3 | `core.history.trend_direction` |
| US36a | 3 | Harshita | 13 | `core.storage.save_review` |
| US36b | 3 | Harshita | — | `core.storage.load_history` |
| US37 | 3 | Gunjan | 5 | `cli.review.review_file` |
| US38 | 3 | Saaket | 3 | `cli.formatter.format_report` |
| US39 | 3 | Saaket | 5 | `cli.menu.run` |
| | | **Total** | **190** | **36 functions** |

The following stories were not completed during this sprint and have been returned to the
product backlog: US05 `comment_ratio_band` (3, #29), US25 `rule_duplication` (8, #39),
US27 `combine_severities` (3, #40), and US35 `history_statistics` (5, #31). At the end of
Sprint 0, 196 story points were estimated to implement the product; 190 were completed.

---

## Appendix B — Symbolic execution and concolic testing

The full research component is in the submitted zip at `docs/symbolic/`: one file per
member, one section per function, each giving the labelled source, the symbolic
execution tree, every path condition, a solved witness per path, the concolic
iteration table and the resulting test cases. The method is set out in
`docs/symbolic/WORKED-EXAMPLE.md`. Section A.4.3 works one function through in full.

| Member | File | Functions | Path-condition rows | Words |
|---|---|---|---|---|
| Gunjan | `docs/symbolic/gsk17-symbolic-execution.md` | 9 | 53 | 15,002 |
| Kasam | `docs/symbolic/khm12-symbolic-execution.md` | 9 | 67 | 13,784 |
| Saaket | `docs/symbolic/ssl21-symbolic-execution.md` | 9 | 56 | 14,070 |
| Harshita | `docs/symbolic/hcg22-symbolic-execution.md` | 9 | 68 | 15,198 |

### B.1 One function worked through: `classify_severity(actual, limit)`

US26, implemented by Saaket, contains the function used by all other rules to determine an
observation's severity. `A` is the value being assessed and `L` is the limit set for that
rule.

```python
def classify_severity(actual, limit):
    if actual < 0:                      # b1
        raise ValueError(...)
    if limit < 1:                       # b2
        raise ValueError(...)
    if actual <= limit:                 # b3
        return INFO
    if actual <= limit + limit // 2:    # b4
        return MINOR
    if actual < 2 * limit:              # b5
        return MAJOR
    return CRITICAL                     # b6
```

| Path | Path condition | Witness | Returns |
|---|---|---|---|
| P1 | `A < 0` | `(-1, 10)` | `ValueError` |
| P2 | `A >= 0 and L < 1` | `(5, 0)` | `ValueError` |
| P3 | `A >= 0 and L >= 1 and A <= L` | `(10, 10)` | `INFO` |
| P4 | `… and A > L and A <= L + floor(L/2)` | `(11, 10)` | `MINOR` |
| P5 | `… and A > L + floor(L/2) and A < 2L` | `(16, 10)` | `MAJOR` |
| P6 | `… and A > L + floor(L/2) and A >= 2L` | `(20, 10)` | `CRITICAL` |

Six paths, six tested, no infeasible path at `L = 10`. The integer floor is what makes the
bands solvable by hand: at `L = 10` the MAJOR interval is `A in {16..19}`, so `16` is the
boundary-adjacent witness and `20` is the first value in the CRITICAL range.

**The bands are not reachable at every limit.** Solving the same conditions with `L = 1`
gives `limit // 2 = 0`, so P4's interval `A > 1 and A <= 1` is empty and P5's
`A > 1 and A < 2` has no integer solution. At a limit of 1 only INFO and CRITICAL
remain, and since no rule calls the function unless `A > L`, **every finding becomes
CRITICAL**. That was found by symbolic execution, not by a failing test, and it is why
`Thresholds.validate` now refuses a limit below 2 (Defect 9, closed).

Every witness in those tables is committed as a test case under
`<username>/test/whitebox/symbolic_execution/` and `.../concolic_testing/`. Infeasible
paths are proved rather than chased: the clearest is in US29, where the cap assigns the
score 40 before the floor guard asks whether it is below zero, so the tree has nine
leaves rather than ten.

---

## Appendix C — Test coverage

| Scope | Tests | Statements | Coverage |
|---|---|---|---|
| Whole suite | 2219 | 806 | 100% |
| Equivalence partitioning | 571 | | |
| Random testing | 395 | | |
| Branch coverage | 418 | | |
| Symbolic execution | 450 | | |
| Concolic testing | 379 | | |
| Shared data classes | 6 | | |

| Member | Tests |
|---|---|
| Gunjan | 547 |
| Kasam | 515 |
| Saaket | 576 |
| Harshita | 575 |

Reproduced with `python -m coverage run -m pytest` then `python -m coverage report -m`.
Full per-module output is in `docs/measurement/coverage.md`.

---

## Appendix D — Burndown, velocity and earned value

![Burndown, Sprint 1](../measurement/burndown-sprint1.png)

![Burndown, Sprint 2](../measurement/burndown-sprint2.png)

![Burndown, Sprint 3](../measurement/burndown-sprint3.png)

![Velocity and CPI by sprint](../measurement/velocity-cpi.png)

| Sprint | PV | EV | AC | CV | SV | CPI | SPI | EAC | VAC |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 112 | 112 | 66.0 | +46.0 | 0.0 | 1.70 | 1.00 | 205 | +143 |
| 2 | 238 | 238 | 144.5 | +93.5 | 0.0 | 1.65 | 1.00 | 211 | +137 |
| 3 | 348 | 348 | 225.5 | +122.5 | 0.0 | 1.54 | 1.00 | 226 | +122 |

Total person-hours to date versus the new BAC of 348 for the 174 story points in the
sprints. Information is in `docs/measurement/evm.md` and
`docs/measurement/burndown-data.csv`.

---

## Appendix E — Planning poker evidence

Two rounds on planningpoker.com with all four team members present. Round 1 totalled 280
points, round 2 totalled 196, and 27 of the 36 stories moved. Everything is in the zip at
`docs/measurement/poker/Planning Poker/`: 36 screenshots for each round, the platform CSV
export and the session PDF for each round, and the per-member votes and discussion
outcomes. Both exports reconcile to `docs/measurement/planning-poker.md` exactly.

In US15 the team decided cards of 5, 8, 5, 5 should be 8, not the average of the 4 cards.

![Round 2, US15](../measurement/poker/Planning%20Poker/Round2/15.jpg)

![Round 2, US16](../measurement/poker/Planning%20Poker/Round2/16.jpg)

---

## Appendix F — GitHub Project board, per sprint

Each board shows stories for one sprint. Each story is represented by a card with fields
to show who is working on it, how many points it is worth, and when work on it will begin
and end.

![Sprint 1 board](../scrum/sprint1-board.png)

![Sprint 2 board](../scrum/sprint2-board.png)

![Sprint 3 board](../scrum/sprint3-board.png)

Sprint 3 has 11 cards. 8 of these represent the 9 stories the team committed to. US36
implements 2 functions, so only has 1 card. The other 3 cards are for US06, US16, and
US32, which were added to the backlog on December 22, after the sprint was over, and don’t
count towards the 55 points the team committed to.

---

## Appendix G — README

Instructions on how to extract the files from the zip, import them into PyCharm on a Percy
Gee lab machine, and run the tool with `python main.py` are in `README.md` in the root of
the zip. From there you can also run the tests in each test package separately by
technique and reproduce the coverage report. The 19 known limitations of the tool are also
listed, including the four defects it found when run on this project's own source.

https://github.com/gsk17/CodeGauge-SoftwareCodeReviewTool
