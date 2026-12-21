# Symbolic Execution and Concolic Testing — khm12 (Kasam)

Member M2, complexity metrics. One section per function, US10 to US18.
Method follows [WORKED-EXAMPLE.md](WORKED-EXAMPLE.md).

---

## US10 — `core.complexity.decision_points(...)`

### 1. The function, with branches labelled

```python
def decision_points(if_count, elif_count, for_count, while_count,
                    except_count, comprehension_count):
    counts = (...)                      # six (name, value) pairs
    for name, value in counts:          # loop, bounded at 6
        if value < 0:                   # b1, evaluated once per iteration
            raise ValueError(...)
    return if_count + elif_count + for_count + while_count \
         + except_count + comprehension_count
```

### 2. Symbolic inputs

Let `I, E, F, W, X, C` be symbolic integers for the six counts, in the order the guard
loop visits them. The loop is bounded at six iterations, so the execution tree is finite
and of depth six — no unrolling limit is needed.

### 3. Symbolic execution tree

```
                     PC: true
                     [b1 @ 1] I < 0 ?
                    /                \
              true /                  \ false
                  /                    \
          P1: ValueError          [b1 @ 2] E < 0 ?
          PC: I < 0              /                \
                           true /                  \ false
                               /                    \
                       P2: ValueError         [b1 @ 3] F < 0 ?
                       PC: I>=0 and E<0      /               \
                                       ... and so on through W, X, C ...
                                                             \
                                                       P0: return I+E+F+W+X+C
                                                       PC: I>=0 and E>=0 and
                                                           F>=0 and W>=0 and
                                                           X>=0 and C>=0
```

Seven leaves: six error paths, one for each position at which the **first** negative value
appears, plus the success path where none is negative.

### 4. Path conditions and solved witnesses

| Path | Path condition | Witness | Result |
|---|---|---|---|
| P1 | `I < 0` | `(-1, 0, 0, 0, 0, 0)` | `ValueError` |
| P2 | `I >= 0 and E < 0` | `(0, -1, 0, 0, 0, 0)` | `ValueError` |
| P3 | `I, E >= 0 and F < 0` | `(0, 0, -5, 0, 0, 0)` | `ValueError` |
| P4 | `I, E, F >= 0 and W < 0` | `(0, 0, 0, -1, 0, 0)` | `ValueError` |
| P5 | `I, E, F, W >= 0 and X < 0` | `(1, 1, 1, 1, -1, 0)` | `ValueError` |
| P6 | `I, E, F, W, X >= 0 and C < 0` | `(1, 1, 1, 1, 1, -1)` | `ValueError` |
| P0 | all six `>= 0` | `(3, 2, 1, 1, 1, 2)` | `10` |

**Working for P6.** The conjunction is `I>=0, E>=0, F>=0, W>=0, X>=0, C<0`. Every
constraint is independent, so the solution is immediate: set the first five to any
non-negative value and `C` to any negative one. `(1,1,1,1,1,-1)` is taken rather than
`(0,0,0,0,0,-1)` because the non-zero values prove the loop genuinely passed over five
valid entries rather than short-circuiting.

**Working for P0.** The return value is the symbolic expression `I+E+F+W+X+C` under a
conjunction of six independent lower bounds, so every assignment of non-negative integers
is a witness. `(3,2,1,1,1,2)` is chosen so the six addends are distinguishable — had the
implementation dropped or doubled a term, a witness of all ones would still produce a
plausible total and hide it.

**No infeasible paths.** Each guard constrains a different symbol, so no conjunction
contradicts itself.

### 5. Concolic execution

Seeded with `(1, 1, 1, 1, 1, 1)`:

| It. | Concrete input | Path | Collected PC | Branch negated | Next input |
|---|---|---|---|---|---|
| 1 | `(1,1,1,1,1,1)` | P0 → 6 | all six `>= 0` | `C >= 0` → `C < 0` | `(1,1,1,1,1,-1)` |
| 2 | `(1,1,1,1,1,-1)` | P6 | `… X>=0 and C<0` | `X >= 0` → `X < 0` | `(1,1,1,1,-1,0)` |
| 3 | `(1,1,1,1,-1,0)` | P5 | `… W>=0 and X<0` | `W >= 0` → `W < 0` | `(1,1,1,-1,0,0)` |
| 4 | `(1,1,1,-1,0,0)` | P4 | | `F >= 0` → `F < 0` | `(1,1,-1,0,0,0)` |
| 5 | `(1,1,-1,0,0,0)` | P3 | | `E >= 0` → `E < 0` | `(1,-1,0,0,0,0)` |
| 6 | `(1,-1,0,0,0,0)` | P2 | | `I >= 0` → `I < 0` | `(-1,0,0,0,0,0)` |
| 7 | `(-1,0,0,0,0,0)` | P1 | `I < 0` | none left | — |

Seven iterations, seven paths, **100% path coverage**. The frontier empties because the
loop is bounded.

### 6. Resulting test cases

`khm12/test/whitebox/symbolic_execution/test_decision_points.py` and
`.../concolic_testing/test_decision_points.py`, each commented with the path condition it
discharges.

### 7. Coverage

| Measure | Value |
|---|---|
| Paths in the tree | 7 |
| Paths tested | 7 (5 directly, 2 more by the concolic sequence) |
| Infeasible paths | 0 |
| Statement coverage of `decision_points` | 100% |

---

## US12 — `core.complexity.max_nesting_depth(depths)`

> **US11 `cyclomatic_complexity` is not in this document.** It was reassigned to
> Saaket (M3) in the Sprint 1 point rebalance — the US20 ↔ US11 swap recorded in
> the README — so its analysis is in
> [ssl21-symbolic-execution.md](ssl21-symbolic-execution.md). Ownership on this
> project is per function, not per module, and `core/complexity.py` therefore
> holds one function analysed by another member.

This is the **first looping function** analysed in the project, which changes
the method. Every earlier analysis produced a finite, complete tree; this one
cannot, and section 2a explains what is done instead.

### 1. The function, with branches labelled

```python
def max_nesting_depth(depths):
    for depth in depths:              # L1  the validation loop
        if depth < 0:                 # b1
            raise ValueError(...)
    deepest = 0
    for depth in depths:              # L2  the scan loop
        if depth > deepest:           # b2
            deepest = depth
    return deepest
```

Four decisions, not two: a loop header is itself a two-outcome decision —
entered, or exhausted — so L1 and L2 fork the tree as much as b1 and b2 do.

### 2. Symbolic inputs

`D0`, `D1`, … symbolic integers, one per list element, plus the list length `n`.

### 2a. The tree is infinite, so the unrolling is bounded

The input is a list of unknown length, so the loops can be entered any number
of times and the tree has no finite depth. There is no complete path set to
enumerate.

The standard treatment is **bounded unrolling**: analyse small concrete lengths
exhaustively, then argue the general case by induction over the pattern the
bounded cases establish. The bound here is **k = 2** — lengths 0, 1 and 2 —
chosen because k = 2 is the smallest bound at which every combination of b1 and
b2 appears, and no larger bound introduces a new decision. Length 3 only adds
another instance of b2 compared against a larger `deepest`.

**Why the bound is sound.** Both loops iterate the input with no early exit, and
the only state carried between iterations is `deepest`, updated by a monotone
operation — it never decreases. So the behaviour at length *n* is the behaviour
at length 2 with one more comparison, and nothing in the longer case can
invalidate a conclusion drawn from the shorter. The inductive step is asserted
in the test file rather than left as prose.

### 3. Symbolic execution tree, bounded at k = 2

```
                          case split on n
            ┌───────────────────┼───────────────────┐
          n = 0               n = 1               n = 2
            │                   │                   │
      L1 exhausted        [b1] D0 < 0 ?        [b1] D0 < 0 ?
      L2 exhausted        /          \          /          \
            │       true /            \ false  true         \ false
        P1: 0           /              \        │            \
                 P2: ValueError   PC: D0>=0   P5: ValueError  [b1] D1 < 0 ?
                                 [b2] D0>0 ?                  /          \
                                 /        \             true /            \ false
                           true /          \ false          /              \
                               /            \        P6: ValueError   PC: both >= 0
                         P3: D0          P4: 0                        [b2] D0 > 0 ?
                                      (D0 forced                      /          \
                                       to 0)                   true  /            \ false
                                                                     │             │
                                                          [b2] D1 > D0 ?   [b2] D1 > 0 ?
                                                           /        \       /        \
                                                     P7: D1    P8: D0  P9: D1   P10: 0
```

Ten paths at k = 2.

### 4. Path conditions and solved witnesses

| Path | n | Path condition | Witness | Returns |
|---|---|---|---|---|
| P1 | 0 | *(none)* | `[]` | `0` |
| P2 | 1 | `D0 < 0` | `[-1]` | `ValueError` |
| P3 | 1 | `D0 >= 0 and D0 > 0` | `[7]` | `D0` = 7 |
| P4 | 1 | `D0 >= 0 and D0 <= 0` | `[0]` | `0` |
| P5 | 2 | `D0 < 0` | `[-1, 3]` | `ValueError` |
| P6 | 2 | `D0 >= 0 and D1 < 0` | `[3, -1]` | `ValueError` |
| P7 | 2 | both `>= 0`, `D0 > 0`, `D1 > D0` | `[2, 5]` | `D1` = 5 |
| P8 | 2 | both `>= 0`, `D0 > 0`, `D1 <= D0` | `[5, 2]` | `D0` = 5 |
| P9 | 2 | both `>= 0`, `D0 <= 0`, `D1 > 0` | `[0, 4]` | `D1` = 4 |
| P10 | 2 | both `>= 0`, `D0 <= 0`, `D1 <= 0` | `[0, 0]` | `0` |

