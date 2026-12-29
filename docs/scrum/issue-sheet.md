# Issue Sheet - for creating the 36 issues by hand

One block per user story. Copy the **Title** line and the **Body** block
straight into GitHub. Create them from the project board so each new issue
lands on the board already.

## Story points are deliberately NOT in this sheet

Create the issues with the **Story Points field left empty**, then run
planning poker, then fill the agreed value in on each card.

A number written in the issue before the session is an anchor: anyone who
reads it is no longer estimating, only agreeing, and the estimate stops being
evidence of anything. The seed estimates live in the implementation plan,
`docs/design/plans/2026-11-04-code-review-tool.md`, which is where they
belong - as a sanity check *after* the session, not an input to it.

Set on the card: **Sprint**, **Story Points** (after poker), **Start date**,
**End date**. Those four fields live on the project, not the issue.

## Labels to create once, before you start

Eight labels. Repo -> Issues -> Labels -> New label.

| Name | Colour | Description |
|---|---|---|
| `user-story` | `0E8A16` | Graded user story from the product backlog |
| `sprint-1` | `C5DEF5` | Sprint 1, 9-22 Nov 2026 |
| `sprint-2` | `7DAEE8` | Sprint 2, 23 Nov-6 Dec 2026 |
| `sprint-3` | `2E6FB7` | Sprint 3, 7-20 Dec 2026 |
| `m1` | `D4C5F9` | Gunjan - scanning and line metrics |
| `m2` | `F9D0C4` | Kasam - complexity metrics |
| `m3` | `C2E0C6` | Saaket - rule engine and severity |
| `m4` | `FEF2C0` | Harshita - scoring, history, persistence |

The `m1`-`m4` labels duplicate the assignee and `sprint-N` duplicates the
board's Sprint field, so four labels would do. They earn their place only
because the Issues list cannot filter on project fields - only the board can.

## Progress tracker

| ID | Owner | Assignee | Sprint | Function | Created? |
|---|---|---|---|---|---|
| US01 | Gunjan | `gsk17` | 1 | `classify_line` | [ ] |
| US02 | Gunjan | `gsk17` | 1 | `count_leading_spaces` | [ ] |
| US03 | Gunjan | `gsk17` | 2 | `depth_from_indent` | [ ] |
| US04 | Gunjan | `gsk17` | 2 | `comment_ratio_percent` | [ ] |
| US05 | Gunjan | `gsk17` | 3 | `comment_ratio_band` | [ ] |
| US06 | Gunjan | `gsk17` | 3 | `line_length_grade` | [ ] |
| US07 | Gunjan | `gsk17` | 1 | `is_function_header` | [ ] |
| US08 | Gunjan | `gsk17` | 2 | `count_parameters` | [ ] |
| US09 | Gunjan | `gsk17` | 3 | `scan_file` | [ ] |
| US10 | Kasam | `kasam-leicester` | 1 | `decision_points` | [ ] |
| US11 | Kasam | `kasam-leicester` | 1 | `cyclomatic_complexity` | [ ] |
| US12 | Kasam | `kasam-leicester` | 1 | `max_nesting_depth` | [ ] |
| US13 | Kasam | `kasam-leicester` | 2 | `nesting_penalty` | [ ] |
| US14 | Kasam | `kasam-leicester` | 2 | `parameter_count_rating` | [ ] |
| US15 | Kasam | `kasam-leicester` | 3 | `function_length_rating` | [ ] |
| US16 | Kasam | `kasam-leicester` | 3 | `maintainability_index` | [ ] |
| US17 | Kasam | `kasam-leicester` | 2 | `duplicate_block_score` | [ ] |
| US18 | Kasam | `kasam-leicester` | 3 | `complexity_rating` | [ ] |
| US19 | Saaket | `saaket-ssl` | 1 | `rule_complexity` | [ ] |
| US20 | Saaket | `saaket-ssl` | 1 | `rule_nesting` | [ ] |
| US21 | Saaket | `saaket-ssl` | 2 | `rule_length` | [ ] |
| US22 | Saaket | `saaket-ssl` | 2 | `rule_params` | [ ] |
| US23 | Saaket | `saaket-ssl` | 2 | `rule_comment_ratio` | [ ] |
| US24 | Saaket | `saaket-ssl` | 3 | `rule_line_length` | [ ] |
| US25 | Saaket | `saaket-ssl` | 3 | `rule_duplication` | [ ] |
| US26 | Saaket | `saaket-ssl` | 1 | `classify_severity` | [ ] |
| US27 | Saaket | `saaket-ssl` | 3 | `combine_severities` | [ ] |
| US28 | Harshita | `guduru0112` | 1 | `weighted_penalty` | [ ] |
| US29 | Harshita | `guduru0112` | 1 | `score_from_issues` | [ ] |
| US30 | Harshita | `guduru0112` | 1 | `grade_band` | [ ] |
| US31 | Harshita | `guduru0112` | 2 | `compare_scores` | [ ] |
| US32 | Harshita | `guduru0112` | 3 | `trend_direction` | [ ] |
| US33 | Harshita | `guduru0112` | 2 | `serialise_report` | [ ] |
| US34 | Harshita | `guduru0112` | 2 | `parse_record_line` | [ ] |
| US35 | Harshita | `guduru0112` | 3 | `history_statistics` | [ ] |
| US36 | Harshita | `guduru0112` | 3 | `save_review and load_history` | [ ] |

