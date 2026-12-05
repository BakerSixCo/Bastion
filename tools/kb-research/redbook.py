"""Extract the NTIA Redbook from the saved application's static data literal."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
from pathlib import Path

BUNDLE_SHA256 = "f101aa90f5490c5e4acd28c85d871471912fdef9820e6696c62c81a2a010a762"
SOURCE = "https://redbook.ntia.gov/"
SECTION_START = re.compile(r'JSON\.parse\(\s*(' + chr(96) + r')\s*\[\s*\{\s*"location_id"')
ESCAPES = {"b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t", "v": "\v",
           "\\": "\\", "'": "'", '"': '"', chr(96): chr(96), "$": "$"}

def template_literal(source: str, start: int) -> tuple[str, int]:
    """Return the cooked text and exclusive end of a static JS template literal."""
    if source[start:start+1] != chr(96):
        raise ValueError("expected opening backtick")
    parts = []
    cursor = start + 1
    literal_start = cursor
    while cursor < len(source):
        char = source[cursor]
        if char == chr(96):
            parts.append(source[literal_start:cursor])
            joined = "".join(parts)
            # JS strings use UTF-16 code units. Join a possible escaped surrogate pair.
            return joined.encode("utf-16-le", "surrogatepass").decode("utf-16-le"), cursor + 1
        if source.startswith("${", cursor):
            raise ValueError("executable interpolation is not a static data literal")
        if char not in ("\\", "\r"):
            cursor += 1
            continue
        parts.append(source[literal_start:cursor])
        cursor += 1
        if char == "\r":
            cursor += source[cursor:cursor+1] == "\n"
            parts.append("\n")
            literal_start = cursor
            continue
        if cursor >= len(source):
            break
        escape = source[cursor]
        cursor += 1
        if escape in ("\n", "\r"):
            if escape == "\r" and source[cursor:cursor+1] == "\n":
                cursor += 1
        elif escape in ("x", "u"):
            if escape == "u" and source[cursor:cursor+1] == "{":
                close = source.find("}", cursor)
                if close < 0:
                    raise ValueError("unterminated Unicode escape")
                digits = source[cursor+1:close]
                cursor = close + 1
            else:
                size = 2 if escape == "x" else 4
                digits = source[cursor:cursor+size]
                if len(digits) != size:
                    raise ValueError("truncated hexadecimal escape")
                cursor += size
            if not re.fullmatch(r"[0-9a-fA-F]+", digits):
                raise ValueError("invalid hexadecimal escape")
            parts.append(chr(int(digits, 16)))
        elif escape == "0" and not source[cursor:cursor+1].isdigit():
            parts.append("\0")
        elif escape.isdigit():
            raise ValueError("legacy octal escape in template")
        else:
            parts.append(ESCAPES.get(escape, escape))
        literal_start = cursor
    raise ValueError("unterminated static template literal")


def locate_sections(source: str) -> list[dict]:
    candidates = list(SECTION_START.finditer(source))
    if len(candidates) != 1:
        raise ValueError(f"expected one section array, got {len(candidates)}")
    value, end = template_literal(source, candidates[0].start(1))
    if not re.match(r"\s*\)", source[end:end+10]):
        raise ValueError("the JSON.parse argument is not solely a static literal")
    sections = json.loads(value)
    if not isinstance(sections, list) or not sections:
        raise ValueError("expected a nonempty section array")
    return sections


def bundle_sections(path: Path) -> list[dict]:
    original = path.read_bytes()
    if hashlib.sha256(original).hexdigest() != BUNDLE_SHA256:
        raise ValueError("saved bundle SHA-256 differs from the recorded capture")
    return locate_sections(original.decode("utf-8"))


ROOT_START = re.compile(r'\{id:' + chr(96) + r'[^' + chr(96) + r']+' + chr(96)
                        + r',title:' + chr(96) + r'(?:Chapter \d+|Annex [A-O])' + chr(96))
JS_TOKEN = re.compile(r"[\w$]+|[-+]?(?:\d+\.\d+|\d+)|[!][01]")


class StaticObjects:
    """Read the bundle's static object trees without running JavaScript."""

    def __init__(self, source: str, start: int):
        self.source = source
        self.pos = start

    def current(self) -> str:
        while self.pos < len(self.source) and self.source[self.pos].isspace():
            self.pos += 1
        return self.source[self.pos:self.pos+1]

    def consume(self, expected: str) -> None:
        if self.current() != expected:
            raise ValueError(f"expected {expected!r} at source character {self.pos}")
        self.pos += 1

    def value(self):
        char = self.current()
        if char == chr(96):
            literal, self.pos = template_literal(self.source, self.pos)
            return literal
        if char in ('"', "'"):
            start = self.pos
            self.pos += 1
            while self.pos < len(self.source):
                ch = self.source[self.pos]
                if ch == char:
                    raw = self.source[start+1:self.pos]
                    self.pos += 1
                    if "\\" in raw:
                        raise ValueError("unexpected escape in quoted object key")
                    return raw
                self.pos += 2 if ch == "\\" else 1
            raise ValueError("unterminated quoted key")
        if char in ("{", "["):
            return self.container(char)
        match = JS_TOKEN.match(self.source, self.pos)
        if not match:
            raise ValueError(f"unsupported static token at character {self.pos}")
        self.pos = match.end()
        token = match.group(0)
        return {"!0": True, "!1": False, "true": True, "false": False, "null": None}.get(token, token)

    def container(self, start: str):
        end = "}" if start == "{" else "]"
        obj = {} if start == "{" else []
        self.consume(start)
        while self.current() != end:
            if start == "{":
                key = self.value()
                if not isinstance(key, str) or key in obj:
                    raise ValueError(f"invalid or repeated static key at {self.pos}")
                self.consume(":")
                obj[key] = self.value()
            else:
                obj.append(self.value())
            if self.current() == end:
                break
            self.consume(",")
        self.consume(end)
        return obj


