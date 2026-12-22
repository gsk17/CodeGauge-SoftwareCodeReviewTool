"""Complexity metrics - member M2 (khm12, Kasam).

Every function here takes integers and returns an integer or a rating string.
The branching is written out explicitly rather than as table lookups: the module
is graded on cyclomatic complexity and on how clearly its symbolic execution
trees can be drawn, and explicit branches make both visible. Readability is
carried by the names, docstrings and per-branch comments instead.
"""


def decision_points(if_count, elif_count, for_count, while_count, except_count,
                    comprehension_count):
    """Total decision points in a function - US10.

    A decision point is anything that adds an outgoing edge to the control flow
    graph: each if, elif, for, while and except, plus each comprehension.
    Cyclomatic complexity is computed from this total.
    """
    counts = (("if_count", if_count), ("elif_count", elif_count),
              ("for_count", for_count), ("while_count", while_count),
              ("except_count", except_count),
              ("comprehension_count", comprehension_count))
    for name, value in counts:
        if value < 0:
            raise ValueError("%s must not be negative, got %r" % (name, value))
    return (if_count + elif_count + for_count + while_count + except_count
            + comprehension_count)


def cyclomatic_complexity(decision_point_count, bool_operators):
    """Cyclomatic complexity of a single-entry function - US11.

    McCabe's measure for a function with one entry and one exit is
    E - N + 2, which for structured code collapses to one more than the
    number of independent decisions. Each boolean operator inside a
    condition adds a decision of its own, because `if a and b` short
    circuits and so carries two outgoing edges rather than one.

    The constant 1 is not an adjustment: a function with no decisions
    still has exactly one path through it, so the lowest possible
    complexity is 1 and never 0.
    """
    if decision_point_count < 0:
        raise ValueError("decision_point_count must not be negative, got %r"
                         % (decision_point_count,))
    if bool_operators < 0:
        raise ValueError("bool_operators must not be negative, got %r"
                         % (bool_operators,))
    return decision_point_count + bool_operators + 1


def max_nesting_depth(depths):
    """Deepest nesting reached anywhere in a function - US12.

    Takes the per-line nesting depths produced by the scanner and returns the
    largest. An empty list is 0 rather than an error: a function with no lines
    is not nested, and the caller should not have to special-case it.

    Every element is validated before the scan begins, so a negative depth is
    rejected even when it is not the largest value in the list. Validating
    inside the scan would let a negative value pass unnoticed whenever a
    larger valid value had already been seen.
    """
    for depth in depths:
        if depth < 0:                      # a nesting depth is never negative
            raise ValueError("nesting depth must not be negative, got %r"
                             % (depth,))
    deepest = 0                            # the answer for an empty list
    for depth in depths:
        if depth > deepest:                # a new maximum
            deepest = depth
    return deepest


#: parameter count ratings, best to worst
RATING_OK = "OK"
RATING_MANY = "MANY"
RATING_EXCESSIVE = "EXCESSIVE"

#: function length ratings, best to worst. LENGTH_OK shares its value with
#: RATING_OK deliberately: two scales, one word for "fine". They live in
#: different FunctionRecord fields, so nothing in the data is ambiguous.
LENGTH_SHORT = "SHORT"
LENGTH_OK = "OK"
LENGTH_LONG = "LONG"
LENGTH_VERY_LONG = "VERY_LONG"


def parameter_count_rating(param_count, limit):
    """Rate a function signature by how many parameters it takes - US14.

    Three bands: within the limit is OK, up to twice the limit is MANY, and
    anything above twice the limit is EXCESSIVE. The thresholds are relative to
    the configured limit rather than fixed numbers, so the rating means the
    same thing whatever limit a project sets.

    **The bands are not evenly sized, and the top one is unbounded.** At a
    limit of 4, OK covers 0-4, MANY covers 5-8, and EXCESSIVE is everything
    from 9 upward - so a signature with twelve parameters and one with ninety
    are rated identically. That is intended: once a signature is excessive the
    exact count stops being useful, and the issue list rather than the rating
    is what a reader should turn to. It does mean the rating cannot be used to
    rank two bad signatures against each other.

    Unlike the severity bands in `core.severity`, no limit makes a rating
    unreachable here: the MANY band always holds exactly `limit` values, so it
    is never empty however small the limit.
    """
    if param_count < 0:                    # a parameter count is never negative
        raise ValueError("param_count must not be negative, got %r"
                         % (param_count,))
    if limit < 1:                          # a limit of zero would fail every
        raise ValueError("limit must be at least 1, got %r" % (limit,))
    if param_count <= limit:               # within budget
        return RATING_OK
    if param_count <= 2 * limit:           # over, but not by much
        return RATING_MANY
    return RATING_EXCESSIVE                # implicit else: beyond twice the limit


