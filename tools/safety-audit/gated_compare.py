"""Audit same-condition safety evidence in the eight owner-gated kit files."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from audit import record
from audit_core import contradicts, scan_page
from corpus import OWNER_GATED, load_corpus
from dosing import audit_doses
from historic import RULES, edition_key, newest_candidates


def scope(source):
    return source.document in OWNER_GATED or "owner-gated" in source.flags


def profile(item):
    return item.quantity, item.measure.unit, item.context


def compare_gates(gated, peers):
    """Identify disjoint values against all most-recent dated equivalent peers."""
    by_profile = defaultdict(list)
    for item in peers:
        if item.comparable and edition_key(item.source.edition):
            by_profile[profile(item)].append(item)
    for old in gated:
        if not old.comparable:
            continue
        eligible = [item for item in by_profile[profile(old)]
                    if item.source.document != old.source.document]
        latest = newest_candidates(eligible)
        if latest and all(contradicts(old.measure, peer.measure) for peer in latest):
            yield old, latest


def audit_gated(kit):
    batch, inventory = load_corpus(kit)
    gated = []
    peers = []
    gated_documents = []
    for source, pages in batch:
        if scope(source):
            gated_documents.append(source.document)
            for n, page in enumerate(pages, 1):
                gated.extend(scan_page(source, n, page, RULES))

    active = {row.quantity for row in gated if row.comparable}
    comparison_rules = tuple(rule for rule in RULES if rule.compare and rule.quantity in active)
    comparison_batch, _ = load_corpus(kit)
    for source, pages in comparison_batch:
        if not scope(source):
            for n, page in enumerate(pages, 1):
                peers.extend(scan_page(source, n, page, comparison_rules))
    candidate_pairs = list(compare_gates(gated, peers + gated))

    dosed = audit_doses(kit)
    gating = set(gated_documents)
    counts = defaultdict(Counter)
    for row in gated:
        counts[row.source.document]["quantity_and_first_aid"] += 1
        counts[row.source.document]["matched_context_eligible"] += int(row.comparable)
    for row in dosed["rows"]:
        source = row["source"]["document"]
        if source in gating:
            counts[source]["dose_candidate"] += 1
            if row["measurement"]["role"] in {"dose", "minimum", "maximum"}:
                counts[source]["dose_or_bound"] += 1

    return {
        "inventory": inventory,
        "gated": gated_documents,
        "counts": {name: dict(counts[name]) for name in gated_documents},
        "quantity_and_first_aid": [
            {"gated": record(left), "latest_matched": [record(item) for item in right]}
            for left, right in candidate_pairs
        ],
        "dosing_candidates": [
            row for row in dosed["comparison_candidates"]
            if any(item["source"]["document"] in gating for item in row["rows"])
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kit", type=Path)
    args = parser.parse_args()
    json.dump(audit_gated(args.kit), sys.stdout, indent=2, ensure_ascii=True)
    print()


if __name__ == "__main__":
    main()
