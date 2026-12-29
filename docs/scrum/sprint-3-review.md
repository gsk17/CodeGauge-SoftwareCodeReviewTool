# Sprint 3 Review

**Sprint:** Mon 7 Dec – Sun 20 Dec 2026
**Held:** Saturday 19 December 2026, brought forward one day because all 55
points had merged
**Present:** Gunjan (gsk17), Kasam (khm12), Saaket (ssl21), Harshita (hcg22)

**Committed 55 points across 9 stories. Closed 55. Carried nothing.**

## 1. Sprint goal

> A reviewer can run the tool, point it at a Python file, read the findings, and
> have the review saved and read back after a restart.

**Met in full**, and checked clause by clause against the running program rather
than against the backlog:

| Clause | Demonstrated by |
|---|---|
| run the tool | `python main.py` prints the five-option menu — US39 |
| point it at a Python file | option 1 takes a path and reviews it — US37 |
| read the findings | the report renders with functions, issues and a score — US38 |
| have the review saved | `reviews.dat` gains the review on success — US36a |
| and read back after a restart | a second process shows it under option 3 — US36b |

That is the first sprint goal in three to be met in the sense the goal was
written. **Sprint 2 delivered 63 of 63 points and met its goal only in part**,
because the goal described capabilities that had been Sprint 3 stories since
Sprint 0 and no tracked measure noticed. The fix agreed at that review — check
the goal against the committed stories on the planning day — is what made the
difference, and it cost one paragraph in the backlog.

## 2. Increment demonstrated

A live session was driven through all five options: the thresholds listed, a
threshold refused (`0`) and one accepted (`nesting_limit = 2`), a file reviewed,
the same file reviewed again, the history shown, and the program quit. A
separate run of the process then showed the history from the first.

| Option | Behaviour |
|---|---|
| 1 Review a file | a full report, or `Cannot read file: …` for a bad path, without ending the session |
| 2 Change a threshold | `nesting_limit is now 2`, or `Rejected: '0' is not a usable value for 'nesting_limit'` |
| 3 Show the review history | `History: 2 reviews, 0 unreadable lines.` and a line each |
| 4 Show the current thresholds | all seven names and values |
| 5 Quit | `Goodbye.` |

`python main.py` is a working program for the first time. Before this sprint it
printed a banner.

## 3. Stories Done

| Cycle | Stories | Points | Merged |
|---|---|---|---|
| 1 | US09 `scan_file`, US15 `function_length_rating`, US24 `rule_line_length`, US36a `save_review` | 26 | 10 Dec, PRs #62–#65 |
| 2 | US37 `review_file`, US18 `complexity_rating`, US38 `format_report`, US36b `load_history` | 24 | 15 Dec, PRs #69–#72 |
| 3 | US39 `run()` | 5 | 19 Dec, PR #73 |

Every story met the Definition of Done: three commits in TDD order, author
equal to committer, black-box tests before the implementation, white-box and
symbolic analysis after, 100% statement coverage, a reviewer from the rotation,
and an issue closed by the pull request.

**Nothing was carried out of the sprint.**

## 4. Measurement

| Measure | Sprint 1 | Sprint 2 | Sprint 3 |
|---|---|---|---|
| Committed | 56 | 63 | 55 |
| Completed | 56 | 63 | **55** |
| Carried | 0 | 0 | **0** |
| Velocity | 56 | 63 | **55** |
| Tests at close | 725 | 1305 | **1997** |
| Statements under test | — | 401 | **747** |
| Statement coverage | 100% | 100% | **100%** |

**692 tests were added this sprint** — more than the whole suite at the end of
Sprint 1 — against 346 further statements.

### Earned value

Hours were agreed at this review and entered in `docs/measurement/time-log.md`,
whose Sprint 3 table was also replaced: it had listed the pre-re-cut 77-point
scope, including seven stories dropped on 6 December.

```
PV = 110 h     EV = 110 h     AC = 81.0 h
CPI = 110 / 81.0 = 1.36        SPI = 110 / 110 = 1.00
CV  = +29.0 h                  SV  = 0
```

