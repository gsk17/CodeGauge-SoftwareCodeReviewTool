# Coverage report

Generated 2026-12-22 from a full run of the suite.

```
python -m coverage run -m pytest
python -m coverage report -m --include="core/*,cli/*,model/*"
```

**2219 test cases, all passing. Every statement in `core/`, `cli/` and `model/` is covered.**

| Module | Owner | Statements | Missed | Coverage |
|---|---|---|---|---|
| `cli/formatter.py` | M3 Saaket | 38 | 0 | 100% |
| `cli/menu.py` | M3 Saaket | 90 | 0 | 100% |
| `cli/review.py` | M1 Gunjan | 41 | 0 | 100% |
| `core/complexity.py` | M2 Kasam | 116 | 0 | 100% |
| `core/history.py` | M4 Harshita | 45 | 0 | 100% |
| `core/line_metrics.py` | M1 Gunjan | 32 | 0 | 100% |
| `core/rules.py` | M3 Saaket | 69 | 0 | 100% |
| `core/scanner.py` | M1 Gunjan | 149 | 0 | 100% |
| `core/scoring.py` | M4 Harshita | 54 | 0 | 100% |
| `core/severity.py` | M3 Saaket | 25 | 0 | 100% |
| `core/storage.py` | M4 Harshita | 83 | 0 | 100% |
| `model/function_record.py` | group | 21 | 0 | 100% |
| `model/issue.py` | group | 6 | 0 | 100% |
| `model/review_report.py` | group | 13 | 0 | 100% |
| `model/thresholds.py` | group | 24 | 0 | 100% |

```
Name                       Stmts   Miss  Cover   Missing
--------------------------------------------------------
cli\formatter.py              38      0   100%
cli\menu.py                   90      0   100%
cli\review.py                 41      0   100%
core\complexity.py           116      0   100%
core\history.py               45      0   100%
core\line_metrics.py          32      0   100%
core\rules.py                 69      0   100%
core\scanner.py              149      0   100%
core\scoring.py               54      0   100%
core\severity.py              25      0   100%
core\storage.py               83      0   100%
model\function_record.py      21      0   100%
model\issue.py                 6      0   100%
model\review_report.py        13      0   100%
model\thresholds.py           24      0   100%
--------------------------------------------------------
TOTAL                        806      0   100%

3 empty files skipped.
```

## What this figure does and does not say

It says every statement ran at least once. It does **not** say every statement is
correct: the three faulty lines behind defects 15 to 17 in the README were covered
from the sprint they were written in, and were found by pointing the finished tool
at a real file rather than by adding tests.

Branch coverage, MC/DC and the symbolic and concolic analyses are the measures that
carry the rest of the argument, and they are per function in
`docs/symbolic/<member>-symbolic-execution.md`.

## Per sprint

| Sprint | Tests at close | Statements | Coverage |
|---|---|---|---|
| 1 | 725 | — | 100% |
| 2 | 1305 | 401 | 100% |
| 3 | 1890 | 657 | 100% |
| After hardening | **2219** | **806** | **100%** |

The statement count grows because the runtime grows; the percentage held at 100%
from Sprint 1 onward, enforced per pull request by the Definition of Done.
