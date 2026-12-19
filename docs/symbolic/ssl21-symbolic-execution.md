# Symbolic Execution and Concolic Testing — ssl21 (Saaket)

Member M3, rule engine and severity. One section per function, US19 to US27.
Method follows [WORKED-EXAMPLE.md](WORKED-EXAMPLE.md), which uses this same function as
its illustration; the analysis below is the project record for US26.

---

## US26 — `core.severity.classify_severity(actual, limit)`

### 1. The function, with branches labelled

```python
def classify_severity(actual, limit):
    if actual < 0:                       # b1
        raise ValueError(...)
    if limit < 1:                        # b2
        raise ValueError(...)
    if actual <= limit:                  # b3
        return INFO
    if actual <= limit + limit // 2:     # b4
        return MINOR
    if actual < 2 * limit:               # b5
        return MAJOR
    return CRITICAL                      # b6 (implicit else)
```

### 2. Symbolic inputs

`A` and `L`, symbolic integers. Initial state `{actual -> A, limit -> L}`, path condition
`true`. Every branch compares linear expressions in `A` and `L`, so each path condition is
a conjunction of linear integer constraints and can be solved by hand.

### 3. Symbolic execution tree

```
                    PC: true
                    [b1] A < 0 ?
                   /            \
             true /              \ false
                 /                \
        P1: ValueError        PC: A >= 0
        PC: A < 0             [b2] L < 1 ?
                             /            \
                       true /              \ false
                           /                \
                  P2: ValueError      PC: A>=0 and L>=1
                  PC: A>=0 and L<1    [b3] A <= L ?
                                     /            \
                               true /              \ false
                                   /                \
                            P3: INFO          [b4] A <= L + L//2 ?
                            PC: A<=L         /                  \
                                       true /                    \ false
                                           /                      \
                                   P4: MINOR              [b5] A < 2L ?
                                                         /            \
                                                   true /              \ false
                                                       /                \
                                               P5: MAJOR           P6: CRITICAL
```

Six leaves, six paths.

### 4. Path conditions and solved witnesses

| Path | Path condition | Witness | Returns |
|---|---|---|---|
| P1 | `A < 0` | `(-1, 10)` | `ValueError` |
| P2 | `A >= 0 and L < 1` | `(5, 0)` | `ValueError` |
| P3 | `A >= 0 and L >= 1 and A <= L` | `(10, 10)` | `INFO` |
| P4 | `… and A > L and A <= L + floor(L/2)` | `(11, 10)` | `MINOR` |
| P5 | `… and A > L + floor(L/2) and A < 2L` | `(16, 10)` | `MAJOR` |
| P6 | `… and A > L + floor(L/2) and A >= 2L` | `(20, 10)` | `CRITICAL` |

**Working for P5.** The conjunction is `A >= 0`, `L >= 1`, `A > L`, `A > L + floor(L/2)`,
`A < 2L`. Fixing `L = 10` gives `floor(L/2) = 5`, so the constraints on `A` collapse to
`A > 15` and `A < 20`, and `A > L = 10` is then implied. The feasible set is
`A in {16, 17, 18, 19}`; `A = 16` is taken as the boundary-adjacent witness.

**An infeasible case, found by the analysis.** P5 is **not satisfiable for every `L`**.
With `L = 1` the constraints become `A > 1` and `A < 2`, which has no integer solution — so
at a limit of 1 the MAJOR band cannot be reached at all. The same collapse removes MINOR:
`A <= 1 + 0 = 1` is already consumed by P3. A user who sets a limit of 1 therefore sees
only INFO and CRITICAL.

This is a property of the integer banding rather than a defect, and it is recorded in the
README's known limitations. It is also the clearest demonstration in this project of
symbolic execution finding something that testing by example would not: no amount of
sampling at `L = 10` would have revealed it.

**On `L // 2`.** Integer division makes the `b4` constraint piecewise rather than strictly
linear: `floor(L/2) = k` means `L = 2k` or `L = 2k+1`. Each path condition involving `b4`
is therefore solved by first fixing the parity of `L`; with `L` fixed to a concrete even
value, every remaining constraint is linear in `A`.

### 5. Concolic execution

Seeded with `(5, 10)`:

| It. | Input | Path | Collected PC | Branch negated | Next input |
|---|---|---|---|---|---|
| 1 | `(5, 10)` | P3 → INFO | `A>=0, L>=1, A<=L` | `A <= L` → `A > L` | `(11, 10)` |
| 2 | `(11, 10)` | P4 → MINOR | `… A <= L+L//2` | → `A > L+L//2` | `(16, 10)` |
| 3 | `(16, 10)` | P5 → MAJOR | `… A < 2L` | → `A >= 2L` | `(20, 10)` |
| 4 | `(20, 10)` | P6 → CRITICAL | `… A >= 2L` | backtrack b2: `L >= 1` → `L < 1` | `(5, 0)` |
| 5 | `(5, 0)` | P2 | `A>=0, L<1` | backtrack b1: `A >= 0` → `A < 0` | `(-1, 10)` |
| 6 | `(-1, 10)` | P1 | `A < 0` | none left | — |

Six iterations, six paths, **100% path coverage**. The tree is finite because the function
contains no loops.

### 6. Resulting test cases

`ssl21/test/whitebox/symbolic_execution/test_classify_severity.py` and
`.../concolic_testing/test_classify_severity.py`.

### 7. Coverage

| Measure | Value |
|---|---|
| Paths in the tree | 6 |
| Paths tested | 6 |
| Infeasible path combinations found | 1 — P4 and P5 both unreachable when `L = 1` |
| Statement coverage of `classify_severity` | 100% |

---

## US11 — `core.complexity.cyclomatic_complexity(decision_point_count, bool_operators)`

### 1. The function, with branches labelled

```python
def cyclomatic_complexity(decision_point_count, bool_operators):
    if decision_point_count < 0:          # b1
        raise ValueError(...)
    if bool_operators < 0:                # b2
        raise ValueError(...)
    return decision_point_count + bool_operators + 1
```

### 2. Symbolic inputs

`D` and `B`, symbolic integers. The function has no loops and no nested
conditionals, so the tree is a chain of depth two with three leaves.

### 3. Symbolic execution tree

```
                PC: true
                [b1] D < 0 ?
               /                     true /              \ false
             /                    P1: ValueError        PC: D >= 0
    PC: D < 0             [b2] B < 0 ?
                         /                               true /              \ false
                       /                              P2: ValueError      P3: return D + B + 1
              PC: D>=0 and B<0    PC: D >= 0 and B >= 0
```

### 4. Path conditions and solved witnesses

| Path | Path condition | Witness | Result |
|---|---|---|---|
| P1 | `D < 0` | `(-1, 0)` | `ValueError` |
| P2 | `D >= 0 and B < 0` | `(5, -1)` | `ValueError` |
| P3 | `D >= 0 and B >= 0` | `(7, 3)` | `11` |
| P3' | same, both at the boundary | `(0, 0)` | `1` |

**Working for P2.** The conjunction is `D >= 0`, `B < 0`. The two constraints
are independent, so any non-negative `D` with any negative `B` satisfies it.
`D = 5` is chosen rather than `0` so that the witness also demonstrates the
first guard was evaluated and passed, rather than skipped.

**Working for P3'.** Both constraints are satisfied at their boundary, so the
returned symbolic expression `D + B + 1` evaluates to `0 + 0 + 1 = 1`. The
constant term is the whole point of the measure: a function with no decisions
still has exactly one path through it, so its complexity is 1 and never 0.
Symbolic execution makes that visible as an arithmetic fact about the returned
expression rather than as a remembered special case.

**No infeasible paths.** Each guard constrains a different symbol, so no
conjunction contradicts itself.

### 5. Concolic execution

Seeded with `(4, 2)`:

| It. | Input | Path | Collected PC | Branch negated | Next input |
|---|---|---|---|---|---|
| 1 | `(4, 2)` | P3 → 7 | `D >= 0 and B >= 0` | `B >= 0` → `B < 0` | `(4, -1)` |
| 2 | `(4, -1)` | P2 | `D >= 0 and B < 0` | backtrack to b1: `D >= 0` → `D < 0` | `(-1, 0)` |
| 3 | `(-1, 0)` | P1 | `D < 0` | none left | — |

Three iterations, three paths, **100% path coverage**.

### 6. Resulting test cases

`ssl21/test/whitebox/symbolic_execution/test_cyclomatic_complexity.py` and
`.../concolic_testing/test_cyclomatic_complexity.py`.

### 7. Coverage

| Measure | Value |
|---|---|
| Paths in the tree | 3 |
| Paths tested | 3 |
| Infeasible paths | 0 |
| Statement coverage of `cyclomatic_complexity` | 100% |

---

## US19 — `core.rules.rule_complexity(cc, limit, line)`

This is the first analysis in the project whose tree **crosses a call
boundary**, and the two findings below are only visible because of it. Neither
`rule_complexity` nor `classify_severity` shows them alone.

### 1. The function, with branches labelled

```python
def rule_complexity(cc, limit, line):
    if cc < 0:                           # b1
        raise ValueError(...)
    if limit < 1:                        # b2
        raise ValueError(...)
    if cc <= limit:                      # b3
        return None
    severity = classify_severity(cc, limit)   # inlined below
    return Issue(CODE_COMPLEXITY, severity, line, message)
```

With `classify_severity` (US26) inlined, the decisions reachable from here are:

```python
    if cc <= limit + limit // 2:         # b4  -> MINOR
    if cc < 2 * limit:                   # b5  -> MAJOR
    (implicit else)                      # b6  -> CRITICAL
```

