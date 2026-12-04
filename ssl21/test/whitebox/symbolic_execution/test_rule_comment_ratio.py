"""White-box tests for rule_comment_ratio - US23, Saaket (ssl21).

Technique: symbolic execution, inter-procedural by inlining, with MC/DC.
Function under test: core.rules.rule_comment_ratio(ratio, minimum, line).

**Symbolic inputs.** Two symbolic integers that matter, R for ratio and M for
minimum, with the derived terms `S = M - R` for the shortfall and
`A = M + S = 2M - R` for the mirrored measurement. `line` appears in no path
condition.

    Path  Path condition                           Witness      Returns
    P1    R < 0 or R > 100                         (-1, 10)     ValueError, ratio
    P2    0 <= R <= 100, M < 1                     (5, 0)       ValueError, minimum
    P3    0 <= R <= 100, M >= 1, R >= M            (10, 10)     None
    P4    R < M, A <= M + M//2                     (9, 10)      MINOR
    P5    R < M, A > M + M//2, A < 2M              (4, 10)      MAJOR
    P6    R < M, A >= 2M                           (0, 10)      CRITICAL
    --    A < 0                                    none         INFEASIBLE (c1)
    --    M < 1 at the callee                      none         INFEASIBLE (c2)
    --    A <= M                                   none         INFEASIBLE (c3)

Nine leaves, **six feasible.**

### Finding 1 - b1's operands cannot both be true, so MC/DC costs three tests not four

b1 is `R < 0 or R > 100`. A disjunction normally needs four operand
combinations for condition coverage and a careful choice for MC/DC. Here:

    R      R < 0   R > 100   b1
    -1     TRUE    FALSE     TRUE
    101    FALSE   TRUE      TRUE
    50     FALSE   FALSE     FALSE
    --     TRUE    TRUE      **unsatisfiable**

**No integer is both below 0 and above 100.** So the TRUE/TRUE row is an
infeasible operand combination, and the three remaining rows give condition
coverage *and* MC/DC together: each operand is shown to flip the outcome on its
own while the other is held FALSE, which is exactly the MC/DC requirement.

That is a cheaper result than the general case and worth stating, because the
usual advice - "a disjunction needs four cases" - would send a tester looking
for a fourth input that does not exist. The reason it does not exist is that
the two operands partition a *range*, and range guards of this shape are always
mutually exclusive.

### Finding 2 - three leaves of the callee are dead, for a different reason than US21's

The same three leaves are unreachable as in US21, and only one of the three
arguments carries over unchanged.

* **c2** (`limit < 1`) is dead because b2 already rejected `M < 1`. Identical to
  US21.
* **c1** (`actual < 0`) is dead because `A = M + S` with `M >= 1` and `S >= 1`,
  so `A >= 2`. US21's argument was that the measurement was validated
  non-negative; here the measurement reaching the callee is *constructed*, and
  it is positive by construction rather than by validation.
* **c3** (`actual <= limit`) is dead because `A = M + S` with `S >= 1`, so
  `A >= M + 1 > M`. US21's argument was `V > L` from its own b3; here b3 gives
  `R < M`, which is not directly a statement about `A` at all - it has to be
  pushed through the mirror first.

**So the conclusion is inherited and the proof is not.** A fifth rule
conforming to US22's contract would have inherited all three arguments
verbatim; this one conforms to the contract and needs its own.

### Finding 3 - the mirror inherits US21's input-dependent feasibility exactly

c4 needs an integer `A` with `M < A <= M + M//2`, which needs `M//2 >= 1`, so
**c4 is infeasible when M = 1.**

c5 needs `M + M//2 < A < 2M`, which needs `M - M//2 >= 2`, so **c5 is
infeasible for M in {1, 2}.**

| minimum | feasible severities | feasible paths |
|---|---|---|
| 1 | CRITICAL only | 4 |
| 2 | MINOR, CRITICAL | 5 |
| 3+ | MINOR, MAJOR, CRITICAL | 6 |

**This is the same table US21 produced**, which is not obvious in advance: the
mirror changes which inputs reach which band, and it turns out not to change
*how many* bands exist. The reason is that feasibility depends on the width of
the bands between `M`, `M + M//2` and `2M`, and the mirror moves the
measurement without moving those bounds.

So the finding US21 called the most consequential thing either white-box
technique found - that a walk seeded with `limit = 1` reports complete coverage
of a four-path program - applies here too, unchanged.

### Finding 4 - CRITICAL is one input, and the mirror inverts the band sizes

CRITICAL requires `A >= 2M`, so `M + S >= 2M`, so `S >= M`, so `R <= 0`, so
**`R == 0` exactly.** One input per minimum.

Counting the rest: there are `M` failing inputs in all (`R` from 0 to `M - 1`),
and they divide as

    MINOR      S in 1 .. M//2                M//2 inputs
    MAJOR      S in M//2+1 .. M-1            M - 1 - M//2 inputs
    CRITICAL   S == M                         1 input

which sums to `M`. So MINOR and MAJOR take roughly half each and CRITICAL takes
one, and CRITICAL's share is `1/M` - 10% of failures at the default minimum of
10, 2% at a minimum of 50.

**The four max-rules are the other way round.** There CRITICAL covers an
unbounded range and is the commonest severity for a badly out-of-bounds
measurement; here it is the rarest and shrinks as the threshold tightens. The
mirror preserves the *ordering* of the bands and inverts their *sizes*, which
is a consequence nobody stated when the transformation was chosen on 2
December.

It is defensible: a file with no comments at all is a different kind of problem
from a file with some but too few, and making it the sole CRITICAL says so. But
it means severity counts from this rule are not comparable with severity counts
from the other four, and `score_from_issues` weights them identically.
**Flagged for the retrospective** alongside the justification correction.

### Finding 5 - `validate` has a floor and no ceiling, and this rule shows why that matters

`Thresholds.validate` rejects a `comment_ratio_min` below 1 and accepts any
value above it. Nothing rejects 150.

A minimum above 100 **cannot be satisfied by any file**, because `ratio` is a
percentage and b1 caps it at 100. Every file reviewed under such a
configuration carries a `DOC001` issue, and the severity is whatever the mirror
produces - at `M = 150` a perfectly commented file (`R = 100`) is reported
MINOR, because `A = 200` and `M + M//2 = 225`.

So the misconfiguration does not announce itself with CRITICALs; it produces a
mild, plausible finding against every file in the project. **The 27 November
fix added a floor because a small limit collapsed the bands; a large minimum
has the opposite failure and is still accepted.**

Recorded rather than fixed here, because changing `validate` is not this
story's job and the Sprint 1 retrospective's precedent is that threshold policy
is a team decision. The arithmetic is below so the review does not have to
re-derive it.
"""

