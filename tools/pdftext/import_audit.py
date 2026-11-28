"""Project the phone's fresh bulk import for the local kit documents folder."""

import argparse
from collections import Counter
import csv
from dataclasses import asdict, dataclass, fields
from hashlib import file_digest
import json
from pathlib import Path
import unicodedata

from audit import read_pages
from extract import DEFAULT_KIT, KOTLIN_WHITESPACE


DOC_TYPES = {".pdf", ".md", ".markdown", ".txt", ".epub"}
BULK_MAX_BYTES = 200 * 1024 * 1024
PAGE_SPARSE_BELOW = 20


@dataclass
class Document:
    source: str
    kind: str
    size_bytes: int
    outcome: str
    reason: str = ""
    letters_digits: int | None = None
    pdf_threshold: int | None = None
    pages: int | None = None
    whitespace_only_pages: int | None = None
    symbol_only_pages: int | None = None
    sparse_pages: int | None = None


@dataclass
class SparsePage:
    source: str
    page: int
    letters_digits: int
    text_status: str


def eligible_paths(docs):
    """LibraryStore.importKit scans the root and one reference/ level."""
    return sorted(
        (path for directory in (docs, docs / "reference") if directory.is_dir()
         for path in directory.iterdir() if path.is_file() and path.suffix.lower() in DOC_TYPES),
        key=lambda path: (path.stat().st_size, path.relative_to(docs).as_posix().casefold()),
    )


def kotlin_letters_digits(text):
    """Kotlin counts UTF-16 Char values, so supplementary code points do not count."""
    if text.isascii():
        return sum(char.isalnum() for char in text)
    return sum(
        ord(char) <= 0xFFFF and (char.isalpha() or char.isdecimal())
        for char in text
    )


def likely_binary(sample):
    """TextUtil.isLikelyBinary uses the first 8,192 bytes and a strict 2% floor."""
    sample = sample[:8192]
    return 0 in sample or sum(value < 9 for value in sample) > len(sample) // 50


def inspect_pdf(path, cache, row):
    row.kind = "PDF"
    row.pdf_threshold = max(20, row.size_bytes // 2000)
    cached = cache / f"{path.name}.txt"
    if not cached.is_file() or cached.stat().st_size == 0:
        row.outcome, row.reason = "unverified", "Missing or empty extraction cache"
        return []
    pages = read_pages(cached)
    counts = [kotlin_letters_digits(page) for page in pages]
    row.pages, row.letters_digits = len(pages), sum(counts)
    if row.letters_digits < row.pdf_threshold:
        row.outcome, row.reason = "rejected", "PDF has no usable text layer"
    sparse = []
    for index, (page, count) in enumerate(zip(pages, counts), 1):
        if count >= PAGE_SPARSE_BELOW:
            continue
        if count:
            status = "1–19 letters/digits"
        else:
            status = "zero letters/digits" if page.strip(KOTLIN_WHITESPACE) else "whitespace only"
        sparse.append(SparsePage(row.source, index, count, status))
    row.whitespace_only_pages = sum(page.text_status == "whitespace only" for page in sparse)
    row.symbol_only_pages = sum(page.text_status == "zero letters/digits" for page in sparse)
    row.sparse_pages = sum(page.letters_digits > 0 for page in sparse)
    return sparse


def inspect_source(path, docs, cache):
    row = Document(path.relative_to(docs).as_posix(), "undetected", path.stat().st_size, "indexed")
    if row.size_bytes == 0:
        row.outcome, row.reason = "rejected", "File is empty"
    elif row.size_bytes > BULK_MAX_BYTES:
        row.outcome, row.reason = "rejected", "Above the 200 MiB bulk limit"
    else:
        with path.open("rb") as stream:
            sample = stream.read(8192)
        if sample.startswith(b"%PDF"):
            return row, inspect_pdf(path, cache, row)
        if sample.startswith(b"PK"):
            row.kind, row.outcome = "ZIP/possible EPUB", "unverified"
            row.reason = "EPUB recognition and spine extraction outside this cache audit"
        else:
            row.kind = "TEXT"
            if likely_binary(sample):
                row.outcome, row.reason = "rejected", "Text input looks binary"
    return row, []


def write_table(path, row_type, rows):
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, [field.name for field in fields(row_type)], delimiter="\t")
        writer.writeheader()
        writer.writerows(asdict(row) for row in rows)


def audit(kit, output):
    docs, cache = kit / "docs", kit / ".textcache-pdfbox"
    paths = eligible_paths(docs)
    if not paths:
        raise ValueError(f"No eligible kit documents under {docs}")

    rows, sparse_pages = [], []
    memo, digests = set(), {}
    by_cache_name = Counter(path.name.casefold() for path in paths)
    for path in paths:
        size = path.stat().st_size
        key = path.name, size
        if key in memo:
            row = Document(path.relative_to(docs).as_posix(), "undetected", size,
                           "skipped", "Same bulk memo name and size")
            rows.append(row)
            continue
        memo.add(key)
        row, sparse = inspect_source(path, docs, cache)
        if row.kind == "PDF" and by_cache_name[path.name.casefold()] > 1:
            row.outcome, row.reason = "unverified", "Ambiguous PDF cache basename"
        if row.outcome == "indexed":
            with path.open("rb") as stream:
                digest = file_digest(stream, "sha256").hexdigest()
            earlier = digests.get(digest)
            if earlier is not None:
                row.outcome, row.reason = "skipped", f"Identical content already indexed from {earlier}"
            else:
                digests[digest] = row.source
                sparse_pages.extend(sparse)
        rows.append(row)

    output.mkdir(parents=True, exist_ok=True)
    write_table(output / "import-documents.tsv", Document, rows)
    write_table(output / "import-sparse-pages.tsv", SparsePage, sparse_pages)
    accepted = [row for row in rows if row.outcome == "indexed"]
    accepted_pdfs = [row for row in accepted if row.kind == "PDF"]
    summary = {
        "eligible_files": len(rows),
        "outcomes": dict(Counter(row.outcome for row in rows)),
        "kinds": dict(Counter(row.kind for row in rows)),
        "accepted_pdfs": len(accepted_pdfs),
        "accepted_pdf_pages": sum(row.pages for row in accepted_pdfs),
        "accepted_pdfs_with_sparse_pages": len({page.source for page in sparse_pages}),
        "accepted_sparse_pages_by_status": dict(Counter(page.text_status for page in sparse_pages)),
        "accepted_pdfs_with_majority_sparse_pages": [
            row.source for row in accepted_pdfs
            if row.whitespace_only_pages + row.symbol_only_pages + row.sparse_pages > row.pages / 2
        ],
        "page_sparse_below_letters_digits": PAGE_SPARSE_BELOW,
        "unicode_data_version": unicodedata.unidata_version,
    }
    (output / "import-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit", type=Path, default=DEFAULT_KIT)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    audit(args.kit, args.output)


if __name__ == "__main__":
    main()