The INFO branch of the callee, guarded by `actual <= limit`, is **not** listed
— see Finding 1.

### 2. Symbolic inputs

`C` (complexity), `L` (limit) and `N` (line), symbolic integers. `N` is carried
into the `Issue` untouched and appears in **no path condition**, so the tree
branches on `C` and `L` alone. That is itself worth recording: the line number
is data, not control, and no choice of `N` can change which path executes.

### 3. Symbolic execution tree

```
                PC: true
                [b1] C < 0 ?
               /            \
         true /              \ false
             /                \
    P1: ValueError        PC: C >= 0
                          [b2] L < 1 ?
                         /            \
                   true /              \ false
                       /                \
              P2: ValueError      PC: C>=0 and L>=1
                                  [b3] C <= L ?
                                 /            \
                           true /              \ false
                               /                \
                        P3: None          PC: ... and C > L
                        (no finding)      [b4] C <= L + L//2 ?
                                         /                  \
                                   true /                    \ false
                                       /                      \
                            P4: Issue MINOR          [b5] C < 2L ?
                                                     /            \
                                               true /              \ false
                                                   /                \
                                      P5: Issue MAJOR      P6: Issue CRITICAL
```

Six leaves, six paths.

### 4. Path conditions and solved witnesses

| Path | Path condition | Witness | Returns |
|---|---|---|---|
| P1 | `C < 0` | `(-1, 10)` | `ValueError` |
| P2 | `C >= 0 and L < 1` | `(5, 0)` | `ValueError` |
| P3 | `C >= 0 and L >= 1 and C <= L` | `(10, 10)` | `None` |
| P4 | `… and C > L and C <= L + floor(L/2)` | `(11, 10)` | `Issue`, MINOR |
| P5 | `… and C > L + floor(L/2) and C < 2L` | `(16, 10)` | `Issue`, MAJOR |
| P6 | `… and C > L + floor(L/2) and C >= 2L` | `(20, 10)` | `Issue`, CRITICAL |

**Working for P5.** The conjunction is `C >= 0`, `L >= 1`, `C > L`,
`C > L + floor(L/2)`, `C < 2L`. Fixing `L = 10` gives `floor(L/2) = 5`, so the
constraints on `C` collapse to `C > 15` and `C < 20`, and `C > L = 10` is then
implied. The feasible set is `C in {16, 17, 18, 19}`; `C = 16` is taken as the
boundary-adjacent witness.

**Working for P2.** `C = 5` is chosen rather than `0` so that the witness also
demonstrates b1 was evaluated and passed rather than skipped.

**On `floor(L/2)`.** Integer division makes b4 and b5 piecewise rather than
strictly linear: `floor(L/2) = k` means `L = 2k` or `L = 2k+1`. Each witness is
therefore solved by first fixing the parity of `L`; with `L` fixed to a
concrete even value, every remaining constraint is linear in `C`.

### 4a. Finding 1 — INFO is unreachable through this rule

`classify_severity` has four outcomes, but its INFO branch is guarded by
`C <= L`. Path P3 has already returned `None` under **exactly** that condition.
Reaching the callee at all requires `C > L`, so the conjunction needed for INFO
is:

```
C > L   and   C <= L          unsatisfiable
```

**`rule_complexity` can therefore never produce an INFO issue.** One quarter of
the severity scale is dead code as reached from this rule.

This is not a defect. It is the correct consequence of a rule that only speaks
when a limit is exceeded: "within the limit" is represented by returning `None`,
not by an issue of the lowest severity. But it is worth knowing for two
reasons. A report consumer that switches on all four bands has an arm this rule
can never trigger; and anyone extending the rule set should expect the same to
hold for every `rule_*` function built on the same shape, because the shape is
what causes it.

### 4b. Finding 2 — at a limit of 1, only CRITICAL survives

The US26 analysis above already showed that `L = 1` collapses two bands:
`C <= 1 + floor(1/2) = 1` is consumed by the INFO branch, and `C > 1 and C < 2`
has no integer solution, so MINOR and MAJOR are both unreachable. Compose that
with Finding 1 and **every issue this rule raises at a limit of 1 is
CRITICAL**, for every complexity above 1. Three of the four bands are gone.

Taken together, the number of severities this rule can emit **depends on the
configured limit**: three for `L >= 2`, one for `L = 1`. A user who sets a
complexity limit of 1 gets a tool that reports everything as critical and
nothing as minor — a configuration hazard rather than a bug, derived rather
than observed, and recorded in the README's known limitations.

This is the clearest demonstration in the project of symbolic execution finding
something testing by example would not. No amount of sampling at `L = 10` shows
it, and the two facts that combine to produce it live in different modules
owned by different members.

### 5. Concolic execution

Seeded with `(C, L) = (5, 10)` — a complexity comfortably inside the limit, so
the walk starts on the no-finding path and has to work outwards:

| It. | Input | Path | Collected PC | Branch negated | Next input |
|---|---|---|---|---|---|
| 1 | `(5, 10)` | P3 → `None` | `C>=0, L>=1, C<=L` | `C <= L` → `C > L` | `(11, 10)` |
| 2 | `(11, 10)` | P4 → MINOR | `… C <= L+L//2` | → `C > L+L//2` | `(16, 10)` |
| 3 | `(16, 10)` | P5 → MAJOR | `… C < 2L` | → `C >= 2L` | `(20, 10)` |
| 4 | `(20, 10)` | P6 → CRITICAL | `… C >= 2L` | backtrack b2: `L >= 1` → `L < 1` | `(20, 0)` |
| 5 | `(20, 0)` | P2 | `C>=0, L<1` | backtrack b1: `C >= 0` → `C < 0` | `(-1, 10)` |
| 6 | `(-1, 10)` | P1 | `C < 0` | none left | — |

Six iterations, six paths, **100% path coverage**. The tree is finite because
neither function contains a loop.

**Why the walk never produces an INFO issue.** Iteration 1 collects `C <= L`
and the solver negates it, so every subsequent input satisfies `C > L`. The
INFO branch requires `C <= L`, so the solver can never be *asked* for an input
reaching it — the constraint was negated away at the first step and nothing in
the walk restores it. Concolic execution therefore **demonstrates** the
unreachability that section 4a **proves**: the walk simply never goes there,
and the reason is visible in the collected condition rather than argued
separately.

### 6. Resulting test cases

| File | Contents |
|---|---|
| `ssl21/test/whitebox/branch_coverage/test_rule_complexity.py` | six branch outcomes, including the three in the inlined callee |
| `ssl21/test/whitebox/symbolic_execution/test_rule_complexity.py` | one test per path, plus both findings as domain sweeps |
| `ssl21/test/whitebox/concolic_testing/test_rule_complexity.py` | the six iterations in generated order |

Both findings are asserted over a wide domain rather than at a single example,
because both are universal claims: Finding 1 sweeps `L` in 1..39 against `C` in
0..119, and Finding 2 sweeps `C` in 2..59 at `L = 1`.

### 7. Coverage

| Measure | Value |
|---|---|
| Paths in the tree (inter-procedural) | 6 |
| Paths tested | 6 |
| Infeasible path combinations found | **2** — INFO unreachable; MINOR and MAJOR unreachable at `L = 1` |
| Branch outcomes | 6 reachable of 7 total; the 7th is proved unreachable |
| Statement coverage of `rule_complexity` | 100% |

---

## US22 — `core.rules.rule_params(param_count, limit, line)`

The third rule of the shape US19 established, and the first analysis in this
project to treat that shape as a **contract** rather than a coincidence. The
findings below are properties of the shape, so they hold for `rule_complexity`
and `rule_nesting` too — and the third instance is what makes them worth
proving once instead of observing three times.

Analysed **inter-procedurally, by inlining** `classify_severity` into the
fourth leaf.

### 1. The functions, with branches labelled

```python
def rule_params(param_count, limit, line):
    if param_count < 0:                     # b1
        raise ValueError(...)
    if limit < 1:                           # b2
        raise ValueError(...)
    if param_count <= limit:                # b3
        return None
    severity = classify_severity(param_count, limit)
    return Issue(CODE_PARAMS, severity, line, message)     # b4 (implicit else)
```

```python
def classify_severity(actual, limit):
    if actual < 0:                          # s1
        raise ValueError(...)
    if limit < 1:                           # s2
        raise ValueError(...)
    if actual <= limit:                     # s3
        return INFO
    if actual <= limit + limit // 2:        # s4
        return MINOR
    if actual < 2 * limit:                  # s5
        return MAJOR
    return CRITICAL                         # s6 (implicit else)
```

### 2. Symbolic inputs

Two symbolic integers, `P` for `param_count` and `L` for `limit`. **`line` is
carried into the `Issue` untouched and is never branched on**, so it appears in
no path condition and is not symbolic — see finding 5.

### 3. The caller alone

| Path | Path condition | Witness | Returns |
|---|---|---|---|
| C1 | `P < 0` | `(-1, 0)` | ValueError, `param_count` |
| C2 | `P >= 0, L < 1` | `(3, 0)` | ValueError, `limit` |
| C3 | `P >= 0, L >= 1, P <= L` | `(3, 4)` | `None` |
| C4 | `P >= 0, L >= 1, P > L` | `(6, 4)` | `Issue(…)` |

C4 is a leaf of this function, not of the program.

### 4. Inlining the callee into C4

Substituting `actual = P`, `limit = L` and conjoining C4's path condition:

| Callee leaf | Condition | Conjoined with C4 | Satisfiable? |
|---|---|---|---|
| s1 | `P < 0` | `P >= 0 and P < 0` | **NO** |
| s2 | `L < 1` | `L >= 1 and L < 1` | **NO** |
| s3 | `P <= L` | `P > L and P <= L` | **NO** |
| s4 | `L < P <= L + L//2` | — | yes, MINOR |
| s5 | `L + L//2 < P < 2L` | — | yes, MAJOR |
| s6 | `P >= 2L` | — | yes, CRITICAL |

So the inlined tree has **seven syntactic leaves and six feasible paths**:

| Path | Full path condition | Witness | Returns |
|---|---|---|---|
| P1 | `P < 0` | `(-1, 0)` | raises |
| P2 | `P >= 0, L < 1` | `(3, 0)` | raises |
| P3 | `P >= 0, L >= 1, P <= L` | `(3, 4)` | `None` |
| P4 | `P > L, P <= L + L//2` | `(5, 4)` | MINOR |
| P5 | `P > L + L//2, P < 2L` | `(7, 4)` | MAJOR |
| P6 | `P >= 2L` | `(8, 4)` | CRITICAL |

### 5. Finding 1 — the callee's own validation is dead at every rule call site

Three of the callee's five leaves cannot be reached from any rule. The caller's
b1, b2 and b3 establish precisely what the callee's first three decisions
re-check.

That is **not** an argument for deleting them. `classify_severity` is a public
function, called directly by its own tests and potentially by future code; its
validation is dead *relative to this caller*, not dead in the module. The useful
conclusion is the opposite one: **the duplicated checks are the reason the
inter-procedural analysis is this simple.** Because the callee re-asserts the
caller's guarantees, the conjunction either collapses to the caller's prefix or
becomes unsatisfiable, and the call introduces no new constraint on `P` or `L`
at all.

With three rules in the module that is **nine infeasible leaves project-wide**
that no test of any rule can reach. `coverage` nevertheless reports
`core/severity.py` at 100%, because US26's own tests reach those lines directly.
Coverage is a statement about lines the suite executed, not about behaviour
reachable through a given path, and these nine are the clearest example of the
gap in this project.

### 6. Finding 2 — no rule in this tool can emit INFO, and now it is a theorem

The inlined condition for INFO is `P > L and P <= L`: unsatisfiable, trivially
and for every `L`. The same substitution works for `rule_complexity` and
`rule_nesting`, because all three guard with `measurement <= limit -> None`
before calling. Therefore:

> **For every `rule_*` function in `core.rules`, the INFO severity is
> unreachable.** An `Issue` produced by this tool carries MINOR, MAJOR or
> CRITICAL, never INFO.

US19 observed it for one rule and US20 for a second; the third instance makes it
a property of the shape, and the shape is now documented in the `rule_params`
docstring as a contract any future rule must satisfy — which means any future
rule inherits this consequence too.

The cost is that a reader of `core/severity.py` alone would conclude four
severities can appear in a report. INFO is defined, exported and listed in
`RANK_ORDER`, which `combine_severities` reduces along. It is reachable only by
calling `classify_severity` directly, which nothing in the production path does.
A reviewer looking for the INFO findings in a report will not find any, and the
absence is structural rather than a sign of clean code.

### 7. Finding 3 — the bands collapse at small limits, and the agreed fix does not go far enough

Band membership, read off the inlined path conditions:

| Band | Membership | Size |
|---|---|---|
| MINOR | `{ L+1 .. L + L//2 }` | `L // 2` |
| MAJOR | `{ L + L//2 + 1 .. 2L-1 }` | `L - L//2 - 1` |
| CRITICAL | `{ 2L .. }` | unbounded |

| `L` | MINOR | MAJOR | CRITICAL | Reachable severities |
|---|---|---|---|---|
| 1 | `{ }` | `{ }` | `{2, …}` | **CRITICAL only** |
| 2 | `{3}` | `{ }` | `{4, …}` | **MINOR, CRITICAL** |
| 3 | `{4}` | `{5}` | `{6, …}` | all three |
| 4 | `{5, 6}` | `{7}` | `{8, …}` | all three |
| 5 | `{6, 7}` | `{8, 9}` | `{10, …}` | all three |

**At a limit of 1 every finding in the report is CRITICAL. At a limit of 2,
MAJOR is unreachable.** Both are configurations `Thresholds.validate` presently
permits.

The Sprint 1 retrospective agreed to tighten `Thresholds.validate` to **reject
limits below 2**, owned by this member and scheduled for Friday 27 November.
This analysis says that fix is one short: **the smallest limit at which all
three reachable severities are non-empty is 3**, not 2. A limit of 2 passes the
agreed validation and still produces a report whose MAJOR band is empty by
construction.

Raised for the stand-up before the fix is written, because it changes the
constant and not the design. The counter-argument to weigh there is that a limit
of 2 is a legitimate setting for a nesting depth — a project insisting on at
most two levels of indentation is strict, not misconfigured — and forbidding it
to protect a band from being empty refuses a reasonable configuration to fix a
reporting artefact. The alternative is to change the banding arithmetic rather
than the validation, which affects every rule and every existing test. **The
decision belongs to the team**; what the analysis contributes is that 2 and 3
are different answers and the difference was not visible when the retrospective
chose 2.

### 8. Finding 4 — the three rules are provably interchangeable, so the cross-rule test is not redundant

After renaming the measurement variable, the path conditions of
`rule_complexity`, `rule_nesting` and `rule_params` are **identical**, and so
are the inlined severity conditions. The three differ only in the code constant
carried into the `Issue` (`CC001`, `NEST001`, `PAR001`), the wording of the
message, and the variable name in the validation messages. Nothing else.

The duplication is deliberate — a shared helper would put two members' marks
inside one function — and the analysis shows exactly what it risks: three
independent copies of a banding decision that must stay in agreement.

**A per-rule test cannot detect a divergence**, because each rule tested alone is
self-consistent whatever bands it uses. The only test that would fail is one
asserting the three produce equal severities for equal numbers, which is why
such a test exists in all three members' black-box packages and is reproduced
over the whole small-limit range in the white-box suite.

### 9. Finding 5 — `line` is absent from every path condition

The function takes three arguments and branches on two. `line` is copied into
the `Issue` and never compared, so the tree is the same for every value of it,
including nonsensical ones: `rule_params(9, 4, -1)` returns an `Issue` reporting
a finding at line −1, and no validation rejects it.

The rule trusts its caller on line numbering, on the ground that the scanner
owns it and a rule that second-guessed it could reject a valid report. The
analysis confirms there is **no path on which a bad line number is caught**, so
if that trust is ever misplaced the error surfaces in the formatter, not here.

### 10. Concolic walk

Seeded with `(7, 5, 12)` — seven parameters against the default limit of five,
taken from the worst signature in the Sprint 0 prototype before it was
discarded. The seed deliberately lands on an **inlined** leaf, so the walk
begins inside the callee and climbs outward.

| It. | Input | Path | Collected PC | Negated | Next |
|---|---|---|---|---|---|
| 1 | `(7, 5)` | MINOR | `P>=0, L>=1, P>L, P<=L+L//2` | callee s4 | `(8, 5)` |
| 2 | `(8, 5)` | MAJOR | `P>=0, L>=1, P>L, P<2L` | callee s5 | `(10, 5)` |
| 3 | `(10, 5)` | CRITICAL | `P>=0, L>=1, P>=2L` | caller b3 | `(3, 5)` |
| 4 | `(3, 5)` | None | `P>=0, L>=1, P<=L` | caller b2 | `(3, 0)` |
| 5 | `(3, 0)` | raises | `P>=0, L<1` | caller b1 | `(-1, 0)` |
| 6 | `(-1, 0)` | raises | `P<0` | — | — |

**Six iterations, six feasible paths, one backtrack** — at iteration 3, where
the two deepest branches belong to the callee and are exhausted, so the walk
unwinds to the caller's own b3.

**The walk crosses a call boundary without noticing, which is the point.**
Iterations 1 and 2 negate branches in `core/severity.py`; iterations 3 to 5
negate branches in `core/rules.py`. Nothing in the procedure distinguishes them,
because the path condition is a conjunction of atoms over `P` and `L` and which
file an atom came from is not recorded in it.

That is what makes inlining the right treatment rather than a convenient
simplification: `classify_severity(P, L)` passes the caller's symbols straight
through with no transformation, so the substitution is the identity. **A callee
that computed a new value from its arguments** — a hash, a lookup, anything
non-linear — **would break that**, and the walk would have to treat the call as
an opaque operation and stop exploring at it.

**Three negations the solver was never offered.** The walk reached six of the
seven syntactic leaves. The missing one is INFO, and no input was ever proposed
for it because `P > L and P <= L` is unsatisfiable. A real solver returns UNSAT,
the leaf is marked infeasible and the walk moves on. **A hand-run walk gets no
such signal**: an unsatisfiable negation and an exhausted frontier look the same
from the outside, which is how an infeasible path gets quietly recorded as "not
yet reached" and then as "uncovered". The same applies to the callee's two
validation leaves. Three leaves, three UNSAT results, and only the algebra
distinguishes them from a gap in the testing — which is the honest argument for
doing the symbolic work *alongside* the concolic walk rather than instead of it.

**What the walk cannot reach.** All six feasible paths, and only at `L = 5`.
Every finding about small limits — that MAJOR is empty at `L = 2`, that CRITICAL
is the only band at `L = 1`, that 3 and not 2 is the smallest safe limit — is
invisible, for the same reason as in US14. **So the walk cannot find the defect
the retrospective is about to half-fix.** It was found by solving the band
expressions.

### 11. Coverage

