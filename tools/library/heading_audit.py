"""Diagnose frozen sample heading misses without changing the gold."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from contextlib import closing
import hashlib
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))   # python -I does not add the script's folder

import headings  # noqa: E402
import score_parse as scoring  # noqa: E402


SAMPLE = Path(__file__).with_name("parse-sample")


def apply_corrections(pages, payload, partition, gold_sha256):
    """Recorded tuning-gold corrections (parse-sample/tuning-corrections.json), applied to the selected pages.
    Fail closed: only the tuning partition, only the frozen gold they were written against, and every entry must
    name the exact frozen value it replaces."""
    if partition != payload["partition"] or payload["gold_sha256"] != gold_sha256:
        raise ValueError("gold corrections do not belong to this partition or frozen gold")
    index = {(page["doc"], page["page"]): page for page in pages}
    for entry in payload["corrections"]:
        page = index.get((entry["doc"], entry["page"]))
        if page is None:
            raise ValueError(f"gold correction outside the {partition} pages: {entry['doc']} p.{entry['page']}")
        item = page[entry["target"]][entry["index"]]
        if entry["field"] not in ("path", "anchor") or item[entry["field"]] != entry["from"]:
            raise ValueError(f"gold correction does not match the frozen value: {entry['doc']} p.{entry['page']}")
        item[entry["field"]] = entry["to"]
    return pages


def frozen_pages(partition):
    split = headings.read_json(SAMPLE / "heading-split.json")
    blob = subprocess.check_output([
        "git", "show", f"{split['gold_commit']}:tools/library/parse-sample/gold.json",
    ])
    if hashlib.sha256(blob).hexdigest() != split["gold_sha256"]:
        raise ValueError("frozen gold checksum mismatch")
    selected = {(entry["doc"], page) for entry in split[partition] for page in entry["pages"]}
    result = [page for page in json.loads(blob)["pages"] if (page["doc"], page["page"]) in selected]
    if len(result) != len(selected) or len(selected) != 30:
        raise ValueError("unexpected gold selection")
    if partition == "tuning":
        apply_corrections(result, headings.read_json(SAMPLE / "tuning-corrections.json"), partition,
                          split["gold_sha256"])
    return result


def source_pdf(kit, plan, name, sha256):
    if name in plan:
        return kit / plan[name]
    candidates = (path for path in (kit / "library" / "files").rglob(Path(name).name)
                  if path.is_file())
    for path in candidates:
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() == sha256:
                return path
    raise ValueError(f"missing frozen PDF: {name}")


def build_sections(pages, kit, docling, split_headings=False):
    import pypdfium2

    loader = Path(__file__).resolve().parents[1] / "kit" / "kit.py"
    reader_type = runpy.run_path(str(loader))["pypdf_module"]().PdfReader
    plan = {row["phone"]: row["pc"] for row in headings.read_json(kit / "phone-plan.json")["items"]}
    grouped = defaultdict(list)
    for page in pages:
        grouped[page["doc"]].append(page)
    output = {}
    for name, marks in grouped.items():
        source = source_pdf(kit, plan, name, marks[0]["sha256"])
        with source.open("rb") as pdf:
            sha = hashlib.file_digest(pdf, "sha256").hexdigest()
        if {page["sha256"] for page in marks} != {sha}:
            raise ValueError(f"source checksum mismatch: {name}")
        sections = []
        reader = reader_type(str(source))
        last = max(page["page"] for page in marks)
        folder = docling / Path(name).stem if docling else None
        model = headings.docling_marks(folder, last, sha)
        with pypdfium2.PdfDocument(str(source)) as pdf:
            for mark in marks:
                number = mark["page"]
                with closing(pdf[number - 1]) as page, closing(page.get_textpage()) as text:
                    raw = text.get_text_range(0, text.count_chars())
                    boundary_keys = set()
                    if split_headings:
                        printed, _ = headings.source_marks(reader.pages[number - 1], number)
                        candidates = [*printed, *model[number]]
                        boundary_keys = {headings.key(item.text) for item in candidates
                                         if item.level is not None or item in model[number]}
                    for start, end in headings.block_spans(raw, boundary_keys):
                        block = raw[start:end]
                        rects = []
                        for i in range(start, end):
                            if not raw[i].isspace():
                                char = pypdfium2.raw.FPDFText_GetCharIndexFromTextIndex(text, i)
                                if char >= 0:
                                    rects.append(text.get_charbox(char))
                        if not rects:
                            continue
                        left = min(r[0] for r in rects)
                        bottom = min(r[1] for r in rects)
                        right = max(r[2] for r in rects)
                        top = max(r[3] for r in rects)
                        sections.append({"pages": [number], "boxes": [[number, left, top, right, bottom]],
                                         "text": block, "kind": "prose"})
        if sections:
            headings.assign(reader, sections, model)
        for mark in marks:
            number = mark["page"]
            output[name, number] = [row for row in sections if row["pages"] == [number]]
    return output


def docling_sections(pages, kit, docling, stats=None):
    """The Docling section records (sections.document_rows) of each sampled document, read up to its last sampled
    page; a row is listed on every page it covers."""
    import sections as records

    loader = Path(__file__).resolve().parents[1] / "kit" / "kit.py"
    reader_type = runpy.run_path(str(loader))["pypdf_module"]().PdfReader
    plan = {row["phone"]: row["pc"] for row in headings.read_json(kit / "phone-plan.json")["items"]}
    grouped = defaultdict(list)
    for page in pages:
        grouped[page["doc"]].append(page)
    output = {}
    for name, marks in grouped.items():
        sha = marks[0]["sha256"]
        source = source_pdf(kit, plan, name, sha)
        with source.open("rb") as pdf:
            if hashlib.file_digest(pdf, "sha256").hexdigest() != sha:
                raise ValueError(f"source checksum mismatch: {name}")
        last = max(page["page"] for page in marks)
        rows = records.document_rows(name, sha, source, docling / Path(name).stem, reader_type(str(source)),
                                     last_page=last, stats=stats)
        for mark in marks:
            output[name, mark["page"]] = [row for row in rows if mark["page"] in row["pages"]]
    return output


# A leading publisher number: "Chapter 4", "4-1.", "2.3", "IV." (a bare Roman numeral needs its "." or ")", so that
# words such as "Mild" or "Civil" are not read as numbers).
LEAF_NUMBER = re.compile(r"^(?:(?:chapter|section|appendix|part)\s+(\d+(?:[.\-‐‑‒–—]\d+)*|[ivxlcdm]+)[.):]?"
                         r"|(\d+(?:[.\-‐‑‒–—]\d+)*)[.)]?|([ivxlcdm]+)[.)])\s+", re.I)


def spelling(heading):
    # Used only to describe misses. The published scorer still grades the real path.
    return "".join(scoring.tokens(LEAF_NUMBER.sub("", heading)))


def leaf_number(heading):
    """The publisher's number at the start of a heading ("4-1", "4", "iv"), or None."""
    match = LEAF_NUMBER.match(heading)
    if not match:
        return None
    return re.sub(r"[‐‑‒–—]", "-", next(group for group in match.groups() if group).casefold())


