"""Source cards (docs/source-cards-design.md, task source-cards-1): publisher units copied whole, behind code gates.

A source card is one publisher unit: every section row of one document with the same heading path, consecutive in
reading order, copied from the accepted section tree word for word. It also carries its inherited context: every
warning-kind row, and every caution, prohibition, contraindication, age limit or prerequisite row, stated at its
parent or chapter level, plus its footnotes. This code never writes, shortens or rewords source text; the only field
it leaves for words of ours is `asks`, which stays empty here.

Seven gates, all code, all fail closed. A unit becomes a card only when every gate passes; every failure is logged
with its reason:

    Verbatim      every row equals the tree export; tree, register and PDF file SHA-256 agree
    Parse check   the text, reading order and table cells agree with PDFium's text layer of the PDF (see below);
                  a document with any disagreement is listed for page-only display and gives no cards
    Whole         no row of the section missing, extra or out of order; tables and lists complete; the inherited
                  context and footnotes present
    Stands alone  no cross-reference whose target is outside the unit (patterns are data:
                  source-card-patterns.json)
    Current       overlap label current or only-source; no OCR row; source not historic, outdated or superseded
    Audience      medical units (register subject areas, the MEDICAL set of tools/kit/test_kit.py) only from lay
                  sources; nothing from clinician sources; others carry their audience label
    Rights        the register records rights {basis, attribution, thirdParty} and nothing third-party is in the unit

Parse check, independent text layer: Docling's default PDF backend (docling 2.150.1) takes its words from
docling-parse, IBM's own C++ parser; TableFormer's cells are matched to those words. The check reads the PDF again
with PDFium (pypdfium2, pinned in tools/requirements.txt), a separate code base, and compares character by character
inside each row's page boxes and each table cell's box. Both read the same text layer, so a PDF whose text layer is
itself wrong (glyphs that do not match their Unicode) passes both; that needs the page image.

    tools\\.venv\\Scripts\\python -I tools/knowledge/source_cards.py build --kit tools/kit \\
        --tree tools/library/out/accepted-tree/manifest.json --overlap tools/library/out/overlap.json \\
        --register tools/kit/sources.json [--subject first-aid --audience lay]
    tools\\.venv\\Scripts\\python -I tools/knowledge/source_cards.py readiness --kit tools/kit \\
        --register tools/kit/sources.json --subject first-aid --audience lay

Output: tools/knowledge/source-cards/<id>.json (one per passing unit; --out holds exactly this run's cards) and
manifest.json; source-cards-rejects.jsonl (one line per unit and failed gate); source-cards-page-only.json.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter, OrderedDict, defaultdict
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PATTERNS = HERE / "source-card-patterns.json"
OUT = HERE / "source-cards"
REJECTS = HERE / "source-cards-rejects.jsonl"
PAGE_ONLY = HERE / "source-cards-page-only.json"

GATES = ("Verbatim", "Parse check", "Whole", "Stands alone", "Current", "Audience", "Rights")
PASSING_LABELS = ("current", "only-source")
# Order of precedence when a unit mixes labels: the most restrictive one names the unit.
LABEL_ORDER = ("historic", "older-guidance", "see-also", "only-source", "current")
STALE_FLAGS = frozenset({"historic", "outdated", "superseded", "rescinded", "withdrawn"})
RIGHTS_FLAGS = frozenset({"licence-unconfirmed", "owner-copy-rights-unconfirmed", "third-party-sections"})
NOT_TEXT = frozenset({"image", "figure", "photo", "photograph", "logo", "illustration", "drawing", "map", "chart"})
CARD_FILE = re.compile(r"[0-9a-f]{24}\.json\Z")
# Running heads and feet: the bands tools/library/headings.py also leaves out (top 7.5%, bottom 8.5% of the page).
TOP_BAND, BOTTOM_BAND = 0.075, 0.085
TOLERANCE = 0.5      # pt: a character belongs to a box when its centre is inside the box, within this margin
COLUMN_GAP = 1.0     # x the font size: a wider gap inside one cell's line is a column gutter


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The section-row format, its validation and the overlap relations come from the library pack writer: reused,
# not copied.
pack = _load("library_pack", ROOT / "tools" / "library" / "pack.py")


def medical_areas(path=ROOT / "tools" / "kit" / "test_kit.py"):
    """The register's canonical medical subject areas: the MEDICAL set tools/kit/test_kit.py enforces (a document
    with one of them must state its audience). Read as a literal from the source, never executed."""
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "MEDICAL" for t in node.targets):
            value = ast.literal_eval(node.value)
            if isinstance(value, set) and value and all(isinstance(area, str) for area in value):
                return frozenset(value)
    raise ValueError(f"{path.name}: no MEDICAL set literal")


MEDICAL = medical_areas()

# ---------------------------------------------------------------------------------------------------------------
# Comparison key. Used only to compare the tree with the PDF text layer; nothing is shown from it.

DASHES = dict.fromkeys(map(ord, "‐‑‒–—―−"), "-")
QUOTES = {**dict.fromkeys(map(ord, "‘’‚‛′"), "'"),
          **dict.fromkeys(map(ord, "“”„‟″"), '"')}
BULLETS = dict.fromkeys(map(ord, "•◦▪▫●○■□◆◇►▶➢"
                                 "‣⁃∙"))
HYPHEN_BREAK = re.compile(r"(?<=[^\W\d_])-\s*(?=[^\W\d_])")


def text_key(text):
    """Characters that carry meaning, in order. Tolerated differences between two extractions of the same text
    layer: white space, compatibility forms (ligatures, superscripts; NFKC), soft hyphens, dash and quote variants,
    list bullet glyphs, and a hyphen between two letters (a word broken at a line end). Every letter, digit, unit
    and other punctuation must agree."""
    text = unicodedata.normalize("NFKC", text).replace("­", "")
    text = text.translate(DASHES).translate(QUOTES).translate(BULLETS)
    return "".join(HYPHEN_BREAK.sub("", text).split())


def short(text, limit=60):
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[:limit - 1] + "…"


def key_diff(tree_text, pdf_text):
    a, b = text_key(tree_text), text_key(pdf_text)
    i = next((n for n, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    return f"tree …{a[max(0, i - 12):i + 18]}… / PDF …{b[max(0, i - 12):i + 18]}…"


def row_text(row):
    """All text a row shows, table cells included."""
    cells = row.get("cells") or []
    return "\n".join([row.get("text") or ""] + [" | ".join(r) for r in cells])


# ---------------------------------------------------------------------------------------------------------------
# Patterns (data, source-card-patterns.json)

def compiled(item):
    return re.compile(item["regex"], re.IGNORECASE if "i" in item.get("flags", "") else 0)


class Patterns:
    def __init__(self, data):
        if data.get("schemaVersion") != 1:
            raise ValueError("source-card patterns: unknown schema version")
        self.xrefs = [(item["id"], compiled(item), item["resolve"]) for item in data["crossReferences"]]
        unknown = {resolve for _, _, resolve in self.xrefs} - RESOLVERS.keys()
        if unknown:
            raise ValueError(f"source-card patterns: unknown resolve rule(s) {sorted(unknown)}")
        self.inherit = [(item["id"], compiled(item)) for item in data["inheritedContext"]]
        self.footnote_start = compiled(data["footnoteStart"])
        self.footnote_marker = compiled(data["footnoteMarker"])

    @classmethod
    def load(cls, path=PATTERNS):
        return cls(json.loads(Path(path).read_text(encoding="utf-8")))

    def inherits(self, text):
        return [name for name, regex in self.inherit if regex.search(text)]

    def marker(self, row):
        """None if the row is not a footnote; otherwise its mark ('' when the mark cannot be read)."""
        text = row.get("text") or ""
        if row.get("role") == "footnote":
            found = self.footnote_marker.match(text)
            return found.group(1) if found else ""
        if row.get("kind") == "prose" and self.footnote_start.match(text):
            return self.footnote_marker.match(text).group(1)
        return None


def mark_in(mark, text):
    if mark.isdigit():
        return re.search(r"[^\W\d_][.,;:)\]]?" + re.escape(mark) + r"(?!\d)", text) is not None
    return mark in text


# ---------------------------------------------------------------------------------------------------------------
# PDF text layer (PDFium)

class Page:
    __slots__ = ("number", "left", "bottom", "right", "top", "chars")

    def __init__(self, number, box, chars):
        self.number = number
        self.left, self.bottom, self.right, self.top = box
        self.chars = chars        # (stream index, char, left, bottom, right, top, font size), non-space only

    def furniture(self, char):
        y = (char[3] + char[5]) / 2
        height = self.top - self.bottom
        return y > self.top - TOP_BAND * height or y < self.bottom + BOTTOM_BAND * height


class PdfText:
    """PDFium's text layer of one PDF, a few pages in memory at a time."""

    def __init__(self, path, keep=6):
        import pypdfium2 as pdfium
        import pypdfium2.raw as raw
        self._raw = raw
        self._doc = pdfium.PdfDocument(str(path))
        self._pages = OrderedDict()
        self._keep = keep

    @staticmethod
    def engine():
        import pypdfium2.version as version
        return f"pypdfium2 {version.PYPDFIUM_INFO} / PDFium {version.PDFIUM_INFO}"

    def page(self, number):
        if number in self._pages:
            self._pages.move_to_end(number)
            return self._pages[number]
        if not 1 <= number <= len(self._doc):
            raise ValueError(f"page {number} is not in the PDF ({len(self._doc)} pages)")
        page = self._doc[number - 1]
        text = page.get_textpage()
        try:
            chars = []
            for i in range(text.count_chars()):
                if self._raw.FPDFText_IsGenerated(text.raw, i):
                    continue
                code = self._raw.FPDFText_GetUnicode(text.raw, i)
                char = chr(code) if 0 < code < 0x110000 else ""
                if not char or char.isspace():
                    continue
                left, bottom, right, top = text.get_charbox(i)
                chars.append((i, char, left, bottom, right, top, self._raw.FPDFText_GetFontSize(text.raw, i)))
            result = Page(number, page.get_mediabox(), chars)
        finally:
            text.close()
            page.close()
        self._pages[number] = result
        while len(self._pages) > self._keep:
            self._pages.popitem(last=False)
        return result

    def close(self):
        self._pages.clear()
        self._doc.close()