**Working for P8.** The conjunction is `D0 >= 0`, `D1 >= 0`, `D0 > 0`,
`D1 <= D0`. Fixing `D0 = 5` leaves `D1 in {0, …, 5}`; `D1 = 2` is taken. The
returned symbolic value is `D0`, not a constant — the witness demonstrates
which variable the function returns, which a single-value assertion would not.

**P5 and P6 are distinct for a structural reason.** P5 rejects on the first
element, so `D1` is never examined. P6 rejects on the second, which is only
reachable because validation is a **complete pass** over the list before the
scan begins. Fusing the two loops would still give the same answers here, since
the scan has no early exit, but the separation is what makes "a negative
anywhere is rejected, even when it is not the maximum" true by construction
rather than by argument.

### 4a. Finding — two path conditions have a unique solution

`deepest` is initialised to `0`, and validation has already established
`D0 >= 0`. So the FALSE branch of b2 on the **first** iteration requires:

```
D0 >= 0   and   D0 <= 0        forces D0 = 0 exactly
```

Unlike every other path condition in this function, P4 has a **single
solution** rather than an interval. The same collapse applies to `D1` in P9 and
to both variables in P10.

So the false branch of the scan comparison is, on the first iteration,
reachable by exactly one input value. A test suite that only sampled positive
depths would never execute it: the random-based black-box test generates depths
in 0..20 and would hit a leading zero only by chance, roughly one list in
twenty-one.

That is the one thing this analysis found that the black-box tests would not
have, and it is why `[0]`, `[0, 0]` and `[0, 4]` appear as explicit cases in the
white-box files.

**No infeasible paths.** Every path condition above has at least one solution,
and the witness column names it. Three of the ten have exactly one.

### 5. Concolic execution

Seeded with `[3, 1]` — two elements, descending, both valid:

| It. | Input | Path | Collected PC | Branch negated | Next input |
|---|---|---|---|---|---|
| 1 | `[3, 1]` | P8 → 3 | `D0>=0, D1>=0, D0>0, D1<=D0` | `D1<=D0` → `D1>D0` | `[3, 5]` |
| 2 | `[3, 5]` | P7 → 5 | `… D1 > D0` | `D0>0` → `D0<=0` | `[0, 5]` |
| 3 | `[0, 5]` | P9 → 5 | `… D0<=0, D1>0` | `D1>0` → `D1<=0` | `[0, 0]` |
| 4 | `[0, 0]` | P10 → 0 | `… D1<=0` | backtrack to validation: `D1>=0` → `D1<0` | `[0, -1]` |
| 5 | `[0, -1]` | P6 | `D0>=0, D1<0` | backtrack: `D0>=0` → `D0<0` | `[-1, -1]` |
| 6 | `[-1, -1]` | P5 | `D0 < 0` | nothing left at n = 2; **shrink** | `[0]` |
| 7 | `[0]` | P4 → 0 | `D0>=0, D0<=0` | `D0<=0` → `D0>0` | `[7]` |
| 8 | `[7]` | P3 → 7 | `D0>=0, D0>0` | nothing left; **shrink** | `[]` |
| 9 | `[]` | P1 → 0 | *(none)* | none left | — |

Nine iterations, **nine of the ten bounded paths**.

**The one path the walk does not reach is P2**, a single negative element.
Iteration 7 arrives at length 1 carrying `D0 >= 0` already on the path, and
nothing in the remaining walk negates it at that length. It is covered
explicitly at the end of the concolic test file rather than quietly added to
the walk — reporting partial coverage honestly is more useful than claiming 100%
and padding the table.

**The length is not a symbolic variable.** Concolic execution can only negate
*branch conditions*, and the number of loop iterations is not one — it is a
property of the concrete input. So the walk cannot solve its way from n = 2 to
n = 1: the shrink steps at iterations 6 and 8 are decisions made by the test
designer, not by the solver.

That is the honest limitation of the technique on looping code, and it is worth
stating plainly. Concolic execution explores the paths *within* a given
unrolling exhaustively and cheaply — no reasoning about symbolic lists is needed
once the length is fixed — but moving between unrollings is manual. The bounded
symbolic analysis in section 3 is what covers the choice of *n*; the walk covers
everything else. The two techniques are complementary here in a way they were
not for any loop-free function in this project.

### 6. Resulting test cases

| File | Contents |
|---|---|
| `khm12/test/whitebox/branch_coverage/test_max_nesting_depth.py` | eight outcomes: both loop headers, b1 both ways, b2 both ways including the first-iteration special case |
| `khm12/test/whitebox/symbolic_execution/test_max_nesting_depth.py` | one test per bounded path, plus the inductive step beyond k = 2 |
| `khm12/test/whitebox/concolic_testing/test_max_nesting_depth.py` | the nine iterations, plus P2 covered separately and labelled as such |

### 7. Coverage

| Measure | Value |
|---|---|
| Unrolling bound | k = 2 |
| Paths in the bounded tree | 10 |
| Paths tested | 10 |
| Paths reached by the concolic walk | 9 of 10 |
| Path conditions with a unique solution | 3 — P4, P9, P10 |
| Infeasible paths | 0 |
| Statement coverage of `max_nesting_depth` | 100% |

---

## US20 — `core.rules.rule_nesting(depth, limit, line)`

> `rule_nesting` lives in `core/rules.py`, which Saaket created with US19.
> Ownership on this project is per function rather than per module, agreed at
> the 17 November stand-up before the work started, so this module holds two
> members' functions in the same way `core/complexity.py` holds Saaket's
> `cyclomatic_complexity`.

### 1. The function, with branches labelled

```python
def rule_nesting(depth, limit, line):
    if depth < 0:                        # b1
        raise ValueError(...)
    if limit < 1:                        # b2
        raise ValueError(...)
    if depth <= limit:                   # b3
        return None
    severity = classify_severity(depth, limit)   # inlined below
    return Issue(CODE_NESTING, severity, line, message)
```

With `classify_severity` (US26) inlined:

```python
    if depth <= limit + limit // 2:      # b4  -> MINOR
    if depth < 2 * limit:                # b5  -> MAJOR
    (implicit else)                      # b6  -> CRITICAL
```

### 2. Symbolic inputs

`D` (depth), `L` (limit) and `N` (line), symbolic integers. `N` is carried into
the `Issue` untouched and appears in **no path condition**, so no choice of line
number can change which path executes.

### 3. Symbolic execution tree

```
                PC: true
                [b1] D < 0 ?
               /            \
         true /              \ false
             /                \
    P1: ValueError        PC: D >= 0
                          [b2] L < 1 ?
                         /            \
                   true /              \ false
                       /                \
              P2: ValueError      PC: D>=0 and L>=1
                                  [b3] D <= L ?
                                 /            \
                           true /              \ false
                               /                \
                        P3: None          PC: ... and D > L
                        (no finding)      [b4] D <= L + L//2 ?
                                         /                  \
                                   true /                    \ false
                                       /                      \
                            P4: Issue MINOR          [b5] D < 2L ?
                                                     /            \
                                               true /              \ false
                                                   /                \
                                      P5: Issue MAJOR      P6: Issue CRITICAL
```

Six leaves, six paths.

### 4. Path conditions and solved witnesses

Witnesses use `L = 3`, the project default, rather than US19's `L = 10`.
Nesting limits are small in practice — a configured limit above about 6 would be
unusual — and the bands behave differently at small limits, as section 4c shows.

| Path | Path condition | Witness | Returns |
|---|---|---|---|
| P1 | `D < 0` | `(-1, 3)` | `ValueError` |
| P2 | `D >= 0 and L < 1` | `(5, 0)` | `ValueError` |
| P3 | `D >= 0 and L >= 1 and D <= L` | `(3, 3)` | `None` |
| P4 | `… and D > L and D <= L + floor(L/2)` | `(4, 3)` | `Issue`, MINOR |
| P5 | `… and D > L + floor(L/2) and D < 2L` | `(5, 3)` | `Issue`, MAJOR |
| P6 | `… and D > L + floor(L/2) and D >= 2L` | `(6, 3)` | `Issue`, CRITICAL |

**Working for P5.** With `L = 3`, `floor(L/2) = 1`, so the constraints on `D`
collapse to `D > 4` and `D < 6`. The feasible set is `{5}` — a single integer.
See section 4c.

**Working for P2.** `D = 5` rather than `0`, so that the witness also
demonstrates b1 was evaluated and passed rather than skipped.

### 4a. This tree is structurally identical to US19's

That is the point of the analysis rather than a shortcut in writing it. The two
rules were written separately, by different members, a day apart. Their trees
coming out the same shape below b3 is what demonstrates the shared contract was
actually honoured — had either re-implemented the banding instead of calling
`classify_severity`, the trees would diverge there.

The black-box tests assert the same thing from the outside: a test in
`khm12/test/blackbox/equivalence_partitioning/` checks that the two rules return
identical severities for identical `(actual, limit)` pairs while carrying
different codes. The symbolic analysis explains *why* that holds rather than
merely observing that it does.

### 4b. The two US19 findings are properties of the rule shape

Both findings from the US19 analysis reappear here unchanged, which establishes
that they belong to the **pattern** rather than to `rule_complexity`:

**Finding 1 — INFO is unreachable.** The INFO branch of `classify_severity`
requires `D <= L`, and P3 has already returned `None` under exactly that
condition. `D > L and D <= L` is unsatisfiable, so no issue this rule raises
can carry INFO.

**Finding 2 — at a limit of 1, only CRITICAL survives.** With `L = 1`: MINOR
requires `D <= 1 + floor(1/2) = 1`, which P3 consumes; MAJOR requires
`D > 1 and D < 2`, which has no integer solution.