**SPI is 1.00 by construction and is not a finding.** A sprint that commits 55
points and closes 55 has EV = PV. All three sprints report 1.00 for the same
reason, and SPI carries information during a sprint — which is what the burndown
shows — rather than at its close.

**CPI falls for the second time: 1.70, 1.61, 1.36.** The cause is the mix, not
the pace. Sprint 2 measured a first-of-its-kind story at 1.63 h/point against
1.09 for a repeat, and Sprint 3 was 34 of 55 points in firsts, the highest
proportion of the project.

**The forecast was 77.4 hours and the sprint took 81.0 — 4.6% over, and one
hour through the 80-hour capacity.** That is the first forecast this project
built from its own measured rates rather than from the rate assumed at Sprint 0,
and 4.6% is its measured accuracy. Sprint 2 missed the same capacity trigger by
ninety minutes; this sprint crossed it by an hour.

Project to date: **348 budgeted hours against 225.5 actual, CPI 1.54.**

## 5. The headline finding: the tool fails its own review

US37's concolic walk was seeded with a file from this repository rather than a
constructed input — the first time in three sprints that happened. It answers a
question no constructed seed can: **does the tool stay quiet on its own code?**

It does not. `core/line_metrics.py` — 74 lines, two small validated functions,
documented at length — scores **59, grade C**, and all four of its issues are
false.

| Reported | Reality | Cause |
|---|---|---|
| comment ratio 1% | one of the best-documented files in the repository | docstrings are classified as code |
| cyclomatic complexity 14 | two `if` statements, real complexity 3 | English *and* / *or* inside docstrings counted as boolean operators |
| nesting depth 6, twice | nothing nested deeper than two | a continuation line aligned under an opening parenthesis |

The third was **predicted in writing**. `depth_from_indent`'s own docstring, from
Sprint 1, says *"a continuation line, a hand-aligned argument list or a file
mixing conventions all produce widths that are not whole levels"*. US03 recorded
the hazard, US09 wired a measurement to it, and nothing between them noticed,
because no test before this one measured a file written in the project's own
house style.

**Every stage of the pipeline satisfies its own contract, and the tool still
mis-measures ordinary Python.** Thirty-three functions, 1997 tests and 100%
coverage did not catch it; one real file did.

That is the strongest argument this project has for integration-level testing,
and it is the finding the report should lead with. It is also the clearest
statement of what coverage does not mean: the three faulty lines were covered,
repeatedly, from the first sprint.

**They are recorded as defects and deliberately not fixed in this sprint.** The
root cause of the first two is `classify_line`, Sprint 1 code with seven suites
of its own; a change there moves numbers in every downstream story. See §8.

## 6. What the white-box work produced beyond the stories

### Two results that no single module could state

**A file with one function can never score 0.** At most `5n + 1` issues are
possible — five per-function rules and one per file — each costing at most 15,
so a one-function file floors at exactly **10**. `score_from_issues`' zero floor
is unreachable through the pipeline until a second function exists. The bound
needs the rule count, the weight and the record structure together, and US37's
concolic walk reached it independently by failing to satisfy a negation and
having to add a function.

**The critical cap binds in a window 15 points wide** — exactly three criticals
on an otherwise nearly clean file. The decision US29's docstring spends twenty
lines defending is correct and governs a narrow range, and both halves of that
are now written down.

### Five dead branches, in two kinds

| Kind | Stories | Proof |
|---|---|---|
| arithmetic — no integer satisfies it | US13, US09 | an unsatisfiable system |
| type — no value of that shape exists | US36b, US39 ×2 | a callee's postcondition |

The second kind was discovered this sprint and is cheaper to prove.

### Three exploration shapes, from one procedure

Chain (the six rules, US39), cube walked as a Gray code (US18, US38), and
accumulation (US37). **The shape tracked the program every time and never the
technique** — the most useful general thing this project learned from applying
four techniques to thirty-three functions.

### Two invariants proved by reading control flow rather than by solving

US38's output is always `8 + records + issues` lines; US36b accounts for every
line of a history exactly once. Neither is a property of any path. Two in one
cycle after none in two sprints: **the measurement stories had witnesses, the
orchestration stories have invariants.**

## 7. Individual completion — three members are one function short

The individual mark requires each member to cover **nine functions**. Counting
the sections in each member's symbolic-execution document, which is the
evidence:

| Member | Functions complete | Missing |
|---|---|---|
| Saaket (ssl21) | **9 of 9** | — |
| Gunjan (gsk17) | 8 of 9 | one |
| Kasam (khm12) | 8 of 9 | one |
| Harshita (hcg22) | 8 of 9 | one, and see below |

**Saaket is the first member to finish**, and the only one whose ninth function
survived the 6 December re-cut — US39 was added at that review, which is
precisely where the other three lost theirs. The 35 points dropped were US25
and six COULD stories, and those were the ninth stories of the other three
members.

**Harshita's count depends on a judgement**: US36 was split into US36a and
US36b, so she has eight sections but arguably seven stories. If a marker counts
US36 as one story she is two short rather than one.

This is the most consequential thing in the review and it was not visible in any
tracked measure — the burndown tracks points, the backlog tracks stories per
sprint, and neither tracks functions per member against the requirement. §8
carries the action.

## 8. Items carried out of this review

| # | Item | Owner | By |
|---|---|---|---|
| 1 | Record the three defects as Defects 10–12 in `README.md`, with cause and scope | Gunjan | 21 Dec |
| 2 | Scope the `classify_line` fix: docstrings as comments, and prose excluded from boolean-operator counting. Estimate the blast radius across the seven suites before agreeing it | Gunjan | hardening week |
| 3 | Decide whether the continuation-line nesting fault is fixed or documented as a known limitation | Kasam | hardening week |
| 4 | ~~Enter actual hours for all nine Sprint 3 stories, and replace the stale 77-point table~~ — done at this review | all four | ✅ |
| 5 | ~~Answer the `time-full.md` provenance question, open since 11 December, so Actual Cost has one defensible source~~ — **resolved 23 December**: `time-full.md` was deleted. It was untracked, marked 39 of its 40 rows `est.`, and contradicted `time-log.md` on every total. `time-log.md` is now the single source of Actual Cost, and its commit history is the provenance | all four | ✅ |
| 6 | Decide how each of the three members reaches nine functions: a dropped story reinstated, or a defect fix counted | all four | 21 Dec |
| 7 | Correct issue #68, still assigned to `gsk17` with label `m1` although US39 is Saaket's | Gunjan | 20 Dec |
| 8 | Add a ceiling to `Thresholds.validate`: `comment_ratio_min = 150` is accepted and satisfiable by no file | Saaket | hardening week |
| 9 | Replace the fabricated Sprint 3 data in `docs/cmmi/level2-audit.md:124` with the real figures, which now exist | Harshita | hardening week |
| 10 | Track `docs/design/plans/2026-11-04-code-review-tool.md`, and correct its calendar to agree with `scripts/stories.tsv` | Gunjan | hardening week |

## 9. Board screenshot

Saved to `docs/scrum/sprint3-board.png`, filtered to `sprint:"Sprint 3"`, with
every column empty except Done.

**The Done column shows 11 items, not the 9 stories this sprint committed, and
the difference is deliberate.** Sprint 3's nine stories are eight GitHub issues:
US36 is one issue, #32, delivering two functions as US36a and US36b. The other
three cards are US06 (#33), US16 (#36) and US32 (#30), the stories reinstated on
22 December after this review. They carry the Sprint 3 field on the board because
that is where the board groups the last of the work, but they are **not part of
the 55 points**, and the figures in section 3 exclude them. The 16 points they
carry are accounted for separately in
[../measurement/time-log.md](../measurement/time-log.md) and
[../measurement/evm.md](../measurement/evm.md).

## 10. Increment

`main` at `9dfdb5e`, 1997 tests passing, 747 statements at 100% statement
coverage, nine pull requests merged this sprint as merge commits with the
three-commit history intact behind each.

**The product backlog is complete as re-cut.** Thirty-three functions exist
across `core/`, `cli/` and `model/`; nothing in the committed scope of any of
the three sprints is unfinished.

## 11. What remains before submission

The report (≤5000 words) and the video, scheduled 28 December – 3 January, plus
the hardening items above. The `README.md` collaborator placeholder at line 67
is still unfilled and is the cheapest marking criterion in the project to lose.
