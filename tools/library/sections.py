"""Section records of one PDF from its cached Docling conversion and the PDF's own text layer.

Docling (the layout model) decides the blocks, their labels, their reading order and each table's grid. The characters
of every row come from the PDF's text layer (PDFium) inside Docling's boxes, so a row's text is the publisher's text
unchanged: Docling's own text joins words hyphenated at a line end and straightens quotes. Docling's text is kept
only as an independent cross-check of each row (`docling_agrees`).

Rows follow the section contract of pack.py: doc, sha256, kind (prose, table, list, warning), pages, printed, ocr,
text, path, boxes ([page, left, top, right, bottom] in PDF points, origin bottom-left). Tables add cells, cell_boxes
(one per cell, null for an empty cell; a spanning cell repeats its text and box) and caption. Footnotes, captions,
figure text and the publication title carry a role. Headings become the path of the rows below them
(headings.assign_in_order), not rows.

Fail closed: a page whose geometry is not a plain upright page (rotation, a media box not at the origin, a crop box
other than the media box) or a Docling file made from another PDF stops the document.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from contextlib import closing
import json
from pathlib import Path
import re
import sys
import unicodedata

sys.path.insert(0, str(Path(__file__).resolve().parent))   # python -I does not add the script's folder

import headings  # noqa: E402


FURNITURE = {"page_header", "page_footer"}
HEADING_LABELS = {"section_header", "title"}
LISTS = {"list", "ordered_list"}
ASSIGN_TOLERANCE = 1.0        # pt: a character belongs to a Docling box when its centre is inside, within this margin
INVISIBLE = 3                 # PDF text render mode 3: OCR text laid under a page image
# A safety signal word at the start of a block (ANSI Z535 and military publication style: WARNING, CAUTION, NOTE).
SIGNAL = re.compile(r"^\W{0,3}(?:note|notice|caution|warning|danger|important|remember)\s*(?::|\.{1,3}|!|…)", re.I)
PAGE_LABEL = re.compile(r"^(?:\d{1,4}|[ivxlcdm]{1,8}|[A-Z]?\d{1,3}[-‐‑–—]\d{1,3}|[A-Z]-\d{1,3})$", re.I)
DASHES = dict.fromkeys(map(ord, "‐‑‒–—―−"), "-")
QUOTES = {**dict.fromkeys(map(ord, "‘’‚‛′"), "'"), **dict.fromkeys(map(ord, "“”„‟″"), '"')}
HYPHEN_BREAK = re.compile(r"(?<=[^\W\d_])-\s*(?=[^\W\d_])")


def agreement_key(text):
    """Characters that carry meaning, for comparing two extractions of one text layer (the card builder's
    tolerance): white space, compatibility forms, soft hyphens, dash and quote variants, bullets and private-use
    glyphs, and a hyphen that breaks a word at a line end are ignored."""
    text = unicodedata.normalize("NFKC", text).replace("\xad", "").translate(DASHES).translate(QUOTES)
    text = "".join(ch for ch in text if unicodedata.category(ch) not in ("Co", "Cc") and ch not in "•◦▪▫●○■□◆◇►▶➢‣⁃∙")
    return "".join(HYPHEN_BREAK.sub("", text).split())


def bottom_left(bbox, height):
    """Docling box -> (left, bottom, right, top) in PDF points, origin bottom-left."""
    top, bottom = bbox["t"], bbox["b"]
    if bbox.get("coord_origin", "TOPLEFT") != "BOTTOMLEFT":
        top, bottom = height - top, height - bottom
    return bbox["l"], min(top, bottom), bbox["r"], max(top, bottom)


def resolve(document, ref):
    collection, number = re.fullmatch(r"#/(\w+)/(\d+)", ref).groups()
    return collection, document[collection][int(number)]


# ---------------------------------------------------------------------------------------------------------------
# Docling body -> blocks in reading order

def blocks_of(document):
    """Blocks in Docling's reading order. Each block: kind, role, label, parts [(page, box)], docling (its text by
    the layout model), heading (a section_header or title candidate); tables add grid [[part index or None]]."""
    heights = {int(number): page["size"]["height"] for number, page in document["pages"].items()}

    def parts(item):
        return [(prov["page_no"], bottom_left(prov["bbox"], heights[prov["page_no"]])) for prov in item.get("prov", [])]

    def furniture(item):
        return item["label"] in FURNITURE or item.get("content_layer") == "furniture"

    def text_members(node):
        for ref in node.get("children", []):
            collection, child = resolve(document, ref["$ref"])
            if collection == "texts":
                if not furniture(child):
                    yield child
                yield from text_members(child)
            elif collection == "groups":
                yield from text_members(child)

    def block(kind, items, *, role=None, label=None, join="\n", heading=False):
        return {"kind": kind, "role": role, "label": label or items[0]["label"], "heading": heading, "join": join,
                "parts": [part for item in items for part in parts(item)],
                "docling": join.join(item.get("orig") or item.get("text") or "" for item in items)}

    def captions(item, field):
        return [child for ref in item.get(field, []) for collection, child in [resolve(document, ref["$ref"])]
                if collection == "texts"]

    def walk(children):
        for ref in children:
            collection, item = resolve(document, ref["$ref"])
            if collection == "groups":
                if item["label"] in LISTS:
                    members = list(text_members(item))
                    if members:
                        yield block("list", members, label="list")
                elif item["label"] == "inline":
                    members = list(text_members(item))
                    if members:
                        yield block("prose", members, label="inline", join=" ")
                else:
                    yield from walk(item.get("children", []))
            elif collection == "texts":
                if furniture(item):
                    continue
                label = item["label"]
                if label in HEADING_LABELS:
                    yield block("prose", [item], heading=True)
                else:
                    role = {"footnote": "footnote", "caption": "caption"}.get(label)
                    yield block("prose", [item], role=role)
                yield from walk(item.get("children", []))
            elif collection == "tables":
                caption = captions(item, "captions")
                for text in caption:
                    yield block("prose", [text], role="caption")
                yield table_block(item, heights, " ".join(text.get("orig") or text["text"] for text in caption))
                for text in captions(item, "footnotes"):
                    yield block("prose", [text], role="footnote")
            elif collection == "pictures":
                # A heading printed inside a picture region is still a heading candidate. The rest of the text in
                # the region (labels, and text the model did not box) is one figure row: every character inside
                # the picture that no smaller box holds.
                caption = captions(item, "captions")
                notes = captions(item, "footnotes")
                taken = {id(text) for text in caption + notes}
                inside = [text for text in text_members(item) if id(text) not in taken]
                for text in inside:
                    if text["label"] in HEADING_LABELS:
                        yield block("prose", [text], heading=True)
                region = parts(item)
                if region:
                    yield {"kind": "prose", "role": "figure", "label": "picture", "heading": False, "join": " ",
                           "parts": region, "docling": " ".join(text.get("orig") or text.get("text") or ""
                                                                for text in inside
                                                                if text["label"] not in HEADING_LABELS),
                           "check": False}
                for text in caption:
                    yield block("prose", [text], role="caption")
                for text in notes:
                    yield block("prose", [text], role="footnote")
            # key_value_items and form_items carry no reading-order text of their own in these conversions.

    yield from walk(document["body"]["children"])


def table_block(item, heights, caption):
    data = item["data"]
    page = item["prov"][0]["page_no"] if item.get("prov") else None
    rows, cols = data["num_rows"], data["num_cols"]
    grid = [[None] * cols for _ in range(rows)]
    parts, docling = [], [[""] * cols for _ in range(rows)]
    for cell in data["table_cells"]:
        if cell.get("bbox") is None or page is None:
            continue
        index = len(parts)
        parts.append((page, bottom_left(cell["bbox"], heights[page])))
        for r in range(cell["start_row_offset_idx"], min(cell["end_row_offset_idx"], rows)):
            for c in range(cell["start_col_offset_idx"], min(cell["end_col_offset_idx"], cols)):
                grid[r][c] = index
                docling[r][c] = cell.get("text") or ""
    region = [(prov["page_no"], bottom_left(prov["bbox"], heights[prov["page_no"]])) for prov in item.get("prov", [])]
    return {"kind": "table", "role": None, "label": item["label"], "heading": False, "join": " ", "parts": parts,
            "grid": grid, "region": region, "caption": caption, "docling_cells": docling,
            "docling": "\n".join(" | ".join(row) for row in docling)}


# ---------------------------------------------------------------------------------------------------------------
# PDF text layer

class Layer:
    """One page of PDFium's text layer: every character with its stream position and box."""

    def __init__(self, pdf, number):
        import pypdfium2.raw as raw
        page = pdf[number - 1]
        try:
            left, bottom, right, top = page.get_mediabox()
            if (left, bottom) != (0, 0) or tuple(page.get_cropbox()) != (left, bottom, right, top) or page.get_rotation():
                raise ValueError(f"page {number}: rotated, offset or cropped page geometry is not supported")
            self.width, self.height = right, top
            with closing(page.get_textpage()) as text:
                self.chars = []         # (index, char, left, bottom, right, top, size) for every character
                invisible = visible = 0
                for i in range(text.count_chars()):
                    code = raw.FPDFText_GetUnicode(text.raw, i)
                    generated = bool(raw.FPDFText_IsGenerated(text.raw, i))
                    char = "-" if code in (2, 0xFFFE) else (chr(code) if 0 < code < 0x110000 else "")
                    if generated or not char or char.isspace():
                        self.chars.append((i, char or " ", None, None, None, None, 0.0))
                        continue
                    box = text.get_charbox(i)
                    self.chars.append((i, char, *box, raw.FPDFText_GetFontSize(text.raw, i)))
                    obj = raw.FPDFText_GetTextObject(text.raw, i)
                    if obj and raw.FPDFTextObj_GetTextRenderMode(obj) == INVISIBLE:
                        invisible += 1
                    else:
                        visible += 1
                self.ocr = invisible > visible
        finally:
            page.close()


