"""Count the publisher structure each phone PDF carries: an outline (bookmarks, read by PDFium) and a printed table of
contents (found by code in the cached Docling conversion; no models). Input for the phase-2 outline/TOC-first plan.

    tools\\.venv\\Scripts\\python -I tools/library/structure_census.py --kit tools/kit \\
        --docling tools/library/out/docling --out tools/library/out/structure-census.json

Definitions (fixed before counting):
- outline: at least one bookmark. Usable outline: at least 3 bookmarks that resolve to a page, on at least 2 pages.
- printed TOC: a "Contents" / "Table of contents" heading or a Docling document_index table in the first 30 pages,
  followed (same page and the next 2) by at least 3 entries of title + page number. Reconcilable TOC: at least half
  of those entries name a heading the layout model found later in the document (same words, or one title the
  start of the other when both are 13+ characters long).
Only fully converted documents (every page range converted from this exact file) are counted for the TOC.
Streams one Docling file at a time.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))   # python -I does not add the script's folder

import headings  # noqa: E402
import sections  # noqa: E402


CONTENTS = re.compile(r"^(?:table\s+of\s+)?contents\b\W*$", re.I)
# A page number, possibly with its dot leader attached: "6", "....6", "4-1", "iv" (lower-case Roman numerals up to 39).
PAGE = re.compile(r"^[.·…_]*(\d{1,4}(?:[-–]\d{1,3})?|(?=[ivx])x{0,3}(?:ix|iv|v?i{0,3}))$")
LEADER = re.compile(r"^[.·…_]+$")
TOC_PAGES = 30


def outline_counts(path):
    import pypdfium2
    with pypdfium2.PdfDocument(str(path)) as pdf:
        items = []
        for bookmark in pdf.get_toc(max_depth=15):
            dest = bookmark.get_dest()
            index = dest.get_index() if dest is not None else None
            items.append((bookmark.level, index if index is not None and 0 <= index < len(pdf) else None))
        resolved = [index for _, index in items if index is not None]
        return {"pages": len(pdf), "bookmarks": len(items), "resolved": len(resolved),
                "bookmark_pages": len(set(resolved)), "depth": max((level + 1 for level, _ in items), default=0)}


def entries_in(text):
    """(title, page) pairs in one block of contents text, read token by token (linear in the text)."""
    entries, title = [], []
    for token in text.split():
        page = PAGE.match(token)
        if page and page[1] and title:
            name = " ".join(title).strip(" .·…_")
            if len(re.findall(r"[A-Za-z]", name)) >= 2:
                entries.append((name, page[1]))
            title = []
        elif not (page and page[1]) and not LEADER.match(token):
            title.append(token)
    return entries


def toc_counts(folder, sha256):
    """Printed TOC entries and how many name a later heading; None when the document is not fully converted."""
    converted = sections.converted_pages(folder)
    if converted is None:
        return None
    pages, total, _ = converted
    if not total or pages != set(range(1, total + 1)):
        return None
    expected = int(sha256[-16:], 16)
    entries, toc_page, found = [], None, []
    for first, _, path in sections.docling_files(folder, sha256):
        document = json.loads(path.read_text(encoding="utf-8"))
        if document.get("origin", {}).get("binary_hash") != expected:
            return None
        for collection, item in ordered_items(document):
            page = min((prov["page_no"] for prov in item.get("prov", [])), default=0)
            label = item.get("label")
            value = " ".join((item.get("orig") or item.get("text") or "").split())
            if toc_page is None and page <= TOC_PAGES and (
                    label == "document_index" or (collection == "texts" and CONTENTS.match(value))):
                toc_page = page
            if toc_page is not None and toc_page <= page <= toc_page + 2:
                if collection == "tables":
                    for row in table_rows(item):
                        entries += entries_in(" ".join(row))
                elif label not in ("section_header", "title", "page_header", "page_footer"):
                    entries += entries_in(value)
            if collection == "texts" and label in ("section_header", "title") and page > (toc_page or 0):
                found.append(headings.key(value))
        del document
    if toc_page is None:
        return {"toc": False, "entries": 0, "resolved": 0}
    later = {heading for heading in found if heading}
    long = [heading for heading in later if len(heading) >= 13]
    resolved = sum(named(headings.key(title), later, long) for title, _ in entries)
    return {"toc": True, "toc_page": toc_page, "entries": len(entries), "resolved": resolved}


def named(title, later, long):
    """headings.enough_match against every later heading key, with the keys computed once."""
    if not title:
        return False
    if title in later:
        return True
    return len(title) >= 13 and any(heading.startswith(title + " ") or title.startswith(heading + " ")
                                    for heading in long)


def ordered_items(document):
    def walk(children):
        for ref in children:
            collection, item = sections.resolve(document, ref["$ref"])
            yield collection, item
            if collection in ("groups", "texts"):
                yield from walk(item.get("children", []))
    yield from walk(document["body"]["children"])


def table_rows(item):
    data = item["data"]
    rows = [[""] * data["num_cols"] for _ in range(data["num_rows"])]
    for cell in data["table_cells"]:
        rows[cell["start_row_offset_idx"]][cell["start_col_offset_idx"]] = cell.get("text") or ""
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--kit", type=Path, required=True)
    parser.add_argument("--docling", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--tuning", type=Path, default=Path(__file__).with_name("parse-sample") / "heading-split.json")
    args = parser.parse_args()
    plan = json.loads((args.kit / "phone-plan.json").read_text(encoding="utf-8"))
    tuning = {entry["doc"] for entry in json.loads(args.tuning.read_text(encoding="utf-8"))["tuning"]}
    documents = []
    for item in plan["items"]:
        name = item["phone"]
        if not (name.startswith("docs/") and name.lower().endswith(".pdf")):
            continue
        row = {"doc": name, "tuning": name in tuning}
        try:
            row["outline"] = outline_counts(args.kit / item["pc"])
        except Exception as error:      # noqa: BLE001 - a file PDFium cannot open is counted, not fatal
            row["outline_error"] = type(error).__name__
        row["printed_toc"] = toc_counts(args.docling / Path(name.rsplit("/", 1)[1]).stem, item["sha256"])
        documents.append(row)
        print(json.dumps(row, ensure_ascii=True), flush=True)
    # Tuning documents the current plan replaced (an older edition) are still counted in the tuning summary.
    import heading_audit
    listed = {row["doc"] for row in documents}
    for name, sha256 in sorted({(page["doc"], page["sha256"]) for page in heading_audit.frozen_pages("tuning")}):
        if name in listed:
            continue
        path = heading_audit.source_pdf(args.kit, {}, name, sha256)
        row = {"doc": name, "tuning": True, "off_plan": True, "outline": outline_counts(path),
               "printed_toc": toc_counts(args.docling / Path(name.rsplit("/", 1)[1]).stem, sha256)}
        documents.append(row)
        print(json.dumps(row, ensure_ascii=True), flush=True)

    def summary(rows):
        counts = Counter(documents=len(rows))
        for row in rows:
            outline = row.get("outline") or {}
            has_outline = outline.get("bookmarks", 0) > 0
            usable = outline.get("resolved", 0) >= 3 and outline.get("bookmark_pages", 0) >= 2
            counts["outline"] += has_outline
            counts["outline_usable"] += usable
            counts["outline_unreadable"] += "outline_error" in row
            toc = row["printed_toc"]
            if toc is None:
                continue
            counts["converted"] += 1
            parseable = toc["toc"] and toc["entries"] >= 3
            reconcilable = parseable and 2 * toc["resolved"] >= toc["entries"]
            counts["converted_outline_usable"] += usable
            counts["printed_toc"] += toc["toc"]
            counts["printed_toc_parseable"] += parseable
            counts["printed_toc_reconcilable"] += reconcilable
            counts["converted_usable_outline_or_reconcilable_toc"] += usable or reconcilable
            counts["converted_neither"] += not (usable or reconcilable)
        return dict(counts)

    result = {"definitions": __doc__.split("Definitions (fixed before counting):")[1].strip(),
              "library": summary([row for row in documents if not row.get("off_plan")]),
              "tuning": summary([row for row in documents if row["tuning"]]),
              "documents": documents}
    args.out.write_text(json.dumps(result, indent=1, ensure_ascii=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"library": result["library"], "tuning": result["tuning"]}, indent=1))


if __name__ == "__main__":
    main()
