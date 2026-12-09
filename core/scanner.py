"""Line-based source scanning - member M1 (gsk17, Gunjan).

The Python ast module is deliberately not used: it is not taught in CO7095.
Scanning is line-based, which keeps every downstream function working on
integers rather than text.
"""


def classify_line(line):
    """Classify one source line as blank, comment or code - US01.

    Whitespace only is blank, a leading hash is a comment, and anything else
    is code. A hash later in the line is a trailing comment on a line that
    still does work, so that line counts as code.
    """
    stripped = line.strip()
    if stripped == "":
        return "blank"
    if stripped.startswith("#"):
        return "comment"
    return "code"


def count_leading_spaces(line, tab_width):
    """Width of a line's indentation, in columns - US02.

    Walks the line from the left and stops at the first character that is
    neither a space nor a tab. A space is one column; a tab is tab_width
    columns, because indentation is measured in the columns a reader sees
    rather than in characters.

    Only leading whitespace counts. Trailing whitespace is not indentation,
    and whitespace after the first real character is not either.
    """
    if tab_width < 1:                      # a tab cannot be narrower than one column
        raise ValueError("tab_width must be at least 1, got %r" % (tab_width,))
    width = 0
    for character in line:
        if character == " ":               # one column
            width = width + 1
        elif character == "	":            # as many columns as the tab stop
            width = width + tab_width
        else:                              # first non-whitespace: indentation ends
            break
    return width


def is_function_header(line):
    """Is this line a function definition header? - US07.

    True only when the stripped line begins with `def ` or `async def ` and
    contains an opening parenthesis. Both conditions are needed, and each
    rejects a different kind of near-miss.

    The trailing space in `"def "` is the whole point of the first test.
    Without it, `default = 1`, `defer(x)` and `define(a, b)` all begin with the
    three characters `def` and would be read as function headers. The space is
    what separates a keyword from a prefix.

    The parenthesis test rejects `def no_parens:`, which is not valid Python
    but can appear mid-edit in a file being reviewed.

    The comment test comes first, so that a commented-out definition is
    rejected before either of the others is considered.

    Known limitation: the scan is line-based and does not track string state,
    so a line inside a triple-quoted block that happens to look like a
    definition is read as one. Documented in the README rather than worked
    around.
    """
    stripped = line.strip()
    if stripped.startswith("#"):           # a commented-out def is not a def
        return False
    if "(" not in stripped:                # a header always has a parameter list
        return False
    if stripped.startswith("def "):        # the space matters - see the docstring
        return True
    if stripped.startswith("async def "):  # a coroutine definition
        return True
    return False                           # implicit else: not a definition


#: brackets that open a nesting level inside a parameter list
_OPENING = "([{"

#: brackets that close one
_CLOSING = ")]}"

#: names a caller never supplies, so they are not counted
_RECEIVERS = ("self", "cls")

#: markers that separate parameters without being one
_MARKERS = ("*", "/")