def separator(layer, a, b):
    """What stands between two characters of one box that are consecutive in the box's stream order."""
    between = "".join(layer.chars[k][1] for k in range(a[0] + 1, b[0]))
    if any(ch in "\r\n" for ch in between):
        return "\n"
    if between and not between.strip():
        return " "
    if b[0] == a[0] + 1:
        return ""
    size = max(a[6], b[6], 1.0)
    if abs((a[3] + a[5]) / 2 - (b[3] + b[5]) / 2) > 0.5 * size:
        return "\n"
    return " " if b[2] - a[4] > 0.2 * size else ""


def part_text(layer, chars):
    chars = sorted(chars)
    out = []
    for i, char in enumerate(chars):
        if i:
            out.append(separator(layer, chars[i - 1], char))
        out.append(char[1])
    return "".join(out)


def tight(page, chars):
    return [page, min(c[2] for c in chars), max(c[5] for c in chars), max(c[4] for c in chars),
            min(c[3] for c in chars)]


def assign_chars(layer, page, blocks):
    """Each visible character goes to the smallest Docling box on the page that holds its centre."""
    boxes = []
    for b, block in enumerate(blocks):
        for p, (number, box) in enumerate(block["parts"]):
            if number == page:
                boxes.append((b, p, box, (box[2] - box[0]) * (box[3] - box[1])))
        for number, box in block.get("region", ()):
            if number == page:
                boxes.append((b, "region", box, (box[2] - box[0]) * (box[3] - box[1])))
    found = defaultdict(list)
    lost = []
    for char in layer.chars:
        if char[2] is None:
            continue
        x, y = (char[2] + char[4]) / 2, (char[3] + char[5]) / 2
        holders = [entry for entry in boxes
                   if entry[2][0] - ASSIGN_TOLERANCE <= x <= entry[2][2] + ASSIGN_TOLERANCE
                   and entry[2][1] - ASSIGN_TOLERANCE <= y <= entry[2][3] + ASSIGN_TOLERANCE]
        if holders:
            b, p, _, _ = min(holders, key=lambda entry: entry[3])
            found[b, p].append(char)
        else:
            lost.append(char)
    return found, lost


