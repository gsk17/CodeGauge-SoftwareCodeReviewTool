# CMMI Level 2 (Managed) Documentation Audit

Project: CodeGauge - CO7095 project #17, Software Code Review Tool
Audit owner: Gunjan (gsk17). The Evidence column was completed as the project ran and
re-checked against the repository on 22 December 2026.

CMMI Level 2 means the process is **managed**: work is planned, performed, measured and
controlled at the project level, and the practices are institutionalised rather than
heroic. The six process areas taught in the module are audited below. For each, the specific
practice is stated, what the team did, and the artifact that proves it.

**An unevidenced claim scores nothing.** Every row needs a commit SHA, an issue number, a
file path or a screenshot path. Where a row is not yet true, leave it blank rather than
claiming it — a partially complete audit with real evidence reads better than a complete one
with assertions.

---

## 1. REQM — Requirements Management

*Purpose: manage the requirements of the project's products and identify inconsistencies
between those requirements and the project's plans and work products.*

| Practice | What we did | Evidence |
|---|---|---|
| SP 1.1 Understand requirements | The assignment brief was read in full and decomposed into 36 fixed-size user stories, each naming a function, a module and an acceptance condition | `scripts/stories.tsv`; `docs/design/plans/2026-11-04-code-review-tool.md` §User story backlog |
| SP 1.2 Obtain commitment to requirements | Each story has a named assignee who accepted it at sprint planning and estimated it themselves in planning poker | GitHub issues US01–US39, assignee field; `docs/measurement/planning-poker.md` |
| SP 1.3 Manage requirements changes | Every change to a requirement is recorded where it was decided, with its rationale and cost: scope changes in the sprint review that agreed them, process changes in the retrospective, and design decisions in the docstring of the function that implements them | `docs/scrum/sprint-2-review.md` §7 (the 35-point re-cut); `docs/scrum/sprint-3-review.md` §8; the three retrospectives; `docs/design/specs/2026-11-04-code-review-tool-design.md` §7.3 (what changed) |
| SP 1.4 Maintain bidirectional traceability | Every story traces forward brief → story → function → test package → symbolic write-up, and backward from any function to the story that required it | `scripts/stories.tsv` (function and module columns); report §Software planning & design story table |
| SP 1.5 Ensure alignment between work and requirements | Each pull request is reviewed against its issue's definition of done before merge | PR review history on each `feature/*` branch |

**Known inconsistency identified and managed (evidence of the practice working):** the brief
names test packages after `your_student_user_id` with the example `jw333`, while the team
initially supplied 9-digit student numbers. A directory named `259059915` cannot be a Python
package, so the requirement was traced back, the inconsistency raised, and the layout fixed
to use university usernames. Recorded in `docs/scrum/sprint-0-notes.md` and visible in the
repository layout: the four test packages are `gsk17/`, `khm12/`, `ssl21/` and `hcg22/`.

## 2. PP — Project Planning

*Purpose: establish and maintain plans that define project activities.*

