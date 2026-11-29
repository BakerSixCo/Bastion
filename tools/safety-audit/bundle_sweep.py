"""Read-only inventory and local safety comparator for imported bundle PDFs."""

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3
import sys

from audit import record
from audit_core import pattern, scan_page
from corpus import MONTH, Source
from dosing import comparison_key, dose_corpus, dose_disagrees, scan_medications
from historic import RULES, is_older, newest_candidates
from zim_values import latest_disagreements


ARCHIVE = re.compile(r"\(([^()]+\.zim)\)", re.I)
BUNDLE_RULES = tuple(
    rule for rule in RULES if not rule.quantity.startswith("Medication - ")
)
ARCHIVE_TIERS = {"irp.fas.org_": "official", "zimgit-": "reference"}
FAS = "irp.fas.org_en_military-medicine_2026-10.zim"
POST_DISASTER = "zimgit-post-disaster_en_2024-05.zim"
EXCLUDED_SHIPS = "irp.fas.org/doddir/milmed/ships.pdf"
YEAR = r"(?:19|20)\d{2}"
YEAR_ONLY = re.compile(rf"(?m)^[ \t]*({YEAR})[ \t\r]*$")
IMPRINT = re.compile(
    rf"(?im)^[ \t]*(?:(?:Published|Revised|Updated|Edition|Version)[ :–-]+)?"
    rf"(?:(?:\d{{1,2}}[ \t]+)?(?:{MONTH})(?:[ \t]+[0-9]{{1,2}},)?[ \t]+)({YEAR})[ \t\r]*$",
)
NAMED_EDITION = re.compile(rf"(?i)\b(?:first|second|third|fourth|fifth|revised|updated)\s+(?:\w+\s+){{0,3}}"
                           rf"(?:edition|revision)[,\s:–-]+(?:(?:{MONTH})\s+)?({YEAR})\b")
TITLE_YEAR = re.compile(rf"[ \t(]({YEAR})(?:\)|[ \t]*)$")
SEASON_YEAR = re.compile(rf"(?im)^[ \t]*(?:spring|summer|autumn|fall|winter) ({YEAR})[ \t\r]*$")
COPYRIGHT = re.compile(rf"(?i)(?:copyright[ \t]*)?©[ \t]*({YEAR})")


VERIFIED_DATES = {
    (FAS, "irp.fas.org/doddir/milmed/prevserv.pdf"):
        ("Washington, DC, 28 August 2000", "2000", "dated Army edition, PDF p. 2"),
    (FAS, EXCLUDED_SHIPS):
        ("2003 Edition", "2003", "2003 Edition, PDF p. 3"),
    (POST_DISASTER, "files/Nuclear Threats (5).pdf"):
        ("Updated and Expanded 1987 Edition", "1987", "updated and expanded edition, PDF p. 4"),

    (POST_DISASTER, "files/Food Preparation (14).pdf"):
        ("Third revised edition: 2004", "2004", "third revised edition, PDF p. 2"),
    (POST_DISASTER, "files/Water (2).pdf"):
        ("Revised - July 2013", "2013", "revised July 2013, PDF p. 2"),
    (POST_DISASTER, "files/Water (3).pdf"):
        ("Office of Water September 2000", "2000", "September 2000 imprint, PDF p. 1"),
    ("zimgit-medicine_en_2024-08.zim", "files/First Aid and Medicine (11).pdf"):
        ("Twelfth printing: October 2011", "2011", "October 2011 printing of revised English edition, PDF p. 2"),
}


@dataclass(frozen=True)
class Bundle:
    doc_id: int
    archive: str
    path: str
    title: str
    digest: str

    @property
    def source_name(self):
        return f"{self.archive}::{self.path}"


def inventory(export, db):
    with export.open(encoding="utf-8-sig", newline="") as stream:
        exported = [r for r in csv.DictReader(stream) if ARCHIVE.search(r["provenance"])]
    database = {
        row[0]: row for row in db.execute(
            "select id, title, filename, provenance, sha256 from docs where lower(provenance) like '%.zim%'"
        )
    }
    bundles = []
    for row in exported:
        doc_id = int(row["doc_id"])
        _, title, path, provenance, digest = database.pop(doc_id)
        archive = ARCHIVE.search(row["provenance"])[1]
        if path != row["filename"] or ARCHIVE.search(provenance)[1] != archive:
            raise ValueError(f"Bundle provenance mismatch on document {doc_id}")
        if not path.lower().endswith(".pdf"):
            raise ValueError(f"Non-PDF entry in bundle export for document {doc_id}")
        bundles.append(Bundle(doc_id, archive, path, title, digest))
    if database:
        raise ValueError("Database and CSV bundle inventories differ")
    if len({(row.archive, row.path) for row in bundles}) != len(bundles):
        raise ValueError("Duplicate archive paths in bundle inventory")
    return bundles


