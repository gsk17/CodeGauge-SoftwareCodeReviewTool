# Symbolic Execution and Concolic Testing — hcg22 (Harshita)

Member M4, scoring, history and persistence. One section per function, US28 to US36.
Method follows [WORKED-EXAMPLE.md](WORKED-EXAMPLE.md).

---

## US28 — `core.scoring.weighted_penalty(severity, ...)`

### 1. The function, with branches labelled

```python
def weighted_penalty(severity, critical_w, major_w, minor_w, info_w):
    weights = (...)                          # four (name, weight) pairs
    for name, weight in weights:             # loop, bounded at 4
        if weight < 0:                       # b1, once per iteration
            raise ValueError(...)
    if severity == CRITICAL:                 # b2
        return critical_w
    if severity == MAJOR:                    # b3
        return major_w
    if severity == MINOR:                    # b4
        return minor_w
    if severity == INFO:                     # b5
        return info_w
    raise ValueError(...)                    # b6 (implicit else)
```

### 2. Symbolic inputs

`S` is a symbolic string; `Wc, Wm, Wn, Wi` are symbolic integers. The function has a
**mixed domain**: the guard loop produces linear integer constraints, while the severity
comparisons produce string equalities. The two parts are independent — the guard runs to
completion before any comparison — so the tree is the guard chain followed by the
comparison chain.

### 3. Symbolic execution tree

```
    PC: true
    [b1 @ 1..4]  any of Wc, Wm, Wn, Wi < 0 ?
      |
      +-- P1  PC: Wc < 0                            -> ValueError
      +-- P2  PC: Wc>=0 and Wm<0                    -> ValueError
      +-- P3  PC: Wc,Wm>=0 and Wn<0                 -> ValueError
      +-- P4  PC: Wc,Wm,Wn>=0 and Wi<0              -> ValueError
      |
      +-- all four >= 0
            [b2] S = "CRITICAL" ?   true -> P5  return Wc
            [b3] S = "MAJOR"    ?   true -> P6  return Wm
            [b4] S = "MINOR"    ?   true -> P7  return Wn
            [b5] S = "INFO"     ?   true -> P8  return Wi
                                    else -> P9  ValueError
```

Nine leaves: four guard failures and five comparison outcomes.

### 4. Path conditions and solved witnesses

| Path | Path condition | Witness | Result |
|---|---|---|---|
| P1 | `Wc < 0` | `("CRITICAL", -1, 8, 3, 1)` | `ValueError` |
| P2 | `Wc >= 0 and Wm < 0` | `("MAJOR", 15, -1, 3, 1)` | `ValueError` |
| P3 | `Wc, Wm >= 0 and Wn < 0` | `("MINOR", 15, 8, -1, 1)` | `ValueError` |
| P4 | `Wc, Wm, Wn >= 0 and Wi < 0` | `("INFO", 15, 8, 3, -1)` | `ValueError` |
| P5 | all `>= 0` and `S = "CRITICAL"` | `("CRITICAL", 15, 8, 3, 1)` | `15` |
| P6 | all `>= 0`, `S != "CRITICAL"`, `S = "MAJOR"` | `("MAJOR", 15, 8, 3, 1)` | `8` |
| P7 | `… and S = "MINOR"` | `("MINOR", 15, 8, 3, 1)` | `3` |
| P8 | `… and S = "INFO"` | `("INFO", 15, 8, 3, 1)` | `1` |
| P9 | all `>= 0`, `S` matches none of the four | `("WARNING", 15, 8, 3, 1)` | `ValueError` |

**Working for P4.** The guard constraints are independent, so the witness sets the first
three weights to any non-negative value and `Wi` negative. Non-zero values are chosen for
the first three to prove the loop passed over them rather than exiting on the first entry
it checked.

**Working for P9.** The condition is a conjunction of four disequalities over a string:
`S != "CRITICAL" and S != "MAJOR" and S != "MINOR" and S != "INFO"`. Any string outside
that set satisfies it. `"WARNING"` is chosen as a plausible near-miss; `"critical"` is
also tested in the black-box package, because the comparison is case-sensitive and a
caller lower-casing a severity name would land silently on this error path rather than on
P5.

**A note on the domain.** Unlike the integer-valued functions elsewhere in the project,
the comparison chain tests string equality, so negating a branch fixes `S` to the next
literal rather than solving an inequality. The frontier is an enumeration of five cases
rather than a search over a range — which is why the concolic sequence below terminates in
exactly as many iterations as there are comparisons.

### 5. Concolic execution

Seeded with `("CRITICAL", 15, 8, 3, 1)`:

| It. | Input severity | Path | Branch negated | Next input |
|---|---|---|---|---|
| 1 | `"CRITICAL"` | P5 → 15 | `S = "CRITICAL"` | `"MAJOR"` |
| 2 | `"MAJOR"` | P6 → 8 | `S = "MAJOR"` | `"MINOR"` |
| 3 | `"MINOR"` | P7 → 3 | `S = "MINOR"` | `"INFO"` |
| 4 | `"INFO"` | P8 → 1 | `S = "INFO"` | `"WARNING"` |
| 5 | `"WARNING"` | P9 → ValueError | comparison frontier empty; backtrack into the guard | `Wc = -1` |
| 6 | `"CRITICAL", Wc = -1` | P1 → ValueError | continue backtracking through `Wm, Wn, Wi` | — |

Six iterations reach every comparison leaf and the first guard leaf; continuing the
backtrack through the remaining three guard positions reaches all nine paths.

### 6. Resulting test cases

`hcg22/test/whitebox/symbolic_execution/test_weighted_penalty.py` and
`.../concolic_testing/test_weighted_penalty.py`.

### 7. Coverage

| Measure | Value |
|---|---|
| Paths in the tree | 9 |
| Paths tested | 9 |
| Infeasible paths | 0 |
| Statement coverage of `weighted_penalty` | 100% |

---

## US30 — `core.scoring.grade_band(score)`

### 1. The function, with branches labelled

```python
def grade_band(score):
    if score < 0:            # b1
        raise ValueError(...)
    if score > 100:          # b2
        raise ValueError(...)
    if score >= 85:          # b3
        return "A"
    if score >= 70:          # b4
        return "B"
    if score >= 60:          # b5
        return "C"
    if score >= 50:          # b6
        return "D"
    return "F"               # b7 (implicit else)
```

### 2. Symbolic inputs

One symbolic integer, `S`. Every decision compares `S` against a literal
constant, so each path condition is a conjunction of linear constraints in a
single variable and solves by inspection. There are no loops, so the tree is
finite and complete — no bounding is needed.

### 3. Symbolic execution tree

```
          PC: true
          [b1] S < 0 ?
         /               true /              \ false
       /                P1: ValueError      PC: S >= 0
PC: S < 0           [b2] S > 100 ?
                   /                           true /                \ false
                 /                          P2: ValueError         PC: 0 <= S <= 100
                               [b3] S >= 85 ?
                              /                                      true /                \ false
                            /                                        P3: "A"            [b4] S >= 70 ?
                                        /                                                true /                \ false
                                      /                                                  P4: "B"            [b5] S >= 60 ?
                                                  /                                                          true /                \ false
                                                /                                                            P5: "C"            [b6] S >= 50 ?
                                                            /                                                                  true /              \ false
                                                          /                                                                    P6: "D"            P7: "F"
```

Seven leaves, seven paths.

### 4. Path conditions and solved witnesses

| Path | Path condition | Witness | Returns |
|---|---|---|---|
| P1 | `S < 0` | `-1` | `ValueError` |
| P2 | `S >= 0 and S > 100` | `101` | `ValueError` |
| P3 | `0 <= S <= 100 and S >= 85` | `85` | `"A"` |
| P4 | `… and S < 85 and S >= 70` | `70` | `"B"` |
| P5 | `… and S < 70 and S >= 60` | `60` | `"C"` |
| P6 | `… and S < 60 and S >= 50` | `50` | `"D"` |
| P7 | `… and S < 50` | `49` | `"F"` |

**How the witnesses were chosen.** Each path condition for P3 to P7 is a
half-open interval closed at its lower end, so solving for the *minimum*
satisfying integer lands exactly on the threshold. That is deliberate: a
witness at the interior of a band, say 92 for `"A"`, discharges the path
condition but would survive an off-by-one in the comparison. A witness at 85
would not.

**Working for P5.** The conjunction is `S >= 0`, `S <= 100`, `S < 85`,
`S < 70`, `S >= 60`. The constraints `S >= 0` and `S < 85` are implied by the
others, so the feasible set reduces to `S in {60, …, 69}`. The minimum, 60, is
taken as the witness; 69 is used in the black-box tests as the matching upper
boundary.

### 4a. What the analysis proves

Collect the seven path conditions and they partition the closed interval 0..100
into five intervals with **no gap and no overlap**:

```
[85,100]   [70,84]   [60,69]   [50,59]   [0,49]
   A          B         C         D         F
```

That is a derivation, not a sample, and it establishes two properties that no
finite set of example inputs could:

- **Totality.** Every integer in 0..100 satisfies exactly one path condition, so
  the function always returns and never falls through. The implicit else at b7
  is reachable and is the only path with no explicit guard of its own.
- **Monotonicity.** The five intervals are ordered and contiguous, so a higher
  score can never reach a worse grade than a lower one. The random-based
  black-box test asserts this by sampling pairs; the path conditions *prove* it.

Monotonicity is the property most at risk in a banding function. An if-chain
with one threshold written the wrong way round — `score > 85` instead of
`score >= 85`, or the bands tested worst-first — passes most single-point tests
and still misbands a value. Deriving the intervals is what rules it out.

**No infeasible paths.** Each path condition is a non-empty interval of
integers, and the witness column names a member of each.

### 5. Concolic execution

Seeded with `S = 100`, the top of the domain:

| It. | Input | Path | Collected PC | Branch negated | Next input |
|---|---|---|---|---|---|
| 1 | `100` | P3 → `"A"` | `S>=0, S<=100, S>=85` | `S >= 85` → `S < 85` | `84` |
| 2 | `84` | P4 → `"B"` | `… S<85, S>=70` | `S >= 70` → `S < 70` | `69` |
| 3 | `69` | P5 → `"C"` | `… S<70, S>=60` | `S >= 60` → `S < 60` | `59` |
| 4 | `59` | P6 → `"D"` | `… S<60, S>=50` | `S >= 50` → `S < 50` | `49` |
| 5 | `49` | P7 → `"F"` | `… S<50` | backtrack b2: `S <= 100` → `S > 100` | `101` |
| 6 | `101` | P2 | `S>=0, S>100` | backtrack b1: `S >= 0` → `S < 0` | `-1` |
| 7 | `-1` | P1 | `S < 0` | none left | — |

