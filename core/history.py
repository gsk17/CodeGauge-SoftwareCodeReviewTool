"""Review history and trends - member M4 (hcg22, Harshita).

Functions over a sequence of past review scores: comparing two, describing a
trend across several, and summarising a history. Everything here takes scores
rather than reports, so the module never touches a file - reading and writing
`reviews.dat` belongs to `core/storage.py`.
"""

#: the change between two reviews, worst to best
MUCH_REGRESSED = "MUCH_REGRESSED"
REGRESSED = "REGRESSED"
UNCHANGED = "UNCHANGED"
IMPROVED = "IMPROVED"
MUCH_IMPROVED = "MUCH_IMPROVED"

#: a change of this many points or more is a large one, in either direction
LARGE_CHANGE = 10


def compare_scores(before, after):
    """Classify the change between two review scores - US31.

    Five bands, symmetric about zero: no change, a small move of 1 to 9 points
    either way, and a large move of 10 or more either way.

    **The sign is carried, not discarded.** The obvious implementation takes
    `abs(after - before)`, bands the magnitude and then decides the direction
    afterwards - which works until the two steps disagree. Here the difference
    keeps its sign the whole way through and each band is tested against it
    directly, so a gain and a loss of the same size take different branches
    rather than the same branch with a label attached.

    The branches are written out rather than looked up in a table, so that the
    symmetry is visible as structure: the two gain tests mirror the two loss
    tests, and an error in one would not be hidden by the other.
    """
    if before < 0 or before > 100:
        raise ValueError("before must be between 0 and 100, got %r" % (before,))
    if after < 0 or after > 100:
        raise ValueError("after must be between 0 and 100, got %r" % (after,))

    difference = after - before            # positive is an improvement
    if difference == 0:
        return UNCHANGED
    if difference >= LARGE_CHANGE:         # a large gain
        return MUCH_IMPROVED
    if difference > 0:                     # a small gain, 1 to 9
        return IMPROVED
    if difference <= -LARGE_CHANGE:        # a large loss
        return MUCH_REGRESSED
    return REGRESSED                       # implicit else: a small loss, 1 to 9


#: what a history of scores can be said to be doing
NO_DATA = "NO_DATA"
SINGLE = "SINGLE"
RISING = "RISING"
FALLING = "FALLING"
FLAT = "FLAT"
VOLATILE = "VOLATILE"


def trend_direction(scores):
    """Describe a whole history of scores in one word - US32.

    `compare_scores` judges two reviews; this judges a sequence of them. Six
    answers:

        NO_DATA   no reviews
        SINGLE    one review, which is not yet a trend
        RISING    the last score is higher than the first
        FALLING   the last score is lower than the first
        FLAT      they are equal, and nothing in between moved far
        VOLATILE  they are equal, and something in between did

    **It reads the ends, not the slope.** RISING does not mean every step was
    an improvement; it means the file is better than it was. That is the
    question a person asks when they open a history, and it is why a sequence
    that dips before it climbs is still RISING.

    **VOLATILE exists because the ends can lie.** A file that scored 62, then
    90, then 62 has not been flat - it has been rewritten twice. Reporting it
    as FLAT would hide the only interesting thing in the history, so a swing of
    more than `LARGE_CHANGE` from the level the ends sit at overrides the
    reading of the ends.

    **The override applies only when the ends are equal.** A history that rose
    overall is RISING however jagged it was, because there the ends are not
    hiding anything: the file genuinely improved. Volatility is worth reporting
    only when it is the thing a summary would otherwise conceal, and the test
    suite pins a jagged RISING sequence to say so.

    **The threshold is `LARGE_CHANGE`, which US31 already owns.** Reusing it
    rather than inventing a second number means the two functions in this
    module agree about what "a lot" means, and a project that changes its mind
    changes one constant. The swing must *exceed* it, as US31's bands do.

    **SINGLE is not FLAT.** One review is not a trend, and calling it flat
    would claim evidence that does not exist - the same distinction US33 and
    US38 both drew when they refused to render an empty thing as nothing. A
    reader cannot tell "no change" from "no data" unless the function says
    which.

    The list is read and never modified, and nothing here touches a file:
    `core/history.py` reasons about scores, and `core/storage.py` is the only
    module that knows where they are kept.
    """
    for score in scores:
        if score < 0 or score > 100:
            raise ValueError("score must be between 0 and 100, got %r"
                             % (score,))

    if not scores:                         # no reviews at all
        return NO_DATA
    if len(scores) == 1:                   # one review is not yet a trend
        return SINGLE

    first = scores[0]
    last = scores[-1]
    if last > first:                       # better than it was
        return RISING
    if last < first:                       # worse than it was
        return FALLING

    for score in scores[1:-1]:             # level ends: did anything move?
        if abs(score - first) > LARGE_CHANGE:
            return VOLATILE
    return FLAT                            # implicit else: level and steady
