"""Build publisher heading paths for independently extracted PDF sections."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
import re
import runpy
import sys


NUMBERED = (
    (r"^(?:chapter|appendix|module|part)\s+(?:[a-z]|\d+|[ivxlcdm]+)\b", 1),
    (r"^[IVXLCDM]+\.\s+\S", 1),
    (r"^section\s+(?:[ivxlcdm]+|\d+)\b", 2),
    (r"^\d+[-–—]\d+\.\s+\S", 3),
    (r"^[a-z]\.\s+\S", 4),
)
BARE = re.compile(r"^(?:chapter|appendix|module|part)\s+(?:[a-z]|\d+|[ivxlcdm]+)\.?$", re.I)
EXCLUDE = re.compile(r"^(?:figure|table|note|warning|notice|caution)\b|^[\d./ ]+$", re.I)
BOLD = re.compile(r"bold|heavy|black|demi|semibold", re.I)
ITALIC = re.compile(r"italic|oblique", re.I)


@dataclass
class Mark:
    page: int
    y: float
    x: float
    text: str
    level: int | None
    style: tuple[float, bool, bool] | None
    outline: tuple[str, ...] | None = None
    top_aligned: bool = False
    # A layout-model heading that the PDF outline does not list and that has no publisher number: a heading only
    # where the outline does not reach (below an outline leaf), never at a depth the outline covers.
    unlisted: bool = False
    raw: tuple[str, ...] | None = None      # the outline entry's own path, before cover and alias handling
    order: float | None = None              # position in the layout model's reading order


def compact(text):
    return " ".join(re.sub(r"\s+([,)\]])", r"\1", re.sub(r"([(\[])\s+", r"\1", text)).split())


def key(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


def block_spans(raw, heading_keys):
    """Find independent heading boundaries in the original text stream."""
    start = 0
    for line in re.finditer(r"[^\r\n]*(?:\r\n|\n|\r|$)", raw):
        text = line.group().strip()
        if not text or key(text) in heading_keys:
            if raw[start:line.start()].strip():
                yield start, line.start()
            start = line.start() if text else line.end()
    if raw[start:].strip():
        yield start, len(raw)


def numbering(text, styled):
    for pattern, level in NUMBERED:
        if re.match(pattern, text, 0 if pattern.startswith("^[IVX") else re.I):
            words = len(text.split())
            if level <= 2 or (styled and level == 3 and words <= 20) or (
                    styled and level == 4 and words <= 8 and text.endswith(".")):
                return level
    if styled:
        match = re.match(r"^(\d+(?:\.\d+){1,4})\s+\S", text)
        if match and len(text.split()) <= 20:
            return min(4, match[1].count(".") + 1)
    return None


def transformed(cm, tm):
    a,b,c,d,e,f = tm
    A,B,C,D,E,F = cm
    return e*A+f*C+E, e*B+f*D+F, math.hypot(a*A+b*C, a*B+b*D)


def page_lines(pdf_page, *, body_band=True):
    """Printed text lines as (baseline y, x, text, (size, bold, italic)), top to bottom. With body_band, running
    heads and feet (top 7.5%, bottom 8.5% of the page) are left out."""
    fragments = []
    lower, upper = float(pdf_page.mediabox.bottom), float(pdf_page.mediabox.top)
    height = upper - lower

    def visit(body, cm, tm, font, size):
        if not body.strip():
            return
        x,y,scale = transformed(cm,tm)
        if body_band and not lower+.085*height < y < upper-.075*height:
            return
        face = str(font.get("/BaseFont", "")) if font else ""
        size = round(float(size)*scale*2)/2
        for i, line in enumerate(body.strip("\r\n").splitlines()):
            if line.strip():
                fragments.append((y-i*max(size, 8), x, line, size, bool(BOLD.search(face)),
                                  bool(ITALIC.search(face))))
    pdf_page.extract_text(visitor_text=visit)
    rows = []
    # Keep streams in x order inside one visual line, including projected coordinates.
    for fragment in sorted(fragments, key=lambda f:(-f[0],f[1])):
        if rows and abs(fragment[0]-rows[-1][0][0]) <= 1.4:
            rows[-1].append(fragment)
        else:
            rows.append([fragment])
    lines = []
    for row in rows:
        pieces = sorted(row,key=lambda f:f[1])
        parts = [[]]
        for current in pieces:
            if parts[-1]:
                prior = parts[-1][-1]
                if current[1]-prior[1]-len(prior[2])*max(prior[3],8)*0.46 > 32:
                    parts.append([])
            parts[-1].append(current)
        for part in parts:
            text = compact("".join(f[2] for f in part))
            if not text:
                continue
            measures = Counter()
            for f in part:
                measures[f[3:]] += len(f[2].strip())
            lines.append((part[0][0], part[0][1], text, measures.most_common(1)[0][0]))
    return lines


def source_marks(pdf_page, number):
    marks = []
    style_counts = Counter()
    for y, x, text, style in page_lines(pdf_page):
        style_counts[style] += len(text)
        level = numbering(text, style[1] or style[2])
        if EXCLUDE.match(text) or len(text) < 4:
            continue
        if level is not None or ((style[1] or style[2]) and 1 <= len(text.split()) <= 24):
            if level is None and (text.endswith((",", ";")) or "..." in text
                                  or re.search(r"\b(?:table|figure)\s+\d", text, re.I)):
                continue
            marks.append(Mark(number, y, x, text, level, style))
    marks.sort(key=lambda m:(-m.y,m.x))
    if not marks:
        return marks, style_counts
    # Printed chapter labels and titles can occupy several consecutive center lines.
    merged = []
    for mark in marks:
        if merged and BARE.fullmatch(merged[-1].text) and mark.level is None and merged[-1].y-mark.y < 45:
            merged[-1].text += " " + mark.text
        elif (merged and merged[-1].level in {1,2} and mark.level is None and mark.text.isupper()
              and mark.y < merged[-1].y and merged[-1].y-mark.y < 45
              and len(mark.text.split()) <= 5 and merged[-1].text.isupper()):
            merged[-1].text += " " + mark.text
        else:
            merged.append(mark)
    return merged, style_counts


def bookmark_paths(reader):
    entries = defaultdict(list)

    def visit(nodes, parents):
        previous = parents
        for item in nodes:
            if isinstance(item, list):
                visit(item, previous)
                continue
            title = compact(re.sub(r"^\d{2,4}[a-z](?=[A-Z]{2})", "", item.title or ""))
            if key(title) in {"bookmarks", "table of contents", "contents"}:
                title = ""
            previous = (*parents, title) if title else parents
            destination = reader.get_destination_page_number(item)
            if title and destination is not None and destination >= 0:
                top = getattr(item,"top", None)
                entries[destination+1].append((previous,float(top) if top is not None else None))
    visit(reader.outline, ())
    return entries


def docling_headings(document):
    """Read the cached body tree in order; exclude furniture and captions."""
    def walk(children):
        for child in children:
            match = re.fullmatch(r"#/(groups|texts)/(\d+)", child["$ref"])
            if not match:
                continue
            collection, number = match.groups()
            item = document[collection][int(number)]
            if item["label"] in ("section_header", "title"):
                yield item
            if collection == "groups":
                yield from walk(item.get("children", []))

    yield from walk(document["body"]["children"])


def docling_marks(folder, limit, sha256, *, body_only=True):
    pages = defaultdict(list)
    if folder is None or not folder.is_dir():
        return pages
    for path in sorted(folder.glob("p*.json")):
        first = re.match(r"p(\d+)-\d+\.json$",path.name)
        if not first or int(first[1]) > limit:
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("origin",{}).get("binary_hash") != int(sha256[-16:],16):
            continue
        items = docling_headings(data) if body_only else data["texts"]
        for item in items:
            if item["label"] not in ("section_header", "title") or not item["text"].strip():
                continue
            for prov in item["prov"]:
                page = prov["page_no"]
                if page > limit:
                    continue
                bbox = prov["bbox"]
                height = data["pages"][str(page)]["size"]["height"]
                y = bbox["t"] if bbox["coord_origin"] == "BOTTOMLEFT" else height-bbox["t"]
                value = compact(item["text"])
                if .07*height < y < .94*height and not EXCLUDE.match(value):
                    level = numbering(value, True)
                    pages[page].append(Mark(page, y, bbox["l"], value, level, None,
                                            top_aligned=True))
    return pages


def enough_match(left,right):
    a,b = key(left),key(right)
    if not a or not b:
        return False
    return a == b or (min(len(a),len(b)) >= 13 and (a.startswith(b+" ") or b.startswith(a+" ")))


def model_heading(text):
    # Contents-list entries ("Darns ..... 6") and an archive's own notice are not headings of the publication.
    return (not EXCLUDE.match(text) and not re.search(r"[.·]{3,}\s*\d+\s*$", text)
            and not ARCHIVE_NOTICE.match(text))


SENTENCE_WORDS = 12     # a proposed heading this long that ends in "." is a sentence (a bold callout), not a heading


def admissible_heading(text):
    text = text.rstrip()
    return (model_heading(text) and not text.endswith(":")
            and not (text.endswith(".") and len(text.split()) > SENTENCE_WORDS))


def is_cover_title(text, titles):
    """Exact match only: a heading that merely ends with the title's words ("How to use this Participant
    Workbook", "LAND NAVIGATION" in "Map Reading and Land Navigation") is a real heading."""
    return key(text) in titles


