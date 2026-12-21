# Symbolic Execution and Concolic Testing — gsk17 (Gunjan)

Member M1, scanning and line metrics. One section per function, US01 to US09.

Method follows [WORKED-EXAMPLE.md](WORKED-EXAMPLE.md): label every branch, draw the
symbolic execution tree, express each leaf's path condition as a conjunction, solve it for
a concrete witness, then run concolic execution from an arbitrary seed and negate branches
until the frontier is empty.

---

## US01 — `core.scanner.classify_line(line)`

### 1. The function, with branches labelled

```python
def classify_line(line):
    stripped = line.strip()
    if stripped == "":              # b1
        return "blank"
    if stripped.startswith("#"):    # b2
        return "comment"
    return "code"                   # b3 (implicit else)
```

### 2. Symbolic input

Let `S` be a symbolic string standing for `line`. The symbolic state on entry is
`{line -> S}` with path condition `true`.

The function immediately derives `T = strip(S)`, the input with leading and trailing
whitespace removed. Every branch tests `T`, not `S`, so the path conditions are expressed
over `T` and each witness is then any `S` whose strip is that `T`.

**A note on the domain.** This is one of the few functions in the project whose input is a
string rather than an integer, so its path conditions are predicates over strings —
`T = ε`, `T[0] = '#'` — rather than the linear integer constraints seen elsewhere. That is
exactly why the architecture confines string handling to `scanner` and `formatter` and has
every later stage consume integers: integer path conditions are solvable mechanically,
string ones have to be reasoned about. The tree here stays small enough that the reasoning
is short.

### 3. Symbolic execution tree

```
                        PC: true
                        T = strip(S)
                        [b1] T = ε ?
                       /              \
                 true /                \ false
                     /                  \
             P1: "blank"            PC: T ≠ ε
             PC: T = ε              [b2] T[0] = '#' ?
                                   /              \
                             true /                \ false
                                 /                  \
                      P2: "comment"             P3: "code"
                      PC: T ≠ ε                 PC: T ≠ ε
                       and T[0] = '#'            and T[0] ≠ '#'
```

Three leaves, three paths, no infeasible path. The tree is a chain rather than a bush
because each branch returns immediately, so there is no path that passes through both `b1`
and `b2` as true.

### 4. Path conditions and solved witnesses

| Path | Path condition | Witness `S` | `T = strip(S)` | Returns |
|---|---|---|---|---|
| P1 | `strip(S) = ε` | `""` | `ε` | `blank` |
| P1' | `strip(S) = ε` | `"   \t "` | `ε` | `blank` |
| P2 | `strip(S) ≠ ε ∧ strip(S)[0] = '#'` | `"# a comment"` | `# a comment` | `comment` |
| P2' | same | `"    # indented"` | `# indented` | `comment` |
| P3 | `strip(S) ≠ ε ∧ strip(S)[0] ≠ '#'` | `"    return x"` | `return x` | `code` |
| P3' | same | `"x = 1  # trailing"` | `x = 1  # trailing` | `code` |

**Working for P1'.** The condition `strip(S) = ε` is satisfied by any `S` drawn entirely
from the whitespace set `{' ', '\t', '\n', '\r', '\f', '\v'}`, including the empty string.
Two witnesses are taken rather than one — `""` and `"   \t "` — because they exercise
different parts of `strip`: the first never enters its loop, the second strips a mixture of
space and tab. The specification treats them identically, and the test records that it does.

**Working for P3'.** `"x = 1  # trailing"` is the witness that distinguishes this function
from a naive one. A hash appears in the string, so an implementation testing
`'#' in stripped` rather than `stripped.startswith('#')` would wrongly take P2. The path
condition `strip(S)[0] ≠ '#'` is what forbids that, and this witness is the test that
catches it.

**Why P2' matters.** `strip` removes the leading whitespace *before* `b2` tests the first
character, so an indented comment satisfies `T[0] = '#'` even though `S[0]` is a space.
Had the implementation tested `line.startswith("#")` instead of `stripped.startswith("#")`,
this path would be unreachable and every indented comment would be misclassified as code.

### 5. Concolic execution

Concolic execution runs on a concrete input while collecting the symbolic path condition,
then negates the last unexplored branch and solves for the next input. Seeded with an
arbitrary `"x = 1"`:

| It. | Concrete input | Path taken | Collected PC | Branch negated | Next input |
|---|---|---|---|---|---|
| 1 | `"x = 1"` | P3 → `code` | `T ≠ ε ∧ T[0] ≠ '#'` | `T[0] ≠ '#'` → `T[0] = '#'` | `"#x"` |
| 2 | `"#x"` | P2 → `comment` | `T ≠ ε ∧ T[0] = '#'` | backtrack to b1: `T ≠ ε` → `T = ε` | `""` |
| 3 | `""` | P1 → `blank` | `T = ε` | none left | — |

Three iterations, three paths, **100% path coverage**. The frontier empties after the third
iteration because the function contains no loops, so its execution tree is finite and of
depth two.

Solving the negated conditions by hand:

- Iteration 1 → 2: need `T ≠ ε ∧ T[0] = '#'`. Any string whose first non-whitespace
  character is a hash satisfies it; `"#x"` is the shortest.
- Iteration 2 → 3: need `T = ε`, so the input must be whitespace only; `""` is the shortest.

### 6. Resulting test cases

The six witnesses in section 4 become the white-box test cases, each commented with the
path condition it discharges:

- `gsk17/test/whitebox/branch_coverage/test_classify_line.py` — one test per branch
  outcome, so that `b1` and `b2` are each taken and not taken
- `gsk17/test/whitebox/symbolic_execution/test_classify_line.py` — one test per solved
  path condition
- `gsk17/test/whitebox/concolic_testing/test_classify_line.py` — the three iterations in
  order, which together drive every path from a single arbitrary seed

### 7. Coverage

| Measure | Value |
|---|---|
| Paths in the tree | 3 |
| Paths tested | 3 |
| Infeasible paths | 0 |
| Branch outcomes (`b1` true/false, `b2` true/false) | 4 of 4 |
| Statement coverage of `classify_line` | 100% |

Command:

```bash
python -m coverage run -m pytest gsk17/test/whitebox
python -m coverage report -m
```

---

## US02 — `core.scanner.count_leading_spaces(line, tab_width)`

This is the awkward analysis in the project, and the reason is worth stating
before the tree: **this function's path conditions are not linear integer
constraints.**

Every other function analysed here takes integers and compares them with `<`,
`<=` and `==`, so each path condition is a conjunction of linear inequalities
that solves by inspection. This one branches on **character equality** —
`c == " "`, `c == "\t"` — over a symbolic string of unknown length. The
constraints are therefore over a *sequence* of symbolic characters, and the
returned value is a symbolic *expression* in `W = tab_width` rather than a
constant.

That is not a flaw in the design; it is the boundary of it. `core/scanner.py` is
the only module that reads text, and everything downstream consumes the integers
it produces — which is precisely why the rest of this project's symbolic
analyses are tractable by hand. **This module is where the text stops**, and the
cost of that decision is visible here and nowhere else.

### 1. The function, with branches labelled

```python
def count_leading_spaces(line, tab_width):
    if tab_width < 1:              # b1
        raise ValueError(...)
    width = 0
    for character in line:         # L   the character loop
        if character == " ":       # b2
            width = width + 1
        elif character == "\t":    # b3
            width = width + tab_width
        else:                      # b4  (implicit else)
            break
    return width
```

b2, b3 and b4 are an if/elif/else, so the three arms are mutually exclusive and
each iteration takes exactly one.

### 2. Symbolic inputs

`W` for `tab_width`, and `c0`, `c1`, `c2`, … for the characters of the line.

Each `ci` ranges over **three equivalence classes**, because the code can only
distinguish three: space, tab, and anything else. That reduction is what makes
the analysis possible at all — the character domain is otherwise unbounded, but
no path condition can refer to any property of a character beyond which of those
three classes it falls into.

### 2a. Bounded unrolling

As with US12 the loop makes the tree infinite, so the unrolling is bounded at
**k = 2** — lines of 0, 1 and 2 leading characters. k = 2 is sufficient because
it exhibits every pairing of the three arms, and a third character adds no new
decision.

### 3. Symbolic execution tree, bounded at k = 2

```
                  PC: true
                  [b1] W < 1 ?
                 /            \
           true /              \ false
               /                \
      P1: ValueError        PC: W >= 1
      PC: W < 1             [L] any characters ?
                           /                  \
                 exhausted/                    \ taken
                         /                      \
                   P2: 0                   which arm for c0 ?
                   (empty line)          /         |         \
                                   b2 " "      b3 "\t"      b4 other
                                       |           |            |
                                 width = 1   width = W      P3: 0
                                       |           |         (break)
                              [L] more chars ?   [L] more chars ?
                              /     |     \       /     |     \
                        exhausted  " "  "\t"  exhausted " "  "\t"
                        or other        |     or other       |
                            |          |         |           |
                      P4/P6: 1    P8: 2   P9: 1+W  P5/P7: W  P10: W+1
                                                             P11: 2W
```

Eleven paths at k = 2.

### 4. Path conditions and solved witnesses

| Path | Path condition | Witness | Returns |
|---|---|---|---|
| P1 | `W < 1` | `("  x", 0)` | `ValueError` |
| P2 | `W >= 1`, line empty | `("", 4)` | `0` |
| P3 | `W >= 1`, `c0` = other | `("x", 4)` | `0` |
| P4 | `W >= 1`, `c0 = " "`, line ends | `(" ", 4)` | `1` |
| P5 | `W >= 1`, `c0 = "\t"`, line ends | `("\t", 4)` | `W` |
| P6 | `W >= 1`, `c0 = " "`, `c1` = other | `(" x", 4)` | `1` |
| P7 | `W >= 1`, `c0 = "\t"`, `c1` = other | `("\tx", 4)` | `W` |
| P8 | `W >= 1`, `c0 = c1 = " "` | `("  ", 4)` | `2` |
| P9 | `W >= 1`, `c0 = " "`, `c1 = "\t"` | `(" \t", 4)` | `1 + W` |
| P10 | `W >= 1`, `c0 = "\t"`, `c1 = " "` | `("\t ", 4)` | `W + 1` |
| P11 | `W >= 1`, `c0 = c1 = "\t"` | `("\t\t", 4)` | `2W` |

