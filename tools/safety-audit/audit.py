"""Run the offline kit evidence audit and emit JSON for reviewer inspection."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import re
import sys

from audit_core import SMALL_MASS_TOLERANCE, TOLERANCE, disagreements, scan_page
from corpus import load_corpus
from field_rules import RULES as FIELD_RULES
from medical_rules import RULES as MEDICAL_RULES


RULES = MEDICAL_RULES + FIELD_RULES


def evidence_audit(kit, pdfbox_cache=None, rules=RULES):
    sources, inventory = load_corpus(kit, pdfbox_cache)
    evidence = []
    for source, pages in sources:
        for number, page in enumerate(pages, 1):
            evidence.extend(scan_page(source, number, page, rules))
    return inventory, evidence, list(disagreements(evidence))


def record(item):
    row = asdict(item)
    if not item.source.document.casefold().endswith(".pdf"):
        row["page"] = None
    return row


def newest_readings(items):
    editions = {item.source.document: item.source.edition for item in items}
    known = {document: edition for document, edition in editions.items() if edition}
    newest = max(known.values(), default="")
    # A year-only date cannot settle ordering within the same year.
    if any(len(edition) == 4 and edition == newest[:4] for edition in known.values()):
        newest = newest[:4]
    return {
        "known_newest": sorted(document for document, edition in known.items() if edition.startswith(newest)),
        "edition_unrecorded": sorted(editions.keys() - known.keys()),
    }


def make_output(inventory, evidence, flags, rules, view):
    quantities = {}
    for name in sorted({rule.quantity for rule in rules}):
        rows = [item for item in evidence if item.quantity == name]
        quantities[name] = {
            "readings": len(rows),
            "comparable_readings": sum(item.comparable for item in rows),
            "documents": sorted({item.source.document for item in rows}),
            "comparison_documents": sorted({item.source.document for item in rows if item.comparable}),
        }
    output = {
        "inventory": inventory,
        "rounding_tolerance_by_unit": TOLERANCE,
        "tolerance_g_when_both_below_0.01_g": SMALL_MASS_TOLERANCE,
        "quantities": quantities,
        "flag_count": len(flags),
        "flags": [
            {
                "quantity": quantity,
                "context": dict(context),
                "unit": unit,
                "disagreeing_pairs": pair_count,
                **newest_readings(items),
                "readings": [record(item) for item in items],
            }
            for (quantity, context, unit), items, pair_count in flags
        ],
    }
    if view == "evidence":
        output["evidence"] = [record(item) for item in evidence]
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kit", type=Path, help="source kit directory containing docs/ and sources.json")
    parser.add_argument("--pdfbox-cache", type=Path, help="explicit page-delimited cache from Lane C")
    parser.add_argument("--quantity", help="restrict the audit to quantity names matching this regex")
    parser.add_argument("--view", choices=("flags", "evidence"), default="flags")
    args = parser.parse_args()
    rules = RULES
    if args.quantity:
        try:
            select = re.compile(args.quantity, re.IGNORECASE)
        except re.error as error:
            parser.error(str(error))
        rules = tuple(rule for rule in rules if select.search(rule.quantity))
        if not rules:
            parser.error("quantity filter matched no rules")
    inventory, evidence, flags = evidence_audit(args.kit, args.pdfbox_cache, rules)
    json.dump(make_output(inventory, evidence, flags, rules, args.view), sys.stdout, ensure_ascii=True, indent=2)
    print()


if __name__ == "__main__":
    main()
