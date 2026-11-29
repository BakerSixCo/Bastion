"""Compact Markdown projection for the optional kit search experiment."""

import re


_FENCE = re.compile(r"^ {0,3}(\x60{3,}|~{3,})(.*)$")
_FIELD = re.compile(
    r"^ {0,3}(?:\*\*)?(source(?: page| url| (?:html|inventory) sha-256)?"
    r"|edition|credit and licen[cs]e)(?:\*\*)?[ \t]*:[ \t]*(?:\*\*)?[ \t]*(.*?)[ \t]*$",
    re.IGNORECASE,
)
_URI_TEXT = r'https?://[^\s<>|"\x60]+'
_URI = rf"(?:<{_URI_TEXT}>|{_URI_TEXT})"
_DETACHED_URI = re.compile(_URI, re.IGNORECASE)
_PAGE_URI = re.compile(
    rf"{_URI}(?:[ \t]+\(Last Updated: [A-Za-z]+ \d{{1,2}}, \d{{4}}\))?",
    re.IGNORECASE,
)
_GENERATED_MARK = re.compile(r"^(?:body|end|whats_new_start|whats_new_end)$", re.IGNORECASE)
_INVENTORY = re.compile(r"^Source SHA-256 and URL inventory(?:\s|:)", re.IGNORECASE)
_UPDATE_TEMPLATE = "Add new entries at the top. Format:"

_LABEL = r"(?:\\.|[^\[\]\\\r\n])*"
_TARGET = r"(?:<[^<>\r\n]*>|(?:\\.|[^\s()\\]|\((?:\\.|[^()\\\r\n])*\))*)"
_TITLE = r"""(?:[ \t]+(?:"(?:\\.|[^"\\\r\n])*"|'(?:\\.|[^'\\\r\n])*'|\([^()\r\n]*\)))?"""
_LINK = re.compile(rf"!?\[(?P<label>{_LABEL})\]\([ \t]*{_TARGET}{_TITLE}[ \t]*\)")
_INLINE = re.compile(
    rf"(?P<escape>\\.)|(?P<code>\x60+)|(?P<comment><!--)"
    rf"|(?P<url>{_URI_TEXT})|(?P<tag><[^<>\r\n]*>)|(?P<link>!?\[)",
    re.IGNORECASE,
)
_BACKTICKS = re.compile(r"\x60+")
_HEX_CHECKSUM = re.compile(r"[0-9a-fA-F]{64}")


def _field(line):
    match = _FIELD.fullmatch(line.rstrip("\r\n"))
    return (match[1].casefold(), match[2]) if match else ("", "")


def _metadata_length(lines, index):
    label, value = _field(lines[index])
    if label not in ("source", "source page", "source url"):
        return 0
    if label == "source page":
        return int(_PAGE_URI.fullmatch(value) is not None)
    if not _DETACHED_URI.fullmatch(value):
        return 0
    if label == "source" and index + 3 < len(lines):
        edition, date = _field(lines[index + 1])
        credit, attribution = _field(lines[index + 2])
        checksum, digest = _field(lines[index + 3])
        if (edition == "edition" and date and credit in ("credit and licence", "credit and license")
                and attribution and checksum in ("source html sha-256", "source inventory sha-256")
                and _HEX_CHECKSUM.fullmatch(digest)):
            return 4
    return 1


def _literal_end(line, start, marker):
    if marker == "<!--":
        end = line.find("-->", start)
        return end + 3 if end >= 0 else None
    return next((m.end() for m in _BACKTICKS.finditer(line, start) if len(m[0]) == len(marker)), None)


def _without_links(line, literal=""):
    pieces = []
    search_from = copied_to = 0
    if literal:
        close = _literal_end(line, search_from, literal)
        if close is None:
            return line, literal
        search_from, literal = close, ""
    while match := _INLINE.search(line, search_from):
        search_from = match.end()
        if match.lastgroup in ("code", "comment"):
            close = _literal_end(line, search_from, match[0])
            if close is None:
                literal = match[0]
                break
            search_from = close
        elif match.lastgroup == "link":
            link = _LINK.match(line, match.start())
            if link:
                pieces.extend((line[copied_to:link.start()], link["label"]))
                search_from = copied_to = link.end()
    if not pieces:
        return line, literal
    pieces.append(line[copied_to:])
    return "".join(pieces), literal


def _newlines_only(lines):
    return [line[len(line.rstrip("\r\n")):] for line in lines]


def markdown_search_text(text):
    """Keep visible Markdown prose and erase known converter-only search noise."""
    lines = text.splitlines(keepends=True)
    parts = []
    fence_char = ""
    fence_width = 0
    index = 0
    in_update_template = False
    literal = ""
    while index < len(lines):
        line = lines[index]
        body = line.rstrip("\r\n")
        fence = _FENCE.fullmatch(body)
        if fence_char:
            parts.append(line)
            if (fence and fence[1][0] == fence_char and len(fence[1]) >= fence_width
                    and not fence[2].strip()):
                fence_char = ""
            index += 1
            continue
        if literal and not fence:
            if body.strip() or literal == "<!--":
                projected, literal = _without_links(line, literal)
                parts.append(projected)
                index += 1
                continue
            literal = ""
        if fence:
            literal = ""
            fence_char, fence_width = fence[1][0], len(fence[1])
            parts.append(line)
            index += 1
            continue
        if line.startswith(("    ", "\t")) or body.lstrip(" ").startswith(">"):
            parts.append(line)
            index += 1
            continue

        if body.lstrip(" ").startswith("<!--"):
            end = index
            closing_column = lines[end].find("-->")
            while closing_column < 0 and end + 1 < len(lines):
                end += 1
                closing_column = lines[end].find("-->")
            if closing_column < 0:
                parts.extend(lines[index:])
                break
            comment_lines = lines[index:end + 1]
            comment = "".join(comment_lines)
            inner = comment.split("<!--", 1)[1].split("-->", 1)[0].strip()
            standalone = not lines[end][closing_column + 3:].strip()
            generated = (_GENERATED_MARK.fullmatch(inner) or _INVENTORY.match(inner)
                         or (in_update_template and inner.startswith(_UPDATE_TEMPLATE)))
            if standalone and generated:
                parts.extend(_newlines_only(comment_lines))
                if inner.casefold() == "whats_new_start":
                    in_update_template = True
                elif inner.casefold() == "whats_new_end":
                    in_update_template = False
            else:
                parts.extend(comment_lines)
            index = end + 1
            continue

        length = _metadata_length(lines, index)
        if not length and _DETACHED_URI.fullmatch(body.strip()):
            length = 1
        if length:
            parts.extend(_newlines_only(lines[index:index + length]))
            index += length
            continue
        projected, literal = _without_links(line)
        parts.append(projected)
        index += 1
    return "".join(parts)