**The general shape.** A prefix of *m* spaces and *n* tabs, terminated either by
a non-whitespace character or by the end of the line, returns **m + nW**. The
eleven bounded paths are the m + n ≤ 2 instances of that expression, and the
inductive step is asserted in the test file for m, n up to 4.

**Witnesses for P5, P9, P10 and P11 are asserted at two values of `W`.** Those
paths return expressions containing `W`, so a single assertion at `W = 4` cannot
distinguish `W` from the constant 4, nor `2W` from 8. The test file checks each
at two tab widths for that reason.

### 4a. Finding 1 — the two whitespace arms commute

P9 and P10 are **different paths with different path conditions**, but both
return `1 + W`. Accumulation is addition, which is commutative, so the *order*
of spaces and tabs within the prefix cannot affect the result — only the counts
can.

That is a property of the returned symbolic expression, not something a set of
examples could establish. It is also exactly what the random-based black-box
test asserts by sampling (`test_adding_n_spaces_to_the_front_adds_exactly_n`
and the mixed-prefix invariant): the two techniques reach the same conclusion
from opposite directions, one by derivation and one by experiment.

### 4b. Finding 2 — a code line always measures zero

P3 is the **only** path reachable when `c0` is neither space nor tab, and it
returns `0` before the accumulator is ever touched.

So `count_leading_spaces` and `classify_line` (US01, same module) agree **by
construction**: a line that `classify_line` reports as code starting in column
one always measures 0 indentation. Two functions are consistent because of their
path structure, not because anyone tested the combination — which is the kind of
claim worth having before the two are composed in `scan_file` (US09, Sprint 3).

### 4c. Finding 3 — the function is total in `tab_width` above 1

**No path condition mentions an upper bound on `W`.** The guard at b1 is the
only constraint on `W` in the entire tree, so there is no tab width, however
large, that reaches a different path or a different arm. The function is total
in its second argument for every `W >= 1`.

This matters for the threshold-editing menu planned in Sprint 3: no validation
beyond `W >= 1` is needed, and that is now a derived fact rather than an
assumption.

**No infeasible paths.** Every path condition above is satisfiable, and the
witness column names an input for each.

### 5. Concolic execution

Concolic execution fits this function **better** than pure symbolic execution
does, and for a specific reason: the concrete run fixes the characters, so each
iteration branches on a known value and the solver only has to pick the *next*
character rather than reason about a symbolic string. The awkward string
constraints described above mostly disappear.

Seeded with `("  \tx = 1", 4)` — two spaces, a tab, then code. A real line of
indented Python, chosen over a minimal input so that the first run exercises all
three arms:

| It. | Input | Path | Collected PC | Branch negated | Next input |
|---|---|---|---|---|---|
| 1 | `("  \tx = 1", 4)` | → 6 | `W>=1, c0=" ", c1=" ", c2="\t", c3=other` | `c0 == " "` → tab arm | `("\t \tx", 4)` |
| 2 | `("\t \tx", 4)` | → 9 | `W>=1, c0="\t", c1=" ", c2="\t", c3=other` | `c1 == " "` → else arm | `("\tx", 4)` |
| 3 | `("\tx", 4)` | P7 → 4 | `W>=1, c0="\t", c1=other` | `c0 == "\t"` → else arm | `("x", 4)` |
| 4 | `("x", 4)` | P3 → 0 | `W>=1, c0=other` | nothing left at this length; **shrink** | `("", 4)` |
| 5 | `("", 4)` | P2 → 0 | `W >= 1` | `W >= 1` → `W < 1` | `("", 0)` |
| 6 | `("", 0)` | P1 | `W < 1` | none left | — |

Six iterations. Each negates the **earliest** branch that still has an
unexplored arm, which is why the walk shortens the whitespace prefix as it goes
rather than lengthening it.

**A three-way branch needs two negations per position, not one.** `c == " "` and
`c == "\t"` are separate decisions in an if/elif, so negating the space arm
leaves *both* the tab arm and the else arm unexplored. Iterations 1 to 3 work
through them in order for `c0`, which is why the walk visits the same character
position three times before moving on. A two-valued branch would have needed one
negation per position; this one needs two, and the iteration count reflects it.

**Character equality is cheap to solve here.** Negating `c0 == " "` requires
only "some character that is not a space", and the solver has a three-class
alphabet to choose from. Each negation therefore has at most two candidate
answers, and the walk is finite per position even though the character domain is
not. That three-class reduction, introduced in section 2, is what makes the
whole technique applicable to a string-handling function.

**What the walk does not reach.** Paths P8 to P11 — every bounded path with
*exactly two* leading whitespace characters — are reached only by the seed, which
has three. The walk shortens the prefix monotonically and never extends it, so
once it drops below that length it cannot generate a two-whitespace line. Those
four paths are covered in `symbolic_execution/`, where the bound is chosen
deliberately rather than arrived at by negation. Reported here rather than
papered over, for the same reason as the missing P2 in the US12 walk: the walk's
reach is a fact about the technique, and concealing it would make the coverage
table a worse piece of evidence, not a better one.

### 6. Resulting test cases

| File | Contents |
|---|---|
| `gsk17/test/whitebox/branch_coverage/test_count_leading_spaces.py` | nine outcomes: the guard, both loop exits, all three arms, and the break stopping accumulation |
| `gsk17/test/whitebox/symbolic_execution/test_count_leading_spaces.py` | one test per bounded path, all three findings, and the m + nW generalisation |
| `gsk17/test/whitebox/concolic_testing/test_count_leading_spaces.py` | the six iterations, plus the single-character-change property of each negation |

### 7. Coverage

| Measure | Value |
|---|---|
| Unrolling bound | k = 2 |
| Paths in the bounded tree | 11 |
| Paths tested | 11 |
| Paths reached by the concolic walk | 6 of 11; P8–P11 covered symbolically |
| Infeasible paths | 0 |
| Branch outcomes | 7 of 7 |
| Statement coverage of `count_leading_spaces` | 100% |

---

## US07 — `core.scanner.is_function_header(line)`

Like US02 this function branches on string properties rather than on integers,
but unlike US02 it has **no loop** — so the tree is finite and complete, and no
bounding is needed. That makes it the cleanest demonstration in the project of
symbolic execution over a non-numeric domain.

### 1. The function, with branches labelled

```python
def is_function_header(line):
    stripped = line.strip()
    if stripped.startswith("#"):              # b1
        return False
    if "(" not in stripped:                   # b2
        return False
    if stripped.startswith("def "):           # b3
        return True
    if stripped.startswith("async def "):     # b4
        return True
    return False                              # b5 (implicit else)
```

### 2. Symbolic inputs

One symbolic string `S`, with `T = S.strip()`.

**The function can observe only four properties of `T`**, so those are the only
atoms any path condition can contain:

| Atom | Meaning |
|---|---|
| `h` | `T` starts with `"#"` |
| `p` | `T` contains `"("` |
| `d` | `T` starts with `"def "` |
| `a` | `T` starts with `"async def "` |

Everything else about the string — its length, its remaining characters, the
contents of the parameter list, whether it is valid Python at all — is invisible
to the function and therefore absent from every path condition.

**That reduction is what makes the analysis finite over an infinite input
domain.** The input space is all strings; the space the function can
*distinguish* is at most `2⁴ = 16` combinations of four booleans, of which
several are unsatisfiable. This is the same technique as the three-class
character reduction in US02, applied to a whole line rather than to one
character.

### 3. Symbolic execution tree

```
                      PC: true
                      [b1] h ?
                     /         \
               true /           \ false
                   /             \
            P1: False        PC: not h
            PC: h            [b2] not p ?
                            /            \
                      true /              \ false
                          /                \
                   P2: False          PC: not h and p
                   PC: not h, not p   [b3] d ?
                                     /        \
                               true /          \ false
                                   /            \
                            P3: True       [b4] a ?
                                           /       \
                                     true /         \ false
                                         /           \
                                  P4: True       P5: False
```

Five leaves, five paths.

### 4. Path conditions and solved witnesses

| Path | Path condition | Witness | Returns |
|---|---|---|---|
| P1 | `h` | `"# def commented_out():"` | `False` |
| P2 | `not h and not p` | `"def no_parens:"` | `False` |
| P3 | `not h and p and d` | `"def withdraw(self, amount):"` | `True` |
| P4 | `not h and p and not d and a` | `"async def fetch(url):"` | `True` |
| P5 | `not h and p and not d and not a` | `"total = compute(x, y)"` | `False` |

**The P1 witness deliberately carries a parenthesis and a keyword.** It would
satisfy P3 were b1 not evaluated first, which is what makes it a witness for
P1 rather than an arbitrary comment. A witness like `"# hello"` would satisfy
the path condition but demonstrate nothing about the ordering.

**The P2 witness is a definition.** `"def no_parens:"` has the keyword and
fails only on the parameter list, so it isolates b2 from b3.

### 4a. Finding 1 — the result is a conjunction, so guard order cannot change it

Collecting the two `True` paths:

```
result  =  not h  and  p  and  (d or a)
```

A conjunction of three independent conditions. Conjunction is commutative, so
**reordering b1 to b4 can change which path an input takes, but never what the
function returns.**

The three `False` leaves partition the complement exactly — no overlap, no gap:

| | Path condition |
|---|---|
| P1 | `h` |
| P2 | `not h and not p` |
| P5 | `not h and p and not d and not a` |

Every string satisfies **exactly one** of the five path conditions. The function
is total; there is no input for which it fails to return.

This is worth deriving rather than assuming, because the guards *look*
order-sensitive. A reader may suspect that testing for `"#"` after the keyword
tests would change the answer for `"# def f():"`. It would change the path — P5
instead of P1 — and not the result. The analysis settles that, and the
black-box tests could not.

