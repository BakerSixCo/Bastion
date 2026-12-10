"""Extract the NTIA Redbook from the saved application's static data literal."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import random
import re
import unittest
from collections import Counter
from html import escape
from pathlib import Path

BUNDLE_SHA256 = "f101aa90f5490c5e4acd28c85d871471912fdef9820e6696c62c81a2a010a762"
SOURCE = "https://redbook.ntia.gov/"
SECTION_START = re.compile(r'JSON\.parse\(\s*(' + chr(96) + r')\s*\[\s*\{\s*"location_id"')
CALL_END = re.compile(r"\s*\)")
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
        if escape in ("\n", "\r", "\u2028", "\u2029"):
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
    if not CALL_END.match(source, end):
        raise ValueError("the JSON.parse argument is not solely a static literal")
    sections = json.loads(value)
    if not isinstance(sections, list) or not sections:
        raise ValueError("expected a nonempty section array")
    return sections


ROOT_ORDER = [str(number) for number in range(1, 13)] + list("ABCDEFGHIJKLMNO")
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


def reader_roots(source: str) -> list[dict]:
    roots = [StaticObjects(source, match.start()).value() for match in ROOT_START.finditer(source)]
    by_id = {node["id"]: node for node in roots}
    if len(roots) != len(ROOT_ORDER) or set(by_id) != set(ROOT_ORDER):
        raise ValueError("expected twelve chapters and fifteen annex reader roots")
    return [by_id[key] for key in ROOT_ORDER]


def reader_nodes(node, path=()):
    """Yield reader nodes in document order with their section heading trail."""
    heading = node.get("title") or (
        node.get("footnote_id") if node.get("construct_type") == "footnote_inline" else None
    )
    if heading:
        path = (*path, heading)
    yield node, path, heading
    for child in node.get("children", []):
        yield from reader_nodes(child, path)

def raw_body(node):
    return node.get("rawContent") or "\n".join(
        element["content"] for element in node.get("elements", [])
        if isinstance(element.get("content"), str)
    )


def visible(node):
    return re.sub(r"\s+", "", node.get_text())


def clean_html(raw, note_targets, note_references, note_key):
    from bs4 import BeautifulSoup, Comment

    soup = BeautifulSoup(raw, "lxml")
    body = soup.body or soup
    for tag in body.select("script, style, head, svg"):
        tag.decompose()
    for comment in body.find_all(string=lambda item: isinstance(item, Comment)):
        comment.extract()
    for tag in body.find_all("img"):
        tag.replace_with(tag.get("alt", ""))

    source = visible(body)
    locations = {tag["data-location-id"] for tag in body.find_all(attrs={"data-location-id": True})
                 if visible(tag)}
    if body.get("data-location-id") and source:
        locations.add(body["data-location-id"])
    for tag in list(body.find_all(True)):
        if tag.name in {"span", "o:p", "font", "div"} or ":" in tag.name:
            tag.unwrap()
            continue
        keep = {"rowspan", "colspan"} if tag.name in {"th", "td"} else set()
        if tag.name == "a":
            keep.update({"id", "name"})
            href = str(tag.get("href", ""))
            if note_key and re.fullmatch(r"#_ftnref\d+", href):
                tag["href"] = f"#ntia-noteref-{note_key}"
                keep = {"href"}
            elif href.startswith(("https://", "http://", "#")):
                keep.add("href")
        if tag.name == "ol":
            keep.add("start")
        target = note_targets.get(tag.get("data-footnote-id")) if tag.name == "sup" else None
        tag.attrs = {key: value for key, value in tag.attrs.items() if key in keep}
        if target and not tag.find("a"):
            reference = soup.new_tag("a", href=f"#ntia-note-{target}")
            if target not in note_references:
                reference["id"] = f"ntia-noteref-{target}"
                note_references.add(target)
            for item in list(tag.contents):
                reference.append(item.extract())
            tag.append(reference)
    if visible(body) != source:
        raise ValueError("Word cleanup changed visible reader text")
    return body, source, locations


def table_cells(table):
    return [[visible(cell) for cell in row.find_all(["th", "td"], recursive=False)]
            for row in table.find_all("tr")]


def inline_markdown(cell):
    from bs4.formatter import HTMLFormatter

    def encode(text):
        return re.sub(r"([\\*_\[\]" + chr(96) + r"~])",
                      lambda match: f"&#{ord(match[0])};", escape(text, quote=False))

    content = cell.decode_contents(formatter=HTMLFormatter(entity_substitution=encode))
    content = re.sub(r"</(?:p|h[1-6])>\s*(?=<(?:p|h[1-6])>)", "<br>", content)
    content = re.sub(r"</?(?:p|h[1-6])>", "", content)
    return re.sub(r"\s+", " ", content).strip().replace("|", "&#124;")


def pipe_table(table):
    if table.find(["table", "caption", "ol", "ul"]) or table.select(
        "td[rowspan], th[rowspan], td[colspan], th[colspan]"
    ):
        return None
    rows = [row.find_all(["th", "td"], recursive=False) for row in table.find_all("tr")]
    if not rows or not rows[0] or len({len(row) for row in rows}) != 1:
        return None

    def line(cells):
        return "| " + " | ".join(cells) + " |"

    return "\n".join([line(map(inline_markdown, rows[0])), line(["---"] * len(rows[0])),
                      *(line(map(inline_markdown, row)) for row in rows[1:])])


def inline_semantics(node):
    return [(tag.name, tag.get("href"), tag.get("id"), tag.get("name"), visible(tag))
            for tag in node.find_all(["a", "sub", "sup"]) if tag.name != "a" or tag.attrs]


def compact_html(markup):
    # A blank line terminates a CommonMark HTML block.
    return re.sub(r"[\r\n]+", " ", markup)


def digest_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


class Conversion:
    def __init__(self):
        from docling.backend.html_backend import HTMLDocumentBackend
        from docling.datamodel.backend_options import HTMLBackendOptions
        from docling.datamodel.base_models import InputFormat
        from docling.datamodel.document import InputDocument
        from markdown_it import MarkdownIt

        self.renderer = MarkdownIt("commonmark", {"html": True}).enable("table")
        self.input_document = InputDocument
        self.input_format = InputFormat.HTML
        self.backend = HTMLDocumentBackend
        self.options = HTMLBackendOptions(enable_local_fetch=False, enable_remote_fetch=False)
        self.tables = []
        self.paragraphs = []
        self.html_fallbacks = Counter()

    def parse(self, markdown):
        from bs4 import BeautifulSoup

        return BeautifulSoup(self.renderer.render(markdown), "lxml")

    def prose(self, html, key):
        from bs4 import BeautifulSoup

        source = BeautifulSoup(f"<body>{html}</body>", "lxml").body
        text = visible(source)
        semantics = inline_semantics(source)
        if not text and not semantics:
            return ""

        # Protect the reader's anchors and sub/superscript from Markdown serialization.
        protected = {}
        for tag in source.find_all(["a", "sub", "sup"]):
            if tag.find_parent(["a", "sub", "sup"]):
                continue
            marker = f"NTIAREDBOOKINLINE{len(protected)}END"
            if marker in html:
                raise ValueError(f"inline placeholder collision in {key}")
            protected[marker] = compact_html(str(tag))
            tag.replace_with(marker)

        data = io.BytesIO(f"<html><body>{source.decode_contents()}</body></html>".encode())
        document = self.input_document(data, self.input_format, self.backend,
                                       backend_options=self.options, filename="section.html")
        if not document.valid:
            raise ValueError("Docling rejected the reader HTML")
        markdown = document._backend.convert().export_to_markdown()
        for marker, markup in protected.items():
            markdown = markdown.replace(marker, markup)
        rendered = self.parse(markdown)
        if visible(rendered) == text and inline_semantics(rendered) == semantics:
            return markdown.strip()
        self.html_fallbacks[key] += 1
        return f"<div>{compact_html(html)}</div>"

    def table(self, table):
        pipe = pipe_table(table)
        if pipe:
            rendered = self.parse(pipe).find("table")
            if (rendered is not None and table_cells(rendered) == table_cells(table)
                    and inline_semantics(rendered) == inline_semantics(table)):
                return pipe, "pipe"
        return compact_html(str(table)), "HTML"

    def convert(self, key, raw, note_targets, note_references, note_key):
        body, source, locations = clean_html(raw, note_targets, note_references, note_key)
        if not source and not inline_semantics(body):
            return "", source, locations

        paragraphs = [visible(tag) for tag in body.find_all("p")
                      if not tag.find_parent("table") and visible(tag)]
        tables = [tag for tag in body.find_all("table") if not tag.find_parent("table")]
        prose = []
        blocks = []
        formats = []
        for child in body.contents:
            if child.name != "table":
                prose.append(str(child) if child.name else child.output_ready())
                continue
            blocks.append(self.prose("".join(prose), key))
            prose.clear()
            markdown, mode = self.table(child)
            formats.append(mode)
            blocks.append(markdown)
        blocks.append(self.prose("".join(prose), key))

        markdown = "\n\n".join(block for block in blocks if block)
        rendered = self.parse(markdown)
        rendered_text = visible(rendered)
        if rendered_text != source or inline_semantics(rendered) != inline_semantics(body):
            raise ValueError(f"visible text or inline markup mismatch at reader node {key}")

        actual_tables = [tag for tag in rendered.find_all("table") if not tag.find_parent("table")]
        expected_cells = [table_cells(tag) for tag in tables]
        actual_cells = [table_cells(tag) for tag in actual_tables]
        if actual_cells != expected_cells or len(formats) != len(tables):
            raise ValueError(f"table cell or placement mismatch at reader node {key}")
        for number, (cells, actual, mode) in enumerate(zip(expected_cells, actual_cells, formats), 1):
            widths = [len(row) for row in cells]
            self.tables.append((key, number, mode, len(cells), min(widths), max(widths),
                                digest_text(json.dumps(cells)), digest_text(json.dumps(actual))))

        offset = 0
        for number, paragraph in enumerate(paragraphs, 1):
            start = source.index(paragraph, offset)
            offset = start + len(paragraph)
            actual = rendered_text[start:offset]
            if actual != paragraph:
                raise ValueError(f"paragraph mismatch at {key} paragraph {number}")
            self.paragraphs.append((key, number, len(paragraph), digest_text(paragraph), digest_text(actual)))
        return markdown, source, locations


def markdown_heading(level, title):
    if not 1 <= level <= 6:
        raise ValueError(f"unsupported Markdown heading depth {level}")
    text = escape(" ".join(title.split()), quote=False)
    text = re.sub(r"([\\#*_\[\]" + chr(96) + r"])", r"\\\1", text)
    return f"{'#' * level} {text}"


def extract(bundle_path, output_path):
    data = bundle_path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != BUNDLE_SHA256:
        raise ValueError(f"unexpected bundle SHA-256 {digest}")
    bundle = data.decode("utf-8")
    search = locate_sections(bundle)
    indexed = {section["location_id"]: len(section["path"]) for section in search}
    if len(search) != 1499 or len(indexed) != len(search):
        raise ValueError("expected 1,499 distinct search section IDs")
    roots = reader_roots(bundle)
    del data, bundle, search

    converter = Conversion()
    intro = f"NTIA Redbook, June 2025 Edition | Source: {SOURCE} | Bundle SHA-256: {digest}"
    output = [intro]
    expected_pieces = [visible(converter.parse(intro))]
    seen_nodes = set()
    coverage = {}
    emitted = []
    heading_only = []
    note_references = set()
    counts = Counter()
    chars_in = 0

    for root in roots:
        print(f"Converting {root['title']}", flush=True)
        nodes = list(reader_nodes(root))
        footnotes = [node for node, _, _ in nodes if node.get("construct_type") == "footnote"]
        note_targets = {node["footnote_id"]: node["location_id"] for node in footnotes}
        if len(note_targets) != len(footnotes):
            raise ValueError(f"duplicate footnote keys in {root['title']}")
        counts["footnote bodies"] += len(footnotes)

        for node, path, heading in nodes:
            key = node["location_id"]
            if key in seen_nodes:
                raise ValueError(f"repeated reader node ID {key}")
            seen_nodes.add(key)
            raw = raw_body(node)
            note_key = key if node.get("construct_type") == "footnote" else None
            markdown, text, locations = (
                converter.convert(key, raw, note_targets, note_references, note_key)
                if raw else ("", "", set())
            )
            matches = indexed.keys() & (locations | {key})
            if matches and (len(matches) != 1 or not heading):
                raise ValueError(f"expected one reader heading for search coverage at {key}")
            for match in matches:
                if match in coverage:
                    raise ValueError(f"multiple reader nodes for search ID {match}")
                if indexed[match] != len(path):
                    raise ValueError(f"reader and index heading depths disagree at {match} "
                                     f"({len(path)} versus {indexed[match]})")
                coverage[match] = key
                emitted.append(match)
                output.append(f"<!-- ntia-section:{match} -->")
                counts["exact reader node" if match == key else "reader HTML location"] += 1
                if not text:
                    heading_only.append(match)

            if heading:
                section_id = node.get("id", "")
                if node.get("construct_type") == "footnote_inline":
                    heading = heading.removeprefix("toa_")
                elif re.match(r"(?:\d+|[A-O])\.\d", section_id):
                    # Some Word IDs carry trailing words already present in the title.
                    heading = f"{section_id.split()[0]} {heading}"
                title = markdown_heading(len(path), heading)
                output.append(title)
                expected_pieces.append(visible(converter.parse(title)))
                counts["reader headings"] += 1
            if note_key:
                output.append(f'<a id="ntia-note-{key}"></a>')
            if node.get("construct_type") == "TableOfAllocations" and not raw:
                output.append(f"<!-- {key}: Reader loads /json/preRenderedTableOfAllocations-from-xml.html separately. -->")

            if markdown:
                if key not in matches:
                    output.append(f"<!-- ntia-reader:{key} -->")
                output.append(markdown)
                expected_pieces.append(text)
                chars_in += len(text)
                counts["reader bodies"] += 1

    missing = set(indexed) - set(coverage)
    if missing != {"S-2"}:
        raise ValueError(f"unexpected search IDs without reader coverage: {sorted(missing)}")
    summary = markdown_heading(1, "Summary of Changes")
    output.extend([summary, "<!-- ntia-section:S-2 -->",
                   "<!-- S-2: June 2025 summary is present only in the search index of this capture. -->"])
    expected_pieces.append(visible(converter.parse(summary)))
    emitted.append("S-2")

    markdown = "\n\n".join(output) + "\n"
    # A few definitions have no matching reference in the captured reader bodies.
    markdown = re.sub(r' href="#ntia-noteref-([\w-]+)"',
                      lambda match: match[0] if match[1] in note_references else "", markdown)
    markers = re.findall(r"^<!-- ntia-section:(.*?) -->$", markdown, re.M)
    if markers != emitted or Counter(markers) != Counter(indexed.keys()):
        raise ValueError("Markdown search ID coverage or uniqueness check failed")
    rendered = converter.parse(markdown)
    actual = visible(rendered)
    expected = "".join(expected_pieces)
    chars_out = len(actual) - (len(expected) - chars_in)
    if not chars_in or abs(chars_out - chars_in) / chars_in > .01 or actual != expected:
        raise ValueError("assembled Markdown differs from the reader text and headings")
    if sum(not tag.find_parent("table") for tag in rendered.find_all("table")) != len(converter.tables):
        raise ValueError("assembled Markdown table count changed")
    note_ids = [a["id"] for a in rendered.select('a[id^="ntia-note-"]')]
    note_links = [a["href"][1:] for a in rendered.select('a[href^="#ntia-note-"]')]
    reference_ids = [a["id"] for a in rendered.select('a[id^="ntia-noteref-"]')]
    backlinks = [a["href"][1:] for a in rendered.select('a[href^="#ntia-noteref-"]')]
    if (len(note_ids) != counts["footnote bodies"] or len(set(note_ids)) != len(note_ids)
            or not set(note_links) <= set(note_ids)
            or Counter(reference_ids) != Counter(f"ntia-noteref-{key}" for key in note_references)
            or set(backlinks) != set(reference_ids)):
        raise ValueError("footnote anchor coverage or uniqueness check failed")

    sample = random.Random(120425)
    print("chapter and annex order", ROOT_ORDER + ["S"])
    print("counts", dict(counts))
    print("reader nodes", len(seen_nodes), "search sections", len(indexed))
    print("reader heading without body", len(heading_only), " ".join(heading_only))
    print("search-only S-2", "reader HTML absent from capture")
    print("visible reader body characters", chars_in, chars_out)
    print("table formats", dict(Counter(entry[2] for entry in converter.tables)))
    print("prose HTML fallbacks", sum(converter.html_fallbacks.values()), "blocks in",
          len(converter.html_fallbacks), "nodes")
    print("linked note references", len(note_links), "unique targets", len(set(note_links)),
          "backlinks", len(backlinks))
    print("paragraph population", len(converter.paragraphs))
    print("SAMPLE PARAGRAPHS", json.dumps(sample.sample(converter.paragraphs, 20)))
    print("SAMPLE TABLES", json.dumps(sample.sample(converter.tables, 5)))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(markdown, encoding="utf-8", newline="\n")


class SpanTests(unittest.TestCase):
    def test_nested_delimiters_and_exact_span(self):
        tick = chr(96)
        html = r"<p>[{]} \TICK \$" + "{literal}</p>"
        source = "pre {id:TICKsectionTICK,rawContent:TICK" + html + "TICK,children:[{id:TICKchildTICK}]} trailing"
        source = source.replace("TICK", tick)
        parser = StaticObjects(source, 4)
        self.assertEqual(parser.value(), {
            "id": "section", "rawContent": f"<p>[{{]}} {tick} $" + "{literal}</p>", "children": [{"id": "child"}],
        })
        self.assertEqual(source[parser.pos:], " trailing")

    def test_js_escape_cooking(self):
        token = chr(96) + r"\uD83D\uDE00\u{1F600}\x41" + "\\\r\nB\r\nC" + chr(96) + "suffix"
        value, end = template_literal(token, 0)
        self.assertEqual(value, "\U0001f600\U0001f600AB\nC")
        self.assertEqual(token[end:], "suffix")

    def test_executable_or_incomplete_literals_are_rejected(self):
        tick = chr(96)
        for text in (tick + "$" + "{expression}" + tick, tick + "unterminated", tick + r"\xzz" + tick):
            with self.subTest(text=text), self.assertRaises(ValueError):
                template_literal(text, 0)

    def test_exact_json_parse_argument(self):
        literal = 'JSON.parse(TICK[{"location_id":"1-2","content":"[{]}"}]TICK)'.replace("TICK", chr(96))
        self.assertEqual(locate_sections(literal), [{"location_id": "1-2", "content": "[{]}"}])
        for text in (literal + literal, literal[:-1] + "+suffix)"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                locate_sections(text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="run the standard-library span tests")
    parser.add_argument("bundle", type=Path, nargs="?")
    parser.add_argument("output", type=Path, nargs="?")
    args = parser.parse_args()
    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(SpanTests)
        return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1
    if not args.bundle or not args.output:
        parser.error("bundle and output are required for extraction")
    extract(args.bundle, args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
