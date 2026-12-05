#!/usr/bin/env python3
"""Compare the kit's PC and PdfBox-Android text caches without opening PDFs."""

import argparse
from bisect import bisect_left
from collections import Counter
import csv
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from itertools import groupby, zip_longest
import json
from pathlib import Path
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[2]
CORPORA = ("kit-coverage-v1.json", "kit-coverage-v1-holdout.json", "kit-questions.json")
FOCUS = (
    "PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf",
    "PeaceCorps-Backyard-Rabbit-Production-R0041-2014.pdf",
    "WHO-ICRC-Basic-Emergency-Care-2018.pdf",
    "USDA-Complete-Guide-to-Home-Canning-2015.pdf",
)
LIGATURES = "\ufb01\ufb02\ufb00\ufb03\ufb04"
HYPHENS = "\u2010\u2011\u00ad\u2212"
# Android java.util.regex uses ICU whitespace. Include NBSP explicitly as in
# KitRetrievalEvalTest.WHITESPACE.
WHITESPACE = re.compile(r"[\x09-\x0d \x85\xa0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]+")
SIMPLE_TOKEN = re.compile(r"[A-Za-z0-9\x80-\U0010ffff]+")
ASCII_FOLD = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")
# These are the additional Unicode characters Kotlin ignoreCase matches to
# ASCII letters. Unicode casefold would incorrectly expand ligatures.
ANCHOR_FOLD = ASCII_FOLD | str.maketrans("\u0130\u0131\u017f\u212a", "iisk")


def normalize_anchor(text):
    return WHITESPACE.sub(" ", text).strip()


def read_pages(path, *, strict=True):
    errors = "strict" if strict else "replace"
    pages = path.read_text(encoding="utf-8", errors=errors).split("\f")
    if pages[-1] == "" and len(pages) > 1:
        pages.pop()
    return pages


def inventory(docs):
    found = {}
    for path in sorted(docs.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".pdf", ".md", ".markdown", ".txt"}:
            continue
        key = path.name.lower()
        if key in found:
            raise ValueError(f"Ambiguous cache basename: {found[key]} and {path}")
        found[key] = path
    return {path.name: path for path in found.values()}


def character_similarity(left, right):
    """Return 2*LCS/(len(left)+len(right)), using bit sets for the LCS rows."""
    if left == right:
        return 1.0
    if not left or not right:
        return 0.0
    if len(left) > len(right):
        left, right = right, left
    positions = {}
    for index, char in enumerate(left):
        positions[char] = positions.get(char, 0) | (1 << index)
    row = 0
    for char in right:
        matches = row | positions.get(char, 0)
        row = matches & ~(matches - ((row << 1) | 1))
    return 2 * row.bit_count() / (len(left) + len(right))


def token_part(char):
    if char.isalpha():
        return "letter"
    if not char.isascii():
        return "joiner"
    return "other"


@dataclass
class TextCounts:
    replacements: int = 0
    glued_runs: int = 0
    joiners: Counter = field(default_factory=Counter)
    ligatures: int = 0
    hyphens: int = 0
    hidden_occurrences: int = 0
    hidden_terms: int = 0
    without_document_prefix: int = 0
    replacements_in_long_runs: int = 0
    replacement_prefix_loss: int = 0


