"""Estimate cross-column sentence interruptions with offline Xpdf -layout."""

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from pathlib import Path
import re
import shutil
import subprocess
import unicodedata

from audit import read_pages
from extract import DEFAULT_KIT, pdfs_under


GAP = re.compile(r" {3,}")
LETTER_WORD = re.compile(r"[^\W\d_]+")
ANCHOR_WORDS = 4
MIN_ALIGNED_ROWS = 4
MIN_INTERRUPTED_JOINS = 2


def words(text):
    return LETTER_WORD.findall(unicodedata.normalize("NFKC", text).casefold())


def prose(fragment):
    return len(fragment.strip()) >= 16 and len(words(fragment)) >= ANCHOR_WORDS


def possible_gutters(lines):
    """Count rows containing two long fragments separated by the same gap."""
    support = Counter()
    for line in lines:
        for gap in GAP.finditer(line):
            if prose(line[:gap.start()]) and prose(line[gap.end():]):
                support.update(range(gap.start() + 1, gap.end()))
    return support


def split_at(line, gutter):
    if len(line.rstrip()) <= gutter:
        return line.strip(), ""
    if len(line) - len(line.lstrip()) >= gutter:
        return "", line.strip()
    for gap in GAP.finditer(line):
        if gap.start() < gutter < gap.end():
            return line[:gap.start()].strip(), line[gap.end():].strip()
    return "", ""


def continues(previous, following):
    """Estimate a wrapped sentence using punctuation and the next initial."""
    return (
        prose(previous)
        and prose(following)
        and (previous[-1].isalpha() or previous[-1] in "-\u00ad\u2010\u2011,")
        and following[0].islower()
    )


def ngrams(tokens):
    for index in range(len(tokens) - ANCHOR_WORDS + 1):
        yield tuple(tokens[index:index + ANCHOR_WORDS])


@dataclass(frozen=True)
class Layout:
    gutter: int
    dual_rows: int
    # References use (physical line, column) keys.
    anchors: dict
    joins: tuple


def prepare(layout_text):
    lines = [line.expandtabs(8).rstrip() for line in layout_text.splitlines()]
    candidate_gutters = possible_gutters(lines)
    if not candidate_gutters:
        return None
    width = max(map(len, lines))
    gutter, support = min(candidate_gutters.items(),
                          key=lambda item: (-item[1], abs(item[0] - width / 2), item[0]))
    if support < MIN_ALIGNED_ROWS:
        return None

    rows = [split_at(line, gutter) for line in lines]
    aligned = [index for index, (left, right) in enumerate(rows) if prose(left) and prose(right)]
    right_starts = Counter(len(lines[index]) - len(rows[index][1]) for index in aligned)
    aligned_margin = max(
        (sum(right_starts[position] for position in range(start - 2, start + 3))
         for start in right_starts),
        default=0,
    )
    if aligned_margin < MIN_ALIGNED_ROWS:
        return None
    first, last = aligned[0], aligned[-1]
    joins = tuple(
        ((line, side), (line + 1, side))
        for line in range(first, last)
        for side in (0, 1)
        if continues(rows[line][side], rows[line + 1][side])
    )
    if not joins:
        return None

    # Discard repeated layout phrases, including ones outside the candidate
    # region, so headers and recurrent boilerplate cannot label a word range.
    owners = defaultdict(list)
    for index, row in enumerate(rows):
        fragments = enumerate(row) if any(row) else [(None, lines[index])]
        for side, fragment in fragments:
            for gram in ngrams(words(fragment)):
                owners[gram].append((index, side))
    anchors = {
        gram: owners_[0] for gram, owners_ in owners.items()
        if len(owners_) == 1 and owners_[0][1] is not None and first <= owners_[0][0] <= last
    }
    return Layout(gutter, len(aligned), anchors, joins)


@dataclass(frozen=True)
class Score:
    resolved: int = 0
    interleaved: int = 0
    reversed: int = 0

    @property
    def flagged(self):
        return self.interleaved >= MIN_INTERRUPTED_JOINS


def score(layout, extract):
    if not layout:
        return Score()
    appearances = defaultdict(list)
    for offset, gram in enumerate(ngrams(words(extract))):
        if gram in layout.anchors:
            appearances[gram].append(offset)
    spans = defaultdict(list)
    by_side = ([], [])
    for gram, locations in appearances.items():
        if len(locations) == 1:
            row = layout.anchors[gram]
            spans[row].append(locations[0])
            by_side[row[1]].append(locations[0])
    for positions in by_side:
        positions.sort()

    resolved = interleaved = reversed_ = 0
    for first, second in layout.joins:
        if first not in spans or second not in spans:
            continue
        left = max(spans[first]) + ANCHOR_WORDS - 1
        right = min(spans[second])
        other = by_side[1 - first[1]]
        if not other:
            continue
        resolved += 1
        if left >= right:
            reversed_ += 1
            continue
        pos = bisect_right(other, left)
        if pos < len(other) and other[pos] + ANCHOR_WORDS <= right:
            interleaved += 1
    return Score(resolved, interleaved, reversed_)