| Practice | What we did | Evidence |
|---|---|---|
| SP 1.1 Estimate the scope | 36 user stories, 196 story points, decomposed from the brief | `docs/measurement/planning-poker.md` |
| SP 1.2 Establish estimates of work product and task attributes | LOC measured per module; story points per story | `docs/measurement/cocomo.md` §1 |
| SP 1.3 Define project lifecycle phases | Three 2-week sprints plus a setup phase and a hardening/reporting phase | `docs/design/plans/2026-11-04-code-review-tool.md` §Sprint calendar |
| SP 1.4 Estimate effort and cost | COCOMO I Basic and Intermediate and COCOMO II, with cost drivers and scale factors individually justified | `docs/measurement/cocomo.md` |
| SP 2.1 Establish the budget and schedule | PERT network with three-point estimates, forward and backward pass, slack and critical path; EVM baseline of 392 person-hours, re-based to 348 when the Sprint 2 review re-cut the scope | `docs/measurement/pert.md`, `docs/measurement/evm.md` |
| SP 2.2 Identify project risks | Schedule risk quantified: the critical path needs 46 days against ~41 available, ~7% confidence, with three mitigations drawn from the slack table | `docs/measurement/pert.md` §6 |
| SP 2.3 Plan data management | Review history in a serialised text file; `reviews.dat` git-ignored as runtime data | `.gitignore`; `core/storage.py` |
| SP 2.4 Plan the project's resources | Four members, one vertical slice each, planned equal within 9 points (46/55/47/48) and **delivered within 17** (38/55/44/53) after the 6 December re-cut; nine functions each | `docs/measurement/planning-poker.md` §Per-member workload, `docs/measurement/burndown-and-velocity.md` §5 |
| SP 2.5 Plan needed knowledge and skills | Research component on symbolic execution and concolic testing scheduled as its own activity (J) with a worked example written up for the team to follow | `docs/symbolic/WORKED-EXAMPLE.md`; PERT activity J |
| SP 2.7 Establish the project plan | One implementation plan covering all 16 tasks, reviewed by the team before execution | `docs/design/plans/2026-11-04-code-review-tool.md` |
| SP 3.3 Obtain plan commitment | All four members estimated every story themselves in planning poker and accepted their own slice before Sprint 1; commitment is evidenced by each member being the assignee of their own issues and the author of their own commits | `docs/scrum/meeting-notes.md`; `docs/measurement/planning-poker.md`; GitHub issue assignees; `git log --format='%an'` |

## 3. PMC — Project Monitoring and Control

*Purpose: provide understanding of project progress so corrective action can be taken when
performance deviates significantly from plan.*

| Practice | What we did | Evidence |
|---|---|---|
| SP 1.1 Monitor project planning parameters | Burndown updated daily; velocity per sprint; EVM row per sprint | `docs/measurement/burndown-and-velocity.md`, `docs/measurement/evm.md` |
| SP 1.2 Monitor commitments | Issue assignees and per-member point totals tracked per sprint. **The measure that mattered was functions per member, not points**, and nothing tracked it: the 6 December re-cut left three members at eight of the nine their individual mark needs, and it went unnoticed for thirteen days until the Sprint 3 review | `docs/measurement/burndown-and-velocity.md` §5 per-member table |
| SP 1.3 Monitor project risks | The schedule risk from PP SP 2.2 re-checked at each sprint review against actual velocity; the 6 December review acted on it | `docs/scrum/sprint-1-review.md`, `sprint-2-review.md`, `sprint-3-review.md` |
| SP 1.6 Conduct progress reviews | Daily stand-up note on the active issue; sprint review at each sprint end | GitHub issue comments; board screenshots `docs/scrum/sprint<N>-board.png` |
| SP 1.7 Conduct milestone reviews | Sprint review and retrospective at the end of each of the three sprints, six documents in all | `docs/scrum/sprint-1-review.md`, `sprint-2-review.md`, `sprint-3-review.md`; `docs/scrum/sprint-1-retrospective.md`, `sprint-2-retrospective.md`, `sprint-3-retrospective.md` |
| SP 2.1 Analyse issues | CPI and SPI computed per sprint; a CPI below 1 with SPI near 1 diagnosed as underestimation rather than slow work | `docs/measurement/evm.md` §4 |
| SP 2.2 Take corrective action | Four taken. **(a)** Sprint 1 day 4 lost to no work — recovered by an unplanned Sunday session on 15 November rather than carrying a story. **(b)** Sprint 1 DoD required "black-box test cases" without naming both strategies, which cost a day of retro-fitting — the DoD was amended to require both. **(c)** The Sprint 2 review priced the full 77-point Sprint 3 at ~105 hours against 80 of capacity and cut 35 points rather than requesting hours nobody had. **(d)** The Sprint 3 review found three members at eight of the nine functions their individual mark needs, caused by (c), and reinstated one story each | `docs/scrum/daily-scrum-log.md` 15 Nov; `docs/scrum/definition-of-done.md`; `docs/scrum/sprint-2-review.md` §7; `docs/scrum/sprint-3-review.md` §7 |
| SP 2.3 Manage corrective action | Each was carried to closure and the outcome recorded. **(a)** Sprint 1 closed on day 9, all 56 points. **(b)** No later sprint lost time to the same gap. **(c)** Sprint 3 delivered 55 of 55 in 81.0 hours against a forecast of 77.4. **(d)** US06, US16 and US32 were delivered on 22 December, taking all four members to nine functions | `docs/measurement/burndown-and-velocity.md` §5; `docs/measurement/time-log.md`; the four `docs/symbolic/*.md`, nine sections each |