def text_counts(pages, *, estimate_prefix_loss=False):
    counts = TextCounts()
    terms = set()
    hidden = Counter()
    for page in pages:
        counts.replacements += page.count("\ufffd")
        if estimate_prefix_loss:
            counts.replacements_in_long_runs += sum(len(run) for run in re.findall(r"\ufffd{4,}", page))
        counts.ligatures += sum(page.count(char) for char in LIGATURES)
        counts.hyphens += sum(page.count(char) for char in HYPHENS)
        for match in SIMPLE_TOKEN.finditer(page):
            token = match.group()
            folded = token.translate(ASCII_FOLD) if estimate_prefix_loss else ""
            if estimate_prefix_loss:
                terms.add(folded)
            if token.isascii() or token.isalpha():
                continue
            parts = [(kind, "".join(chars)) for kind, chars in groupby(token, key=token_part)]
            if estimate_prefix_loss and "\ufffd" in token:
                for (left, separator), (right, word) in zip(parts, parts[1:]):
                    if left == "joiner" and right == "letter" and "\ufffd" in separator:
                        counts.replacement_prefix_loss += not folded.startswith(word.translate(ASCII_FOLD))
            in_glued_run = False
            for index in range(1, len(parts) - 1):
                kind, separator = parts[index]
                joins_letters = kind == "joiner" and parts[index - 1][0] == parts[index + 1][0] == "letter"
                if not joins_letters:
                    if kind != "letter":
                        in_glued_run = False
                    continue
                if not in_glued_run:
                    counts.glued_runs += 1
                in_glued_run = True
                counts.joiners.update(separator)
                if estimate_prefix_loss:
                    word = parts[index + 1][1].translate(ASCII_FOLD)
                    if not folded.startswith(word):
                        hidden[word] += 1
    if estimate_prefix_loss:
        vocabulary = sorted(terms)
        counts.hidden_occurrences = hidden.total()
        counts.hidden_terms = len(hidden)
        for word in hidden:
            pos = bisect_left(vocabulary, word)
            if pos == len(vocabulary) or not vocabulary[pos].startswith(word):
                counts.without_document_prefix += 1
    return counts


@dataclass
class PageComparison:
    number: int
    pc_length: int | None
    pdfbox_length: int | None
    similarity: float | None


def compare_pages(pc, pdfbox):
    comparisons = []
    for number, (left, right) in enumerate(zip_longest(pc, pdfbox), 1):
        left = normalize_anchor(left) if left is not None else None
        right = normalize_anchor(right) if right is not None else None
        score = character_similarity(left, right) if left is not None and right is not None else None
        comparisons.append(PageComparison(
            number,
            len(left) if left is not None else None,
            len(right) if right is not None else None,
            score,
        ))
    return comparisons


def nearest_passage(phrase, pages):
    """Find a similar excerpt using the longest contiguous block as a seed."""
    needle = phrase.translate(ANCHOR_FOLD)
    best = (0.0, None, "")
    matcher = SequenceMatcher(None, "", needle, autojunk=False)
    for number, page in enumerate(pages, start=1):
        if not page:
            continue
        folded = page.translate(ANCHOR_FOLD)
        start = folded.find(needle)
        if start != -1:
            return 1.0, number, page[start:start + len(phrase)]
        matcher.set_seq1(folded)
        block = matcher.find_longest_match()
        if not block.size:
            continue
        start = max(0, block.a - block.b)
        for candidate_start in range(max(0, start - 1), start + 2):
            end = candidate_start + len(needle)
            excerpt = page[candidate_start:end].strip()
            score = character_similarity(needle, folded[candidate_start:end].strip())
            if score > best[0]:
                best = score, number, excerpt
    return best


def nearest_anchor(phrase, pages, source_page):
    if source_page and 1 <= source_page <= len(pages):
        page = pages[source_page - 1]
        needle = phrase.translate(ANCHOR_FOLD)
        folded = page.translate(ANCHOR_FOLD)
        seed = SequenceMatcher(None, folded, needle, autojunk=False).find_longest_match()
        if seed.size >= 4:
            start = max(0, seed.a - seed.b - 65)
            end = seed.a - seed.b + len(needle) + 65
            local = folded[start:end]
            blocks = [block for block in SequenceMatcher(None, local, needle, autojunk=False).get_matching_blocks()
                      if block.size >= 4]
            first, last = blocks[0], blocks[-1]
            left, right = first.a, last.a + last.size
            return character_similarity(needle, local[left:right]), source_page, page[start + left:start + right]
    return nearest_passage(phrase, pages)


@dataclass
class DocumentAudit:
    name: str
    pc: TextCounts | None
    pdfbox: TextCounts | None
    pages: list
    mean: float | None
    worst: PageComparison | None
    empty_pc: list
    empty_pdfbox: list


