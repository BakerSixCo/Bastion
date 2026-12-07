"""Source cards (docs/source-cards-design.md, task source-cards-1): publisher units copied whole, behind code gates.

A source card is one publisher unit: every section row of one document with the same heading path, consecutive in
reading order, copied from the accepted section tree word for word. It also carries its inherited context: every
warning-kind row, and every caution, prohibition, contraindication, age limit or prerequisite row, stated at its
parent or chapter level, plus its footnotes. This code never writes, shortens or rewords source text; the only field
it leaves for words of ours is `asks`, which stays empty here.

Two inputs, the same units and gates: PDF documents (the accepted section tree and overlap map that
tools/library/pack.py reads, with the kit register) and publisher HTML pages (tools/library/html_tree.py's rows for
each snapshot in the lay-source register, tools/knowledge/source-pilot/register.json).

Seven gates, all code, all fail closed. A unit becomes a card only when every gate passes; every failure is logged
with its reason:

    Verbatim      every row equals the tree export (PDF) or html_tree's rows for the snapshot (HTML); the source
                  file's SHA-256 equals the register's; the title is the whole heading path; the document,
                  publisher, edition and the phone's fields (subjects, audienceStated, retrieved, lastReviewed,
                  recheckBy) are the register's
    Parse check   PDF: the text, reading order and table cells agree with PDFium's text layer (see below); a unit
                  that shows a table is not carded until phase 2 (a cell moved together with its box agrees with the
                  text layer). HTML: html_tree's two-parser check passes for that exact SHA-256, in its report and
                  when run again here, and gives the same rows, every field (text, cells, list items). A document
                  that fails is listed for page-only display and gives no cards
    Whole         no row of the section missing, extra or out of order; tables and lists complete; the inherited
                  context and footnotes present, with the ancestors' lead rows (the text between an ancestor heading
                  and its first subsection) that hold html_tree's safety and qualifier vocabulary. HTML: no image or
                  embedded media that html_tree skipped in the section or in a section the unit inherits rows from
                  (the card cannot show it); an image with alt="" (WCAG H67) is counted, not failed; no second
                  publisher section with the same heading path as the unit or one of its ancestors
    Stands alone  no cross-reference whose target is outside the unit, and the first row does not open with a
                  reference whose antecedent is not in the card ("These symptoms...", "It is red...", "As
                  described..."); patterns and the documented exceptions are data: source-card-patterns.json. Not
                  a stub ("Also called: ..."), and not a lead-in alone (its last row ends with a colon or introduces
                  "these steps", and it has no list or table). HTML: not only link titles, nor links with fewer than
                  8 other words and no list, table or safety word (html_tree's link notes); no in-page link (#id)
                  whose target is not the unit's own section; every footnote mark html_tree noted has its footnote
                  among the inherited rows
    Current       PDF: overlap label current or only-source. HTML (no overlap map): the register's recheckBy is later
                  than the build date and at most 12 months after retrieved. Both: no OCR row; no register flag (the
                  allow-list is empty); the register scope is the default scope (any other scope is not carded); no
                  subject marked outdated
    Audience      a medical unit only from a lay source; nothing from clinician sources; others carry their audience
                  label. Medical per unit: in a document with a medical subject area (the MEDICAL set of
                  tools/kit/test_kit.py), a unit is medical when its heading path, rows or inherited rows match a
                  medical term (data: source-card-medical-terms.json), or when the document lists no area, every
                  area it lists is medical, or the unit has no readable heading path (fail-safe). In a document
                  that is not lay, every unit of a top-level chapter that holds a medical unit is medical. Units of
                  documents without a medical area are not medical
    Rights        the register records rights {basis, attribution, thirdParty: [{kind, pages|path|text}]}, nothing
                  third-party is in the unit or on a page or in a section of a row it inherits, no register flag,
                  and the scope does not say the entry is not carded

Parse check, independent text layer: Docling's default PDF backend (docling 2.150.1) takes its words from
docling-parse, IBM's own C++ parser; TableFormer's cells are matched to those words. The check reads the PDF again
with PDFium (pypdfium2, pinned in tools/requirements.txt), a separate code base, and compares character by character
inside each row's page boxes and each table cell's box. Both read the same text layer, so a PDF whose text layer is
itself wrong (glyphs that do not match their Unicode) passes both; that needs the page image. HTML pages are checked
by html_tree itself (lxml against CPython's html.parser), run again on the snapshot at build time.

    tools\\.venv-docling\\Scripts\\python -I tools/knowledge/source_cards.py build --kit tools/kit \\
        --tree tools/library/out/accepted-tree/manifest.json --overlap tools/library/out/overlap.json \\
        --register tools/kit/sources.json [--subject first-aid --audience lay]
    tools\\.venv-docling\\Scripts\\python -I tools/knowledge/source_cards.py build \\
        --html-register tools/knowledge/source-pilot/register.json --html-rows tools/library/out/html
    tools\\.venv-docling\\Scripts\\python -I tools/knowledge/source_cards.py readiness --kit tools/kit \\
        --register tools/kit/sources.json --subject first-aid --audience lay
    tools\\.venv-docling\\Scripts\\python -I tools/knowledge/source_cards.py medical-sample --register \\
        tools/kit/sources.json --kit tools/kit --docling tools/library/out/docling --subject first-aid

tools/.venv-docling has both pypdfium2 (PDF parse check) and lxml (html_tree's first parser); tools/.venv has only
pypdfium2. Output: tools/knowledge/source-cards/<id>.json (one per passing unit; --out holds exactly this run's cards)
and manifest.json; source-cards-rejects.jsonl (one line per unit and failed gate); source-cards-page-only.json.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter, OrderedDict, defaultdict
import datetime
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import re
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PATTERNS = HERE / "source-card-patterns.json"
MEDICAL_TERMS = HERE / "source-card-medical-terms.json"
HTML_TREE = ROOT / "tools" / "library" / "html_tree.py"
OUT = HERE / "source-cards"
REJECTS = HERE / "source-cards-rejects.jsonl"
PAGE_ONLY = HERE / "source-cards-page-only.json"

GATES = ("Verbatim", "Parse check", "Whole", "Stands alone", "Current", "Audience", "Rights")
PASSING_LABELS = ("current", "only-source")
# Order of precedence when a unit mixes labels: the most restrictive one names the unit.
LABEL_ORDER = ("historic", "older-guidance", "see-also", "only-source", "current")
# Register flags a card source may carry. Empty: any flag (stale, rights unconfirmed, conflicts with a newer source,
# outdated medical sections, an indirect rights policy, or one not seen before) keeps every unit of the entry off
# the card list until the flag is resolved in the register or added here by a documented decision.
ALLOWED_FLAGS = frozenset()
# Third-party kinds whose content never reaches a text card (an image's credit line, an embedded or linked video,
# the article behind a link). Every other kind must be located by pages, heading path or exact text.
NOT_TEXT = frozenset({"image", "figure", "photo", "photograph", "logo", "illustration", "drawing", "map", "chart",
                      "video", "audio", "embed", "media", "link"})
CARD_FILE = re.compile(r"[0-9a-f]{24}\.json\Z")
# html_tree's notes for what it skipped in the main content: "image skipped" (every <img>; only an empty alt marks
# it "decorative") and "embedded iframe|video|audio|object|embed|svg|canvas skipped". A section with one may carry
# its steps in the graphic (e.g. tourniquet steps drawn, not written).
MEDIA_NOTE = re.compile(r"(?:image|embedded \w+) skipped\Z")
# Parse check: PDF tables wait for phase 2 (review round 3, finding 7).
PDF_TABLE = "a PDF table is not carded until phase 2"
# Running heads and feet: the bands tools/library/headings.py also leaves out (top 7.5%, bottom 8.5% of the page).
TOP_BAND, BOTTOM_BAND = 0.075, 0.085
TOLERANCE = 0.5      # pt: a character belongs to a box when its centre is inside the box, within this margin
COLUMN_GAP = 1.0     # x the font size: a wider gap inside one cell's line is a column gutter


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module          # dataclasses look their module up while the file runs
    try:
        spec.loader.exec_module(module)
    except BaseException:
        del sys.modules[name]
        raise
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
    def __init__(self, data, terms):
        if data.get("schemaVersion") != 1 or terms.get("schemaVersion") != 1:
            raise ValueError("source-card patterns or medical terms: unknown schema version")
        self.xrefs = [(item["id"], compiled(item), item["resolve"]) for item in data["crossReferences"]]
        unknown = {resolve for _, _, resolve in self.xrefs} - RESOLVERS.keys()
        if unknown:
            raise ValueError(f"source-card patterns: unknown resolve rule(s) {sorted(unknown)}")
        self.inherit = [(item["id"], compiled(item)) for item in data["inheritedContext"]]
        self.footnote_start = compiled(data["footnoteStart"])
        self.footnote_marker = compiled(data["footnoteMarker"])
        self.not_carded = [(item["id"], compiled(item)) for item in data["notCardedScope"]]
        self.default_scope = data["defaultScope"]["text"]
        self.openings = [(item["id"], compiled(item), item["resolve"]) for item in data["openingReferences"]]
        unknown = {resolve for _, _, resolve in self.openings} - OPENING_RESOLVERS.keys()
        if unknown:
            raise ValueError(f"source-card patterns: unknown opening rule(s) {sorted(unknown)}")
        self.opening_nouns = {kind: frozenset(data["openingNouns"][kind]) for kind in ("document", "forward")}
        self.stubs = [(item["id"], compiled(item)) for item in data["stubSections"]["patterns"]]
        self.lead_in = compiled(data["leadIn"])
        self.thin_links_words = data["thinLinks"]["minWords"]
        if not (isinstance(self.thin_links_words, int) and self.thin_links_words > 0):
            raise ValueError("source-card patterns: thinLinks.minWords must be a positive whole number")
        self.medical = [(item["id"], compiled(item)) for item in terms["terms"]]
        if not self.medical:
            raise ValueError("medical terms: the list is empty")

    @classmethod
    def load(cls, path=PATTERNS, terms=MEDICAL_TERMS):
        return cls(json.loads(Path(path).read_text(encoding="utf-8")),
                   json.loads(Path(terms).read_text(encoding="utf-8")))

    def inherits(self, text):
        return [name for name, regex in self.inherit if regex.search(text)]

    def medical_terms(self, text):
        """Ids of the medical terms in the text, also with words joined across a line-end hyphen (conservative:
        either spelling counts)."""
        text = unicodedata.normalize("NFKC", text).replace("­", "")
        joined = HYPHEN_BREAK.sub("", text)
        return [name for name, regex in self.medical if regex.search(text) or regex.search(joined)]

    def scope_problem(self, scope):
        """Why the register scope keeps the entry off the card list, or None."""
        if not isinstance(scope, str) or not scope.strip():
            return "the register scope is missing or empty, so what may be carded is unknown"
        hits = [name for name, regex in self.not_carded if regex.search(scope)]
        if hits:
            return f"the register scope says the entry is not carded ({', '.join(hits)})"
        if scope != self.default_scope:
            return (f"the register scope is not the default scope, so the part it limits cards to is not checked by "
                    f"code: not carded ({short(scope, 70)!r})")
        return None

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


def pdfium_char(code):
    """One PDFium character code as text. PDFium reports a hyphen it found at a line end (a soft hyphen in the
    content stream) as code 2; it is shown as "-", which text_key then treats like any line-end hyphen."""
    if code == 2:
        return "-"
    return chr(code) if 0 < code < 0x110000 else ""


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
                char = pdfium_char(self._raw.FPDFText_GetUnicode(text.raw, i))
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

class HtmlSource:
    """What the HTML parse check needs: html_tree (or why it cannot be loaded), the register folder, the snapshot
    folder, and html_tree's stored report entry for this snapshot."""

    def __init__(self, tree, register_dir, files_dir, report, error=None):
        self.tree, self.register_dir, self.files_dir, self.report, self.error = (
            tree, Path(register_dir), Path(files_dir), report, error)
        self._fresh = None

    def fresh(self, entry):
        """html_tree run again on the snapshot now (once per document): (result, rows), or raises."""
        if self._fresh is None:
            try:
                self._fresh = ("ok", self.tree.page(entry, self.register_dir, self.files_dir))
            except Exception as error:      # kept, so every gate that asks sees the same failure
                self._fresh = ("error", error)
        kind, value = self._fresh
        if kind == "error":
            raise value
        return value


