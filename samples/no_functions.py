# Module-level statements only, with no function headers at all.
# The scanner returns an empty record list and the file counts still add up.

LIMIT = 100
NAMES = ("alpha", "beta", "gamma")
TOTAL = LIMIT * len(NAMES)