### 4b. Finding 2 — `startswith` is load-bearing and `in` would be wrong

`"async def "` **contains** `"def "`, but not at position 0:

```
"async def fetch(url):"      startswith("def ") -> False      "def " in T -> True
```

With `in` instead of `startswith`, b3 would capture every coroutine definition
and b4 would become dead code. That much is harmless, since both return `True`.
But `in` also accepts strings where `"def "` appears anywhere at all:

```
"x = my def (y)"             startswith("def ") -> False      "def " in T -> True
```

which is not a definition and must return `False`. So the two tests are **not
interchangeable**, and the difference is demonstrable rather than hypothetical.

**P4 existing as a separate path from P3 is the structural evidence that
`startswith` was used.** Under `in`, P4 would be unreachable.

### 4c. Finding 3 — `d` and `a` are mutually exclusive, so the tree has five leaves and not six

No string starts with both `"def "` and `"async def "`. The combination
`d and a` is unsatisfiable, so the tree has no leaf for it.

The missing sixth leaf is an **infeasible path**, not an untested one, and it
follows from the atoms being logically linked: `a` implies `not d`. Section 5
shows that linkage has a consequence for the concolic walk.

### 4d. Finding 4 — the empty string needs no special case

`"(" not in ""` is true, so the empty string takes **P2** and returns `False`.

There is no length check anywhere in the function, and none is needed: the guard
that rejects `"def no_parens:"` also rejects `""`, for the same reason. A
derived property rather than a deliberate design decision, and worth recording
so that a later refactor does not add a redundant emptiness guard believing one
to be missing.

### 5. Concolic execution

Seeded with `"def withdraw(self, amount):"` — a real method header from the
design notes, chosen over a minimal input so the first run takes the path the
function exists to recognise.

| It. | Input | Path | Collected PC | Negated |
|---|---|---|---|---|
| 1 | `"def withdraw(self, amount):"` | P3 → True | `not h, p, d` | `d` |
| 2 | `"async def withdraw(self):"` | P4 → True | `not h, p, !d, a` | `a` |
| 3 | `"total = withdraw(self)"` | P5 → False | `not h, p, !d, !a` | `p` |
| 4 | `"total = withdraw"` | P2 → False | `not h, !p` | `h` |
| 5 | `"# total = withdraw"` | P1 → False | `h` | none left |

Five iterations, five paths, **100% path coverage** — and unusually, **with no
backtracking at all.**

That is a consequence of the tree being a **chain** rather than a bush: every
decision has exactly one child that continues, so negating the deepest branch
always lands on a fresh leaf and the stack never has to be unwound. Compare the
US29 walk, which backtracks four times, or US12's, which backtracks twice and
then needs two manual shrink steps because loop length is not a branch
condition.

### 5a. Solving a string constraint is a search, not arithmetic

This is the honest difficulty of the technique on string-handling code.

Negating `T.startswith("def ")` yields "some string not beginning with those
four characters, which still contains `(` and does not begin with `#`". That is
not an equation. There is no solver that returns *the* answer; there is a space
of answers, and something has to choose.

What makes it tractable is the reduction from section 2: the function observes
only four booleans, so the constraint is over four booleans rather than over
characters. Choosing a representative string for a given combination is then
mechanical.

**The strings in this walk were therefore constructed, not computed**, and each
is the minimal edit to its predecessor that flips the negated atom:

| Step | Edit | Effect |
|---|---|---|
| 1 → 2 | prefix `"async "` | `d` false, `a` true |
| 2 → 3 | replace the keyword | neither `d` nor `a` |
| 3 → 4 | drop the parentheses | `p` false |
| 4 → 5 | prefix `"# "` | `h` true |

### 5b. One step flips two atoms, and that is Finding 3 seen from the walk

Step 1 → 2 changes **two** atoms, not one. It cannot do otherwise: `a` implies
`not d`, so there is no input that flips `d` alone and still reaches P4.

That is section 4c's unsatisfiable combination observed dynamically, and it is a
real limit on what a negation step can promise. **A solver can be asked to flip
one branch condition, but where two conditions are logically linked, its answer
flips both.** Every other step in this walk flips exactly one atom, and the test
file asserts both halves of that — the exception at step 1 → 2 and the rule
everywhere else.

The practical consequence: a walk that assumed one-atom-per-step would conclude
that a path had been skipped. It had not. The path that appears to be missing
does not exist.

### 6. Resulting test cases

| File | Contents |
|---|---|
| `gsk17/test/whitebox/branch_coverage/test_is_function_header.py` | the five leaves, plus the empty line reaching b2 and the break on an indented comment |
| `gsk17/test/whitebox/symbolic_execution/test_is_function_header.py` | one test per path, all four findings, and the partition checked by counting satisfied conditions |
| `gsk17/test/whitebox/concolic_testing/test_is_function_header.py` | the five iterations, the atom-flip property, and the absence of backtracking |

Finding 1 is asserted by evaluating the derived expression
`(not h) and p and (d or a)` independently and comparing it against the function
across twenty strings chosen to make each atom true and false in combination —
a derivation checked against the code, rather than the code checked against
itself.

### 7. Coverage

| Measure | Value |
|---|---|
| Paths in the tree | 5 |
| Paths tested | 5 |
| Infeasible paths found | **1** — `d and a` unsatisfiable |
| Concolic backtracking steps required | **0** |
| Branch outcomes | 9 of 9 |
| Statement coverage of `is_function_header` | 100% |

---

## US04 — `core.line_metrics.comment_ratio_percent(comment_lines, code_lines)`

After US01 (string properties) and US02 (a loop needing k=2 unrolling), this is
the first of this member's functions whose path conditions are **linear
arithmetic over two integers**. No bounding is needed, no search is needed, and
every constraint below is solved by hand rather than sampled.

### 1. The function, with branches labelled

```python
def comment_ratio_percent(comment_lines, code_lines):
    if comment_lines < 0:                       # b1
        raise ValueError(...)
    if code_lines < 0:                          # b2
        raise ValueError(...)
    counted = comment_lines + code_lines
    if counted == 0:                            # b3
        return 0
    return comment_lines * 100 // counted       # b4 (implicit else)
```

### 2. Symbolic inputs

Two symbolic integers, `C` for `comment_lines` and `K` for `code_lines`, with
the derived term `N = C + K`.

### 3. The execution tree

The tree is a **chain** — each decision has one child that continues — so there
are four leaves and four paths, and each path condition extends its
predecessor's negation.

| Path | Path condition | Witness | Returns |
|---|---|---|---|
| P1 | `C < 0` | `(-1, -1)` | ValueError, `comment_lines` |
| P2 | `C >= 0, K < 0` | `(0, -1)` | ValueError, `code_lines` |
| P3 | `C >= 0, K >= 0, N == 0` | `(0, 0)` | `0` |
| P4 | `C >= 0, K >= 0, N > 0` | `(28, 142)` | `C * 100 // N` |

### 4. Finding 1 — P3's path condition has exactly one solution

Two non-negative integers summing to zero are both zero, so the empty-file
branch is reachable by **precisely one input out of an infinite domain**, while
every other leaf is reachable by infinitely many.

That changes what a test of the branch means. Equivalence partitioning picks a
representative and accepts the risk that the representative is untypical; here
there is no rest of the partition, so the single test is exhaustive over it and
no boundary analysis around it is possible, because the partition has no
interior. It also means the branch cannot be entered by accident in production:
only a genuinely empty file arrives there.

### 5. Finding 2 — `== 0` and `<= 0` are interchangeable at b3, but only because of b1 and b2

The guard reads like a deliberately narrow test where a defensive programmer
would write `<= 0`. Symbolically the two are equivalent, because the path
condition reaching b3 already contains `C >= 0 and K >= 0`, which makes `N < 0`
unsatisfiable. The branch `N <= 0 and N != 0` is an **infeasible path**.

The equivalence is inherited from the validations and is not intrinsic. Delete
b1 and the two forms diverge:

| Input | `N` | with `== 0` | with `<= 0` |
|---|---|---|---|
| `(5, -5)` | 0 | returns 0 | returns 0 |
| `(5, -10)` | −5 | `500 // -5` = **−100** | returns 0 |

So the current code is correct, and correct *conditionally* — the condition
being three lines above it. Recorded because the two validations look like
input hygiene and are in fact load-bearing for the arithmetic below them.

### 6. Finding 3 — 100 is returned if and only if `K == 0`

Solving the leaf expression rather than sampling it:

```
C * 100 // N == 100
  <=> C * 100 >= 100 * N              (floor division)
  <=> C * 100 >= 100 * (C + K)
  <=> 0 >= 100 * K
  <=> K <= 0
```

With P4's `K >= 0` that gives `K == 0`, and with `N > 0` it gives `C >= 1`. The
path condition for a returned 100 is exactly **`C >= 1 and K == 0`** — a file
of comments and nothing else.

The docstring asserts this; the derivation makes it a guarantee rather than an
observation from the examples that happened to be tried, and it is why a
downstream rule may read 100 as the distinguishable case "no code here".

### 7. Finding 4 — 0 does not mean "undocumented"

```
C * 100 // N == 0   <=>   C * 100 < C + K   <=>   99 * C < K
```

The threshold grows with the file:

| `K` | `C` | Result |
|---|---|---|
| 99 | 1 | `100 // 100` = 1 |
| 100 | 1 | `100 // 101` = **0** |
| 500 | 5 | `500 // 505` = **0** |

Under rounding to nearest, the second case would report 1. Flooring is the
deliberate choice — a reported figure must never overstate what is present —
and this is its exact cost: **a file of 101 code lines with five comments is
reported identically to a file with none.**

### 8. Finding 5 — the metric's resolution is the file size

The set of `C` producing a given result `r` is an interval of width about
`N / 100`. For 170 counted lines that is 1.7; for 1000 it is 10:

| `C` | `K` | Result |
|---|---|---|
| 10 | 990 | 1 |
| 11 | 990 | 1 |
| 19 | 990 | 1 |
| 20 | 990 | 1 |
| 30 | 990 | 2 |