def inside(char, box):
    x, y = (char[2] + char[4]) / 2, (char[3] + char[5]) / 2
    _, left, top, right, bottom = box
    return left - TOLERANCE <= x <= right + TOLERANCE and bottom - TOLERANCE <= y <= top + TOLERANCE


def chars_in(layer, box):
    return [char for char in layer.page(box[0]).chars if inside(char, box)]


def text_in(layer, boxes):
    return "".join(char[1] for box in boxes for char in chars_in(layer, box))


def column_gap(chars):
    """Widest horizontal gap inside one line of a cell that is at least COLUMN_GAP x the font size, or None."""
    lines = []
    for char in sorted(chars, key=lambda c: -(c[3] + c[5]) / 2):
        y, size = (char[3] + char[5]) / 2, max(char[6], 1.0)
        if lines and abs(lines[-1][0] - y) <= 0.6 * size:
            lines[-1][1].append(char)
        else:
            lines.append((y, [char]))
    widest = None
    for _, line in lines:
        line.sort(key=lambda c: c[2])
        for a, b in zip(line, line[1:]):
            gap = b[2] - a[4]
            if gap >= COLUMN_GAP * max(a[6], b[6], 1.0) and (widest is None or gap > widest):
                widest = gap
    return widest


def table_problems(cells, cell_boxes, table_boxes, layer):
    """Each table cell against the PDF text inside that cell's box; a cell must not span a column gutter unless
    the tree declares the span (the same text and box in neighbouring positions); no text in the table's box may
    fall outside every cell."""
    if not cells or not isinstance(cell_boxes, list) or len(cell_boxes) != len(cells) or any(
            not isinstance(row, list) or len(row) != len(cells[0]) for row in cell_boxes) or any(
            len(row) != len(cells[0]) for row in cells):
        return ["no cell boxes matching the table's cells: the cells cannot be checked against the PDF"]
    problems = []
    spans = defaultdict(list)
    for r, row in enumerate(cells):
        for c, text in enumerate(row):
            box = cell_boxes[r][c]
            if box is None:
                if text.strip():
                    problems.append(f"cell ({r + 1},{c + 1}) has text but no box")
                continue
            spans[tuple(box)].append((r, c))
    all_boxes = [list(box) for box in spans]
    for box, positions in spans.items():
        texts = {cells[r][c] for r, c in positions}
        r, c = positions[0]
        if len(texts) > 1:
            problems.append(f"cells {[(r + 1, c + 1) for r, c in positions]} share one box but differ")
            continue
        found = chars_in(layer, list(box))
        pdf = "".join(char[1] for char in found)
        if text_key(cells[r][c]) != text_key(pdf):
            problems.append(f"cell ({r + 1},{c + 1}) is {short(cells[r][c], 30)!r} but the PDF has "
                            f"{short(pdf, 30)!r} in its box (shifted cells?)")
        if len(positions) == 1 and (gap := column_gap(found)) is not None:
            problems.append(f"cell ({r + 1},{c + 1}) spans a {gap:.0f} pt column gap (merged columns?)")
    for box in table_boxes:
        stray = [char for char in chars_in(layer, box) if not any(inside(char, cell) for cell in all_boxes)]
        if sum(char[1].isalnum() for char in stray):
            problems.append(f"page {box[0]}: table text outside every cell: "
                            f"{short(''.join(char[1] for char in stray), 40)!r}")
    return problems


