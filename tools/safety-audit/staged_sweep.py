"""Compare explicitly staged reference files with the installed kit, in place."""

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from audit import record
from audit_core import scan_page
from bundle_sweep import BUNDLE_RULES, pdf_text, publication, selected_rules
from corpus import Source
from dosing import comparison_key, dose_corpus, dose_disagrees, scan_medications
from historic import is_older, newest_candidates
from zim_values import latest_disagreements


BATCHES = {
    "lane-e": ("kit-8", "kit-9", "kit-10", "kit-11", "kit-12"),
    "claude": ("kit-8-claude", "kit-9-claude", "kit-10-claude"),
}
SUPPORTED = {".pdf", ".md", ".txt"}
SCOPE_ONLY = {"kit-8-claude", "kit-10-claude"}
CLINICAL_SAFETY_PAGE = re.compile(
    r"\b(?:medical evacuation|first[- ]aid|hypothermia|heat (?:illness|injury)|"
    r"cardiac arrest|chest compressions|medical aid|first responder|prevent accidental injury|"
    r"bleeding control|protective eyewear|wound care|unintentional injury)\b", re.I,
)
TEXT_ARTIFACT = re.compile(r"[\x00-\x08\x0e-\x1b\x7f-\x84\x86-\x9f\ufffd\ue000-\uf8ff]")


def artifacts(text):
    return sum(1 for _ in TEXT_ARTIFACT.finditer(text))


def stage_files(roots, batches=BATCHES):
    chosen = []
    missing = []
    for owner, owner_batches in batches.items():
        for batch in owner_batches:
            folder = roots[owner] / batch
            if not folder.is_dir():
                missing.append(f"{owner}/{batch}")
                continue
            for path in sorted(folder.rglob("*")):
                if path.is_file():
                    if not path.resolve().is_relative_to(folder.resolve()):
                        raise ValueError(f"Staged path points outside the named batch: {path.name}")
                    chosen.append((owner, batch, path))
    return chosen, missing


def extract(path, payload):
    extension = path.suffix.lower()
    if extension not in SUPPORTED:
        return [], "unsupported file format"
    if extension == ".pdf":
        if b"%PDF-" not in payload[:1024]:
            return [], "file lacks PDF signature"
        try:
            return pdf_text(payload), "PDFium"
        except (RuntimeError, ValueError, IndexError) as error:
            return [], f"PDF extraction error: {type(error).__name__}"
    try:
        return [payload.decode("utf-8-sig")], "UTF-8 source"
    except UnicodeDecodeError:
        return [], "text is not UTF-8"


def page_in_scope(batch, text):
    return batch not in SCOPE_ONLY or bool(CLINICAL_SAFETY_PAGE.search(text))


def slim_locator(item, inventory):
    metadata = inventory[item.source.document]
    entry = {"source": item.source.document, "sha256": metadata["sha256"]}
    if not metadata["clinical_page_filter"]:
        entry.update(page=item.page if metadata["filename"].lower().endswith(".pdf") else None,
                     line=item.line, offset=item.offset)
    return entry


def matchable_staged_doses(rows, kit_doses):
    for row in rows:
        key = comparison_key(row)
        if key is None:
            continue
        candidates = newest_candidates([
            peer for peer in kit_doses[key]
            if peer.source.edition and (not row.source.edition or is_older(row.source.edition, peer.source.edition))
        ])
        if candidates and all(dose_disagrees(row.measurement, peer.measurement) for peer in candidates):
            yield row, candidates