Seven iterations, seven paths, **100% path coverage**.

**The solver always returns a threshold.** Negating `S >= 85` gives `S < 85`
conjoined with everything already collected, and the solver returns the largest
satisfying integer — 84. Every input after the seed is therefore a boundary
value, so concolic execution rediscovers *mechanically* the same values that
boundary value analysis picks by hand in
`hcg22/test/blackbox/equivalence_partitioning/`. Two independently derived test
sets agreeing on the same seven inputs is the most useful result here: it is
evidence that the black-box boundaries were chosen correctly, arrived at
without reference to them.

**Negation order is a property of the seed, not the function.** Because the
grade chain is ordered best-first and each negation pushes the score below the
previous threshold, the walk descends A, B, C, D, F and only then backtracks to
the two guards. A seed of `S = 0` would walk the same tree in the opposite
order and find the same seven paths.

### 6. Resulting test cases

| File | Contents |
|---|---|
| `hcg22/test/whitebox/branch_coverage/test_grade_band.py` | one test per leaf, with the outcome table |
| `hcg22/test/whitebox/symbolic_execution/test_grade_band.py` | one test per path condition, plus the partition proof |
| `hcg22/test/whitebox/concolic_testing/test_grade_band.py` | the seven iterations in generated order |

### 7. Coverage

| Measure | Value |
|---|---|
| Paths in the tree | 7 |
| Paths tested | 7 |
| Infeasible paths | 0 |
| Branch outcomes | 13 of 13 |
| Statement coverage of `grade_band` | 100% |

---

## US29 — `core.scoring.score_from_issues(critical, major, minor, info)`

### 1. The function, with branches labelled

```python
def score_from_issues(critical, major, minor, info):
    for name, value in counts:         # L   fixed four iterations
        if value < 0:                  # b1
            raise ValueError(...)
    penalty = 15*critical + 8*major + 3*minor + 1*info
    score = 100 - penalty
    if critical >= 3:                  # b2  the cap applies at all
        if score > 40:                 # b3  and only then lowers the score
            score = 40
    if score < 0:                      # b4  the floor
        score = 0
    return score
```

### 2. Symbolic inputs

`C`, `M`, `N`, `I`, symbolic integers. The validation loop runs a fixed four
times — the count comes from the signature, not from the data — so unlike US12
and US02 no bounding is required and the tree is complete.

Writing `P = 15C + 8M + 3N + I` for the penalty and `R = 100 - P` for the raw
score, every constraint is linear in the four variables.

### 3. Symbolic execution tree

```
        validation loop, four iterations
    C<0 ──true──> P1: ValueError
     │false
    M<0 ──true──> P2: ValueError
     │false
    N<0 ──true──> P3: ValueError
     │false
    I<0 ──true──> P4: ValueError
     │false
   R = 100 - P
    [b2] C >= 3 ?
    /            \
true/              \false
   /                \
[b3] R > 40 ?      [b4] R < 0 ?
 /        \          /       \
true     false   true       false
 │         │       │          │
score=40  [b4]   P8: 0     P9: R
 │       R < 0 ?
[b4]      /    \
R<40?  true   false
 │      │       │
 │    P6: 0   P7: R
P5: 40
```

Nine leaves, nine paths.

### 4. Path conditions and solved witnesses

| Path | Path condition | Witness | R | Returns |
|---|---|---|---|---|
| P1 | `C < 0` | `(-1,0,0,0)` | — | `ValueError` |
| P2 | `C >= 0, M < 0` | `(0,-1,0,0)` | — | `ValueError` |
| P3 | `C,M >= 0, N < 0` | `(0,0,-1,0)` | — | `ValueError` |
| P4 | `C,M,N >= 0, I < 0` | `(0,0,0,-1)` | — | `ValueError` |
| P5 | all `>= 0`, `C >= 3`, `R > 40` | `(3,0,0,0)` | 55 | `40` |
| P6 | all `>= 0`, `C >= 3`, `R <= 40`, `R < 0` | `(10,0,0,0)` | −50 | `0` |
| P7 | all `>= 0`, `C >= 3`, `0 <= R <= 40` | `(5,0,0,0)` | 25 | `R` |
| P8 | all `>= 0`, `C < 3`, `R < 0` | `(0,13,0,0)` | −4 | `0` |
| P9 | all `>= 0`, `C < 3`, `R >= 0` | `(0,0,1,0)` | 97 | `R` |

**P1 to P4 are distinct for a structural reason.** Validation is a complete
pass over all four counts before any arithmetic happens, so a negative value in
the fourth position is rejected only after the first three have passed. Fusing
validation into the penalty sum would collapse these four paths into one and
lose the guarantee that *every* count is checked.

**Working for P7.** The conjunction is all counts `>= 0`, `C >= 3`, `R <= 40`,
`R >= 0`. Fixing `M = N = I = 0` leaves `R = 100 - 15C`, so `R <= 40` requires
`C >= 4` and `R >= 0` requires `C <= 6`. The feasible set is `C in {4, 5, 6}`;
`C = 5` is taken, with `C = 4` used separately below because it sits exactly on
the P5/P7 boundary.

### 4a. Finding 1 — the floor is unreachable once the cap has fired

On P5 the score is **assigned** 40 before b4 is evaluated, and 40 is not below
zero. So the sub-path "cap fires, then floor fires" requires:

```
score = 40   and   score < 0        unsatisfiable
```

The tree therefore has nine leaves rather than ten, and the missing one is a
genuine infeasible path rather than an untested one. It is reported as such in
the coverage table.

### 4b. Finding 2 — the cap can only ever fire at exactly three critical issues

This is the result worth having, and it is not visible from reading the code.

P5 requires both `C >= 3` and `R > 40`. Substituting `R`:

```
100 - 15C - (8M + 3N + I) > 40
15C + (8M + 3N + I) < 60
```

With `C >= 3`:  `45 + (8M + 3N + I) < 60`,  so  `8M + 3N + I < 15`.
With `C >= 4`:  `60 + (8M + 3N + I) < 60`,  so  `8M + 3N + I < 0` — and all
three counts are non-negative on this path, so this is **unsatisfiable**.

**Therefore P5 requires `C == 3` exactly**, together with the other three
severities contributing fewer than 15 penalty points.

The cause is arithmetic rather than intentional. Four critical issues cost
`4 × 15 = 60`, which puts the raw score at exactly **40 — the cap value
itself**. Above three criticals, the weighted penalty has already done
everything the cap was designed to do.

**So the cap is very nearly vestigial.** It changes the answer only for a file
with exactly three critical issues and little else: `(3,0,0,0)` through
`(3,0,0,14)`, `(3,1,0,0)` through `(3,1,0,6)`, `(3,0,1,0)` through
`(3,0,4,2)`, and a handful of similar combinations. For every other input in
the domain, the weights and the floor alone produce the same number.

This is a finding about the **specification**, not the implementation. The
implementation satisfies the spec exactly; the spec contains a rule that fires
on one value of one argument. Whether that rule is worth having is a question
for the sprint review, and it is recorded in the README's known limitations.

It is also the second time symbolic execution has found that a project rule is
narrower than it looks — the first was the INFO band being unreachable through
any `rule_*` function. Both were invisible to the black-box tests, which assert
only that the cap holds the score at or below 40 when `critical >= 3`; that
assertion passes whether the cap is doing the work or the weights are.

### 5. Concolic execution

Seeded with `(0, 0, 0, 0)` — a clean file, the cheapest seed to justify and the
furthest from the interesting behaviour:

| It. | Input | Path | Collected PC | Branch negated | Next input |
|---|---|---|---|---|---|
| 1 | `(0,0,0,0)` | P9 → 100 | all `>= 0`, `C<3`, `R>=0` | `C < 3` → `C >= 3` | `(3,0,0,0)` |
| 2 | `(3,0,0,0)` | P5 → 40 | `… C>=3, R>40` | `R > 40` → `R <= 40` | `(4,0,0,0)` |
| 3 | `(4,0,0,0)` | P7 → 40 | `… R<=40, R>=0` | `R >= 0` → `R < 0` | `(10,0,0,0)` |
| 4 | `(10,0,0,0)` | P6 → 0 | `… R<0` | backtrack b2: `C>=3` → `C<3`, keeping `R<0` | `(0,13,0,0)` |
| 5 | `(0,13,0,0)` | P8 → 0 | `C<3, R<0` | backtrack to validation: `I>=0` → `I<0` | `(0,13,0,-1)` |
| 6 | `(0,13,0,-1)` | P4 | `… I<0` | `N >= 0` → `N < 0` | `(0,13,-1,0)` |
| 7 | `(0,13,-1,0)` | P3 | `… N<0` | `M >= 0` → `M < 0` | `(0,-1,0,0)` |
| 8 | `(0,-1,0,0)` | P2 | `C>=0, M<0` | `C >= 0` → `C < 0` | `(-1,0,0,0)` |
| 9 | `(-1,0,0,0)` | P1 | `C < 0` | none left | — |

Nine iterations, nine paths, **100% path coverage**.

**Iteration 2 is where the solver does something a person would not.** The
constraint is `C >= 3` conjoined with what has already been collected, and the
solver returns the smallest satisfying value, 3 — which Finding 2 shows is the
*only* value of `C` for which the cap can fire. The walk lands on the single
interesting input by solving for a boundary, without knowing anything about the
cap.

**Iteration 3 then negates `R > 40` and returns `(4,0,0,0)`**, which sits
exactly on the cap value. A person writing these cases by hand would very
likely pick `(5,0,0,0)` — comfortably below the cap — and so would never
distinguish `score > 40` from `score >= 40`. **This is the clearest case in the
project of concolic execution producing a better test than hand-selection
would have**, and it is worth stating plainly: the technique earned its place
here rather than merely reproducing what boundary value analysis already gave.