**In a file over 100 counted lines, a single added comment cannot change the
reported percentage**, so the metric cannot show incremental improvement on
exactly the files most likely to need it. That is a property of expressing the
measure as a whole-number percentage, not of this implementation, and it is why
the issue list rather than this number is what a reviewer should act on.

### 9. Finding 6 — no path can raise `ZeroDivisionError`, and that is provable

The only division is on P4, whose path condition contains `N > 0`. It cannot be
reached with `N == 0` because b3 returns first, nor with `N < 0` because b1 and
b2 raise first. Every pair of integers satisfies exactly one of the four path
conditions, so the function is **total**: it always either returns or raises
deliberately, and never fails arithmetically.

### 10. Concolic walk

Seeded with `(28, 142)` — the comment and code counts the scanner produced for
`core/scanner.py` itself at the Sprint 1 close.

| It. | Input | Path | Collected PC | Negated | Next |
|---|---|---|---|---|---|
| 1 | `(28, 142)` | P4 | `C>=0, K>=0, N>0` | `N>0` | `(0, 0)` |
| 2 | `(0, 0)` | P3 | `C>=0, K>=0, N==0` | `K>=0` | `(0, -1)` |
| 3 | `(0, -1)` | P2 | `C>=0, K<0` | `C>=0` | `(-1, -1)` |
| 4 | `(-1, -1)` | P1 | `C<0` | — | — |

**Four iterations, four paths, no backtracking.** The tree is a chain, as in
US07, so negating the deepest branch always lands on a fresh leaf.

**Iteration 1's negation had exactly one model.** `C >= 0 and K >= 0 and
C + K == 0` admits only `(0, 0)`. Every other step in every concolic walk in
this project chose a witness from an infinite solution set; here there is
nothing to choose and nothing to shrink, and the seed is irrelevant to the
output. It is the clearest illustration in these write-ups that the solver
reports a *model of a constraint system* rather than generating an example.

**Iteration 2 shows where a hand-run walk goes quietly wrong.** Negating
`K >= 0` carries `C >= 0` forward and must **drop** `C + K == 0`, which
belonged to the negated branch's sibling rather than to the prefix. A walk that
kept it would be handed `C >= 0 and K < 0 and C + K == 0`, which is satisfiable
— `(1, -1)` models it — and would produce a test that reaches the same leaf and
passes. The walk would look identical and rest on a constraint the program
never asserted. Both inputs are pinned in
`gsk17/test/whitebox/concolic_testing/`, so the two are known to be
indistinguishable by outcome and distinguishable only by derivation.

**What the walk cannot reach.** Path coverage is complete and findings 3, 4 and
5 are all *inside* P4 — solved boundaries where the returned number changes but
the path does not. Concolic exploration is driven by path novelty, and the
interesting behaviour of this function lives within one path. That is the
honest limit of the technique on arithmetic leaves, and the reason the
random-based black-box suite sampling P4 exists alongside it.

### 11. Coverage

| Measure | Value |
|---|---|
| Paths in the tree | 4 |
| Paths tested | 4 |
| Infeasible paths found | **1** — `N <= 0 and N != 0` unsatisfiable given b1, b2 |
| Concolic backtracking steps required | **0** |
| Negations with a unique model | **1** — iteration 1 |
| Branch outcomes | 6 of 6 |
| Statement coverage of `comment_ratio_percent` | 100% |
| Behaviour inside the arithmetic leaf | 3 solved boundaries, none reachable by path exploration |

---

## US03 — `core.line_metrics.depth_from_indent(indent_spaces, spaces_per_level)`

Written 1 December 2026, Sprint 2 day 6. Owner: Gunjan (gsk17), 3 points.

After US01 (string properties), US02 (a loop needing k=2 unrolling) and US04
(linear arithmetic over two integers), this is the smallest path set in the
project — and the one where that count is most misleading.

### 1. The function, with branches labelled

```python
def depth_from_indent(indent_spaces, spaces_per_level=DEFAULT_SPACES_PER_LEVEL):
    if indent_spaces < 0:                      # b1
        raise ValueError(...)
    if spaces_per_level < 1:                   # b2
        raise ValueError(...)
    return indent_spaces // spaces_per_level   # the only computing leaf
```

### 2. Symbolic inputs

Two symbolic integers: **W** for `indent_spaces`, **L** for `spaces_per_level`.
No derived terms. The default value of the second argument is a concrete 4 and
is not symbolic; a call omitting it is the slice `L = 4` of the tree below.

### 3. The execution tree

| Path | Path condition | Witness | Returns |
|---|---|---|---|
| P1 | `W < 0` | `(-1, 4)` | ValueError, names `indent_spaces` |
| P2 | `W >= 0, L < 1` | `(8, 0)` | ValueError, names `spaces_per_level` |
| P3 | `W >= 0, L >= 1` | `(8, 4)` | `W // L` |

Three leaves, three paths, **no infeasible combinations** — the tree is a chain,
so each path condition simply extends its predecessor's negation.

### 4. Finding 1 — the fewest paths and the largest leaf

P3's path condition is satisfied by every non-negative width and every
convention of 1 or more, which is essentially the whole input domain, and P3
contains the entire measurement.

This inverts the usual relationship between structural coverage and confidence.
A function with many paths rewards path-based testing; this one punishes it,
because visiting every leaf establishes only that two validations fire.
Findings 3 to 6 are all *within* P3 and none is reachable by a technique that
stops when every leaf has been seen.

### 5. Finding 2 — `L < 1` is load-bearing, where US04's `N == 0` was not

Both functions guard a division, and the pair is the clearest illustration in
these write-ups that **a guard cannot be judged apart from its path
condition.**

US04's guard is `counted == 0`. Finding 2 of that analysis showed `== 0` and
`<= 0` are interchangeable there, because b1 and b2 had already made `N < 0`
unsatisfiable. The choice was free.

Here the equivalent substitution is a defect. Nothing above b2 constrains the
sign of L, so `L == 0` would leave `L < 0` satisfiable and reaching the
division. Python floors toward negative infinity:

| Input | `W // L` | Meaning |
|---|---|---|
| `(8, -2)` | `-4` | a negative nesting depth |
| `(8, -5)` | `-2` | |
| `(3, -4)` | `-1` | an unindented line at depth -1 |

A negative depth flows into `rule_nesting`, which compares against a limit of
at least 1, so every such line would be reported as acceptable. **The
measurement would be wrong in the direction that produces silence**, which is
the worse direction for a review tool.

### 6. Finding 3 — the result is 0 for exactly L inputs

Solving rather than sampling:

```
W // L == 0   <=>   0 <= W < L
```

Depth 0 is returned for `W` in `{0, 1, ..., L-1}` — **L distinct widths.** At
the project's convention of 4 that is `{0, 1, 2, 3}`: a line indented three
spaces is at top level.

Every depth `d >= 1` is likewise returned for exactly L widths, the band
`[dL, dL + L - 1]`. The function is a uniform L-to-1 map with **no exceptional
band anywhere**, including at the origin — which is precisely where an
off-by-one in a depth calculation would normally surface.

### 7. Finding 4 — flooring differs from rounding on half the residues

Write `W = qL + r` with `0 <= r < L`. This function returns `q`; rounding to
nearest returns `q + 1` whenever `r >= ceil(L/2)`. The two rules disagree on

```
r in {ceil(L/2), ..., L-1}      which is floor(L/2) of the L residues
```

At `L = 4` they disagree for `r in {2, 3}` — **half of all widths.** This is
not a rare edge case to note and dismiss: under the project's own convention,
one width in two would be graded differently by the other rule.

That is the quantified form of the argument in the implementation docstring.
Flooring is chosen because over-reporting a depth invents a nesting finding
against code that is not nested, and finding 4 says the choice changes the
answer for half the inputs rather than for a handful.

### 8. Finding 5 — scaling is exact, and provably so

```
(W * f) // (L * f) == W // L        for every integer f >= 1
```

**Proof.** Write `W = qL + r` with `0 <= r < L`. Then `Wf = q(Lf) + rf` and
`0 <= rf < Lf`, so `rf` is the remainder and `q` the quotient. The factor
cancels before the floor is taken. ∎

This is worth stating because **the project's other scaled quantity does not
behave this way.** `classify_severity`'s MINOR bound is `limit + limit // 2`,
which applies the floor to the limit *before* the comparison, so the bound is
not a fixed multiple of the limit:

| Limit | MINOR ends at | Doubled from the row above |
|---|---|---|
| 3 | 4 | — |
| 6 | 9 | 8 |

The band at 6 is one wider than the band at 3 doubled. The severity bands
survive scaling only because no integer measurement can occupy the gap the
truncation opens (US22 finding 4, US21 finding 4). Here there is no gap to fall
into.

**The two functions differ only in where the floor sits relative to the
multiplication, and that placement decides whether the invariance is exact or
merely lucky.** "Lucky" invariance is the kind that breaks when a bound is
edited, which is why US21's is checked exhaustively and this one is proved.

### 9. Finding 6 — total on P3, and unbounded above

P3 gives `L >= 1`, so the divisor is never zero and floor division over the
integers is defined for every `W >= 0`. **No input reaching the division can
raise.**

No upper bound is imposed. 200 spaces at 4 per level is depth 50 — absurd code,
and an accurate measurement of it. Clamping would hide exactly the input
`rule_nesting` exists to report, and would make the function non-monotonic in W
at the clamp, breaking an invariant the random-based suite checks.

### 10. Concolic walk

Seeded with `(8, 4)` — a line two levels deep under the project's own
convention.

| It. | Input | Path | Collected PC | Negated | Next |
|---|---|---|---|---|---|
| 1 | `(8, 4)` | P3 | `W>=0, L>=1` | `L>=1` | `(8, 0)` |
| 2 | `(8, 0)` | P2 | `W>=0, L<1` | `W>=0` | `(-1, 4)` |
| 3 | `(-1, 4)` | P1 | `W<0` | none | — |

Three iterations, three paths, **100% path coverage with no backtracking** —
the shortest complete walk in the project.