def outline_exempt(publication, roots):
    """In an outline with several roots, a root that is the publication title is a listed section, not a wrapper:
    keep it eligible by dropping that title from the cover titles."""
    if len(roots) == 1:
        return set(publication)
    return {title for title in publication if not any(is_cover_title(root, (title,)) for root in roots)}


TITLE_SIZE = 18
# The notice the USDA National Agricultural Library prints on page 1 of its scans; the publication starts after it.
ARCHIVE_NOTICE = re.compile(r"^historic,?\s+archived\s+document\b", re.I)
FRONT_MATTER = re.compile(r"^(?:(?:table\s+of\s+)?contents|foreword|preface|acknowledge?ments|abstract)\W*$", re.I)


def archive_cover(lines):
    return any(ARCHIVE_NOTICE.match(text) for _, _, text, _ in lines)


def cover_title(lines):
    """The title block of a cover: the largest type (at least 18 pt) and the lines of title-sized type printed
    directly above or below it ("Complete Guide to" / "Home Canning"), top to bottom. A block that carries a
    publisher number ("CHAPTER 1" / "INTRODUCTION") is a chapter opening, not a cover."""
    sized = sorted((line for line in lines if line[3][0] >= TITLE_SIZE and model_heading(line[2])
                    and not ARCHIVE_NOTICE.match(line[2])), key=lambda line: -line[0])
    if not sized:
        return []
    start = max(range(len(sized)), key=lambda i: sized[i][3][0])
    block = {start}
    for step in (-1, 1):
        i = start
        while 0 <= i + step < len(sized) and (
                abs(sized[i][0] - sized[i + step][0]) <= 1.6 * max(sized[i][3][0], sized[i + step][3][0])):
            i += step
            block.add(i)
    if any(numbering(sized[i][2], True) is not None for i in block):
        return []
    return [sized[i][2] for i in sorted(block)]