def section_notes(doc, path, kind=None):
    """html_tree's notes for the section at this heading path (a fresh run on the snapshot), only those whose
    "note" is `kind` when given. Raises when html_tree cannot say."""
    source = doc.html
    if source is None or source.tree is None:
        raise ValueError(f"html_tree is not available: {source.error if source else 'no HTML context'}")
    result, _ = source.fresh(doc.entry)
    if result.get("status") != "passed":
        raise ValueError(f"html_tree did not pass the snapshot: {result.get('reason')}")
    return [note for note in result.get("notes") or [] if note.get("path") == list(path)
            and (kind is None or note.get("note") == kind)]


def media_notes(doc, path):
    """html_tree's notes for images, video, audio, iframes, objects, embeds or canvases it skipped in the section at
    this heading path. Raises when html_tree cannot say."""
    return [note for note in section_notes(doc, path) if MEDIA_NOTE.match(str(note.get("note") or ""))]


def decorative(note):
    """An image html_tree says the page marks as decorative: alt="" only (WCAG H67). Role presentation or none and
    aria-hidden only hide an image from assistive technology; it stays on screen, so with alt text it is content."""
    return note.get("note") == "image skipped" and note.get("decorative") == 'alt=""' and note.get("alt") == ""


def unit_paths(unit):
    """The unit's own heading path, then each inherited row's, once each."""
    paths = [tuple(unit.get("path") or [])] + [tuple(item.get("path") or []) for item in unit.get("inherited") or []]
    return list(dict.fromkeys(paths))


def decorative_images(unit, doc):
    """How many images in the unit's sections the page marks as decorative (recorded on the card; they do not fail
    Whole). None when html_tree cannot say."""
    try:
        return sum(decorative(note) for path in unit_paths(unit) for note in media_notes(doc, path))
    except Exception:
        return None