# ---------------------------------------------------------------------------------------------------------------
# One document

def docling_files(folder, sha256):
    """The document's Docling files in page order; every one must come from this PDF."""
    files = sorted(folder.glob("p*.json"), key=lambda path: int(re.match(r"p(\d+)", path.name)[1]))
    ranges = []
    for path in files:
        match = re.fullmatch(r"p(\d+)-(\d+)\.json", path.name)
        if match:
            ranges.append((int(match[1]), int(match[2]), path))
    return ranges


def converted_pages(folder):
    """Pages covered by successful Docling ranges, from the conversion's run.json; None if not converted."""
    run = folder / "run.json"
    if not run.is_file():
        return None
    data = json.loads(run.read_text(encoding="utf-8"))
    pages = set()
    for name, entry in data.get("ranges", {}).items():
        match = re.fullmatch(r"p(\d+)-(\d+)\.json", name)
        if match and str(entry.get("status", "")).endswith("SUCCESS") and (folder / name).is_file():
            pages.update(range(int(match[1]), int(match[2]) + 1))
    return pages, data.get("pages"), data.get("docling")


def printed_labels(reader, furniture, count):
    """Printed page label per page: the PDF's own /PageLabels when it has them; otherwise a bare page number
    printed in the running foot or head (Docling's furniture); otherwise None."""
    root = reader.trailer["/Root"]
    if "/PageLabels" in root:
        labels = list(reader.page_labels)
        return {n: labels[n - 1] for n in range(1, count + 1)}
    result = {}
    for n in range(1, count + 1):
        values = [text for label, text in sorted(furniture.get(n, []), key=lambda entry: entry[0] != "page_footer")
                  if PAGE_LABEL.match(text)]
        result[n] = values[0] if values else None
    return result