import pytest

from core.rules import rule_comment_ratio, rule_params
from core.severity import CRITICAL, INFO, MAJOR, MINOR
from model.thresholds import Thresholds


def test_p1_by_the_first_operand():
    with pytest.raises(ValueError) as caught:
        rule_comment_ratio(-1, 10, 7)
    assert "ratio" in str(caught.value)


def test_p1_by_the_second_operand():
    with pytest.raises(ValueError) as caught:
        rule_comment_ratio(101, 10, 7)
    assert "ratio" in str(caught.value)


def test_p2_a_minimum_below_one():
    with pytest.raises(ValueError) as caught:
        rule_comment_ratio(5, 0, 7)
    assert "minimum" in str(caught.value)


def test_p3_at_the_minimum():
    assert rule_comment_ratio(10, 10, 7) is None


def test_p4_minor():
    assert rule_comment_ratio(9, 10, 7).severity == MINOR


def test_p5_major():
    assert rule_comment_ratio(4, 10, 7).severity == MAJOR


def test_p6_critical():
    assert rule_comment_ratio(0, 10, 7).severity == CRITICAL


def test_finding_1_the_operands_of_b1_are_mutually_exclusive():
    # the TRUE/TRUE row is unsatisfiable, exhausted over the integers that
    # could plausibly reach it
    for ratio in range(-200, 300):
        both = (ratio < 0) and (ratio > 100)
        assert both is False