class Doc:
    """One source document: its section rows, register entry and source file (a PDF, or an HTML snapshot)."""

    def __init__(self, name, sha256, entry, rows, pdf, patterns, layer=None, fmt="pdf", html=None, date=None):
        self.name, self.sha256, self.entry, self.rows, self.pdf, self.patterns = name, sha256, entry, rows, pdf, patterns
        self.format, self.html, self.date = fmt, html, date or datetime.date.today()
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
        # Each heading path's lead rows: its first run, when no row of a subsection comes before it (the text between
        # the heading and its first subsection).
        self.lead, seen, below = {}, set(), set()
        for run in self.runs:
            path = tuple(rows[run[0]]["path"])
            if path and path not in seen and path not in below:
                self.lead[path] = list(run)
            seen.add(path)
            below.update(path[:depth] for depth in range(1, len(path)))
        self._layer, self._layer_error, self._digest, self._parse = layer, None, None, None
        self._chapters = None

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

    def lead_rows(self, path):
        """The lead rows of every ancestor of this heading path, in reading order."""
        path = tuple(path)
        return [i for depth in range(1, len(path)) for i in self.lead.get(path[:depth], ())]

    def lead_problem(self, path):
        """Why the ancestors' lead rows cannot be chosen (html_tree's vocabulary cannot be loaded), or None."""
        if not self.lead_rows(path):
            return None
        try:
            safety_regex()
        except Exception as error:
            return (f"cannot tell which of the parent sections' lead rows hold safety or qualifier words "
                    f"(html_tree's vocabulary: {type(error).__name__}: {error})")
        return None

    def expected_inherited(self, positions):
        """Parent- and chapter-level rows the unit carries (cautions and warnings anywhere in an ancestor section,
        and an ancestor's lead rows that hold html_tree's safety or qualifier vocabulary), then the footnotes its
        text marks, in reading order."""
        path = tuple(self.rows[positions[0]]["path"])
        own = set(positions)
        chosen = {i for depth in range(1, len(path)) for i in self.by_path.get(path[:depth], ())
                  if i in self.inheritable}
        try:
            safety = safety_regex()
            chosen.update(i for i in self.lead_rows(path) if safety.search(row_text(self.rows[i])))
        except Exception:                # cannot tell: every lead row is expected, and Whole rejects (lead_problem)
            chosen.update(self.lead_rows(path))
        shown = "\n".join(row_text(self.rows[i]) for i in sorted(own | chosen))
        pages = {page for i in positions for page in self.rows[i]["pages"]}
        for page in pages:
            for i, mark in self.footnotes.get(page, ()):
                if i not in own and (mark == "" or mark_in(mark, shown)):
                    chosen.add(i)
        return sorted(chosen - own)

    def medical_chapters(self):
        """{top-level heading: (title of its first unit that holds a medical term, that term)}, from the tree rows of
        each unit and of the rows it inherits."""
        if self._chapters is None:
            self._chapters = {}
            for run in self.runs:
                path = self.rows[run[0]]["path"]
                if not readable_path(path) or path[0] in self._chapters:
                    continue
                texts = list(path)
                for i in list(run) + self.expected_inherited(run):
                    texts += list(self.rows[i]["path"]) + [row_text(self.rows[i])]
                terms = self.patterns.medical_terms("\n".join(texts))
                if terms:
                    self._chapters[path[0]] = (card_title(path), terms[0])
        return self._chapters

    def close(self):
        if self._layer is not None:
            self._layer.close()
            self._layer = None


def html_parse_document(doc):
    """html_tree's two-parser check for this exact snapshot: its stored report must say passed with no
    differences, and running it again on the snapshot now must pass and give the same rows."""
    source = doc.html
    if source is None or source.tree is None:
        return [f"html_tree is not available: {source.error if source else 'no HTML context'}"]
    problems = []
    report = source.report
    if not isinstance(report, dict):
        problems.append("html_tree's report has no result for this snapshot's SHA-256")
    elif report.get("status") != "passed" or report.get("differences"):
        problems.append(f"html_tree's report says {report.get('status')!r}: {report.get('reason') or 'differences'}")
    try:
        result, rows = source.fresh(doc.entry)
    except Exception as error:          # an extraction that cannot finish fails this page (fail closed)
        return problems + [f"html_tree failed on the snapshot: {type(error).__name__}: {error}"]
    if result.get("status") != "passed" or not rows:
        first = (result.get("differences") or [None])[0]
        problems.append(f"html_tree's two-parser check fails now: {result.get('reason')}"
                        + (f" (first difference: {short(json.dumps(first, ensure_ascii=False), 120)})" if first else ""))
        return problems
    fresh = [pack.section_id(row) for row in rows]
    stored = [row["id"] for row in doc.rows]
    if fresh != stored:
        at = next((k for k, (a, b) in enumerate(zip(fresh, stored)) if a != b), min(len(fresh), len(stored)))
        problems.append(f"the stored html_tree rows differ from a fresh extraction of the snapshot "
                        f"({len(stored)} stored, {len(fresh)} fresh; first difference at row {at + 1})")
        return problems
    # The id hashes the text but not the table cells or list items the card shows: every field is compared.
    for k, (row, kept) in enumerate(zip(rows, doc.rows), 1):
        row = json.loads(json.dumps(row))
        fields = sorted(name for name in set(row) | (set(kept) - DERIVED_FIELDS) if row.get(name) != kept.get(name))
        if fields:
            problems.append(f"stored html_tree row {k} differs from a fresh extraction of the snapshot in "
                            f"{', '.join(fields)}")
            break
    return problems


# Fields pack.checked_sections and HtmlInputs add to each stored row (not html_tree's).
DERIVED_FIELDS = frozenset({"id", "header", "label", "title", "edition", "audience", "overlap_group", "see_also"})


def parse_document(doc):
    if doc.format == "html":
        return html_parse_document(doc)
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
    unit = {
        "id": hashlib.sha256(pack.json_bytes({"doc": doc.name, "sha256": doc.sha256, "rows": ids})).hexdigest()[:24],
        "doc": doc.name, "sha256": doc.sha256, "format": doc.format, "url": entry.get("url"),
        "title": card_title(rows[0]["path"]), "document": entry.get("title"), "publisher": entry.get("publisher"),
        "edition": rows[0]["edition"], "audience": entry.get("audience"), "rights": entry.get("rights"),
        **phone_fields(entry),
        "path": list(rows[0]["path"]), "pages": pages, "printed": printed,
        "boxes": [box for row in rows for box in row["boxes"]],
        "words": words(rows) + words(inherited),
        "inherited": [card_row(row, inherited=True) for row in inherited],
        "rows": [card_row(row) for row in rows],
        "label": unit_label(rows),
        "see_also": sorted({key for row in rows for key in row["see_also"]} - own),
        "asks": [],
    }
    unit["medical"], unit["medical_terms"] = medical_unit(unit, doc)
    if doc.format == "html":
        unit["decorativeImages"] = decorative_images(unit, doc)
    return unit


def card_title(path):
    """The card's title is its whole heading path, so a bare lead-in heading ("Don't:", "Steps", "What to do") is
    never shown without the sections it belongs to."""
    return " > ".join(" ".join(str(title).split()) for title in path or [])


def iso_date(value):
    """The ISO date at the start of a register date or timestamp ("2026-12-07T14:48:22Z" -> "2026-12-07"), or None."""
    try:
        return datetime.date.fromisoformat(str(value)[:10]).isoformat() if value else None
    except ValueError:
        return None


def phone_fields(entry):
    """The register facts the phone's source list shows (android ai/SourceCards.kt): subject areas in register order,
    the audience as the publisher states it, and the retrieved, last-reviewed and recheck dates."""
    reviewed = entry.get("lastReviewed")
    return {
        "subjects": list(dict.fromkeys(subject["area"] for subject in entry.get("subjects") or []
                                       if isinstance(subject, dict) and isinstance(subject.get("area"), str))),
        "audienceStated": entry.get("audienceStated"),
        "retrieved": iso_date(entry.get("retrieved")),
        "lastReviewed": iso_date(reviewed.get("date")) if isinstance(reviewed, dict) else None,
        "recheckBy": iso_date(entry.get("recheckBy")),
    }