def audit_documents(docs, kit):
    pc_cache, pdfbox_cache = kit / ".textcache", kit / ".textcache-pdfbox"
    rows = []
    for name, path in docs.items():
        if path.suffix.lower() != ".pdf":
            continue
        pc_path, pdfbox_path = pc_cache / f"{name}.txt", pdfbox_cache / f"{name}.txt"
        pc = read_pages(pc_path, strict=False) if pc_path.is_file() else None
        pdfbox = read_pages(pdfbox_path) if pdfbox_path.is_file() else None
        priority = name in FOCUS
        pc_counts = text_counts(pc, estimate_prefix_loss=priority) if pc is not None else None
        pdfbox_counts = text_counts(pdfbox, estimate_prefix_loss=priority) if pdfbox is not None else None
        comparison = compare_pages(pc or [], pdfbox or [])
        scored = [page for page in comparison if page.similarity is not None]
        mean = sum(page.similarity for page in scored) / len(scored) if scored else None
        worst = min(scored, key=lambda page: page.similarity, default=None)
        empty_pc = [page.number for page in scored if page.pc_length == 0 and page.pdfbox_length]
        empty_pdfbox = [page.number for page in scored if page.pdfbox_length == 0 and page.pc_length]
        rows.append(DocumentAudit(name, pc_counts, pdfbox_counts, comparison, mean, worst, empty_pc, empty_pdfbox))
    rows.sort(key=lambda row: (row.mean is None, row.mean or 0, row.name))
    return rows


def audit_anchors(docs, kit, eval_folder):
    expected = {}
    totals = {corpus: Counter() for corpus in CORPORA}
    for corpus in CORPORA:
        rows = json.loads((eval_folder / corpus).read_text(encoding="utf-8"))["cases"]
        for row in rows:
            filename, phrase = row["expected_file"], row["expected_phrase"]
            if filename is None and phrase is None:
                totals[corpus]["no_anchor"] += 1
                continue
            if not filename or not phrase:
                raise ValueError(f"Incomplete anchor in {corpus}: {row['id']}")
            if not phrase.isascii():
                raise ValueError(f"Anchor requires extended case handling in {corpus}: {row['id']}")
            totals[corpus]["expected"] += 1
            expected.setdefault(filename, []).append((corpus, row))

    failures = []
    for filename, rows in expected.items():
        path = docs.get(filename)
        if path is None:
            pages = None
        elif path.suffix.lower() == ".pdf":
            cache_path = kit / ".textcache-pdfbox" / f"{filename}.txt"
            pages = read_pages(cache_path) if cache_path.is_file() else None
        else:
            pages = [path.read_text(encoding="utf-8", errors="replace")]
        if pages is None:
            for corpus, row in rows:
                failures.append((corpus, row, None, None, "", "missing source or PdfBox cache"))
            continue
        normalized = [normalize_anchor(page) for page in pages]
        folded = [page.translate(ANCHOR_FOLD) for page in normalized]
        whole_doc = " ".join(page for page in folded if page)
        for corpus, row in rows:
            phrase = normalize_anchor(row["expected_phrase"])
            needle = phrase.translate(ANCHOR_FOLD)
            if any(needle in page for page in folded):
                totals[corpus]["present"] += 1
                continue
            if needle in whole_doc:
                totals[corpus]["present"] += 1
                totals[corpus]["cross_page"] += 1
                continue
            score, number, excerpt = nearest_anchor(phrase, normalized, row.get("source_page"))
            failures.append((corpus, row, score, number, excerpt, "no exact match"))
    failures.sort(key=lambda item: (CORPORA.index(item[0]), item[1]["id"]))
    return totals, failures


def report_value(value):
    return "—" if value is None else str(value)


def report_pair(left, right):
    return f"{report_value(left)} / {report_value(right)}"


def format_excerpt(value):
    return value.replace("\\", "\\\\").replace("|", "\\|").replace(chr(96), "\\" + chr(96))