| Measure | Value |
|---|---|
| Leaves in the inlined tree | 7 |
| Feasible paths | 6 |
| Paths tested | 6 |
| Infeasible paths found | **3** — the callee's s1, s2 and s3 under C4 |
| Infeasible leaves across all three rules | **9** |
| Concolic backtracking steps required | **1** |
| Branch outcomes in `rule_params` | 6 of 6 |
| Statement coverage of `rule_params` | 100% |
| Severities a rule can emit | **3 of 4** — INFO proved unreachable |
| Defects raised | **1** — the agreed `validate` fix should reject limits below **3** |

---

## US21 — `core.rules.rule_length(loc, limit, line)`

Written 1 December 2026, Sprint 2 day 6. Owner: Saaket (ssl21), 5 points.

The fourth rule of the shape US19 established, and the first function in this
project where **how many paths are feasible depends on the value of an input.**

### 1. The function, with branches labelled

```python
def rule_length(loc, limit, line):
    if loc < 0:                                # b1
        raise ValueError(...)
    if limit < 1:                              # b2
        raise ValueError(...)
    if loc <= limit:                           # b3
        return None
    severity = classify_severity(loc, limit)   # inlined below
    message = "%d lines exceeds limit %d" % (loc, limit)
    return Issue(CODE_LENGTH, severity, line, message)
```

`classify_severity`, inlined per the project's convention since US19:

```python
    if actual < 0:                             # c1
        raise ValueError(...)
    if limit < 1:                              # c2
        raise ValueError(...)
    if actual <= limit:                        # c3
        return INFO
    if actual <= limit + limit // 2:           # c4
        return MINOR
    if actual < 2 * limit:                     # c5
        return MAJOR
    return CRITICAL
```

### 2. Symbolic inputs

Two symbolic integers that matter: **V** for `loc`, **L** for `limit`. The
third argument, `line`, is symbolic and appears in no path condition — see
finding 6.

### 3. The execution tree

| Path | Path condition | Witness | Returns |
|---|---|---|---|
| P1 | `V < 0` | `(-1, 50)` | ValueError, names `loc` |
| P2 | `V >= 0, L < 1` | `(60, 0)` | ValueError, names `limit` |
| P3 | `V >= 0, L >= 1, V <= L` | `(50, 50)` | `None` |
| P4 | `V > L, V <= L + L//2` | `(51, 50)` | Issue, MINOR |
| P5 | `V > L + L//2, V < 2L` | `(90, 50)` | Issue, MAJOR |
| P6 | `V >= 2L` | `(100, 50)` | Issue, CRITICAL |
| — | `V > L` **and** `V < 0` | none | **INFEASIBLE** (c1) |
| — | `V > L` **and** `L < 1` | none | **INFEASIBLE** (c2) |
| — | `V > L` **and** `V <= L` | none | **INFEASIBLE** (c3) |

Nine leaves, **six feasible.** P4–P6 carry `V >= 0, L >= 1` implicitly, since
`V > L >= 1` implies both.

### 4. Finding 1 — inlining introduces three leaves no input can reach

All three of `classify_severity`'s non-banding leaves are dead through this
caller: the rule has already validated both arguments, and it calls the callee
only on the branch where `V > L`.

**The unreachable fraction is not a defect and not coverage debt** — it is the
cost of a callee safe to call from anywhere, paid by a caller that has already
established its preconditions. `classify_severity` is reached from four rules
and from `reachable_severities`, and only one of those five callers could omit
the validations.

The same result was proved for the rule shape at US22. This is its fourth
instance and the first where it was **predicted before the analysis rather than
discovered by it** — which is the point of writing the shape down as a contract
at US22 rather than treating the repetition as coincidence.

### 5. Finding 2 — INFO is unreachable through the entire rule engine

The argument generalises. Every `rule_*` function returns `None` rather than
calling the callee when the measurement is within its limit, so **no Issue the
tool can construct via a rule ever carries INFO.**

One of the four severity constants is structurally absent from every report.
The severity scale has four values and the rule engine can emit three. INFO
exists for `classify_severity`'s own contract — a measurement within its limit
is informational — and nothing in the pipeline consumes it.

Verified by exhausting all four rules over every limit from 1 to 19 in
`ssl21/test/whitebox/symbolic_execution/`, alongside a direct call showing the
callee *can* return INFO when not reached through a rule.

### 6. Finding 3 — how many paths are feasible depends on the value of L

This is the finding that distinguishes this function from every other one
analysed in this project. **P4's and P5's feasibility is not a property of the
code alone.**

P4 requires an integer V with `L < V <= L + L//2`, which needs `L // 2 >= 1`,
so **P4 is infeasible when `L = 1`.**

P5 requires an integer V with `L + L//2 < V < 2L`, which needs
`L − L//2 >= 2`. For even L that is `L >= 4`; for odd L it is
`(L + 1)/2 >= 2`, so `L >= 3`. Combining: **P5 is infeasible for `L` in
`{1, 2}`.**

| L | Feasible severities | Feasible paths |
|---|---|---|
| 1 | CRITICAL only | 4 |
| 2 | MINOR, CRITICAL | 5 |
| 3+ | MINOR, MAJOR, CRITICAL | 6 |

A structurally identical program has four, five or six feasible paths depending
on one input. **Path coverage is usually reported as a property of a function;
here it is a property of a function *and a configuration*.**

This is the same fact the defect fix merged on 30 November reports at runtime.
`reachable_severities(L)` returns exactly the second column, and
`MIN_SOUND_LIMIT = 3` is the smallest L for which the table is full.
`Thresholds.validate` now refuses `L = 1`, so the first row is unreachable
through configuration and reachable by a direct call — which is why
`reachable_severities(1)` remains computable and remains tested.

### 7. Finding 4 — the MINOR bound does not scale, and no integer exploits the gap

`L + L // 2` applies the floor to the limit before the comparison, so the bound
is not a fixed multiple of L:

| L | MINOR ends at | Doubled from the row above |
|---|---|---|
| 3 | 4 | — |
| 6 | 9 | 8 |

The band at `L = 6` is one wider than the band at `L = 3` doubled. Scaling
invariance survives anyway: for odd L the bound is already `(3L − 1)/2`, the
largest integer below `3L/2`, so the slack the truncation opens is strictly
less than one and **no integer measurement can occupy it.**

Contrast US03 finding 5, where `(W × f) // (L × f) == W // L` holds *exactly*,
because the floor is applied after the division and the factor cancels. The two
functions differ only in where the floor sits relative to the multiplication,
and that placement decides whether the invariance is exact or merely lucky.

Checked exhaustively rather than assumed, because lucky invariance is the kind
that breaks when a bound is edited.

### 8. Finding 5 — the message is a function of V and L alone

The Issue's message is built by one format string from the two measurements. It
contains no field supplied by a caller, no file name and no function name, so
the set of producible messages contains no character outside digits, spaces and
the fixed words.

**US33's storage format depends on this.** Pipe-delimited lines with no
escaping are invertible only when no field contains a pipe, and the guarantee
comes from the producers rather than from the format. This finding is that
guarantee for one of the four rules; the black-box suite asserts it for all four
over every limit from 1 to 19.

It also identifies what would break the format: a rule whose message
interpolated a *name*. **US25 `rule_duplication` is the candidate**, and that
is the note for whoever writes it.

### 9. Finding 6 — `line` is symbolically free on every path

The third argument appears in no path condition. It is validated nowhere,
compared nowhere, and copied into the Issue unchanged, so every path condition
above constrains two variables while the function takes three.

That is deliberate: the rule trusts the scanner on line numbering. The cost is
that a scanner defect producing line 0 or a negative line would be carried into
the report silently, and **no test of this function could detect it.** The
honest place for that check is `scan_file` (US09), where line numbers are
produced.

### 10. Concolic walk

Seeded with `(80, 50, 7)` — an 80-line function against the default
`function_loc_limit` of 50, the measurement this rule was written to report.

| It. | Input | Path | Collected PC | Negated | Next |
|---|---|---|---|---|---|
| 1 | `(80, 50, 7)` | P5 | `V>=0, L>=1, V>L, V>L+L//2, V<2L` | `V<2L` | `(100, 50, 7)` |
| 2 | `(100, 50, 7)` | P6 | `..., V>=2L` | `V>L+L//2` | `(75, 50, 7)` |
| 3 | `(75, 50, 7)` | P4 | `V>=0, L>=1, V>L, V<=L+L//2` | `V>L` | `(50, 50, 7)` |
| 4 | `(50, 50, 7)` | P3 | `V>=0, L>=1, V<=L` | `L>=1` | `(50, 0, 7)` |
| 5 | `(50, 0, 7)` | P2 | `V>=0, L<1` | `V>=0` | `(-1, 50, 7)` |
| 6 | `(-1, 50, 7)` | P1 | `V<0` | none | — |

Six iterations, six paths, **100% coverage of the feasible paths with no
backtracking.**

**The walk proves the three infeasible leaves are unreachable.** Every branch
in the inlined program is negated exactly once over the six iterations, and no
negation produces an input reaching them. There is no step at which the solver
was handed a system reaching those leaves and declined to solve it — the
systems are unsatisfiable, so no model exists.

That is stronger than the branch-coverage file can state. There the argument is
"no test covers these, and here is why"; here it is "the exploration is
exhaustive and they did not appear." **Concolic testing cannot normally prove a
negative, and it can here only because the tree is finite and loop-free.**

**The step that depended on an input value, not on the code.** Iterations 1–3
explore P4, P5 and P6, and that exploration is only possible because the seed
carried `L = 50`. A walk seeded with `(3, 1, 7)` would have `L = 1` throughout,
where both P4 and P5 are infeasible; it would reach four paths, terminate, and
report complete coverage of a four-path program. A seed with `L = 2` reaches
five.