def layout_pages(pdf, pdftotext, layout_dir):
    if layout_dir:
        return read_pages(layout_dir / (pdf.name + ".txt"), strict=False)
    result = subprocess.run(
        [pdftotext, "-enc", "UTF-8", "-eol", "unix", "-layout", pdf, "-"],
        check=True, capture_output=True,
    )
    return result.stdout.decode("utf-8", errors="replace").removesuffix("\f").split("\f")


def audit(kit, pdftotext, layout_dir, stream_dir, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    document_rows = []
    with (output_dir / "column-order-pages.tsv").open("w", encoding="utf-8", newline="") as handle:
        page_out = csv.writer(handle, delimiter="\t")
        page_out.writerow([
            "source", "page", "gutter", "dual_rows", "candidate_joins", "true_resolved",
            "true_interleaved", "true_reversed", "true_flagged", "false_resolved",
            "false_interleaved", "false_reversed", "false_flagged",
        ])
        for pdf in pdfs_under(kit / "docs"):
            basename = pdf.name + ".txt"
            layout = layout_pages(pdf, pdftotext, layout_dir)
            true_pages = read_pages(kit / ".textcache-pdfbox" / basename)
            false_path = (stream_dir / basename) if stream_dir else None
            false_pages = read_pages(false_path) if false_path and false_path.is_file() else None
            if false_pages is not None and len(false_pages) != len(true_pages):
                raise ValueError(f"PdfBox page count changed in {pdf.name}")

            candidates = true_scored = false_scored = 0
            true_flags = false_flags = true_interruptions = false_interruptions = 0
            true_only = false_only = 0
            for index, true_page in enumerate(true_pages):
                candidate = prepare(layout[index]) if index < len(layout) else None
                true_score = score(candidate, true_page)
                false_score = score(candidate, false_pages[index]) if false_pages is not None else None
                candidates += candidate is not None
                true_scored += true_score.resolved >= MIN_INTERRUPTED_JOINS
                true_flags += true_score.flagged
                true_interruptions += true_score.interleaved
                if false_score is not None:
                    false_scored += false_score.resolved >= MIN_INTERRUPTED_JOINS
                    false_flags += false_score.flagged
                    false_interruptions += false_score.interleaved
                    true_only += true_score.flagged and not false_score.flagged
                    false_only += false_score.flagged and not true_score.flagged

                page_out.writerow([
                    pdf.name, index + 1, candidate.gutter if candidate else "",
                    candidate.dual_rows if candidate else 0, len(candidate.joins) if candidate else 0,
                    true_score.resolved, true_score.interleaved, true_score.reversed, int(true_score.flagged),
                    *([false_score.resolved, false_score.interleaved, false_score.reversed, int(false_score.flagged)]
                      if false_score is not None else [""] * 4),
                ])

            document_rows.append([
                pdf.name, len(true_pages), len(layout), candidates, true_scored, true_flags,
                true_flags / len(true_pages), true_interruptions,
                *([false_scored, false_flags, false_interruptions, true_only, false_only]
                  if false_pages is not None else [""] * 5),
            ])

    document_rows.sort(key=lambda row: (-row[6], -row[5], row[0].casefold()))
    with (output_dir / "column-order-documents.tsv").open("w", encoding="utf-8", newline="") as handle:
        doc_out = csv.writer(handle, delimiter="\t")
        doc_out.writerow([
            "source", "pdf_pages", "layout_pages", "candidate_pages", "true_scored", "true_flagged",
            "true_share", "true_interruptions", "false_scored", "false_flagged",
            "false_interruptions", "true_only_flagged", "false_only_flagged",
        ])
        doc_out.writerows(document_rows)
    print(f"Scored {len(document_rows)} documents and {sum(row[1] for row in document_rows)} PdfBox pages.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit", type=Path, default=DEFAULT_KIT)
    parser.add_argument("--pdftotext", default=shutil.which("pdftotext"), type=Path)
    parser.add_argument("--layout-dir", type=Path, help="reuse per-PDF UTF-8 Xpdf -layout output")
    parser.add_argument("--stream-dir", type=Path, help="optional PdfBox sortByPosition=false cache")
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    if not args.layout_dir and not args.pdftotext:
        parser.error("supply --pdftotext for local Xpdf or --layout-dir for precomputed output")
    audit(args.kit, args.pdftotext, args.layout_dir, args.stream_dir, args.output_dir)


if __name__ == "__main__":
    main()