**Iteration 4 is the one the solver has to work at.** It must satisfy `C < 3`
while keeping `R < 0`, so the penalty has to come from somewhere other than
critical issues: with `C = 0` it needs `8M + 3N + I > 100`, and `M = 13` gives
104. A walk that only varied `C` could not reach P8 at all.

**The floor is never reached from the cap branch**, in any iteration. That
matches the infeasible path proved in section 4a — the walk demonstrates the
unreachability by never going there.

### 6. Resulting test cases

| File | Contents |
|---|---|
| `hcg22/test/whitebox/branch_coverage/test_score_from_issues.py` | eight branch outcomes, including b1 at each of the four argument positions |
| `hcg22/test/whitebox/symbolic_execution/test_score_from_issues.py` | one test per path, plus both findings as domain sweeps |
| `hcg22/test/whitebox/concolic_testing/test_score_from_issues.py` | the nine iterations in generated order |

Finding 2 is asserted by counting, over a bounded region of the input space,
every input where the capped and uncapped results differ, and then checking
that **all** of them have `critical == 3`.

### 7. Coverage

| Measure | Value |
|---|---|
| Paths in the tree | 9 |
| Paths tested | 9 |
| Infeasible paths found | **1** — the floor cannot fire after the cap |
| Narrowed specification found | **1** — the cap fires only at `critical == 3` |
| Branch outcomes | 8 of 8 reachable |
| Statement coverage of `score_from_issues` | 100% |

---

## US31 — `core.history.compare_scores(before, after)`

The first function in the project with a **compound decision**, so the first
where branch coverage, condition coverage and MC/DC are three different numbers
rather than three names for the same seven tests.

### 1. The function, with branches labelled

```python
def compare_scores(before, after):
    if before < 0 or before > 100:          # b1  (two conditions)
        raise ValueError(...)
    if after < 0 or after > 100:            # b2  (two conditions)
        raise ValueError(...)
    difference = after - before
    if difference == 0:                     # b3
        return UNCHANGED
    if difference >= LARGE_CHANGE:          # b4
        return MUCH_IMPROVED
    if difference > 0:                      # b5
        return IMPROVED
    if difference <= -LARGE_CHANGE:         # b6
        return MUCH_REGRESSED
    return REGRESSED                        # b7 (implicit else)
```

### 2. Symbolic inputs

Two symbolic integers, `B` for `before` and `A` for `after`, with the derived
term `D = A - B`. **Every decision after the two validations constrains `D`
alone**, which is why the seven path conditions reduce to intervals on a single
line.

### 3. The execution tree

| Path | Path condition | Witness | Returns |
|---|---|---|---|
| P1 | `B < 0 or B > 100` | `(-1, 200)` | ValueError, `before` |
| P2 | `0 <= B <= 100`, `A < 0 or A > 100` | `(50, 101)` | ValueError, `after` |
| P3 | valid, `D == 0` | `(72, 72)` | UNCHANGED |
| P4 | valid, `D >= 10` | `(72, 85)` | MUCH_IMPROVED |
| P5 | valid, `0 < D < 10` | `(72, 78)` | IMPROVED |
| P6 | valid, `D <= -10` | `(72, 60)` | MUCH_REGRESSED |
| P7 | valid, `-10 < D < 0` | `(72, 66)` | REGRESSED |

Seven leaves. P1 and P2 each cover **two condition-paths**, since `or`
short-circuits: the first operand true, or the first false and the second true.
Counting those separately gives nine paths — see finding 6.

### 4. Finding 1 — every path condition is satisfiable, which no other function in this member's set can say

Seven leaves, seven feasible paths, **no infeasible combinations at all.** That
is unusual here: US29's score cap produced a branch reachable at exactly one
issue count, US22's inlined severity call has three unsatisfiable leaves out of
seven, and US07's tree is missing a leaf because two string prefixes exclude
each other.

Full feasibility is a consequence of the bands being **nested and tested in
order**. Each guard's condition is weaker than the last, so each negation leaves
a non-empty remainder for the next. A version testing five disjoint conditions
independently would be no more correct and would admit unsatisfiable
combinations — which is to say the shape that makes finding 5 a hazard is the
same shape that makes this finding hold.

### 5. Finding 2 — the bands are wildly unequal, and "much" is the common case

The valid domain is `0 <= B, A <= 100`, so `D` ranges over `[-100, 100]` — 201
values:

| Band | `D` range | Values |
|---|---|---|
| MUCH_REGRESSED | `[-100, -10]` | 91 |
| REGRESSED | `[-9, -1]` | 9 |
| UNCHANGED | `0` | 1 |
| IMPROVED | `[1, 9]` | 9 |
| MUCH_IMPROVED | `[10, 100]` | 91 |

**182 of the 201 possible differences are "much" something.** Counting input
pairs sharpens it, since extreme differences need extreme scores. Over all
101 × 101 = 10,201 valid pairs:

| Band | Pairs | Share |
|---|---|---|
| MUCH_IMPROVED | 4,186 | 41.0% |
| IMPROVED | 864 | 8.5% |
| UNCHANGED | 101 | 1.0% |
| REGRESSED | 864 | 8.5% |
| MUCH_REGRESSED | 4,186 | 41.0% |

The five sum to 10,201, which is the check that the bands partition the domain
exactly. So **82% of all possible score pairs are classified as a large
change**, and the two bands named for the ordinary case cover 17% between them.

`LARGE_CHANGE` is 10 on a 0–100 scale, which sounds conservative and is not. On
the scale `score_from_issues` actually produces, a single CRITICAL issue costs
15 points — so **the appearance or repair of one critical finding is always
MUCH_IMPROVED or MUCH_REGRESSED.** The wording will overstate routine change in
almost every real report, and the threshold rather than the implementation is
what would have to move.

### 6. Finding 3 — UNCHANGED is one value of `D` and 101 inputs

P3's path condition is `D == 0` with the range checks, which in the original
inputs is the **diagonal** `B == A`, 0 through 100 — 101 solutions.

Worth separating from US04's finding 1, where the one-value path condition had
exactly one solution in the inputs too. Here the derived variable collapses and
the inputs do not, so the partition is a singleton in `D` and a 101-member set
in `(B, A)`. A test of this leaf is exhaustive over the derived space and a
sample of the input space — and only the second matters if the function is ever
changed to look at `B` or `A` directly rather than only at their difference.

### 7. Finding 4 — the antisymmetry is provable, not merely apparent

Substituting `D -> -D` maps the five banding conditions onto each other exactly:

```
D == 0       ->  D == 0            P3 -> P3
D >= 10      ->  D <= -10          P4 -> P6
0 < D < 10   ->  -10 < D < 0       P5 -> P7
```

So `compare_scores(A, B)` always returns the mirror of `compare_scores(B, A)`,
for every valid pair, with UNCHANGED as the fixed point. **The function is
exactly antisymmetric.**

That is the property the docstring is defending when it rejects the
`abs(after - before)` implementation. With `abs()`, the magnitude is banded and
the direction attached afterwards, and antisymmetry becomes a claim about two
steps agreeing rather than a consequence of one. The claim would be true of a
correct implementation and **could not be read off its path conditions**,
because the sign would not appear in them. Carrying the sign through makes the
symmetry structural: it *is* the substitution above.

### 8. Finding 5 — the guard order is load-bearing here, where in US07 it was not

The five banding conditions are **nested, not disjoint**:

```
D >= 10    implies   D > 0
D <= -10   implies   D < 0
```

b4's set is a subset of b5's, and b6's a subset of the implicit else's. The
guards are disjoint only because of the order they are written in.
Consequences, each provable by the same substitution:

* **swap b4 and b5 and MUCH_IMPROVED becomes unreachable** — every gain, large
  or small, would be taken by `D > 0` first;
* **swap b6 and b7 and MUCH_REGRESSED becomes unreachable**;
* **move b3 below b4 and nothing changes**, because `D == 0` is disjoint from
  both large bands — though it must stay above b5 and b7 or UNCHANGED is lost.

This is the direct opposite of US07's finding 1, where the guards formed a
conjunction, conjunction is commutative, and reordering was proved to change the
path taken but never the result. **The same analysis applied to the same-looking
chain of guards gives the opposite answer**, and the difference is visible only
in the path conditions: US07's atoms were independent string properties, these
are nested intervals on one variable.

Four of the five banding outcomes depend on the ordering. Nothing in the source
says so, and **no test of a single band would fail if two were swapped** — the
suite would fail, but on the band that had become unreachable, which is a
confusing place to begin debugging.

### 9. Finding 6 — branch coverage cannot distinguish the two ways to fail a validation

b1 is `before < 0 or before > 100`, and `or` short-circuits. There are two
condition-paths to P1:

| | Condition-path | Second operand |
|---|---|---|
| P1a | `B < 0` | never evaluated |
| P1b | `B >= 0 and B > 100` | evaluated |

A suite reaching P1 only through 101 covers both branches of the decision and
never evaluates `B < 0` to true. `coverage` reports 100% either way, because
both forms execute the same line.

| Criterion | What it demands of b1 | Tests |
|---|---|---|
| Branch coverage | the decision both ways | 2 |
| Condition coverage | each operand both ways | 2, if chosen well |
| MC/DC | each operand shown to decide alone | 3 |

**Branch coverage of this function is 7 tests; honest coverage is 11.** The
difference is entirely in the two validations and is invisible to the coverage
tool. It is worth paying for because the operands enforce different ends of the
scale: a transposition defect — `before > 0 or before < 100`, which rejects
nothing at all — would be caught by condition coverage and missed by branch
coverage of a suite that only ever tested one end.

### 10. Finding 7 — the integer domain is load-bearing and nowhere enforced

b5 is `difference > 0` where `difference >= 1` would be equivalent — over the
integers. Over the reals they differ, and nothing here requires integer
arguments; the range validation accepts any comparable numeric:

| Call | `D` | Returns |
|---|---|---|
| `compare_scores(0, 0.5)` | 0.5 | IMPROVED |
| `compare_scores(0, 9.5)` | 9.5 | IMPROVED |
| `compare_scores(0.5, 0.5)` | 0.0 | UNCHANGED |

So the gap between IMPROVED and MUCH_IMPROVED — closed over the integers, 9 then
10 — is **open over the reals** and holds infinitely many values the band names
still describe correctly.