**So the number of paths this technique can discover is a function of the
seed**, and a seed that looks harmless produces a smaller program to explore.
Nothing in the method warns about this, and no coverage figure computed from
such a walk would look deficient. This is the most consequential thing either
white-box technique found in this story: the symbolic analysis derives the
limitation from the bounds, and the walk shows what it costs a tester who does
not know it.

**What the walk cannot reach.** One input per severity band. The bands are
intervals — MINOR holds 25 values at `L = 50` — and the walk says nothing about
their interiors, nor about the scaling invariance, nor about agreement with the
other three rules.

### 11. Coverage

| Measure | Value |
|---|---|
| Leaves in the inlined tree | 9 |
| Feasible paths | 6 |
| Paths tested | 6 of 6 feasible |
| Infeasible paths found | **3** — c1, c2 and c3 all dead through this caller |
| Severity values unreachable through the rule engine | **1** — INFO |
| Feasible path count at `L = 1` / `L = 2` / `L >= 3` | **4 / 5 / 6** |
| Concolic backtracking steps required | **0** |
| Arguments appearing in no path condition | **1** — `line` |
| Branch outcomes | 10 of 10 reachable |
| Statement coverage of `rule_length` | 100% |

---

## US23 — `core.rules.rule_comment_ratio(ratio, minimum, line)`

Written 4 December 2026, Sprint 2 day 9. Owner: Saaket (ssl21), 5 points.

The fifth rule, the first comparing against a **floor** rather than a ceiling,
and the first in the rule engine with a **compound decision** — so the first
needing MC/DC rather than branch coverage alone.

### 1. The function, with branches labelled

```python
def rule_comment_ratio(ratio, minimum, line):
    if ratio < 0 or ratio > 100:               # b1  — a disjunction
        raise ValueError(...)
    if minimum < 1:                            # b2
        raise ValueError(...)
    if ratio >= minimum:                       # b3
        return None
    shortfall = minimum - ratio
    severity = classify_severity(minimum + shortfall, minimum)   # inlined
    ...
```

`classify_severity` inlined: `c1 actual < 0`, `c2 limit < 1`,
`c3 actual <= limit`, `c4 actual <= limit + limit // 2`,
`c5 actual < 2 * limit`, else CRITICAL.

### 2. Symbolic inputs

**R** for ratio, **M** for minimum, with derived terms `S = M − R` (the
shortfall) and `A = M + S = 2M − R` (the mirrored measurement). `line` appears
in no path condition.

### 3. The execution tree

| Path | Path condition | Witness | Returns |
|---|---|---|---|
| P1 | `R < 0 or R > 100` | `(-1, 10)` | ValueError, `ratio` |
| P2 | `0 <= R <= 100, M < 1` | `(5, 0)` | ValueError, `minimum` |
| P3 | `M >= 1, R >= M` | `(10, 10)` | `None` |
| P4 | `R < M, A <= M + M//2` | `(9, 10)` | MINOR |
| P5 | `R < M, A > M + M//2, A < 2M` | `(4, 10)` | MAJOR |
| P6 | `R < M, A >= 2M` | `(0, 10)` | CRITICAL |
| — | `A < 0` | none | **INFEASIBLE** (c1) |
| — | `M < 1` at the callee | none | **INFEASIBLE** (c2) |
| — | `A <= M` | none | **INFEASIBLE** (c3) |

Nine leaves, **six feasible.**

### 4. Finding 1 — b1's operands cannot both be true, so MC/DC costs three tests not four

| R | `R < 0` | `R > 100` | b1 |
|---|---|---|---|
| −1 | TRUE | FALSE | TRUE |
| 101 | FALSE | TRUE | TRUE |
| 50 | FALSE | FALSE | FALSE |
| — | TRUE | TRUE | **unsatisfiable** |

**No integer is both below 0 and above 100.** The TRUE/TRUE row is an
infeasible operand combination, so the three remaining rows give condition
coverage *and* MC/DC together — each operand is shown to flip the outcome on
its own while the other is held FALSE.

That is cheaper than the general case and worth stating, because the usual
advice — "a disjunction needs four cases" — would send a tester looking for a
fourth input that does not exist. The reason it does not exist is that the two
operands partition a **range**, and range guards of this shape are always
mutually exclusive.

### 5. Finding 2 — three leaves of the callee are dead, for different reasons than US21's

The same three leaves are unreachable as in US21, and **only one of the three
arguments carries over unchanged.**

| Leaf | US21's argument | This story's argument |
|---|---|---|
| c2 | b2 rejected `L < 1` | identical |
| c1 | the measurement was validated non-negative | `A = M + S` with `M, S >= 1`, so `A >= 2` — positive **by construction**, not by validation |
| c3 | `V > L` from the caller's own b3 | b3 gives `R < M`, which says nothing about `A` — it must be pushed through the mirror first |

**So the conclusion is inherited and the proof is not.** A fifth rule
conforming to US22's contract verbatim would have inherited all three
arguments; this one conforms to the contract and needs its own.

### 6. Finding 3 — the mirror inherits US21's input-dependent feasibility exactly

c4 needs an integer `A` with `M < A <= M + M//2`, so `M//2 >= 1`: **c4 is
infeasible at `M = 1`.** c5 needs `M + M//2 < A < 2M`, so `M − M//2 >= 2`:
**c5 is infeasible for `M` in {1, 2}.**

| minimum | feasible severities | feasible paths |
|---|---|---|
| 1 | CRITICAL only | 4 |
| 2 | MINOR, CRITICAL | 5 |
| 3+ | all three | 6 |

**This is the same table US21 produced**, which was not obvious in advance: the
mirror changes which inputs reach which band and turns out not to change *how
many* bands exist. Feasibility depends on the width of the gaps between `M`,
`M + M//2` and `2M`, and the mirror moves the measurement without moving those
bounds.

So US21's finding — that a walk seeded with `limit = 1` reports complete
coverage of a four-path program — applies here unchanged.

### 7. Finding 4 — CRITICAL is one input, and the mirror inverts the band sizes

CRITICAL requires `A >= 2M`, so `S >= M`, so `R <= 0`, so **`R == 0` exactly.**
One input per minimum.

There are `M` failing inputs in all, dividing as:

| band | shortfall | count |
|---|---|---|
| MINOR | `1 .. M//2` | `M//2` |
| MAJOR | `M//2+1 .. M−1` | `M − 1 − M//2` |
| CRITICAL | `M` | **1** |

summing to `M`. CRITICAL's share is `1/M` — 10% of failures at the default
minimum of 10, 2% at a minimum of 50.

**The four max-rules are the other way round.** There CRITICAL covers an
unbounded range and is the commonest severity for a badly out-of-bounds
measurement; here it is the rarest and shrinks as the threshold tightens. **The
mirror preserves the ordering of the bands and inverts their sizes** — a
consequence nobody stated when the transformation was chosen on 2 December.

It is defensible: a file with no comments is a different kind of problem from
one with too few, and making it the sole CRITICAL says so. But severity counts
from this rule are not comparable with counts from the other four, and
`score_from_issues` weights them identically. **Flagged for the
retrospective.**

### 8. Finding 5 — `validate` has a floor and no ceiling

`Thresholds.validate` rejects a `comment_ratio_min` below 1 and accepts any
value above. **Nothing rejects 150**, and a minimum above 100 cannot be
satisfied by any file, because `ratio` is a percentage and b1 caps it at 100.

Every file reviewed under such a configuration carries a `DOC001` issue — and
the severity is mild: at `M = 150` a perfectly commented file (`R = 100`) gives
`A = 200` against `M + M//2 = 225`, so it is reported **MINOR**.

So the misconfiguration does not announce itself with CRITICALs. It produces a
plausible-looking minor finding against every file in the project. **The 27
November fix added a floor because a small limit collapsed the bands; a large
minimum has the opposite failure and is still accepted.**

Recorded rather than fixed — threshold policy is a team decision by the Sprint 1
retrospective's precedent, and the arithmetic is here so the review need not
re-derive it.

### 9. Concolic walk

Seeded with `(3, 10, 7)` — a file 3% commented against the default minimum.

| It. | Input | Path | Negated | Next |
|---|---|---|---|---|
| 1 | `(3, 10, 7)` | P5 | `A < 2M` | `(0, 10, 7)` |
| 2 | `(0, 10, 7)` | P6 | `A > M + M//2` | `(5, 10, 7)` |
| 3 | `(5, 10, 7)` | P4 | `R < M` | `(10, 10, 7)` |
| 4 | `(10, 10, 7)` | P3 | `M >= 1` | `(10, 0, 7)` |
| 5 | `(10, 0, 7)` | P2 | b1, operand 1 | `(-1, 10, 7)` |
| 6 | `(-1, 10, 7)` | P1 | b1, operand 2 | `(101, 10, 7)` |
| 7 | `(101, 10, 7)` | P1 | none | — |

Seven iterations, six feasible paths. **Iterations 6 and 7 reach the same
leaf**, and that is the point of the last two steps.

**The step where negating one predicate offered two models.** A negated
disjunction is satisfied by making **either** operand true, so iteration 5
hands the solver a choice the other six steps never offered: `R = -1` or
`R = 101`. Both reach P1 with the same message. **A walk taking only the first
would report complete path coverage while b1's second operand was never
evaluated TRUE.**

That is the motivation for condition coverage and MC/DC arrived at from the
exploration side rather than the definition. Path coverage counts leaves; a
compound condition can have several ways to reach one, and the ways are
distinct faults — `R = -1` is a counter that went negative, `R = 101` is a
percentage computed wrongly.

