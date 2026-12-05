"""Build the offline FTS4 passage index from the existing kit text cache."""

import argparse
from bisect import bisect_right
from contextlib import closing
from dataclasses import dataclass, field
import hashlib
import json
from pathlib import Path
import re
import sqlite3
from tempfile import NamedTemporaryFile
from unicodedata import category

from import_order import order_device_imports, read_transfer_ledger
from md_heading_candidates import add_heading_index
from md_search_text import markdown_search_text
from md_table_rows import find_table_rows, keep_row_whole


DEFAULT_KIT = Path("C:/Users/ccie5/StudioProjects/Bastion/tools/kit")
DEFAULT_DB = Path(__file__).with_name("index.sqlite3")

# data/LibraryStore.kt:649–658, ai/SourceTier.kt:43–50
DOCS_PROVENANCE = "From BASTION's docs folder"
REFERENCE_PROVENANCE = "From BASTION's reference docs folder"
MARKDOWN_TYPES = {".md", ".markdown"}
DOC_TYPES = MARKDOWN_TYPES | {".txt", ".pdf", ".epub"}
MAX_BULK_BYTES = 200 * 1024 * 1024
_EXTENSION = re.compile(r"\.(md|txt|markdown|pdf|epub)$", re.IGNORECASE)

# Kotlin String indexing counts UTF-16 units. Use one Python element per unit
# for boundary calculations and combine surrogate pairs again for SQLite.
_ASTRAL = re.compile(r"[\U00010000-\U0010ffff]")
_SURROGATE = re.compile(r"[\ud800-\udfff]")
_TRIM_SPACES = (
    " \t\n\v\f\r\x1c\x1d\x1e\x1f\xa0\u1680\u2028\u2029\u202f\u205f\u3000"
    + "".join(chr(value) for value in range(0x2000, 0x200B))
)


def utf16_length(text):
    return len(text.encode("utf-16-le", errors="surrogatepass")) // 2


def _utf16_units(text):
    def surrogate_pair(match):
        value = ord(match[0]) - 0x10000
        return chr(0xD800 + (value >> 10)) + chr(0xDC00 + (value & 0x3FF))

    return _ASTRAL.sub(surrogate_pair, text)


def _unicode_text(units, errors="surrogatepass"):
    if _SURROGATE.search(units):
        return units.encode("utf-16-le", errors="surrogatepass").decode("utf-16-le", errors=errors)
    return units


def slice_utf16(text, start, end):
    return _unicode_text(_utf16_units(text)[start:end])


def trim(text):
    return text.strip(_TRIM_SPACES)


# data/DocExtract.kt:133–141. Used for paths within EPUBs, not for PDF text.
def normalize(path):
    parts = []
    for part in path.split("/"):
        if part == "..":
            if parts:
                parts.pop()
        elif part and part != ".":
            parts.append(part)
    return "/".join(parts)


# data/DocExtract.kt:143–149. A lookahead allows us to test the Unicode
# categories without consuming a non-match or overlapping a real match.
_HYPHENATED_BREAK = re.compile(r"(?=(.)-\n(.))")


def _normalize_pdf_fragment(text, replace_replacement_chars):
    if replace_replacement_chars:
        # Screen Lane A's normalize-fix-1 before the ordinary whitespace pass.
        text = text.replace("\ufffd", " ")
    text = text.replace("\r", "")
    pieces = []
    start = 0
    for match in _HYPHENATED_BREAK.finditer(text):
        pos = match.start()
        if pos < start or not category(match[1]).startswith("L") or category(match[2]) != "Ll":
            continue
        pieces.append(text[start:pos + 1] + match[2])
        start = pos + 4
    pieces.append(text[start:])
    return re.sub(r"[ \t]+", " ", "".join(pieces))


_LONG_BREAK = re.compile(r"\n{3,}")


def normalize_pdf(text, *, replace_replacement_chars=False):
    return trim(_LONG_BREAK.sub("\n\n", _normalize_pdf_fragment(text, replace_replacement_chars)))