**The step where the solver had a free choice, and taste mattered.** Iteration
1 negates `L >= 1` and is handed `W >= 0 and L < 1`, which has infinitely many
models. Contrast US04, where the equivalent step had exactly one model and the
solver's preference could not enter.

The witness chosen is `(8, 0)`, and the choice is not arbitrary: **`L = 0` is
the division-by-zero case the guard exists to prevent; every other model is
merely invalid.** A walk returning `(8, -5)` would be just as correct as a
path-coverage exercise, would pass, and would leave the one input that
motivated the guard untested.

That is the concolic analogue of boundary value analysis, and it is worth
naming because the two are usually presented as alternatives. **Path
exploration says which constraint to satisfy; it does not say which model of
that constraint is worth keeping.** Both witnesses are pinned in
`gsk17/test/whitebox/concolic_testing/`.

**The prefix must drop a sibling term.** Iteration 2 negates `W >= 0` while
dropping `L < 1`, which belonged to the negated branch's sibling. A solver
carrying it forward would be handed `W < 0 and L < 1` — satisfiable by
`(-1, 0)`, reaching the same leaf, passing. The witness used is `(-1, 4)`, with
a *valid* convention, so the test data distinguishes the correct prefix from
the plausible wrong one. US04's iteration 3 recorded the same trap; there the
two prefixes happened to agree, here they visibly disagree.

**What the walk cannot reach.** Three iterations is complete path coverage of a
function whose behaviour path coverage cannot see. Findings 3 to 6 all lie
inside P3 — the band structure, the flooring-versus-rounding divergence, the
exact scaling law. That is the honest limit of the technique on a function that
is one division wrapped in two validations, and the reason the random-based
black-box suite sampling P3 exists alongside it.

### 11. Coverage

| Measure | Value |
|---|---|
| Paths in the tree | 3 |
| Paths tested | 3 |
| Infeasible paths found | 0 — the chain shape admits none |
| Concolic backtracking steps required | **0** |
| Negations with a unique model | **0** — both had infinitely many |
| Negations where the boundary model was chosen deliberately | **1** — iteration 1 |
| Branch outcomes | 4 of 4 |
| Statement coverage of `depth_from_indent` | 100% |
| Behaviour inside the arithmetic leaf | 4 solved properties, none reachable by path exploration |

---

## US08 — `core.scanner.count_parameters(line)`

Written 4 December 2026, Sprint 2 day 9. Owner: Gunjan (gsk17), 5 points.

**The most branched function in the project**, and the first since US02 whose
loop carries state — which makes it the first where the unrolling bound is
provably necessary rather than conventional.

### 1. The function, with branches labelled

```python
def count_parameters(line):
    stripped = line.strip()
    if not is_function_header(stripped):       # b1
        raise ValueError(...)
    depth, closed, current, parameters = 0, False, "", []
    for character in stripped[stripped.index("("):]:
        if character in _OPENING:              # b2
            depth = depth + 1
            if depth == 1:                     # b3
                continue
        elif character in _CLOSING:            # b4
            depth = depth - 1
            if depth == 0:                     # b5
                closed = True
                break
        if depth == 1 and character == ",":    # b6  — a conjunction
            parameters.append(current); current = ""
        else:
            current = current + character
    if not closed:                             # b7
        raise ValueError(...)
    parameters.append(current)
    count = 0
    for parameter in parameters:
        text = parameter.strip()
        if text == "" or text in _MARKERS:     # b8  — a disjunction
            continue
        name = text.lstrip("*").split(":")[0].split("=")[0].strip()
        if name in _RECEIVERS:                 # b9
            continue
        count = count + 1
    return count
```

### 2. Symbolic inputs

One symbolic string. **The path condition is not a constraint on the input
alone** — the branches test derived state the loop builds up:

| State | Meaning |
|---|---|
| `depth` | brackets open, as an integer |
| `closed` | whether the parameter list ended |
| `current` | characters accumulated for one parameter |
| `parameters` | the list split off so far |

Each character's branch depends on `depth`, which depends on every character
before it.

### 3. The execution tree

| Path | Path condition | Witness | Returns |
|---|---|---|---|
| P1 | not a header | `x = 1` | ValueError |
| P2 | header, list never closes | `def f(a,` | ValueError |
| P3 | header, closes, depth never exceeds 1 | `def f(a, b):` | 2 |
| P4 | header, closes, depth reaches 2 | `def f(a, b=(1, 2)):` | 2 |

Four paths at `k = 2`.

### 4. Finding 1 — `k = 2` is forced by the control flow, and provably so

b3's FALSE outcome requires `depth >= 2` after an increment, which requires
**two opening brackets before any closing one**. One iteration cannot produce
it, and neither can any number of iterations seeing at most one bracket each.

So `k = 1` leaves b3 FALSE and b5 FALSE unreachable, and the smallest input
reaching them is `def f(a, b=(1, 2)):`.

Contrast **US33 finding 3**, which proved the opposite: neither loop body
carried state, iteration *j* was independent of *j*, and nothing emerged at
`k = 3`. The project's bound is honoured in both places and earns its keep in
only one.

Nothing new appears at `k = 3` here either, for a different reason — depth 3
takes the same branch as depth 2 at every decision, so the behaviour is
**depth-insensitive above 1**. Two is both necessary and sufficient.

### 5. Finding 2 — b6 is a conjunction, and MC/DC is what the story is about

| `depth == 1` | `character == ","` | outcome | witness |
|---|---|---|---|
| TRUE | TRUE | split | `def f(a, b):` — the comma |
| FALSE | TRUE | accumulate | `def f(x=(1, 2)):` — the inner comma |
| TRUE | FALSE | accumulate | `def f(ab):` — the `b` |
| FALSE | FALSE | accumulate | `def f(x=(ab)):` |

Three rows are required for MC/DC — TT, FT and TF — and all three are
reachable, so the decision is fully covered.

**The FT row is the whole reason this story is five points and not two.** An
implementation written `inside.split(",")` collapses TT and FT into one outcome
and is wrong exactly there — and agrees with the correct answer on every other
row, which is why a suite of "one parameter, two parameters, three parameters"
cases would pass against it.

### 6. Finding 3 — `closed` is redundant with `depth`, and is kept anyway

`depth` rises only at b2 and falls only at b4, and b4 breaks the moment it
reaches 0. The first character walked is always `(`, so `depth >= 1` from the
first iteration. Therefore after the loop `depth == 0` **iff** the loop broke,
and `not closed` is exactly `depth != 0`.

The flag is kept because the two express different things: `depth` is where the
scan got to, `closed` is whether the thing scanned was well-formed. Collapsing
them makes b7 read `if depth != 0`, which is true and says nothing about why
that is an error. **Recorded as a deliberate redundancy** rather than left for
a reviewer to find and remove.

### 7. Finding 4 — bracket kinds are not matched

`_OPENING` and `_CLOSING` are sets, so nothing checks that `]` closes `[`:

```
def f(a]        counted as 1
def f(a, b}     counted as 2
```

`depth` falls to 0 on the mismatched closer, b5 fires, the list is treated as
well-formed. Matching kinds needs a stack rather than a counter — parsing, not
scanning.

No importable Python reaches this, so the answer is of no consequence. Pinned
so the behaviour is known rather than discovered. **The second limitation in
this one function traceable to the no-`ast` constraint**, after the lambda
default.

### 8. Finding 5 — the name extraction only has to be right about a prefix

```python
name = text.lstrip("*").split(":")[0].split("=")[0].strip()
```

The fixed order looks fragile — a default may hold a colon, an annotation an
equals sign. It is not, because **the parameter name is always the prefix
before whichever of `:` or `=` comes first**, and the name contains neither
character. Checked against annotations holding equals signs, defaults holding
colons, and both at once.

### 9. Finding 6 — a parameter named `self` is indistinguishable from a receiver

```
def f(a, self=2)        counted as 1, not 2
```

`_RECEIVERS` is matched against the extracted name, and the only evidence
either way *is* the name. Position would not settle it: a receiver is always
first, but so is the `self` in `def f(self=2)`.

Pathological and not worth code. Recorded because the exclusion is the one part
of this function that is a **policy** rather than a measurement, and a policy
implemented by name match has exactly this blind spot.

### 10. Concolic walk

Seeded with `def withdraw(self, amount, currency='GBP'):` — a method signature
carrying a receiver to exclude and a default to step over.

| It. | Input | Path | Negated | Next |
|---|---|---|---|---|
| 1 | `def withdraw(self, amount, currency='GBP'):` | P3 | b6, operand 1 | `def f(x=(1, 2)):` |
| 2 | `def f(x=(1, 2)):` | P4 | b3 | `def f(a, b):` |
| 3 | `def f(a, b):` | P3 | b5 | `def f(a,` |
| 4 | `def f(a,` | P2 | b1 | `x = 1` |
| 5 | `x = 1` | P1 | none | — |

Five iterations, four paths, **100% path coverage at k = 2 with no
backtracking.**

**The step where the negation named a state, not an input.** Iteration 1
negates b6 on its *first* operand. The constraint is not "pick a different
character" but **"reach a comma while depth is 2"** — and depth is not an
input. The solver cannot answer by changing one byte; it has to construct a
prefix that raises depth. `def f(x=(1, 2)):` is the shortest line that does.

That is the difference between solving a path condition over inputs and one
over derived state. US04's equivalent step had a unique model; US03's had
infinitely many with an informative boundary. **Here the model space is every
line whose depth reaches 2 at a comma, and the useful model is the shortest**,
because a long one satisfies constraints nobody negated.

**The step that reached a leaf already visited.** Iteration 3 negates b5 and
lands back on P3, which the seed had already reached. The walk still gains: a
branch outcome is covered that the seed did not reach, though no new leaf
appears.

**So path coverage and branch coverage come apart here in the opposite
direction to US33.** There the walk reached every branch and six of ten paths;
here it reaches every path in four steps and needs a fifth for a branch
outcome. Neither measure implies the other.