def row_parse_problems(item, source, layer):
    """One row (as the card shows it) against the PDF, at the export row's place on the page."""
    if not source["boxes"]:
        return ["no page box: the row cannot be checked against the PDF"]
    if source["kind"] == "table":
        return table_problems(item.get("cells"), source.get("cell_boxes"), source["boxes"], layer)
    pdf = text_in(layer, source["boxes"])
    if text_key(item.get("text") or "") != text_key(pdf):
        return [f"text differs from the PDF text layer ({key_diff(item.get('text') or '', pdf)})"]
    return []


def order_problems(rows, layer):
    """Rows of one section must appear in the PDF's own text order (page, then PDFium stream position)."""
    problems = []
    last = None
    for k, row in enumerate(rows, 1):
        if not row["boxes"]:
            continue
        box = row["boxes"][0]
        found = chars_in(layer, box)
        if not found:
            continue
        position = (box[0], min(char[0] for char in found))
        if last is not None and position < last:
            problems.append(f"row {k} comes before row {k - 1} in the PDF's text order (page {box[0]})")
        last = position if last is None else max(last, position)
    return problems


def coverage_problems(doc, number, layer):
    """Text on the page outside every row's box (running heads and feet and headings aside): a footnote, cell or
    paragraph the parse lost."""
    page = layer.page(number)
    boxes = [box for i in doc.on_page.get(number, ()) for box in doc.rows[i]["boxes"] if box[0] == number]
    runs, current = [], []
    for char in page.chars:
        if page.furniture(char) or any(inside(char, box) for box in boxes):
            if current:
                runs.append(current)
                current = []
            continue
        y = (char[3] + char[5]) / 2
        if current and abs((current[-1][3] + current[-1][5]) / 2 - y) > 0.6 * max(char[6], 1.0):
            runs.append(current)
            current = []
        current.append(char)
    if current:
        runs.append(current)
    problems = []
    for run in runs:
        text = "".join(char[1] for char in run)
        key = text_key(text)
        if sum(c.isalpha() for c in key) < 2 or any(key in heading for heading in doc.heading_keys):
            continue
        problems.append(f"page {number}: text outside every section box (lost by the parse?): {short(text, 50)!r}")
    return problems


# ---------------------------------------------------------------------------------------------------------------
# One document: its tree rows (checked by pack.checked_sections), register entry and PDF

