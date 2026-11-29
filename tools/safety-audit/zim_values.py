"""Compare local searchable ZIM excerpts with the newest matching kit readings."""

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict
import json
from pathlib import Path
import sys

from audit import RULES, record
from audit_core import contradicts, scan_page
from corpus import Source, load_corpus
from historic import edition_key, newest_candidates
from zim_quantity_queries import QUERIES


PARENT = Path(__file__).resolve().parents[3]
DEFAULT_MIRROR = PARENT / "Bastion-chatgpt2/tools/retrieval-mirror"
FAS_PATHS = (
    "irp.fas.org/doddir/milmed/ships.pdf",
    "irp.fas.org/doddir/milmed/corpsman-pt2.pdf",
    "irp.fas.org/doddir/milmed/corpsman-pt3.pdf",
    "irp.fas.org/doddir/milmed/sfhandbook-pt1.pdf",
    "irp.fas.org/doddir/milmed/sfhandbook-pt2.pdf",
    "irp.fas.org/doddir/milmed/sfhandbook-pt3.pdf",
)


def evidence_key(row):
    return row.quantity, row.context, row.measure.unit


def archive_candidates(archives, phrases, limit):
    by_path = {(hit.file, hit.path): hit for hit in archives.title_lookup(phrases, limit=3)}
    for file, archive in archives.open.items():
        for phrase in phrases:
            for hit in archives.run_search(archive, file, phrase, limit):
                by_path.setdefault((hit.file, hit.path), hit)
    return tuple(by_path.values())


def article_readings(source, text, rules, page=1):
    # Keep the decoded article's original offsets and preserve exact line/page substrings.
    for row in scan_page(source, page, text, rules):
        assert text[row.offset:row.offset + len(row.quote)] == row.quote
        yield row


def latest_disagreements(archive_rows, kit_rows):
    pool = defaultdict(list)
    for row in kit_rows:
        if row.comparable and edition_key(row.source.edition):
            pool[evidence_key(row)].append(row)
    latest = {key: newest_candidates(rows) for key, rows in pool.items()}
    for item in archive_rows:
        if not item.comparable:
            continue
        peers = latest.get(evidence_key(item), ())
        if peers and all(contradicts(item.measure, peer.measure) for peer in peers):
            yield item, peers


def scan_zims(zims, tier_for_archive, limit):
    rules_by_quantity = defaultdict(list)
    for rule in RULES:
        rules_by_quantity[rule.quantity].append(rule)
    if set(QUERIES) != set(rules_by_quantity):
        raise ValueError("Search plan must cover all quantity selectors")

    by_article = defaultdict(set)
    counts = defaultdict(Counter)
    for quantity, phrases in QUERIES.items():
        for hit in archive_candidates(zims, phrases, limit):
            by_article[(hit.file, hit.path)].add(quantity)
            counts[quantity]["candidate_articles"] += 1

    rows = []
    locators = {}
    archives = defaultdict(Counter)
    for (file, path), quantities in sorted(by_article.items()):
        name = Path(file).name
        archives[name]["candidate_articles"] += 1
        article = zims.article(file, path)
        if not article or not article[1].strip():
            archives[name]["missing_text"] += 1
            continue
        title, text = article
        label = f"{name}::{path}"
        locators[label] = {"archive": name, "path": path, "title": title, "format": "html"}
        source = Source(label, None, tier_for_archive(name), (), "decoded ZIM article")
        archives[name]["readable_articles"] += 1
        rules = tuple(rule for q in sorted(quantities) for rule in rules_by_quantity[q])
        for row in article_readings(source, text, rules):
            counts[row.quantity]["readings"] += 1
            counts[row.quantity]["comparison_eligible"] += row.comparable
            archives[name]["readings"] += 1
            rows.append(row)
    return rows, locators, counts, archives


def fas_pdf_readings(zims, tier_for_archive, locators):
    from pypdfium2 import PdfDocument

    rows = []
    inventory = []
    for file, opened in zims.open.items():
        name = Path(file).name
        if not name.startswith("irp.fas.org_"):
            continue
        for path in FAS_PATHS:
            result = {"archive": name, "path": path, "status": "missing"}
            inventory.append(result)
            if not opened.archive.has_entry_by_path(path):
                continue
            entry = opened.archive.get_entry_by_path(path)
            item = entry.get_item()
            if item.mimetype != "application/pdf":
                result["status"] = item.mimetype
                continue
            label = f"{name}::{path}"
            locators[label] = {"archive": name, "path": path, "title": entry.title, "format": "pdf"}
            source = Source(label, None, tier_for_archive(name), (), "ZIM attachment via PDFium")
            document = PdfDocument(bytes(item.content))
            total = 0
            start = len(rows)
            try:
                for index, page in enumerate(document, 1):
                    textpage = page.get_textpage()
                    try:
                        text = textpage.get_text_bounded()
                    finally:
                        textpage.close()
                        page.close()
                    if text.strip():
                        total += 1
                        rows.extend(article_readings(source, text, RULES, index))
                result.update(status="read", pages=len(document), text_pages=total,
                              readings=len(rows) - start)
            finally:
                document.close()
    return rows, inventory


def archive_record(row, locators):
    reading = asdict(row)
    reading["article"] = locators[row.source.document]
    if reading["article"]["format"] == "html":
        reading["page"] = None
    return reading


def audit_zims(kit, mirror=DEFAULT_MIRROR, limit=8):
    if limit <= 0:
        raise ValueError("Positive search limit required")
    sys.path.insert(0, str(mirror))
    from ranking import SourceTier
    from zim_search import ZimLibrary

    zims = ZimLibrary.kit(kit)

    def tier(name):
        return SourceTier.for_zim(name).name.lower()

    readings, locators, quantity_counts, archive_counts = scan_zims(zims, tier, limit)
    pdf_readings, pdf_inventory = fas_pdf_readings(zims, tier, locators)
    readings.extend(pdf_readings)
    active = {row.quantity for row in readings if row.comparable}
    peer_rules = tuple(rule for rule in RULES if rule.compare and rule.quantity in active)
    sources, inventory = load_corpus(kit)
    peers = [row for source, pages in sources
             for n, page in enumerate(pages, 1)
             for row in scan_page(source, n, page, peer_rules)]
    flags = list(latest_disagreements(readings, peers))
    return {
        "per_query_per_archive_limit": limit,
        "quantity_queries": QUERIES,
        "quantity_counts": {q: dict(quantity_counts[q]) for q in QUERIES},
        "archives": {Path(name).name: dict(archive_counts[Path(name).name]) for name in zims.open},
        "embedded_fas_pdfs": pdf_inventory,
        "kit_inventory": inventory,
        "candidate_flags": [
            {"zim": archive_record(item, locators),
             "newest_matched_kit": [record(peer) for peer in candidates]}
            for item, candidates in flags
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kit", type=Path)
    parser.add_argument("--mirror", type=Path, default=DEFAULT_MIRROR)
    parser.add_argument("--per-query", type=int, default=8)
    args = parser.parse_args()
    json.dump(audit_zims(args.kit, args.mirror, args.per_query), sys.stdout, indent=2, ensure_ascii=True)
    print()


if __name__ == "__main__":
    main()
