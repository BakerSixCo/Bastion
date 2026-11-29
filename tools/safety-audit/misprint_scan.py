"""Scan the installed kit for medication scale and printed calculation review leads."""

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict, replace
from itertools import combinations
import json
from math import isclose
from pathlib import Path
import re
import sys

from dose_readings import MASS, parse_doses
from dosing import SPACE, comparison_key, dose_corpus, hits, scan_medications
from dosing_followup import dose_offset


ROLE = {"dose", "minimum", "maximum", "concentration", "strength"}
MASS_UNIT = re.compile(r"^mg(?: (?:base|elemental))?(?:/|$)")
PRINTED_MASS = re.compile(rf"(?i)(?<![A-Za-zµμ])({MASS})(?![A-Za-z])")
EXPLICIT_ROUTE = re.compile(
    r"\s*(?:IV|IM|IO|PO|SC|SQ|intravenous(?:ly)?|intramuscular(?:ly)?|"
    r"intraosseous(?:ly)?|orally|by mouth)\b", re.I,
)
EXPLICIT_SCHEDULE = re.compile(
    r"^\s*(?:q\s*\d+(?:\s*(?:-|–|to)\s*\d+)?\s*(?:hours?|min(?:utes?)?|h|hr|hrs|d)|"
    r"(?:every|once|twice)\b|PRN\b|daily\b|bolus\b|push\b|stat\b)", re.I,
)
MASS_VALUE = rf"(?<![\w.,/])(?:\d+(?:[.,]\d+)*|\.\d+)\s*{MASS}(?![\w/])"
MASS_EQUALITY = re.compile(
    rf"(?P<left>{MASS_VALUE})\s*(?:=|equals?|is equivalent to)\s*(?P<right>{MASS_VALUE})", re.I,
)
DOSING_CONTEXT = re.compile(r"\b(?:dose|dosing|medication|prescription|infusion)\b", re.I)
DOSE_BOUNDARY = re.compile(r"^[ \t,:–-]*$")
GATE = re.compile(r"\b(?:IV|IM|IO|PO|SC|SQ|intravenous|intramuscular|intraosseous|orally|by mouth)\b", re.I)


def printed_scales(printed):
    result = set()
    for match in PRINTED_MASS.finditer(printed):
        name = match[1].casefold().rstrip(".")
        if name.startswith(("micro", "mcg", "ug", "µg", "μg")):
            result.add("mcg")
        elif name.startswith(("milli", "mg")):
            result.add("mg")
        elif name.startswith(("nano", "ng")):
            result.add("ng")
        else:
            result.add("g")
    return frozenset(result)


def dose_band_distance(first, second):
    if min(first.low, second.low) <= 0:
        return 0
    low, high = sorted((first, second), key=lambda m: m.low)
    return high.low / low.high if low.high else 0


def same_provided_conditions(first, second):
    old, other = dict(first.profile), dict(second.profile)
    for label in ("population", "indication", "frequency", "formulation", "special setting"):
        if old[label] and other[label] and old[label] != other[label]:
            return False
    return True


def bucket_key(row):
    value = row.measurement
    flags = dict(row.profile)
    if value.role not in ROLE or not MASS_UNIT.match(value.unit) or not flags["route"]:
        return None
    return row.drug, flags["route"], flags["population"] == "animal", value.role, value.unit


def dose_pair(a, b):
    left, right = a.measurement, b.measurement
    if a.source.document == b.source.document and a.page == b.page and a.offset == b.offset and left == right:
        return None
    if not same_provided_conditions(a, b):
        return None
    difference = dose_band_distance(left, right)
    scales = (printed_scales(left.original), printed_scales(right.original))
    different_scale = bool(scales[0] and scales[1] and scales[0] != scales[1])
    key = comparison_key(a)
    full = key is not None and key == comparison_key(b)
    ten_power = next((factor for factor in (1_000_000, 1000, 100, 10)
                      if isclose(difference, factor, rel_tol=.045)), None)
    if different_scale and difference >= (5 if full else 20):
        kind = "printed mass scale and normalized dose disagree"
    elif difference >= (30 if full else 100):
        kind = "large normalized dose separation"
    else:
        return None
    return {
        "kind": kind,
        "confidence": "matched encoded regimen" if full else "same route, some conditions unstated",
        "separation": difference,
        "near_power_of_ten": ten_power,
        "printed_mass_scales": [sorted(part) for part in scales],
    }


def evidence(row):
    data = asdict(row)
    data["dose_offset"] = dose_offset(row)
    return data


