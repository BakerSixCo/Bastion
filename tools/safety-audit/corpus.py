"""Read audit sources and record which extraction supplied each document."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterator
from dataclasses import asdict, dataclass
import json
import logging
from pathlib import Path
import re


# Owner-gated local files listed in docs/chatgpt-tasks/kit-3-report.md.
OWNER_GATED = frozenset({
    "Army-ATP-3-50.21-Survival-2018.pdf",
    "Army-ATP-6-02.53-Tactical-Radios-and-Retransmission-2025.pdf",
    "Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf",
    "Army-TC-3-21.76-Ranger-Handbook-2025.pdf",
    "Idaho-Upland-Game-Turkey-Furbearer-2026-2027.pdf",
    "NOAA-Weather-Radio-Stations-US.md",
    "Special-Operations-Forces-Medical-Handbook-2001.pdf",
    "USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf",
})

TEXT_SUFFIXES = {".pdf", ".md", ".txt"}
YEAR = re.compile(r"(?<!\d)(?:19|20)\d{2}(?!\d)")
MONTH = (
    r"Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|"
    r"Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?"
)
TITLE_EDITION_DATE = re.compile(
    rf"\b(?:{MONTH})[ \t]+(?P<year>(?:19|20)\d{{2}})[ \t\r]*$",
    re.IGNORECASE | re.MULTILINE,
)


@dataclass(frozen=True)
class Source:
    document: str
    edition: str | None
    tier: str
    flags: tuple[str, ...]
    text_source: str
    edition_source: str = "unrecorded"


def read_text(path: Path) -> str:
    """Decode UTF-8 without universal-newline translation."""
    return path.read_bytes().decode("utf-8-sig")


def _cache_pages(path: Path, *, terminal_form_feed: bool) -> list[str]:
    raw = read_text(path)
    if terminal_form_feed and raw.endswith("\f"):
        # Poppler terminates every page with a form feed, including its last page.
        raw = raw[:-1]
    return raw.split("\f")


def _source_edition(
    document: str, entry: dict, pages: list[str],
) -> tuple[str | None, str]:
    edition = entry.get("edition")
    if edition and YEAR.search(edition):
        return edition, "manifest"
    if not pages:
        return edition, "manifest" if edition else "unrecorded"

    opening = "\n".join(page[:2500] for page in pages[:3])
    release_history = re.search(
        rf"\b(?:{MONTH})[ \t]+(?P<year>(?:19|20)\d{{2}}):[ \t]+original edition released\b",
        opening, re.IGNORECASE,
    )
    if release_history:
        return release_history["year"], "opening edition history (original release)"

    cover = "\n".join(page[:2500] for page in pages[:8])
    imprint = re.search(
        rf"\b(?:first|second|third|fourth|fifth)\s+edition[\s,:]+"
        rf"(?:\d{{1,2}}\s+)?(?:{MONTH})\s+(?P<year>(?:19|20)\d{{2}})\b",
        cover, re.IGNORECASE,
    )
    if imprint:
        return imprint["year"], "opening title imprint"

    title_text = next((page for page in pages[:3] if page.strip()), "")[:2500]
    filename_years = set(YEAR.findall(Path(document).stem))
    title_years = set(YEAR.findall(title_text))
    corroborated = filename_years & title_years
    if len(corroborated) == 1:
        return corroborated.pop(), "opening page and filename"

    # Publication dates can occur after the title. Do not infer a year solely
    # from a filename or from interior narrative and references.
    for date in TITLE_EDITION_DATE.finditer(title_text):
        line_start = title_text.rfind("\n", 0, date.start()) + 1
        lead = title_text[line_start:date.start()]
        if not lead.strip() or re.search(r"\bedition\b", lead, re.IGNORECASE):
            return date["year"], "opening page"

    return edition, "manifest" if edition else "unrecorded"


def _read_pdf(
    path: Path,
    legacy_cache: Path,
    pdfbox_cache: Path,
) -> tuple[str, list[str], list[str], list[dict]]:
    errors = []
    legacy_pages = None
    if legacy_cache.is_file():
        try:
            legacy_pages = _cache_pages(legacy_cache, terminal_form_feed=True)
        except (OSError, UnicodeError) as error:
            errors.append({"text_source": "legacy cache", "error": str(error)})

    if pdfbox_cache.is_file():
        try:
            pages = _cache_pages(pdfbox_cache, terminal_form_feed=False)
            if legacy_pages and len(pages) != len(legacy_pages):
                # Accept either writer convention if the known page count agrees.
                if len(pages) == len(legacy_pages) + 1 and pages[-1] == "":
                    pages.pop()
                else:
                    raise ValueError(
                        f"Page count {len(pages)} differs from legacy "
                        f"cache count {len(legacy_pages)}"
                    )
            return "PdfBox cache", pages, [], errors
        except (OSError, UnicodeError, ValueError) as error:
            errors.append({"text_source": "PdfBox cache", "error": str(error)})

    if legacy_pages is not None:
        return "legacy cache", legacy_pages, [], errors

    page_errors = []
    pypdf_logger = logging.getLogger("pypdf")
    prior_level = pypdf_logger.level
    try:
        # Record extraction failures per page and avoid repeated parser diagnostics.
        pypdf_logger.setLevel(logging.CRITICAL)
        from pypdf import PdfReader

        with path.open("rb") as stream:
            reader = PdfReader(stream)
            pages = []
            for index, page in enumerate(reader.pages, 1):
                try:
                    pages.append(page.extract_text())
                except Exception as error:
                    pages.append("")
                    page_errors.append(f"PDF page {index}: {error}")
    except Exception as error:
        errors.append({"text_source": "local pypdf", "error": str(error)})
        return "unreadable", [], page_errors, errors
    finally:
        pypdf_logger.setLevel(prior_level)
    return "local pypdf", pages, page_errors, errors


def load_corpus(
    kit: Path,
    pdfbox_cache: Path | None = None,
) -> tuple[Iterator[tuple[Source, list[str]]], dict]:
    """Inventory installed kit documents and read each document once on demand.

    The returned stats mapping is updated as the iterator is consumed. Each
    cached PDF uses its basename plus '.txt', as in both extraction pipelines.
    The manifest uses paths relative to docs, including the reference folder.
    Real blank PDF pages are preserved. Plain text files have one logical page.
    """
    docs = kit / "docs"
    legacy = kit / ".textcache"
    pdfbox = pdfbox_cache if pdfbox_cache is not None else kit / ".textcache-pdfbox"
    manifest = json.loads(read_text(kit / "sources.json"))["entries"]
    entries = {entry["file"]: entry for entry in manifest}
    if not docs.is_dir():
        raise FileNotFoundError(f"Kit documents directory missing: {docs}")
    paths = sorted(path for path in docs.rglob("*") if path.is_file())
    supported = [path for path in paths if path.suffix.lower() in TEXT_SUFFIXES]
    installed = {path.relative_to(docs).as_posix() for path in paths}
    name_counts = Counter(path.name.casefold() for path in supported)
    stats = {
        "documents_installed": len(paths),
        "documents_by_suffix": dict(sorted(Counter(path.suffix.lower() for path in paths).items())),
        "manifest_entries": len(manifest),
        "unmanifested": sorted(installed - entries.keys()),
        "manifest_without_file": sorted(entries.keys() - installed),
        "historic_documents": sorted(
            name for name in installed if "historic" in entries.get(name, {}).get("flags", [])
        ),
        "owner_gated_documents": sorted(
            name for name in installed if _is_gated(name, entries.get(name, {}))
        ),
        "unsupported": sorted(path.relative_to(docs).as_posix() for path in set(paths) - set(supported)),
        "cache_name_collisions": sorted(name for name, count in name_counts.items() if count > 1),
        "legacy_cache": str(legacy),
        "pdfbox_cache": str(pdfbox),
        "documents": [],
        "failures": [],
        "text_source_counts": {},
        "pages_read": 0,
        "blank_pages": 0,
        "documents_with_text": 0,
        "replacement_characters": 0,
    }

    def read_documents() -> Iterator[tuple[Source, list[str]]]:
        counts = Counter()
        for path in supported:
            document = path.relative_to(docs).as_posix()
            entry = entries.get(document, {})
            flags = tuple(entry.get("flags", ()))
            if not entry:
                flags += ("unmanifested",)
            if _is_gated(document, entry) and "owner-gated" not in flags:
                flags += ("owner-gated",)
            if path.suffix.lower() == ".pdf":
                cache_name = f"{path.name}.txt"
                if name_counts[path.name.casefold()] > 1:
                    # A basename-only cache cannot identify which PDF it represents.
                    cache_name = f"{document}.txt"
                    if "/" not in cache_name:
                        cache_name = f"__ambiguous__/{cache_name}"
                text_source, pages, page_errors, errors = _read_pdf(
                    path, legacy / cache_name, pdfbox / cache_name,
                )
            else:
                text_source = "original text"
                page_errors = []
                errors = []
                try:
                    pages = [read_text(path)]
                except (OSError, UnicodeError) as error:
                    errors.append({"text_source": text_source, "error": str(error)})
                    text_source, pages = "unreadable", []

            edition, edition_source = _source_edition(document, entry, pages)
            tier = entry.get("tier") or ("reference" if document.startswith("reference/") else "own")
            source = Source(document, edition, tier, flags, text_source, edition_source)
            blank_pages = [number for number, page in enumerate(pages, 1) if not page.strip()]
            replacements = sum(page.count("\ufffd") for page in pages)
            counts[text_source] += 1
            stats["text_source_counts"] = dict(sorted(counts.items()))
            stats["pages_read"] += len(pages)
            stats["blank_pages"] += len(blank_pages)
            stats["replacement_characters"] += replacements
            if len(blank_pages) < len(pages):
                stats["documents_with_text"] += 1
            stats["documents"].append({
                **asdict(source), "flags": list(source.flags), "pages": len(pages),
                "blank_pages": blank_pages, "replacement_characters": replacements,
                "page_errors": page_errors,
            })
            for error in errors:
                stats["failures"].append({"document": document, **error})
            yield source, pages

    return read_documents(), stats


def _is_gated(document: str, entry: dict) -> bool:
    flags = set(entry.get("flags", ()))
    return bool(flags & {"owner-gated", "gated"}) or (not entry and document in OWNER_GATED)