#: penalty points charged for each nesting level past the limit
NESTING_PENALTY_PER_LEVEL = 5

#: the most any single function can be charged for nesting
NESTING_PENALTY_CAP = 25


def nesting_penalty(depth, limit):
    """Penalty points charged for nesting past a limit - US13.

    Five points per level over the limit, capped at twenty-five. The limit is
    inclusive, so a function sitting exactly on it costs nothing.

    **Why a penalty and not a rating.** `rule_nesting` already answers "is this
    function too deeply nested" and `classify_severity` bands how badly, but
    neither produces a number the score can subtract. This does, and it is
    charged per level so that a function six levels deep costs more than one
    four levels deep - a distinction the severity bands cannot express, because
    at most limits both land in the same band.

    **Two inputs reach the cap value by different routes.** Five levels over is
    5 x 5 = 25, which equals the cap but is not produced by it; six levels over
    is 30, which the cap reduces to 25. The comparison is therefore written
    `charged > NESTING_PENALTY_CAP` and not `>=`, so that the uncapped
    arithmetic is what returns 25 for five levels over. Either operator gives
    the same answer for every input, which is exactly why the choice needs
    stating: a reader cannot tell from the results which branch fired, and only
    the white-box tests can. Writing `>=` would make the cap branch absorb a
    case that is not an overshoot, and the branch counts in the coverage report
    would quietly shift.

    **Why cap at all.** Without one, a pathological function could charge more
    than the entire score. `score_from_issues` floors at 0, so everything past
    some depth would be reported identically in the end anyway - but only after
    the arithmetic had passed through a number no reviewer can interpret.
    Capping at 25 makes the ceiling explicit and keeps the penalty comparable
    with the issue weights, where a CRITICAL issue costs 15.

    **The cap loses information, deliberately.** A function nested 9 levels
    deep and one nested 30 levels deep are charged the same. Once code is that
    nested the exact figure stops being actionable, and the nesting issue
    rather than the penalty is what a reviewer should be reading.
    """
    if depth < 0:                          # a nesting depth is never negative
        raise ValueError("depth must not be negative, got %r" % (depth,))
    if limit < 1:                          # as every limit in the project
        raise ValueError("limit must be at least 1, got %r" % (limit,))
    if depth <= limit:                     # within budget: nothing charged
        return 0
    charged = (depth - limit) * NESTING_PENALTY_PER_LEVEL
    if charged > NESTING_PENALTY_CAP:      # strictly greater - see above
        return NESTING_PENALTY_CAP
    return charged


def duplicate_block_score(duplicate_lines, total_lines):
    """Duplication as a whole-number percentage - US17.

    Takes the two counts the scanner produced, not two blocks of text.
    `core/scanner.py` is the only module in this project that reads characters,
    and `FunctionRecord.duplicate_lines` has existed since Sprint 0 as the
    integer it hands over. Comparing lines to find duplicates is the scanner's
    work; converting a count into a percentage is this function's.

    **An empty function returns 0, not an error.** A denominator of zero makes
    the obvious implementation raise `ZeroDivisionError` - a crash rather than a
    measurement - and a function with no lines contains no duplication, so 0 is
    the honest answer and the caller is not made to special-case it. This is
    the same decision `comment_ratio_percent` took at US04 for the same reason.

    **The result is floored.** 1 duplicate line in 3 is 33.33%, reported as 33.
    The fifth function in the project to floor a derived measure, on the
    argument the others use: a derived measure must never overstate what it
    measured, because over-reporting invents a finding while under-reporting
    merely misses one. Flooring also keeps 100 meaningful - it means every line
    is duplicated and nothing else.

    **More duplicates than lines is rejected, not clamped.** It cannot happen: a
    duplicate line is one of the function's own. A caller producing it has a
    counting bug, and clamping to 100 would hide that bug inside a
    plausible-looking figure.
    """
    if duplicate_lines < 0:
        raise ValueError("duplicate_lines must not be negative, got %r"
                         % (duplicate_lines,))
    if total_lines < 0:
        raise ValueError("total_lines must not be negative, got %r"
                         % (total_lines,))
    if duplicate_lines > total_lines:      # impossible; a caller counting wrongly
        raise ValueError("duplicate_lines %r exceeds total_lines %r"
                         % (duplicate_lines, total_lines))
    if total_lines == 0:                   # an empty function duplicates nothing
        return 0
    return duplicate_lines * 100 // total_lines   # floored, never rounded up