**The step where the solver had to invert the mirror.** Iteration 1 negates
`A < 2M` and is handed a constraint reducing to `R <= 0`, which with `R >= 0`
pins **`R = 0`** — a unique model for the ratio. The solver cannot choose a
"badly commented" file here; the only file reaching CRITICAL has no comments at
all. **US13's walk derived a boundary; this one derives a band size**, which no
previous walk in the project has done.

**What the walk does not reach.** The band sizes beyond the one it derived, the
re-proved infeasibility of the callee's three leaves, and finding 5 — a
`comment_ratio_min` above 100 takes an ordinary path and produces an ordinary
MINOR, so **no negation distinguishes it from a correct configuration.** A
configuration fault invisible to path exploration, in the same way US08's
lambda default is a data fault invisible to it.

### 10. Coverage

| Measure | Value |
|---|---|
| Leaves in the inlined tree | 9 |
| Feasible paths | 6 |
| Paths tested | 6 of 6 feasible |
| Infeasible paths found | **3** — c1, c2, c3, each needing its own proof |
| Compound decisions | **1** — b1, a disjunction |
| Infeasible operand combinations | **1** — b1's TRUE/TRUE |
| MC/DC tests required for b1 | **3**, not the usual 4 |
| Feasible path count at `M = 1 / 2 / 3+` | **4 / 5 / 6** — identical to US21 |
| CRITICAL's share of failing inputs | `1/M` — inverted from the max-rules |
| Negations offering two models of one leaf | **1** — iteration 5 |
| Configuration faults invisible to path exploration | **1** — an unsatisfiable minimum |
| Branch outcomes | 12 of 12 reachable, b1's operands included |
| Statement coverage of `rule_comment_ratio` | 100% |

---

## US24 — `core.rules.rule_line_length(length, limit, line)`

Written 10 December 2026, Sprint 3 day 3. Owner: Saaket (ssl21), 5 points.

The sixth rule, and **the first since US21 whose inlined analysis transfers
unchanged from an earlier story's.**

### 1. The function, with branches labelled

```python
def rule_line_length(length, limit, line):
    if length < 0:              # b1
        raise ValueError(...)
    if limit < 1:               # b2
        raise ValueError(...)
    if length <= limit:         # b3
        return None
    severity = classify_severity(length, limit)    # inlined
    return Issue(CODE_LINE_LENGTH, severity, line,
                 "longest line %d characters exceeds limit %d" % (length, limit))
```

`classify_severity` inlined: **c1** `actual < 0`, **c2** `limit < 1`,
**c3** `actual <= limit`, **c4** `actual <= limit + limit // 2`,
**c5** `actual < 2 * limit`, else CRITICAL.

### 2. Symbolic inputs and the tree

**V** for `length`, **L** for `limit`; `line` appears in no path condition.

| Path | Path condition | Witness | Returns |
|---|---|---|---|
| P1 | `V < 0` | `(-1, 100)` | ValueError, `length` |
| P2 | `V >= 0, L < 1` | `(120, 0)` | ValueError, `limit` |
| P3 | `V >= 0, L >= 1, V <= L` | `(100, 100)` | `None` |
| P4 | `V > L, V <= L + L//2` | `(101, 100)` | MINOR |
| P5 | `V > L + L//2, V < 2L` | `(180, 100)` | MAJOR |
| P6 | `V >= 2L` | `(200, 100)` | CRITICAL |
| — | `V > L` and `V < 0` | none | **INFEASIBLE** (c1) |
| — | `V > L` and `L < 1` | none | **INFEASIBLE** (c2) |
| — | `V > L` and `V <= L` | none | **INFEASIBLE** (c3) |

Nine leaves, **six feasible.**

### 3. Finding 1 — the first clean inheritance in three stories

US22 wrote the rule shape down as a contract so later rules would have
something to conform to. Three rules have been written since:

| Story | Conclusion inherited | Proof inherited |
|---|---|---|
| US21 `rule_length` | yes | yes |
| US23 `rule_comment_ratio` | yes | **no** — the mirror means `A = M + S`, so all three leaves needed fresh arguments |
| US24 `rule_line_length` | yes | **yes** |

That matters more than it sounds. **A contract whose proofs transfer saves
work; one whose conclusions transfer but whose proofs do not is a shape that
merely looks reused.** US23 is the second kind, which is why its docstring
weakened the claim to "five rules, one of which transforms its measurement
first".

With US24 the count is **six rules, five of which are the shape exactly.**

### 4. Finding 2 — the feasibility table is identical for the third time

c4 needs an integer V with `L < V <= L + L//2`, so `L//2 >= 1`: **infeasible at
`L = 1`.** c5 needs `L + L//2 < V < 2L`, so `L − L//2 >= 2`: **infeasible for
`L` in {1, 2}.**

| limit | feasible severities | feasible paths |
|---|---|---|
| 1 | CRITICAL only | 4 |
| 2 | MINOR, CRITICAL | 5 |
| 3+ | all three | 6 |

The same table US21 produced and US23 inherited through the mirror. **Three
stories, one table** — and it is a property of `classify_severity`'s boundaries
rather than of any caller.

That is the conclusion worth drawing: it should be stated once in
`core/severity.py`'s write-up and referenced, not rediscovered by each rule.
`line_length_limit` defaults to 100, so the degenerate rows are unreachable
through a default configuration; they remain reachable through the threshold
menu, and `Thresholds.validate`'s floor of 2 rules out only the first.

### 5. Finding 3 — the message gained a word, and the guarantee survived

```
"longest line %d characters exceeds limit %d"
```

Every other rule's message is two integers and fixed words. This one adds
"characters", which changes nothing about the property US33's format depends
on: still a function of V and L alone, still no caller field, still no
delimiter possible.

Checked rather than assumed — the guarantee `parse_record_line` relies on lives
in the **producers**, and a sixth producer is a sixth chance to break it. The
thing that would break it is interpolating a *name*, and **US25
`rule_duplication` remains the candidate** — now deferred out of Sprint 3, so
the note carries forward rather than being discharged.

### 6. Finding 4 — what the rule measures is not what its code says

`length` is `FunctionRecord.longest_line`, so an issue means *the longest line
in this function is too long*, reported against the line the function starts
at. **The symbolic analysis cannot see that** — to this function `length` is an
integer like any other — and it is recorded here because `core/rules.py` is the
only place a reader would meet the question.

A function with forty over-long lines and one with a single over-long line
produce **identical findings**. The alternative is a record carrying a list,
which breaks the project's integers-after-the-scanner principle. A limitation
of the measurement rather than of the rule.

### 7. Concolic walk

Seeded with `(137, 100)` — an ordinary over-long line against the default
limit.

| It. | Input | Path | Negated | Next |
|---|---|---|---|---|
| 1 | `(137, 100, 7)` | P4 | `V <= L + L//2` | `(180, 100, 7)` |
| 2 | `(180, 100, 7)` | P5 | `V < 2L` | `(200, 100, 7)` |
| 3 | `(200, 100, 7)` | P6 | `V > L` | `(100, 100, 7)` |
| 4 | `(100, 100, 7)` | P3 | `L >= 1` | `(100, 0, 7)` |
| 5 | `(100, 0, 7)` | P2 | `V >= 0` | `(-1, 100, 7)` |
| 6 | `(-1, 100, 7)` | P1 | none | — |

Six iterations, six feasible paths, **no backtracking.**

**The walk is the same walk, and that is the finding.** US21's had this shape
exactly: six steps down a chain, the same three leaves proved unreachable by
exhausting the negations, the same seed-dependence. Re-running it on a
differently named measurement produced nothing new.

**That is a result, not a waste.** The point of writing the shape down as a
contract was that later rules would cost less, and the cheapest possible
outcome of a concolic walk is "identical to the one before". The hours agree —
the rule cluster forecast 4.5 hours for this story, on the sprint backlog to be
checked at the retrospective.

The contrast is US23, where the same technique on the same shape found an
inverted band structure and an unsatisfiable configuration, **because the
mirror changed what the path conditions said.** The shape is reusable; what
reuse buys depends on whether the measurement reaches the callee untouched.

**The seed-dependence, for the third time.** Iterations 1–3 explore P4, P5 and
P6 only because the seed carried `L = 100`. A walk seeded with `(2, 1, 7)`
finds P4 and P5 infeasible, reaches four paths, terminates, and reports
complete coverage of a four-path program.

US21 found this, US23 inherited it, and it recurs here unchanged. **Three
stories with the same seed-dependence is no longer a finding about a story — it
is a property of `classify_severity`**, and it belongs in that function's
write-up. Noted here as the last of the three; US25 would have been the fourth
had it stayed in scope.

### 8. Coverage

| Measure | Value |
|---|---|
| Leaves in the inlined tree | 9 |
| Feasible paths | 6, all tested |
| Infeasible paths found | **3** — c1, c2, c3 |
| Proofs inherited unchanged | **3 of 3** — the first clean inheritance |
| Feasible path count at `L = 1 / 2 / 3+` | **4 / 5 / 6** — identical to US21 and US23 |
| Concolic backtracking steps | **0** |
| Arguments appearing in no path condition | **1** — `line` |
| Message producers now checked delimiter-free | **6 of 6** |
| Statement coverage of `rule_line_length` | 100% |

## US38 — `cli.formatter.format_report(report)`

Written 15 December 2026, Sprint 3 day 6. Owner: Saaket (ssl21), 3 points.

**The first function in the project whose output is for a human**, and the
first with no arithmetic in any decision.

### 1. The function, with branches labelled