class Doc:
    def __init__(self, name, sha256, entry, rows, pdf, patterns, layer=None):
        self.name, self.sha256, self.entry, self.rows, self.pdf, self.patterns = name, sha256, entry, rows, pdf, patterns
        self.index = {}
        for i, row in enumerate(rows):
            self.index[row["id"]] = None if row["id"] in self.index else i
        self.runs = []
        for i, row in enumerate(rows):
            if self.runs and rows[self.runs[-1][-1]]["path"] == row["path"]:
                self.runs[-1].append(i)
            else:
                self.runs.append([i])
        self.runs_by_path = defaultdict(list)
        for run in self.runs:
            self.runs_by_path[tuple(rows[run[0]]["path"])].append(run)
        self.by_path = defaultdict(list)
        self.on_page = defaultdict(list)
        self.footnotes = defaultdict(list)
        self.inheritable = set()
        for i, row in enumerate(rows):
            self.by_path[tuple(row["path"])].append(i)
            for page in row["pages"]:
                self.on_page[page].append(i)
            mark = patterns.marker(row)
            if mark is not None:
                for page in row["pages"]:
                    self.footnotes[page].append((i, mark))
            if row["kind"] == "warning" or patterns.inherits(row_text(row)):
                self.inheritable.add(i)
        self.heading_keys = {text_key(title) for row in rows for title in row["path"]}
        self._layer, self._layer_error, self._digest, self._parse = layer, None, None, None

    def row(self, key):
        position = self.index.get(key)
        return None if position is None else self.rows[position]

    def digest(self):
        if self._digest is None:
            self._digest = pack.file_digest(self.pdf) if self.pdf and Path(self.pdf).is_file() else ""
        return self._digest

    def text_layer(self):
        if self._layer is None and self._layer_error is None:
            try:
                self._layer = PdfText(self.pdf)
            except ImportError:
                self._layer_error = "pypdfium2 is not installed (use tools/.venv, tools/requirements.txt)"
            except Exception as error:     # an unreadable PDF fails the parse check, it does not stop the build
                self._layer_error = f"PDFium cannot open the PDF: {type(error).__name__}: {error}"
        return self._layer, self._layer_error

    def parse_problems(self):
        if self._parse is None:
            self._parse = parse_document(self)
        return self._parse

    def expected_inherited(self, positions):
        """Parent- and chapter-level rows the unit carries, then the footnotes its text marks, in reading order."""
        path = tuple(self.rows[positions[0]]["path"])
        own = set(positions)
        chosen = {i for depth in range(1, len(path)) for i in self.by_path.get(path[:depth], ())
                  if i in self.inheritable}
        shown = "\n".join(row_text(self.rows[i]) for i in sorted(own | chosen))
        pages = {page for i in positions for page in self.rows[i]["pages"]}
        for page in pages:
            for i, mark in self.footnotes.get(page, ()):
                if i not in own and (mark == "" or mark_in(mark, shown)):
                    chosen.add(i)
        return sorted(chosen - own)

    def close(self):
        if self._layer is not None:
            self._layer.close()
            self._layer = None


def parse_document(doc):
    layer, error = doc.text_layer()
    if layer is None:
        return [f"no independent PDF text layer: {error}"]
    problems = []
    try:
        for row in doc.rows:
            problems += [f"page {row['pages'][0]}: {message}" for message in row_parse_problems(row, row, layer)]
        for run in doc.runs:
            problems += order_problems([doc.rows[i] for i in run], layer)
        for number in sorted(page for page, rows in doc.on_page.items() if any(doc.rows[i]["boxes"] for i in rows)):
            problems += coverage_problems(doc, number, layer)
    except ValueError as error:
        problems.append(f"PDF text layer: {error}")
    return problems


# ---------------------------------------------------------------------------------------------------------------
# Units

def page_labels(rows):
    labels, conflicts = {}, []
    for row in rows:
        for page, printed in zip(row["pages"], row["printed"]):
            if page in labels and labels[page] != printed:
                conflicts.append(page)
            labels.setdefault(page, printed)
    pages = sorted(labels)
    return pages, [labels[page] for page in pages], conflicts


def unit_label(rows):
    labels = {row["label"] for row in rows}
    for label in LABEL_ORDER:
        if label in labels:
            return label
    return sorted(labels)[0] if labels else None


def words(rows):
    return sum(len(row_text(row).split()) for row in rows)


def card_row(row, inherited=False):
    item = {"id": row["id"], "kind": row["kind"]}
    if inherited:
        item["path"] = list(row["path"])
        item["pages"] = list(row["pages"])
    item["text"] = row["text"]
    if row["kind"] == "table":
        item["cells"] = [list(r) for r in row["cells"]]
    return item


def build_unit(doc, positions):
    rows = [doc.rows[i] for i in positions]
    inherited = [doc.rows[i] for i in doc.expected_inherited(positions)]
    pages, printed, _ = page_labels(rows)
    ids = [row["id"] for row in rows]
    own = set(ids)
    entry = doc.entry
    return {
        "id": hashlib.sha256(pack.json_bytes({"doc": doc.name, "sha256": doc.sha256, "rows": ids})).hexdigest()[:24],
        "doc": doc.name, "sha256": doc.sha256,
        "title": entry.get("title"), "publisher": entry.get("publisher"), "edition": rows[0]["edition"],
        "audience": entry.get("audience"), "rights": entry.get("rights"),
        "path": list(rows[0]["path"]), "pages": pages, "printed": printed,
        "boxes": [box for row in rows for box in row["boxes"]],
        "words": words(rows) + words(inherited),
        "inherited": [card_row(row, inherited=True) for row in inherited],
        "rows": [card_row(row) for row in rows],
        "label": unit_label(rows),
        "see_also": sorted({key for row in rows for key in row["see_also"]} - own),
        "asks": [],
    }


# ---------------------------------------------------------------------------------------------------------------
# Gates. Each returns the reasons it fails (empty: passes). They never stop early, so every failure is reported.

def shown_items(unit):
    return ([("row", k, item) for k, item in enumerate(unit.get("rows") or [], 1)] +
            [("inherited row", k, item) for k, item in enumerate(unit.get("inherited") or [], 1)])