**Unreachable in the tool as it stands**, because `score_from_issues` returns an
integer by construction and is the only producer of these scores. Recorded
because it is a contract this function relies on and does not state: the
docstring says "1 to 9 points" and "10 or more", which is true only of integer
inputs.

### 11. Concolic walk

Seeded with `(72, 85)` — the quality score of `core/scanner.py` at the Sprint 1
close and its score after US07 merged, so the first run is a real comparison
between two real reviews.

| It. | Input | Path | Collected PC | Negated | Next |
|---|---|---|---|---|---|
| 1 | `(72, 85)` | P4 | valid, `D!=0`, `D>=10` | `D>=10` | `(72, 78)` |
| 2 | `(72, 78)` | P5 | valid, `D!=0`, `D<10`, `D>0` | `D>0` | `(72, 60)` |
| 3 | `(72, 60)` | P6 | valid, `D!=0`, `D<0`, `D<=-10` | `D<=-10` | `(72, 66)` |
| 4 | `(72, 66)` | P7 | valid, `D!=0`, `D<0`, `D>-10` | `D!=0` | `(72, 72)` |
| 5 | `(72, 72)` | P3 | valid, `D==0` | `A` valid | `(72, 101)` |
| 6 | `(72, 101)` | P2 | `B` valid, `A` invalid | `B` valid | `(-1, 101)` |
| 7 | `(-1, 101)` | P1 | `B` invalid | — | — |

**Seven iterations, seven leaves, three backtracks** — at iterations 5, 6 and 7,
each unwinding to a shallower branch because the deeper ones are exhausted. The
most backtracking of any walk in this member's set, because the four banding
guards sit at the bottom of the tree and are consumed first, after which every
remaining leaf is above them.

**The derived variable hides a choice.** Every negation produced a constraint on
`D`, which is not an input. Each witness had to be recovered by solving
`A - B = d`, which has infinitely many solutions, and the walk resolved that by
**holding `B` fixed at the seed's 72 and moving `A`**. Holding `A` fixed and
moving `B` is equally valid — `(66, 85)` reaches P4 just as the seed does — and
yields a different suite with the same coverage. Fixing `B` reads as one
baseline compared against several later reviews, which is what the function is
for. Compare US04, where one negation pinned the model exactly and no choice was
available.

### 12. The headline finding — complete path coverage, incomplete condition coverage, and the technique cannot close the gap

Iteration 5 negates `not (A < 0 or A > 100)`, handing the solver

```
0 <= B <= 100  and  (A < 0 or A > 100)
```

which is a **disjunction**. A solver returns one model. It returned `A = 101`;
`A = -1` is an equally good model and reaches the same leaf by the other
operand. The walk has no reason to ask for the second, because the bookkeeping
driving it is per *decision* — the decision has now been seen both ways, so
there is nothing left to negate. The same happens at iteration 6 for `B`.

So this walk achieves **100% path coverage while leaving two of the four
validation operands never evaluated true**: `A < 0` and `B > 100` are not
exercised by any of the seven cases. The transposition defect of finding 6 would
survive a suite that was complete by the measure the walk optimises.

**Two walks can be equally complete and disagree about which operands they
covered.** A walk whose solver preferred the first disjunct would cover `A < 0`
and `B < 0` and miss the other two. The coverage figure is reproducible and the
condition coverage behind it is not, which makes the figure a poor summary of
what the walk achieved.

The four cases appended after the walk in
`hcg22/test/whitebox/concolic_testing/` close the gap. They are not derived from
any negation and could not be: they are a **second input for a path already
covered**, which is exactly what a path-driven technique will never ask for.

### 13. Coverage

| Measure | Value |
|---|---|
| Paths in the tree | 7 |
| Condition-paths in the tree | 9 |
| Paths tested | 7 |
| Condition-paths tested | 9 |
| Infeasible paths found | **0** — the only function in this member's set with none |
| Concolic backtracking steps required | **3** |
| Branch outcomes | 12 of 12 |
| Statement coverage of `compare_scores` | 100% |
| Branch coverage tests vs honest tests | **7 vs 11** |
| Condition-paths the concolic walk reached | **7 of 9** — the gap it cannot close |

---

## US33 — `core.storage.serialise_report(report)`

Written 1 December 2026, Sprint 2 day 6. Owner: Harshita (hcg22), 5 points.

The first function analysed here whose **symbolic variables are collection
sizes rather than values**, and the first where complete branch coverage and
complete path coverage are different achievements.

### 1. The function, with branches labelled

```python
def serialise_report(report):
    if report is None:                         # b1
        raise ValueError(...)
    lines = [DELIMITER.join((TAG_REPORT, ...))]
    for record in report.records:              # b2 — loop, unrolled to k=2
        lines.append(DELIMITER.join((TAG_FUNC, ...)))
    for issue in report.issues:                # b3 — loop, unrolled to k=2
        lines.append(DELIMITER.join((TAG_ISSUE, ...)))
    return lines
```

### 2. Symbolic inputs

One symbolic reference **R** for the report, and two symbolic non-negative
integers for the sizes of its collections: **n** for `len(report.records)` and
**m** for `len(report.issues)`. The field *values* are symbolic too, and they
appear in no path condition — see finding 1.

### 3. The execution tree

Both loops bounded at the project's `k = 2`:

| Path | Path condition | Lines returned |
|---|---|---|
| P1 | `R is None` | ValueError |
| P2 | `R != None, n=0, m=0` | 1 |
| P3 | `R != None, n=0, m=1` | 2 |
| P4 | `R != None, n=0, m=2` | 3 |
| P5 | `R != None, n=1, m=0` | 2 |
| P6 | `R != None, n=1, m=1` | 3 |
| P7 | `R != None, n=1, m=2` | 4 |
| P8 | `R != None, n=2, m=0` | 3 |
| P9 | `R != None, n=2, m=1` | 4 |
| P10 | `R != None, n=2, m=2` | 5 |

Ten paths at `k = 2`: one error leaf and the 3 × 3 cross product of the two
bounded loop counts.

### 4. Finding 1 — the path condition never mentions a field value

Every constraint above is on `R is None`, on n, or on m. No field of the
report, no field of a record and no field of an issue is compared anywhere —
each is read, passed to `str()`, and joined.

So the path condition partitions the input space **by shape only.** Two reports
differing in every number, every name and every severity follow the same path
and are indistinguishable to this analysis.

**That is why this function's black-box suite carries the weight.** Symbolic
execution can prove things about how many lines come out and in what order; it
can prove nothing about whether the right value went into the right field,
because no decision depends on any value. The line-count identity and the
field-count invariants in `blackbox/random_testing/` are not redundant with
this analysis — they cover exactly what it cannot reach.

### 5. Finding 2 — the line count identity is provable, not sampled

```
len(serialise_report(report)) == 1 + n + m        for all n, m >= 0
```

**Proof.** The list is initialised with exactly one element. The first loop
executes its body once per record and the body performs exactly one `append`.
The second does the same per issue. There is no early return, no conditional
append, no branch inside either body, and no path on which an element is
removed. So the length is `1 + n + m` on every path. ∎

This holds for **all** n and m, not merely the bounded cases above, because the
argument is about the loop body rather than the iteration count. The
random-based suite asserts the identity over hundreds of generated reports;
this finding is why that assertion can never fail rather than merely why it has
not.

It is also sharp in both directions. An implementation that dropped a record,
emitted a header line, or wrote a trailing blank would break it immediately —
unusual for a length check, and the reason it was chosen as the strongest
invariant available before US34 exists.

### 6. Finding 3 — `k = 2` is sufficient here, and provably so

The project's convention is to unroll loops twice, on the argument that two
iterations expose an interaction between successive passes that one cannot.

**Here nothing emerges at `k = 3` that `k = 2` does not already show, because
neither loop body carries state.** Each iteration reads only its own element
and the module's tag constants, and writes only one new list element. There is
no accumulator, no comparison with a previous element, no index arithmetic, no
mutation of anything an earlier iteration touched. Iteration *j*'s behaviour is
independent of *j* and of every other iteration.

Contrast **US02 `count_leading_spaces`**, where the loop maintained a running
column count and the character at position *j* changed what position *j+1*
meant. There, unrolling to `k = 2` was what exposed the interaction, and
`k = 1` would have missed it.

So the bound is honoured here as a convention rather than a necessity, and the
ten paths are ten representatives of an infinite family whose members behave
identically. Recorded because **reporting "100% path coverage at k = 2" without
this argument would overstate what the bound bought.** It is verified by
serialising each record alone and within a batch and asserting the lines are
identical.

### 7. Finding 4 — the grouping of the tags follows from sequencing alone

The two loops are sequential statements, not nested and not interleaved, so
every FUNC line is appended before every ISSUE line on every path. The output
is always REPORT, then n FUNC lines in record order, then m ISSUE lines in
issue order.

No path exists on which the groups interleave or the REPORT line is not first.
A reader can rely on the grouping without parsing ahead, which is what lets
US34 `parse_record_line` work one line at a time.

### 8. Finding 5 — total on every non-None report, and blind to one failure

After b1, every operation is `str()` on a field and `str.join` on a tuple of
strings. `str()` is total on every Python object, and `join` cannot fail on a
tuple of strings. **No field value can make this function raise.**

That totality is a mixed blessing, and it names the one failure the function
cannot detect. A field that is `None` serialises as the four characters `None`
and will parse back as the string `"None"` rather than as a missing value. US34
cannot distinguish that from a function genuinely named `None`.

The black-box suite therefore asserts that no field is ever the text `None`,
which is a check on the **callers** — the review pipeline that builds the
report — rather than on this function. This function is incapable of noticing,
by construction.

### 9. Finding 6 — `join` is injective exactly when no field contains the delimiter

`DELIMITER.join(fields)` is inverted by `split(DELIMITER)` **if and only if** no
element contains the delimiter. That is the precise precondition for US34's
round trip, and it is a property of the *data*, not of either function.

The format has no escaping, so the precondition is enforced nowhere. It holds
today because every message reaching this function is built by a `rule_*`
function from a measurement and a limit, and US21 finding 5 establishes that
such messages contain only digits, spaces and fixed words.

**The guarantee therefore lives three modules away from the format that depends
on it.** A rule whose message interpolated a function name would break
`parse_record_line` without changing a line of `core/storage.py`, and nothing
in the type system or in this module's tests would notice. **US25
`rule_duplication` is the candidate.**