def read_page_notes(path):
    """Read GPU search aids keyed by source basename and physical PDF page."""
    documents = {}
    with path.open(encoding="utf-8") as rows:
        for line_no, line in enumerate(rows, start=1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                filename, page = row["doc"], row["page"]
                summary, terms = row["summary"], row["terms"]
                if (not isinstance(filename, str) or not filename or type(page) is not int or page < 1
                        or not isinstance(summary, str) or not isinstance(terms, list)
                        or not all(isinstance(term, str) for term in terms)):
                    raise ValueError("invalid document, page, summary, or terms")
                notes = documents.setdefault(filename, {})
                if page in notes:
                    raise ValueError(f"duplicate note for {filename} page {page}")
                notes[page] = " ".join(part.strip() for part in [summary, *terms] if part.strip())
            except (KeyError, TypeError, ValueError) as error:
                raise ValueError(f"Invalid page note at {path}:{line_no}: {error}") from error
    return documents


def normalize_pdf_with_notes(paged_text, notes, *, replace_replacement_chars=False):
    """Normalize one PDF and project nonblank page spans onto its UTF-16 offsets."""
    pages = []
    note_ranges = []
    offset = 0
    for page_no, raw_page in enumerate(paged_text.split("\f"), start=1):
        page = _utf16_units(_normalize_pdf_fragment(raw_page, replace_replacement_chars))
        pages.append(page)
        note = notes.get(page_no)
        if note and trim(page):
            first = len(page) - len(page.lstrip(_TRIM_SPACES))
            end = len(page.rstrip(_TRIM_SPACES))
            note_ranges.append((offset + first, offset + end, note))
        offset += len(page) + 2

    joined = "\n\n".join(pages)
    # Two LFs between pages rule out cross-page dehyphenation. Only global
    # blank-line collapse and trim remain, so the notes must follow both.
    removed_at_end = [0]
    run_ends = []
    for run in _LONG_BREAK.finditer(joined):
        run_ends.append(run.end())
        removed_at_end.append(removed_at_end[-1] + run.end() - run.start() - 2)
    collapsed = _LONG_BREAK.sub("\n\n", joined)
    leading = len(collapsed) - len(collapsed.lstrip(_TRIM_SPACES))

    def normalized_offset(position):
        # Boundaries are next to nonblank text and never inside a newline run.
        return position - removed_at_end[bisect_right(run_ends, position)] - leading

    return _unicode_text(trim(collapsed)), [
        (normalized_offset(start), normalized_offset(end), note)
        for start, end, note in note_ranges
    ]


@dataclass(frozen=True)
class Chunk:
    start: int
    end: int
    heading: str | None


# data/Retrieval.kt:74–120. Android regex uses Unicode whitespace. Python's
# multiline mode sees only LF, so spell out the other regex line terminators.
_SPACE = r"\t-\r \u0085\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000"
_LINE_BREAK = r"\r\n\u0085\u2028\u2029"
_HEADING = re.compile(rf"(#{{1,6}})[{_SPACE}]+([^{_LINE_BREAK}]+)")
_HEADING_LINE = re.compile(
    rf"(?:\A|(?<=[\n\u0085\u2028\u2029])|(?<=\r)(?!\n))"
    rf"#{{1,6}}[ \t]+[^{_SPACE}][^{_LINE_BREAK}]*"
)
_PARAGRAPH_SEP = re.compile(rf"\r?\n[{_SPACE}]*\r?\n")
_SENTENCE_END = re.compile(rf"""[.!?]["')\]]?[{_SPACE}]""")


def _isolate_headings(text, start, end):
    paragraph = text[start:end]
    position = 0
    for match in _HEADING_LINE.finditer(paragraph):
        if match.start() > position:
            yield start + position, start + match.start()
        yield start + match.start(), start + match.end()
        position = match.end()
    if position < len(paragraph):
        yield start + position, end


def _paragraphs(text):
    spans = []
    position = 0
    for match in _PARAGRAPH_SEP.finditer(text):
        if match.start() > position:
            spans.append((position, match.start()))
        position = match.end()
    if position < len(text):
        spans.append((position, len(text)))
    for start, end in spans:
        for sub_start, sub_end in _isolate_headings(text, start, end):
            if trim(text[sub_start:sub_end]):
                yield sub_start, sub_end


def _split_long(text, start, end, max_size, table_rows):
    minimum = max_size // 3
    while end - start > max_size:
        window = text[start:start + max_size]
        cut = -1
        for match in _SENTENCE_END.finditer(window):
            cut = match.end()
        if cut < minimum:
            last_space = window.rfind(" ")
            cut = max_size if last_space < minimum else last_space + 1
        stop = keep_row_whole(table_rows, start, start + cut, start + max_size) if table_rows else start + cut
        yield start, stop
        start = stop
    if start < end:
        yield start, end


# data/Retrieval.kt:18–72
def _chunk_units(text, target, max_size, *, markdown_rows=False):
    table_rows = find_table_rows(text, max_size) if markdown_rows else ()
    out = []
    heading = None
    path = []
    current_start = -1
    current_end = -1
    current_heading = None

    def flush():
        nonlocal current_start
        if current_start >= 0 and trim(text[current_start:current_end]):
            out.append(Chunk(current_start, current_end, current_heading))
        current_start = -1

    def add(start, end):
        nonlocal current_start, current_end, current_heading
        if current_start >= 0 and end - current_start > target:
            flush()
        if current_start < 0:
            current_start = start
            current_heading = heading
        current_end = end

    for start, end in _paragraphs(text):
        match = _HEADING.fullmatch(trim(text[start:end]))
        if match:
            flush()
            level = len(match[1])
            title = _unicode_text(trim(match[2]))
            if level == 1:
                path.clear()
                heading = title
            else:
                path = [(depth, name) for depth, name in path if depth < level]
                path.append((level, title))
                heading = " › ".join(name for _, name in path)
        elif end - start <= max_size:
            add(start, end)
        else:
            for piece_start, piece_end in _split_long(text, start, end, max_size, table_rows):
                add(piece_start, piece_end)
    flush()
    return out


def chunk(text, target=700, max_size=1000, *, markdown_rows=False):
    """Return original UTF-16 spans with the nearest heading path."""
    if max_size <= 0:
        raise ValueError("max_size must be positive")
    return _chunk_units(_utf16_units(text), target, max_size, markdown_rows=markdown_rows)


# data/LibraryStore.kt:70–80, 104–124. Omit doc_fts, which serves the
# separate whole-document Library search and is never read by retrieval.
_SCHEMA = """
CREATE TABLE IF NOT EXISTS docs(
    id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
    filename TEXT NOT NULL, imported_at INTEGER NOT NULL,
    size_bytes INTEGER NOT NULL, sha256 TEXT NOT NULL UNIQUE,
    provenance TEXT NOT NULL, pack_id INTEGER
);
CREATE TABLE IF NOT EXISTS chunks(
    id INTEGER PRIMARY KEY AUTOINCREMENT, doc_id INTEGER NOT NULL,
    ord INTEGER NOT NULL, heading TEXT, len INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS chunks_doc ON chunks(doc_id);
CREATE VIRTUAL TABLE IF NOT EXISTS chunk_fts USING fts4(content);
CREATE TABLE IF NOT EXISTS packs(
    id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
    kind TEXT NOT NULL, in_ask INTEGER NOT NULL DEFAULT 1, mesh_ok INTEGER NOT NULL DEFAULT 0,
    created_at INTEGER NOT NULL
);
"""


def connect(path=":memory:", *, with_page_notes=False):
    """Open a writable mirror database and initialize the Android retrieval schema."""
    db = sqlite3.connect(path)
    try:
        db.executescript(_SCHEMA)
        if with_page_notes:
            db.execute("CREATE TABLE IF NOT EXISTS chunk_verbatim("
                       "chunk_id INTEGER PRIMARY KEY, content TEXT NOT NULL)")
    except sqlite3.Error:
        db.close()
        raise
    db.row_factory = sqlite3.Row
    return db


# data/LibraryStore.kt:126–140, 356–403. Input text is already extracted;
# keep its original SHA and byte size when the caller supplies them.
def add_document(
    db, filename, text, *, provenance=DOCS_PROVENANCE, sha256=None, size_bytes=None,
    title=None, pack_id=None, chunk_target=700, notes=(), markdown_cleanup=False,
    markdown_rows=False,
):
    if sha256 is None or size_bytes is None:
        encoded = text.encode("utf-8", errors="replace")
        if sha256 is None:
            sha256 = hashlib.sha256(encoded).hexdigest()
        if size_bytes is None:
            size_bytes = len(encoded)

    if title is None:
        title = _EXTENSION.sub("", filename)
    # A timestamp of zero preserves the import order without adding a clock dependency.
    document = db.execute(
        "INSERT INTO docs(title, filename, imported_at, size_bytes, sha256, provenance, pack_id) "
        "VALUES (?, ?, 0, ?, ?, ?, ?) ON CONFLICT(sha256) DO NOTHING",
        (title, filename, size_bytes, sha256, provenance, pack_id),
    )
    if document.rowcount == 0:
        return None

    doc_id = document.lastrowid
    is_markdown = Path(filename).suffix.lower() in MARKDOWN_TYPES
    if is_markdown and markdown_cleanup:
        text = markdown_search_text(text)
    units = _utf16_units(text)
    note_ends = [end for _, end, _ in notes]
    spans = _chunk_units(units, chunk_target, 1000, markdown_rows=is_markdown and markdown_rows)
    for ordinal, span in enumerate(spans):
        body = trim(units[span.start:span.end])
        chunk_id = db.execute(
            "INSERT INTO chunks(doc_id, ord, heading, len) VALUES (?, ?, ?, ?)",
            (doc_id, ordinal, span.heading, len(body)),
        ).lastrowid
        # Python's sqlite3 needs valid Unicode if a hard cut splits an astral pair.
        verbatim = _unicode_text(body, errors="replace")
        indexed = verbatim
        pending = bisect_right(note_ends, span.start)
        overlapping = []
        while pending < len(notes) and notes[pending][0] < span.end:
            overlapping.append(notes[pending][2])
            pending += 1
        if overlapping:
            # The existing BM25 consumes FTS4's first indexed column. Preserve
            # original text and length separately for retrieval and citations.
            indexed = "\n\n".join([verbatim, *overlapping])
            db.execute("INSERT INTO chunk_verbatim(chunk_id, content) VALUES (?, ?)", (chunk_id, verbatim))
        db.execute("INSERT INTO chunk_fts(docid, content) VALUES (?, ?)", (chunk_id, indexed))
    return doc_id


@dataclass
class BuildResult:
    documents: int = 0
    chunks: int = 0
    cached_pdfs: int = 0
    extracted_pdfs: int = 0
    plain_text: int = 0
    enriched_chunks: int = 0
    missing: list[str] = field(default_factory=list)
    rejected: list[str] = field(default_factory=list)
    duplicate: list[str] = field(default_factory=list)


_DEVICE_IMPORT = re.compile(r"KitRetrievalEval.*\bIMPORT (.*?) \| INDEXED \| chunks=(\d+) ")


def read_device_imports(path):
    """Read indexed kit paths and chunk counts from the existing Lane A log."""
    log = path.read_text(encoding="utf-8-sig")
    imports = {match[1]: int(match[2]) for match in _DEVICE_IMPORT.finditer(log)}
    if not imports:
        raise ValueError(f"No indexed KitRetrievalEval imports in {path}")
    return imports


def _kit_documents(root):
    # data/LibraryStore.kt:299–315. Stable filename order breaks equal-size ties
    # when the device's original directory enumeration is unknown.
    files = []
    for folder, provenance in ((root, DOCS_PROVENANCE), (root / "reference", REFERENCE_PROVENANCE)):
        if folder.is_dir():
            files.extend(
                (path, path.stat().st_size, provenance)
                for path in folder.iterdir() if path.is_file() and path.suffix.lower() in DOC_TYPES
            )
    return sorted(files, key=lambda item: (item[1], item[0].as_posix()))


def _extract_pdfium(path):
    # Optional diagnostics for files outside the supplied cache. Process one
    # native page at a time and never stage text or modify the originals.
    import pypdfium2

    pages = []
    with pypdfium2.PdfDocument(path) as document:
        for page in document:
            try:
                textpage = page.get_textpage()
                try:
                    pages.append(textpage.get_text_bounded())
                finally:
                    textpage.close()
            finally:
                page.close()
    return "\f".join(pages)


def _usable_pdf_text(text, size):
    # data/DocExtract.kt:51–59. On the device this check uses raw PdfBox text.
    remaining = max(20, size // 2000)
    for char in text:
        if ord(char) <= 0xFFFF and (category(char).startswith("L") or category(char) == "Nd"):
            remaining -= 1
            if remaining == 0:
                return True
    return False


def _populate(db, kit, cache_dir, device_log, extract_missing, transfer_ledger, resume_last,
              replace_replacement_chars, chunk_target, page_notes, markdown_cleanup, markdown_rows):
    docs_dir = kit / "docs"
    if not docs_dir.is_dir() or not cache_dir.is_dir():
        raise ValueError(f"Expected directories {docs_dir} and {cache_dir}")
    files = _kit_documents(docs_dir)
    observed = read_device_imports(device_log) if device_log is not None else None
    if transfer_ledger is not None:
        files = order_device_imports(files, docs_dir, observed, read_transfer_ledger(transfer_ledger), resume_last)
    result = BuildResult()
    seen = set()
    for path, size, provenance in files:
        relative = path.relative_to(docs_dir).as_posix()
        if observed is not None and relative not in observed:
            continue
        seen.add(relative)
        if not size or size > MAX_BULK_BYTES:
            result.rejected.append(f"{relative} (original size {size} bytes)")
            continue

        extension = path.suffix.lower()
        notes = ()
        if extension == ".pdf":
            cached = cache_dir / (path.name + ".txt")
            if cached.is_file():
                paged_text = cached.read_bytes().decode("utf-8", errors="replace")
                kind = "cached_pdfs"
            elif extract_missing:
                try:
                    paged_text = _extract_pdfium(path)
                except (OSError, RuntimeError) as error:
                    result.rejected.append(f"{relative} (PDFium: {error})")
                    continue
                kind = "extracted_pdfs"
            else:
                result.missing.append(relative)
                continue
            # LibraryStore.kt:142–151 emits blank lines between PDF pages.
            raw = paged_text.replace("\f", "\n\n")
            if not _usable_pdf_text(raw, size):
                result.rejected.append(f"{relative} (too little extracted text)")
                continue
            document_notes = page_notes.get(path.name) if page_notes is not None else None
            if document_notes:
                text, notes = normalize_pdf_with_notes(
                    paged_text, document_notes, replace_replacement_chars=replace_replacement_chars,
                )
            else:
                text = normalize_pdf(raw, replace_replacement_chars=replace_replacement_chars)
        elif extension == ".epub":
            cached = cache_dir / (path.name + ".txt")
            if not cached.is_file():
                result.missing.append(relative)
                continue
            text = cached.read_bytes().decode("utf-8", errors="replace")
            kind = "plain_text"
        else:
            original = path.read_bytes()
            # data/DocExtract.kt:36–43 and data/TextUtil.kt:13–24.
            sample = original[:8192]
            if 0 in sample or sum(byte < 9 for byte in sample) > len(sample) // 50:
                result.rejected.append(f"{relative} (plain text looks binary)")
                continue
            text = original.decode("utf-8", errors="replace")
            kind = "plain_text"

        with path.open("rb") as original_file:
            digest = hashlib.file_digest(original_file, "sha256").hexdigest()
        if add_document(db, path.name, text, provenance=provenance, sha256=digest, size_bytes=size,
                        chunk_target=chunk_target, notes=notes, markdown_cleanup=markdown_cleanup,
                        markdown_rows=markdown_rows) is None:
            result.duplicate.append(relative)
        else:
            setattr(result, kind, getattr(result, kind) + 1)

    if observed is not None:
        result.missing.extend(f"{relative} (original absent)" for relative in sorted(observed.keys() - seen))
    result.documents = db.execute("SELECT COUNT(*) FROM docs").fetchone()[0]
    result.chunks = db.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
    if page_notes is not None:
        result.enriched_chunks = db.execute("SELECT COUNT(*) FROM chunk_verbatim").fetchone()[0]
    return result


def build_index(kit, db_path, *, text_cache=None, device_log=None, extract_missing=False,
                transfer_ledger=None, resume_last=(), replace_replacement_chars=False,
                chunk_target=700, page_notes=None, markdown_cleanup=False, markdown_rows=False,
                markdown_headings=False):
    """Build a fresh database beside the destination and replace it on success."""
    if transfer_ledger is not None and device_log is None:
        raise ValueError("transfer_ledger requires device_log")
    if resume_last and transfer_ledger is None:
        raise ValueError("resume_last requires transfer_ledger")
    if chunk_target not in (500, 700, 900):
        raise ValueError("chunk_target must be 500, 700, or 900")
    notes = read_page_notes(page_notes) if page_notes is not None else None
    if extract_missing:
        # Fail before building if the optional, preinstalled parser is absent.
        import pypdfium2  # noqa: F401

    with NamedTemporaryFile(prefix=db_path.name + ".", suffix=".tmp", dir=db_path.parent, delete=False) as temporary:
        staged = Path(temporary.name)
    try:
        with closing(connect(staged, with_page_notes=notes is not None)) as db, db:
            cache_dir = kit / ".textcache" if text_cache is None else text_cache
            result = _populate(db, kit, cache_dir, device_log, extract_missing, transfer_ledger, resume_last,
                               replace_replacement_chars, chunk_target, notes, markdown_cleanup, markdown_rows)
            if markdown_headings:
                add_heading_index(db)
        staged.replace(db_path)
        return result
    finally:
        staged.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit", type=Path, default=DEFAULT_KIT, help="Original kit root")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="Output SQLite database")
    parser.add_argument("--text-cache", type=Path, help="Page-delimited PDF cache (default: KIT/.textcache)")
    parser.add_argument("--device-log", type=Path, help="Limit to paths logged as INDEXED in a Lane A kit evaluation")
    parser.add_argument("--transfer-ledger", type=Path, help="Infer import cohorts from Lane A transfer.csv")
    parser.add_argument("--resume-last", action="append", default=[], metavar="PATH",
                        help="Place an indexed kit file imported after a restart at the end")
    parser.add_argument("--extract-missing", action="store_true", help="Use installed PDFium for uncached PDFs")
    parser.add_argument("--replace-replacement-chars", action="store_true", help="Replace PDF U+FFFD with spaces")
    parser.add_argument("--chunk-target", choices=(500, 700, 900), type=int, default=700,
                        help="Target library chunk size in UTF-16 units (default: 700)")
    parser.add_argument("--page-notes", type=Path, help="Opt in to GPU notes in the FTS projection")
    parser.add_argument("--markdown-cleanup", action="store_true", help="Remove generated provenance and link destinations from Markdown")
    parser.add_argument("--markdown-rows", action="store_true", help="Keep fitting Markdown table rows together")
    parser.add_argument("--markdown-headings", action="store_true", help="Build the experimental Markdown heading index")
    args = parser.parse_args()
    result = build_index(args.kit, args.db, text_cache=args.text_cache,
                         device_log=args.device_log, extract_missing=args.extract_missing,
                         transfer_ledger=args.transfer_ledger, resume_last=args.resume_last,
                         replace_replacement_chars=args.replace_replacement_chars,
                         chunk_target=args.chunk_target, page_notes=args.page_notes,
                         markdown_cleanup=args.markdown_cleanup, markdown_rows=args.markdown_rows,
                         markdown_headings=args.markdown_headings)
    print(f"{result.documents} documents, {result.chunks} chunks in {args.db}")
    print(f"Sources: {result.cached_pdfs} cached PDFs, {result.extracted_pdfs} PDFium PDFs, {result.plain_text} text files")
    if args.page_notes is not None:
        print(f"Search-only notes enriched {result.enriched_chunks} chunks")
    for label, values in (("Missing", result.missing), ("Rejected", result.rejected), ("Duplicate", result.duplicate)):
        for value in values:
            print(f"{label}: {value}")


if __name__ == "__main__":
    main()