def write_audit(output, docs, rows, anchor_results):
    def emit(value=""):
        print(value, file=output)

    plain = Counter(path.suffix.lower() for path in docs.values() if path.suffix.lower() != ".pdf")
    plain_counts = ", ".join(f"{count} {suffix}" for suffix, count in sorted(plain.items()))
    emit("## Cache comparison")
    emit()
    emit(f"Found {len(rows)} kit PDFs and {sum(plain.values())} Markdown and text files ({plain_counts}). "
         f"PdfBox cache available for {sum(row.pdfbox is not None for row in rows)}/{len(rows)} PDFs "
         f"and old PC cache available for {sum(row.pc is not None for row in rows)}/{len(rows)}. "
         "The original Markdown and text bytes are shared by both extraction paths. "
         "The anchor check reads those original UTF-8 files directly.")
    emit()
    emit("Counts are old PC / PdfBox. A glued run joins Unicode letter groups with one or more non-ASCII "
         "non-letters. Counts include legitimate typographic punctuation. Ligatures are U+FB01, U+FB02, "
         "U+FB00, U+FB03 and U+FB04. Hyphen variants are U+2010, U+2011, U+00AD and U+2212.")
    emit()
    emit("Page similarity is twice the code-point longest common subsequence length divided by the combined "
         "length after whitespace collapse. Empty pages score 100% against each other. The mean weights every "
         "matched page equally, and the table sorts from lowest mean upward. A dash means the input or "
         "comparison was unavailable. Page numbers are one-based PDF positions.")
    emit()
    emit("| Source | Pages | U+FFFD | Glued runs | Ligatures | Hyphen variants | Empty PC only | Empty PdfBox only | Mean similarity | Lowest page |")
    emit("| --- | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: | --- |")
    for row in rows:
        cells = [row.name, report_pair(
            sum(page.pc_length is not None for page in row.pages) if row.pc is not None else None,
            sum(page.pdfbox_length is not None for page in row.pages) if row.pdfbox is not None else None,
        )]
        for metric in ("replacements", "glued_runs", "ligatures", "hyphens"):
            cells.append(report_pair(getattr(row.pc, metric, None), getattr(row.pdfbox, metric, None)))
        for empty in (row.empty_pc, row.empty_pdfbox):
            cells.append((", ".join(map(str, empty)) or "0") if row.mean is not None else "—")
        cells.extend([
            f"{row.mean:.1%}" if row.mean is not None else "—",
            f"p{row.worst.number} {row.worst.similarity:.1%}" if row.worst is not None else "—",
        ])
        emit("| " + " | ".join(cells) + " |")

    emit()
    emit("## Four documents with the most replacement characters in the old cache")
    emit()
    emit("FTS4 simple stores each glued run in one token. The prefix-loss estimate counts post-separator "
         "letter-group occurrences that cannot match their containing token by the prefix search in "
         "TextUtil. Distinct terms with no matching token prefix anywhere in that extraction appear in "
         "the last column. This estimate uses document text and does not model device chunk boundaries.")
    emit()
    emit("| Source | Old PC U+FFFD | PdfBox U+FFFD | Old PC hidden occurrences / distinct | PdfBox hidden occurrences / distinct | Distinct absent even as document token prefixes (PC / PdfBox) |")
    emit("| --- | ---: | ---: | ---: | ---: | ---: |")
    priority = {row.name: row for row in rows if row.name in FOCUS}
    for name in FOCUS:
        row = priority.get(name)
        if row is None:
            continue
        pc, box = row.pc, row.pdfbox
        cells = [
            name, report_value(getattr(pc, "replacements", None)), report_value(getattr(box, "replacements", None)),
            report_pair(getattr(pc, "hidden_occurrences", None), getattr(pc, "hidden_terms", None)),
            report_pair(getattr(box, "hidden_occurrences", None), getattr(box, "hidden_terms", None)),
            report_pair(getattr(pc, "without_document_prefix", None), getattr(box, "without_document_prefix", None)),
        ]
        emit("| " + " | ".join(cells) + " |")

    emit()
    emit("A replacement-run count covers U+FFFD characters in consecutive groups of four or more. "
         "The U+FFFD-only prefix-loss estimate also counts a letter group after leading U+FFFD "
         "when its full spelling cannot match the token containing it.")
    emit()
    emit("| Source | U+FFFD in long runs (PC / PdfBox) | Hidden word occurrences after U+FFFD (PC / PdfBox) |")
    emit("| --- | ---: | ---: |")
    for name, row in priority.items():
        runs = report_pair(getattr(row.pc, "replacements_in_long_runs", None),
                           getattr(row.pdfbox, "replacements_in_long_runs", None))
        lost = report_pair(getattr(row.pc, "replacement_prefix_loss", None),
                           getattr(row.pdfbox, "replacement_prefix_loss", None))
        emit(f"| {name} | {runs} | {lost} |")

    emit()
    emit("| Source | PdfBox characters between letter groups |")
    emit("| --- | --- |")
    for name in FOCUS:
        row = priority.get(name)
        if row is None or row.pdfbox is None:
            continue
        joiners = ", ".join(
            f"U+{ord(char):04X} {unicodedata.name(char, 'UNNAMED')} ({count})"
            for char, count in row.pdfbox.joiners.most_common()
        )
        emit(f"| {name} | {joiners or '0'} |")

    totals, failures = anchor_results
    emit()
    emit("## Anchor parity")
    emit()
    emit("Exact matching uses the case-insensitive, whitespace-collapsed comparison in KitRetrievalEvalTest. "
         "A document-level match can span page breaks. Nearest excerpts are approximate alignments within "
         "the expected source. Anchor presence measures extraction coverage.")
    emit()
    emit("| Corpus | Present / expected | Cross-page matches | Cases without an anchor |")
    emit("| --- | ---: | ---: | ---: |")
    for corpus, counts in totals.items():
        emit(f"| {corpus} | {counts['present']} / {counts['expected']} | {counts['cross_page']} | {counts['no_anchor']} |")
    if not failures:
        return
    emit()
    emit("| Corpus | Case | Source | Expected phrase | Nearest extracted text |")
    emit("| --- | --- | --- | --- | --- |")
    for corpus, row, score, number, excerpt, reason in failures:
        nearest = f"p{number}, {score:.0%}: {format_excerpt(excerpt)}" if excerpt else reason
        emit(f"| {corpus} | {row['id']} | {row['expected_file']} | "
             f"{format_excerpt(normalize_anchor(row['expected_phrase']))} | {nearest} |")