def gate_verbatim(unit, doc):
    problems = []
    entry = doc.entry
    if unit.get("doc") != doc.name or unit.get("sha256") != doc.sha256:
        problems.append("document name or SHA-256 differs from the tree export")
    if entry.get("sha256") != doc.sha256:
        problems.append("the register's SHA-256 differs from the tree export")
    digest = doc.digest()
    if not digest:
        problems.append("the source PDF is missing")
    elif digest != entry.get("sha256"):
        problems.append("the source PDF's SHA-256 differs from the register")
    if not unit.get("rows"):
        problems.append("the card has no rows")
    first = doc.row((unit.get("rows") or [{}])[0].get("id"))
    # The edition string is the one pack.checked_sections derived from the register for each row.
    for field, expected in (("title", entry.get("title")), ("publisher", entry.get("publisher")),
                            ("edition", first["edition"] if first else None)):
        if unit.get(field) != expected:
            problems.append(f"{field} differs from the register")
    for where, k, item in shown_items(unit):
        source = doc.row(item.get("id"))
        if source is None:
            problems.append(f"{where} {k} is not in the tree export (or its id is ambiguous)")
            continue
        if item.get("kind") != source["kind"]:
            problems.append(f"{where} {k}: kind differs from the tree export")
        if item.get("text") != source["text"]:
            problems.append(f"{where} {k}: text differs from the tree export ({key_diff(source['text'], item.get('text') or '')})"
                            if text_key(source["text"]) != text_key(item.get("text") or "")
                            else f"{where} {k}: text differs from the tree export (spacing or line breaks)")
        if source["kind"] == "table" and item.get("cells") != source.get("cells"):
            problems.append(f"{where} {k}: table cells differ from the tree export")
        if where == "row" and source["path"] != unit.get("path"):
            problems.append(f"row {k}: heading path differs from the tree export")
        if where == "inherited row" and (item.get("path") != source["path"] or item.get("pages") != source["pages"]):
            problems.append(f"inherited row {k}: path or pages differ from the tree export")
    sources = [doc.row(item.get("id")) for item in unit.get("rows") or []]
    if sources and all(sources):
        pages, printed, conflicts = page_labels(sources)
        if conflicts:
            problems.append(f"rows give different printed page labels for page(s) {sorted(set(conflicts))}")
        if unit.get("pages") != pages or unit.get("printed") != printed:
            problems.append("pages or printed page labels differ from the tree export")
        if unit.get("boxes") != [box for row in sources for box in row["boxes"]]:
            problems.append("page boxes differ from the tree export")
    return problems


def gate_parse(unit, doc):
    layer, error = doc.text_layer()
    if layer is None:
        return [f"no independent PDF text layer: {error}"]
    problems = []
    try:
        for where, k, item in shown_items(unit):
            source = doc.row(item.get("id"))
            if source is None:
                problems.append(f"{where} {k}: not in the tree export, so not located on the page")
                continue
            problems += [f"{where} {k}: {message}" for message in row_parse_problems(item, source, layer)]
        sources = [doc.row(item.get("id")) for item in unit.get("rows") or []]
        problems += order_problems([row for row in sources if row], layer)
    except ValueError as error:
        problems.append(f"PDF text layer: {error}")
    failures = doc.parse_problems()
    if failures:
        problems.append(f"the document fails the parse check and is listed for page-only display "
                        f"({len(failures)} problem(s); first: {failures[0]})")
    return problems


def table_shape(cells):
    return [[bool(cell.strip()) for cell in row] for row in cells or []]


def item_lines(text):
    return [line for line in (text or "").split("\n") if line.strip()]


def gate_whole(unit, doc):
    problems = []
    path = unit.get("path") or []
    if not path:
        problems.append("no heading path: rows outside any publisher section")
    ids = [item.get("id") for item in unit.get("rows") or []]
    runs = doc.runs_by_path.get(tuple(path), [])
    if not runs:
        return problems + ["no section with this heading path in the tree export"]
    if len(runs) > 1:
        problems.append(f"the section is split into {len(runs)} separate places in reading order")
    run = max(runs, key=lambda r: (len({doc.rows[i]["id"] for i in r} & set(ids)), -r[0]))
    expected = [doc.rows[i]["id"] for i in run]
    missing = [key for key in expected if key not in ids]
    extra = [key for key in ids if key not in expected]
    if missing:
        kinds = Counter(doc.row(key)["kind"] for key in missing)
        problems.append(f"{len(missing)} row(s) of the section left out ({', '.join(f'{n} {k}' for k, n in sorted(kinds.items()))})")
    if extra:
        problems.append(f"{len(extra)} row(s) not of this section")
    if len(set(ids)) != len(ids):
        problems.append("a row appears twice")
    elif not missing and not extra and ids != expected:
        problems.append("rows out of reading order")
    for where, k, item in shown_items(unit):
        source = doc.row(item.get("id"))
        if source is None:
            continue
        if source["kind"] == "table" and table_shape(item.get("cells")) != table_shape(source.get("cells")):
            got, want = item.get("cells") or [], source.get("cells") or []
            problems.append(f"{where} {k}: table is partial ({len(got)}x{len(got[0]) if got else 0} of "
                            f"{len(want)}x{len(want[0]) if want else 0} cells)")
        if source["kind"] == "list" and len(item_lines(item.get("text"))) != len(item_lines(source["text"])):
            problems.append(f"{where} {k}: list is partial ({len(item_lines(item.get('text')))} of "
                            f"{len(item_lines(source['text']))} items)")
    want = [doc.rows[i]["id"] for i in doc.expected_inherited(run)]
    got = [item.get("id") for item in unit.get("inherited") or []]
    left_out = [key for key in want if key not in got]
    if left_out:
        kinds = Counter("footnote" if doc.patterns.marker(doc.row(key)) is not None else doc.row(key)["kind"]
                        for key in left_out)
        problems.append(f"inherited context left out: {', '.join(f'{n} {k}' for k, n in sorted(kinds.items()))}")
    if [key for key in got if key not in want]:
        problems.append("an inherited row is not a parent- or chapter-level caution or a footnote of this unit")
    if not left_out and sorted(got) == sorted(want) and got != want:
        problems.append("inherited rows out of reading order")
    return problems