**What the walk cannot reach.** Both recorded limitations, because neither is a
branch. The lambda default takes **exactly the same path** as a correct
two-parameter header — every branch outcome identical, only the count differs —
and so does the mismatched bracket. **A defect that changes the answer without
changing the path is invisible to path-based exploration.** These are reachable
only from the specification, which is where they live.

### 11. Coverage

| Measure | Value |
|---|---|
| Paths in the tree at `k = 2` | 4 |
| Paths tested | 4 |
| Decisions | 9, the most in the project |
| Compound decisions | **2** — b6 (conjunction), b8 (disjunction) |
| MC/DC rows required for b6 / reachable | 3 / 3 |
| Is `k = 2` necessary? | **Yes** — proved; `k = 1` leaves b3 and b5 half-covered |
| Is `k = 3` informative? | No — behaviour is depth-insensitive above 1 |
| Redundant state found | **1** — `closed`, kept deliberately |
| Defects invisible to path exploration | **2** — lambda default, mismatched bracket |
| Concolic backtracking steps | **0** |
| Statement coverage of `count_parameters` | 100% |

---

## US09 — `core.scanner.scan_file(path)`

Written 10 December 2026, Sprint 3 day 3. Owner: Gunjan (gsk17), 8 points.

**The keystone, and the deepest control flow in the project.** Everything built
in Sprints 1 and 2 consumes integers; nothing until now produced them from a
file.

### 1. The function, with branches labelled

```python
def scan_file(path):
    lines = open(path).read().splitlines()
    for line in lines:                         # the file-counting loop
        kind = classify_line(line)
        if kind == "code":      ...            # b1
        elif kind == "comment": ...            # b2
        else:                   ...
    for start, line in enumerate(lines):       # the header loop
        if not is_function_header(line):       # b3
            continue
        indent = count_leading_spaces(line, 4)
        body = lines[start + 1:_body_end(lines, start, indent)]
        while body and classify_line(body[-1]) == "blank":   # b4
            body.pop()
        records.append(_measure(line, start + 1, body, indent))
    return records, code, comments, blanks
```

`_body_end`: **b5** the line is blank → skip; **b6** indentation ≤ the def's →
end here; otherwise fall off the end.

`_measure`: **b7** blank, **b8** comment, **b9** `relative > 0`, **b10** the
first word is a decision keyword.

`_comprehensions`: **b11** the first word is `for`; **b12** an opener exists
with ` for ` after it.

### 2. Symbolic inputs

A symbolic list of symbolic strings. The branches test **derived state**:

| State | Meaning |
|---|---|
| `kind` | a line's three-way classification |
| `indent` | the `def` line's own indentation |
| `relative` | a body line's indentation minus `indent` |
| `code_lines` | the body's stripped code lines, for duplicate counting |

### 3. Finding 1 — the unrolling bound is necessary twice, for different reasons

**The header loop needs `k = 2`** because `_body_end` is what separates one
function from the next, and a single function never exercises it: with one
`def` in the file the search falls off the end every time. Two functions is the
smallest input where b6 can be TRUE.

**The body loop needs `k = 2`** for the duplicate counter.
`code_lines.count(text) > 1` is false for every line of a one-line body
whatever that line is, so the whole duplicate mechanism is unreachable at
`k = 1`.

Both bounds are forced, by different mechanisms — one by a *relationship
between* iterations of the outer loop, one by a *comparison across* iterations
of the inner.

**Four loops, four relationships to one convention:**

| Story | Loop | Is `k = 2` necessary? | Why |
|---|---|---|---|
| US02 | character walk | yes | a running column count |
| US08 | bracket walk | yes | depth must reach 2 |
| US33 | two append loops | **no** | no state crosses iterations |
| US09 | header + body | **yes, twice** | b6 needs two functions; duplicates need two lines |

That is the project's answer to "why bound at two": the bound is cheap and the
justification has to be made per loop.

### 4. Finding 2 — two mechanisms, one behaviour, and only one file shows both

`_body_end` skips blanks rather than ending on them (b5). `scan_file` trims
trailing blanks afterwards (b4). Together: **a blank line belongs to the
function above it if and only if a code line follows it within the same body.**

Neither alone gives that. With only the skip, trailing blanks land in the last
function's `blank_lines`; with only the trim, a gap mid-body ends the function
early and the rest is lost.

**A file with a gap in the middle *and* a gap at the end is the only input that
distinguishes an implementation with both from one with either.** A suite
testing the two cases in separate files passes against an implementation
missing one.

### 5. Finding 3 — `relative > 0` has no FALSE outcome and cannot be given one

```python
relative = count_leading_spaces(line, 4) - indent
if relative > 0:
    max_depth = max(max_depth, depth_from_indent(relative, 4))
```

**The guard is dead.** Every line reaching it is a non-blank, non-comment body
line, and `_body_end` returned at the first non-blank line whose indentation
was at or below `indent`. So every surviving body line is strictly deeper, and
`relative >= 1` always.

Provable, not observed — and **invisible in a statement coverage report**,
which marks the guarded line as reached and says nothing about the branch that
never happens.

**It is kept rather than removed.** `depth_from_indent` raises on a negative
width, and the guard makes "this cannot be negative" a local statement rather
than a fact a reader reconstructs from `_body_end` thirty lines away. The
second deliberate redundancy in the project after US08's `closed` flag, and
both in this member's module.

### 6. Finding 4 — the duplicate counter satisfies US17's precondition by construction

`duplicate_block_score` raises when `duplicate_lines > total_lines`, and US17
called that input impossible. Here is why:

`duplicates` counts entries of `code_lines` appearing more than once, so
`duplicates <= len(code_lines)`, and `len(code_lines) == loc` because both are
incremented on the same branch. **So `duplicate_lines <= loc` on every record
this function produces.**

US17's guard can therefore never fire on real data, and is still right to have:
it checks *callers*, and `scan_file` is one caller of however many the project
ends up with.

Each occurrence counts, not each repeated value — two identical lines give 2,
not 1. Both lines are duplicates of something, which is what the percentage
expresses.

### 7. Finding 5 — the duplicate counter is quadratic

`code_lines.count(text)` is a linear scan run once per line, so the counter is
O(n²) in a function's code lines: 2500 comparisons for the 50-line functions
`function_loc_limit` contemplates, 160,000 for a 400-line one.

Acceptable, and stated rather than discovered. A reviewer running the tool on a
file of enormous functions is running it on exactly the code it exists to
complain about, and the complaint arrives either way. **If it ever matters the
fix is a dictionary of counts** — one line, not written because the project's
style is that the obvious implementation stands until a measurement says
otherwise.

### 8. Finding 6 — the longest line includes the signature

```python
longest = max([len(header)] + [len(line) for line in body])
```

A function whose `def` line is 200 characters and whose body is short is still
reported by `rule_line_length`. That is the intended reading of "the longest
line in a function", and worth pinning because a signature is the line most
likely to be long and the one a reader would forget to include.

### 9. Finding 7 — two limitations become reachable, and neither is new

`is_function_header` does not track string state, so a definition-shaped line
inside a triple-quoted block is read as a header. `count_parameters` raises on
an unbalanced parameter list, so a signature split across lines **stops the
scan**.

Both were documented when nothing read files. **The second is the sharper
one**: not a wrong measurement but a refusal to measure, propagating to the
user as an exception from `review_file`. The mitigation for cycle 3's sample
files is to avoid multi-line signatures — and to say so.

### 10. Concolic walk

Seeded with a small module: two functions, a header comment, a blank between
them, one `if`.

| It. | Negated | Next |
|---|---|---|
| 1 | b10, decision keyword | a body with no keyword |
| 2 | b6, body ends here | one function only |
| 3 | b3, is a header | a file with no defs |
| 4 | b5, line is blank | a body with a gap |
| 5 | b4, trailing blank | a body ending blank |
| 6 | b12, comprehension | a comprehension |
| 7 | b11, `for` statement | a for loop |

Seven negations, eight inputs. **Every one is satisfied by constructing a file,
and none of the constraints is about a line's contents.**

**What the solver is actually asked for.** US33's chose collection sizes;
US34's chose field counts and character classes. Here the constraints are
**relationships between lines** — "a later non-blank line whose indentation is
at or below this def's", "a blank before any such line". None is a property of
a line; each is a property of a *pair* and their order, so the solver cannot
answer by editing a character.

That makes the walk read like constructing fixtures, which is what it is. **The
honest observation is that concolic exploration over a structured input
degenerates into input generation**, and the discipline it adds over hand-written
fixtures is only that each one is derived from a named branch.

**The negation that comes back unsatisfiable.** Selecting b9 for FALSE hands
the solver "not blank, not a comment, in the body, and indentation at or below
the def's". The last two conjuncts contradict: `_body_end` returned at the
first such line. **UNSAT.**

Second refused negation in the project after US13's — and a stronger result,
because US13's contradiction was arithmetic while this one is about a loop that
has already run. **The infeasibility is a consequence of the order of two
loops**, which no amount of staring at `_measure` alone would reveal.

**The seed decided the walk's length.** Iteration 2 needs two functions. A walk
seeded with a single-function file never evaluates b6 TRUE, terminates, and
reports every branch it found covered — having never found that one. Three
stories now have a seed-dependent walk, and in all three the missing coverage
looks like completeness.

### 11. Coverage

| Measure | Value |
|---|---|
| Decisions | **12** — the most in the project |
| Loops | 3, bounded at `k = 2` |
| Is `k = 2` necessary? | **Yes, for two loops, for different reasons** |
| Dead branches found | **1** — b9's FALSE outcome, provably unreachable |
| Refused negations | **1** — b9, UNSAT from loop ordering |
| Preconditions satisfied by construction | **1** — US17's `duplicates <= loc` |
| Limitations becoming reachable | **2** — both inherited, neither new |
| Concolic backtracking steps | **0** |
| Statement coverage of `core/scanner.py` | 100% |

## US37 — `cli.review.review_file(path, thresholds)`

Written 15 December 2026, Sprint 3 day 6. Owner: Gunjan (gsk17), 5 points.

**The orchestrator.** Twenty-six functions have been built that each do one
thing to a number; this is the first that runs them in order and produces what
the brief asks for — a review of a file. It is also the first analysis in this
project that is **compositional rather than exhaustive**, and the first to find
a defect that no single stage could contain.