def document_rows(name, sha256, pdf_path, folder, reader, *, last_page=None, stats=None):
    """All section rows of one PDF, in reading order, with heading paths."""
    import pypdfium2

    stats = Counter() if stats is None else stats
    blocks = []
    furniture = defaultdict(list)
    ocr = {}
    expected_hash = int(sha256[-16:], 16)
    with closing(pypdfium2.PdfDocument(str(pdf_path))) as pdf:
        page_count = len(pdf)
        last = min(last_page or page_count, page_count)
        for first, final, path in docling_files(folder, sha256):
            if first > last:
                break
            document = json.loads(path.read_text(encoding="utf-8"))
            if document.get("origin", {}).get("binary_hash") != expected_hash:
                raise ValueError(f"{name}: {path.name} was converted from another file")
            for text in document["texts"]:
                if text["label"] in FURNITURE:
                    for prov in text.get("prov", []):
                        furniture[prov["page_no"]].append((text["label"], " ".join(text["text"].split())))
            chunk = [block for block in blocks_of(document)
                     if block["parts"] and min(page for page, _ in block["parts"]) <= last]
            del document
            by_page = defaultdict(list)
            for i, block in enumerate(chunk):
                for page in {page for page, _ in block["parts"]} | {page for page, _ in block.get("region", ())}:
                    by_page[page].append(i)
            texts = defaultdict(dict)
            for page in sorted(by_page):
                if page > last:
                    continue
                layer = Layer(pdf, page)
                ocr[page] = layer.ocr
                members = [chunk[i] for i in by_page[page]]
                found, lost = assign_chars(layer, page, members)
                stats["lost_chars"] += sum(char[1].isalnum() for char in lost
                                           if .085 * layer.height < (char[3] + char[5]) / 2 < .925 * layer.height)
                for (b, p), chars in found.items():
                    texts[id(members[b])][p] = (part_text(layer, chars), tight(page, chars))
            for block in chunk:
                made = finish(block, texts.get(id(block), {}), stats)
                if made:
                    blocks.append(made)
    labels = printed_labels(reader, furniture, page_count)
    for order, block in enumerate(blocks):
        block["order"] = order
    rows, publication = headings.assign_in_order(reader, blocks, last)
    result = []
    for block in rows:
        row = {"doc": name, "sha256": sha256, "kind": block["kind"], "pages": block["pages"],
               "printed": [labels.get(page) for page in block["pages"]],
               "ocr": any(ocr.get(page, False) for page in block["pages"]),
               "text": block["text"], "path": block["path"], "boxes": block["boxes"]}
        if block["kind"] == "table":
            row.update(cells=block["cells"], cell_boxes=block["cell_boxes"], caption=block["caption"])
        role = block["role"]
        if block.get("heading") and headings.is_cover_title(block["text"], publication):
            role = "title"
        if role:
            row["role"] = role
        row["docling_agrees"] = block["agrees"]
        stats["rows"] += 1
        if block["agrees"] is not None:
            stats["rows_checked"] += 1
            stats["rows_docling_agree"] += block["agrees"]
        result.append(row)
    return result


def finish(block, texts, stats):
    """A block with its text, boxes and pages from the characters found in its Docling boxes; None if empty."""
    if block["kind"] == "table":
        return finish_table(block, texts, stats)
    pieces = [texts[p] for p in range(len(block["parts"])) if p in texts]
    text = block["join"].join(piece[0] for piece in pieces)
    if not text.strip():
        if block["docling"].strip():
            stats["docling_text_without_pdf_text"] += 1
        return None
    block = dict(block, text=text, boxes=[piece[1] for piece in pieces])
    block["pages"] = sorted({box[0] for box in block["boxes"]})
    if block["kind"] == "prose" and not block["role"] and not block["heading"] and SIGNAL.match(text):
        block["kind"] = "warning"
    # Figure text: Docling boxes only some of a picture's text, so there is nothing whole to compare with.
    block["agrees"] = agreement_key(text) == agreement_key(block["docling"]) if block.get("check", True) else None
    return block


def finish_table(block, texts, stats):
    grid = block["grid"]
    cells = [["" for _ in row] for row in grid]
    cell_boxes = [[None for _ in row] for row in grid]
    for r, row in enumerate(grid):
        for c, index in enumerate(row):
            if index is not None and index in texts:
                cells[r][c], cell_boxes[r][c] = texts[index][0], texts[index][1]
    if "region" in texts:
        stats["table_chars_outside_cells"] += 1
    if not any(cell.strip() for row in cells for cell in row):
        return None
    region = [[page, box[0], box[3], box[2], box[1]] for page, box in block["region"]]
    block = dict(block, cells=cells, cell_boxes=cell_boxes, boxes=region,
                 text="\n".join(" | ".join(row) for row in cells))
    block["pages"] = sorted({box[0] for box in region})
    block["agrees"] = all(agreement_key(a) == agreement_key(b)
                          for row_a, row_b in zip(cells, block["docling_cells"]) for a, b in zip(row_a, row_b))
    return block
