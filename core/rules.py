"""Rule engine - member M3 (ssl21, Saaket).

One function per rule. Each takes the measurements the scanner and the
complexity module produced, compares them against a configured limit, and
returns either an Issue or None. A rule never prints, never reads a file and
never decides a severity for itself: the severity comes from
core.severity.classify_severity, so that every rule in the tool grades its
findings on the same scale.

Returning None for "nothing wrong" rather than an empty list keeps the caller
simple - the report builder can drop the Nones in one pass.
"""

from core.severity import classify_severity
from model.issue import Issue

#: rule codes, one per rule. The code identifies the rule, not the severity.
CODE_COMPLEXITY = "CC001"
CODE_NESTING = "NEST001"
CODE_PARAMS = "PAR001"
CODE_LENGTH = "LEN001"
CODE_COMMENTS = "DOC001"
CODE_LINE_LENGTH = "LINE001"


def rule_complexity(cc, limit, line):
    """Raise an issue when a function is too complex - US19.

    Returns None when the cyclomatic complexity is within the limit, and an
    Issue when it is over. The limit is inclusive: a function sitting exactly
    on the configured maximum is acceptable, so the comparison is `cc <= limit`
    and not `cc < limit`.

    The severity is delegated to classify_severity rather than banded here.
    That matters for more than tidiness: it is the reason a complexity of 11
    against a limit of 10 is reported as MINOR while 20 against the same limit
    is CRITICAL, without this function knowing anything about the bands. If the
    project ever changes how far past a limit counts as serious, this rule does
    not change at all.
    """
    if cc < 0:                             # complexity is a count of paths
        raise ValueError("cc must not be negative, got %r" % (cc,))
    if limit < 1:                          # the contract classify_severity sets
        raise ValueError("limit must be at least 1, got %r" % (limit,))
    if cc <= limit:                        # within budget: no finding
        return None
    severity = classify_severity(cc, limit)
    message = "cyclomatic complexity %d exceeds limit %d" % (cc, limit)
    return Issue(CODE_COMPLEXITY, severity, line, message)


def rule_nesting(depth, limit, line):
    """Raise an issue when a function is nested too deeply - US20.

    The same shape as rule_complexity: None when the measurement is within its
    limit, an Issue when it is over, and the severity delegated to
    classify_severity so that every rule in the tool grades on one scale. The
    limit is inclusive, so a function sitting exactly on the configured
    maximum is acceptable.

    The duplication with rule_complexity is deliberate. The two could be one
    parameterised function taking a code and a message template, but each rule
    is a separately graded user story owned by a different member, and a shared
    helper would put two sets of marks inside one function. The cost is a
    near-identical body; the benefit is that the two can be assessed apart.

    What the two rules must share is the banding, and they do - both call
    classify_severity rather than deciding for themselves. A test in
    khm12/test/blackbox/equivalence_partitioning/ asserts that the two produce
    identical severities for identical numbers while carrying different codes,
    which is what would fail if either one re-implemented the bands.
    """
    if depth < 0:                          # a nesting depth is never negative
        raise ValueError("depth must not be negative, got %r" % (depth,))
    if limit < 1:                          # the contract classify_severity sets
        raise ValueError("limit must be at least 1, got %r" % (limit,))
    if depth <= limit:                     # within budget: no finding
        return None
    severity = classify_severity(depth, limit)
    message = "nesting depth %d exceeds limit %d" % (depth, limit)
    return Issue(CODE_NESTING, severity, line, message)


def rule_params(param_count, limit, line):
    """Raise an issue when a signature takes too many parameters - US22.

    The third rule in this module, and the third built to the shape US19
    established: None when the measurement is within its limit, an Issue when
    it is over, and the severity delegated to classify_severity.

    By the third instance the shape is worth stating as a contract rather than
    a coincidence. Every rule_* function in this module:

      * validates its measurement and its limit, in that order;
      * treats the limit as inclusive, so sitting exactly on it is acceptable;
      * returns None rather than an INFO-severity issue when nothing is wrong;
      * carries its own code constant and its own message, and decides nothing
        about severity.

    Tests in all three members' black-box packages assert that the three rules
    produce identical severities for identical numbers while carrying different
    codes, which is what would fail if any of them re-implemented the bands.
    """
    if param_count < 0:                    # a parameter count is never negative
        raise ValueError("param_count must not be negative, got %r"
                         % (param_count,))
    if limit < 1:                          # the contract classify_severity sets
        raise ValueError("limit must be at least 1, got %r" % (limit,))
    if param_count <= limit:               # within budget: no finding
        return None
    severity = classify_severity(param_count, limit)
    message = "%d parameters exceeds limit %d" % (param_count, limit)
    return Issue(CODE_PARAMS, severity, line, message)