### 1. The function, with branches labelled

```python
def review_file(path, thresholds):
    if thresholds is None: raise ValueError(...)            # b1
    records, code, comments, blanks = scan_file(path)
    issues = _file_issues(comments, code, thresholds)
    for record in records:                                  # the records loop
        _complete(record, thresholds)
        issues.extend(_function_issues(record, thresholds))
    issues.sort(key=lambda issue: issue.line)
    score = score_from_issues(*counts)
    return ReviewReport(..., grade_band(score), timestamp=now())
```

`_file_issues`: **b2** `code_lines == 0` → return early; **b3** the rule is
silent → return empty.
`_function_issues`: a literal tuple of five rule calls, filtered — **trip count
constant at 5**.
`_complete`: no decisions.

### 2. Symbolic inputs

A symbolic path S, a symbolic `Thresholds` with seven symbolic limits, and —
through `scan_file` — a symbolic file: symbolic counts for code, comment and
blank lines, and a symbolic sequence of records each carrying eleven symbolic
integers.

### 3. The tree, and why it stops where it does

`review_file`'s own tree has seven leaves:

| Path | Condition | Returns |
|---|---|---|
| P1 | `thresholds = None` | ValueError |
| P2 | `open(S)` fails | OSError |
| P3 | `code = 0` | no file-level issue |
| P4 | `code > 0`, ratio ≥ minimum | no file-level issue |
| P5 | `code > 0`, ratio < minimum | DOC001 at line 1 |
| P6 | `\|records\| = 0` | no per-function rules |
| P7 | `\|records\| > 0` | five rules per record |

The inlined tree is not seven leaves. Each of the five per-function rules has
four outcomes — silent, MINOR, MAJOR, CRITICAL — `complexity_rating` has eight,
and the file rule has four, so a file with **one** function already carries

    4^5 × 4 × 8 = 32,768

leaf combinations, multiplied again per further function and again by
`scan_file`'s own paths. The tree is finite and completely useless: every one of
those combinations is a composition of contracts enumerated, witnessed and
covered in their own stories.

**So the analysis is compositional. Each stage's tree is cited; only the seams
are solved.**

| Seam | What is checked |
|---|---|
| `scan_file` → `_complete` | every record leaves with `cc ≥ 1` and three ratings |
| `_complete` → the rules | raising one limit removes exactly one issue |
| the rules → `score_from_issues` | the score recomputes from the printed issues |
| the score → `grade_band` | the grade recomputes from the score |
| the issues → the report | every issue's line is 1 or a record's start line |

Each is a wire. A pipeline that passed `max_depth` where `param_count` was
expected, or scored from the measurements rather than from the issues, breaks
one of them and nothing else.

### 4. Finding 1 — the tool mis-measures its own source

The concolic walk was seeded with a real file — `core/line_metrics.py`, 74
lines, two small validated functions, documented at length — because every
previous walk in the project started from a constructed input. It answers a
question the constructed seeds cannot: **does the tool stay quiet on its own
code?**

It does not. The file scores **59, grade C**, with four issues:

```
DOC001  MAJOR     line  1   comment ratio 1% is below minimum 10%
NEST001 CRITICAL  line 10   nesting depth 6 exceeds limit 3
CC001   MINOR     line 45   cyclomatic complexity 14 exceeds limit 10
NEST001 CRITICAL  line 45   nesting depth 6 exceeds limit 3
```

All four are false, and the walk traced each to its cause.

**1. Docstrings are classified as code.** `classify_line` (US01) recognises `#`
and nothing else, so 73 docstring and code lines count as code and the file's
single `#` line is its only comment. The measured ratio is 1% for one of the
most heavily documented files in the repository.

**2. Prose is counted as boolean operators.** `_measure` counts `" and "` and
`" or "` in every code line, and a docstring is a code line. Eleven occurrences
of the English words *and* and *or* inside `depth_from_indent`'s documentation
become eleven decision points: its cyclomatic complexity is reported as 14,
against two `if` statements and a real complexity of 3.

**3. A continuation line is measured as nesting.** The deepest "nesting" in both
functions is a wrapped `raise` whose second line aligns under the opening
parenthesis at column 25, which `depth_from_indent` reads as level 6. Nothing in
either function is nested more than two deep.

The third was **predicted in writing**. `depth_from_indent`'s own docstring says:
*"a continuation line, a hand-aligned argument list or a file mixing conventions
all produce widths that are not whole levels"*. US03 recorded the hazard, US09
wired the measurement to it anyway, and nothing between the two noticed, because
no test before this one measured a file written in the project's own house
style.

**All three are recorded as defects rather than fixed here.** The root cause of
the first two is `classify_line`, Sprint 1 code with seven suites of its own; a
change there moves numbers in every downstream story. That is scoped work for
the hardening week, not something to slip into a commit adding tests.

What this establishes is what thirty stories of unit testing could not: **every
stage of this pipeline satisfies its own contract, and the tool still
mis-measures ordinary Python.** It is the strongest argument in the project for
integration-level testing, and it cost one real file.

### 5. Finding 2 — a file with one function can never score zero

A review of a file with n functions has at most **5n + 1** issues: five
per-function rules fire at most once each per function, and `rule_comment_ratio`
at most once for the file. Every issue costs at most `CRITICAL_WEIGHT = 15`, so

    score ≥ 100 − 15 × (5n + 1)

For n = 1 that is 100 − 90 = **10**, and the bound is tight: a single function
tripping all five rules at CRITICAL with the file rule also CRITICAL scores
exactly 10. **`WORST_SCORE` is unreachable through the pipeline for a
one-function file**; two functions are needed to reach 0, and a two-function
witness reaches it exactly.

US29 `score_from_issues` floors the score at 0 and its own suite reaches the
floor directly with `(10, 0, 0, 0)`. No file produces ten critical issues from
one function, because no file *can*. The floor is correct, defensive, and — for
the commonest input a reviewer looks at — dead.

**This is a composition result.** It needs the rule count from `core.rules`, the
weight from `core.scoring` and the record structure from `core.scanner`, and no
one of the three can state it. It is the clearest evidence that compositional
analysis buys something exhaustive enumeration would have buried.

### 6. Finding 3 — the critical cap binds in a window 15 points wide

`score_from_issues` lowers a score to 40 when three or more critical issues are
present *and* the raw score is above 40. Three criticals already cost 45, so the
cap lowers anything only when the remaining issues cost **less than 15 further
points**:

| Other penalty | Raw | Capped |
|---|---|---|
| 0 to 14 | 55 down to 41 | yes, to 40 |
| 15 | 40 | already there |
| 16 or more | below 40 | no |

With four criticals the raw score is 40 exactly; with five it is 25. **The cap is
live only at exactly three critical issues on an otherwise nearly clean file** —
which is reachable, and the suite carries a witness scoring exactly 40.

So the decision US29's docstring spends twenty lines defending — "lower to 40",
never "set to 40" — governs a 15-point window at one exact critical count. The
defence is right and the window is narrow, and both facts are worth having.

### 7. Finding 4 — the new guard is load-bearing on exactly one input

`_file_issues` returns early when `code_lines == 0`. Enumerating what would
reach the comment rule without it:

| code | comments | ratio | fires at the default minimum of 10 |
|---|---|---|---|
| 0 | 0 | 0 | yes — the empty file |
| 0 | c > 0 | 100 | no |
| k > 0 | 0 | 0 | yes, correctly |

**The guard changes the answer for one input in the whole domain**: the file with
nothing in it. For a comments-only file the ratio is already 100 and the rule is
silent anyway.

Branch coverage sees the guard taken and reports it covered by any empty file.
Only the arithmetic shows that it matters once — the sharpest example in the
project of coverage and consequence coming apart.

The guard has one further effect, and it is a consequence of a known defect.
`comment_ratio_min` may be set above 100 — `Thresholds.validate` accepts 150, the
open item recorded at US23 — and at such a minimum a comments-only file would
report DOC001, since 100 < 150. The guard suppresses that too. **It is masking a
symptom of the missing ceiling, not fixing it**, and the fix remains where US23
put it.

### 8. Finding 5 — the clock appears in no path condition

`datetime.now()` is the one non-deterministic value in the pipeline, and it is
read **after** the last decision and written straight into the report. It is in no
path condition, so it cannot change which path any input takes.

That is why two reviews of an unchanged file are equal in every field but one,
and why the non-determinism costs the analysis nothing: a value no decision
reads is a value symbolic execution can ignore. Had the timestamp been used to
order anything, or compared against a stored one, every path condition in this
tree would carry the clock and none would be solvable.

### 9. The concolic walk

Seeded with `core/line_metrics.py` against the defaults, then degraded one
measurement at a time.

| It. | Input | Negated | Next |
|---|---|---|---|
| 1 | `core/line_metrics.py` | ratio ≥ minimum | strip the comments |
| 2 | the same, comments removed | `code > 0` | empty the file |
| 3 | an empty file | `\|records\| > 0` | one function |
| 4 | one small function | params ≤ limit | widen the signature |
| 5 | a wide signature | depth ≤ limit | nest it |
| 6 | a nested function | loc ≤ limit | lengthen it |
| 7 | a long function | longest ≤ limit | one long line |
| 8 | a long line | cc ≤ limit | add decisions |
| 9 | all five rules firing | critical < 3 | push three to CRITICAL |
| 10 | three criticals, raw above 40 | `score > 40` | a second bad function |
| 11 | two bad functions, score 0 | `thresholds != None` | pass None |
| 12 | None thresholds | `open` succeeds | a missing path |
| 13 | a missing path | none | — |

Thirteen iterations: every leaf of `review_file`'s own tree, every rule and
every severity band, without enumerating the inlined tree.

### 10. Finding 6 — a pipeline accumulates where a cube toggles

US18 and US38, analysed the same day, both produced Gray codes, because their
conditions are independent: flipping one changes one. Here the conditions are
**not** independent — they are all read from one file. Adding nesting adds lines,
which moves `loc`; adding decisions adds `if` statements, which adds nesting.

