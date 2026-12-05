"""Classify date-scoped kit passages against the newest matching evidence."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import sys

from audit import RULES as QUANTITY_RULES, record
from audit_core import contradicts, scan_page, tolerance
from corpus import load_corpus
from historic_field_rules import RULES as FIELD_RULES
from historic_medical_rules import RULES as MEDICAL_RULES


RULES = QUANTITY_RULES + FIELD_RULES + MEDICAL_RULES
DATE = re.compile(r"\d{4}(?:-\d{2}(?:-\d{2})?)?")
CLASS_ORDER = ("contradicted", "superseded wording", "no newer source", "unresolved")


def edition_key(edition):
    if not edition or not DATE.fullmatch(edition):
        return ()
    return tuple(int(part) for part in edition.split("-"))


def is_older(left, right):
    """Order dates only at their common precision."""
    a, b = edition_key(left), edition_key(right)
    precision = min(len(a), len(b))
    return a[:precision] < b[:precision]


def historic(source):
    date = edition_key(source.edition)
    return "historic" in source.flags or bool(date and date[0] < 2010)


def evidence_key(item):
    return item.quantity, item.context, item.measure.unit


def exact_meaning(old, newer):
    if old.bound != newer.bound:
        return False
    if old.unit == "choice":
        return old.label == newer.label
    slack = tolerance(old, newer)
    return abs(old.low - newer.low) <= slack and abs(old.high - newer.high) <= slack


def newest_candidates(rows):
    editions = {row.source.edition for row in rows}
    latest = {edition for edition in editions
              if not any(is_older(edition, other) for other in editions)}
    return [row for row in rows if row.source.edition in latest]


def classify(rows):
    matches = defaultdict(list)
    for item in rows:
        if item.comparable:
            matches[evidence_key(item)].append(item)
    for item in rows:
        if not historic(item.source):
            continue
        if not item.comparable or not edition_key(item.source.edition):
            yield item, "unresolved", (), "Condition, value attribution or edition unresolved"
            continue

        peers = [other for other in matches[evidence_key(item)]
                 if other.source.document != item.source.document]
        newer = newest_candidates([other for other in peers
                                   if is_older(item.source.edition, other.source.edition)])
        if not newer:
            if any(not edition_key(other.source.edition) for other in peers):
                yield item, "unresolved", (), "Matching peer lacks a verified date"
            else:
                yield item, "no newer source", (), "No newer matched extraction"
            continue

        # Retain every distinct matching passage at the latest known precision.
        verdicts = {
            "same" if exact_meaning(item.measure, other.measure) else
            "differs" if contradicts(item.measure, other.measure) else
            "overlap"
            for other in newer
        }
        if verdicts == {"differs"}:
            yield item, "contradicted", tuple(newer), "Latest comparable extraction differs"
        elif verdicts == {"same"}:
            yield item, "superseded wording", tuple(newer), "Latest extraction has the same reading"
        else:
            yield item, "unresolved", tuple(newer), "Latest readings mix results or overlap"


def audit_historic(kit, cache=None, rules=RULES):
    documents, scan = load_corpus(kit, cache)
    scope = []
    date_unknown = []
    readings = []
    for source, pages in documents:
        if not edition_key(source.edition):
            date_unknown.append(source.document)
        if historic(source):
            scope.append(source.document)
            for index, page in enumerate(pages, 1):
                readings.extend(scan_page(source, index, page, rules))

    matchable = {item.quantity for item in readings if item.comparable}
    active_rules = tuple(rule for rule in rules if rule.compare and rule.quantity in matchable)
    if active_rules:
        current_documents, _ = load_corpus(kit, cache)
        for source, pages in current_documents:
            if historic(source):
                continue
            for index, page in enumerate(pages, 1):
                readings.extend(scan_page(source, index, page, active_rules))

    classified = list(classify(readings))
    classified.sort(key=lambda item: (
        CLASS_ORDER.index(item[1]), item[0].quantity,
        item[0].source.document, item[0].page, item[0].offset,
    ))
    counts = Counter(status for _, status, _, _ in classified)
    source_counts = Counter(item.source.document for item, _, _, _ in classified)
    return {
        "inventory": scan,
        "in_scope": scope,
        "unverified_dates": date_unknown,
        "in_scope_sources_without_readings": [item for item in scope if not source_counts[item]],
        "historic_counts": dict(counts),
        "total_readings": len(readings),
        "rows": [
            {"status": status, "reason": reason, "historical": record(item),
             "newest_matches": [record(other) for other in latest]}
            for item, status, latest, reason in classified
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kit", type=Path)
    parser.add_argument("--pdfbox-cache", type=Path)
    args = parser.parse_args()
    json.dump(audit_historic(args.kit, args.pdfbox_cache), sys.stdout, ensure_ascii=True, indent=2)
    print()


if __name__ == "__main__":
    main()