def function_length_rating(loc, limit):
    """Describe a function's length in words - US15.

    The fourth rating in this module, and the first with four bands. It uses
    `parameter_count_rating`'s two boundaries unchanged - `limit` and
    `2 * limit` - and adds **SHORT** below them.

    **SHORT is `loc == 0` and nothing else.** A function with no body lines is
    a `def` the scanner found with nothing under it: a stub, or a signature
    whose body was never written. A one-line function is not a problem - a
    getter, a delegation or a bare `return` are all legitimately one line - so
    a band that caught them would fire on good code.

    That makes SHORT a **singleton partition**, one input out of an infinite
    domain, and the third in the project after `comment_ratio_percent`'s
    empty-file guard and `duplicate_block_score`'s. Those two are
    division-by-zero guards, forced by the arithmetic; this one exists because
    the specification says so, which makes it the first singleton here that is
    a description rather than a defence.

    **It is also the case `rule_length` deliberately cannot report.** US21
    returns `None` for a zero-line function, because a rule firing on both too
    much code and no code produces the message "function is 0 lines, exceeds
    limit 50", which is nonsense. US21's docstring names this story as where
    that case belongs. The rule reports one thing; the rating describes the
    whole spectrum, including the end the rule has to stay silent about.

    **No limit makes a band unreachable.** OK holds exactly `limit` values and
    LONG exactly `limit`, so both are non-empty for every valid limit, and
    SHORT and VERY_LONG are non-empty always. That is unlike
    `classify_severity`, where a small limit empties MINOR and MAJOR - the
    difference is that these boundaries are `limit` and `2 * limit`, both exact
    multiples, where the severity bands use `limit + limit // 2` and truncate.
    """
    if loc < 0:                            # a line count is never negative
        raise ValueError("loc must not be negative, got %r" % (loc,))
    if limit < 1:                          # as every limit in the project
        raise ValueError("limit must be at least 1, got %r" % (limit,))
    if loc == 0:                           # a def with nothing under it
        return LENGTH_SHORT
    if loc <= limit:                       # within budget
        return LENGTH_OK
    if loc <= 2 * limit:                   # over, but not by much
        return LENGTH_LONG
    return LENGTH_VERY_LONG                # implicit else: beyond twice


#: the three per-function verdicts, worst last
COMPLEXITY_OK = "OK"
COMPLEXITY_COMPLEX = "COMPLEX"
COMPLEXITY_SEVERE = "SEVERE"


def complexity_rating(cc, max_depth, param_count, complexity_limit,
                      nesting_limit, param_limit):
    """One verdict per function from three measurements - US18.

    Combines cyclomatic complexity, nesting depth and parameter count into a
    single word, so a report can say something short about every function
    instead of making a reader assemble three numbers themselves.

    **The rating counts how many ways, not how far.** Nothing over its limit is
    OK, one measurement over is COMPLEX, two or three over is SEVERE. Magnitude
    is ignored on purpose: a complexity of 11 against a limit of 10 and a
    complexity of 90 against the same limit both rate COMPLEX when nothing else
    is over.

    That is not an oversight. How far past a limit something is already has
    three expressions in this project - `classify_severity`'s bands,
    `nesting_penalty`'s per-level charge, and the issue list itself. None of
    them says how many *different* things are wrong with one function, and that
    is the one question a single-word verdict can answer and the others cannot.

    So the rating and the issue list are complementary rather than redundant.
    The issues tell a reader what to fix; the rating tells them whether this
    function has one problem or several. The consequence is that a barely
    SEVERE function outranks a badly COMPLEX one, and that is the intended
    reading - two unrelated faults in one function are harder to work on than
    one fault of any size.

    **Each comparison is the inclusive `<=` used everywhere else in the
    project**, so sitting exactly on a limit is acceptable and `(10, 3, 4)`
    against the default limits is OK rather than SEVERE.

    **Six parameters, and the joke that creates.** The function takes three
    measurements and their three limits rather than a `Thresholds` object,
    because `core/complexity.py` depends on nothing in `model/` and importing
    it to read one field would invert the dependency. Every other function in
    this module takes its limit the same way.

    The consequence is that this is the first function in the project that its
    own `rule_params` would report - six parameters against a default
    `param_limit` of 4, a MINOR `PAR001`. The black-box suite pins it, because
    it is the sharpest thing the project can say about its thresholds being
    real rather than decorative.
    """
    measurements = (("cc", cc), ("max_depth", max_depth),
                    ("param_count", param_count))
    for name, value in measurements:
        if value < 0:                      # none of the three is ever negative
            raise ValueError("%s must not be negative, got %r" % (name, value))

    limits = (("complexity_limit", complexity_limit),
              ("nesting_limit", nesting_limit),
              ("param_limit", param_limit))
    for name, value in limits:
        if value < 1:                      # as every limit in the project
            raise ValueError("%s must be at least 1, got %r" % (name, value))

    over = 0
    if cc > complexity_limit:              # each comparison is inclusive
        over = over + 1
    if max_depth > nesting_limit:
        over = over + 1
    if param_count > param_limit:
        over = over + 1

    if over == 0:                          # nothing over: nothing to say
        return COMPLEXITY_OK
    if over == 1:                          # one fault, of any size
        return COMPLEXITY_COMPLEX
    return COMPLEXITY_SEVERE               # implicit else: two or three faults