## 4. CM — Configuration Management

*Purpose: establish and maintain the integrity of work products using configuration
identification, control, status accounting and audits.*

| Practice | What we did | Evidence |
|---|---|---|
| SP 1.1 Identify configuration items | CIs: the source modules under `core/`, `cli/`, `model/`; the test packages; the sample files; the measurement and CMMI documents; the plan and spec; `pytest.ini` and `.coveragerc`. Runtime data (`reviews.dat`) and build artifacts (`__pycache__`, `.coverage`) are explicitly **not** CIs | `.gitignore`; §CI register below |
| SP 1.2 Establish a configuration management system | Git with GitHub as the controlled repository; `main` holds only reviewed merges - 37 pull requests, plus one branch-to-branch merge recorded in PR #72 where US37 depended on US18 | `git log --merges --oneline main`; <https://github.com/gsk17/CodeGauge-SoftwareCodeReviewTool> |
| SP 1.3 Create or release baselines | One semantic version tag per sprint: `v0.1.0` at Sprint 1 review, `v0.2.0` at Sprint 2, `v0.3.0` at Sprint 3, `v1.0.0` at submission | `git tag` output |
| SP 2.1 Track change requests | One GitHub issue per unit of change; no code enters `main` without an issue. US37, US38 and US39 were added at the Sprint 2 review and ran nine days before their issues were created — recorded as a REQM lapse rather than back-dated | GitHub issues US01–US39, 37 merged pull requests |
| SP 2.2 Control configuration items | One branch per user story, `feature/<username>-us<NN>-<slug>`; merges only by pull request after review by another member; branches retained after merge as development evidence - 36 on the remote, none deleted | `git branch -r`; `gh pr list --state merged` |
| SP 3.1 Establish configuration management records | Commit messages carry the story ID (`feat(US19): ...`); merge commits name the task | `git log --oneline` |
| SP 3.2 Perform configuration audits | At each sprint review: every closed issue has a branch, a PR, a review and a merge; the suite is green; coverage is at or above target | sprint review notes; `docs/measurement/coverage.md` |

### Configuration item register

**Baseline** is the tag at which the item first came under control, taken from
`git log --diff-filter=A` on each path.

| CI | Type | Owner | Baseline |
|---|---|---|---|
| `core/scanner.py` | source | M1 | v0.1.0 |
| `core/line_metrics.py` | source | M1 | v0.2.0 |
| `core/complexity.py` | source | M2 | v0.1.0 |
| `core/rules.py`, `core/severity.py` | source | M3 | v0.1.0 |
| `core/scoring.py` | source | M4 | v0.1.0 |
| `core/history.py`, `core/storage.py` | source | M4 | v0.2.0 |
| `cli/review.py` | source | M1 | v0.3.0 |
| `cli/formatter.py`, `cli/menu.py` | source | M3 | v0.3.0 |
| `main.py` | source | group | v0.1.0 |
| `model/*.py` | source | group | v0.1.0 |
| `<username>/test/**` | test | each member | v0.1.0 |
| `tests/test_model.py` | test | group | v0.1.0 |
| `samples/*.py` | test data | group | v1.0.0 |
| `docs/**` | document | group | v0.1.0 |
| `pytest.ini`, `.coveragerc`, `.gitignore` | configuration | group | v0.1.0 |