def outlier_candidates(rows):
    buckets = defaultdict(list)
    for row in rows:
        key = bucket_key(row)
        if key is not None:
            buckets[key].append(row)
    results = []
    for bucket in buckets.values():
        for a, b in combinations(bucket, 2):
            if pair := dose_pair(a, b):
                pair["drug"] = a.drug
                pair["route"] = dict(a.profile)["route"]
                pair["comparisons"] = [evidence(a), evidence(b)]
                results.append(pair)
    results.sort(key=lambda row: (
        row["confidence"] != "matched encoded regimen",
        row["near_power_of_ten"] is None,
        not row["kind"].startswith("printed mass"),
        -row["separation"],
    ))
    return results, len(buckets)


def direct_table_candidates(source, page, text, aliases, names):
    """Keep a printed drug + mass + route + schedule row visible in tabular prose."""
    for line in re.finditer(r"[^\r\n]+", text):
        raw = line[0].strip()
        if not GATE.search(raw):
            continue
        if not names.search(SPACE.sub(" ", raw)):
            continue
        raw_start = line.start() + len(line[0]) - len(line[0].lstrip())
        for row in scan_medications(source, page, raw, aliases, names):
            amount = row.measurement
            if amount.role not in {"ambiguous", "dose"} or not MASS_UNIT.match(amount.unit):
                continue
            text_for_match = SPACE.sub(" ", row.quote)
            name = next((d for d in hits(text_for_match, aliases, names)
                         if d.canonical == row.drug and d.end <= amount.start
                         and DOSE_BOUNDARY.fullmatch(text_for_match[d.end:amount.start])), None)
            route = EXPLICIT_ROUTE.match(text_for_match[amount.end:])
            if name is None or route is None:
                continue
            after_route = text_for_match[amount.end + route.end():]
            if not EXPLICIT_SCHEDULE.match(after_route):
                continue
            yield replace(
                row, measurement=replace(amount, role="dose"),
                offset=row.offset + raw_start, line=text.count("\n", 0, raw_start + row.offset) + 1,
                label_offset=None, label_quote="",
                attribution="explicit medication, mass, route and schedule line",
            )


def conversion_leads(source, page, text, names):
    for match in MASS_EQUALITY.finditer(text):
        local = text[max(0, match.start() - 95):match.end() + 75]
        if not (names.search(local) or DOSING_CONTEXT.search(local)):
            continue
        converted = [parse_doses(match[side]) for side in ("left", "right")]
        if any(len(group) != 1 or group[0].unit != "mg" for group in converted):
            continue
        first, second = (group[0] for group in converted)
        if (printed_scales(first.original) == printed_scales(second.original)
                or isclose(first.low, second.low, rel_tol=.02)):
            continue
        yield {
            "document": source.document,
            "page": page if source.document.casefold().endswith(".pdf") else None,
            "line": text.count("\n", 0, match.start()) + 1,
            "offset": match.start(), "quote": match[0],
            "kind": "stated mass equivalence does not normalize",
            "normalized_mg": [first.low, second.low],
        }


def audit_misprints(kit):
    from misprint_math import arithmetic_leads
    from misprint_weight import weight_unit_leads

    sources, inventory, aliases, names, _ = dose_corpus(kit)
    readings, math_rows, weight_rows, conversions = [], [], [], []
    direct_total = 0
    for source, pages in sources:
        for page, text in enumerate(pages, 1):
            page_rows = list(scan_medications(source, page, text, aliases, names))
            known = {(dose_offset(row), row.measurement.unit, row.drug)
                     for row in page_rows if row.measurement.role in ROLE}
            for row in direct_table_candidates(source, page, text, aliases, names):
                key = dose_offset(row), row.measurement.unit, row.drug
                if key in known:
                    continue
                assert text[row.offset:row.offset + len(row.quote)] == row.quote
                page_rows.append(row)
                known.add(key)
                direct_total += 1
            readings.extend(page_rows)
            math_rows.extend(arithmetic_leads(source, page, text))
            weight_rows.extend(weight_unit_leads(source, page, text, aliases, names))
            conversions.extend(conversion_leads(source, page, text, names))
    pairs, groups = outlier_candidates(readings)
    return {
        "inventory": inventory,
        "medication_readings": len(readings),
        "medication_names": len({row.drug for row in readings}),
        "comparison_groups": groups,
        "explicit_table_doses": direct_total,
        "arithmetic_candidates": math_rows,
        "weight_unit_candidates": weight_rows,
        "mass_equivalence_candidates": conversions,
        "mass_comparison_candidates": pairs,
        "roles": dict(Counter(row.measurement.role for row in readings)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kit", type=Path)
    args = parser.parse_args()
    json.dump(audit_misprints(args.kit), sys.stdout, ensure_ascii=True, indent=2)
    print()


if __name__ == "__main__":
    main()