def html_sections(source: str) -> dict:
    roots = list(ROOT_START.finditer(source))
    if len(roots) != 27:
        raise ValueError(f"expected twelve chapters and fifteen annex objects, got {len(roots)}")
    by_id = {}

    def add(node):
        key = node.get("location_id")
        if key:
            if key in by_id:
                raise ValueError(f"repeated raw section ID {key}")
            by_id[key] = node
        for child in node.get("children", []):
            add(child)

    for match in roots:
        parser = StaticObjects(source, match.start())
        add(parser.value())
    return by_id

def clean_html(raw):
    from bs4 import BeautifulSoup, Comment

    soup = BeautifulSoup(raw, "lxml")
    body = soup.body or soup
    for tag in body.select("script, style, head, svg"):
        tag.decompose()
    for comment in body.find_all(string=lambda item: isinstance(item, Comment)):
        comment.extract()
    for tag in list(body.find_all(True)):
        if tag.name == "img":
            tag.replace_with(tag.get("alt", ""))
            continue
        if tag.name in {"span", "o:p", "font"}:
            tag.unwrap()
            continue
        keep = {"rowspan", "colspan"} if tag.name in {"th", "td"} else set()
        if tag.name == "a" and str(tag.get("href", "")).startswith(("https://", "http://", "#")):
            keep.add("href")
        tag.attrs = {key: value for key, value in tag.attrs.items() if key in keep}
    return body


def visible(node):
    return re.sub(r"\s+", "", node.get_text())


def table_cells(table):
    return [[visible(cell) for cell in row.find_all(["th", "td"], recursive=False)]
            for row in table.find_all("tr") if row.find_parent("table") is table]


def pipe_table(table):
    from html import escape

    if table.find("table") or table.select("td[rowspan], th[rowspan], td[colspan], th[colspan]"):
        return None
    rows = [row.find_all(["th", "td"], recursive=False) for row in table.find_all("tr")]
    if not rows or not rows[0] or len({len(row) for row in rows}) != 1:
        return None

    def cell_text(cell):
        parts = [escape(text).replace("|", "&#124;") for text in cell.stripped_strings]
        return " ".join(parts).replace("\n", " ")

    def line(cells):
        return "| " + " | ".join(cells) + " |"

    return "\n".join([line(map(cell_text, rows[0])), line(["---"] * len(rows[0])),
                      *(line(map(cell_text, row)) for row in rows[1:])])