def numbers(group, ranges=False):
    """The numbers a reference names ('2 and 3', '3-1 through 3-4'). For pages and steps a dash is a range."""
    joins = r"\s*(?:,|&|\band\b|\bor\b|\bthrough\b|\bto\b" + (r"|[-–]" if ranges else "") + r")\s*"
    return [part.strip() for part in re.split(joins, group, flags=re.I) if part.strip()]


def number_key(value):
    return value.translate(DASHES).rstrip(".").casefold()


def heading_number(title):
    found = (re.match(r"(?i)^\s*(?:chapter|appendix|annex|section|part|§)\s*([A-Z0-9]+(?:[-–.][A-Z0-9]+)*)", title) or
             re.match(r"^\s*([A-Za-z]?\d+(?:[-–.]\d+)*[a-z]?)(?:[.):]|\s|$)", title))
    return number_key(found.group(1)) if found else None


def starts_with(text, label, value):
    pattern = r"(?im)^\s*" + label + r"\s*" + re.escape(value).replace("\\-", "[-–]") + r"(?![\w-])"
    return re.search(pattern, text) is not None


def resolve_own_heading(match, unit, doc, where, k):
    own = heading_number((unit.get("path") or [""])[-1])
    return own is not None and all(number_key(n) == own for n in numbers(match.group("n")))


def resolve_caption_in_unit(match, unit, doc, where, k):
    texts = [item.get("text") or "" for _, _, item in shown_items(unit)]
    return all(any(starts_with(text, r"tables?", n) for text in texts) for n in numbers(match.group("n")))


def resolve_caption_on_pages(match, unit, doc, where, k):
    texts = [doc.rows[i]["text"] for page in unit.get("pages") or [] for i in doc.on_page.get(page, ())]
    return all(any(starts_with(text, r"fig(?:ure|s?\.)?", n) for text in texts) for n in numbers(match.group("n")))


def resolve_printed_page(match, unit, doc, where, k):
    printed = {str(label).casefold() for label in unit.get("printed") or [] if label is not None}
    return all(n.casefold() in printed for n in numbers(match.group("n"), ranges=True))


def resolve_step_in_unit(match, unit, doc, where, k):
    texts = [item.get("text") or "" for item in unit.get("rows") or []]
    return all(any(re.search(r"(?im)^\s*(?:step\s+)?" + re.escape(n) + r"\s*[.):]", text) for text in texts)
               for n in numbers(match.group("n"), ranges=True))


def resolve_later_row(match, unit, doc, where, k):
    """'below' / 'that follow': a row of the unit's own text (not a footnote) must come after the reference."""
    if where != "row":
        return False
    later = [doc.row(item.get("id")) for item in (unit.get("rows") or [])[k:]]
    return any(row is not None and doc.patterns.marker(row) is None for row in later)


RESOLVERS = {
    "own-heading": resolve_own_heading, "caption-in-unit": resolve_caption_in_unit,
    "caption-on-pages": resolve_caption_on_pages, "printed-page": resolve_printed_page,
    "step-in-unit": resolve_step_in_unit, "later-row": resolve_later_row,
    "never": lambda match, unit, doc, where, k: False,
}


def gate_stands_alone(unit, doc):
    problems = []
    for where, k, item in shown_items(unit):
        text = row_text(item)
        for name, regex, resolve in doc.patterns.xrefs:
            for match in regex.finditer(text):
                if not RESOLVERS[resolve](match, unit, doc, where, k):
                    message = f"{where} {k}: cross-reference {short(match.group(0), 40)!r} ({name}) points outside the unit"
                    if message not in problems:
                        problems.append(message)
    return problems


def gate_current(unit, doc):
    problems = []
    rows = [doc.row(item.get("id")) for item in unit.get("rows") or []]
    rows = [row for row in rows if row]
    bad = Counter(row["label"] for row in rows if row["label"] not in PASSING_LABELS)
    for label, count in sorted(bad.items()):
        problems.append(f"{count} row(s) labelled {label!r} by the overlap map (cards need current or only-source)")
    if unit.get("label") not in PASSING_LABELS:
        problems.append(f"card label {unit.get('label')!r} is not current or only-source")
    if rows and unit.get("label") != unit_label(rows):
        problems.append("card label differs from the overlap map")
    for where, k, item in shown_items(unit):
        source = doc.row(item.get("id"))
        if source is None:
            continue
        if source["ocr"]:
            problems.append(f"{where} {k} is OCR text")
        if where == "inherited row" and source["label"] in ("historic", "older-guidance"):
            problems.append(f"inherited row {k} is labelled {source['label']!r}")
    stale = sorted(set(doc.entry.get("flags", [])) & STALE_FLAGS)
    if stale:
        problems.append(f"the register marks the source {', '.join(stale)}")
    for subject in doc.entry.get("subjects", []):
        if (subject.get("outdated") or {}).get("evidence"):
            problems.append(f"the register marks the source outdated for {subject.get('area')}")
    return problems


def gate_audience(unit, doc):
    problems = []
    audience = doc.entry.get("audience")
    areas = {subject.get("area") for subject in doc.entry.get("subjects", [])}
    if unit.get("audience") != audience:
        problems.append("card audience differs from the register")
    if not areas:
        problems.append("the register lists no subject areas, so medical or not is unknown")
    if audience is None:
        problems.append("the register states no audience")
    elif audience == "clinician":
        problems.append("the source is written for clinicians")
    medical = sorted(areas & MEDICAL)
    if medical and audience != "lay":
        problems.append(f"medical source ({', '.join(medical)}) written for {audience!r}, not the public")
    return problems