The limitation is pinned rather than worked around: a test asserts that a pipe
in a message produces six fields where ISSUE expects five, and another asserts
that no rule the project contains can produce one.

### 10. Concolic walk

Seeded with a report of **two records and one issue** — the shape a review of a
small module actually produces.

| It. | Input | Path | Collected PC | Negated | Next |
|---|---|---|---|---|---|
| 1 | `n=2, m=1` | P9 | `R!=None, n>=1, n>=2, m>=1, m<2` | `m<2` | `n=2, m=2` |
| 2 | `n=2, m=2` | P10 | `R!=None, n>=1, n>=2, m>=2` | `m>=1` | `n=2, m=0` |
| 3 | `n=2, m=0` | P8 | `R!=None, n>=1, n>=2, m=0` | `n>=2` | `n=1, m=0` |
| 4 | `n=1, m=0` | P5 | `R!=None, n>=1, n<2, m=0` | `n>=1` | `n=0, m=0` |
| 5 | `n=0, m=0` | P2 | `R!=None, n=0, m=0` | `R!=None` | `None` |
| 6 | `None` | P1 | `R is None` | none | — |

**Branch coverage in six steps; path coverage needs ten inputs.** The negations
exercise every branch — the None check in both directions, and each loop
entered and exited. After six iterations no unexplored branch remains.

Path coverage at `k = 2` is **not** reached, and no sequence of negations would
reach it. The bounded tree has ten leaves and the walk visits six: P1, P2, P5,
P8, P9, P10. **P3, P4, P6 and P7 are never produced**, because each negation
changes one loop count while carrying the other forward, so the walk traces a
path through the grid rather than filling it. Reaching them requires enumerating
the cross product directly, which is what §3 does.

That is a structural property of the method, not an oversight: concolic
exploration negates one branch at a time, and the unvisited leaves differ from
visited ones in **both** coordinates. **So the two techniques are not
substitutes here even for coverage, let alone for correctness.** The honest
report for this story is: branch coverage complete by walk, path coverage
complete by enumeration.

**The step where the solver chose a size, not a number.** Iteration 1 negates
`m < 2` and is handed `R != None and n >= 2 and m >= 2`, whose models are every
pair of sizes with at least two of each. The solver's job is to produce *a
shape*, and the elements filling it are entirely unconstrained — no path
condition mentions a field, so any record and any issue will do.

That is a different kind of step from every other walk in this project, where
the solver reported a model of an arithmetic system and the number returned was
the thing under test. Here the number returned is a length and the data is
arbitrary. **A walk could satisfy every constraint with records whose every
field was zero and never notice.** It is the clearest case in these write-ups
of path exploration being blind to the thing the function exists to do:
`serialise_report` turns fields into text, and the walk constrains how many
lines of text and nothing about the fields.

**A dropped sibling term, failing loudly.** Iteration 3 negates `m >= 1`,
carrying `n >= 1, n >= 2` forward and dropping `m >= 2`. Keeping it would give
`m >= 2 and m = 0`, unsatisfiable — so as in US13's walk the mistake fails
loudly rather than producing a plausible wrong test.

### 11. Coverage

| Measure | Value |
|---|---|
| Paths in the bounded tree (`k = 2`) | 10 |
| Paths tested | 10, by enumeration |
| Paths reached by the concolic walk | **6 of 10** |
| Branch outcomes | 6 of 6 — complete by walk |
| Infeasible paths found | 0 among leaves; **1 among candidate prefixes** — `m >= 2 and m = 0` |
| Concolic backtracking steps required | **0** |
| Decisions taken on a field value | **0** |
| Is `k = 2` necessary? | **No** — proved sufficient; no loop body carries state |
| Failure modes the function cannot detect | **1** — a `None` field serialising as text |
| Statement coverage of `serialise_report` | 100% |

---

## US34 — `core.storage.parse_record_line(line)`

Written 4 December 2026, Sprint 2 day 9. Owner: Harshita (hcg22), 8 points.

The inverse of US33, and the only function in the project whose loop bound
comes from a **table** rather than from the input.

### 1. The function, with branches labelled

```python
def parse_record_line(line):
    if line is None:                                # b1
        raise ValueError("line must not be None")
    fields = line.split(DELIMITER)
    tag = fields[0]
    if tag not in FIELD_COUNTS:                     # b2
        return None
    if len(fields) != FIELD_COUNTS[tag]:            # b3
        return None
    values = list(fields[1:])
    for position in NUMERIC_FIELDS[tag]:
        if not _is_count(fields[position]):         # b4
            return None
        values[position - 1] = int(fields[position])
    return (tag, tuple(values))

def _is_count(text):
    if text == "":                                  # b5
        return False
    for character in text:
        if character not in _DIGITS:                # b6
            return False
    return True
```

### 2. Symbolic inputs

One symbolic string, with derived terms `fields = line.split("|")`,
`tag = fields[0]` and `n = len(fields)`.

### 3. The execution tree

| Path | Path condition | Witness | Returns |
|---|---|---|---|
| P1 | `line is None` | `None` | ValueError |
| P2 | `tag` not in the table | `SUMMARY\|…` | `None` |
| P3 | `tag` valid, `n` wrong | `FUNC\|a\|1\|2\|3\|4\|5` | `None` |
| P4 | `n` correct, a count is empty | `FUNC\|a\|\|2\|3\|4\|5\|OK` | `None` |
| P5 | `n` correct, a count holds a non-digit | `FUNC\|a\|x\|2\|3\|4\|5\|OK` | `None` |
| P6 | all counts are digits | `FUNC\|a\|1\|2\|3\|4\|5\|OK` | `(tag, values)` |

Six leaves. **P4 and P5 are one leaf of the parser reached through the two
different leaves of `_is_count`.**

### 4. Finding 1 — the loop bound comes from a table, not from the input

Every other loop analysed here is bounded by the length of something the caller
passed: US02 walks a line's characters, US08 a parameter list, US33 a report's
records. **This loop is bounded by `len(NUMERIC_FIELDS[tag])` — 1, 4 or 5
depending on which of three literal tags the data names.**

| tag | iterations |
|---|---|
| ISSUE | 1 — a second is unreachable for **any** input |
| REPORT | 4 |
| FUNC | 5 |

An ISSUE line cannot reach a second iteration however it is corrupted, because
the table says there is one numeric field and the table is not data. **That
makes the `k = 2` convention meaningless for one third of this function's
inputs and exceeded for the other two thirds** — the only loop in the project
whose bound is neither a convention nor an input property.

The testing consequence: a rejection at the fifth numeric field is a different
path from one at the first, and only a FUNC line can reach it.

### 5. Finding 2 — `str.isdigit()` would have turned a rejection into a crash

`_is_count` tests characters against the literal `"0123456789"` rather than
calling `str.isdigit()`. The two differ, and the difference is a defect:

| text | `isdigit()` | `int()` |
|---|---|---|
| `"2"` | True | 2 |
| `"٣"` (Arabic-Indic) | True | 3 — accepted |
| `"²"` (superscript) | True | **raises** |

`str.isdigit()` is true for characters with a Unicode digit property that
`int()` does not accept, superscripts among them. An implementation using it
would pass the guard and then raise inside the conversion, **breaking the one
promise this function makes** — that no stored line can make it raise.

A file containing `FUNC|f|¹|2|3|4|5|OK` is not plausible, but it does not have
to be: the promise is unconditional because `load_history` depends on it
unconditionally. **A guard that holds for plausible inputs and fails for
implausible ones is not a guard, it is a hope.**

This is the second time in the project that two apparently equivalent spellings
of a guard turned out to differ — **US03 finding 2 was the first**, where
`== 0` and `< 1` diverged on a negative divisor. Both were caught by asking
what the path condition actually admits rather than what the author intended.

### 6. Finding 3 — `!=` on the field count is what contains the delimiter damage

b3 compares with `!=`, so it rejects in both directions. Written `<` it would
accept a long line — and a long line is exactly how US33's unescaped delimiter
arrives: a `|` inside a message makes an ISSUE line six fields, and the extra
field would be silently dropped while the message came back truncated at the
pipe.

So the strictness is not defensive tidiness. **It is the mechanism by which
US33's documented limitation becomes a contained failure instead of silent data
corruption**, and it is the reason the tagged format beats a header declaring
counts: one bad line is refused and the rest of the file is read.

### 7. Finding 4 — the numeric mask disambiguates REPORT from FUNC, but only one way round

REPORT and FUNC both carry eight fields, so the count cannot tell them apart.
Their numeric masks differ:

```
REPORT  positions 2,3,4,5      code, comment, blank, score
FUNC    positions 2,3,4,5,6    start_line, loc, params, depth, cc
```

**A REPORT line relabelled FUNC is rejected**, because position 6 holds the
grade — a letter — where FUNC expects `cc`:

```
FUNC|a.py|40|8|5|85|B|2026-12-04T09:00:00   ->  None,  "B" is not a count
```

**A FUNC line relabelled REPORT is accepted**, because every position REPORT
checks is numeric in a FUNC line too:

```
REPORT|withdraw|12|20|3|2|5|OK  ->  (REPORT, ("withdraw", 12, 20, 3, 2, "5", "OK"))
```

The record comes back as a report whose file is called `withdraw`, whose score
is 2, whose grade is `"5"` and whose timestamp is `"OK"`. **Nothing raises and
nothing is reported.**

So a single corrupted byte in a tag is caught in one direction and silently
mis-parsed in the other. The asymmetry is a property of which fields the two
tags happen to type, not of any decision anyone made. It would be closed by
validating the grade against `A`–`F` or the timestamp against a shape, neither
of which this story requires.

**Flagged for US36.** `load_history` reads a whole file; if it assembles
records by tag it will put that mis-parsed line in the wrong list, and the
report it reconstructs will be **wrong rather than incomplete** — a worse
outcome than a rejection, and the one case where the "reject, do not raise"
contract does not protect the caller.

### 8. Finding 5 — the None/empty distinction is a policy, and it is one branch

`parse_record_line(None)` raises; `parse_record_line("")` returns `None`. The
two are adjacent — b1 then b2 — and encode the decision taken on 2 December:
**data faults return, caller faults raise.**