```python
def format_report(report):
    if report is None: raise ValueError(...)            # b1
    timestamp = report.timestamp
    if timestamp == "": timestamp = _NO_TIMESTAMP       # b2
    functions = str(len(report.records)) if report.records else _NO_FUNCTIONS   # b3
    issues = str(len(report.issues)) if report.issues else _NO_ISSUES           # b4
    lines = [header, file, reviewed, counts, score]     # five fixed
    lines.append(functions heading)                     # six
    for record in report.records: lines.append(...)     # loop 1
    lines.append(issues heading)                        # seven
    for issue in report.issues: lines.append(...)       # loop 2
    lines.append(rule)                                  # eight
    return "\n".join(lines)
```

`_heading`, `_function_line` and `_issue_line` contain no decisions.

### 2. Symbolic inputs

A symbolic reference R for the report, a symbolic string T for its timestamp,
and two symbolic sequences Rs and Is. Only emptiness and nullity are tested;
no field of any record or issue reaches a condition.

### 3. The tree

| Path | Condition | Returns |
|---|---|---|
| P1 | `R = None` | ValueError |
| P2 | `T != "", \|Rs\|>0, \|Is\|>0` | `8 + \|Rs\| + \|Is\|` lines |
| P3 | `T = "", \|Rs\|>0, \|Is\|>0` | same count |
| P4 | `T != "", \|Rs\|=0, \|Is\|>0` | `8 + \|Is\|` |
| P5 | `T != "", \|Rs\|>0, \|Is\|=0` | `8 + \|Rs\|` |
| P6 | `T = "", \|Rs\|=0, \|Is\|>0` | `8 + \|Is\|` |
| P7 | `T = "", \|Rs\|>0, \|Is\|=0` | `8 + \|Rs\|` |
| P8 | `T != "", \|Rs\|=0, \|Is\|=0` | 8 |
| P9 | `T = "", \|Rs\|=0, \|Is\|=0` | 8 |

**Nine leaves, nine feasible.** As at US18, nothing is dead — for a different
reason: US18 reaches no callee, this one reaches three that do not branch.

### 4. Finding 1 — the first path condition a solver cannot help with

Every condition above is a reference comparison, a string equality or an
emptiness test. **There is no arithmetic anywhere in the tree.** Thirty stories
of symbolic execution in this project have been systems of integer
inequalities, solved by hand and recorded as witnesses.

Here the solving is case analysis over a product of booleans, and any witness
satisfying a case works as well as any other. The witnesses are therefore
**examples, not solutions**: `T = ""` is the only value satisfying `T = ""`, but
every other string satisfies `T != ""` equally, so there is nothing to choose.

That marks the boundary of the technique. The symbolic analysis of this
function is correct, complete and nearly content-free — and the interesting
property is not in the tree at all.

### 5. Finding 2 — the output's shape is a path invariant

On all eight reachable paths through the body:

    len(output.splitlines()) == 8 + len(records) + len(issues)

The eight fixed lines are appended unconditionally. b2, b3 and b4 each choose
*what one line says* and never *whether it is said*.

**A property true on every path is not discovered by walking paths.** It is
proved by observing that the eight appends sit outside every conditional and
that each loop appends one line per item — a statement about structure.
Enumerating the nine leaves confirms it nine times and establishes nothing.

This is the clearest instance in the project of a useful white-box result that
came from reading the control flow rather than from solving anything, and it is
the counterweight to the eleven stories where solving was the whole of the work.

The obvious implementation breaks the invariant. Writing "no issues" as its own
line, or dropping the timestamp line when there is no timestamp, makes the
shape depend on the content — and **branch coverage is identical either way**.
Covering b3 and b4 proves they run, not that they are harmless.

### 6. Finding 3 — why two reports of one file diff cleanly

Because the count depends only on the shape, and because every column is padded
to a fixed width rather than to the widest value present, **the line a value
appears on is determined by the report's shape alone.** Rename a function to
something forty characters longer and no other line moves.

Measuring the content and padding to it is what a reader with one report would
ask for. It makes two reports of the same file, before and after a change,
differ on every line. The layout is written for the second reader and costs the
first one some ragged columns.

### 7. Finding 4 — the widths are lower bounds, so nothing can be lost

`ljust` returns a value unchanged when it is wider than the width, so each
rendered field has length `max(len(v), w)` and never `w`. The function cannot
truncate, and therefore cannot lose information, for any input. The black-box
suite checks the two values that can plausibly be long; symbolically it holds
for all eleven rendered values at once.

### 8. Finding 5 — the one thing the tree cannot distinguish

P3, P6, P7 and P9 all carry `T = ""` and print "not recorded". A report that has
never been through `review_file` and a report whose timestamp was lost between
the review and here are identical in the output.

`ReviewReport.timestamp` defaults to `""` and `review_file` is its only writer,
so today the first case is the only one. **Neither the formatter nor a reader of
its output can tell them apart**, which is acceptable with one writer and worth
knowing before there are two. Recorded rather than fixed: a second marker would
be a field with no present meaning.

### 9. The concolic walk

Seeded with the report `review_file` produces from a small module: a clock
timestamp, two records, three issues. Recording each path as the triple
(T empty, Rs empty, Is empty):

| It. | Triple | Path | Negated | Next |
|---|---|---|---|---|
| 1 | F F F | P2 | `\|Is\| > 0` | drop the issues |
| 2 | F F T | P5 | `\|Rs\| > 0` | drop the records |
| 3 | F T T | P8 | `\|Is\| = 0` | add an issue |
| 4 | F T F | P4 | `T != ""` | clear the stamp |
| 5 | T T F | P6 | `\|Is\| > 0` | drop the issue |
| 6 | T T T | P9 | `\|Rs\| = 0` | add a record |
| 7 | T F T | P7 | `\|Is\| = 0` | add an issue |
| 8 | T F F | P3 | `R != None` | pass None |
| 9 | — | P1 | none | — |

**A Gray code again**, for the same procedural reason as US18 on the same day,
and from an unrelated cause: US18's cube is three measurements against three
limits, a cube of *data*; this is a timestamp and two optional sections, a cube
of *presentation*. Two functions with nothing in common produce the same
exploration shape, because the shape comes from the independence of the
conditions and not from what they mean.

The project now has both shapes on record — a chain in the six rules, a cube
here and at US18. **A chain costs n iterations for n paths; a cube costs 2^k for
k conditions, and the walk achieves the optimum either way.**

### 10. Finding 6 — the first story where the concolic walk is redundant

Concolic execution exists to get past what a solver cannot handle: run on
concrete values, collect the path condition the concrete run took, negate it.
**There is no such arithmetic here**, so the symbolic tree is already complete
and exact. The walk produced the same nine paths in a different order and found
nothing new.

That is worth stating plainly. The techniques are applied per story because the
brief asks for them, and honest reporting means recording when one adds
nothing: **for a function whose decisions carry no arithmetic, concolic testing
degenerates into enumeration, and the symbolic analysis has already
enumerated.**

The contrast is US23, where the same technique on the same rule shape found an
inverted band structure and an unsatisfiable configuration, and US09, where it
refused a negation and so proved a guard dead. Both turned on arithmetic.

### 11. Finding 7 — what no path-based technique can see here

The walk never varies **what is in** a record or an issue, because no decision
reads those values; they are interpolated into a line and never compared. So
every property about content — a long name not truncated, a message surviving
whole, a severity word appearing — is invisible to both techniques and lives in
the black-box suite.

**A path-based technique cannot see a value that no path condition mentions**,
and in this function that is almost every value in the report. Stated here
because it is the first story where the proportion is that lopsided, and
because it is the honest answer to why US38's black-box suite is larger than its
white-box one.

### 12. Coverage

| Measure | Value |
|---|---|
| Decisions | 4 |
| Loops | 2, bounded at `k = 2`, **sufficient not necessary** |
| Feasible paths | **9 of 9** |
| Dead branches found | 0 |
| Refused negations | 0 |
| Concolic iterations | 9, **no backtracking** |
| Techniques that added nothing | **1 — concolic, recorded as redundant** |
| Values appearing in no path condition | **11 of 13 rendered values** |
| Black-box tests | 33 |
| White-box tests | 36 |
| Statement coverage of `cli/formatter.py` | 100% |

## US39 — `cli.menu.run(read, write, history_path)`

Written 19 December 2026, Sprint 3 day 9 (one day late — see §12). Owner:
Saaket (ssl21), 5 points.

**The last story in the backlog, the only interactive code in the project, and
the ninth of nine functions in this document.** Everything else here is a
function of its arguments; this one reads from a person and writes back to
them.

### 1. The function, with branches labelled

```python
def run(read=input, write=print, history_path=DEFAULT_HISTORY):
    thresholds = Thresholds()
    while True:                                  # the unbounded loop
        for line in MENU: write(line)            # trip count 7, constant
        choice = _ask(read, "Choice: ")
        if choice is None:        return         # h1
        if choice == "5":         return         # h2
        if choice == "1":                        # h3
            path = _ask(...)
            if path is None:      return         # h3a
            report, text = _attempt_review(path, thresholds)
            write(text)
            if report is not None: _record(...)  # h3b
        elif choice == "2":                      # h4
            name = _ask(...);  if None: return   # h4a
            value = _ask(...); if None: return   # h4b
            if apply_threshold_change(...): ...  # h4c
        elif choice == "3":  write(_history_summary(...))   # h5
        elif choice == "4":  for name in NAMES: write(...)  # h6
        else:                write("not a valid choice")    # h7
```