#: the closed range a maintainability index is reported in
MIN_MAINTAINABILITY = 0
MAX_MAINTAINABILITY = 100

#: the largest a comment ratio can be. Named separately from
#: MAX_MAINTAINABILITY although both are 100: one bounds a percentage the
#: caller supplies, the other bounds the index this function returns, and
#: letting one stand for the other would hide a change to either.
MAX_RATIO_PERCENT = 100

#: what each measurement is worth, per unit
COMPLEXITY_COST = 2            # points lost per decision point
LINES_PER_COST = 5             # lines per point lost
RATIO_PER_CREDIT = 2           # percentage points per point earned


def maintainability_index(cc, loc, comment_ratio_percent):
    """A 0 to 100 index weighing complexity, length and documentation - US16.

        index = 100 - 2 * cc - loc // 5 + comment_ratio_percent // 2,
                clamped to 0 .. 100

    **The first function in this module that weighs rather than counts.** Every
    other one answers a single question about a single measurement - how many
    decisions, how deep, how many parameters, how long. This trades three
    against each other, and the trade is in the coefficients where a reader can
    see it rather than in a table.

    | Term | Rate | What it says |
    |---|---|---|
    | `2 * cc` | 2 points per decision | complexity is the most expensive thing a function can have |
    | `loc // 5` | 1 point per 5 lines | length matters, at a fifth of the rate |
    | `ratio // 2` | 1 point per 2% | documentation earns back, at half rate |

    **Documentation can offset complexity but never outrun it.** Fifty decision
    points cost 100 and the most comments can return is 50, so a function past
    75 decisions scores zero however well it is written. That is the single
    opinion this function holds, and it is why it is a story rather than a line
    of arithmetic in a report.

    **Both clamps are reachable and they are not symmetric.** The high clamp is
    easy - a small documented function scores 107 before clamping - because the
    credit is unbounded above at 50 while the penalties start from 100. The low
    clamp needs a genuinely bad function: 30 decisions and 200 lines lands
    exactly on zero, and only something worse is clamped.

    **Both divisions floor, and they floor in opposite directions for the
    reader.** Flooring `loc // 5` is generous - four lines cost nothing -
    while flooring `ratio // 2` is harsh, because 1% of comments earns nothing.
    Every other derived measure in this project floors on the argument that a
    measure must never overstate what it measured; here the two uses pull
    against each other rather than agreeing, and both are pinned in the tests
    so neither can be changed by accident.

    **The ratio is validated against 100 and the other two are not.** A
    percentage above 100 is impossible by construction - `comment_ratio_percent`
    cannot produce one - so a value above it means a caller computed something
    else and handed it over. Complexity and length have no upper bound worth
    asserting: a function with 500 decision points is absurd code and an
    accurate measurement of it, which is the argument `depth_from_indent` made
    at US03 for refusing to clamp its input.
    """
    measurements = (("cc", cc), ("loc", loc),
                    ("comment_ratio_percent", comment_ratio_percent))
    for name, value in measurements:
        if value < 0:                      # none of the three is ever negative
            raise ValueError("%s must not be negative, got %r" % (name, value))
    if comment_ratio_percent > MAX_RATIO_PERCENT:
        raise ValueError("comment_ratio_percent must be at most 100, got %r"
                         % (comment_ratio_percent,))

    index = (MAX_MAINTAINABILITY
             - COMPLEXITY_COST * cc
             - loc // LINES_PER_COST
             + comment_ratio_percent // RATIO_PER_CREDIT)

    if index > MAX_MAINTAINABILITY:        # documentation cannot earn a bonus
        return MAX_MAINTAINABILITY
    if index < MIN_MAINTAINABILITY:        # nothing is worse than unmaintainable
        return MIN_MAINTAINABILITY
    return index