def readable_path(path):
    return isinstance(path, list) and bool(path) and all(isinstance(t, str) and t.strip() for t in path)


def subject_areas(entry):
    areas = {subject.get("area") for subject in entry.get("subjects") or [] if isinstance(subject, dict)}
    areas.discard(None)
    return areas


def medical_unit(unit, doc):
    """(medical, why). In a document with a MEDICAL subject area, a unit is medical when its heading path, its rows
    or its inherited rows contain a medical term; both the card's text and the tree's text for each row id are read
    (conservative: either one counts). Fail-safe: no subject areas, every subject area medical (a medical manual:
    the 12-07 audit read about 45 of the 72 units the terms cleared in two such manuals as medical), or no readable
    heading path, counts as medical. In a document that is not lay, every unit of a top-level chapter (the first
    heading of its path) that holds a medical unit is medical too (review round 3: a chapter on casualty care has
    units whose own words name no medical term). Units of documents with only non-medical areas are never
    medical."""
    areas = subject_areas(doc.entry)
    if not areas:
        return True, ["(the register lists no subject areas)"]
    if not areas & MEDICAL:
        return False, []
    if areas <= MEDICAL:
        return True, ["(every subject area of the document is medical)"]
    path = unit.get("path")
    if not readable_path(path):
        return True, ["(no readable heading path)"]
    texts = list(path)
    for _, _, item in shown_items(unit):
        texts.append(row_text(item))
        source = doc.row(item.get("id"))
        if source is not None:
            texts += list(source["path"]) + [row_text(source)]
    terms = doc.patterns.medical_terms("\n".join(texts))
    if terms:
        return True, terms
    if doc.entry.get("audience") != "lay":
        found = doc.medical_chapters().get(path[0])
        if found:
            return True, [f"(chapter {path[0]!r} holds a medical unit: {found[0]!r}, {found[1]})"]
    return False, []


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
    kind = "HTML snapshot" if doc.format == "html" else "PDF"
    if not digest:
        problems.append(f"the source {kind} is missing")
    elif digest != entry.get("sha256"):
        problems.append(f"the source {kind}'s SHA-256 differs from the register")
    if not unit.get("rows"):
        problems.append("the card has no rows")
    first = doc.row((unit.get("rows") or [{}])[0].get("id"))
    # The edition string is the one pack.checked_sections derived from the register for each row.
    for field, expected in (("document", entry.get("title")), ("publisher", entry.get("publisher")),
                            ("edition", first["edition"] if first else None), ("url", entry.get("url")),
                            ("format", doc.format), *phone_fields(entry).items()):
        if unit.get(field) != expected:
            problems.append(f"{field} differs from the register")
    if unit.get("title") != card_title(first["path"] if first else unit.get("path")):
        problems.append("title is not the section's whole heading path")
    if doc.format == "html" and iso_date(entry.get("retrieved")) is None:
        # recheckBy is Current's (recheck_problem); without a retrieved date the phone cannot show the card
        problems.append("the register's retrieved is not a date, so the phone cannot show when the page was saved")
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
    if doc.format == "html":
        problems = [f"{where} {k}: not in html_tree's rows for this snapshot" for where, k, item in shown_items(unit)
                    if doc.row(item.get("id")) is None]
        failures = doc.parse_problems()
        if failures:
            problems.append(f"the page fails the parse check and is listed for page-only display "
                            f"({len(failures)} problem(s); first: {failures[0]})")
        return problems
    # Review round 3, finding 7: a cell that TableFormer put in the wrong row, with its box, agrees with PDFium's text
    # layer, so this check cannot see it. Tables wait for phase 2 (fail closed).
    tables = [f"{where} {k}" for where, k, item in shown_items(unit)
              if item.get("kind") == "table" or (doc.row(item.get("id")) or {}).get("kind") == "table"]
    problems = [f"{', '.join(tables)}: {PDF_TABLE} (a cell moved together with its box agrees with the text layer)"
                ] if tables else []
    layer, error = doc.text_layer()
    if layer is None:
        return problems + [f"no independent PDF text layer: {error}"]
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
    if lead := doc.lead_problem(path):
        problems.append(lead)
    if doc.format == "html":
        problems += media_problems(unit, doc) + repeated_path_problems(unit, doc)
    return problems


def repeated_path_problems(unit, doc):
    """HTML: two publisher sections with the same heading path (html_tree's "repeated heading path" note) at the
    unit's own path or one of its ancestors' cannot be told apart: their rows would merge into one unit, and a child
    would inherit the other section's lead. Every unit there is rejected. Fails closed when html_tree cannot say."""
    path = list(unit.get("path") or [])
    problems = []
    for depth in range(1, len(path) + 1):
        try:
            notes = section_notes(doc, path[:depth], "repeated heading path")
        except Exception as error:
            return [f"cannot tell whether two sections share this heading path: {error}"]
        if notes:
            where = "this section's" if depth == len(path) else f"the parent section {' > '.join(path[:depth])!r}'s"
            problems.append(f"another publisher section has {where} heading path, so where each ends cannot be told")
    return problems


def media_problems(unit, doc):
    """A section whose own rows or inherited rows sit beside a graphic or media html_tree skipped: the card cannot
    show it, and the text may only make sense with it. Images with alt="" (WCAG H67: decorative) are counted on the
    card instead; role presentation or none, or aria-hidden, with alt text is content. Fails closed when html_tree
    cannot say."""
    paths = unit_paths(unit)
    problems = []
    count = 0
    for path in paths:
        try:
            notes = media_notes(doc, path)
        except Exception as error:
            return [f"cannot tell whether the section relies on a graphic or media: {error}"]
        for note in notes:
            if decorative(note):
                count += 1
                continue
            what = note["note"].replace(" skipped", "")
            label = note.get("alt") or note.get("title") or note.get("label") or note.get("host")
            where = "this section" if path == paths[0] else f"inherited section {' > '.join(path)!r}"
            problems.append(f"the section relies on a graphic or media the card cannot show ({what} in {where}"
                            + (f": {short(label, 60)!r})" if label else ")"))
    if unit.get("decorativeImages") != count:
        problems.append(f"the card's decorative image count ({unit.get('decorativeImages')!r}) differs from "
                        f"html_tree's notes ({count})")
    return problems


def shown_key(text):
    """Text compared with html_tree's link notes: compatibility forms folded (a superscript mark is its digit), every
    run of white space one space."""
    return " ".join(unicodedata.normalize("NFKC", text).split())


def row_words(row):
    """What a row says, without list markers (a numbered list's "1." is not words): list item texts, or the text."""
    items = row.get("items")
    if row.get("kind") == "list" and isinstance(items, list) and items:
        return "\n".join(str(item[2]) for item in items if isinstance(item, list) and len(item) == 3)
    return row_text(row)


def source_kind(item, doc):
    return (doc.row(item.get("id")) or item).get("kind")


def thin_problems(unit, doc):
    """Review round 3, thin cards. A unit whose every own row is a stub line ("Also called: ...", data: stubSections)
    is a title block, not guidance. A unit with no list or table whose last row's last sentence is a lead-in (ends
    with a colon, or introduces "these steps", data: leadIn) has its content somewhere else."""
    rows = unit.get("rows") or []
    if not rows:
        return []
    problems = []
    texts = [row_text(doc.row(item.get("id")) or item) for item in rows]
    hits = [[name for name, regex in doc.patterns.stubs if regex.search(text)] for text in texts]
    if all(hits):
        problems.append(f"the section is only a stub ({', '.join(sorted({n for names in hits for n in names}))}), "
                        f"a title block, not guidance")
    if not {source_kind(item, doc) for item in rows} & {"list", "table"}:
        last = [line.strip() for line in texts[-1].split("\n") if line.strip()]
        sentence = re.split(r"(?<=[.!?])\s+", last[-1])[-1] if last else ""
        if doc.patterns.lead_in.search(sentence):
            problems.append(f"the section is a lead-in ({short(sentence, 50)!r}) whose content is not in the card: "
                            f"it has no list or table")
    return problems