def publication_titles(reader, cover_lines, *, outline=None, first_headings=()):
    """Titles that name the whole publication; section paths start below them.
    Sources, in order: the PDF's metadata title; an outline whose single root has children (the root wraps the
    document); the cover's title block. A scan whose page 1 is an archive notice has an image cover, so its title is
    the caption title: the first heading in reading order that is not front matter (bibliographic practice:
    the title at the head of the first page of text)."""
    metadata = reader.metadata
    title = getattr(metadata, "title", None)
    titles = {key(title)} if title and key(title) else set()
    paths = [path for entries in (outline or {}).values() for path, _ in entries]
    if len({path[0] for path in paths}) == 1 and any(len(path) > 1 for path in paths):
        titles.add(key(paths[0][0]))
    if archive_cover(cover_lines):
        caption = next((text for text in first_headings
                        if not ARCHIVE_NOTICE.match(text) and not FRONT_MATTER.match(text.strip())), None)
        if caption:
            titles.add(key(caption))
        return titles - {""}
    block = cover_title(cover_lines)
    if block:
        titles.add(key(" ".join(block)))
        titles.update(key(text) for text in block)
    return titles - {""}


def outline_path(path, aliases):
    if len(path) >= 2 and path[:2] in aliases:
        return (aliases[path[:2]], *path[2:])
    return path