def gate_rights(unit, doc):
    problems = []
    rights = doc.entry.get("rights")
    if unit.get("rights") != rights:
        problems.append("card rights differ from the register")
    if not isinstance(rights, dict):
        problems.append("the register records no redistribution rights for this source")
    else:
        if not str(rights.get("basis") or "").strip():
            problems.append("the register records no rights basis")
        if not str(rights.get("attribution") or "").strip():
            problems.append("the register records no attribution")
        third = rights.get("thirdParty")
        if not isinstance(third, list):
            problems.append("third-party material is not recorded (thirdParty must be a list, empty if none)")
        else:
            text = text_key("\n".join(row_text(item) for _, _, item in shown_items(unit)))
            for n, item in enumerate(third, 1):
                if not isinstance(item, dict) or not str(item.get("kind") or "").strip():
                    problems.append(f"third-party element {n} has no kind, so it cannot be located")
                    continue
                kind = item["kind"].casefold()
                if kind in NOT_TEXT:
                    continue                     # cards carry text only; an image credit never reaches a card
                pages, path, anchor = item.get("pages"), item.get("path"), item.get("text")
                if not pages and not path and not anchor:
                    problems.append(f"third-party {kind} {n} has no pages, heading path or text to locate it")
                    continue
                if pages and set(pages) & set(unit.get("pages") or []):
                    problems.append(f"third-party {kind} {n} is on page(s) of this unit")
                if path and (unit.get("path") or [])[:len(path)] == list(path):
                    problems.append(f"third-party {kind} {n} covers this section")
                if anchor and text_key(anchor) and text_key(anchor) in text:
                    problems.append(f"third-party {kind} {n} is quoted in this unit")
    flags = sorted(set(doc.entry.get("flags", [])) & RIGHTS_FLAGS)
    if flags:
        problems.append(f"the register flags the rights as unresolved: {', '.join(flags)}")
    return problems


CHECKS = {
    "Verbatim": gate_verbatim, "Parse check": gate_parse, "Whole": gate_whole, "Stands alone": gate_stands_alone,
    "Current": gate_current, "Audience": gate_audience, "Rights": gate_rights,
}


def check_unit(unit, doc):
    """{gate: [reasons]} for every gate that fails. Empty: the unit may become a card."""
    failed = {}
    for gate in GATES:
        try:
            reasons = CHECKS[gate](unit, doc)
        except Exception as error:      # a gate that cannot decide rejects (fail closed)
            reasons = [f"gate error: {type(error).__name__}: {error}"]
        if reasons:
            failed[gate] = reasons
    return failed


# ---------------------------------------------------------------------------------------------------------------
# Build

class Inputs:
    """The accepted section tree, overlap map, register and phone plan, validated as the library pack does."""

    def __init__(self, kit, tree, overlap, register, plan=None, patterns=PATTERNS):
        self.kit, self.tree_file = Path(kit), Path(tree)
        self.plan_file = Path(plan) if plan else self.kit / "phone-plan.json"
        self.overlap_file, self.register_file, self.patterns_file = Path(overlap), Path(register), Path(patterns)
        self.tree = pack.read_json(self.tree_file)
        self.labels = pack.read_json(self.overlap_file)
        pack.accepted_inputs(self.tree, self.labels)
        self.register = pack.read_json(self.register_file)
        self.sources = pack.by_digest(self.register)
        self.groups, self.related = pack.overlap_relations(self.labels)
        self.patterns = Patterns.load(self.patterns_file)
        plan_items = pack.read_json(self.plan_file)["items"]
        self.pc = {(item["phone"], item["sha256"]): item["pc"] for item in plan_items}
        self.documents = sorted(self.tree["documents"], key=lambda data: data["doc"])

    def fingerprints(self):
        return {name: pack.file_digest(path) for name, path in (
            ("tree", self.tree_file), ("overlap", self.overlap_file), ("register", self.register_file),
            ("plan", self.plan_file), ("patterns", self.patterns_file))}

    def entry(self, data):
        return pack.source_entry(self.sources, data["doc"], data["sha256"])

    def open(self, data, entry=None):
        name, sha256 = data["doc"], data["sha256"]
        tree_path, _ = pack.section_file(self.tree_file, data)
        entry = entry or self.entry(data)
        rows = list(pack.checked_sections(tree_path, name, sha256, entry, self.labels["sections"],
                                          self.groups, self.related))
        if (name, sha256) not in self.pc:
            raise ValueError(f"{name}: not in the phone plan, so its PDF cannot be found")
        pdf = self.kit / pack.contained(self.kit, self.pc[name, sha256])
        return Doc(name, sha256, entry, rows, pdf, self.patterns)


def selected(entry, subjects, audiences):
    areas = {subject.get("area") for subject in entry.get("subjects", [])}
    return (not subjects or areas & set(subjects)) and (not audiences or entry.get("audience") in audiences)


def reject_line(unit, gate, reasons, doc_name):
    return {"card": unit["id"] if unit else None, "doc": doc_name, "path": unit["path"] if unit else None,
            "pages": unit["pages"] if unit else None, "gate": gate, "reasons": reasons}


def write_json(path, value):
    pack.replace_file(Path(path), lambda stream: stream.write(
        (json.dumps(value, ensure_ascii=False, indent=1) + "\n").encode("utf-8")))