Helpers: `_ask` **a1** EOF → None. `_attempt_review` **b1** `OSError`, **b2**
`ValueError`, **b3** success. `apply_threshold_change` **c1** `int()` raises,
**c2** the validator refuses, **c3** accepted. `_previous_score` **e1** a match,
**e2** none. `_history_summary` **f1** empty, **f2** not. `_record` **g1** no
previous score, **g2** one.

Inlined `Thresholds.validate`: **d1** unknown name, **d2** not an `int` or is a
`bool` — *infeasible*, **d3** below 1, **d4** a severity limit below 2, **d5**
accepted.

### 2. Symbolic inputs

A symbolic sequence S of answers — the keystrokes — and the `Thresholds` T the
session carries. One iteration of the body has **seven leaves**, and P3 and P4
branch again on the answers that follow them.

| Path | Condition | Witness | Effect |
|---|---|---|---|
| P1 | S exhausted | `()` | return |
| P2 | head = "5" | `("5",)` | "Goodbye.", return |
| P3 | head = "1" | `("1", path, "5")` | a review |
| P4 | head = "2" | `("2", name, value, "5")` | a threshold change |
| P5 | head = "3" | `("3", "5")` | the history |
| P6 | head = "4" | `("4", "5")` | the thresholds |
| P7 | otherwise | `("x", "5")` | a refusal |

### 3. Finding 1 — the first function whose termination is a property of its input

Every loop analysed in this project runs over a sequence already in memory:
characters in a line, commas in a signature, lines in a file, records in a
report. Each terminates because the sequence is finite, which is a fact about
the program.

`while True:` terminates because **the person quits, or the answers run out.**
That is a fact about the input, and the obligation is discharged differently:

- every path through the body either returns, or consumes at least one answer;
- `_ask` returns `None` when the answers are exhausted;
- every caller of `_ask` returns when it gets `None`.

So a finite sequence of n answers gives at most n + 1 iterations and then a
return — checked exactly, by counting menus. **For an infinite sequence it does
not terminate, and that is the specification**, not a defect: a menu that
stopped on its own would be a menu with a bug.

### 4. Finding 2 — two more dead branches, proved from a postcondition

`Thresholds.validate` refuses a value that is not an `int`, and refuses a `bool`
specifically — `True` is an `int` in Python, and a caller passing it would
otherwise set a threshold to 1.

Through `apply_threshold_change` **neither is reachable**, because the value
comes from `int(text.strip())` whose postcondition is a non-`bool` `int`.

| Guard | Reachable from the menu? | Why |
|---|---|---|
| `name not in NAMES` | yes | the person types the name |
| `not isinstance(value, int)` | **no** | `int()` returns an `int` |
| `isinstance(value, bool)` | **no** | `int()` never returns a `bool` |
| `value < 1` | yes | `"0"`, `"-1"` |
| a severity limit `< 2` | yes | `"1"` |

Those are the project's fourth and fifth dead branches. **The project now has
two kinds**, and the distinction is worth the report:

| Kind | Stories | Proof |
|---|---|---|
| arithmetic — no integer satisfies it | US13, US09 | an unsatisfiable system |
| type — no value of that shape exists | US36b, **US39 ×2** | a callee's postcondition |

The second kind is cheaper to prove and likelier to be worth keeping: these
guards are not wrong, because `validate` is public and the menu is not its only
possible caller. The suite reaches them by calling it directly.

### 5. Finding 3 — the weakest oracle in the project, and not by a small margin

US38 claimed the weakest oracle because `format_report` returns prose. `run`
returns **nothing**. Its whole observable behaviour is *what it wrote, in order,
and what it left in the history file.*

So the suites assert three things: that the right phrases appear; that their
counts are right — the invalid-choice message exactly once per invalid answer;
and that the history file afterwards parses back through `load_history` with
nothing rejected.

**The third is the only hard oracle this story has**, and it exists only because
US34 and US36b built a reader for the format US33 wrote. A menu whose output
nothing could parse would be untestable except by reading it. That is an
argument for the serialised format that nobody made when it was chosen.

### 6. Finding 4 — the dispatch is a chain, which completes the set

Seven mutually exclusive string comparisons: at most one is true, so there is
nothing to combine and the tree is a line.

| Shape | Stories | Cost |
|---|---|---|
| chain | the six rules, **US39** | n iterations for n paths |
| cube | US18, US38 | 2^k for k independent conditions, walked as a Gray code |
| accumulation | US37 | each step keeps what the last one added |

**Three shapes, one procedure, thirty-three functions.** The shape of the
exploration tracked the shape of the program every time and never the
technique. That is the single most useful thing this project learned from
applying the same four techniques to every function it wrote.

### 7. Finding 5 — the session is the only state in the project

`thresholds` is created once and carried across iterations. A limit changed at
option 2 is in force at option 1 afterwards, which is the story's entire point:
*"without editing code"*.

So `k = 2` on the outer loop is **necessary**, for the reason it was necessary
at US36b — one iteration cannot show that state persists. The test that shows
it raises `param_limit` and then watches `PAR001` not appear.

Nothing else outlives a session. A second run starts at the defaults, and the
history file is the only thing that crosses the boundary.

### 8. The concolic walk

Seeded with **the session a person would actually have on a first run**: review
a file, read the report, quit.

| It. | Session | Negated | Next |
|---|---|---|---|
| 1 | `1, file, 5` | `choice = "5"` | a second option |
| 2 | `1, file, 3, 5` | reports is empty | look first |
| 3 | `3, 1, file, 5` | `choice = "1"` | change a limit |
| 4 | `2, param_limit, 10, 5` | accepted | a bad value |
| 5 | `2, param_limit, 0, 5` | `int()` succeeds | a bad word |
| 6 | `2, param_limit, abc, 5` | `choice = "2"` | show the limits |
| 7 | `4, 5` | `choice = "4"` | a wrong key |
| 8 | `x, 5` | choice is a key | nothing at all |
| 9 | *(no answers)* | answers remain | a path prompt |
| 10 | `1` *(and nothing after)* | path is readable | a missing path |
| 11 | `1, no_such_file.py, 5` | `OSError` | an unmeasurable file |
| 12 | `1, wrapped.py, 5` | a previous review | review it twice |
| 13 | `1, file, 1, file, 5` | none | — |

### 9. Finding 6 — the solver's output is a dialogue

Earlier walks negated a condition and asked for a different *number*; US36b's
asked for a different *file*. This one asks for **a different conversation**,
and a conversation is a sequence whose later answers exist only because the
earlier ones chose the option that prompts for them.

Negating `choice == "1"` at iteration 3 does not edit an answer; it replaces a
branch of the session, because the path prompt that followed has no meaning
under the new choice. **Three kinds of solver output across the project** — a
tuple of integers, a document, a dialogue. The technique never changed; what
counts as an input did.

A consequence the suite pins: `"5"` typed after option 1 is a *path*, not a
quit, and the tool answers `Cannot read file: 5`. Appending answers to a
session does not append leaves to a walk.

### 10. Finding 7 — the refused negation proves nothing is dead, for once

At iteration 9 the answers are exhausted and `run` returns. Negating that asks
for a session in which the answers are never exhausted and the person never
quits — satisfiable in the world, and not by any finite input.

So the negation is refused, and **unlike the project's other refused negations
the refusal does not prove anything unreachable.** The path is reachable; it is
not reachable by any terminating test. It is the clearest limit of the technique
the project found: concolic execution explores what a finite input can reach,
and the one thing a menu must do — keep going until told to stop — is exactly
what a finite input cannot demonstrate. The property is checked in the
black-box random suite as its contrapositive, "every finite session
terminates", which is the best a test can do.

### 11. Finding 8 — the empty history is reachable only first

Reviewing a file and then asking for the history shows the review just saved.
Asking first shows "no reviews yet", and **no session that begins with a review
can reach that message**, because the save happens before control returns to the
menu. It survives a *failed* review, because a failure stores nothing.

The walk found it by negating "reports is empty" the wrong way round and having
to reorder the session — the only reordering in thirteen iterations. The
practical reading: the demo script has to show a first run before anything else,
or it cannot show one at all.

### 12. A note on the date

This section and its three suites were written on **Saturday 19 December**, a
day after the sprint calendar's day 9. The story's commits 1 and 2 are dated 16
and 17 December; the white-box work for 18 December was not done, and nothing
was written that day.

It is recorded here rather than backdated. Commit 1 *was* dated to the 16th when
it was committed on the 17th, because the work existed on the 16th and only the
command had not been run — the date recorded when the work happened. Nothing
existed for the 18th, so dating this to the 18th would record work that was not
done. The difference between the two cases is the whole of the argument, and
the retrospective on 20 December is the place to decide whether the distinction
is one the team wants to keep drawing.

### 13. Coverage

| Measure | Value |
|---|---|
| Decisions | 16 own, 5 inlined |
| Loops | 4: two constant at 7, two bounded at `k = 2`, **one unbounded** |
| Is `k = 2` necessary? | **Yes, for the outer loop** — state crosses iterations |
| Feasible leaves per iteration | **7 of 7** |
| Dead branches found | **2** — `validate`'s type and `bool` guards |
| Refused negations | **1** — and the only one in the project that proves nothing dead |
| Hard oracles available | **1** — the history file parses back |
| Exploration shape | chain — the third and last shape the project found |
| Concolic iterations | 13, **no backtracking** |
| Black-box tests | 42 |
| White-box tests | 65 |
| Statement coverage of `cli/menu.py` | 100% |

**This completes Saaket's nine functions**: US11, US19, US21, US22, US23, US24,
US26, US38 and US39 — the first member of the four to finish all nine, and the
first evidence that the 6 December re-cut left a member's individual
requirement intact.