def combine(printed, outlines, model, page, height, *, outline_titles=None,
            publication=(), aliases=None, model_pages=False):
    aliases = {} if aliases is None else aliases
    for path, _ in outlines:
        if len(path) != 2 or not BARE.fullmatch(path[0]):
            continue
        combined = next((mark for mark in printed if mark.level == 1
                         and key(mark.text) == key(" ".join(path))), None)
        if combined:
            aliases[path] = combined.text

    def admissible(mark):
        return admissible_heading(mark.text) and not is_cover_title(mark.text, publication)

    def listed(mark):
        return (outline_titles is None or mark.level is not None
                or any(enough_match(mark.text, title) for title in outline_titles))

    model = [mark for mark in model if admissible(mark)]
    if model:
        # Cached layout supplies the heading and its box. Printed numbering and
        # font style corroborate it, and numbered headings can fill model gaps.
        marks = []
        for item in model:
            nearby = [mark for mark in printed
                      if abs(mark.y - item.y) <= 24 and enough_match(mark.text, item.text)]
            if nearby:
                match = min(nearby, key=lambda mark: abs(mark.y - item.y))
                mark = Mark(page, item.y, item.x, match.text, match.level or item.level, match.style,
                            top_aligned=True, order=item.order)
            else:
                mark = item
            # Unlisted and unnumbered: kept, but only used below an outline leaf (see sweep()).
            mark.unlisted = not listed(mark)
            marks.append(mark)
        for mark in printed:
            if mark.level is None or not admissible(mark):
                continue
            if not any(abs(mark.y - item.y) <= 24 and enough_match(mark.text, item.text) for item in model):
                marks.append(mark)
    elif model_pages:
        # The layout model read this page and proposed no heading: print alone proposes one only with a publisher
        # number or an outline entry, never by bold type (bold run-in text and callouts are not headings).
        marks = [mark for mark in printed if admissible(mark) and listed(mark)
                 and (mark.level is not None or outline_titles is not None)]
    else:
        # Bold print alone never proposes an unlisted heading in an outlined document.
        marks = [mark for mark in printed if admissible(mark) and listed(mark)]
    for raw_path, y in outlines:
        path = outline_path(raw_path, aliases)
        if len(path) > 1 and is_cover_title(path[0], publication):
            path = path[1:]
        # The publisher's own outline entry is a heading even when it ends in ":"; the run-in label rule is only for
        # headings proposed by the layout model or bold print.
        if not model_heading(path[-1]) or is_cover_title(path[-1], publication):
            continue
        near = [mark for mark in marks if enough_match(mark.text, path[-1])]
        if near:
            nearest = min(near, key=lambda mark: abs(mark.y - y)) if y is not None else near[0]
            if len(path) == 1 or not BARE.fullmatch(path[-2]) or not key(nearest.text).startswith(key(path[-2])):
                nearest.outline, nearest.raw, nearest.unlisted = path, raw_path, False
        elif y is not None and .06 * height < y < .96 * height:
            marks.append(Mark(page, y, 0, path[-1], None, None, path, top_aligned=True, raw=raw_path))
    return sorted(marks, key=lambda mark: (-mark.y, mark.x))


def outline_parents(outline):
    """Every outline entry that has children: below any other entry, the outline does not reach."""
    return {path[:i] for entries in outline.values() for path, _ in entries for i in range(1, len(path))}


def sweep(stack, mark, state, base_size, styles, *, local_styles=False):
    """Advance the heading stack by one mark in reading order; False when the mark is not used as a heading.
    `state` holds the running outline entry ("raw", "floor") and the outline's parents."""
    if mark.unlisted:
        current = state.get("raw")
        if current is None or current in state["parents"]:
            return False        # the outline lists this depth, and does not list this heading
        advance(stack, mark, base_size, styles, local_styles=local_styles, floor=state["floor"])
        return True
    advance(stack, mark, base_size, styles, local_styles=local_styles)
    if mark.outline is not None:
        state["raw"], state["floor"] = mark.raw, len(mark.outline)
    return True


def heading_top(mark):
    ascent = mark.style[0] * .8 if mark.style and not mark.top_aligned else 0
    return mark.y + max(3, ascent)


def block_heading(marks, box_top, previous):
    """Choose the path at a block's start, allowing for a printed baseline."""
    return next((path for y, path in reversed(marks) if y >= box_top), previous)


