# A small module that passes every default rule.
# It is here so the demo has something that scores 100.
#
# Comments are written with a hash rather than as docstrings, deliberately:
# the scanner counts a docstring line as code, which is defect 15 in the
# README. A sample file meant to show a clean review must not depend on the
# defect it would otherwise trip.


def add(first, second):
    # Return the sum of two numbers.
    return first + second


def is_positive(value):
    # True when the value is greater than zero.
    if value > 0:
        return True
    return False


def label(value):
    # One word for the sign of a number.
    if value > 0:
        return "positive"
    if value < 0:
        return "negative"
    return "zero"