def fragment_link_problems(unit, doc):
    """HTML: an in-page link (href="#id") in the text the card keeps must point into the unit's own section. A target
    in another section, or one html_tree cannot place under a heading, is not in the card. In an inherited section,
    a link counts when its text is in the rows the card inherits from it. An empty fragment (href="#", e.g. an
    accordion heading's toggle) names no id and no part of the page. Fails closed when html_tree cannot say."""
    own = list(unit.get("path") or [])
    problems = []
    for path in unit_paths(unit):
        try:
            notes = [note for note in section_notes(doc, path, "link") if note.get("target", "") != ""]
        except Exception as error:
            return [f"cannot tell where the section's in-page links point: {error}"]
        if list(path) != own:
            kept = shown_key("\n".join(row_text(item) for item in unit.get("inherited") or []
                                       if list(item.get("path") or []) == list(path)))
            notes = [note for note in notes if shown_key(note.get("text") or "") in kept]
        for note in notes:
            target = note.get("targetPath")
            if target == own:
                continue
            where = "this section" if list(path) == own else repr(" > ".join(path))
            to = repr(" > ".join(target)) if target else f"#{note.get('target')} (not a heading html_tree read)"
            problems.append(f"in-page link {short(note.get('text') or '', 40)!r} in {where} points to {to}, which "
                            f"is not in the card")
    return problems


def links_only_problems(unit, doc):
    """HTML: a section whose own rows hold nothing but the titles of links html_tree noted in it ("More information",
    "Resources") is not guidance; nor are links with fewer than thinLinks.minWords other words, when the section has
    no list or table and no safety or qualifier word (html_tree's SAFETY; "Call 911 now." passes). Fails closed when
    html_tree cannot say."""
    try:
        links = sorted({shown_key(note.get("text") or "") for note in section_notes(doc, unit.get("path") or [], "link")}
                       - {""}, key=len, reverse=True)
    except Exception as error:
        return [f"cannot tell whether the section is only links: {error}"]
    if not links:
        return []
    rest = []
    for item in unit.get("rows") or []:
        source = doc.row(item.get("id"))
        text = shown_key(row_words(source) if source is not None else row_text(item))
        for link in links:
            text = text.replace(link, " ")
        rest.append(text)
    if not any(ch.isalnum() for text in rest for ch in text):
        return [f"the section holds only the titles of {len(links)} link(s), not guidance"]
    rows = unit.get("rows") or []
    left = len(re.findall(r"[^\W_]+", " ".join(rest)))
    if {source_kind(item, doc) for item in rows} & {"list", "table"} or left >= doc.patterns.thin_links_words:
        return []
    try:
        safety = safety_regex()
    except Exception as error:
        return [f"cannot tell whether the short linked section holds a safety word: {type(error).__name__}: {error}"]
    if safety.search("\n".join(row_text(doc.row(item.get("id")) or item) for item in rows)):
        return []
    return [f"the section holds {len(links)} link(s) and only {left} other word(s), fewer than "
            f"{doc.patterns.thin_links_words}, with no list, table or safety word: not guidance"]


def footnote_mark_problems(unit, doc):
    """HTML: every footnote mark html_tree noted in the unit's sections (an in-page link whose text is a mark, or a
    <sup> mark whose label stands on the page; a <sup> with neither is an exponent, "m²", noted as a superscript)
    needs its footnote among the card's inherited rows, with the same mark. Fails closed when html_tree cannot say."""
    problems = []
    carried = {unicodedata.normalize("NFKC", mark) for item in unit.get("inherited") or []
               if (mark := doc.patterns.marker(doc.row(item.get("id")) or item)) is not None}
    for path in unit_paths(unit):
        try:
            notes = section_notes(doc, path, "footnote mark")
        except Exception as error:
            return [f"cannot tell whether the section has footnote marks: {error}"]
        for note in notes:
            mark = str(note.get("mark") or "")
            wanted = [part for part in re.split(r"[\[\],–-]", mark) if part] or [mark]
            if not mark or any(part not in carried for part in wanted):
                problems.append(f"footnote mark {mark!r} in "
                                + ("this section" if path == unit_paths(unit)[0] else repr(" > ".join(path)))
                                + " has no footnote text in the card")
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


def resolve_later_text(match, unit, doc, where, k):
    """A lead-in ('the following', a closing colon, a title line): what it introduces must be in the card, either
    on a later line of the same row (a list nested in the row) or in a later row of the unit's own text."""
    if re.search(r"\n\s*\S", match.string[match.end():]):
        return True
    return resolve_later_row(match, unit, doc, where, k)