Any future `rule_*` function built on this shape will have both properties
without anyone needing to re-derive them. That is a more useful result than
either individual finding.

### 4c. Finding 3 — the band collapse is worse at small limits, and nesting limits are small

New here, and specific to nesting rather than inherited from US19.

Counting the reachable severities at each realistic limit:

| `L` | MINOR band | MAJOR band | CRITICAL | Reachable bands |
|---|---|---|---|---|
| 1 | empty — `D <= 1` consumed by P3 | empty — `D > 1 and D < 2` | `D >= 2` | **1** |
| 2 | `{3}` | empty — `D > 3 and D < 4` | `D >= 4` | **2** |
| 3 | `{4}` | `{5}` | `D >= 6` | **3** |
| 4 | `{5, 6}` | `{7}` | `D >= 8` | 3 |
| 10 | `{11…15}` | `{16…19}` | `D >= 20` | 3 |

At `L = 2` the MAJOR band is **empty**: it requires `D > 2 + 1 = 3` and
`D < 4`, which has no integer solution. So the severity scale does not reach
its full three reachable bands until a limit of **3**.

**The project default for `nesting_limit` is exactly 3** — the smallest limit at
which this rule can express the whole range it is capable of.

That is luck rather than design. The default was chosen in the implementation
plan as a reasonable nesting depth for Python, not by analysing the bands. It is
recorded here because anyone adjusting it needs to know that **lowering it to 2
silently removes a severity band, and lowering it to 1 removes two** — and
because `Thresholds.validate` currently permits both.

Note also from the table that at `L = 3` the MINOR and MAJOR bands each hold a
**single integer**. At the project default, a nesting depth of 4 is the only
MINOR finding possible and 5 the only MAJOR one. Everything from 6 upwards is
CRITICAL. The scale is far coarser in practice than its four names suggest.

**No infeasible paths at `L >= 3`.** All six are satisfiable. At `L = 2` paths
P5 is infeasible, and at `L = 1` both P4 and P5 are — which is Finding 2 and
Finding 3 stated as a path property.

### 5. Concolic execution

Seeded with `(D, L) = (1, 3)` — a shallow function inside the default limit:

| It. | Input | Path | Collected PC | Branch negated | Next input |
|---|---|---|---|---|---|
| 1 | `(1, 3)` | P3 → `None` | `D>=0, L>=1, D<=L` | `D <= L` → `D > L` | `(4, 3)` |
| 2 | `(4, 3)` | P4 → MINOR | `… D <= L+L//2` | → `D > L+L//2` | `(5, 3)` |
| 3 | `(5, 3)` | P5 → MAJOR | `… D < 2L` | → `D >= 2L` | `(6, 3)` |
| 4 | `(6, 3)` | P6 → CRITICAL | `… D >= 2L` | backtrack b2: `L >= 1` → `L < 1` | `(6, 0)` |
| 5 | `(6, 0)` | P2 | `D>=0, L<1` | backtrack b1: `D >= 0` → `D < 0` | `(-1, 3)` |
| 6 | `(-1, 3)` | P1 | `D < 0` | none left | — |

Six iterations, six paths, **100% path coverage**.

**At this limit the walk does not sample the bands — it enumerates them.**
Iteration 1 negates `D <= 3` and the solver returns 4, which section 4c shows is
the *entire* MINOR band. Iteration 2 negates `D <= 4` and returns 5, the entire
MAJOR band. Every generated input is the tightest solution of its constraint,
and at `L = 3` the tightest solution is the only solution.

That is a property of small limits rather than of the technique, and it is why
this walk is worth running despite having the same tree as US19's. US19 seeds at
`L = 10`, where each band holds four or five values and the solver returns a
boundary *within* a band; here the boundary **is** the band. The two walks
exercise identical paths under opposite conditions, and between them they
demonstrate that the band widths are a function of the limit and not of the
code.

**Iteration 5 keeps `D = 6` rather than resetting it.** Backtracking to b2
negates only `L >= 1`; nothing requires `D` to change, so the solver leaves it
where it was. A solver that minimised every variable would have returned
`(0, 0)` and taken the same path — the choice is unconstrained, which is worth
noting because it means the walk is not unique.

### 6. Resulting test cases

| File | Contents |
|---|---|
| `khm12/test/whitebox/branch_coverage/test_rule_nesting.py` | six branch outcomes, including the three in the inlined callee |
| `khm12/test/whitebox/symbolic_execution/test_rule_nesting.py` | one test per path, all three findings, and the band count at each limit |
| `khm12/test/whitebox/concolic_testing/test_rule_nesting.py` | the six iterations, plus the proof that the bands were enumerated rather than sampled |

Finding 1 is additionally asserted **side by side with `rule_complexity`**,
sweeping both functions over the same domain and checking they agree on every
input. That is the test that would fail if the two rules ever diverged.

### 7. Coverage

| Measure | Value |
|---|---|
| Paths in the tree (inter-procedural) | 6 |
| Paths tested | 6 |
| Infeasible path combinations found | **3** — INFO unreachable at any limit; P5 infeasible at `L = 2`; P4 and P5 both infeasible at `L = 1` |
| Branch outcomes | 6 reachable of 7 total; the 7th is proved unreachable |
| Statement coverage of `rule_nesting` | 100% |

---

## US14 — `core.complexity.parameter_count_rating(param_count, limit)`

After US10 (a counting loop) and US12 (a loop needing k=2 unrolling), this is
this member's first **loop-free** function. The tree is finite and complete with
no bounding, so the analysis is exact rather than bounded.

### 1. The function, with branches labelled

```python
def parameter_count_rating(param_count, limit):
    if param_count < 0:                     # b1
        raise ValueError(...)
    if limit < 1:                           # b2
        raise ValueError(...)
    if param_count <= limit:                # b3
        return RATING_OK
    if param_count <= 2 * limit:            # b4
        return RATING_MANY
    return RATING_EXCESSIVE                 # b5 (implicit else)
```

### 2. Symbolic inputs

Two symbolic integers, `P` for `param_count` and `L` for `limit`.

### 3. The execution tree

| Path | Path condition | Witness | Returns |
|---|---|---|---|
| P1 | `P < 0` | `(-1, 0)` | ValueError, `param_count` |
| P2 | `P >= 0, L < 1` | `(3, 0)` | ValueError, `limit` |
| P3 | `P >= 0, L >= 1, P <= L` | `(3, 4)` | `OK` |
| P4 | `P >= 0, L >= 1, P > L, P <= 2L` | `(6, 4)` | `MANY` |
| P5 | `P >= 0, L >= 1, P > 2L` | `(9, 4)` | `EXCESSIVE` |

Five leaves, five paths. The sixth syntactic combination, `P <= L and P > 2L`,
is unsatisfiable for every `L >= 1` and is an **infeasible path** rather than an
untested one.

### 4. Finding 1 — no valid limit empties a band, which `core.severity` cannot say

Reading band sizes straight off the path conditions:

| Band | Membership | Size |
|---|---|---|
| OK | `{ 0 .. L }` | `L + 1` |
| MANY | `{ L+1 .. 2L }` | `L` |
| EXCESSIVE | `{ 2L+1 .. }` | unbounded |

`L >= 1` holds on every path that reaches a rating, so MANY always holds at
least one value and **all three ratings are reachable at every valid limit.** At
the minimum limit of 1: OK = {0, 1}, MANY = {2}, EXCESSIVE = {3, …}.

This is worth proving because the sibling function in the project does not have
the property. `classify_severity` bands with `limit + limit // 2` and
`2 * limit`:

| Band | Membership | Size | Empty when |
|---|---|---|---|
| MINOR | `{ L+1 .. L + L//2 }` | `L // 2` | `L = 1` |
| MAJOR | `{ L + L//2 + 1 .. 2L-1 }` | `L - L//2 - 1` | `L = 1, 2` |

A project configuring a limit of 1 therefore gets CRITICAL for every finding,
and one configuring 2 can never see MAJOR. **This function needs no such fix**,
and the difference is not a matter of care but of arithmetic: integer halving
collapses, doubling does not.

### 5. Finding 2 — the OK band is one wider than MANY, and both comparisons cause it

b3 and b4 are both inclusive, which puts `L` in OK and `2L` in MANY — an
asymmetry of exactly one value whose relative size falls away as the limit
rises:

| `L` | OK holds | MANY holds |
|---|---|---|
| 1 | 2 | 1 |
| 4 | 5 | 4 |
| 20 | 21 | 20 |

So "within the limit" is slightly more generous than "over by no more than the
limit", and at a small limit markedly so. Not a defect — inclusivity at b3 is
the documented contract — but the two bands are not the equal halves the phrase
"up to twice the limit" suggests.

### 6. Finding 3 — monotonicity in both arguments, provable from the path conditions

Each path condition is an interval in `P` and a half-plane in `L`, and the
intervals are ordered. Writing OK < MANY < EXCESSIVE:

* **for fixed `L`, the rating is non-decreasing in `P`** — adding a parameter
  can never improve a rating;
* **for fixed `P`, the rating is non-increasing in `L`** — raising the limit can
  never worsen a rating.

Neither is checked by any black-box test in isolation; both are properties of
the family of paths rather than of any one of them. The random-based suite
asserts the first as an invariant over sampled pairs, which is *evidence* for
it; this is a *proof* of it.

### 7. Finding 4 — almost every input is EXCESSIVE, so the rating cannot rank bad signatures

Two of the three bands are finite and the third is unbounded, so the rating maps
a finite set to OK and MANY and an infinite set to EXCESSIVE. At `L = 4`, nine
parameters, ninety and nine hundred are all EXCESSIVE.

The docstring states this is intended. The analysis makes the cost precise:
**the rating is not an ordering on over-limit signatures**, so a report cannot
use it to sort the worst offenders, and `max()` over a file's ratings tells a
reviewer only that at least one signature is beyond `2L`.