`cli/review.py` is M1's because `review_file` is US37, Gunjan's story, even
though it sits in the package M3 otherwise owns: **ownership in this project is
per function, not per directory**, as PP SP 2.4 and the design specification
both record.

### Branching and merging strategy

```
main ──────●───────●───────●───────●──────────▶   only reviewed merges, tagged per sprint
            \     /         \     /
             ●───●           ●───●                 feature/<username>-us<NN>-<slug>
             one branch per user story, never deleted
```

Semantic versioning: `MAJOR.MINOR.PATCH` — MINOR for each sprint's delivered functionality,
PATCH for a defect fix within a sprint, MAJOR at submission.

## 5. MA — Measurement and Analysis

*Purpose: develop and sustain a measurement capability used to support management
information needs.*

| Practice | What we did | Evidence |
|---|---|---|
| SP 1.1 Establish measurement objectives | Four objectives: is the work balanced across members; are we on schedule; are we on budget; is the product adequately tested. Each has a named measure in SP 1.2 and a document that carries it | `docs/measurement/burndown-and-velocity.md` §5; `evm.md`; `coverage.md` |
| SP 1.2 Specify measures | Story points per member; velocity; burndown remaining; PV/EV/AC with CPI and SPI; statement coverage percentage; test pass rate; cyclomatic complexity per function | `docs/measurement/*` |
| SP 1.3 Specify data collection and storage procedures | Points from the sprint backlogs; hours recorded per story in `time-log.md`, which states for each sprint whether they were logged at the point of work or reconstructed at the close; coverage from `coverage report -m`; complexity from the tool's own analysis of its own source | `docs/measurement/time-log.md` |
| SP 1.4 Specify analysis procedures | PERT formulas, COCOMO formulas and EVM formulas all stated next to their results, with one worked example each | `docs/measurement/pert.md` §3, `cocomo.md` §2–4, `evm.md` §4 |
| SP 2.1 Obtain measurement data | **2219 test cases, 100% statement coverage over 806 statements, 100% pass rate** at the close of the project; 190 points delivered in total - 174 across the three sprints plus 16 reinstated on 22 December; 225.5 logged hours against the 348 budgeted for those 174, and 243.5 against 380 for the project once the three reinstated stories are priced, those three hours being reconstructed and owner-confirmed rather than logged at the point of work, and flagged as such | `coverage report -m` output, `docs/measurement/time-log.md` |
| SP 2.2 Analyse measurement data | Coverage gaps identified line by line and either covered or recorded as infeasible with proof | `docs/symbolic/WORKED-EXAMPLE.md` §2.2 (the proven-infeasible branch) |
| SP 2.3 Store data and results | All measurement artifacts committed to the repository and versioned with the code | `docs/measurement/` |
| SP 2.4 Communicate results | Reported at each sprint review and in §A.2 of the group report | `docs/scrum/sprint-1-review.md`, `sprint-2-review.md`, `sprint-3-review.md`; `docs/report/CO7095-group-report.md` §A.2 |

**The tool measures itself.** Running the review tool over its own `core/` modules is a
measurement of the product by the product, and the figures are reported in the report's
implementation section.

## 6. PPQA — Process and Product Quality Assurance

*Purpose: provide staff and management with objective insight into processes and associated
work products.*