Symbolically they are the same shape of input: a value the caller supplied that
is not a stored line. The split is a policy, not a consequence of the
arithmetic, which is why it is the only thing here a reader could reasonably
have expected to go the other way.

### 9. Concolic walk

Seeded with `serialise_report`'s own output for a real method — so the first
concrete run is the round trip the story was waiting for.

| It. | Input | Path | Negated | Next |
|---|---|---|---|---|
| 1 | `FUNC\|withdraw\|12\|20\|3\|2\|5\|OK` | P6 | b4 via b6 | `…\|x\|5\|OK` |
| 2 | `FUNC\|withdraw\|12\|20\|3\|x\|5\|OK` | P5 | b4 via b5 | `…\|\|5\|OK` |
| 3 | `FUNC\|withdraw\|12\|20\|3\|\|5\|OK` | P4 | b3 | drop a field |
| 4 | `FUNC\|withdraw\|12\|20\|3\|2\|5` | P3 | b2 | `SUMMARY\|…` |
| 5 | `SUMMARY\|withdraw\|12\|20\|3\|2\|5\|OK` | P2 | b1 | `None` |
| 6 | `None` | P1 | none | — |

Six iterations, six paths, **100% path coverage with no backtracking.**

**The step that negated a helper's branch, not the caller's.** b4 is not a
predicate over the input — it is the return value of a call with two leaves of
its own, so the solver must choose **which** of the helper's branches to
satisfy: an empty field (b5) or a non-digit one (b6). Both make b4 TRUE and
both reach the same leaf of the parser, so iterations 1 and 2 take one each.

This is US23's iteration 5 from the other direction. There a single decision
was a disjunction and negating it offered two models; here a single decision is
a **call** and satisfying it offers two. **In both cases path coverage of the
caller is reached while a branch of the condition stays unevaluated.**

**The step where the solver had to shorten the input.** Iteration 3 negates b3,
a constraint on a *derived length*, so the answer is not a different character
but a different number of fields. Both directions model it; removing one is
chosen because it is the corruption a truncated write produces, and surviving a
truncated write is what `load_history` needs. **The negated predicate does not
say which direction matters — the story does.**

**The step with no natural representative.** Negating b2 needs a tag outside a
table of three literals, so the models are every other string in the world and
nothing narrows them. `SUMMARY` is chosen because it is a *plausible* tag — the
sort of thing a future story might add — rather than random junk. Unlike US03's
`L = 0` or US13's `limit + 6` there is **no edge to sit on**: the first
negation in the project whose model space has no boundary, and the reason the
choice is argued rather than derived.

**What the walk does not reach.** Finding 4, the most consequential thing the
symbolic analysis found. A FUNC line relabelled REPORT **takes P6** — the valid
path — and returns a well-formed tuple with wrong semantics. Every branch
outcome is identical to a correct REPORT line's, so no negation can produce it
and no coverage measure is deficient while it is missing.

It joins US08's lambda default and US23's unsatisfiable minimum: **three
defects in this sprint that change the answer without changing the path.** All
three were found by solving the path condition for what it admits rather than
by exploring where control can go, and that contrast is the clearest result
Sprint 2 produced about the techniques themselves.

### 10. Coverage

| Measure | Value |
|---|---|
| Paths in the tree | 6 |
| Paths tested | 6 |
| Leaves of the parser reached by two helper leaves | **1** — P4 and P5 share b4 |
| Loop bound | **a table lookup** — 1, 4 or 5 by tag |
| Is `k = 2` meaningful? | **No** — meaningless for ISSUE, exceeded for FUNC |
| Near-defects found by solving rather than exploring | **2** — `isdigit`, the tag asymmetry |
| Defects invisible to path exploration | **1** — FUNC relabelled REPORT |
| Negations offering two models of one leaf | **1** — iteration 1/2 |
| Negations with no boundary in the model space | **1** — iteration 4 |
| Branch outcomes | 12 of 12 |
| Statement coverage of `parse_record_line` and `_is_count` | 100% |

---

## US36a — `core.storage.save_review(report, path)`

Written 10 December 2026, Sprint 3 day 3. Owner: Harshita (hcg22), 5 points.

**The first function in the project to write a file**, and the first whose path
condition includes something the signature does not mention.

### 1. The function, with branches labelled

```python
def save_review(report, path):
    lines = serialise_report(report)            # b1, inlined: report is None
    with open(path, "a", encoding="utf-8") as handle:   # b3: open may raise
        for line in lines:                      # b2: the write loop
            handle.write(line + "\n")
    return len(lines)
```

Its own body contains **no `if` at all.** The decisions are one inlined
validation, one loop, and one call that either returns a handle or raises.

### 2. Symbolic inputs and the tree

A symbolic reference **R** for the report, a symbolic string for the path, the
derived sizes **n** and **m** — and **the state of the filesystem.**

| Path | Path condition | Returns |
|---|---|---|
| P1 | `R is None` | ValueError |
| P2 | `R` valid, path not openable for append | OSError |
| P3 | `R` valid, openable, `n=0, m=0` | 1 |
| P4 | `R` valid, openable, `1 <= n+m <= 2` | 2 or 3 |
| P5 | `R` valid, openable, `n+m >= 3` | `1 + n + m` |

Five paths at `k = 2` on the write loop, which is bounded by `1 + n + m` and
therefore never zero.

### 3. Finding 1 — the first function whose path condition includes the world

Every function analysed before this one is a pure function of its arguments.
Two calls with the same arguments took the same path and returned the same
value, and that is what made the path conditions complete.

`save_review` breaks it twice over. **P2 depends on whether a directory exists
and is writable**, which no argument carries; and the *same call* with the
*same arguments* produces a different file depending on whether that file
already existed — the first append creates, the second extends.

So the function is **deterministic in its return value and not in its effect.**
`len(lines)` is a pure function of R; the file is not. That split is what makes
this story different from the twenty-six before it, and it is why its random
suite checks the file rather than the return.

### 4. Finding 2 — the loop has no zero-iteration path, by a decision made in US33

`serialise_report` returns at least the REPORT line for any report it accepts,
so `lines` is never empty and the loop always runs. **There is no "wrote
nothing" path to test.**

That is US33's "never an empty list" decision reaching two stories forward. Had
it returned `[]` for an empty report, this function would return 0, and **a
successful write of an empty review would be indistinguishable from a failure
that returned 0** — exactly the confusion US33 avoided, now paying off
somewhere its author could not see.

### 5. Finding 3 — there is no exception handling, and that is the design

`open` can raise `OSError` for a missing directory, a directory given as a
path, a permission failure or a full disk. None is caught.

Catching would mean returning something — 0, or `None` — and a caller could not
then distinguish a failed write from a successful one, **because the success
value is already a count.** The alternatives are an exception or a sentinel,
and a sentinel colliding with a legitimate return value is worse than an
exception.

**This is the opposite decision to US34's, taken by the same member a week
apart**, and the pair is worth reading together:

| | Decision | Why |
|---|---|---|
| `parse_record_line` | returns `None` for a corrupt line | one bad line must not destroy a history |
| `save_review` | **raises** for a failed write | one failed write must not look like a success |

Both protect `load_history`. They protect it from different things.

### 6. Finding 4 — the trailing newline is the whole of the append contract

The loop writes `line + "\n"` for every line including the last, so a file this
function wrote always ends in a newline, so the next append starts fresh.

Symbolically: let `F` be the file before a call and `W` the lines written. The
postcondition is `F' = F + concat(w + "\n" for w in W)`, and the line count of
`F'` is that of `F` plus `|W|` **if and only if `F` is empty or ends in a
newline.**

The invariant is **self-sustaining** — every write preserves the precondition
for the next — but **not self-starting**: it holds for an empty file by
vacuity.

**A file this function did not write can break it.** If a user appends a line
without a terminator by hand, the next `save_review` joins its REPORT line onto
that line, and `parse_record_line` rejects the result. One corrupt line — the
failure mode the format was designed for — so the damage is contained, but
**contained by US34 rather than prevented here.**

### 7. Finding 5 — `k = 2` on the write loop buys nothing

The loop body is one `write`. No state crosses iterations: no accumulator, no
comparison with a previous line, no index arithmetic. Iteration *j* is
independent of *j*, so nothing emerges at `k = 3` — exactly as US33 found for
its two loops.

**Four loops now analysed in the storage and scanner modules, and the bound was
necessary in two and conventional in two**, which is the argument for
justifying it per loop rather than citing it as a project rule.

The interesting multiplicity here is not within one call but **across calls** —
the accumulation identity — and that is a property no unrolling bound reaches.

### 8. Concolic walk

Seeded with a report of one function and one issue, to a path that does not yet
exist: the first call a user's first review would make.

| It. | Input | Path | Negated | Next |
|---|---|---|---|---|
| 1 | 1 record, 1 issue, new path | P5 | `n + m >= 1` | an empty report |
| 2 | empty report, new path | P3 | path is openable | a missing folder |
| 3 | empty report, bad folder | P2 | report is not None | `None` |
| 4 | `None`, any path | P1 | none | — |

Four iterations, **four of the five paths.**

**The walk cannot reach P4, and the reason is the finding.** P4 is "one or two
lines" and P5 is "three or more" — the same branch of the same loop, differing
only in how many times it runs, and the count is `1 + n + m`, derived from the
report's collections. Negating a loop condition asks for a different number of
iterations, which here means a different report *shape*; nothing in the path
conditions distinguishes two lines from four, so no negation asks.

That is US33's situation from the other side. There the walk reached every
branch and six of ten paths because the negations traced a line through a grid.
**Here there is no grid — one loop, one count** — so the walk collapses five
paths into the two its negations happen to produce. Branch coverage complete by
walk, path coverage complete by enumeration, which is becoming the standard
outcome for this module.

**The step where the solver had to change the world, not the input.** Iteration
2 negates "the path is openable". The constraint is not about the string's
contents — any string can name a missing folder — but about **whether the
directory exists.** A walk treating `path` as an ordinary symbolic string would
conclude the constraint is unsatisfiable, because every string is a valid path.
**The constraint lives outside the program's variables**, which is the
practical limit of applying this technique to I/O.