def count_parameters(line):
    """Count the parameters in a function definition header - US08.

    Takes the header line itself, because this module is the only one in the
    project that reads characters. Returns the number of parameters a caller
    would have to think about, which is the number `rule_params` compares
    against `param_limit`.

    **A comma is not a separator.** A header may hold as many commas as it
    likes inside brackets, and those commas divide nothing:

        def f(a, b=(1, 2), c: Dict[str, int] = None, *args, **kwargs):

    Five parameters, eight commas. Only a comma at the header's own bracket
    depth separates one parameter from the next, so the walk below tracks depth
    across `()`, `[]` and `{}` and splits only at depth 1. The `ast` module is
    not available by the brief, which is why this is a scan rather than a parse.

    **`self` and `cls` are not counted.** `FunctionRecord.param_count` has said
    "excluding self/cls" since Sprint 0, so the data model decided this before
    the story existed. The reason is that `rule_params` flags signatures a
    caller has to satisfy, and a method's receiver is not one of them. The match
    is exact: `selfish` is a parameter.

    **`*args` and `**kwargs` count as one each**, because each is one parameter
    from the definition's point of view even though each stands for any number
    of arguments. A bare `*` or `/` counts as nothing, because nothing is passed
    for it.

    **A non-header raises rather than returning 0.** `scan_file` will only call
    this on lines `is_function_header` accepted, so a non-header arriving here
    is a caller bug and a silent 0 would hide it.

    Known limitation, recorded rather than worked around: a `lambda` taking
    more than one parameter as a default value puts a comma at the separators'
    own depth.

        def f(a, key=lambda x, y: x):      counted as 3, the answer is 2

    Distinguishing the two means tracking `lambda` scope, which is parsing
    rather than scanning. Nothing in this project uses such a default, and the
    black-box suite pins the behaviour so a reader is not surprised by it.
    """
    stripped = line.strip()
    if not is_function_header(stripped):   # scan_file guarantees this; assert it
        raise ValueError("not a function definition header: %r" % (line,))

    depth = 0
    closed = False
    current = ""
    parameters = []
    for character in stripped[stripped.index("("):]:
        if character in _OPENING:
            depth = depth + 1
            if depth == 1:                 # the header's own opening bracket
                continue
        elif character in _CLOSING:
            depth = depth - 1
            if depth == 0:                 # the parameter list ends here
                closed = True
                break
        if depth == 1 and character == ",":
            parameters.append(current)     # a separator, not a nested comma
            current = ""
        else:
            current = current + character
    if not closed:                         # a signature continued on another line
        raise ValueError("unbalanced parameter list in %r" % (line,))
    parameters.append(current)             # the last one has no trailing comma

    count = 0
    for parameter in parameters:
        text = parameter.strip()
        if text == "" or text in _MARKERS:  # empty parens, trailing comma, * or /
            continue
        name = text.lstrip("*").split(":")[0].split("=")[0].strip()
        if name in _RECEIVERS:             # exact match: `selfish` still counts
            continue
        count = count + 1
    return count


#: the tab width scan_file measures indentation with
DEFAULT_TAB_WIDTH = 4

#: keywords that add an outgoing edge to the control flow graph. Each is
#: matched as the first word of a stripped line, so `notify(x)` is not a
#: `not`, and a trailing `if` in a comprehension is counted by _comprehensions.
_DECISION_KEYWORDS = ("if", "elif", "for", "while", "except")

#: boolean operators, matched with surrounding spaces so `android` is not an
#: `and` and `order` is not an `or`
_BOOL_OPERATORS = (" and ", " or ")

#: an opening bracket followed eventually by a `for` is a comprehension
_COMPREHENSION_OPENERS = ("[", "{", "(")


def _function_name(header):
    """The name between `def ` and the opening bracket."""
    after_def = header.strip().split("def ", 1)[1]
    return after_def.split("(")[0].strip()


def _first_word(line):
    stripped = line.strip()
    for separator in (" ", ":", "("):
        if separator in stripped:
            stripped = stripped.split(separator, 1)[0]
    return stripped


def _comprehensions(line):
    """Comprehensions on one line, counted as bracket-openers followed by for.

    Deliberately crude: it counts a `for` inside brackets, which is what a
    comprehension is. A `for` statement starts the line and is counted by
    `_DECISION_KEYWORDS` instead, so the two cannot both fire on one line.
    """
    if _first_word(line) == "for":
        return 0
    found = 0
    for opener in _COMPREHENSION_OPENERS:
        position = line.find(opener)
        if position != -1 and " for " in line[position:]:
            found = found + 1
    return found


def _body_end(lines, start, indent):
    """The index after a function's last body line.

    A body runs to the first line at or below the `def`'s own indentation.
    Blank lines are skipped rather than ending a body, because a blank line is
    not "at" any indentation - so a function separated from the next by blank
    lines keeps its body and the blanks belong to neither.
    """
    for index in range(start + 1, len(lines)):
        if classify_line(lines[index]) == "blank":
            continue
        if count_leading_spaces(lines[index], DEFAULT_TAB_WIDTH) <= indent:
            return index
    return len(lines)