### 8. Finding 5 — at exactly twice the limit, this function says MANY and `classify_severity` says CRITICAL

A parameter count can be graded twice in this tool — by this function, and by
`core.rules.rule_params`, which routes through `classify_severity`. The two
band structures are not aligned, and the misalignment is provable at one point.
Substituting `P = 2L`, for any `L >= 1`:

```
parameter_count_rating(2L, L)
    2L <= L         false for L >= 1
    2L <= 2L        TRUE                 -> MANY, the kindest over-limit band

classify_severity(2L, L)
    2L <= L                 false
    2L <= L + L//2          false, since L + L//2 < 2L for all L >= 1
    2L < 2L                 false
                                         -> CRITICAL, the harshest band
```

So for **every** valid limit, the count `P = 2L` is simultaneously MANY and
CRITICAL. More broadly, the whole MANY band spans all three reachable
severities. At `L = 4`:

| `P` | Rating | Severity |
|---|---|---|
| 5, 6 | MANY | MINOR |
| 7 | MANY | MAJOR |
| 8 | MANY | **CRITICAL** |
| ≥ 9 | EXCESSIVE | CRITICAL |

**The rating is strictly coarser than the severity and disagrees with it about
where the serious boundary lies** — EXCESSIVE begins at `2L+1`, CRITICAL at
`2L`. Neither is wrong against its own documented contract; they are two
independent gradings of one measurement, and a report showing both would appear
to contradict itself for one parameter count in every configuration.

Raised for the Sprint 2 review. Either the rating is dropped from the report in
favour of the severity, or b4 becomes `param_count < 2 * limit` so the
boundaries coincide. The second is a one-character change and would shrink MANY
to `L - 1` values — **which would empty it at `L = 1` and recreate exactly the
defect finding 1 shows this function currently avoids.** The options are not
both free, and that is the substance of the finding.

### 9. Finding 6 — a doubly-invalid call reports only the first fault

b1 precedes b2, so `(-1, 0)` raises about `param_count` and never mentions that
the limit is also unusable. A caller correcting the reported fault and
re-running meets a second error rather than a result. Shared with every
validated function in the project; stated here because P1's witness is
deliberately doubly-invalid, so the test pins the order rather than accidentally
depending on it.

### 10. Concolic walk

Seeded with `(3, 4)` — the signature of `classify_line(line)` plus two, against
the project's default parameter limit of 4.

| It. | Input | Path | Collected PC | Negated | Next |
|---|---|---|---|---|---|
| 1 | `(3, 4)` | P3 | `P>=0, L>=1, P<=L` | `P<=L` | `(5, 4)` |
| 2 | `(5, 4)` | P4 | `P>=0, L>=1, P>L, P<=2L` | `P<=2L` | `(9, 4)` |
| 3 | `(9, 4)` | P5 | `P>=0, L>=1, P>L, P>2L` | `L>=1` | `(9, 0)` |
| 4 | `(9, 0)` | P2 | `P>=0, L<1` | `P>=0` | `(-1, 0)` |
| 5 | `(-1, 0)` | P1 | `P<0` | — | — |

**Five iterations, five paths, no backtracking** — a chain, as in US07 and US04.
The contrast is with the US12 walk, whose loop made the tree a bush and cost two
backtracks and two manual shrink steps.

**The solver had freedom at every step, and it was used differently each time.**
Unlike US04, where one negation admitted a unique model, every system here has
infinitely many solutions:

* **Iterations 1 and 2 held `L` fixed at 4 and moved `P`.** The negated atom
  mentions both variables, so `(3, 2)` would satisfy iteration 1's negation as
  readily as `(5, 4)`. Moving `P` was chosen because holding the configuration
  still and varying the measurement is what a reader comparing two adjacent
  tests expects, and it keeps the five witnesses on one line of the plane.
* **Iteration 3 could not hold `L` fixed**, since the negated atom is `L >= 1`
  itself. It moved `L` and then checked the carried terms were still
  satisfiable: `P > L` and `P > 2L` with `L = 0` reduce to `P > 0`, which
  `P = 9` meets, so the prefix survived unchanged.
* **Iteration 4 negated `P >= 0` and discarded everything about `L`**, since
  `L < 1` belonged to the negated branch's sibling. `(-1, 0)` keeps the previous
  `L` only as a convenience; `(-1, 7)` reaches the same leaf.

Recorded because "the solver returns a model" hides a real choice, and the
choice decides whether the resulting suite reads as a coherent sequence or as
five unrelated numbers. Both are 100% path coverage.

**What the walk cannot reach.** All five paths, and only at `L = 4`. Findings 1,
2 and 5 are all about how the bands change with `L`, and every one is invisible
here — finding 5 needs `P = 8`, and the walk went from 5 straight to 9. **A
different limit is a different band width, not a different path**, so no
negation ever demands a new value of `L` except iteration 3, which demands an
invalid one.

### 11. Coverage

| Measure | Value |
|---|---|
| Paths in the tree | 5 |
| Paths tested | 5 |
| Infeasible paths found | **1** — `P <= L and P > 2L` unsatisfiable for all `L >= 1` |
| Concolic backtracking steps required | **0** |
| Branch outcomes | 8 of 8 |
| Statement coverage of `parameter_count_rating` | 100% |
| Cross-module findings | **1** — `P = 2L` is MANY and CRITICAL at once, for every limit |

---

## US13 — `core.complexity.nesting_penalty(depth, limit)`

Written 1 December 2026, Sprint 2 day 6. Owner: Kasam (khm12), 5 points.

The first function in this project whose **operator choice is unobservable in
behaviour and load-bearing in structure.**

### 1. The function, with branches labelled

```python
def nesting_penalty(depth, limit):
    if depth < 0:                              # b1
        raise ValueError(...)
    if limit < 1:                              # b2
        raise ValueError(...)
    if depth <= limit:                         # b3
        return 0
    charged = (depth - limit) * NESTING_PENALTY_PER_LEVEL
    if charged > NESTING_PENALTY_CAP:          # b4
        return NESTING_PENALTY_CAP
    return charged
```

### 2. Symbolic inputs

Two symbolic integers: **D** for `depth`, **L** for `limit`, with the derived
term **C = (D − L) × 5** for the charge. The constants 5 and 25 are concrete.

### 3. The execution tree

| Path | Path condition | Witness | Returns |
|---|---|---|---|
| P1 | `D < 0` | `(-1, 3)` | ValueError, names `depth` |
| P2 | `D >= 0, L < 1` | `(5, 0)` | ValueError, names `limit` |
| P3 | `D >= 0, L >= 1, D <= L` | `(3, 3)` | `0` |
| P4 | `D >= 0, L >= 1, D > L, C > 25` | `(10, 3)` | `25` |
| P5 | `D >= 0, L >= 1, D > L, C <= 25` | `(8, 3)` | `C` |

Five leaves, five paths, no infeasible combinations.

### 4. Finding 1 — P4's path condition reduces to a single integer inequality

```
(D - L) * 5 > 25   <=>   D - L > 5   <=>   D - L >= 6
```

the last step because D and L are integers. So **the cap binds from exactly
six levels over**, and P5 holds the overshoots 1 through 5.

The constant `25` in the source and the constant `6` in the behaviour are not
the same number, and nothing in the code states the second one. "Capped at
twenty-five" describes the *output*; the input at which capping starts is
`limit + 6`, derived. A reader checking the implementation against the story
has to perform this division to find out where the behaviour changes.

### 5. Finding 2 — P5 can return the cap value, so the result does not identify the path

| Overshoot | Arithmetic | b4 | Leaf | Returns |
|---|---|---|---|---|
| 5 | 25 | FALSE | P5 | 25 |
| 6 | 30 | TRUE | P4 | 25 |

**Both leaves return 25**, and P5 reaches it without the cap being involved.

No assertion on the return value can establish which branch ran. A suite
asserting `== 25` for inputs it believes to be capped may be exercising P5
throughout and never entering P4 at all. This is the finding the black-box
suite records as a limitation it cannot resolve
(`test_r5_and_r6_are_indistinguishable_from_the_result`); branch coverage
resolves it by selecting inputs from the path conditions instead, using
`limit + 7` for TRUE and `limit + 5` for FALSE.

It is also why the two partitions were kept separate in the black-box analysis
rather than merged on the grounds of returning the same number. **Partitions
are sets of inputs treated alike by the specification, and these two are
treated differently by the code.**

### 6. Finding 3 — `>` and `>=` at b4 are observationally equivalent and structurally different

Substituting `C >= 25` for `C > 25` moves one input between leaves:

| Operator | P5 holds | P4 holds |
|---|---|---|
| `>` | `D - L` in `{1..5}` | `D - L >= 6` |
| `>=` | `D - L` in `{1..4}` | `D - L >= 5` |

**Every input returns the same number under both.** Under `>` the overshoot of
five is served by the arithmetic; under `>=` it is served by the cap; the
arithmetic at that point produces exactly the cap value. There is no input that
distinguishes the two, so no black-box test can prefer one, and **no mutation
of this operator would be caught by any assertion on output.**

What changes is the partition of the input space, and therefore the branch
counts. Under `>=`, P4 absorbs an input that is not an overshoot of the cap —
it is an exact hit — and P5 shrinks from five overshoots to four.

The implementation uses `>` so that P5 covers the whole uncapped range and P4
covers only genuine excess. The equivalence is verified exhaustively in
`khm12/test/whitebox/symbolic_execution/` by running both operators over the
domain and asserting agreement, rather than being argued and left.

### 7. Finding 4 — on P4 and P5 the function depends on one variable, not two