So iterations 4 to 8 cannot be a Gray code. Each negation asks for a file
satisfying one more constraint than the last, and the natural answer is to
*accumulate*: iteration 8's file trips all five rules because nothing it added
could take away what 4 to 7 put in.

**That is the practical difference between a cube and a pipeline.** A cube's
conditions can be set one at a time; a pipeline's are coupled through the input,
and the walk accumulates instead of toggling. The project now has three
exploration shapes on record — chain, cube, accumulation — each produced by the
same procedure on a differently shaped program.

### 11. Finding 7 — iteration 10 derived Finding 2 from the other direction

Negating `score > CAPPED_SCORE` at iteration 10 asks for a file whose raw score
is at or below 40 with three criticals present. **No edit to a single function
satisfies it**, for the reason Finding 2 states arithmetically. The solver's
answer is to add a second function.

Two techniques, one result, neither borrowed from the other. That is the
strongest form the project's cross-checking takes, and it is the second time in
this cycle that the symbolic and concolic analyses have confirmed each other
rather than merely agreeing — US18's live tree and its zero refused negations
being the first.

### 12. Finding 8 — a compositional walk inherits its callees' dead code

US09 `scan_file` is inlined here and US09's own walk refused a negation: its
`relative > 0` guard is dead. Reaching that guard through `review_file` would
need a function body indented less than its header, which `_body_end` already
excludes — so the dead code is still dead, for the same reason.

But **no negation in this walk was refused**, because none reached that guard:
the thirteen conditions negated are all in `review_file`, the rules and the
scorer. A compositional walk inherits unreachable code without re-deriving it,
which is the cost of not building the inlined tree and the reason US09's finding
is cited rather than repeated.

### 13. Finding 9 — what thirteen iterations did not touch

Four of the seven thresholds were never varied. The walk changed the *file* to
satisfy each negation, because that is what a user varies; it could equally have
tightened the limits, and a walk seeded with a strict `Thresholds` would reach
the same leaves without editing any code.

The two are not equivalent in one respect, and it is the respect that matters
for the report: **a limit can be set to a value no file can satisfy, and a file
cannot be written to satisfy a limit that is already impossible.** US23's
unsatisfiable `comment_ratio_min = 150` is exactly that case, and no walk over
files will ever find it.

### 14. Coverage

| Measure | Value |
|---|---|
| Decisions | 4 own; 26 functions reached |
| Inlined leaf combinations for one function | **32,768** — enumerated compositionally, not exhaustively |
| Loops | records loop at `k = 2` (sufficient); rule loop constant at 5 |
| Feasible paths of its own tree | **7 of 7** |
| Seams checked | **5** |
| Defects found | **3** — all by reviewing one real file |
| Dead code found in callees | **1** — inherited from US09, not re-derived |
| Refused negations | **0** |
| Unreachable scorer branches through the pipeline | **1** — the floor, for a one-function file |
| Concolic iterations | 13, **no backtracking** |
| Black-box tests | 29 |
| White-box tests | 58 |
| Statement coverage of `cli/review.py` | 100% |

## US06 — `core.line_metrics.line_length_grade(length, limit)`

Written 20 December 2026, after the Sprint 3 close. Owner: Gunjan (gsk17),
5 points.

**Reinstated from the product backlog.** The 6 December re-cut dropped it, and
the Sprint 3 review found that the same re-cut left three members at eight
functions against an individual requirement of nine. This is Gunjan's ninth.

### 1. The function, with branches labelled

```python
def line_length_grade(length, limit):
    if length < 0: raise ValueError(...)          # b1
    if limit < 1:  raise ValueError(...)          # b2
    if length <= limit:              return OK          # b3
    if length <= limit + limit // 2: return LONG        # b4
    if length < 2 * limit:           return VERY_LONG   # b5
    return EXTREME
```

### 2. Symbolic inputs and the tree

Two symbolic integers, V for length and L for limit. No callee.

| Path | Condition | Witness | Returns |
|---|---|---|---|
| P1 | `V < 0` | `(-1, 100)` | ValueError, length |
| P2 | `V >= 0, L < 1` | `(120, 0)` | ValueError, limit |
| P3 | `V <= L` | `(100, 100)` | OK |
| P4 | `V > L, V <= L + L//2` | `(101, 100)` | LONG |
| P5 | `V > L + L//2, V < 2L` | `(180, 100)` | VERY_LONG |
| P6 | `V >= 2L` | `(200, 100)` | EXTREME |

**Six leaves, six feasible at `L >= 3`.** The third function in the project
with no infeasible leaf, after US18 and US16 — and all three call nothing,
which is the same conclusion US18 reached: **infeasibility in this codebase is
produced by delegation, not by branching.**

### 3. Finding 1 — the first proof of equivalence in the project

The six path conditions are, character for character, the path conditions of
`classify_severity` with `actual` renamed:

| This function | `classify_severity` | Condition |
|---|---|---|
| P3 OK | INFO | `V <= L` |
| P4 LONG | MINOR | `V <= L + L//2` |
| P5 VERY_LONG | MAJOR | `V < 2L` |
| P6 EXTREME | CRITICAL | otherwise |

The trees are **isomorphic** — same shape, same order, four different labels —
so the symbolic analysis of one is a proof about the other. Every suite asserts
the correspondence over a bounded range rather than inferring it from the
source.

**Two functions with the same tree and no shared code stay equal only while
something checks.** The check costs three tests; without it a divergence
surfaces at a review where someone has to notice two files disagree. The
duplication itself is deliberate: `core/line_metrics.py` imports nothing from
`core/severity.py`, and the two answer different questions — a severity says
how serious a finding is, a grade says how long a line is. Returning `INFO` for
a line well inside its limit would put every line in the file into the issue
vocabulary.

### 4. Finding 2 — the band table, for the fourth time

P4 is infeasible at `L = 1` and P5 at `L` in {1, 2}, because `L // 2`
truncates.

| limit | reachable grades | feasible leaves |
|---|---|---|
| 1 | OK, EXTREME | 4 |
| 2 | OK, LONG, EXTREME | 5 |
| 3+ | all four | 6 |

US21, US23 and US24 produced this table from inside `core/rules.py`. **This is
the first appearance outside it, which settles what it is**: a property of the
two boundaries `L + L//2` and `2L`, and of nothing else. Four stories, one
cause, two expressions.

`Thresholds.validate` refuses `line_length_limit = 1`, so the degenerate row is
unreachable through the menu.

### 5. Finding 3 — scale invariance holds, and not for the obvious reason

US18's verdict is scale-invariant because `C > L` iff `kC > kL`. Here the same
claim is true and that proof does **not** work, because integer division does
not commute with multiplication:

| L | k | `k x (L + L//2)` | `kL + (kL)//2` |
|---|---|---|---|
| 3 | 3 | 12 | **13** |
| 5 | 3 | 21 | **22** |
| 7 | 5 | 50 | **52** |

**The boundary moves**, by `(k - 1) / 2` for odd L and odd k, so the scaled
band is strictly wider than k copies of the original.

The grade is still never affected. A scaled input is `k * V`, hence a multiple
of k, and the gap has width `(k - 1) / 2 < k`, so **no multiple of k can land
in it.** The widened band gains room no scaled input can occupy. Checked
exhaustively over 59 limits and 24 factors: zero disagreements, with the
boundary demonstrably moving in the same range.

This is the only property in the project that is true, looks like an earlier
one, and needs a different argument — the kind of thing a suite of examples
records as "same as US18" and is right about for the wrong reason.

### 6. The concolic walk

Seeded with `(137, 100)` — deliberately the same seed US24 used.

| It. | Input | Path | Negated | Next |
|---|---|---|---|---|
| 1 | `(137, 100)` | P4 | `V <= L + L//2` | `(180, 100)` |
| 2 | `(180, 100)` | P5 | `V < 2L` | `(200, 100)` |
| 3 | `(200, 100)` | P6 | `V > L` | `(100, 100)` |
| 4 | `(100, 100)` | P3 | `L >= 1` | `(100, 0)` |
| 5 | `(100, 0)` | P2 | `V >= 0` | `(-1, 100)` |
| 6 | `(-1, 100)` | P1 | none | — |

Six iterations, six paths, no backtracking, no refused negation.

**It is US24's walk exactly** — same seed, same order, same number of steps,
same leaf at each. The two functions are in different modules, written four
stories apart, sharing no code. A shared tree could be a coincidence of
boundaries; a shared *walk* is the same program. This walk produced no new
information, and that is the honest report: the cheapest outcome of a concolic
walk is "identical to one already done".

The seed-dependence recurs for the fourth time — a walk seeded with `(2, 1)`
finds the middle bands infeasible and truthfully reports complete coverage of a
four-path program. US24 attributed it to `classify_severity`; US06 does not
call that function and has it anyway, which confirms it belongs to the
boundaries.

### 7. Finding 4 — the function has no caller

`ReviewReport.longest_line_grade` has existed since Sprint 0 and nothing fills
it. `review_file` completes six fields per record and this is not one of them,
so **US06 is unreachable from `main`**: not a dead branch but a dead function.

The same is true of US16 and US32, the other two stories reinstated in this
cycle. All three were written to fill fields the model has always carried.
Until something fills them the fields read as defaults, and a marker reading
the pipeline will reasonably ask what fills them. Six lines in `review_file`
close it; the review's action list carries the item.

### 8. Coverage

| Measure | Value |
|---|---|
| Decisions | 5 |
| Loops | none |
| Feasible paths | **6 of 6** at `limit >= 3`; 4 at limit 1 |
| Dead branches found | 0 |
| Refused negations | 0 |
| Equivalence proved | **1** — isomorphic to `classify_severity` |
| Concolic iterations | 6, no backtracking, identical to US24's walk |
| Callers in the runtime | **0** |
| Black-box tests | 29 |
| White-box tests | 44 |
| Statement coverage of `core/line_metrics.py` | 100% |

**This completes Gunjan's nine functions**: US01, US02, US03, US04, US07,
US08, US09, US37 and US06.