def publication(title, opening, bundle=None):
    if bundle is not None:
        verified = VERIFIED_DATES.get((bundle.archive, bundle.path))
        if verified and verified[0] in re.sub(r"\s+", " ", opening):
            return verified[1], verified[2]

    prefix = opening[:5350]
    cleaned_title = re.sub(r"\s+\([^)]*(?:\(\d+\)|\.pdf)[^)]*\)$", "", title)
    titled = TITLE_YEAR.search(cleaned_title)
    if titled and cleaned_title.casefold() in prefix[:1250].casefold():
        return titled[1], "export title and matching opening title"
    editions = {m[1] for m in NAMED_EDITION.finditer(prefix)}
    if len(editions) == 1:
        return next(iter(editions)), "named edition on opening pages"
    if len(editions) > 1:
        return None, "competing dates in opening edition history"
    season = SEASON_YEAR.search(prefix[:1250])
    if season:
        return season[1], "season and year on cover"
    imprint = IMPRINT.search(prefix[:2100])
    if imprint:
        return imprint[1], "opening dated imprint"
    cover_dates = {m[1] for m in YEAR_ONLY.finditer(prefix[:1250])}
    if len(cover_dates) == 1:
        return next(iter(cover_dates)), "opening standalone year"
    rights = COPYRIGHT.search(prefix)
    if rights:
        return None, f"copyright {rights[1]}, edition unverified"
    return None, "publication date unverified"


def pdf_text(blob):
    from pypdfium2 import PdfDocument

    pdf = PdfDocument(blob)
    pages = []
    try:
        for page in pdf:
            text_page = page.get_textpage()
            try:
                pages.append(text_page.get_text_bounded())
            finally:
                text_page.close()
                page.close()
    finally:
        pdf.close()
    return pages


def text_chunks(bundle, db):
    return {
        ordinal + 1: text for ordinal, text in db.execute(
            "select c.ord, f.c0content from chunks c join chunk_fts_content f on f.docid=c.id "
            "where c.doc_id=? order by c.ord", (bundle.doc_id,),
        ) if text
    }


def exported_opening(bundle, db):
    result = db.execute("select substr(c1content,1,5350) from doc_fts_content where docid=?",
                        (bundle.doc_id,)).fetchone()
    return (result[0] or "") if result else ""


def read_bundle(bundle, archives, db):
    possible = (bundle.archive, POST_DISASTER) if bundle.archive != POST_DISASTER else (POST_DISASTER,)
    note = "original archive unavailable"
    original_pages = 0
    for candidate in possible:
        archive = archives.get(candidate)
        if archive is None:
            continue
        if not archive.has_entry_by_path(bundle.path):
            if candidate == bundle.archive:
                note = "archive path unavailable"
            continue
        try:
            item = archive.get_entry_by_path(bundle.path).get_item()
            if item.mimetype != "application/pdf":
                if candidate == bundle.archive:
                    note = f"archive entry has MIME type {item.mimetype}"
                continue
            payload = bytes(item.content)
            if sha256(payload).hexdigest() != bundle.digest.lower():
                note = "archive PDF digest differs from device export"
                continue
            pages = pdf_text(payload)
            original_pages = len(pages)
            if not any(page.strip() for page in pages):
                note = "archive PDF has no extractable text"
                continue
            opening = "\n".join(pages[:4])
            note = "exact archive digest" if candidate == bundle.archive else "byte-identical cross-archive copy"
            return "PDF page", dict(enumerate(pages, 1)), opening, note, original_pages, candidate
        except (RuntimeError, ValueError, IndexError) as error:
            note = f"archive extraction error: {type(error).__name__}"
    chunks = text_chunks(bundle, db)
    kind = "indexed chunk" if chunks else "no readable text"
    return kind, chunks, exported_opening(bundle, db), note, original_pages, None


def archive_location(item, by_source):
    data = asdict(item)
    location = by_source[item.source.document]
    data["archive"] = location["archive"]
    data["path"] = location["path"]
    data["doc_id"] = location["doc_id"]
    data["locator_type"] = location["locator_type"]
    if "page" in data and location["locator_type"] != "PDF page":
        data["chunk"] = data["page"]
        data["page"] = None
    return data