def write_page_details(output, rows):
    writer = csv.writer(output, delimiter="\t")
    writer.writerow(("filename", "pdf_page", "pc_characters", "pdfbox_characters", "similarity"))
    for row in rows:
        for page in row.pages:
            score = f"{page.similarity:.6f}" if page.similarity is not None else ""
            writer.writerow((row.name, page.number, page.pc_length, page.pdfbox_length, score))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit", type=Path, required=True, help="kit root containing docs and both caches")
    parser.add_argument("--output", type=Path, help="write the Markdown audit to this path instead of stdout")
    parser.add_argument("--page-output", type=Path, help="optionally write one TSV row per PDF page")
    args = parser.parse_args()
    if not (args.kit / "docs").is_dir():
        parser.error(f"Missing kit docs directory: {args.kit / 'docs'}")
    docs = inventory(args.kit / "docs")
    rows = audit_documents(docs, args.kit)
    anchor_results = audit_anchors(docs, args.kit, ROOT / "tools" / "model-eval")
    if args.output:
        with args.output.open("w", encoding="utf-8", newline="\n") as output:
            write_audit(output, docs, rows, anchor_results)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        write_audit(sys.stdout, docs, rows, anchor_results)
    if args.page_output:
        with args.page_output.open("w", encoding="utf-8", newline="") as output:
            write_page_details(output, rows)
    missing_pdfbox = sum(row.pdfbox is None for row in rows)
    if missing_pdfbox:
        print(f"PdfBox cache missing for {missing_pdfbox} of {len(rows)} kit PDFs.", file=sys.stderr)
    return 1 if missing_pdfbox else 0


if __name__ == "__main__":
    raise SystemExit(main())