**The negation that produced an ordering, not a branch.** Iteration 3 lands on
P1, and the useful part is not the leaf — it is that **the file is not
created**, which no path condition states and no branch expresses.
`serialise_report` runs before `open`, so validation passes or raises while the
filesystem is untouched. Reverse the two statements and every
`save_review(None, path)` leaves a zero-byte `reviews.dat`, and `load_history`
later reads an empty history where there should be none.

A statement order is not a branch, so **no coverage measure sees it and no
negation produces it.** It joins US15's SHORT band, reachable only because its
guard precedes the limit comparison — the project's second instance of
correctness living in sequence.

### 9. Coverage

| Measure | Value |
|---|---|
| Paths in the tree (`k = 2`) | 5 |
| Paths reached by the walk | **4 of 5** |
| Branch outcomes | complete by walk |
| `if` statements in the function's own body | **0** |
| Inputs not named in the signature | **1** — the filesystem |
| Zero-iteration loop paths | **0**, by US33's decision |
| Correctness living in statement order | **1** — validate before open |
| Is `k = 2` necessary? | **No** — proved; no state crosses iterations |
| Invariants reaching across calls | **1** — the accumulation identity |
| Statement coverage of `save_review` | 100% |

## US36b — `core.storage.load_history(path)`

Written 15 December 2026, Sprint 3 day 6. Owner: Harshita (hcg22), 8 points.

The loading half of US36, and **the first function in the project that branches
on the result of a function written to fail quietly.** US34
`parse_record_line` returns `None` rather than raising so that one bad line
cannot destroy a history; this is the caller it was promised to.

### 1. The function, with branches labelled

```python
def load_history(path):
    try:
        lines = open(path).read().splitlines()
    except FileNotFoundError:                     # e1 caught, e2 propagates
        return ([], 0)
    for line in lines:                            # the line loop
        parsed = parse_record_line(line)
        if parsed is None:                        # b1
            rejected += 1
            if line.split(DELIMITER)[0] == TAG_REPORT:   # b2
                current = None
            continue
        tag, values = parsed
        if tag == TAG_REPORT:   current = new review     # b3
        elif current is None:   rejected += 1            # b4
        elif tag == TAG_FUNC:   current.records.append(…)# b5
        else:                   current.issues.append(…)
    return (reports, rejected)
```

Inlined from `parse_record_line`: **c1** the line is `None`; **c2** an unknown
tag; **c3** the wrong arity; **d1** an empty numeric field; **d2** a non-digit
in a numeric field.

### 2. Symbolic inputs

A symbolic path S, and through it a symbolic sequence of symbolic strings. What
matters about each line is its tag field F, its arity N, and whether its
numeric fields are runs of digits. One piece of state crosses iterations: C,
the review a line joins.

### 3. The tree

Three file-level leaves:

| Path | Condition | Returns |
|---|---|---|
| P1 | `open(S)` raises `FileNotFoundError` | `([], 0)` |
| P2 | `open(S)` raises another `OSError` | propagates |
| P3 | `open(S)` succeeds | the loop |

and six per-line leaves under P3:

| Leaf | Condition | Witness | Effect |
|---|---|---|---|
| Q1 | not R, `F = "REPORT"` | `REPORT\|a.py\|x\|8\|5\|85\|B\|` | rejected, C := none |
| Q2 | not R, `F != "REPORT"` | `junk` | rejected |
| Q3 | R, tag = REPORT | `REPORT\|a.py\|40\|8\|5\|85\|B\|` | C := a new review |
| Q4 | R, tag != REPORT, C = none | a leading `FUNC` line | rejected |
| Q5 | R, tag = FUNC, C != none | `FUNC\|f\|1\|2\|3\|4\|5\|OK` | a record |
| Q6 | R, tag = ISSUE, C != none | `ISSUE\|CC001\|MAJOR\|1\|m` | an issue |

`not R` decomposes into c2, c3, d1 and d2 — and c1, which no input satisfies.
**Nine leaves, eight feasible.**

### 4. Finding 1 — the third dead branch in the project, and the first dead by type

`parse_record_line` raises `ValueError` for a `None` line, and its docstring
argues the case at length: *"data faults return, caller faults raise… this is
the only function in the project that splits the difference."*

`load_history` is its only caller. The lines come from
`handle.read().splitlines()`, whose postcondition is a list of strings. **No
file makes that branch reachable**, so the distinction US34 drew has, today,
exactly zero live instances through the pipeline.

That does not make the guard wrong — a future caller could pass `None`, and the
guard is what would tell them so. It makes the claim untested by anything but a
direct call, which US34's own black-box suite does make.

**The proof is of a different kind from the project's other two dead branches.**
US13 `nesting_penalty` and US09 `scan_file` both had guards no integer could
satisfy, and the proof was arithmetic — a system with no model. Here the proof is
a postcondition: `splitlines` returns strings. There is no inequality to solve
and no solver to refuse.

| Dead branch | Story | Proof |
|---|---|---|
| the penalty guard | US13 | arithmetic — UNSAT |
| `relative > 0` | US09 | arithmetic, from loop ordering — UNSAT |
| `line is None` | US36b | **type — a postcondition** |

Three dead branches, two proved by arithmetic and one by type, and the type
argument is both the cheapest and the strongest.

### 5. Finding 2 — the one path condition that contradicts itself in plain English

Q1 is reached when **the line could not be parsed and its first field says
REPORT**. Read aloud that is a contradiction; as a path condition it is
consistent, because `parse_record_line` rejects for four reasons and only one of
them — c2 — concerns the tag. A line can carry a sound tag and unsound numbers,
and that is the ordinary case for a half-written file.

The decision has to exist. A rejected REPORT line starts a review that cannot be
built, so the FUNC and ISSUE lines after it must be rejected rather than
attached to the previous review. Without b2 the counts would still balance and
the history would be quietly wrong.

**Its limit is exactly the clause it tests.** When the damage reaches the tag
field itself, Q1's condition is false, the line falls to Q2, and C is left open
— so a damaged REPORT's followers join the *previous* review. It is the same
shape of fault as US34's tag asymmetry and the same cause: **the tag is the only
thing in this format that nothing cross-checks.**

### 6. Finding 3 — four ways to be unreadable, one number to report them

c2, c3, d1 and d2 are four disjoint, independently satisfiable conditions that
converge on the same two leaves. The function returns a count, so a caller
comparing it against what `save_review` reported learns **how much** of a history
has decayed and nothing about **why**.

The story asked for decay detection, and this is detection, not diagnosis. A
caller wanting the reason would need the rejected lines themselves — and a
function returning every bad line would hand its caller the problem US33's
format was designed to contain.

### 7. Finding 4 — the accounting identity is an invariant, not a path property

On every feasible path:

    sum(1 + len(records) + len(issues) for each report) + rejected == len(lines)

Every line increments exactly one side: it becomes a report, a record, an
issue, or a rejection. No leaf consumes a line without accounting for it and
none accounts for a line twice.

**The case analysis proves it; walking confirms it eight times.** This is the
second invariant of that kind in the cycle, after US38's fixed line count, and
the two were found the same way — by reading the control flow rather than by
solving a condition. Two in one cycle, after none in two sprints, is worth
noting in the retrospective: the orchestration stories have invariants where the
measurement stories had witnesses.

### 8. Finding 5 — what the tree cannot see

Q3's path condition constrains the tag field and the arity. It says nothing
about whether the two **agree in meaning**, because nothing in the format records
what a line was meant to be beyond its tag.

So a FUNC line whose tag is corrupted to REPORT satisfies Q3 exactly: eight
fields, four numeric, all digits. It starts a new review named after a function
and `rejected` stays at zero. **Every branch behaves correctly and the history is
wrong.** No path-based technique can find this, because there is no incorrect
path. It was found at US34 by comparing a line against what wrote it.

### 9. The concolic walk

Seeded with **a file `save_review` actually wrote** — one review of `a.py`, two
records, one issue, four lines.

| It. | Input file | Leaves | Negated | Next |
|---|---|---|---|---|
| 1 | REPORT, FUNC, FUNC, ISSUE | Q3 Q5 Q5 Q6 | `tag = FUNC` | last line becomes FUNC |
| 2 | REPORT, FUNC, FUNC, FUNC | Q3 Q5 Q5 Q5 | `C != none` | drop the REPORT |
| 3 | FUNC | Q4 | `R` | make it unreadable |
| 4 | junk | Q2 | `F = "REPORT"` | retag it |
| 5 | `REPORT\|a.py\|x\|8\|5\|85\|B\|` | Q1 via d2 | a digit field | empty it |
| 6 | `REPORT\|a.py\|\|8\|5\|85\|B\|` | Q1 via d1 | the arity | shorten it |
| 7 | `REPORT\|a.py\|40\|8\|5` | Q1 via c3 | tag is known | unknown tag |
| 8 | `SUMMARY\|1\|2\|3` | Q2 via c2 | a line exists | empty the file |
| 9 | (empty file) | P3, no lines | `open` succeeds | remove the file |
| 10 | (missing path) | P1 | `FileNotFoundError` | a directory |
| 11 | (a directory) | P2 | none | — |

Eleven iterations, every feasible leaf, no backtracking, **one negation
refused**.

### 10. Finding 6 — the solver's output is a document, not a tuple

Every concolic walk in this project so far negated a condition and asked for an
integer. Here each negation asks for **a file**, and a file must stay consistent
with the conditions its earlier lines already decided.

That changes the cost of a step. Negating line 4's `tag == TAG_FUNC` leaves
lines 1 to 3 fixed — the new input is the old file with one line rewritten.
Negating line 4's `current is none` cannot be done by editing line 4 at all: it
requires that **no earlier line left a review open**, so the prefix changes too,
and iteration 3 drops to a single-line file because that is the smallest input
satisfying the new prefix.

**A path condition over a sequence constrains the whole sequence**, which is the
first structural difference between this walk and the ten before it, and the
reason the walk shrinks rather than grows.

### 11. Finding 7 — the seed is the only input in `save_review`'s range

Iterations 2 to 11 are files **no part of this project can produce**:
`save_review` emits a REPORT line before its records, terminates every line, and
never writes a non-digit into a count. Ten of the eleven inputs are outside the
range of the only writer.

That is the function's purpose rather than a criticism of the walk.
`load_history` exists to survive files `save_review` did not write —
hand-edited, truncated, or left half-flushed by a crash. As a property of the
pair: **`save_review` and `load_history` are inverse on a vanishingly small part
of this function's input space, and the whole of the story's value is in the
rest of it.** The round-trip tests cover the small part; the walk covers the
rest.