def raw_body(node):
    return node.get("rawContent") or "\n".join(
        el.get("content", "") for el in node.get("elements", [])
        if isinstance(el, dict) and isinstance(el.get("content"), str)
    )


def raw_attachments(raw_nodes, section_ids):
    attachments = {key: [] for key in section_ids}
    children = {id(child) for node in raw_nodes.values() for child in node.get("children", [])}

    def visit(node, owner):
        key = node.get("location_id")
        if key in section_ids:
            owner = key
        elif owner and raw_body(node):
            attachments[owner].append((key, raw_body(node)))
        for child in node.get("children", []):
            visit(child, owner)

    for node in raw_nodes.values():
        if id(node) not in children:
            visit(node, None)
    return attachments


class Conversion:
    def __init__(self):
        from bs4 import BeautifulSoup
        from markdown_it import MarkdownIt
        from docling.backend.html_backend import HTMLDocumentBackend
        from docling.datamodel.backend_options import HTMLBackendOptions
        from docling.datamodel.base_models import InputFormat
        from docling.datamodel.document import InputDocument

        self.parse = lambda markdown: BeautifulSoup(renderer.render(markdown), "lxml")
        renderer = MarkdownIt("commonmark", {"html": True}).enable("table")
        self.input_document = InputDocument
        self.input_format = InputFormat.HTML
        self.backend = HTMLDocumentBackend
        self.options = HTMLBackendOptions(enable_local_fetch=False, enable_remote_fetch=False)
        self.tables = []
        self.paragraphs = []
        self.html_fallbacks = []

    def convert(self, key, raw):
        from bs4 import NavigableString

        body = clean_html(raw)
        source = visible(body)
        if not source:
            return "", ""
        paragraphs = [visible(p) for p in body.find_all("p")
                      if not p.find_parent("table") and visible(p)]
        original = body.decode_contents()
        tables = []
        for table in [tag for tag in body.find_all("table") if not tag.find_parent("table")]:
            marker = f"NTIAREDBOOKTABLEPLACEHOLDER{len(tables)}"
            pipe = pipe_table(table)
            expected = table_cells(table)
            if pipe:
                rendered = self.parse(pipe).find("table")
                if rendered is None or table_cells(rendered) != expected:
                    pipe = None
            tables.append((marker, pipe or str(table), expected, bool(pipe)))
            placeholder = body.new_tag("p") if callable(body.new_tag) else None
            if placeholder is None:
                from bs4 import BeautifulSoup
                placeholder = BeautifulSoup("", "lxml").new_tag("p")
            placeholder.append(NavigableString(marker))
            table.replace_with(placeholder)
        data = io.BytesIO(("<html><body>" + body.decode_contents() + "</body></html>").encode())
        document = self.input_document(data, self.input_format, self.backend,
                                       backend_options=self.options, filename="section.html")
        markdown = document._backend.convert().export_to_markdown()
        for marker, replacement, _, _ in tables:
            markdown = markdown.replace(marker, "\n\n" + replacement + "\n\n")
        fallback = visible(self.parse(markdown)) != source
        if fallback:
            # Keep the original structure if the converter drops or changes visible text.
            markdown = "<div>\n" + original + "\n</div>"
            self.html_fallbacks.append(key)
        rendered = self.parse(markdown)
        if visible(rendered) != source:
            raise ValueError(f"visible-text mismatch at {key}")
        rendered_tables = [tag for tag in rendered.find_all("table") if not tag.find_parent("table")]
        if [table_cells(tag) for tag in rendered_tables] != [entry[2] for entry in tables]:
            raise ValueError(f"table cell mismatch at {key}")
        for number, (_, _, cells, pipe) in enumerate(tables, 1):
            self.tables.append((key, number, len(cells), "pipe" if pipe and not fallback else "HTML"))
        rendered_text = visible(rendered)
        self.paragraphs.extend((key, number, len(paragraph)) for number, paragraph in enumerate(paragraphs, 1)
                               if paragraph in rendered_text)
        return markdown.strip(), source


def plain_paragraph(text):
    from html import escape

    escaped = escape(text, quote=False)
    return re.sub(r"([\\#*_\[\]|!~+.\-])", r"\\\1", escaped)