def build(args, log=print):
    inputs = Inputs(args.kit, args.tree, args.overlap, args.register, args.plan, args.patterns)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rejects, page_only, cards = [], [], []
    per_gate, first_gate = Counter(), Counter()
    units_total = 0
    for data in inputs.documents:
        name = data["doc"]
        try:
            entry = inputs.entry(data)
            if not selected(entry, args.subject, args.audience):
                continue
            doc = inputs.open(data, entry)
        except (ValueError, KeyError, TypeError, OSError) as error:
            rejects.append(reject_line(None, "Input", [f"{type(error).__name__}: {error}"], name))
            per_gate["Input"] += 1
            log(f"REJECT {name}: {error}")
            continue
        try:
            passed = 0
            units = [build_unit(doc, run) for run in doc.runs]
            for unit in units:
                failed = check_unit(unit, doc)
                if failed:
                    for gate, reasons in failed.items():
                        rejects.append(reject_line(unit, gate, reasons, name))
                        per_gate[gate] += 1
                    first_gate[next(gate for gate in GATES if gate in failed)] += 1
                else:
                    write_json(out / f"{unit['id']}.json", unit)
                    cards.append(unit["id"])
                    passed += 1
            units_total += len(units)
            failures = doc.parse_problems()
            if failures:
                page_only.append({"doc": name, "sha256": doc.sha256, "problems": len(failures),
                                  "first": failures[:5]})
            log(f"{name}: {len(units)} units, {passed} cards")
        finally:
            doc.close()
    produced = set(cards)
    for stale in out.iterdir():
        if CARD_FILE.fullmatch(stale.name) and stale.stem not in produced:
            stale.unlink()
    engine = "unavailable"
    try:
        engine = PdfText.engine()
    except ImportError:
        pass
    summary = {"schemaVersion": 1, "inputs": inputs.fingerprints(), "parse_engine": engine,
               "filters": {"subject": args.subject or [], "audience": args.audience or []},
               "units": units_total, "cards": sorted(cards),
               "rejected_units_by_gate": dict(per_gate), "rejected_units_by_first_gate": dict(first_gate),
               "page_only_documents": [row["doc"] for row in page_only]}
    write_json(out / "manifest.json", summary)
    pack.replace_file(Path(args.rejects), lambda stream: stream.write(
        b"".join((json.dumps(row, ensure_ascii=False) + "\n").encode("utf-8") for row in rejects)))
    write_json(args.page_only, page_only)
    log(f"{units_total} units, {len(cards)} cards; rejected by gate: {dict(per_gate)}; "
        f"page-only documents: {len(page_only)}")
    return summary


# ---------------------------------------------------------------------------------------------------------------
# Readiness: what the pilot still lacks, read from the inputs (nothing is changed)

def readiness(args, log=print):
    register = pack.read_json(Path(args.register))["entries"]
    plan_file = Path(args.plan) if args.plan else Path(args.kit) / "phone-plan.json"
    plan = pack.read_json(plan_file)["items"] if plan_file.is_file() else []
    phone = {item["sha256"]: item["phone"] for item in plan}
    tree = pack.read_json(Path(args.tree)) if args.tree and Path(args.tree).is_file() else None
    labels = pack.read_json(Path(args.overlap)) if args.overlap and Path(args.overlap).is_file() else None
    tree_ok = bool(tree and tree.get("accepted") is True and tree.get("schemaVersion") == 0)
    map_ok = bool(labels and labels.get("mode") == "map" and labels.get("preview") is False)
    in_tree = {(d["doc"], d["sha256"]) for d in tree["documents"]} if tree_ok else set()
    labelled = {(s["doc"], s["sha256"]) for s in labels["sections"].values()} if map_ok else set()
    rows = []
    for entry in register:
        if not selected(entry, args.subject, args.audience):
            continue
        name = phone.get(entry.get("sha256"))
        docling = Path(args.docling) / Path(name).stem if name and args.docling else None
        rights = entry.get("rights")
        rows.append({
            "id": entry["id"], "doc": name, "audience": entry.get("audience"),
            "phone_plan": bool(name),
            "docling_json": bool(docling and docling.is_dir() and any(docling.glob("p*.json"))),
            "accepted_tree": (name, entry.get("sha256")) in in_tree,
            "overlap_labels": (name, entry.get("sha256")) in labelled,
            "rights": isinstance(rights, dict) and all(str(rights.get(k) or "").strip() for k in ("basis", "attribution"))
                      and isinstance(rights.get("thirdParty"), list),
            "licence_text": entry.get("licence"),
        })
    report = {"tree_present": tree is not None, "tree_accepted": tree_ok,
              "overlap_present": labels is not None, "overlap_full_map": map_ok, "documents": rows}
    log(json.dumps(report, indent=1, ensure_ascii=False))
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("build", "readiness"):
        run = sub.add_parser(command)
        run.add_argument("--kit", type=Path, default=ROOT / "tools" / "kit")
        run.add_argument("--plan", type=Path)
        run.add_argument("--register", type=Path, default=ROOT / "tools" / "kit" / "sources.json")
        run.add_argument("--subject", action="append", help="only documents with this register subject area")
        run.add_argument("--audience", action="append", help="only documents with this register audience")
        run.add_argument("--tree", type=Path, required=command == "build",
                         help="index of the accepted per-PDF section files (tools/library/pack.py format)")
        run.add_argument("--overlap", type=Path, required=command == "build", help="the full overlap map")
    build_parser = sub.choices["build"]
    build_parser.add_argument("--patterns", type=Path, default=PATTERNS)
    build_parser.add_argument("--out", type=Path, default=OUT)
    build_parser.add_argument("--rejects", type=Path, default=REJECTS)
    build_parser.add_argument("--page-only", type=Path, default=PAGE_ONLY)
    sub.choices["readiness"].add_argument("--docling", type=Path,
                                          default=ROOT / "tools" / "library" / "out" / "docling")
    args = parser.parse_args(argv)
    try:
        if args.command == "readiness":
            readiness(args)
        else:
            build(args)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Source cards: {type(error).__name__}: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
