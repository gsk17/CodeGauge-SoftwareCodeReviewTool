"""Black-box tests for count_parameters - US08, Gunjan (gsk17).

Technique: random testing against invariants.
Function under test: core.scanner.count_parameters(line).

No expected count is written out by hand for a generated header - that would
reimplement the counting in the test. Instead each test **builds a header from
a known list of parameters** and asserts that the function recovers the length
of that list. The seed is fixed so a failure replays exactly.

That construction is what makes random testing worth doing here. The oracle is
not a second implementation; it is the generator's own knowledge of how many
parameters it put in. Every test below is of the form "build from n, expect n",
and the interesting part is which *shapes* of parameter the generator is
allowed to use.

The strongest invariant is the **round trip through construction**:

    count_parameters(build(params)) == len(countable(params))

It is sharp because it fails in both directions: an implementation splitting on
every comma over-counts as soon as a bracketed default appears, and one that
stopped at the first bracket would under-count.

The second invariant is **independence from surroundings** - indentation, a
trailing comment, a return annotation and `async` must not change the count.
Each of those is a place where a line-based scanner could pick up stray text.
"""

import random

import pytest

from core.scanner import count_parameters

SEED = 20261202
TRIALS = 300

#: parameter forms that contribute exactly one to the count
COUNTABLE = (
    "a", "b", "value", "x1", "longer_parameter_name",
    "n=0", "flag=True", "name='x'",
    "pair=(1, 2)", "items=[1, 2, 3]", "table={'x': 1, 'y': 2}",
    "t: int", "s: str = 'y'", "d: Dict[str, int]",
    "nested: Dict[str, List[Tuple[int, int]]] = None",
    "*args", "**kwargs",
)

#: forms that contribute nothing - separators, not parameters
MARKERS = ("*", "/")


def _header(params, prefix="def f", suffix="):", indent=""):
    return "%s%s(%s%s" % (indent, prefix, ", ".join(params), suffix)


def _pick(rng, count):
    return [rng.choice(COUNTABLE) for _ in range(count)]


def test_the_count_is_the_number_of_parameters_built_in():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        wanted = rng.randint(0, 12)
        params = _pick(rng, wanted)
        assert count_parameters(_header(params)) == wanted


def test_the_count_is_never_negative():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        params = _pick(rng, rng.randint(0, 10))
        assert count_parameters(_header(params)) >= 0


def test_a_bracketed_default_never_adds_to_the_count():
    # the property that fails immediately for a split-on-comma implementation
    rng = random.Random(SEED)
    bracketed = [p for p in COUNTABLE if "," in p]
    for _ in range(TRIALS):
        plain = _pick(rng, rng.randint(0, 6))
        extra = rng.choice(bracketed)
        before = count_parameters(_header(plain))
        after = count_parameters(_header(plain + [extra]))
        assert after == before + 1


def test_markers_never_add_to_the_count():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        params = _pick(rng, rng.randint(1, 8))
        before = count_parameters(_header(params))
        marker = rng.choice(MARKERS)
        position = rng.randint(1, len(params))
        with_marker = params[:position] + [marker] + params[position:]
        assert count_parameters(_header(with_marker)) == before


def test_a_receiver_is_excluded_wherever_it_is_valid():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        params = _pick(rng, rng.randint(0, 8))
        plain = count_parameters(_header(params))
        for receiver in ("self", "cls"):
            assert count_parameters(_header([receiver] + params)) == plain


def test_indentation_does_not_change_the_count():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        params = _pick(rng, rng.randint(0, 8))
        expected = count_parameters(_header(params))
        for indent in ("", "    ", "        ", "\t", "  \t  "):
            assert count_parameters(_header(params, indent=indent)) == expected


def test_a_trailing_comment_does_not_change_the_count():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        params = _pick(rng, rng.randint(0, 8))
        expected = count_parameters(_header(params))
        for tail in ("):  # a note", "):  # def g(a, b, c):", "):   "):
            assert count_parameters(_header(params, suffix=tail)) == expected


def test_a_return_annotation_does_not_change_the_count():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        params = _pick(rng, rng.randint(0, 8))
        expected = count_parameters(_header(params))
        for tail in (") -> int:", ") -> Dict[str, int]:", ") -> Tuple[int, int]:"):
            assert count_parameters(_header(params, suffix=tail)) == expected


def test_async_does_not_change_the_count():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        params = _pick(rng, rng.randint(0, 8))
        assert count_parameters(_header(params, prefix="async def f")) == \
            count_parameters(_header(params))


def test_a_trailing_comma_does_not_change_the_count():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        count = rng.randint(1, 8)
        params = _pick(rng, count)
        assert count_parameters(_header(params, suffix=",):")) == count


def test_the_name_of_the_function_does_not_change_the_count():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        params = _pick(rng, rng.randint(0, 8))
        expected = count_parameters(_header(params))
        for name in ("def f", "def withdraw", "def _private", "def f2"):
            assert count_parameters(_header(params, prefix=name)) == expected


def test_adding_one_parameter_adds_exactly_one():
    # monotone in the obvious way, and by exactly one each time
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        params = []
        for expected in range(1, 10):
            params = params + [rng.choice(COUNTABLE)]
            assert count_parameters(_header(params)) == expected


def test_an_unbalanced_header_is_always_rejected():
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        params = _pick(rng, rng.randint(1, 8))
        truncated = _header(params, suffix=",")      # no closing bracket
        with pytest.raises(ValueError):
            count_parameters(truncated)


def test_a_line_that_is_not_a_header_is_always_rejected():
    rng = random.Random(SEED)
    not_headers = ("x = 1", "return a, b", "call(a, b)", "class C:",
                   "# def f(a, b):", "", "    ", "if a and b:")
    for _ in range(TRIALS):
        with pytest.raises(ValueError):
            count_parameters(rng.choice(not_headers))


def test_every_header_is_function_header_accepts_is_counted():
    # the two scanner functions must agree on what a header is, since
    # scan_file will use the first to decide whether to call the second
    from core.scanner import is_function_header
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        line = _header(_pick(rng, rng.randint(0, 8)))
        assert is_function_header(line) is True
        assert isinstance(count_parameters(line), int)