def main():
    import random
    from collections import Counter
    from itertools import groupby

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = args.bundle.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != BUNDLE_SHA256:
        raise ValueError(f"unexpected bundle SHA-256 {digest}")
    bundle = data.decode("utf-8")
    sections = locate_sections(bundle)
    raw_nodes = html_sections(bundle)
    indexed = [section["location_id"] for section in sections]
    if len(indexed) != 1499 or len(set(indexed)) != len(indexed):
        raise ValueError("expected 1,499 distinct indexed section IDs")
    roots = [key for key, _ in groupby(sections, lambda section: section["path"][0]["id"])]
    print("root order", roots, flush=True)
    expected_roots = [str(number) for number in range(1, 13)] + list("ABCDEFGHIJKLMNO") + ["S"]
    if [key.split("-")[0] for key in roots] != expected_roots:
        raise ValueError("unexpected indexed chapter/annex order")
    attachments = raw_attachments(raw_nodes, set(indexed))
    converter = Conversion()
    lines = [f"NTIA Redbook, June 2025 Edition | Source: {SOURCE} | Bundle SHA-256: {digest}"]
    emitted_sections = []
    emitted_fragments = []
    chars_in = chars_out = 0
    counters = Counter()
    for section in sections:
        key = section["location_id"]
        title = plain_paragraph(" ".join(section["sectionTitle"].split()))
        level = len(section["path"])
        lines.extend([f"<!-- ntia-section:{key} -->", f"{'#' * level} {title}"])
        emitted_sections.append(key)
        bodies = [(key, raw_body(raw_nodes.get(key, {}))), *attachments[key]]
        rendered_bodies = []
        for body_id, body in bodies:
            if not body:
                continue
            markdown, source = converter.convert(body_id or key, body)
            if not markdown:
                continue
            counters["raw body" if body_id == key else "attached raw body"] += 1
            chars_in += len(source)
            chars_out += len(visible(converter.parse(markdown)))
            rendered_bodies.append(source)
            lines.append(markdown)
        combined = "".join(rendered_bodies)
        for fragment in section["content"]:
            fragment_id = fragment["location_id"]
            if not fragment_id:
                raise ValueError(f"missing fragment ID at {key}")
            emitted_fragments.append(fragment_id)
            lines.append(f"<!-- ntia-fragment:{fragment_id} -->")
            text = fragment["content"]
            normalized = re.sub(r"\s+", "", text)
            if not normalized or normalized in combined:
                counters["indexed fragment already represented or empty"] += 1
                continue
            markdown = plain_paragraph(text)
            rendered = visible(converter.parse(markdown))
            if rendered != normalized:
                from html import escape
                markdown = "<pre>" + escape(text) + "</pre>"
                rendered = visible(converter.parse(markdown))
            if rendered != normalized:
                raise ValueError(f"indexed fragment mismatch at {fragment_id}")
            chars_in += len(normalized)
            chars_out += len(rendered)
            lines.append(markdown)
            counters["indexed fragment added"] += 1
            converter.paragraphs.append((fragment_id, 1, len(normalized)))
    if emitted_sections != indexed or abs(chars_out - chars_in) / chars_in > .01:
        raise ValueError("section coverage or visible-character tolerance failed")
    if len(set(emitted_fragments)) != len(emitted_fragments):
        print("source fragment IDs reused", len(emitted_fragments) - len(set(emitted_fragments)))
    output = "\n\n".join(lines) + "\n"
    if re.findall(r"^<!-- ntia-section:(.*?) -->$", output, re.M) != indexed:
        raise ValueError("output section markers did not match source")
    sample = random.Random(120425)
    print("counts", dict(counters))
    print("sections", len(indexed), "fragments", len(emitted_fragments), "visible chars", chars_in, chars_out)
    print("table formats", dict(Counter(entry[3] for entry in converter.tables)))
    print("HTML fallback IDs", len(converter.html_fallbacks), ",".join(str(key) for key in converter.html_fallbacks))
    print("SAMPLE PARAGRAPHS", sample.sample(converter.paragraphs, 20))
    print("SAMPLE TABLES", sample.sample(converter.tables, 5))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(output, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()

