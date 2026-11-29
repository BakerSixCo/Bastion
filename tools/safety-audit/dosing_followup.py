"""Export local pediatric dose and medication unit review evidence."""

import argparse
from collections import Counter
from dataclasses import asdict
import json
from pathlib import Path
import re
import sys

from dosing import SPACE, dose_corpus, groups, scan_medications
from dosing_pediatric import ceiling_for, pediatric_pairs, pediatric_reading, table_pediatric
from dosing_units import unit_leads


def dose_offset(row):
    """Map the normalized quantity's position back to the verbatim source."""
    start = row.measurement.start
    normalized = 0
    for token in re.finditer(r"\S+", row.quote):
        width = len(token[0])
        if normalized <= start < normalized + width:
            return row.offset + token.start() + start - normalized
        normalized += width + 1
    raise ValueError(f"Dose offset outside quoted source: {row.source.document}:{row.page}")


def dose_key(row):
    value = row.measurement
    return dose_offset(row), value.unit, value.low, value.high


def record(row, unit_review, pediatric=None, ceiling=None):
    value = row.measurement
    sentence = SPACE.sub(" ", row.quote)
    assert sentence[value.start:value.end] == value.original
    result = {
        "document": row.source.document,
        "edition": row.source.edition,
        "source_flags": row.source.flags,
        "source_text": row.source.text_source,
        "page": row.page,
        "line": row.line,
        "offset": row.offset,
        "dose_offset": dose_offset(row),
        "quote": row.quote,
        "drug": row.drug,
        "attribution": row.attribution,
        "label_quote": row.label_quote,
        "label_offset": row.label_offset,
        "original_amount": value.original,
        "unit": value.unit,
        "range": (value.low, value.high),
        "role": value.role,
        "conditions": dict(row.profile),
        "unit_leads": unit_review,
    }
    if pediatric:
        result["pediatric"] = {
            "age": asdict(pediatric.age) if pediatric.age else None,
            "weight": asdict(pediatric.weight) if pediatric.weight else None,
            "basis": pediatric.basis,
            "attribution": pediatric.attribution,
            "section_offset": pediatric.section,
            "maximum": asdict(ceiling) if ceiling else None,
        }
    return result


def priority(item):
    unit_tags = item["unit_leads"]
    child = item.get("pediatric", {})
    dose = item["role"] in {"dose", "maximum", "minimum"}
    if dose and any("mixed" in tag or "without" in tag or "unresolved" in tag for tag in unit_tags):
        rank = 0
    elif dose and child.get("basis") == "no weight in scope" and child.get("maximum") is None:
        rank = 1
    elif dose and child and child["maximum"] is None:
        rank = 2
    elif dose and unit_tags:
        rank = 3
    elif dose:
        rank = 4
    else:
        rank = 5
    return rank, item["document"], item["page"] or 0, item["dose_offset"], item["drug"]


def followup(kit, cache=None):
    sources, inventory, aliases, names, _ = dose_corpus(kit, cache)
    raw_readings = []
    children = []
    evidence = []
    for source, pages in sources:
        for index, text in enumerate(pages, 1):
            rows = list(scan_medications(source, index, text, aliases, names))
            raw_readings.extend(rows)
            pediatric = {}
            for row in rows:
                if child := pediatric_reading(row, aliases, names):
                    pediatric[dose_key(row)] = child
            for child in table_pediatric(source, index, text, aliases, names):
                pediatric[dose_key(child.row)] = child

            children.extend(pediatric.values())
            for child in pediatric.values():
                row = child.row
                assert row.quote == text[row.offset:row.offset + len(row.quote)]
                cap = ceiling_for(child, pediatric.values())
                evidence.append(record(row, unit_leads(row), child, cap))
            for row in rows:
                tags = unit_leads(row)
                if tags and dose_key(row) not in pediatric:
                    evidence.append(record(row, tags))

    recognized = [item for item in evidence if "pediatric" in item and item["role"] != "ambiguous"]
    return {
        "inventory": inventory,
        "baseline_readings": len(raw_readings),
        "exported_evidence": len(evidence),
        "unit_leads": dict(Counter(tag for item in evidence for tag in item["unit_leads"])),
        "pediatric_readings": len(children),
        "pediatric_candidate_roles": dict(Counter(row.row.measurement.role for row in children)),
        "pediatric_administered_basis": dict(Counter(row["pediatric"]["basis"] for row in recognized)),
        "pediatric_without_maximum_in_scope": sum(
            row["pediatric"]["maximum"] is None for row in recognized),
        "pediatric_disagreements": [
            {"first": record(first, unit_leads(first)), "second": record(second, unit_leads(second)),
             "possible_thousandfold_unit_scale": scale}
            for first, second, scale in pediatric_pairs(children)
        ],
        "strict_base_unit_scale_disagreements": [
            group for group in groups(raw_readings) if group["possible_thousandfold_unit_scale"]
        ],
    }, sorted(evidence, key=priority)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kit", type=Path)
    parser.add_argument("--pdfbox-cache", type=Path)
    parser.add_argument("--evidence", type=Path, help="Optional exact-source JSON Lines export")
    args = parser.parse_args()
    summary, rows = followup(args.kit, args.pdfbox_cache)
    if args.evidence:
        with args.evidence.open("w", encoding="utf-8", newline="\n") as out:
            for row in rows:
                print(json.dumps(row, ensure_ascii=False), file=out)
    json.dump(summary, sys.stdout, ensure_ascii=True, indent=2)
    print()


if __name__ == "__main__":
    main()
