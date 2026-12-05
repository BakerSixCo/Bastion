"""Protect recognized Markdown rows from internal hard cuts without changing text."""
from bisect import bisect_right
import re
from typing import NamedTuple


PIPE = re.compile(r"(?<!\\)(?:\\\\)*(\|)")
RULE = re.compile(r":?-{3,}:?")
FENCE = re.compile(r"^ {0,3}([\x60]{3,}|~{3,})(.*)$")
CONVERTER_BLOCK_START = ("#", "- ", "* ", "> ", "~~~", "\x60")


class Line(NamedTuple):
    start: int
    text: str
    pipes: tuple[int, ...]


def scan_lines(units):
    offset = 0
    fence = ""
    for raw in units.split("\n"):
        marker = FENCE.fullmatch(raw.removesuffix("\r"))
        if marker:
            run, rest = marker.groups()
            if not fence:
                fence = run
            elif run.startswith(fence) and not rest.strip():
                fence = ""
            yield None
        elif fence or raw.startswith(("    ", "\t")):
            yield None
        else:
            text = raw.strip(" \t\r")
            leading = len(raw) - len(raw.lstrip(" \t"))
            positions = tuple(match.start(1) for match in PIPE.finditer(text))
            yield Line(offset + leading, text, positions)
        offset += len(raw) + 1


def cells(line):
    start = 0
    values = []
    for position in line.pipes:
        values.append(line.text[start:position].strip())
        start = position + 1
    values.append(line.text[start:].strip())
    if line.pipes[0] == 0:
        values.pop(0)
    if line.pipes[-1] == len(line.text) - 1 and values:
        values.pop()
    return values


def loose_rows(lines):
    """Recognize Lane C's recurring converter rows without a header rule."""
    run = []
    for index, line in enumerate(lines):
        if line is not None and not line.text:
            continue
        is_candidate = (
            line is not None and len(line.pipes) >= 2
            and not line.text.startswith(CONVERTER_BLOCK_START)
            and all((position == 0 or line.text[position - 1].isspace())
                    and (position + 1 == len(line.text) or line.text[position + 1].isspace())
                    for position in line.pipes)
        )
        if run and (not is_candidate or index - run[-1] > 2
                    or len(lines[run[-1]].pipes) != len(line.pipes)):
            if len(run) >= 3:
                yield from run
            run = []
        if is_candidate:
            run.append(index)
    if len(run) >= 3:
        yield from run


def find_table_rows(units, max_size):
    """Return sorted row spans in the caller's UTF-16-unit string."""
    lines = list(scan_lines(units))
    found = set(loose_rows(lines))
    in_table = False
    for index, line in enumerate(lines):
        if line is None or not line.pipes:
            in_table = False
            continue
        if len(line.pipes) >= 2 and line.pipes[0] == 0 and line.pipes[-1] == len(line.text) - 1:
            found.add(index)
        if in_table:
            found.add(index)
            continue
        previous = lines[index - 1] if index else None
        if previous is not None and previous.pipes:
            rule = cells(line)
            if rule and len(rule) == len(cells(previous)) and all(RULE.fullmatch(part) for part in rule):
                found.update((index - 1, index))
                in_table = True
    return tuple((lines[i].start, lines[i].start + len(lines[i].text))
                 for i in sorted(found) if len(lines[i].text) <= max_size)


def keep_row_whole(rows, start, proposed_end, hard_end):
    """Move a cut to a row boundary while staying inside the hard chunk limit."""
    index = bisect_right(rows, proposed_end, key=lambda span: span[0]) - 1
    if index < 0:
        return proposed_end
    row_start, row_end = rows[index]
    if row_start < proposed_end < row_end:
        if row_start > start:
            return row_start
        if row_end <= hard_end:
            return row_end
    return proposed_end
