"""White-box tests for rule_length - US21, Saaket (ssl21).

Technique: symbolic execution, inter-procedural by inlining.
Function under test: core.rules.rule_length(loc, limit, line).

**Symbolic inputs.** Two symbolic integers that matter, V for loc and L for
limit, plus a third argument `line` that appears in no path condition. Inlining
`classify_severity` gives nine leaves, of which six are reachable.

    Path  Path condition                            Witness      Returns
    P1    V < 0                                     (-1, 50)     ValueError, loc
    P2    V >= 0, L < 1                             (60, 0)      ValueError, limit
    P3    V >= 0, L >= 1, V <= L                    (50, 50)     None
    P4    V > L, V <= L + L//2                      (51, 50)     MINOR
    P5    V > L + L//2, V < 2L                      (90, 50)     MAJOR
    P6    V >= 2L                                   (100, 50)    CRITICAL
    --    V > L and V < 0                           none         INFEASIBLE
    --    V > L and L < 1  (callee's own guard)     none         INFEASIBLE
    --    V > L and V <= L (callee's INFO branch)   none         INFEASIBLE

P4 to P6 carry `V >= 0, L >= 1` forward implicitly; they are omitted from the
table because `V > L >= 1` implies both.

### Finding 1 - inlining introduces three leaves that no input can reach

`classify_severity` validates `actual < 0` and `limit < 1` and returns INFO
when `actual <= limit`. All three are dead through this caller: the rule has
already validated both arguments, and it calls the callee only on the branch
where `V > L`.

So the callee has six leaves of its own and contributes three to the inlined
program. **The unreachable fraction is not a defect and not coverage debt** -
it is the cost of a callee that is safe to call from anywhere, paid by a caller
that has already established its preconditions. `classify_severity` is reached
from four rules and from `reachable_severities`, and only one of those five
callers could omit the validations.

The same result was proved for the rule shape at US22. This is its fourth
instance and the first where it was predicted before the analysis rather than
discovered by it.

### Finding 2 - INFO is unreachable through the entire rule engine

The argument above is not specific to `rule_length`. Every `rule_*` function
in `core/rules.py` returns None rather than calling the callee when the
measurement is within its limit, so **no Issue the tool can construct via a
rule ever carries INFO**.

One of the four severity constants is therefore structurally absent from every
report. That is a design consequence worth stating plainly: the severity scale
has four values and the rule engine can emit three. INFO exists for
`classify_severity`'s own contract - a measurement within its limit is
informational - and nothing in the pipeline consumes it.

### Finding 3 - how many paths are feasible depends on the value of L

This is the finding that distinguishes this function from every other one
analysed in this project. P4's and P5's feasibility is not a property of the
code alone.

P4 requires an integer V with `L < V <= L + L//2`, which needs
`L // 2 >= 1`, so **P4 is infeasible when L = 1.**

P5 requires an integer V with `L + L//2 < V < 2L`, which needs
`L - L//2 >= 2`. For even L that is `L >= 4`; for odd L it is
`(L + 1) / 2 >= 2`, so `L >= 3`. Combining, **P5 is infeasible for L in
{1, 2}.**

    L      feasible severities
    1      CRITICAL only
    2      MINOR, CRITICAL
    3+     MINOR, MAJOR, CRITICAL

So a structurally identical program has four, five or six feasible paths
depending on one input. Path coverage is usually reported as a property of a
function; here it is a property of a function *and a configuration*.

**This is the same fact the defect fix merged on 30 November reports at
runtime.** `reachable_severities(L)` returns exactly the third column above,
and `MIN_SOUND_LIMIT = 3` is the smallest L for which the table is full.
`Thresholds.validate` now refuses L = 1, so the first row is unreachable
through configuration and reachable by a direct call - which is why
`reachable_severities(1)` is still computable and still tested.

### Finding 4 - the MINOR bound does not scale, and no integer exploits the gap

`L + L // 2` applies the floor to the limit before the comparison, so the
bound is not a fixed multiple of L and the scaled bound is not the scaled
original:

    L = 3   MINOR ends at 4;  doubled, that would be 8
    L = 6   MINOR ends at 9

The band at L = 6 is one wider than the band at L = 3 doubled. Scaling
invariance survives anyway, because for odd L the bound is already
`(3L - 1) / 2`, the largest integer below `3L / 2`, so the slack the
truncation opens is strictly less than one and **no integer measurement can
occupy it.**

Contrast US03 finding 5, where `(W * f) // (L * f) == W // L` holds exactly
because the floor is applied *after* the division and the factor cancels. The
two functions differ only in where the floor sits relative to the
multiplication, and that placement decides whether the invariance is exact or
merely lucky.

Checked exhaustively below rather than assumed, because "lucky" invariance is
the kind that breaks when a bound is edited.

### Finding 5 - the message is a function of V and L alone

The Issue's message is built by one format string from the two measurements.
It contains no field supplied by a caller, no file name and no function name,
so the set of messages this rule can produce is `{f(V, L)}` over the integers
and contains no character outside digits, spaces and the fixed words.

**US33's storage format depends on this.** Pipe-delimited lines with no
escaping are invertible only when no field contains a pipe, and the guarantee
comes from the producers rather than from the format. This finding is that
guarantee for one of the four rules; the black-box suite asserts it for all
four over every limit from 1 to 19.

It also identifies what would break the format: a rule whose message
interpolated a *name*. US25 `rule_duplication` is the candidate.

### Finding 6 - `line` is symbolically free on every path

The third argument appears in no path condition. It is validated nowhere,
compared nowhere, and copied into the Issue unchanged, so every path condition
above is a constraint on two variables while the function takes three.

That is deliberate: the rule trusts the scanner on line numbering. The cost is
that a scanner defect producing line 0 or a negative line would be carried
into the report silently, and no test of this function could detect it. The
honest place for that check is `scan_file` (US09), where line numbers are
produced.
"""

