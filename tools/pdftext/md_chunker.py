"""Read-only Chunker port for the Markdown noise audit.

Copied from tools/retrieval-mirror/build_index.py at 6ef3860. The analytics
wrapper uses the same UTF-16 trimming and surrogate repair as add_document.
"""

from dataclasses import dataclass
import re


# Kotlin String indexing counts UTF-16 units. Use one Python element per unit
# for boundary calculations and combine surrogate pairs again for SQLite.
_ASTRAL = re.compile(r"[\U00010000-\U0010ffff]")
_SURROGATE = re.compile(r"[\ud800-\udfff]")
_TRIM_SPACES = (
    " \t\n\v\f\r\x1c\x1d\x1e\x1f\xa0\u1680\u2028\u2029\u202f\u205f\u3000"
    + "".join(chr(value) for value in range(0x2000, 0x200B))
)


def utf16_length(text):
    return len(text.encode("utf-16-le", errors="surrogatepass")) // 2


def _utf16_units(text):
    def surrogate_pair(match):
        value = ord(match[0]) - 0x10000
        return chr(0xD800 + (value >> 10)) + chr(0xDC00 + (value & 0x3FF))

    return _ASTRAL.sub(surrogate_pair, text)


def _unicode_text(units, errors="surrogatepass"):
    if _SURROGATE.search(units):
        return units.encode("utf-16-le", errors="surrogatepass").decode("utf-16-le", errors=errors)
    return units


def slice_utf16(text, start, end):
    return _unicode_text(_utf16_units(text)[start:end])


def trim(text):
    return text.strip(_TRIM_SPACES)


@dataclass(frozen=True)
class Chunk:
    start: int
    end: int
    heading: str | None


# data/Retrieval.kt:74–120. Android regex uses Unicode whitespace. Python's
# multiline mode sees only LF, so spell out the other regex line terminators.
_SPACE = r"\t-\r \u0085\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000"
_LINE_BREAK = r"\r\n\u0085\u2028\u2029"
_HEADING = re.compile(rf"(#{{1,6}})[{_SPACE}]+([^{_LINE_BREAK}]+)")
_HEADING_LINE = re.compile(
    rf"(?:\A|(?<=[\n\u0085\u2028\u2029])|(?<=\r)(?!\n))"
    rf"#{{1,6}}[ \t]+[^{_SPACE}][^{_LINE_BREAK}]*"
)
_PARAGRAPH_SEP = re.compile(rf"\r?\n[{_SPACE}]*\r?\n")
_SENTENCE_END = re.compile(rf"""[.!?]["')\]]?[{_SPACE}]""")


def _isolate_headings(text, start, end):
    paragraph = text[start:end]
    position = 0
    for match in _HEADING_LINE.finditer(paragraph):
        if match.start() > position:
            yield start + position, start + match.start()
        yield start + match.start(), start + match.end()
        position = match.end()
    if position < len(paragraph):
        yield start + position, end


def _paragraphs(text):
    spans = []
    position = 0
    for match in _PARAGRAPH_SEP.finditer(text):
        if match.start() > position:
            spans.append((position, match.start()))
        position = match.end()
    if position < len(text):
        spans.append((position, len(text)))
    for start, end in spans:
        for sub_start, sub_end in _isolate_headings(text, start, end):
            if trim(text[sub_start:sub_end]):
                yield sub_start, sub_end


def _split_long(text, start, end, max_size):
    minimum = max_size // 3
    while end - start > max_size:
        window = text[start:start + max_size]
        cut = -1
        for match in _SENTENCE_END.finditer(window):
            cut = match.end()
        if cut < minimum:
            last_space = window.rfind(" ")
            cut = max_size if last_space < minimum else last_space + 1
        yield start, start + cut
        start += cut
    if start < end:
        yield start, end


# data/Retrieval.kt:18–72
def _chunk_units(text, target, max_size):
    out = []
    heading = None
    path = []
    current_start = -1
    current_end = -1
    current_heading = None

    def flush():
        nonlocal current_start
        if current_start >= 0 and trim(text[current_start:current_end]):
            out.append(Chunk(current_start, current_end, current_heading))
        current_start = -1

    def add(start, end):
        nonlocal current_start, current_end, current_heading
        if current_start >= 0 and end - current_start > target:
            flush()
        if current_start < 0:
            current_start = start
            current_heading = heading
        current_end = end

    for start, end in _paragraphs(text):
        match = _HEADING.fullmatch(trim(text[start:end]))
        if match:
            flush()
            level = len(match[1])
            title = _unicode_text(trim(match[2]))
            if level == 1:
                path.clear()
                heading = title
            else:
                path = [(depth, name) for depth, name in path if depth < level]
                path.append((level, title))
                heading = " › ".join(name for _, name in path)
        elif end - start <= max_size:
            add(start, end)
        else:
            for piece_start, piece_end in _split_long(text, start, end, max_size):
                add(piece_start, piece_end)
    flush()
    return out


def chunk(text, target=700, max_size=1000):
    """Return original UTF-16 spans with the nearest heading path."""
    if max_size <= 0:
        raise ValueError("max_size must be positive")
    return _chunk_units(_utf16_units(text), target, max_size)


def chunk_bodies(text):
    """Yield spans with the same trimmed bodies the mirror sends to SQLite."""
    units = _utf16_units(text)
    for span in _chunk_units(units, 700, 1000):
        body = trim(units[span.start:span.end])
        yield span, _unicode_text(body, errors="replace")