def audit_staged(kit, roots, batches=BATCHES):
    staged, missing = stage_files(roots, batches)
    items = {}
    reads, doses = [], []
    sources, kit_inventory, aliases, names, _ = dose_corpus(kit)
    for owner, batch, path in staged:
        payload = path.read_bytes()
        pages, extraction = extract(path, payload)
        label = f"{owner}/{path.relative_to(roots[owner]).as_posix()}"
        opening = "\n".join(pages[:4])
        year, basis = publication(path.stem, opening)
        source = Source(label, year, "reference", (), extraction, basis)
        textful = checked = chars = artifact_count = 0
        start_read, start_dose = len(reads), len(doses)
        for index, text in enumerate(pages, 1):
            if not text.strip():
                continue
            textful += 1
            chars += len(text)
            artifact_count += artifacts(text)
            if not page_in_scope(batch, text):
                continue
            checked += 1
            reads.extend(scan_page(source, index, text, selected_rules(text, BUNDLE_RULES)))
            doses.extend(scan_medications(source, index, text, aliases, names))
        items[label] = {
            "source": label, "owner": owner, "batch": batch,
            "filename": path.name, "bytes": len(payload), "sha256": sha256(payload).hexdigest(),
            "edition": year, "edition_basis": basis, "extraction": extraction,
            "pages": len(pages) if path.suffix.lower() == ".pdf" else None,
            "text_units": textful, "safe_topic_units_screened": checked,
            "text_chars": chars, "encoding_artifacts": artifact_count,
            "quantity_and_first_aid_rows": len(reads) - start_read,
            "medication_rows": len(doses) - start_dose,
            "clinical_page_filter": batch in SCOPE_ONLY,
        }

    active = {row.quantity for row in reads if row.comparable}
    rules = tuple(rule for rule in BUNDLE_RULES if rule.compare and rule.quantity in active)
    dose_keys = {key for row in doses if (key := comparison_key(row)) is not None}
    kit_readings = []
    kit_doses = defaultdict(list)
    for source, pages in sources:
        for index, text in enumerate(pages, 1):
            if rules:
                kit_readings.extend(scan_page(source, index, text, selected_rules(text, rules)))
            if dose_keys:
                for row in scan_medications(source, index, text, aliases, names):
                    key = comparison_key(row)
                    if key in dose_keys:
                        kit_doses[key].append(row)

    def location_only(item):
        return items[item.source.document]["clinical_page_filter"]

    quantity = []
    for row, peers in latest_disagreements(reads, kit_readings):
        entry = slim_locator(row, items)
        entry["quantity"] = row.quantity
        if not location_only(row):
            entry["candidate"] = record(row)
        entry["peers"] = [record(peer) for peer in peers]
        quantity.append(entry)

    medication = []
    for row, peers in matchable_staged_doses(doses, kit_doses):
        entry = slim_locator(row, items)
        if not location_only(row):
            entry["candidate"] = asdict(row)
        entry["peers"] = [asdict(peer) for peer in peers]
        medication.append(entry)
    return {
        "files": list(items.values()),
        "batch_counts": dict(Counter(f"{r['owner']}/{r['batch']}" for r in items.values())),
        "missing_batch_folders": missing,
        "kit_inventory": kit_inventory,
        "quantity_leads": quantity,
        "dose_leads": medication,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kit", type=Path)
    parser.add_argument("lane_e", type=Path, help="Dated Lane E staging root")
    parser.add_argument("claude", type=Path, help="Dated Claude staging root")
    parser.add_argument("--lane-e-batches", nargs="+", help="Explicit Lane E batch names only")
    args = parser.parse_args()
    batches = BATCHES
    if args.lane_e_batches:
        if any(not re.fullmatch(r"kit-[1-9][0-9]*", name) for name in args.lane_e_batches):
            parser.error("Lane E batch names must use kit-N")
        if len(set(args.lane_e_batches)) != len(args.lane_e_batches):
            parser.error("Lane E batch names must be unique")
        batches = {"lane-e": tuple(args.lane_e_batches)}
    result = audit_staged(args.kit, {"lane-e": args.lane_e, "claude": args.claude}, batches)
    json.dump(result, sys.stdout, ensure_ascii=True, indent=2)
    print()


if __name__ == "__main__":
    main()