def selected_rules(text, rules):
    # Anchors without line assertions can be safely rejected against the whole
    # normalized page before applying the usual snippet-level matching.
    page = re.sub(r"\s+", " ", text)
    matches = {}
    for rule in rules:
        if rule.anchor not in matches:
            matches[rule.anchor] = "^" in rule.anchor or "$" in rule.anchor or bool(pattern(rule.anchor).search(page))
    return tuple(rule for rule in rules if matches[rule.anchor])


def audit_bundles(kit, export, database, *, progress=False):
    from libzim.reader import Archive

    quantities, medication_rows = [], []
    sources, inventory_data, aliases, names, _ = dose_corpus(kit)
    items = {}
    peer_quantities, peer_medications = [], defaultdict(list)
    with sqlite3.connect(database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True) as db:
        bundles = inventory(export, db)
        archives = {
            name: Archive(kit / name) for name in sorted({b.archive for b in bundles})
            if (kit / name).is_file()
        }
        for position, bundle in enumerate(bundles, 1):
            if progress:
                print(f"Bundle {position}/{len(bundles)} (export id {bundle.doc_id})", file=sys.stderr, flush=True)
            locator_kind, texts, opening, note, original_pages, backing_archive = read_bundle(
                bundle, archives, db,
            )
            year, date_evidence = publication(bundle.title, opening, bundle)
            if bundle.archive == FAS and re.fullmatch(r"irp\.fas\.org/doddir/milmed/corpsman-pt[23]\.pdf", bundle.path):
                year, date_evidence = "2000", "August 2000 cover of same Navy Corpsman volume, Part 1 p. 1"
            tier = next((v for stem, v in ARCHIVE_TIERS.items() if bundle.archive.startswith(stem)), "reference")
            source = Source(bundle.source_name, year, tier, (), locator_kind, date_evidence)
            start_q, start_d = len(quantities), len(medication_rows)
            text_pages = 0
            for index, text in texts.items():
                if not text.strip():
                    continue
                text_pages += 1
                quantities.extend(scan_page(source, index, text, selected_rules(text, BUNDLE_RULES)))
                medication_rows.extend(scan_medications(source, index, text, aliases, names, location=index))
            items[bundle.source_name] = {
                **asdict(bundle),
                "edition": year,
                "edition_basis": date_evidence,
                "locator_type": locator_kind,
                "review_units": text_pages,
                "pdf_pages": original_pages,
                "extraction_note": note,
                "backing_archive": backing_archive,
                "quantity_readings": len(quantities)-start_q,
                "dose_readings": len(medication_rows)-start_d,
                "listed_excluded_ships_path": bundle.path == EXCLUDED_SHIPS and tier == "official",
            }
    active_quantities = {row.quantity for row in quantities if row.comparable}
    active_rules = tuple(rule for rule in RULES if rule.compare and rule.quantity in active_quantities)
    active_doses = {key for row in medication_rows if (key:=comparison_key(row)) is not None}
    if progress:
        print("Comparing dated kit peers", file=sys.stderr, flush=True)
    for source, pages in sources:
        for number, text in enumerate(pages, 1):
            peer_quantities.extend(scan_page(source, number, text, selected_rules(text, active_rules)))
            if active_doses:
                for row in scan_medications(source, number, text, aliases, names):
                    key = comparison_key(row)
                    if key in active_doses:
                        peer_medications[key].append(row)

    quantity_leads = [
        {"bundle": archive_location(row, items), "peers": [record(other) for other in peers]}
        for row, peers in latest_disagreements(quantities, peer_quantities)
    ]
    dosing_leads = []
    for row in medication_rows:
        key = comparison_key(row)
        if key is None or not row.source.edition:
            continue
        peers = newest_candidates([peer for peer in peer_medications[key]
                                   if is_older(row.source.edition, peer.source.edition)])
        if peers and all(dose_disagrees(row.measurement, peer.measurement) for peer in peers):
            dosing_leads.append({"bundle": archive_location(row, items), "peers": [asdict(p) for p in peers]})
    return {
        "inventory": list(items.values()),
        "kit_inventory": inventory_data,
        "coverage": dict(Counter(row["locator_type"] for row in items.values())),
        "quantity_leads": quantity_leads,
        "dosing_leads": dosing_leads,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kit", type=Path)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("db", type=Path)
    parser.add_argument("--progress", action="store_true")
    args = parser.parse_args()
    json.dump(audit_bundles(args.kit, args.inventory, args.db, progress=args.progress), sys.stdout, indent=2, ensure_ascii=True)
    print()


if __name__ == "__main__":
    main()