---

## US01

**Title**

```
US01 As a reviewer I want each source line classified as blank, comment or code so that the tool can count the three kinds separately
```

**Body**

```markdown
**Function:** `classify_line`
**Module:** `core/scanner.py`
**Sprint:** 1
**Story points:** set in planning poker
**Branch:** `feature/gsk17-us01-classify-line`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `gsk17`  ·  **Labels** `user-story`, `sprint-1`, `m1`

---

## US02

**Title**

```
US02 As a reviewer I want a line's indentation measured in spaces so that nesting depth can be derived from it
```

**Body**

```markdown
**Function:** `count_leading_spaces`
**Module:** `core/scanner.py`
**Sprint:** 1
**Story points:** set in planning poker
**Branch:** `feature/gsk17-us02-count-leading-spaces`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `gsk17`  ·  **Labels** `user-story`, `sprint-1`, `m1`

---

## US03

**Title**

```
US03 As a reviewer I want an indentation width converted to a nesting depth so that deeply nested code can be flagged
```

**Body**

```markdown
**Function:** `depth_from_indent`
**Module:** `core/line_metrics.py`
**Sprint:** 2
**Story points:** set in planning poker
**Branch:** `feature/gsk17-us03-depth-from-indent`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `gsk17`  ·  **Labels** `user-story`, `sprint-2`, `m1`

---

## US04

**Title**

```
US04 As a reviewer I want comment density as a percentage so that poorly documented files can be flagged
```

**Body**

```markdown
**Function:** `comment_ratio_percent`
**Module:** `core/line_metrics.py`
**Sprint:** 2
**Story points:** set in planning poker
**Branch:** `feature/gsk17-us04-comment-ratio-percent`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `gsk17`  ·  **Labels** `user-story`, `sprint-2`, `m1`

---

## US05

**Title**

```
US05 As a reviewer I want comment density banded so that the report can describe it in words
```

**Body**

```markdown
**Function:** `comment_ratio_band`
**Module:** `core/line_metrics.py`
**Sprint:** 3
**Story points:** set in planning poker
**Branch:** `feature/gsk17-us05-comment-ratio-band`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `gsk17`  ·  **Labels** `user-story`, `sprint-3`, `m1`

---

## US06

**Title**

```
US06 As a reviewer I want each line's length graded against a limit so that over-long lines can be reported by seriousness
```

**Body**

```markdown
**Function:** `line_length_grade`
**Module:** `core/line_metrics.py`
**Sprint:** 3
**Story points:** set in planning poker
**Branch:** `feature/gsk17-us06-line-length-grade`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `gsk17`  ·  **Labels** `user-story`, `sprint-3`, `m1`

---

## US07

**Title**

```
US07 As a reviewer I want function definition lines recognised so that the tool knows where each function starts
```

**Body**

```markdown
**Function:** `is_function_header`
**Module:** `core/scanner.py`
**Sprint:** 1
**Story points:** set in planning poker
**Branch:** `feature/gsk17-us07-is-function-header`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `gsk17`  ·  **Labels** `user-story`, `sprint-1`, `m1`

---

## US08

**Title**

```
US08 As a reviewer I want the parameters in a definition counted so that functions with too many parameters can be flagged
```

**Body**

```markdown
**Function:** `count_parameters`
**Module:** `core/scanner.py`
**Sprint:** 2
**Story points:** set in planning poker
**Branch:** `feature/gsk17-us08-count-parameters`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `gsk17`  ·  **Labels** `user-story`, `sprint-2`, `m1`