`C = (D − L) × 5` mentions D and L only through their difference, and b4 tests
C alone. Across both charging leaves the two-dimensional input space collapses
onto the line `D − L = k`:

```
nesting_penalty(D + s, L + s) == nesting_penalty(D, L)     for every shift s
                                                            keeping L + s >= 1
```

This is an **exact algebraic property, not an approximation**, which is what
makes the random-based suite's `test_only_the_overshoot_matters` a proof
obligation rather than a sampling heuristic. A defect in which the penalty
depended on absolute depth — charging more for depth 9 against limit 3 than for
depth 16 against limit 10 — is caught by one invariant rather than needing a
grid of cases.

P3 breaks the collapse at its edge: shifting out of P3 into P5 changes the
answer from 0 to 5, so the property holds only while both inputs stay in the
charging region or both stay within their limits.

### 8. Finding 5 — the reachable range is six values out of an infinite domain

Solving the leaves: P3 gives `0`, P5 gives `5(D − L)` for `D − L` in `{1..5}`,
P4 gives `25`. The function's entire image is

```
{0, 5, 10, 15, 20, 25}
```

The map is massively non-injective, deliberately: every overshoot of six or
more collapses onto 25. A function nested nine levels deep and one nested
thirty levels deep are charged identically — information discarded on the
ground that past some depth the exact figure stops being actionable, and the
nesting *issue* rather than the penalty is what a reviewer should read.

The cap is also of the same order as the weights it will be combined with — 25
against a CRITICAL issue's 15 — so the ceiling is comparable with the other
penalties in `score_from_issues` rather than dominating them.

### 9. Finding 6 — P3's extent depends on the limit, and is never empty

P3's condition is `0 <= D <= L`, covering `L + 1` depths. At the smallest limit
`Thresholds.validate` now permits, `L = 2`, that is `{0, 1, 2}`; at `L = 10` it
is eleven depths. P3 is non-empty for every valid limit, because `D = 0` always
satisfies it — an unnested function is free whatever the configuration.

### 10. Concolic walk

Seeded with `(6, 3)` — three levels past the default nesting limit, the kind of
function the rule actually fires on.

| It. | Input | Path | Collected PC | Negated | Next |
|---|---|---|---|---|---|
| 1 | `(6, 3)` | P5 | `D>=0, L>=1, D>L, C<=25` | `C<=25` | `(9, 3)` |
| 2 | `(9, 3)` | P4 | `D>=0, L>=1, D>L, C>25` | `D>L` | `(3, 3)` |
| 3 | `(3, 3)` | P3 | `D>=0, L>=1, D<=L` | `L>=1` | `(3, 0)` |
| 4 | `(3, 0)` | P2 | `D>=0, L<1` | `D>=0` | `(-1, 3)` |
| 5 | `(-1, 3)` | P1 | `D<0` | none | — |

Five iterations, five paths, **100% path coverage with no backtracking.**

**The step where an incorrect prefix fails loudly.** Iteration 2 negates
`D > L`; the prefix is `D >= 0, L >= 1`, and `C > 25` must be dropped because
it belonged to the negated branch's sibling. A solver carrying it forward would
be handed

```
D >= 0  and  L >= 1  and  D <= L  and  (D - L) * 5 > 25
```

which is **unsatisfiable**: `D <= L` gives `D − L <= 0`, so `C <= 0`, which
cannot exceed 25. The incorrect prefix has no model at all.

That is a materially better failure mode than US04's, where the wrong prefix
was satisfiable, produced a passing test, and left a walk that looked correct
while resting on a constraint the program never asserted. Here the mistake
cannot be made silently — the solver returns UNSAT and the walk stops.

**Whether a prefix error is caught therefore depends on the function's
geometry, not on the method.** Three walks in this project make the same
mistake available; one of them refuses it. Recorded because it would be easy to
conclude from this walk alone that the technique is self-checking.

**The step that produced a boundary the author had not written down.**
Iteration 1 negates `C <= 25` and is handed

```
D >= 0  and  L >= 1  and  D > L  and  (D - L) * 5 > 25
```

Dividing through gives `D − L >= 6` over the integers, and with L fixed at the
seed's 3 the smallest model is `(9, 3)`. The constant in the source is 25; the
input at which behaviour changes is `limit + 6`; **the walk found the second
from the first.** This is the one place in the project where a concolic step
derived a boundary rather than confirming one the author already knew.

`(9, 3)` is chosen because it is the boundary of the negated predicate — the
first input at which the cap actually binds. A walk returning `(40, 3)` would
reach the same leaf and never test where the behaviour changes.

**What the walk cannot reach.** P5 admits five distinct overshoots returning 5,
10, 15, 20 and 25, and the walk visits exactly one. Findings 4 to 6 are
properties *within* leaves rather than between them.

### 11. Coverage

| Measure | Value |
|---|---|
| Paths in the tree | 5 |
| Paths tested | 5 |
| Infeasible paths found | 0 among the leaves; **1 among the candidate prefixes** — `D <= L and C > 25` |
| Concolic backtracking steps required | **0** |
| Negations whose incorrect prefix would be UNSAT | **1** — iteration 2 |
| Boundaries derived by the solver rather than supplied | **1** — `limit + 6` |
| Leaves sharing a return value | **2** — P4 and P5 both return 25 |
| Operator choices invisible to black-box testing | **1** — b4's `>` versus `>=` |
| Branch outcomes | 8 of 8 |
| Statement coverage of `nesting_penalty` | 100% |

---

## US17 — `core.complexity.duplicate_block_score(duplicate_lines, total_lines)`

Written 4 December 2026, Sprint 2 day 9. Owner: Kasam (khm12), 8 points.

The project's **fifth floored percentage**, and the second whose
division-by-zero guard is reachable by exactly one input.

### 1. The function, with branches labelled

```python
def duplicate_block_score(duplicate_lines, total_lines):
    if duplicate_lines < 0:                    # b1
        raise ValueError(...)
    if total_lines < 0:                        # b2
        raise ValueError(...)
    if duplicate_lines > total_lines:          # b3
        raise ValueError(...)
    if total_lines == 0:                       # b4
        return 0
    return duplicate_lines * 100 // total_lines
```

### 2. Symbolic inputs

Two symbolic integers: **D** for `duplicate_lines`, **T** for `total_lines`.
No derived terms.

### 3. The execution tree

| Path | Path condition | Witness | Returns |
|---|---|---|---|
| P1 | `D < 0` | `(-1, 100)` | ValueError, `duplicate_lines` |
| P2 | `D >= 0, T < 0` | `(0, -1)` | ValueError, `total_lines` |
| P3 | `D >= 0, T >= 0, D > T` | `(1, 0)` | ValueError, `duplicate_lines` |
| P4 | `D >= 0, T >= 0, D <= T, T == 0` | `(0, 0)` | `0` |
| P5 | `D >= 0, T >= 0, D <= T, T > 0` | `(6, 100)` | `D * 100 // T` |

Five leaves, five paths, no infeasible combinations — the tree is a chain.

### 4. Finding 1 — P4's path condition has exactly one solution

```
D >= 0  and  T >= 0  and  D <= T  and  T == 0
```

T is pinned by the equality, and `D >= 0 and D <= 0` pins D. **The
empty-function branch is reachable by precisely one input out of an infinite
domain.**

This is the second time this shape has appeared — **US04's b3 was the first,
for the same reason.** Two of the project's five floored percentages have a
singleton guard, and in both the guard is the division-by-zero protection. That
makes it a property of the shape rather than a coincidence of one story.

The consequence US04 recorded holds again: equivalence partitioning normally
picks a representative and accepts the risk it is untypical, but a singleton
partition makes the test exhaustive over it and admits no boundary analysis,
because it has no interior. The branch also cannot be reached by accident in
production — a caller that miscounts cannot stumble into it; only a genuinely
empty function arrives.

### 5. Finding 2 — three guards make the fourth one's equality safe

b4 is `T == 0` where a defensive programmer writes `T <= 0`. Symbolically the
two are equivalent, because the path condition already contains `T >= 0`, which
makes `T < 0` unsatisfiable. `T <= 0 and T != 0` is an **infeasible path**.

**The equivalence is inherited, not intrinsic.** Delete b2:

| Input | `== 0` | `<= 0` |
|---|---|---|
| `(0, -5)` | divides to 0 | 0 — agree by luck |
| `(3, -5)` | divides to **−60** | 0 |

Python floors toward negative infinity, so a negative total yields a negative
percentage rather than an error — and `duplication` feeds a report, where a
negative figure is worse than a wrong positive one because no reader can
interpret it.

b3 carries its own weight: without it `(1, 0)` reaches b4 and reports **no
duplication** for a function with a duplicate line and no lines. Each guard
protects a different fault below it — the same structure US04 found, with one
more layer.

### 6. Finding 3 — 100 is returned iff `D == T` and `T > 0`

```
D * 100 // T == 100   <=>   D * 100 >= 100T   <=>   D >= T
```

and `D <= T` holds on P5 by b3, so `D == T`. **100 means every line of a
non-empty function is duplicated, and nothing else.**

That is what flooring buys. Under rounding, `D/T >= 0.995` would also report
100, so 198 duplicated lines of 199 would read as entirely duplicated.

### 7. Finding 4 — 0 is returned for a band of inputs that do contain duplication

```
D * 100 // T == 0   <=>   D * 100 < T   <=>   D <= (T - 1) // 100
```

So 0 covers more than one input whenever `T > 100`. **A 500-line function needs
five duplicated lines before the figure moves off zero**; four report as none.

The report cannot distinguish "no duplication" from "duplication below the
metric's resolution", and `rule_duplication` (US25) will compare that figure
against `duplicate_limit`, so the blindness reaches the findings. The honest
reading of a 0 is "below 1%" — the same conclusion US04 reached about its own
zero.