def test_finding_1_mc_dc_for_b1_in_three_tests():
    # operand 1 flips the outcome with operand 2 held FALSE
    with pytest.raises(ValueError):
        rule_comment_ratio(-1, 10, 7)
    # operand 2 flips the outcome with operand 1 held FALSE
    with pytest.raises(ValueError):
        rule_comment_ratio(101, 10, 7)
    # both FALSE
    assert rule_comment_ratio(50, 10, 7) is None


def test_finding_2_the_mirrored_measurement_is_always_above_the_minimum():
    # why c1 and c3 are dead: A = M + S with S >= 1
    for minimum in range(1, 40):
        for ratio in range(0, minimum):
            shortfall = minimum - ratio
            mirrored = minimum + shortfall
            assert shortfall >= 1
            assert mirrored >= 2            # c1 dead
            assert mirrored > minimum        # c3 dead
            assert rule_comment_ratio(ratio, minimum, 7).severity != INFO


def test_finding_3_the_feasible_bands_match_us21_exactly():
    def mine(minimum):
        return {rule_comment_ratio(r, minimum, 7).severity
                for r in range(0, minimum)}

    def theirs(limit):
        return {rule_params(v, limit, 7).severity
                for v in range(limit + 1, 4 * limit + 8)}

    assert mine(1) == theirs(1) == {CRITICAL}
    assert mine(2) == theirs(2) == {CRITICAL, MINOR}
    for value in range(3, 25):
        assert mine(value) == theirs(value) == {CRITICAL, MAJOR, MINOR}


def test_finding_4_critical_is_exactly_one_input_per_minimum():
    for minimum in range(1, 40):
        criticals = [r for r in range(0, minimum)
                     if rule_comment_ratio(r, minimum, 7).severity == CRITICAL]
        assert criticals == [0]


def test_finding_4_the_band_sizes_follow_the_formula():
    for minimum in range(1, 40):
        bands = [rule_comment_ratio(r, minimum, 7).severity
                 for r in range(0, minimum)]
        assert bands.count(MINOR) == minimum // 2
        assert bands.count(MAJOR) == minimum - 1 - minimum // 2
        assert bands.count(CRITICAL) == 1
        assert len(bands) == minimum


def test_finding_4_the_max_rules_have_the_opposite_shape():
    # over a comparable window, CRITICAL dominates for rule_params and is the
    # rarest for this rule
    limit = 10
    theirs = [rule_params(v, limit, 7).severity
              for v in range(limit + 1, 4 * limit + 1)]
    mine = [rule_comment_ratio(r, limit, 7).severity for r in range(0, limit)]
    assert theirs.count(CRITICAL) > theirs.count(MINOR)
    assert mine.count(CRITICAL) < mine.count(MINOR)


def test_finding_5_validate_accepts_an_unsatisfiable_minimum():
    # there is a floor and no ceiling
    assert Thresholds.validate("comment_ratio_min", 150) is True
    assert "comment_ratio_min" not in Thresholds.SEVERITY_LIMITS


def test_finding_5_an_unsatisfiable_minimum_fails_every_file_mildly():
    # even a fully commented file is reported, and only as MINOR
    assert rule_comment_ratio(100, 150, 7) is not None
    assert rule_comment_ratio(100, 150, 7).severity == MINOR
    # and no ratio can satisfy it
    for ratio in range(0, 101):
        assert rule_comment_ratio(ratio, 150, 7) is not None
