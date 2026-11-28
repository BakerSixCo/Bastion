"""Compare two PdfBox page caches for reading-order and extraction changes."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import re

from audit import ANCHOR_FOLD, CORPORA, ROOT, character_similarity, inventory, normalize_anchor, read_pages


WORD = re.compile(r"[^\W_]+")


def page_delta(current, stream):
    current = normalize_anchor(current)
    stream = normalize_anchor(stream)
    before = Counter(WORD.findall(current.casefold()))
    after = Counter(WORD.findall(stream.casefold()))
    extra = after - before
    return (
        before.total(), (before - after).total(), extra.total(),
        sum(count for term, count in extra.items() if term in before),
        character_similarity(current, stream),
    )


def compare_document(current, stream):
    if len(current) != len(stream):
        raise ValueError("PDF caches have different physical page counts")
    totals = [0, 0, 0, 0]
    scores = []
    for before, after in zip(current, stream):
        *counts, score = page_delta(before, after)
        for index, count in enumerate(counts):
            totals[index] += count
        scores.append(score)
    return [len(scores), *totals, sum(scores) / len(scores), sum(score < 1 for score in scores)]


def anchor_locations(phrase, pages):
    needle = normalize_anchor(phrase).translate(ANCHOR_FOLD)
    found = [index for index, page in enumerate(pages, 1) if needle in page]
    if found:
        return ",".join(map(str, found))
    return "cross-page" if needle in " ".join(page for page in pages if page) else ""


def compare_anchors(docs, phone_cache, stream_cache, writer):
    expected = {}
    for corpus in CORPORA:
        rows = json.loads((ROOT / "tools/model-eval" / corpus).read_text(encoding="utf-8"))["cases"]
        for row in rows:
            if row["expected_phrase"] is not None:
                expected.setdefault(row["expected_file"], []).append((corpus, row))
    for name, cases in expected.items():
        pdf = docs[name].suffix.lower() == ".pdf"
        if pdf:
            texts = tuple(read_pages(cache / f"{name}.txt") for cache in (phone_cache, stream_cache))
        else:
            plain = [docs[name].read_text(encoding="utf-8", errors="replace")]
            texts = (plain, plain)
        folded = [[normalize_anchor(page).translate(ANCHOR_FOLD) for page in pages] for pages in texts]
        for corpus, row in cases:
            current, stream = (anchor_locations(row["expected_phrase"], mode) for mode in folded)
            writer.writerow([corpus, row["id"], name, row.get("source_page"), current, stream])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit", type=Path, required=True)
    parser.add_argument("--stream-cache", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="directory for TSV measurements")
    args = parser.parse_args()
    current = args.kit / ".textcache-pdfbox"
    docs = inventory(args.kit / "docs")
    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output / "word-deltas.tsv").open("w", encoding="utf-8", newline="") as result:
        writer = csv.writer(result, delimiter="\t")
        writer.writerow([
            "source", "pages", "current_words", "missing_stream", "extra_stream",
            "extra_of_existing_term", "mean_similarity", "different_pages",
        ])
        for name in sorted(docs):
            if docs[name].suffix.lower() == ".pdf":
                before, after = (read_pages(cache / f"{name}.txt") for cache in (current, args.stream_cache))
                writer.writerow([name, *compare_document(before, after)])
    with (args.output / "anchors.tsv").open("w", encoding="utf-8", newline="") as result:
        writer = csv.writer(result, delimiter="\t")
        writer.writerow(["corpus", "id", "source", "source_page", "current_pages", "stream_pages"])
        compare_anchors(docs, current, args.stream_cache, writer)


if __name__ == "__main__":
    main()