RESOLVERS = {
    "own-heading": resolve_own_heading, "caption-in-unit": resolve_caption_in_unit,
    "caption-on-pages": resolve_caption_on_pages, "printed-page": resolve_printed_page,
    "step-in-unit": resolve_step_in_unit, "later-row": resolve_later_row, "later-text": resolve_later_text,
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
    problems += opening_problems(unit, doc) + thin_problems(unit, doc)
    if doc.format == "html":
        problems += (links_only_problems(unit, doc) + fragment_link_problems(unit, doc) +
                     footnote_mark_problems(unit, doc))
    return problems


# A list mark or item number before the first sentence; the first sentence (to . ! ? or : before a space, a line end).
LEAD = re.compile(r"\A[\s•·▪◦*\-–—]*(?:\(?(?:\d+|[a-z])[.)]\s+)?")
FIRST_SENTENCE = re.compile(r"(?s)\A.*?(?:[.!?:](?=\s|\Z)|(?=\n)|\Z)")


def opening_problems(unit, doc):
    """The first sentence of the unit's first row may not open with a reference whose antecedent is not in the card:
    nothing of the section comes before it. Rules and nouns are data (openingReferences, openingNouns)."""
    rows = unit.get("rows") or []
    if not rows:
        return []
    text = row_text(rows[0])
    body = text[LEAD.match(text).end():]
    found = FIRST_SENTENCE.match(body)
    sentence, after = found.group(0).strip(), body[found.end():]
    problems = []
    for name, regex, resolve in doc.patterns.openings:
        match = regex.match(sentence)
        if match and not OPENING_RESOLVERS[resolve](match, sentence, after, unit, doc):
            problems.append(f"row 1 opens with a reference ({short(match.group(0), 40)!r}, {name}) whose antecedent "
                            f"is not in the card")
    return problems


def opening_document_or_forward(match, sentence, after, unit, doc):
    """The documented rule (source-card-patterns.json, openingNouns.about): a self-reference to the source, a
    colon-ended lead-in whose content follows in the card, or 'these <forward noun> ...' as the whole row before a
    list. Anything else fails closed."""
    det = match.group("det").casefold()
    words = [word.strip("'").casefold() for word in match.group("words").split()]
    nouns = doc.patterns.opening_nouns
    rows = unit.get("rows") or []
    if det in ("this", "these") and any(word in nouns["document"] for word in words):
        return True
    if sentence.endswith(":") and (after.strip() or len(rows) > 1):
        return True
    return (det == "these" and any(word in nouns["forward"] for word in words) and not after.strip()
            and len(rows) > 1 and rows[1].get("kind") == "list")


OPENING_RESOLVERS = {
    "document-or-forward": opening_document_or_forward,
    "never": lambda match, sentence, after, unit, doc: False,
}


def flag_problems(entry):
    """Register flags not on the (empty) allow-list, and a flags field that is not a list of strings."""
    flags = entry.get("flags", [])
    if not isinstance(flags, list) or any(not isinstance(flag, str) for flag in flags):
        return ["the register's flags field is not a list of flag names"]
    blocked = sorted(set(flags) - ALLOWED_FLAGS)
    return [f"the register flags the source: {', '.join(blocked)} (no flag is on the allow-list)"] if blocked else []


def entry_scope_problem(doc):
    """HTML entries must state their scope; any entry's stated scope must not say it is not carded."""
    if "scope" not in doc.entry and doc.format != "html":
        return None
    return doc.patterns.scope_problem(doc.entry.get("scope"))


def a_year_after(day):
    try:
        return day.replace(year=day.year + 1)
    except ValueError:                   # 29 February
        return day.replace(year=day.year + 1, day=28)


def recheck_problem(entry, date):
    """Web pages have no overlap map: a page counts as current only while the register's recheckBy is later than
    the build date, and recheckBy is at most 12 months after the page was retrieved (review round 3: a far recheckBy
    would keep a page current for years)."""
    value = entry.get("recheckBy")
    try:
        due = datetime.date.fromisoformat(value)
    except (TypeError, ValueError):
        return f"the register's recheckBy {value!r} is not a date, so the page cannot be counted as current"
    retrieved = iso_date(entry.get("retrieved"))
    if retrieved is None:
        return (f"the register's retrieved {entry.get('retrieved')!r} is not a date, so how long the page counts as "
                f"current is unknown")
    saved = datetime.date.fromisoformat(retrieved)
    if not saved < due <= a_year_after(saved):
        return (f"the register's recheckBy ({due.isoformat()}) is not within 12 months after the page was retrieved "
                f"({saved.isoformat()})")
    if due <= date:
        return (f"the register's recheckBy ({due.isoformat()}) is not later than the build date ({date.isoformat()}): "
                f"the page must be checked again before it is carded")
    return None


def gate_current(unit, doc):
    problems = []
    rows = [doc.row(item.get("id")) for item in unit.get("rows") or []]
    rows = [row for row in rows if row]
    source_of_labels = "the register's recheckBy" if doc.format == "html" else "the overlap map"
    bad = Counter(str(row["label"]) for row in rows if row["label"] not in PASSING_LABELS)
    for label, count in sorted(bad.items()):
        problems.append(f"{count} row(s) labelled {label} by {source_of_labels} (cards need current or only-source)")
    if unit.get("label") not in PASSING_LABELS:
        problems.append(f"card label {unit.get('label')!r} is not current or only-source")
    if rows and unit.get("label") != unit_label(rows):
        problems.append(f"card label differs from {source_of_labels}")
    if doc.format == "html" and (late := recheck_problem(doc.entry, doc.date)):
        problems.append(late)
    for where, k, item in shown_items(unit):
        source = doc.row(item.get("id"))
        if source is None:
            continue
        if source["ocr"]:
            problems.append(f"{where} {k} is OCR text")
        if where == "inherited row" and source["label"] not in PASSING_LABELS + ("see-also",):
            problems.append(f"inherited row {k} is labelled {source['label']!r}")
    problems += flag_problems(doc.entry)
    if scope := entry_scope_problem(doc):
        problems.append(scope)
    for subject in doc.entry.get("subjects", []):
        if (subject.get("outdated") or {}).get("evidence"):
            problems.append(f"the register marks the source outdated for {subject.get('area')}")
    return problems


def gate_audience(unit, doc):
    problems = []
    audience = doc.entry.get("audience")
    if unit.get("audience") != audience:
        problems.append("card audience differs from the register")
    if audience is None:
        problems.append("the register states no audience")
    elif audience == "clinician":
        problems.append("the source is written for clinicians")
    medical, why = medical_unit(unit, doc)
    if (unit.get("medical"), unit.get("medical_terms")) != (medical, why):
        problems.append("the card's medical flag or terms differ from the medical-term check")
    if medical and audience != "lay":
        problems.append(f"medical unit ({', '.join(why)}) from a source written for {audience!r}, not the public")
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
            # Every page and heading path the card shows: its own and each inherited row's (card and tree alike).
            shown_pages = set(unit.get("pages") or [])
            shown_paths = [list(unit.get("path") or [])]
            for item in unit.get("inherited") or []:
                for source in (item, doc.row(item.get("id")) or {}):
                    shown_pages.update(page for page in source.get("pages") or [] if type(page) is int)
                    if isinstance(source.get("path"), list):
                        shown_paths.append(list(source["path"]))
            for n, item in enumerate(third, 1):
                if not isinstance(item, dict) or not isinstance(item.get("kind"), str) or not item["kind"].strip():
                    problems.append(f"third-party element {n} has no kind, so it cannot be located")
                    continue
                kind = item["kind"].casefold()
                if kind in NOT_TEXT:
                    continue                     # cards carry text only; an image credit never reaches a card
                pages, path, anchor = item.get("pages"), item.get("path"), item.get("text")
                if pages is None and path is None and anchor is None:
                    problems.append(f"third-party {kind} {n} has no pages, heading path or text to locate it")
                if pages is not None:
                    if isinstance(pages, list) and pages and all(type(p) is int and p >= 1 for p in pages):
                        if set(pages) & shown_pages:
                            problems.append(f"third-party {kind} {n} is on page(s) this card shows")
                    else:
                        problems.append(f"third-party {kind} {n}: pages is not a list of page numbers")
                if path is not None:
                    if readable_path(path):
                        if any(shown[:len(path)] == list(path) for shown in shown_paths):
                            problems.append(f"third-party {kind} {n} covers a section this card shows")
                    else:
                        problems.append(f"third-party {kind} {n}: path is not a heading path (a list of headings), "
                                        f"so the material cannot be located")
                if anchor is not None:
                    if isinstance(anchor, str) and text_key(anchor):
                        if text_key(anchor) in text:
                            problems.append(f"third-party {kind} {n} is quoted in this unit")
                    else:
                        problems.append(f"third-party {kind} {n}: text is empty or not a string")
    problems += flag_problems(doc.entry)
    if scope := entry_scope_problem(doc):
        problems.append(scope)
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

    def __init__(self, kit, tree, overlap, register, plan=None, patterns=PATTERNS, terms=MEDICAL_TERMS, date=None):
        self.kit, self.tree_file = Path(kit), Path(tree)
        self.plan_file = Path(plan) if plan else self.kit / "phone-plan.json"
        self.overlap_file, self.register_file, self.patterns_file = Path(overlap), Path(register), Path(patterns)
        self.terms_file = Path(terms)
        self.tree = pack.read_json(self.tree_file)
        self.labels = pack.read_json(self.overlap_file)
        pack.accepted_inputs(self.tree, self.labels)
        self.register = pack.read_json(self.register_file)
        self.sources = pack.by_digest(self.register)
        self.groups, self.related = pack.overlap_relations(self.labels)
        self.patterns = Patterns.load(self.patterns_file, self.terms_file)
        plan_items = pack.read_json(self.plan_file)["items"]
        self.pc = {(item["phone"], item["sha256"]): item["pc"] for item in plan_items}
        self.documents = sorted(self.tree["documents"], key=lambda data: data["doc"])
        self.date = date or datetime.date.today()

    def fingerprints(self):
        return {name: pack.file_digest(path) for name, path in (
            ("tree", self.tree_file), ("overlap", self.overlap_file), ("register", self.register_file),
            ("plan", self.plan_file), ("patterns", self.patterns_file), ("medical_terms", self.terms_file))}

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
        return Doc(name, sha256, entry, rows, pdf, self.patterns, date=self.date)

    def items(self):
        """(name, entry thunk, open thunk) per document."""
        for data in self.documents:
            yield data["doc"], (lambda data=data: self.entry(data)), (lambda entry, data=data: self.open(data, entry))


_HTML_TREES = {}


def load_html_tree(path=None):
    """tools/library/html_tree.py (task html-tree-1), loaded from its own folder (it imports pack.py beside it).
    Another path is for tests only."""
    path = Path(path or HTML_TREE).resolve()
    if path not in _HTML_TREES:
        if not path.is_file():
            raise ImportError(f"html_tree.py not found at {path.name} in {path.parent.name}/ (task html-tree-1)")
        _HTML_TREES[path] = _load("library_html_tree", path)
    return _HTML_TREES[path]


def safety_regex():
    """html_tree's safety and qualifier vocabulary (its SAFETY pattern): the words whose loss changes who or when an
    instruction is for ("For adults only.", "Do not...", "Call 911"). Raises when html_tree cannot be loaded; every
    caller fails closed."""
    return load_html_tree().SAFETY


def is_html_entry(entry):
    kind = str(entry.get("format") or entry.get("contentType") or "").lower()
    return "html" in kind or Path(str(entry.get("file") or "")).suffix.lower() in (".html", ".htm")


class HtmlInputs:
    """The lay-source register and html_tree's rows (<sha256>.jsonl) and report.json for its HTML snapshots. There is
    no overlap map for web pages: a page's rows are labelled current while the register's recheckBy is later than the
    build date, and carry no label otherwise."""

    def __init__(self, register, rows, files=None, html_tree=None, patterns=PATTERNS, terms=MEDICAL_TERMS,
                 date=None):
        self.register_file, self.rows_dir = Path(register), Path(rows)
        self.files_dir = Path(files) if files else self.register_file.parent / "files"
        self.patterns_file, self.terms_file = Path(patterns), Path(terms)
        register_data = pack.read_json(self.register_file)
        self.entries = register_data["entries"] if isinstance(register_data, dict) else register_data
        self.report_file = self.rows_dir / "report.json"
        report = pack.read_json(self.report_file)
        pages = defaultdict(list)
        for page in report.get("pages", []):
            pages[page.get("sha256")].append(page)
        self.report = {sha256: found[0] for sha256, found in pages.items() if len(found) == 1}
        self.parsers = report.get("parsers")
        self.patterns = Patterns.load(self.patterns_file, self.terms_file)
        self.date = date or datetime.date.today()
        try:
            self.tree, self.tree_error = load_html_tree(html_tree), None
        except Exception as error:      # html_tree missing or broken: every HTML page fails its parse check
            self.tree, self.tree_error = None, f"{type(error).__name__}: {error}"

    def fingerprints(self):
        return {name: pack.file_digest(path) for name, path in (
            ("html_register", self.register_file), ("html_report", self.report_file),
            ("patterns", self.patterns_file), ("medical_terms", self.terms_file))}

    def open(self, entry):
        name, sha256 = entry.get("file"), entry.get("sha256")
        if not isinstance(name, str) or not name or not isinstance(sha256, str) or not pack.SHA.fullmatch(sha256):
            raise ValueError("the register entry has no file name or no valid SHA-256")
        if not is_html_entry(entry):
            raise ValueError("not an HTML snapshot: PDFs are built from the accepted section tree")
        rows_file = self.rows_dir / f"{sha256}.jsonl"
        if not rows_file.is_file():
            raise ValueError("html_tree wrote no rows for this snapshot (it failed or was not run)")
        with rows_file.open(encoding="utf-8") as stream:
            keys = [pack.section_id(json.loads(line)) for line in stream if line.strip()]
        # pack.py's row checks need a label per row; the placeholder only reaches them. The real label is below.
        placeholder = {key: {"doc": name, "sha256": sha256, "label": "only-source"} for key in keys}
        label = "current" if recheck_problem(entry, self.date) is None else None
        rows = [dict(row, label=label) for row in
                pack.checked_sections(rows_file, name, sha256, entry, placeholder, {}, {})]
        snapshot = None
        if self.tree is not None:
            snapshot = self.tree.snapshot(entry, self.register_file.parent, self.files_dir)
        source = HtmlSource(self.tree, self.register_file.parent, self.files_dir, self.report.get(sha256),
                            self.tree_error)
        return Doc(name, sha256, entry, rows, snapshot, self.patterns, fmt="html", html=source, date=self.date)

    def items(self):
        for entry in self.entries:
            name = entry.get("file") or entry.get("id") or "?"
            yield name, (lambda entry=entry: entry), (lambda entry: self.open(entry))


def selected(entry, subjects, audiences):
    areas = {subject.get("area") for subject in entry.get("subjects", [])}
    return (not subjects or areas & set(subjects)) and (not audiences or entry.get("audience") in audiences)


def reject_line(unit, gate, reasons, doc_name):
    return {"card": unit["id"] if unit else None, "doc": doc_name, "path": unit["path"] if unit else None,
            "pages": unit["pages"] if unit else None, "gate": gate, "reasons": reasons}


def write_json(path, value):
    pack.replace_file(Path(path), lambda stream: stream.write(
        (json.dumps(value, ensure_ascii=False, indent=1) + "\n").encode("utf-8")))


def build_date(value):
    return datetime.date.fromisoformat(str(value)) if value else datetime.date.today()


def build(args, log=print):
    date = build_date(getattr(args, "date", None))
    patterns, terms = getattr(args, "patterns", PATTERNS), getattr(args, "terms", MEDICAL_TERMS)
    sources = []
    tree, overlap = getattr(args, "tree", None), getattr(args, "overlap", None)
    if tree or overlap:
        if not (tree and overlap):
            raise ValueError("--tree and --overlap go together")
        sources.append(Inputs(args.kit, tree, overlap, args.register, args.plan, patterns, terms, date))
    html_register, html_rows = getattr(args, "html_register", None), getattr(args, "html_rows", None)
    if html_register or html_rows:
        if not (html_register and html_rows):
            raise ValueError("--html-register and --html-rows go together")
        sources.append(HtmlInputs(html_register, html_rows, getattr(args, "html_files", None), None, patterns,
                                  terms, date))
    if not sources:
        raise ValueError("nothing to build: give --tree and --overlap, or --html-register and --html-rows")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rejects, page_only, cards = [], [], []
    per_gate, first_gate = Counter(), Counter()
    units_total = 0
    for source in sources:
        for name, get_entry, open_doc in source.items():
            try:
                entry = get_entry()
                if not selected(entry, args.subject, args.audience):
                    continue
                doc = open_doc(entry)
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
                    page_only.append({"doc": name, "sha256": doc.sha256, "format": doc.format,
                                      "problems": len(failures), "first": failures[:5]})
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
    html_parsers = None
    for source in sources:
        if isinstance(source, HtmlInputs):
            html_parsers = source.tree.parsers() if source.tree is not None else f"unavailable ({source.tree_error})"
    inputs = {}
    for source in sources:
        inputs.update(source.fingerprints())
    summary = {"schemaVersion": 1, "build_date": date.isoformat(), "inputs": inputs, "parse_engine": engine,
               "html_parsers": html_parsers,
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


# ---------------------------------------------------------------------------------------------------------------
# Medical-term audit sample: units the term list clears as non-medical in documents with a medical subject area

CHAPTER_HEADING = re.compile(r"(?i)^\s*(?:chapter|appendix|annex|part|module|unit)\s+[\w.-]+")
SKIPPED_LABELS = {"page_header", "page_footer"}


def docling_items(folder):
    """(label, text, page) in Docling's body order, one converted JSON file in memory at a time."""
    for file in sorted(Path(folder).glob("p*.json")):
        data = json.loads(file.read_text(encoding="utf-8"))

        def resolve(ref):
            _, kind, index = ref.split("/")
            return kind, data[kind][int(index)]

        stack = list(reversed(data["body"].get("children", [])))
        while stack:
            kind, node = resolve(stack.pop()["$ref"])
            page = (node.get("prov") or [{}])[0].get("page_no")
            if kind == "texts" and node.get("label") not in SKIPPED_LABELS and node.get("text", "").strip():
                yield node["label"], node["text"], page
            elif kind == "tables":
                cells = [cell.get("text", "") for cell in (node.get("data") or {}).get("table_cells", [])]
                if any(cell.strip() for cell in cells):
                    yield "table", " | ".join(cells), page
            stack.extend(reversed(node.get("children", [])))
        del data


def docling_units(folder, patterns):
    """Approximate units from Docling's converted text, for the medical-term audit only (not the accepted tree):
    a section header starts a unit; a header naming a chapter, appendix or part is the top level and other headers
    sit under it; chapter-level warnings and cautions are carried by the units under that chapter."""
    chapter, path, rows, cautions = None, None, [], []

    def unit():
        return {"path": path, "rows": rows, "inherited": list(cautions) if path and len(path) > 1 else []}

    for label, text, page in docling_items(folder):
        if label == "section_header":
            if path and rows:
                yield unit()
            if CHAPTER_HEADING.match(text):
                chapter, path, cautions = text, [text], []
            else:
                path = [chapter, text] if chapter else [text]
            rows = []
            continue
        if path is None:
            continue
        rows.append({"text": text, "page": page})
        if len(path) == 1 and (patterns.inherits(text) or re.match(r"(?i)^\s*(?:warning|caution|danger)\b", text)):
            cautions.append({"text": text, "page": page})
    if path and rows:
        yield unit()


def medical_sample(args, log=print):
    patterns = Patterns.load(PATTERNS, args.terms)
    register = pack.read_json(Path(args.register))["entries"]
    plan_file = Path(args.plan) if args.plan else Path(args.kit) / "phone-plan.json"
    phone = {item["sha256"]: item["phone"] for item in pack.read_json(plan_file)["items"]}
    documents, cleared = [], []
    for entry in register:
        areas = subject_areas(entry)
        if not areas & MEDICAL or entry.get("audience") == "lay" or not selected(entry, args.subject, args.audience):
            continue
        if areas <= MEDICAL:
            documents.append({"id": entry["id"], "every_area_medical": True, "cleared": 0})
            log(f"{entry['id']}: every subject area is medical, so no unit is cleared")
            continue
        name = phone.get(entry.get("sha256"))
        folder = Path(args.docling) / Path(name).stem if name else None
        if not folder or not folder.is_dir():
            documents.append({"id": entry["id"], "docling": False})
            continue
        counts, sole = Counter(), Counter()
        units = list(docling_units(folder, patterns))
        found = [patterns.medical_terms("\n".join(unit["path"] + [row["text"] for row in unit["rows"] +
                                                                  unit["inherited"]])) for unit in units]
        # As medical_unit: in a document that is not lay, a chapter with a medical unit makes all its units medical.
        chapters = {unit["path"][0] for unit, terms in zip(units, found) if terms}
        for unit, terms in zip(units, found):
            counts["units"] += 1
            if terms:
                counts["medical"] += 1
                if len(terms) == 1:
                    sole[terms[0]] += 1
                continue
            if unit["path"][0] in chapters:
                counts["medical"] += 1
                counts["chapter"] += 1
                continue
            pages = sorted({row["page"] for row in unit["rows"] if row["page"]})
            cleared.append({"id": entry["id"], "title": entry.get("title"), "audience": entry.get("audience"),
                            "path": unit["path"], "pages": pages,
                            "words": len(" ".join(row["text"] for row in unit["rows"]).split()),
                            "rows": [row["text"] for row in unit["rows"]],
                            "inherited": [row["text"] for row in unit["inherited"]]})
        documents.append({"id": entry["id"], "docling": True, "units": counts["units"], "medical": counts["medical"],
                          "medical_by_chapter": counts["chapter"], "cleared": counts["units"] - counts["medical"],
                          "sole_term": dict(sole.most_common(8))})
        log(f"{entry['id']}: {counts['units']} units, {counts['medical']} medical")
    sample = random.Random(args.seed).sample(cleared, min(args.count, len(cleared)))
    result = {"seed": args.seed, "source": "Docling's converted JSON (approximate units, not the accepted tree)",
              "documents": documents, "cleared_total": len(cleared), "sample": sample}
    if args.out:
        write_json(args.out, result)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("build", "readiness", "medical-sample"):
        run = sub.add_parser(command)
        run.add_argument("--kit", type=Path, default=ROOT / "tools" / "kit")
        run.add_argument("--plan", type=Path)
        run.add_argument("--register", type=Path, default=ROOT / "tools" / "kit" / "sources.json")
        run.add_argument("--subject", action="append", help="only documents with this register subject area")
        run.add_argument("--audience", action="append", help="only documents with this register audience")
        run.add_argument("--terms", type=Path, default=MEDICAL_TERMS, help="medical term list (data)")
    for command in ("build", "readiness"):
        sub.choices[command].add_argument("--tree", type=Path,
                                          help="index of the accepted per-PDF section files (pack.py format)")
        sub.choices[command].add_argument("--overlap", type=Path, help="the full overlap map")
    build_parser = sub.choices["build"]
    build_parser.add_argument("--html-register", type=Path, help="lay-source register (source-pilot/register.json)")
    build_parser.add_argument("--html-rows", type=Path, help="html_tree's output: <sha256>.jsonl rows and report.json")
    build_parser.add_argument("--html-files", type=Path, help="snapshot folder (default: files/ beside the register)")
    build_parser.add_argument("--date", help="build date, YYYY-MM-DD (default: today); recheckBy must be later")
    build_parser.add_argument("--patterns", type=Path, default=PATTERNS)
    build_parser.add_argument("--out", type=Path, default=OUT)
    build_parser.add_argument("--rejects", type=Path, default=REJECTS)
    build_parser.add_argument("--page-only", type=Path, default=PAGE_ONLY)
    for command in ("readiness", "medical-sample"):
        sub.choices[command].add_argument("--docling", type=Path,
                                          default=ROOT / "tools" / "library" / "out" / "docling")
    sample_parser = sub.choices["medical-sample"]
    sample_parser.add_argument("--seed", type=int, default=20261207)
    sample_parser.add_argument("--count", type=int, default=30)
    sample_parser.add_argument("--out", type=Path, help="write the sample here (JSON)")
    args = parser.parse_args(argv)
    try:
        if args.command == "readiness":
            readiness(args)
        elif args.command == "medical-sample":
            medical_sample(args)
        else:
            build(args)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Source cards: {type(error).__name__}: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