### 8. Finding 5 — the resolution is the function's length

D ranges over 0 to T inclusive and the map into 0–100 is monotone, so the
number of distinct figures a function of T lines can produce is

```
min(T + 1, 101)
```

A three-line function can report only **0, 33, 66 or 100** — nothing between 1%
and 32% exists for it. A 200-line function reaches all 101.

**Percentages of small denominators are coarse, and the report shows them to
the same precision as percentages of large ones.** A property of the measure
rather than a defect, worth stating because a reviewer comparing a 3-line
function's 33% against a 300-line function's 33% is comparing one line against
a hundred.

### 9. Finding 6 — scaling is exact, and provably so

```
(D * f) * 100 // (T * f) == D * 100 // T       for every integer f >= 1
```

**Proof.** Write `D * 100 = qT + r` with `0 <= r < T`. Then
`D * 100 * f = q(Tf) + rf` with `0 <= rf < Tf`, so `rf` is the remainder and
`q` the quotient. The factor cancels before the floor is taken. ∎

Same proof as US03 finding 5, and the same contrast with `classify_severity`'s
`limit + limit // 2`, where the floor is applied *before* the comparison and
the invariance survives only because no integer can occupy the gap. **Three
functions in this project floor after dividing and one floors before
comparing**, and only the latter needs its scaling checked exhaustively rather
than proved.

### 10. Concolic walk

Seeded with `(6, 100)` — six duplicated lines in a hundred, exactly the default
`duplicate_limit`.

| It. | Input | Path | Negated | Next |
|---|---|---|---|---|
| 1 | `(6, 100)` | P5 | `T > 0` | `(0, 0)` |
| 2 | `(0, 0)` | P4 | `D <= T` | `(1, 0)` |
| 3 | `(1, 0)` | P3 | `T >= 0` | `(0, -1)` |
| 4 | `(0, -1)` | P2 | `D >= 0` | `(-1, 100)` |
| 5 | `(-1, 100)` | P1 | none | — |

Five iterations, five paths, **100% path coverage with no backtracking.**

**The step that had no choice, for the second time in the project.** Iteration
1 negates `T > 0` and is handed `D >= 0 and T >= 0 and D <= T and T == 0`,
which has **exactly one model, `(0, 0)`.**

US04's iteration 2 was the first step in this project with a unique model, and
recorded that it was the clearest illustration of what a solver does — it
reports a model of a constraint system, and when the system pins the model
there is no room for the tool's taste. **This is the second, and it confirms
the pattern rather than the coincidence**: both are the division-by-zero guard
of a floored percentage. The seed is irrelevant to this step; `(1, 2)` or
`(4999, 5000)` produce the same `(0, 0)`.

**The step where the usual safeguard does not apply.** Iteration 2 negates
`D <= T` and must drop `T == 0`. A solver carrying it forward gets
`D >= 0 and T == 0 and D > T`, which is **satisfiable** — `(1, 0)` models it
too — and would produce a passing test on the same leaf. So the mistake is
available and invisible in the outcome, as in US04 and US03, rather than caught
by unsatisfiability as in US13.

Worse than US03's case: there the chosen witness violated the incorrect prefix,
so the data distinguished them. **Here `(1, 0)` satisfies both prefixes, so not
even the test data reveals which constraint it came from.** The only protection
is the derivation being written down, which is what this section is.

**What the walk does not reach.** Everything inside P5, which is where the
measurement lives — findings 3 to 6 are all within it. **Five iterations is
complete path coverage of a function whose behaviour path coverage cannot
see**, the same conclusion US03 and US04 reached.

### 11. Coverage

| Measure | Value |
|---|---|
| Paths in the tree | 5 |
| Paths tested | 5 |
| Infeasible paths found | **1** — `T <= 0 and T != 0`, unsatisfiable given b2 |
| Singleton partitions | **1** — P4, the second in the project |
| Negations with a unique model | **1** — iteration 1 |
| Negations whose wrong prefix is satisfiable *and* indistinguishable | **1** — iteration 2 |
| Guards proved load-bearing for the arithmetic | **2** — b2 and b3 |
| Distinct outputs for a function of T lines | `min(T + 1, 101)` |
| Branch outcomes | 8 of 8 |
| Statement coverage of `duplicate_block_score` | 100% |

---

## US15 — `core.complexity.function_length_rating(loc, limit)`

Written 10 December 2026, Sprint 3 day 3. Owner: Kasam (khm12), 8 points.

The fourth rating in this module, the first with four bands, and the project's
**third singleton partition — and the first that is a description rather than a
defence.**

### 1. The function, with branches labelled

```python
def function_length_rating(loc, limit):
    if loc < 0:                 # b1
        raise ValueError(...)
    if limit < 1:               # b2
        raise ValueError(...)
    if loc == 0:                # b3
        return LENGTH_SHORT
    if loc <= limit:            # b4
        return LENGTH_OK
    if loc <= 2 * limit:        # b5
        return LENGTH_LONG
    return LENGTH_VERY_LONG
```

### 2. Symbolic inputs and the tree

Two symbolic integers, **V** for `loc` and **L** for `limit`. Five decisions,
a chain, six leaves.

| Path | Path condition | Witness | Returns |
|---|---|---|---|
| P1 | `V < 0` | `(-1, 50)` | ValueError, `loc` |
| P2 | `V >= 0, L < 1` | `(10, 0)` | ValueError, `limit` |
| P3 | `V >= 0, L >= 1, V == 0` | `(0, 50)` | SHORT |
| P4 | `V > 0, L >= 1, V <= L` | `(50, 50)` | OK |
| P5 | `V > L, V <= 2L` | `(100, 50)` | LONG |
| P6 | `V > 2L` | `(101, 50)` | VERY_LONG |

No infeasible combinations.

### 3. Finding 1 — P3's path condition has exactly one solution

```
V >= 0  and  L >= 1  and  V == 0
```

The equality pins V and leaves L free. **Reachable by one value of the
measurement out of an infinite domain, for every valid limit.**

Third singleton in the project, and the first of a different kind:

| Story | Singleton | Why it is singular |
|---|---|---|
| US04 `comment_ratio_percent` | `(0, 0)` | two non-negative integers summing to zero |
| US17 `duplicate_block_score` | `(0, 0)` | two non-negative integers ordered and summing to zero |
| **US15** | **`V == 0`** | **the specification chose it** |

The first two are division-by-zero guards — the arithmetic forces them and the
partition happens to be a single point. **This one is a decision.** A band for
"suspiciously short" could have been `V <= 2` or `V < limit // 10`; it is
`V == 0` because a one-line function is a getter or a delegation, and a band
catching those would fire on good code.

So it is the only singleton in the project that could have been written
differently without being wrong.

### 4. Finding 2 — the guard order is what keeps SHORT reachable

b3 tests `V == 0`; b4 tests `V <= L`. Since `L >= 1` on every path reaching
either, **`V == 0` implies `V <= L`.** The two conditions overlap on exactly
one input, and the order decides which leaf claims it.

Reversed, P3 becomes unreachable: every empty body satisfies b4 first and
returns OK, and `LENGTH_SHORT` becomes a constant in the module's public names
that **no input can produce.** A dead-band defect — and invisible to any suite
that never passes 0, which is to say invisible to a suite written from "short,
medium, long".

Neither operator is wrong and neither guard is redundant. **The order is the
whole of the correctness**, and it is the second time in two stories that a
property of this module lives in the sequence rather than the conditions —
US13's cap operator was the first.

### 5. Finding 3 — no limit makes a band empty, unlike the severity bands

| Band | Inputs | Count |
|---|---|---|
| SHORT | `V == 0` | 1 |
| OK | `1 .. L` | L |
| LONG | `L+1 .. 2L` | L |
| VERY_LONG | `2L+1 ..` | unbounded |

Every count is at least 1 for every `L >= 1`, so **all four bands are populated
at every valid limit**, including `L = 1` where OK and LONG hold one value
each.

Contrast `classify_severity`, where MINOR is empty at limit 1 and MAJOR at 1
and 2 — the reason `MIN_SEVERITY_LIMIT` and `MIN_SOUND_LIMIT` exist at all.
The difference is entirely in the boundaries: `L` and `2L`, both exact
multiples, against `L + L // 2`, which truncates.

**Integer division in a boundary is what makes a band collapsible**, and this
story has none.

### 6. Finding 4 — it is `parameter_count_rating` with one input moved

For every `V >= 1` the two agree band for band — OK ↔ `RATING_OK`, LONG ↔
`RATING_MANY`, VERY_LONG ↔ `RATING_EXCESSIVE` — because b4 and b5 here are b3
and b4 there, unchanged. **The only input where they differ is `V == 0`**,
which is OK in US14 and SHORT here.

US14 has no SHORT band and does not need one: a function taking zero parameters
is ordinary, where a function with zero lines is a stub. **The same arithmetic
serves two measurements whose zero means different things** — the clearest case
in the project of a shape being reusable while its *edges* are not.

### 7. Finding 5 — scaling is exact, and needs no luck

`function_length_rating(V·f, L·f) == function_length_rating(V, L)` for every
integer `f >= 1`, because both boundaries are exact multiples of L and
`V <= L ⟺ Vf <= Lf`. No floor is taken anywhere, so no gap exists for an
integer to fall into.

**Third distinct behaviour under scaling in the project:**

| Function | Exact? | Why |
|---|---|---|
| `depth_from_indent` | yes | the floor comes *after* the division; the factor cancels |
| `classify_severity` | yes, **by luck** | the floor opens a gap no integer can occupy |
| `function_length_rating` | yes | **there is no floor** |

### 8. Concolic walk

Seeded with `(62, 50)` — a 62-line function against the default
`function_loc_limit`.