### 12. Finding 8 — a third of the walk explored a distinction the function discards

Iterations 5 to 8 change nothing about `load_history`'s own decisions: all four
lines are unreadable and the walk is exploring *why*, inside the callee. From
the caller's point of view they are one leaf visited four times — Finding 3
above.

That is what inlining buys and what it costs. It finds the four causes and
spends four of eleven iterations on a difference the program is designed not to
report. Recorded because the hours matter.

### 13. Finding 9 — the loop needs `k = 2`, and here two is necessary

Every previous bounded loop in this project needed `k = 2` for the *shape* of
the iteration — a second character, a second comma, a second line. This one
needs it for **state**: C is carried between iterations, and an orphan is by
definition a line whose predecessor did not leave a review open.

A single iteration cannot express that. At `k = 1`, b4 is reachable only through
a file whose very first line is a FUNC, and the case the story exists for — a
damaged REPORT followed by its own records — is never reached. **This is the
first loop in the project where `k = 1` would hide a defect rather than merely
prove less**, which is the strongest justification the convention has had.

| Story | Loop | `k = 2` necessary? | Why |
|---|---|---|---|
| US09 | header loop | yes | `_body_end` needs two functions |
| US09 | body loop | yes | duplicates need two lines |
| US33, US36a | append loops | no | no state crosses iterations |
| US18 | validation loops | n/a | trip count constant |
| US36b | the line loop | **yes — for state** | an orphan needs a predecessor |

### 14. Coverage

| Measure | Value |
|---|---|
| Decisions | 9 own, 5 inlined |
| Loops | 1, bounded at `k = 2`, **necessary** |
| Feasible paths | **8 of 9** |
| Dead branches found | **1** — c1, `line is None` |
| Refused negations | **1** — c1, refused on a postcondition rather than UNSAT |
| Invariants proved over all paths | **1** — the line accounting identity |
| Recorded limitations | **1 new** — a tag damaged past recognition mis-attributes orphans |
| Concolic iterations | 11, **no backtracking** |
| Black-box tests | 27 |
| White-box tests | 48 |
| Statement coverage of `core/storage.py` | 100% |

## US32 — `core.history.trend_direction(scores)`

Written 20 December 2026, after the Sprint 3 close. Owner: Harshita (hcg22),
3 points.

**Reinstated from the product backlog**, as Harshita's ninth function. Of her
three dropped stories it is the one belonging to the module she already built:
`compare_scores` (US31) judges two scores, this judges a sequence of them.

### 1. The function, with branches labelled

```python
def trend_direction(scores):
    for score in scores:
        if score < 0 or score > 100: raise ValueError(...)   # b1, compound
    if not scores:        return NO_DATA                     # b2
    if len(scores) == 1:  return SINGLE                      # b3
    first, last = scores[0], scores[-1]
    if last > first:      return RISING                      # b4
    if last < first:      return FALLING                     # b5
    for score in scores[1:-1]:
        if abs(score - first) > LARGE_CHANGE: return VOLATILE  # b6
    return FLAT
```

### 2. Symbolic inputs and the tree

A symbolic sequence S of symbolic integers. Writing n for its length, F for
S[0], L for S[-1] and M for S[1:-1]:

| Path | Condition | Witness | Returns |
|---|---|---|---|
| P1 | some s in S: `s < 0 or s > 100` | `[50, 101]` | ValueError |
| P2 | all valid, `n = 0` | `[]` | NO_DATA |
| P3 | all valid, `n = 1` | `[62]` | SINGLE |
| P4 | `n >= 2, L > F` | `[62, 70, 81]` | RISING |
| P5 | `n >= 2, L < F` | `[81, 70, 62]` | FALLING |
| P6 | `L = F`, **some** m in M: `|m − F| > 10` | `[62, 90, 62]` | VOLATILE |
| P7 | `L = F`, **every** m in M: `|m − F| <= 10` | `[62, 62, 62]` | FLAT |

**Seven leaves, seven feasible.** Fourth function in the project with no
infeasible leaf, after US18, US06 and US16 — all four written in this cycle,
all four calling nothing.

### 3. Finding 1 — the only function here whose answer depends on a set

Every other graded function in this project reads a fixed number of integers.
This reads a sequence of unknown length, and **two of its path conditions
quantify over it**: P6 existentially, P7 universally.

That changes what a witness is. For P1 to P5 a witness is a short list and the
condition is a comparison. For P7 no single input proves the condition in
general — only that it holds for that input. The suite handles it the way the
technique allows: **bounded exhaustion**, enumerating every three-element
history with equal ends and a middle from 0 to 100, and checking each against
the quantifier directly.

Bounded exhaustion is the honest substitute for a proof when a path condition
has a quantifier in it, and this is the only place in the project that needed
one.

### 4. Finding 2 — MC/DC on the one compound condition

`score < 0 or score > 100` is a decision with two conditions. Branch coverage
is satisfied by two tests that never show the conditions are independent;
**MC/DC needs three.**

| Case | score | `score < 0` | `score > 100` | decision |
|---|---|---|---|---|
| A | 50 | F | F | F |
| B | −1 | **T** | F | **T** |
| C | 101 | F | **T** | **T** |

B against A isolates the first condition, C against A the second. A suite with
only B and C covers both branches and **proves nothing about either
condition** — which is exactly why the brief asks for MC/DC rather than branch
coverage, and this is the project's clearest small example of the difference.

Third compound condition in the project, after `rule_comment_ratio`'s
identical range check and `scan_file`'s `body and classify_line(...)`.

### 5. Finding 3 — P6 is empty at two elements

`M` is `S[1:-1]`, empty when `n = 2`. An existential over an empty set is
false, so **a two-review history with equal scores is always FLAT and can never
be VOLATILE**, whatever the two scores are. VOLATILE needs three reviews.

Not a defect — two reviews have nothing between them to be volatile about —
but a reachability fact no example in the black-box suite turns on, and one
the concolic walk never found. See Finding 6.

### 6. Finding 4 — reversal symmetry, proved from the path conditions

Reversing S exchanges F and L and leaves M unchanged as a set:

| Path | Under reversal |
|---|---|
| P4 `L > F` | becomes `F > L`, which is P5 |
| P5 | becomes P4 |
| P6, P7 | `L = F` still, M unchanged — fixed |

**RISING and FALLING swap; the other five are fixed points.** The random suite
checks it over 300 generated histories; the argument settles it for all of
them, and it fails immediately for an implementation comparing consecutive
scores or fitting a slope rather than reading the two ends.

### 7. Finding 5 — validation quantifies over the whole sequence

P1 is checked over every element before any other decision is reached, so the
function is O(n) even though the answer depends on three elements, and a
thousand-entry history with one bad score raises rather than answering.

The alternative — validate only the elements actually read — would be faster
and would let a partially corrupt history produce a plausible answer. **For a
function whose input may come from a file `load_history` recovered in part,
checking everything is the right call**, and it is the instinct that made
`parse_record_line` reject a line rather than guess at it.

### 8. The concolic walk

Seeded with `[62, 70, 81]` — three improving reviews, what a history looks
like when someone is acting on the tool's findings.

| It. | Input | Path | Negated | Next |
|---|---|---|---|---|
| 1 | `[62, 70, 81]` | P4 | `L > F` | `[62, 70, 62]` |
| 2 | `[62, 70, 62]` | P7 | every m is steady | `[62, 90, 62]` |
| 3 | `[62, 90, 62]` | P6 | `L = F` | `[81, 70, 62]` |
| 4 | `[81, 70, 62]` | P5 | `n >= 2` | `[62]` |
| 5 | `[62]` | P3 | `n = 1` | `[]` |
| 6 | `[]` | P2 | `n = 0` | `[50, 101]` |
| 7 | `[50, 101]` | P1 | none | — |

Seven iterations, seven paths, no backtracking, no refused negation.

**The solver's output is a sequence, and the walk shortens it.** Iterations 4
to 6 go from three elements to one to none, because the shortest sequence
satisfying each new prefix is the easiest to write down. That makes **four
kinds of solver output across the project** — a tuple of integers (US18), a
document (US36b), a dialogue (US39), and now a sequence of measurements.

**Iteration 2 is the only negation that needed a position as well as a value.**
Negating a comparison changes one element; negating a *universal* needs an
existential witness, so the solver had to choose where as well as what. With a
longer seed it would have had a choice and any choice works. A negated
universal has many witnesses; a negated comparison has one.

**P2 and P3 were reached by deleting elements, not by changing them.** No
assignment to any position of a three-element list produces an empty or
one-element list. That is US36b's point about sequences arriving from the other
direction: there a path condition forced the walk to rewrite earlier lines,
here it forces a change of length.

### 9. Finding 6 — path coverage is not case coverage

Every input the walk produced has three elements, one, or none. **It never
generated a two-element history** — the one case where P6 is unreachable —
because nothing in the chain of negations required it.

So the walk achieved complete path coverage while missing a documented
reachability result. **This is the project's cleanest example of the
distinction**: seven of seven paths, and a case the technique had no reason to
find. The symbolic analysis states it and the black-box suite pins it.

### 10. Finding 7 — nothing calls it

The menu's option 3 lists a history and does not describe it; nothing extracts
a sequence of scores for this function to read. **US32 is unreachable from
`main`.** The same holds for US06 and US16 — see US06 §7.

### 11. Coverage

| Measure | Value |
|---|---|
| Decisions | 6, one of them compound |
| MC/DC cases for the compound condition | **3**, all present |
| Loops | 2, both input-dependent, bounded at `k = 2` |
| Feasible paths | **7 of 7** |
| Quantified path conditions | **2** — the only ones in the project |
| Dead branches found | 0 |
| Refused negations | 0 |
| Reachability results invisible to the walk | **1** — P6 empty at `n = 2` |
| Concolic iterations | 7, no backtracking |
| Callers in the runtime | **0** |
| Black-box tests | 31 |
| White-box tests | 49 |
| Statement coverage of `core/history.py` | 100% |

**This completes Harshita's nine functions**: US28, US29, US30, US31, US33,
US34, US36a, US36b and US32 — and with it, **every member of the team has
nine.**