def same_leaf(left, right):
    """Same title wording; when both carry a number, the same number ("4-1. Purpose" is not "4-2. Purpose")."""
    numbers = leaf_number(left), leaf_number(right)
    return spelling(left) == spelling(right) and (None in numbers or numbers[0] == numbers[1])


def classify(wanted, candidates):
    paths = {scoring.path_signature(path) for path in candidates}
    expected = scoring.path_signature(wanted)
    if not paths:
        return "1 unaligned"
    if paths == {expected}:
        return "exact"
    if len(paths) != 1:
        return "2d ambiguous paths"
    observed = next(iter(paths))
    same_words = scoring.tokens(" ".join(expected)) == scoring.tokens(" ".join(observed))
    same_titles = len(expected) == len(observed) and all(map(same_leaf, expected, observed))
    if same_words or same_titles:
        return "2c spelling"
    if len(expected) != len(observed):
        shorter, longer = sorted((expected, observed), key=len)
        if shorter == longer[:len(shorter)]:
            return "2a depth"
    if expected and observed and same_leaf(expected[-1], observed[-1]):
        return "2b ancestor"
    return "2d heading"


def audit(pages, sections, match):
    counts = Counter()
    misses = defaultdict(list)
    for page in pages:
        rows = sections[page["doc"], page["page"]]
        tables = scoring.table_links(page["tables"], [row for row in rows if row["kind"] == "table"])
        table_index = warning_index = 0
        for passage in page["passages"]:
            if passage["kind"] == "table":
                table = tables.get(table_index)
                matched = [table] if table and scoring.visible_as_one_table(
                    page["tables"][table_index]["rows"], table) else []
                table_index += 1
            elif passage["kind"] == "warning":
                warning = page["warnings"][warning_index]
                matched = [row for row in rows if scoring.exact(warning["text"]) in scoring.exact(row["text"])]
                warning_index += 1
            elif "exact" in passage:
                matched = [row for row in rows if scoring.exact(passage["exact"]) in scoring.exact(row["text"])]
            else:
                matched = [row for row in rows if match(passage["anchor"], row["text"])]
            paths = [row["path"] for row in matched]
            issue = classify(passage["path"], paths)
            if issue == "1 unaligned" and passage["kind"] == "table" and not tables:
                issue = "1 unaligned table (no table record)"
            counts[issue] += 1
            if issue != "exact":
                misses[issue].append({"doc": page["doc"], "page": page["page"], "kind": passage["kind"],
                                      "gold": passage["path"], "output": paths})
    return dict(counts), dict(misses)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("partition", choices=["tuning", "holdout"])
    parser.add_argument("--kit", type=Path, required=True)
    parser.add_argument("--docling", type=Path)
    parser.add_argument("--sections", type=Path, help="read the saved section rows instead of extracting")
    parser.add_argument("--save-sections", type=Path)
    parser.add_argument("--split-headings", action="store_true")
    parser.add_argument("--records", choices=["docling", "pdfium"], default="pdfium",
                        help="docling: the Docling section records (sections.py), tables included; pdfium: the "
                             "PDFium line-block harness (no table records)")
    parser.add_argument("--examples", action="store_true")
    args = parser.parse_args()
    pages = frozen_pages(args.partition)
    stats = Counter()
    if args.sections:
        sections = {(doc, page): rows for doc, page, rows in headings.read_json(args.sections)}
    elif args.records == "docling":
        if not args.docling:
            parser.error("--records docling needs --docling")
        sections = docling_sections(pages, args.kit, args.docling, stats)
        print(json.dumps(dict(stats)), file=sys.stderr)
    else:
        sections = build_sections(pages, args.kit, args.docling, args.split_headings)
    if args.save_sections:
        args.save_sections.write_text(json.dumps([[*key, rows] for key, rows in sections.items()]),
                                      encoding="utf-8")
    counts, misses = audit(pages, sections, scoring.anchor_found)
    print(json.dumps(counts))
    if args.examples:
        for issue, entries in misses.items():
            print(issue, json.dumps(entries[:5]))


if __name__ == "__main__":
    main()