def _measure(header, start_line, body, indent):
    """One FunctionRecord from a header and its body lines."""
    from core.complexity import decision_points
    from core.line_metrics import DEFAULT_SPACES_PER_LEVEL, depth_from_indent
    from model.function_record import FunctionRecord

    loc = comment_lines = blank_lines = bool_operators = 0
    max_depth = 0
    counts = {keyword: 0 for keyword in _DECISION_KEYWORDS}
    comprehensions = 0
    code_lines = []
    for line in body:
        kind = classify_line(line)
        if kind == "blank":
            blank_lines = blank_lines + 1
            continue
        if kind == "comment":
            comment_lines = comment_lines + 1
            continue
        loc = loc + 1
        code_lines.append(line.strip())
        relative = count_leading_spaces(line, DEFAULT_TAB_WIDTH) - indent
        if relative > 0:
            max_depth = max(max_depth,
                            depth_from_indent(relative, DEFAULT_SPACES_PER_LEVEL))
        word = _first_word(line)
        if word in counts:
            counts[word] = counts[word] + 1
        comprehensions = comprehensions + _comprehensions(line)
        for operator in _BOOL_OPERATORS:
            bool_operators = bool_operators + line.count(operator)

    duplicates = sum(1 for text in code_lines if code_lines.count(text) > 1)
    longest = max([len(header)] + [len(line) for line in body])

    return FunctionRecord(
        _function_name(header),
        start_line,
        loc,
        count_parameters(header),
        max_depth,
        decision_points(counts["if"], counts["elif"], counts["for"],
                        counts["while"], counts["except"], comprehensions),
        bool_operators,
        comment_lines,
        blank_lines,
        longest,
        duplicates,
    )


def scan_file(path):
    """Reduce a source file to a record per function - US09.

    **The keystone of the project.** Everything built in Sprints 1 and 2
    consumes integers; nothing until now produced them from a file. This reads
    the file once and returns

        (records, code_lines, comment_lines, blank_lines)

    a four-tuple rather than a `ReviewReport`, because a report also needs
    issues, a score and a grade. Inventing empty values for those would produce
    something that looks complete and is not - the argument US34 made for
    returning `(tag, values)` rather than a partly-built object. **US37
    `review_file` assembles the report; this supplies the numbers.**

    **It fills the eleven `FunctionRecord` fields a line-based scan can
    measure** and leaves `cc` and `rating` at their defaults. The data model
    has said since Sprint 0 that those are "filled in by the complexity stage",
    and US37 is that stage, so a record out of here is deliberately incomplete
    and every gap is a field another story owns.

    **Where a function ends.** Its body runs to the first line at or below the
    `def`'s own indentation. That is the only rule a line-based scanner can
    apply, and it has two consequences. A nested definition is measured as its
    own function *and* its lines are counted in the enclosing one - reporting
    the inner function separately is right, and double-counting its lines is
    not something this approach can avoid. And trailing blank lines belong to
    neither function, because a blank line is not "at" any indentation.

    **Two limitations are inherited, and this is where they stop being
    theoretical.** `is_function_header` does not track string state, so a line
    inside a triple-quoted block that looks like a definition is read as one.
    `count_parameters` raises on an unbalanced parameter list, so a signature
    split across lines stops the scan rather than being counted. Both were
    documented when nothing read files; from here they are reachable by any
    file a user hands us.
    """
    with open(path, "r", encoding="utf-8") as handle:
        lines = handle.read().splitlines()

    code = comments = blanks = 0
    for line in lines:
        kind = classify_line(line)
        if kind == "code":
            code = code + 1
        elif kind == "comment":
            comments = comments + 1
        else:
            blanks = blanks + 1

    records = []
    for start, line in enumerate(lines):
        if not is_function_header(line):
            continue
        indent = count_leading_spaces(line, DEFAULT_TAB_WIDTH)
        body = lines[start + 1:_body_end(lines, start, indent)]
        while body and classify_line(body[-1]) == "blank":
            body.pop()                     # trailing blanks belong to no one
        records.append(_measure(line, start + 1, body, indent))

    return records, code, comments, blanks