def advance(stack, mark, base_size, styles, *, local_styles=False, floor=None):
    if mark.outline is not None:
        printed = {key(text):text for _,text,_ in stack}
        stack[:] = [(level+1,printed.get(key(text),text),None)
                    for level,text in enumerate(mark.outline[:-1])]
        stack.append((len(mark.outline),mark.text,mark.style))
        return
    level = mark.level
    if floor is not None:
        # Below an outline leaf: a child of the leaf, nested further only by smaller type than a heading above it.
        level = next((rank + 1 for rank, _, style in reversed(stack)
                      if rank > floor and style and mark.style and style[0] > mark.style[0] + .25), floor + 1)
    elif level is not None:
        if level == 3 and not any(rank == 2 and numbering(title, True) == 2
                                  for rank, title, _ in stack):
            level = 2 if any(slot[0] == 1 for slot in stack) else 1
        elif level == 4:
            previous = next((slot[0] for slot in reversed(stack)
                             if not re.match(NUMBERED[-1][0],slot[1])),0)
            level = previous+1
    elif local_styles and mark.style:
        level = next((rank + 1 for rank, _, style in reversed(stack)
                      if style and style[0] > mark.style[0] + .25), 1)
    elif local_styles:
        level = next((rank + 1 for rank, _, style in reversed(stack) if style), 1)
    elif mark.style and mark.style[0] >= base_size:
        larger = sum(size > mark.style[0] for size in styles)
        level = larger + 1
        if stack and stack[-1][2] and stack[-1][2][0]-mark.style[0] >= 1:
            level = max(level,stack[-1][0]+1)
    else:
        level = next((slot[0] for slot in reversed(stack) if slot[2] is None),1)
    while stack and stack[-1][0] >= level:
        stack.pop()
    if not stack or key(stack[-1][1]) != key(mark.text):
        stack.append((level,mark.text,mark.style))


def assign(reader, sections, docling):
    by_page = defaultdict(list)
    for row in sections:
        by_page[min(row["pages"])].append(row)
    limit = max(by_page)
    outline = bookmark_paths(reader)
    first = [mark.text for number in sorted(docling) if number <= 6
             for mark in sorted(docling[number], key=lambda mark: (-mark.y, mark.x))]
    publication = publication_titles(reader, page_lines(reader.pages[0], body_band=False), outline=outline,
                                     first_headings=first)
    roots = {path[0] for entries in outline.values() for path, _ in entries}
    publication = outline_exempt(publication, roots)
    outline_titles = {title for entries in outline.values() for path, _ in entries for title in path}
    aliases = {}
    styles = Counter()
    page_marks = {}
    for i in range(1,limit+1):
        page = reader.pages[i-1]
        seen, count = source_marks(page,i)
        styles.update(count)
        page_marks[i] = combine(
            seen, outline[i], docling[i], i, float(page.mediabox.height),
            outline_titles=outline_titles or None, publication=publication, aliases=aliases,
        )
    body_size = styles.most_common(1)[0][0][0] if styles else 0
    scales = sorted({style[0] for style in styles if style[1] and style[0]>=body_size},reverse=True)
    stack = []
    carried = []
    running = {"parents": outline_parents(outline)}
    for number, marks in page_marks.items():
        state = []
        for mark in marks:
            if not sweep(stack, mark, running, body_size, scales, local_styles=not outline_titles):
                continue
            # Printed text visitors report a baseline. The block starts at
            # the glyph top; Docling and outline destinations already use a top.
            state.append((heading_top(mark), list(stack)))
        start = carried if number > 1 else []
        for row in by_page[number]:
            at = max((box[2] for box in row["boxes"] if box[0] == number), default=math.inf)
            path = block_heading(state, at, start)
            row["path"] = [title for _,title,_ in path]
        carried = list(stack)


def block_top(block, page):
    return max((box[2] for box in block["boxes"] if box[0] == page), default=-math.inf)


def place(mark, blocks):
    """Reading-order position of a heading that the layout model did not propose (a printed numbered heading or an
    outline destination): the block that prints it, else the nearest block that starts below it in the same
    column. Equal to that block's order when the block is the heading itself; half a step before it otherwise."""
    top = heading_top(mark)
    words = key(mark.text)
    size = mark.style[0] if mark.style else 12
    for block in blocks:
        start = key(block["text"])
        if words and start.startswith(words) and abs(block_top(block, mark.page) - top) <= max(12, 1.5 * size):
            return block["order"] if start == words else block["order"] - .5
    below = [block for block in blocks if block_top(block, mark.page) <= top + 2]
    column = [block for block in below if mark.x and any(
        box[0] == mark.page and box[1] - 2 <= mark.x <= box[3] for box in block["boxes"])]
    pool = column or below
    if pool:
        return max(pool, key=lambda block: (block_top(block, mark.page), -block["order"]))["order"] - .5
    return max((block["order"] for block in blocks), default=-1) + .5