| Practice | What we did | Evidence |
|---|---|---|
| SP 1.1 Objectively evaluate processes | Sprint-end audit against the Definition of Done: branch, PR, review, merge, green suite, full statement coverage | `docs/scrum/definition-of-done.md`; `docs/scrum/sprint-1-review.md`, `sprint-2-review.md`, `sprint-3-review.md` |
| SP 1.2 Objectively evaluate work products | Every merge reviewed by a member who did not write the code, on a fixed rotation - M1 reviews for M2, M2 for M3, M3 for M4, M4 for M1 - across all 37 merged pull requests | `gh pr list --state merged`; reviewer field on each PR; `docs/scrum/definition-of-done.md` |
| SP 2.1 Communicate and resolve noncompliance issues | Review findings recorded, graded and either fixed with a test that failed first, or recorded as an accepted deviation with the reason | PR review threads; `README.md` §Known limitations, 19 entries; the three retrospectives |
| SP 2.2 Establish records | Test-first discipline: every one of the 36 functions has a `test(USnn)` commit before its `feat(USnn)` commit on the same branch, and the tests were observed failing before the implementation existed; deviations recorded in the commit message that makes them | `git log --all --format='%s'` filtered by story ID: 36 story IDs (US36 counts twice, as US36a and US36b), every one with its `test` commit before its `feat` commit, 32 in the standard three commits and four in more - US01, US26 and US28 in four, US10 in five, all four being the stories closed on 11 November |

**Noncompliance recorded against ourselves (evidence of the practice working):** the
test-before-implementation order held for all 36 functions without exception, verified by
filtering `git log` by story ID. Two kinds of deviation from the *three-commit* shape are
recorded rather than tidied away.

**Four stories took more than three commits.** US01, US10 and US26 were implemented on
10 November and US28 on 11 November, under a Definition of Done that required "black-box
test cases" without naming both taught strategies. The omission was found once all four
had merged on 11 November as PRs #13 to #16, and was fixed the same night: the four
`test(USnn): random-based black-box tests` commits and `docs: require both black-box
strategies in the Definition of Done` are all timestamped 11 November, 23:36 to 23:39.
The 12 November stand-up is where the team wrote it up, which is why the daily scrum log
and the burndown date the remediation to the 12th while git dates it to the 11th; both
are the same piece of work. US10 took a fifth commit, `chore(US10): remove write-ups
belonging to other members, committed in error`, also that night. Amending the Definition
of Done to require both strategies is corrective action (b) at PMC SP 2.2.

**Three stories needed their commit-1 tests amended at commit 2**, each stated in the commit
message that makes the change rather than made quietly.

- **US09 `scan_file`** reached only 98% statement coverage once implemented, because no
  partition had a blank line inside a function body. Three partitions were added at
  commit 2.
- **US37 `review_file`** carried a fixture named `test_every_rule_can_fire_through_the_pipeline`
  that *could not* fire the complexity rule: four `if` statements and one boolean operator
  give a complexity of 6 against a limit of 10, so the one assertion the test existed for
  was passing vacuously. Corrected at commit 2.
- **US39 `run()`** reached 99%, because no partition ended the input stream while a
  threshold value was being asked for. One partition was added at commit 2.

All three were found by the coverage gate or by running the tests against a working
implementation for the first time — not by review. **A test written before the code can be
wrong in a way only the code reveals**, which is the limit of test-first discipline and the
reason the deviations are recorded rather than presented as a clean run.

## 7. SAM — Supplier Agreement Management

**Not applicable.** The project acquires no products or services from suppliers. All code is
written by the four team members using the Python standard library and the module's taught
tools; `pytest` and `coverage` are development tools rather than supplied components, and
there is no runtime dependency on any third-party package. Recording a process area as not
applicable, with the reason, is itself a Level 2 practice — the alternative, inventing
supplier evidence, would be worse than omitting it.

---

## Audit summary

| Process area | Practices evidenced | Status |
|---|---|---|
| REQM | 5 / 5 | complete |
| PP | 11 / 11 | complete |
| PMC | 9 / 9 | complete — four corrective actions taken and closed, listed at SP 2.2 and SP 2.3 |
| CM | 7 / 7 | complete |
| MA | 8 / 8 | complete |
| PPQA | 4 / 4 | complete |
| SAM | n/a | not applicable, reason recorded |