| It. | Input | Path | Negated | Next |
|---|---|---|---|---|
| 1 | `(62, 50)` | P5 | `V <= 2L` | `(101, 50)` |
| 2 | `(101, 50)` | P6 | `V > L` | `(50, 50)` |
| 3 | `(50, 50)` | P4 | `V != 0` | `(0, 50)` |
| 4 | `(0, 50)` | P3 | `L >= 1` | `(0, 0)` |
| 5 | `(0, 0)` | P2 | `V >= 0` | `(-1, 50)` |
| 6 | `(-1, 50)` | P1 | none | — |

Six iterations, six paths, **100% path coverage with no backtracking.**

**The step whose model was forced.** Iteration 3 negates `V != 0` and hands the
solver `V >= 0 and L >= 1 and V == 0`. **V is pinned at 0.**

Fourth step in the project with a unique model for the measurement, after
US04's `(0, 0)`, US17's `(0, 0)` and US23's `R = 0` — and the third where the
forced value is zero. The pattern is worth naming: **a zero is the only value a
guard can single out without naming a threshold.** Every singleton partition in
the project is `x == 0` under some reading.

L is left free and the walk keeps the seed's 50. That is the right choice and
worth saying why: a solver also minimising L would return `(0, 1)`, a valid
model and a worse test, because `L = 1` is where the bands are narrowest and a
reader would wonder whether SHORT were an artefact of the limit rather than of
the length.

**The negation that would be refused, and is not a finding.** Selecting b4 for
FALSE *on the path where b3 was TRUE* gives `V == 0 and V > L` with `L >= 1` —
unsatisfiable. The walk never asks, because b4 is not evaluated on that path at
all.

That is the difference between an infeasible *path condition* and an
unevaluated *branch*, and it is easy to conflate. **US13's refused negation was
genuinely contradictory; this one is ordinary early-return behaviour**, and a
walk reporting it as infeasibility would be overclaiming.

### 9. Coverage

| Measure | Value |
|---|---|
| Paths in the tree | 6 |
| Paths tested | 6 |
| Infeasible paths | 0 |
| Singleton partitions | **1** — the project's third, and the first by choice |
| Correctness living in statement order | **1** — b3 before b4 |
| Bands empty at any valid limit | **0**, unlike `classify_severity` |
| Negations with a unique model | **1** — iteration 3 |
| Branch outcomes | 10 of 10 |
| Statement coverage of `function_length_rating` | 100% |

## US18 — `core.complexity.complexity_rating(cc, max_depth, param_count, complexity_limit, nesting_limit, param_limit)`

Written 15 December 2026, Sprint 3 day 6. Owner: Kasam (khm12), 8 points.

**The first graded function in the project that calls nothing.** Every
white-box analysis since US19 has been inter-procedural by inlining, because
every rule delegates its severity to `classify_severity`. This one compares six
integers and counts.

### 1. The function, with branches labelled

```python
def complexity_rating(cc, max_depth, param_count,
                      complexity_limit, nesting_limit, param_limit):
    for name, value in (("cc", cc), ("max_depth", max_depth),
                        ("param_count", param_count)):
        if value < 0: raise ValueError(...)          # b1, b2, b3
    for name, value in (("complexity_limit", complexity_limit),
                        ("nesting_limit", nesting_limit),
                        ("param_limit", param_limit)):
        if value < 1: raise ValueError(...)          # b4, b5, b6
    over = 0
    if cc > complexity_limit:    over += 1           # b7
    if max_depth > nesting_limit: over += 1          # b8
    if param_count > param_limit: over += 1          # b9
    if over == 0: return COMPLEXITY_OK               # b10
    if over == 1: return COMPLEXITY_COMPLEX          # b11
    return COMPLEXITY_SEVERE
```

### 2. Symbolic inputs

Six symbolic integers, all of which appear in path conditions: C, D, P for the
measurements and L1, L2, L3 for their limits. No derived state and no callee.

### 3. The tree

| Path | Condition | Witness | Returns |
|---|---|---|---|
| P1 | `C < 0` | `(-1,2,3,10,3,4)` | ValueError, `cc` |
| P2 | `C>=0, D<0` | `(5,-1,3,10,3,4)` | ValueError, `max_depth` |
| P3 | `C,D>=0, P<0` | `(5,2,-1,10,3,4)` | ValueError, `param_count` |
| P4 | valid, `L1<1` | `(5,2,3,0,3,4)` | ValueError, `complexity_limit` |
| P5 | …`L2<1` | `(5,2,3,10,0,4)` | ValueError, `nesting_limit` |
| P6 | …`L3<1` | `(5,2,3,10,3,0)` | ValueError, `param_limit` |
| P7 | `C<=L1, D<=L2, P<=L3` | `(5,2,3,10,3,4)` | OK |
| P8 | `C>L1, D<=L2, P<=L3` | `(11,2,3,10,3,4)` | COMPLEX |
| P9 | `C<=L1, D>L2, P<=L3` | `(5,4,3,10,3,4)` | COMPLEX |
| P10 | `C<=L1, D<=L2, P>L3` | `(5,2,5,10,3,4)` | COMPLEX |
| P11 | `C>L1, D>L2, P<=L3` | `(11,4,3,10,3,4)` | SEVERE |
| P12 | `C>L1, D<=L2, P>L3` | `(11,2,5,10,3,4)` | SEVERE |
| P13 | `C<=L1, D>L2, P>L3` | `(5,4,5,10,3,4)` | SEVERE |
| P14 | `C>L1, D>L2, P>L3` | `(11,4,5,10,3,4)` | SEVERE |

**Fourteen leaves, fourteen feasible.**

### 4. Finding 1 — the first function in eleven stories with no infeasible path

Every suite from US19 onward carried a table of dead leaves, because every rule
inlines `classify_severity` and three of that function's branches restate
guards the caller has already made. The pattern held so consistently that
US24's write-up inherited the table wholesale.

This function calls nothing, and the consequence is not a smaller tree — fourteen
leaves is the largest in this module — but a **completely live** one. That
isolates where the project's dead code comes from: **infeasibility in this
codebase is produced by delegation, not by branching.** Eleven stories of
inlined analysis support the claim and this one is the control case.

### 5. Finding 2 — eight path conditions, three outputs

| Verdict | Paths | Combinations |
|---|---|---|
| OK | 1 | nothing over |
| COMPLEX | 3 | any one over |
| SEVERE | 4 | any two, or all three |

SEVERE covers half the lattice. A reader seeing it learns that at least two of
three measurements are over and nothing else — not which two, not by how much.
**The path condition carries the information; the return value does not.**

`over == 2` and `over == 3` reach the same leaf by different path conditions
and no caller can recover the difference. If a later story needs it, the fix is
a count rather than a word, and the table above is where the cost of that
change is already written down.

### 6. Finding 3 — the verdict is invariant under scaling, proved in one line

For any integer k ≥ 1, `C > L1` if and only if `k·C > k·L1`, because
multiplication by a positive integer preserves the order. The same holds for
the other two comparisons, so the three over-flags — and the verdict — are
unchanged by scaling every argument.

The black-box suite samples this over 400 random inputs at three factors; the
symbolic argument settles it **for every k ≥ 1 and every input**, which no
finite number of trials can do. It is the clearest case in the project where
the symbolic analysis is not merely confirmatory.

The bound `k ≥ 1` matters: at k = 0 every argument becomes 0, the limit
validations fail at P4, and the scaled call raises rather than agreeing. The
random suite could not have sampled that, because it only ever scales upward.

### 7. Finding 4 — the limits cannot check their own meaning

C, D and P are interchangeable in the verdict: P8, P9 and P10 are identical
under permutation. The limits are each bound to one measurement, but the
validations P4, P5 and P6 are identical in shape and differ only in the name in
the message.

So a caller that transposed two limits would be told nothing.
`complexity_rating(5, 4, 3, 10, 3, 4)` is COMPLEX and
`complexity_rating(5, 4, 3, 10, 4, 3)` — nesting and parameter limits swapped —
is OK. `review_file` is the only caller and **nothing in this function could
detect the transposition**; six integers cannot check their own meaning. That is
why US37's suite checks the wiring from the caller's end, by raising one limit
and watching one issue disappear.

### 8. Finding 5 — the loops have a constant trip count, so `k` does not apply

Both validation loops iterate over a literal tuple of three pairs. The trip
count is 3 for every input, so they unroll exactly and the tree above is
complete rather than bounded.

| Story | Loop bound | Why |
|---|---|---|
| US02 `count_leading_spaces` | k = 2 needed | characters, input-dependent |
| US08 `count_parameters` | k = 2 needed | commas, input-dependent |
| US33 `serialise_report` | k = 2 enough | records and issues, independent |
| US09 `scan_file` | k = 2 needed twice | lines, and ordering matters |
| US36a `save_review` | k = 2 enough | lines, independent |
| US18 `complexity_rating` | **no bound** | literal tuple, trip count 3 |

A convention justified differently six times is a convention being thought
about rather than applied, which was the point of writing it down at US02.

### 9. The concolic walk

Seeded with `(14, 5, 3, 10, 3, 4)` — a moderately tangled function against the
defaults.

| It. | Input | Path | Negated | Next |
|---|---|---|---|---|
| 1 | `(14,5,3,…)` | P11 | `P > L3` | `(14,5,5,…)` |
| 2 | `(14,5,5,…)` | P14 | `D > L2` | `(14,3,5,…)` |
| 3 | `(14,3,5,…)` | P12 | `P > L3` | `(14,3,3,…)` |
| 4 | `(14,3,3,…)` | P8 | `C > L1` | `(10,3,3,…)` |
| 5 | `(10,3,3,…)` | P7 | `P > L3` | `(10,3,5,…)` |
| 6 | `(10,3,5,…)` | P10 | `D > L2` | `(10,5,5,…)` |
| 7 | `(10,5,5,…)` | P13 | `P > L3` | `(10,5,3,…)` |
| 8 | `(10,5,3,…)` | P9 | `L3 >= 1` | the validations |
| 9–14 | the six guards | P6→P1 | — | — |