---

## US09

**Title**

```
US09 As a reviewer I want a source file reduced to a record per function so that every later stage works on numbers instead of text
```

**Body**

```markdown
**Function:** `scan_file`
**Module:** `core/scanner.py`
**Sprint:** 3
**Story points:** set in planning poker
**Branch:** `feature/gsk17-us09-scan-file`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `gsk17`  ·  **Labels** `user-story`, `sprint-3`, `m1`

---

## US10

**Title**

```
US10 As a reviewer I want the decision keywords in a function totalled so that cyclomatic complexity can be computed from them
```

**Body**

```markdown
**Function:** `decision_points`
**Module:** `core/complexity.py`
**Sprint:** 1
**Story points:** set in planning poker
**Branch:** `feature/kasam-leicester-us10-decision-points`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `kasam-leicester`  ·  **Labels** `user-story`, `sprint-1`, `m2`

---

## US11

**Title**

```
US11 As a reviewer I want each function's cyclomatic complexity computed so that over-complex functions can be flagged
```

**Body**

```markdown
**Function:** `cyclomatic_complexity`
**Module:** `core/complexity.py`
**Sprint:** 1
**Story points:** set in planning poker
**Branch:** `feature/kasam-leicester-us11-cyclomatic-complexity`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `kasam-leicester`  ·  **Labels** `user-story`, `sprint-1`, `m2`

---

## US12

**Title**

```
US12 As a reviewer I want the deepest nesting level in a function found so that deeply nested code can be flagged
```

**Body**

```markdown
**Function:** `max_nesting_depth`
**Module:** `core/complexity.py`
**Sprint:** 1
**Story points:** set in planning poker
**Branch:** `feature/kasam-leicester-us12-max-nesting-depth`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `kasam-leicester`  ·  **Labels** `user-story`, `sprint-1`, `m2`

---

## US13

**Title**

```
US13 As a reviewer I want penalty points charged for excess nesting so that the score reflects how far past the limit the code is
```

**Body**

```markdown
**Function:** `nesting_penalty`
**Module:** `core/complexity.py`
**Sprint:** 2
**Story points:** set in planning poker
**Branch:** `feature/kasam-leicester-us13-nesting-penalty`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `kasam-leicester`  ·  **Labels** `user-story`, `sprint-2`, `m2`

---

## US14

**Title**

```
US14 As a reviewer I want a parameter count rated so that the report can describe it in words
```

**Body**

```markdown
**Function:** `parameter_count_rating`
**Module:** `core/complexity.py`
**Sprint:** 2
**Story points:** set in planning poker
**Branch:** `feature/kasam-leicester-us14-parameter-count-rating`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `kasam-leicester`  ·  **Labels** `user-story`, `sprint-2`, `m2`

---

## US15

**Title**

```
US15 As a reviewer I want a function's length rated so that over-long functions can be described in words
```

**Body**

```markdown
**Function:** `function_length_rating`
**Module:** `core/complexity.py`
**Sprint:** 3
**Story points:** set in planning poker
**Branch:** `feature/kasam-leicester-us15-function-length-rating`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `kasam-leicester`  ·  **Labels** `user-story`, `sprint-3`, `m2`

---

## US16

**Title**

```
US16 As a reviewer I want a maintainability index per function so that complexity and documentation are weighed together
```

**Body**

```markdown
**Function:** `maintainability_index`
**Module:** `core/complexity.py`
**Sprint:** 3
**Story points:** set in planning poker
**Branch:** `feature/kasam-leicester-us16-maintainability-index`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `kasam-leicester`  ·  **Labels** `user-story`, `sprint-3`, `m2`

---

## US17

**Title**

```
US17 As a reviewer I want duplication expressed as a percentage so that copied code can be flagged
```

**Body**

```markdown
**Function:** `duplicate_block_score`
**Module:** `core/complexity.py`
**Sprint:** 2
**Story points:** set in planning poker
**Branch:** `feature/kasam-leicester-us17-duplicate-block-score`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `kasam-leicester`  ·  **Labels** `user-story`, `sprint-2`, `m2`

---

## US18

**Title**

```
US18 As a reviewer I want complexity, nesting and parameters combined into one rating so that the report has a single per-function verdict
```

**Body**

```markdown
**Function:** `complexity_rating`
**Module:** `core/complexity.py`
**Sprint:** 3
**Story points:** set in planning poker
**Branch:** `feature/kasam-leicester-us18-complexity-rating`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `kasam-leicester`  ·  **Labels** `user-story`, `sprint-3`, `m2`