def assign_in_order(reader, blocks, limit):
    """Heading paths in the layout model's reading order. `blocks` are Docling's blocks in reading order (order,
    pages, boxes, text, heading); heading candidates are decided by the same sources as assign() (outline, printed
    numbering and type, the model), and a candidate that is not used as a heading stays a row. Returns the rows with
    their paths and the publication titles."""
    outline = bookmark_paths(reader)
    on_page = defaultdict(list)
    model = defaultdict(list)
    for block in blocks:
        page = min(block["pages"])
        on_page[page].append(block)
        if not block.get("heading"):
            continue
        box = next(box for box in block["boxes"] if box[0] == page)
        height = float(reader.pages[page - 1].mediabox.height)
        value = compact(block["text"])
        if value and .07 * height < box[2] < .94 * height and not EXCLUDE.match(value):
            model[page].append(Mark(page, box[2], box[1], value, numbering(value, True), None, top_aligned=True,
                                    order=block["order"]))
    first = [mark.text for number in sorted(model) if number <= 6 for mark in model[number]]
    publication = publication_titles(reader, page_lines(reader.pages[0], body_band=False), outline=outline,
                                     first_headings=first)
    roots = {path[0] for entries in outline.values() for path, _ in entries}
    publication = outline_exempt(publication, roots)
    outline_titles = {title for entries in outline.values() for path, _ in entries for title in path}
    aliases = {}
    styles = Counter()
    marks = []
    for i in range(1, min(limit, len(reader.pages)) + 1):
        page = reader.pages[i - 1]
        seen, count = source_marks(page, i)
        styles.update(count)
        for mark in combine(seen, outline[i], model[i], i, float(page.mediabox.height),
                            outline_titles=outline_titles or None, publication=publication, aliases=aliases,
                            model_pages=True):
            if mark.order is None:
                mark.order = place(mark, on_page[i])
            marks.append(mark)
    body_size = styles.most_common(1)[0][0][0] if styles else 0
    scales = sorted({style[0] for style in styles if style[1] and style[0] >= body_size}, reverse=True)
    stack = []
    running = {"parents": outline_parents(outline)}
    events = sorted([(mark.order, 0, n, mark) for n, mark in enumerate(marks)]
                    + [(block["order"], 1, n, block) for n, block in enumerate(blocks)], key=lambda e: e[:3])
    used = set()        # blocks that print a heading used in the path
    rows = []
    for order, kind, _, item in events:
        if kind == 0:
            if order not in used and sweep(stack, item, running, body_size, scales,
                                           local_styles=not outline_titles) and float(order).is_integer():
                used.add(order)
            continue
        if order in used:
            continue            # this block prints the heading itself
        item["path"] = [title for _, title, _ in stack]
        rows.append(item)
    return rows, publication


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sections",type=Path,required=True)
    parser.add_argument("--kit",type=Path,required=True)
    parser.add_argument("--plan",type=Path,help="alternate frozen phone plan for a benchmark")
    parser.add_argument("--docling",type=Path)
    parser.add_argument("--out",type=Path,required=True)
    args = parser.parse_args()
    loader = Path(__file__).resolve().parents[1]/"kit"/"kit.py"
    reader_type = runpy.run_path(str(loader))["pypdf_module"]().PdfReader
    plan = read_json(args.plan or args.kit/"phone-plan.json")
    items = {row["phone"]:row for row in plan["items"]}
    groups = defaultdict(list)
    with args.sections.open(encoding="utf-8") as stream:
        for line in stream:
            row=json.loads(line)
            groups[row["doc"],row["sha256"]].append(row)
    with args.out.open("w",encoding="utf-8",newline="\n") as out:
        for (name,sha256), sections in groups.items():
            item = items[name]
            path = args.kit/item["pc"]
            with path.open("rb") as pdf:
                if item["sha256"] != sha256 or hashlib.file_digest(pdf,"sha256").hexdigest() != sha256:
                    raise ValueError(f"PDF identity verification failed for {name}")
            reader = reader_type(str(path))
            last = max(page for row in sections for page in row["pages"])
            folder = args.docling/Path(name).stem if args.docling else None
            assign(reader,sections,docling_marks(folder,last,sha256))
            for row in sections:
                out.write(json.dumps(row,ensure_ascii=True)+"\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