**The walk is a Gray code.** Iterations 1 to 8 visit all eight combinations of
the over-flags and each step flips exactly one bit:

    TTF  TTT  TFT  TFF  FFF  FFT  FTT  FTF

That is not arranged; it falls out of the procedure. The three conditions are
independent, so negating the most recently decided one changes one flag and
leaves the others where the previous input put them. Eight combinations cost
eight iterations, nothing is visited twice and nothing is backtracked:
**concolic execution enumerates the hypercube optimally without being told that
is what it is doing.**

Contrast `rule_line_length`, whose inlined tree is a *chain* — each severity
band reachable only by failing the one before — explored in six steps down a
line. Same technique, same cost per step, completely different shape. **The
shape of the walk is the shape of the program**, and this is the first story
where that shape is a cube.

### 10. Finding 6 — the first walk that cannot be spoiled by its seed

US21, US23 and US24 all reported seed-dependence: seeded with a small limit,
the walk finds some severity bands infeasible, terminates early, and truthfully
reports complete coverage of a smaller program. US24 concluded that three
stories with the same finding made it a property of `classify_severity`.

Here **no seed can do that.** Each over-flag is one comparison between two free
integers, so both outcomes are satisfiable at every limit including 1, and all
fourteen paths are reachable from any valid seed.

The same cause gives the opposite conclusion, and it reduces to one sentence:
**a band can be empty; a threshold cannot.** Severity bands are arithmetic in
the limit — `limit + limit // 2` truncates — and can vanish. This function has
no bands.

### 11. Coverage

| Measure | Value |
|---|---|
| Decisions | 11 |
| Loops | 2, trip count constant at 3 — **no bound needed** |
| Feasible paths | **14 of 14** |
| Dead branches found | **0** — the first such function in eleven stories |
| Refused negations | **0** |
| Concolic iterations | 14, **no backtracking** |
| Seed-dependent coverage | **none** — the first walk of which that is true |
| Black-box tests | 30 |
| White-box tests | 38 |
| Statement coverage of `core/complexity.py` | 100% |

## US16 — `core.complexity.maintainability_index(cc, loc, comment_ratio_percent)`

Written 20 December 2026, after the Sprint 3 close. Owner: Kasam (khm12),
8 points.

**Reinstated from the product backlog**, as Kasam's ninth function.
`FunctionRecord.maintainability` has carried the field since Sprint 0.

### 1. The function, with branches labelled

```python
def maintainability_index(cc, loc, comment_ratio_percent):
    for name, value in (("cc", cc), ("loc", loc), ("comment_ratio_percent", …)):
        if value < 0: raise ValueError(...)          # b1, b2, b3
    if comment_ratio_percent > 100: raise ValueError(...)   # b4
    index = 100 - 2*cc - loc // 5 + comment_ratio_percent // 2
    if index > 100: return 100                       # b5
    if index < 0:   return 0                         # b6
    return index
```

**The first function in this module that weighs rather than counts.** Every
other one answers a single question about a single measurement; this trades
three against each other, with the trade in the coefficients where a reader can
see it.

### 2. Symbolic inputs and the tree

Three symbolic integers — C, N, R — and `I = 100 - 2C - N//5 + R//2`.

| Path | Condition | Witness | Returns |
|---|---|---|---|
| P1 | `C < 0` | `(-1, 10, 10)` | ValueError, cc |
| P2 | `C >= 0, N < 0` | `(5, -1, 10)` | ValueError, loc |
| P3 | `C,N >= 0, R < 0` | `(5, 10, -1)` | ValueError, ratio |
| P4 | valid, `R > 100` | `(5, 10, 101)` | ValueError, ratio |
| P5 | valid, `I > 100` | `(1, 5, 20)` | 100 |
| P6 | valid, `I < 0` | `(60, 200, 0)` | 0 |
| P7 | valid, `0 <= I <= 100` | `(5, 50, 20)` | 90 |

**Seven leaves, seven feasible.** No callee, so nothing is dead.

The validation loop iterates over a literal tuple of three pairs, so its trip
count is constant at 3 and no bound has to be chosen — the second function in
this module with that property, after US18. The project's `k = 2` convention
has now been met nine times and genuinely not applied twice, both in
`core/complexity.py`.

### 3. Finding 1 — the clamps are reachable from disjoint regions of very different size

P5 needs `R//2 > 2C + N//5`, and the credit is capped at 50, so

    2C + N//5 < 50   =>   C <= 24

**A function with 25 or more decision points can never be clamped high**,
however well documented. At exactly 25 with no length and full documentation
the raw value is exactly 100, which takes neither clamp.

P6 needs `2C + N//5 - R//2 > 100`, which has no upper bound in C or N at all.

| Leaf | Requires | Smallest witness |
|---|---|---|
| P5 | `2C + N//5 < R//2 <= 50` | `(0, 0, 2)` — raw 101 |
| P6 | `2C + N//5 > 100 + R//2` | `(51, 0, 0)` — raw -2 |

So the high clamp sits in a bounded corner and the low clamp in an unbounded
one. **The asymmetry is the formula's opinion made arithmetic**: documentation
earns at most 50 points, complexity costs without limit. That is the single
view this function holds, and it is why it is a story rather than a line of
arithmetic in a report.

### 4. Finding 2 — the collapse is measurable, and it bounds what the index can detect

Over `C` in 0..60, `N` in 0..400 and `R` in 0..100 there are **2,470,561
inputs and 101 possible outputs**. Two mechanisms do it: the clamps, which map
unbounded regions onto 0 and 100, and the two floors.

`N//5` makes five consecutive lengths indistinguishable; `R//2` makes two
consecutive ratios indistinguishable. So:

- the smallest change in `loc` that can move the index is **5 lines**;
- the smallest change in the comment ratio is **2 percentage points**;
- the smallest change in `cc` is **1 decision**, and it always moves it by 2.

**That is a statement about what the measure cannot see**, and it belongs
beside any report that quotes the index. A reader comparing two functions whose
lengths differ by four lines learns nothing from this number, and the function
is right not to pretend otherwise.

### 5. Finding 3 — monotonicity is proved, not sampled

`I` is linear in each argument with coefficients −2, −1/5 and +1/2, and both
clamps are monotone, so the composition is monotone in each argument. That is
the whole proof and it covers every input.

The random suite samples it over ranges; the argument settles it. Second
function in the project where the symbolic analysis proves what the random
suite samples, after US18's scale invariance — and both are properties **a
reader assumes without being told.** An index not monotone in complexity would
be worse than no index: actively misleading in the one comparison people make
with it.

### 6. The concolic walk

Seeded with `(5, 50, 20)` — a moderately complex fifty-line function a fifth
documented.

| It. | Input | Path | Negated | Next |
|---|---|---|---|---|
| 1 | `(5, 50, 20)` | P7 | `0 <= I` | `(60, 200, 0)` |
| 2 | `(60, 200, 0)` | P6 | `I > 100` is false | `(1, 5, 20)` |
| 3 | `(1, 5, 20)` | P5 | `R <= 100` | `(1, 5, 101)` |
| 4 | `(1, 5, 101)` | P4 | `R >= 0` | `(1, 5, -1)` |
| 5 | `(1, 5, -1)` | P3 | `N >= 0` | `(1, -1, 20)` |
| 6 | `(1, -1, 20)` | P2 | `C >= 0` | `(-1, 5, 20)` |
| 7 | `(-1, 5, 20)` | P1 | none | — |

Seven iterations, seven paths, no backtracking, no refused negation.

**The chain is the same shape as US06's and the steps cost differently.** In a
rule's chain, negating a decision means taking the other side of a comparison.
Here the three leaves that matter are regions of one linear expression, so
negating means finding inputs that make `100 − 2C − N//5 + R//2` cross a
boundary — arithmetic rather than a flipped flag. Three shapes of walk in the
project, and this is a fourth *kind of step* within one of them.

**Six of the seven steps were mechanical and one needed a solver.** Iterations
3 to 7 unwind the guards in the inside-out order every walk here has shown.
That ratio is the honest summary of what the technique costs on a function with
one expression and four guards, and it is the argument for applying it per
story rather than per function: the fifth function of a shape tells you nothing
the first did not.

**No negation asked for a non-integer**, and the reason is that both floors are
applied to *inputs* rather than to the result. Every boundary is therefore
crossed by some integer input. A formula flooring its result instead would have
regions no integer input could reach, and the walk would have refused.

### 7. Finding 4 — nothing calls it

`review_file` completes six fields per record and `maintainability` is not one
of them, so **US16 is unreachable from `main`** — a dead function rather than a
dead branch. The same holds for US06 and US32. See US06 §7.

### 8. Coverage

| Measure | Value |
|---|---|
| Decisions | 6 |
| Loops | 1, trip count constant at 3 — **no bound needed** |
| Feasible paths | **7 of 7** |
| Dead branches found | 0 |
| Refused negations | 0 |
| Input space to output space | 2,470,561 → **101** |
| Smallest detectable change | 1 decision, 5 lines, 2 percentage points |
| Concolic iterations | 7, no backtracking |
| Callers in the runtime | **0** |
| Black-box tests | 29 |
| White-box tests | 40 |
| Statement coverage of `core/complexity.py` | 100% |

**This completes Kasam's nine functions**: US10, US12, US13, US14, US15, US17,
US18, US20 and US16.