---

## US19

**Title**

```
US19 As a reviewer I want functions over the complexity limit reported so that I know which functions to simplify
```

**Body**

```markdown
**Function:** `rule_complexity`
**Module:** `core/rules.py`
**Sprint:** 1
**Story points:** set in planning poker
**Branch:** `feature/saaket-ssl-us19-rule-complexity`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `saaket-ssl`  ·  **Labels** `user-story`, `sprint-1`, `m3`

---

## US20

**Title**

```
US20 As a reviewer I want functions nested too deeply reported so that I know which functions to flatten
```

**Body**

```markdown
**Function:** `rule_nesting`
**Module:** `core/rules.py`
**Sprint:** 1
**Story points:** set in planning poker
**Branch:** `feature/saaket-ssl-us20-rule-nesting`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `saaket-ssl`  ·  **Labels** `user-story`, `sprint-1`, `m3`

---

## US21

**Title**

```
US21 As a reviewer I want over-long functions reported so that I know which functions to split
```

**Body**

```markdown
**Function:** `rule_length`
**Module:** `core/rules.py`
**Sprint:** 2
**Story points:** set in planning poker
**Branch:** `feature/saaket-ssl-us21-rule-length`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `saaket-ssl`  ·  **Labels** `user-story`, `sprint-2`, `m3`

---

## US22

**Title**

```
US22 As a reviewer I want functions with too many parameters reported so that I know which signatures to simplify
```

**Body**

```markdown
**Function:** `rule_params`
**Module:** `core/rules.py`
**Sprint:** 2
**Story points:** set in planning poker
**Branch:** `feature/saaket-ssl-us22-rule-params`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `saaket-ssl`  ·  **Labels** `user-story`, `sprint-2`, `m3`

---

## US23

**Title**

```
US23 As a reviewer I want insufficiently commented files reported so that I know which files need documenting
```

**Body**

```markdown
**Function:** `rule_comment_ratio`
**Module:** `core/rules.py`
**Sprint:** 2
**Story points:** set in planning poker
**Branch:** `feature/saaket-ssl-us23-rule-comment-ratio`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `saaket-ssl`  ·  **Labels** `user-story`, `sprint-2`, `m3`

---

## US24

**Title**

```
US24 As a reviewer I want over-long lines reported so that I know which lines to wrap
```

**Body**

```markdown
**Function:** `rule_line_length`
**Module:** `core/rules.py`
**Sprint:** 3
**Story points:** set in planning poker
**Branch:** `feature/saaket-ssl-us24-rule-line-length`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `saaket-ssl`  ·  **Labels** `user-story`, `sprint-3`, `m3`

---

## US25

**Title**

```
US25 As a reviewer I want duplicated blocks reported so that I know which code to factor out
```

**Body**

```markdown
**Function:** `rule_duplication`
**Module:** `core/rules.py`
**Sprint:** 3
**Story points:** set in planning poker
**Branch:** `feature/saaket-ssl-us25-rule-duplication`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `saaket-ssl`  ·  **Labels** `user-story`, `sprint-3`, `m3`

---

## US26

**Title**

```
US26 As a reviewer I want a measurement banded against its limit so that every rule grades its findings on one consistent scale
```

**Body**

```markdown
**Function:** `classify_severity`
**Module:** `core/severity.py`
**Sprint:** 1
**Story points:** set in planning poker
**Branch:** `feature/saaket-ssl-us26-classify-severity`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `saaket-ssl`  ·  **Labels** `user-story`, `sprint-1`, `m3`

---

## US27

**Title**

```
US27 As a reviewer I want a list of severities reduced to the worst one so that a function can be summarised by its most serious finding
```

**Body**

```markdown
**Function:** `combine_severities`
**Module:** `core/severity.py`
**Sprint:** 3
**Story points:** set in planning poker
**Branch:** `feature/saaket-ssl-us27-combine-severities`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `saaket-ssl`  ·  **Labels** `user-story`, `sprint-3`, `m3`

---

## US28

**Title**

```
US28 As a reviewer I want each severity to carry a penalty weight so that serious findings cost more than trivial ones
```

**Body**

```markdown
**Function:** `weighted_penalty`
**Module:** `core/scoring.py`
**Sprint:** 1
**Story points:** set in planning poker
**Branch:** `feature/guduru0112-us28-weighted-penalty`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `guduru0112`  ·  **Labels** `user-story`, `sprint-1`, `m4`