def rule_length(loc, limit, line):
    """Raise an issue when a function is too long - US21.

    The fourth rule in this module, and the fourth built to the shape US19
    established and US22 wrote down as a contract: None when the measurement is
    within its limit, an Issue when it is over, the limit treated as inclusive,
    and the severity delegated to `classify_severity`.

    **By the fourth instance the shape is a contract rather than a
    coincidence.** This function adds nothing to it. The only things that differ
    from `rule_params` are the name of the measurement, the code constant and
    the wording of the message - which is the point, and is why the test that
    matters most for this story is not in this story at all: a test in
    ssl21/test/blackbox/ asserts that all four rules produce identical
    severities for identical numbers while carrying four distinct codes. That
    is the only test in the suite that would fail if any one of the four
    re-implemented the bands.

    **A zero-line function is not this rule's problem.** 0 is not over any
    limit, so this returns None. A zero-line function is a real defect, but
    reporting it here would mean one rule firing on both too much code and no
    code, which makes its own message ("function is 0 lines, exceeds limit 50")
    nonsense. US15 `function_length_rating` has a SHORT band for exactly that
    case: the rule reports one thing, and the rating describes the spectrum.
    """
    if loc < 0:                            # a line count is never negative
        raise ValueError("loc must not be negative, got %r" % (loc,))
    if limit < 1:                          # the contract classify_severity sets
        raise ValueError("limit must be at least 1, got %r" % (limit,))
    if loc <= limit:                       # within budget: no finding
        return None
    severity = classify_severity(loc, limit)
    message = "%d lines exceeds limit %d" % (loc, limit)
    return Issue(CODE_LENGTH, severity, line, message)


def rule_comment_ratio(ratio, minimum, line):
    """Raise an issue when a file is insufficiently commented - US23.

    The fifth rule in this module, and **the first that compares against a
    floor rather than a ceiling**. Every rule before it fires when a
    measurement exceeds a limit; this one fires when a measurement falls short
    of one.

    `classify_severity(actual, limit)` bands by how far `actual` has gone
    *past* `limit`, so it cannot be handed a shortfall - the scale runs the
    wrong way. Three options were open: band here and break the contract US22
    wrote down, invert `classify_severity` and touch every existing rule, or
    transform the measurement. The transformation is taken:

        shortfall = minimum - ratio
        severity  = classify_severity(minimum + shortfall, minimum)

    A file three points short of a 10% minimum is graded exactly as a function
    three over a limit of 10. **The contract survives** - this rule validates
    its measurement then its threshold, treats the threshold as inclusive,
    returns None rather than an INFO issue, carries its own code and message,
    and decides nothing about severity. What weakens is the claim: the shape is
    now five rules, one of which transforms its measurement before delegating.

    **CRITICAL is reachable only at `ratio == 0`.** The shortfall cannot exceed
    the minimum, because the ratio cannot fall below zero, so the top band is a
    single input rather than the unbounded range the other four rules have.

    That resembles the band collapse `Thresholds.validate` was tightened to
    prevent on 27 November, and it is not the same thing. **The difference is
    whether information is lost.** A nesting limit of 1 squashes an unbounded
    set of measurements into one band, so depth 2 and depth 40 become
    indistinguishable. Here the shortfall is bounded by the minimum, so a
    minimum of 1 has exactly one failing input and one band to hold it, and a
    minimum of 2 has two of each. Every failing input stays distinguishable at
    every minimum.

    So `comment_ratio_min`'s exemption from `MIN_SEVERITY_LIMIT` still holds -
    but **not for the reason recorded beside it**, which says the threshold is
    "compared directly, never banded". This function bands it. The surviving
    reason is the one above, and the note in `model/thresholds.py` is on the
    Sprint 2 retrospective agenda to be corrected.
    """
    if ratio < 0 or ratio > 100:           # a percentage, as US04 produces it
        raise ValueError("ratio must be between 0 and 100, got %r" % (ratio,))
    if minimum < 1:                        # the contract classify_severity sets
        raise ValueError("minimum must be at least 1, got %r" % (minimum,))
    if ratio >= minimum:                   # the floor is inclusive: no finding
        return None
    shortfall = minimum - ratio            # bounded above by the minimum
    severity = classify_severity(minimum + shortfall, minimum)   # mirrored
    message = "comment ratio %d%% is below minimum %d%%" % (ratio, minimum)
    return Issue(CODE_COMMENTS, severity, line, message)


def rule_line_length(length, limit, line):
    """Raise an issue when a function's longest line is too long - US24.

    The sixth rule, and **the first in two stories to add nothing to the
    shape**. US23 `rule_comment_ratio` had to mirror its measurement because it
    compares against a floor; this one is a ceiling rule like the first four,
    so the contract US22 wrote into this module applies unchanged.

    **It measures the longest line in a function, not every long line**, and
    reports one issue against the line the function starts at. A function with
    forty over-long lines and one with a single over-long line therefore
    produce the same finding.

    That is a deliberate narrowing. The alternative is a `FunctionRecord`
    carrying a list of offending line numbers, which makes every function
    downstream take a list where it currently takes an integer - and the
    project's design principle, from `core/scanner.py`'s own docstring onward,
    is that everything after the scanner works on integers. Keeping that is
    worth more than the precision.

    Worth knowing when reading a report: `LINE001` means *the longest line is
    too long*, not *a line is too long*. The two differ as soon as a reader
    goes looking for the offending line.

    **A zero-length line is a blank line, and a blank line is never too long**,
    so this returns None - as `rule_length` does for a zero-line function.
    Neither rule reports the absence of the thing it exists to measure too much
    of, which is the division of labour US15 and US21 settled between rules and
    ratings.
    """
    if length < 0:                         # a line length is never negative
        raise ValueError("length must not be negative, got %r" % (length,))
    if limit < 1:                          # the contract classify_severity sets
        raise ValueError("limit must be at least 1, got %r" % (limit,))
    if length <= limit:                    # within budget: no finding
        return None
    severity = classify_severity(length, limit)
    message = "longest line %d characters exceeds limit %d" % (length, limit)
    return Issue(CODE_LINE_LENGTH, severity, line, message)