import pytest

from core.rules import (
    CODE_LENGTH,
    rule_complexity,
    rule_length,
    rule_nesting,
    rule_params,
)
from core.severity import CRITICAL, INFO, MAJOR, MINOR, classify_severity


def test_p1_negative_loc():
    with pytest.raises(ValueError) as caught:
        rule_length(-1, 50, 7)
    assert "loc" in str(caught.value)


def test_p2_a_limit_below_one():
    with pytest.raises(ValueError) as caught:
        rule_length(60, 0, 7)
    assert "limit" in str(caught.value)


def test_p3_within_the_limit():
    assert rule_length(50, 50, 7) is None


def test_p4_minor():
    assert rule_length(51, 50, 7).severity == MINOR


def test_p5_major():
    assert rule_length(90, 50, 7).severity == MAJOR


def test_p6_critical():
    assert rule_length(100, 50, 7).severity == CRITICAL


def test_finding_1_the_callees_validations_are_dead_through_this_caller():
    # Every input reaching classify_severity satisfies its preconditions, so
    # neither of its guards can fire. Exhausted over the range.
    for limit in range(1, 30):
        for loc in range(limit + 1, limit * 3 + 4):
            assert loc >= 0 and limit >= 1          # the callee's guards
            assert rule_length(loc, limit, 7) is not None


def test_finding_2_info_is_unreachable_through_every_rule():
    # Not specific to rule_length: no rule in core.rules can emit INFO
    for limit in range(1, 20):
        for measurement in range(0, 90):
            for rule in (rule_length, rule_params, rule_nesting,
                         rule_complexity):
                issue = rule(measurement, limit, 7)
                assert issue is None or issue.severity != INFO
    # and the callee can, when called directly
    assert classify_severity(3, 10) == INFO


def test_finding_3_the_feasible_severities_depend_on_the_limit():
    def reachable(limit):
        found = set()
        for loc in range(limit + 1, 4 * limit + 8):
            found.add(rule_length(loc, limit, 7).severity)
        return found

    assert reachable(1) == {CRITICAL}
    assert reachable(2) == {CRITICAL, MINOR}
    for limit in range(3, 25):
        assert reachable(limit) == {CRITICAL, MAJOR, MINOR}


def test_finding_3_major_is_infeasible_exactly_below_three():
    # P5 needs an integer strictly between L + L//2 and 2L
    for limit in range(1, 25):
        window = [v for v in range(limit + limit // 2 + 1, 2 * limit)]
        if limit < 3:
            assert window == []
        else:
            assert window != []


def test_finding_4_scaling_preserves_the_severity_for_every_factor():
    # exhaustive over the plausible range - the invariance is lucky, not
    # structural, so it is checked rather than assumed
    for limit in range(1, 30):
        for loc in range(limit + 1, 4 * limit + 6):
            expected = rule_length(loc, limit, 7).severity
            for factor in range(2, 9):
                scaled = rule_length(loc * factor, limit * factor, 7)
                assert scaled.severity == expected


def test_finding_4_the_bound_itself_does_not_scale():
    # the gap the truncation opens, which no integer can occupy
    assert 3 + 3 // 2 == 4
    assert 6 + 6 // 2 == 9          # not 2 * 4 == 8
    assert (3 + 3 // 2) * 2 != 6 + 6 // 2


def test_finding_5_the_message_contains_only_the_two_numbers():
    for limit in range(1, 20):
        for loc in (limit + 1, limit * 2, limit * 7):
            message = rule_length(loc, limit, 7).message
            assert str(loc) in message and str(limit) in message
            assert "|" not in message
            assert set(message) <= set("0123456789 abcdefghijklmnopqrstuvwxyz")


def test_finding_6_line_is_free_on_every_path():
    # the same path, every line number, no decision affected
    for line in (1, 2, 7, 999, 2 ** 31):
        issue = rule_length(90, 50, line)
        assert issue.severity == MAJOR
        assert issue.code == CODE_LENGTH
        assert issue.line == line