---

## US29

**Title**

```
US29 As a reviewer I want a quality score from the issues found so that a file's state is a single number
```

**Body**

```markdown
**Function:** `score_from_issues`
**Module:** `core/scoring.py`
**Sprint:** 1
**Story points:** set in planning poker
**Branch:** `feature/guduru0112-us29-score-from-issues`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `guduru0112`  ·  **Labels** `user-story`, `sprint-1`, `m4`

---

## US30

**Title**

```
US30 As a reviewer I want a letter grade from the score so that the result is readable at a glance
```

**Body**

```markdown
**Function:** `grade_band`
**Module:** `core/scoring.py`
**Sprint:** 1
**Story points:** set in planning poker
**Branch:** `feature/guduru0112-us30-grade-band`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `guduru0112`  ·  **Labels** `user-story`, `sprint-1`, `m4`

---

## US31

**Title**

```
US31 As a reviewer I want two reviews compared so that I can see whether a file improved or regressed
```

**Body**

```markdown
**Function:** `compare_scores`
**Module:** `core/history.py`
**Sprint:** 2
**Story points:** set in planning poker
**Branch:** `feature/guduru0112-us31-compare-scores`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `guduru0112`  ·  **Labels** `user-story`, `sprint-2`, `m4`

---

## US32

**Title**

```
US32 As a reviewer I want the trend across my review history described so that I can see the direction of travel
```

**Body**

```markdown
**Function:** `trend_direction`
**Module:** `core/history.py`
**Sprint:** 3
**Story points:** set in planning poker
**Branch:** `feature/guduru0112-us32-trend-direction`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `guduru0112`  ·  **Labels** `user-story`, `sprint-3`, `m4`

---

## US33

**Title**

```
US33 As a reviewer I want a report turned into text lines so that it can be stored without a database
```

**Body**

```markdown
**Function:** `serialise_report`
**Module:** `core/storage.py`
**Sprint:** 2
**Story points:** set in planning poker
**Branch:** `feature/guduru0112-us33-serialise-report`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `guduru0112`  ·  **Labels** `user-story`, `sprint-2`, `m4`

---

## US34

**Title**

```
US34 As a reviewer I want stored lines parsed back and corrupt ones rejected so that one bad line does not destroy my history
```

**Body**

```markdown
**Function:** `parse_record_line`
**Module:** `core/storage.py`
**Sprint:** 2
**Story points:** set in planning poker
**Branch:** `feature/guduru0112-us34-parse-record-line`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `guduru0112`  ·  **Labels** `user-story`, `sprint-2`, `m4`

---

## US35

**Title**

```
US35 As a reviewer I want the minimum, maximum and mean of my scores so that I can summarise a file's history
```

**Body**

```markdown
**Function:** `history_statistics`
**Module:** `core/history.py`
**Sprint:** 3
**Story points:** set in planning poker
**Branch:** `feature/guduru0112-us35-history-statistics`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `guduru0112`  ·  **Labels** `user-story`, `sprint-3`, `m4`

---

## US36

**Title**

```
US36 As a reviewer I want reviews appended to a file and read back so that my review history survives restarting the tool
```

**Body**

```markdown
**Function:** `save_review and load_history`
**Module:** `core/storage.py`
**Sprint:** 3
**Story points:** set in planning poker
**Branch:** `feature/guduru0112-us36-save-and-load-history`

### Definition of Done
- [ ] Failing test written first and observed failing (committed on its own)
- [ ] Function implemented with docstring and a comment per branch
- [ ] All tests pass
- [ ] Black-box tests in `<username>/test/blackbox/<technique>/`
- [ ] White-box tests in `<username>/test/whitebox/<technique>/`
- [ ] Symbolic execution tree, path conditions and concolic table written up
- [ ] Coverage >= 85% or every uncovered line justified
- [ ] PR reviewed by another member, merged, branch NOT deleted
- [ ] Hours logged as a comment on this issue (feeds EVM actual cost)

Full criteria: `docs/scrum/definition-of-done.md`
```

**Assignee** `guduru0112`  ·  **Labels** `user-story`, `sprint-3`, `m4`

---

