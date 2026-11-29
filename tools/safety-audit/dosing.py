"""Read-only audit of medication doses, product strengths and unit review leads."""

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from itertools import combinations
import json
from pathlib import Path
import re
import sys

from audit_core import snippets
from corpus import Source, load_corpus
from dose_readings import Dose, parse_doses
from drug_lexicon import build_lexicon


SPACE = re.compile(r"\s+")
DOSE_SIGNAL = re.compile(
    r"(?i)(?:\d|[¼½¾⅓⅔])\s*(?:[-–—]\s*)?(?:"
    r"[µμu]g|mcg|mg|g(?:m|ram)?s?|kg|m[lL]|cc|"
    r"units?|I\.?U\.?|mmol|mEq|drops?|gtts?|tablets?|puffs?|capsules?|%"
    r")(?!\w)|\b\d+\s*:\s*\d{2,}\b"
)
ADMIN = re.compile(
    r"(?i)\b(?:administer\w*|dos(?:e[sd]?|ag\w*|ing)|give[ns]?|inject(?:ed|ing)?|"
    r"infus(?:e[sd]?|ion)|take[ns]?|treat(?:ed|ment)?|repeat\w*|"
    r"oral(?:ly)?|per day|intravenous\w*|intramuscular\w*|"
    r"intranasal|bolus|reconstitut\w*|titrate\w*)\b"
)
HEADING = re.compile(
    r"(?i)^\s*(?:[\d.]+\s+)?(?:drug\s*:\s*|medication\s*:\s*)?"
    r"(?P<name>[^:;.!?]+?)(?:\s*[:.;])?\s*$"
)
NON_CLINICAL = re.compile(
    r"(?i)\b(?:serum (?:level|concentration)|plasma (?:level|concentration)|"
    r"occupational exposure|LD50|LC50|lethal dose|minimum inhibitory concentration|"
    r"drinking[- ]water treatment|loss of water|combustion product|parts per million)\b"
)
BRACKETS = re.compile(r"\([^\[\]()]*\)|\[[^\[\]()]*\]")
ANIMAL_CARE = re.compile(r"(?i)\b(?:military working dogs?|canine casualties|veterinary care)\b")
WEIGHT_BASIS = re.compile(
    r"(?i)(?:/\s*kg\b|\bper\s+(?:kilogram|kg)\b|\bweight[- ]based\b|"
    r"\b(?:weigh(?:s|ing)?|body weight|(?:less|more) than|over|under|between|weight\s*[:=])"
    r"[^.;,\n]{0,38}\b(?:kg|kilograms?|lb|lbs|pounds?)\b|"
    r"\b\d+(?:\.\d+)?\s*(?:–|-|to)\s*\d+(?:\.\d+)?\s*(?:kg|lb|lbs|pounds?)\b)"
)
PEDIATRIC = re.compile(
    r"(?i)\b(?:p(?:a)?ediatric|children|child(?:ren)?|infants?|neonat\w*|"
    r"newborns?|adolescents?|under \d+ years|aged? \d+\s*(?:months?|years?))\b"
)
SINGLE_USE = re.compile(
    r"(?i)\b(?:initial (?:adult |pediatric )?dose|loading dose|first[- ]line treatment|"
    r"one[- ]time|one dose|single dose|give once|as a bolus|immediately\s+(?:stop|give|treat))\b"
)
PATIENT_TYPES = {
    "newborn": r"\b(?:neonat\w*|newborns?)\b",
    "infant": r"\binfants?\b",
    "child": r"\b(?:p(?:a)?ediatric patients?|p(?:a)?ediatric|children|child)\b",
    "adult": r"\b(?:adults?|adult patients?)\b",
    "adolescent": r"\badolescents?\b",
}
ROUTES = {
    "IM": r"\b(?:intramuscular\w*|I\.?M\.?)\b",
    "IV": r"\b(?:intravenous\w*|I\.?V\.?)\b",
    "IO": r"\b(?:intraosseous|I\.?O\.?)\b",
    "oral": r"\b(?:oral(?:ly)?|P\.?O\.?|by mouth)\b",
    "intranasal": r"\b(?:intranasal\w*|IN(?=\s+(?:naloxone|dose|spray))|nasal spray)\b",
    "subcutaneous": r"\b(?:subcutan\w*|sub[- ]?q|S\.?C\.?|S\.?Q\.?)\b",
    "inhaled": r"\b(?:inhaled|nebulized|nebulised|inhalation)\b",
    "rectal": r"\b(?:rectal(?:ly)?|per rectum)\b",
    "topical": r"\b(?:topical(?:ly)?|apply to the skin)\b",
}
# A condition label is an evidence gate, not a therapeutic classification.
INDICATIONS = {
    "antivenom-associated anaphylaxis": r"\bantivenom\b(?=.{0,410}\b(?:anaphylax\w*|severe reactions?)\b)|\b(?:anaphylax\w*|severe reactions?)\b(?=.{0,410}\bantivenom\b)",
    "severe asthma": r"\bsevere asthma\b",
    "anaphylaxis": r"\b(?:anaphylax\w*|anaphylactic (?:shock|reaction))\b",
    "cardiac arrest": r"\b(?:cardiac arrest|pulseless(?:ness)?)\b",
    "opioid overdose": r"\b(?:(?:opioid|opiate)(?:[- ]induced)? (?:overdose|toxicity|poisoning|respiratory depression))\b",
    "hypoglycemia": r"\bhypoglyc[ae]emi\w*\b",
    "cyanide exposure": r"\bcyanide (?:toxicity|exposure|poisoning|intoxication)\b",
    "ingested poison": r"\b(?:poison ingestion|(?:ingest\w*|swallow\w*)[^.;]{0,35}(?:poison|toxicant)|ingestion poisoning)\b",
    "postpartum hemorrhage": r"\bpost[- ]?partum h[ae]emorrhag\w*\b",
    "major trauma hemorrhage": r"\b(?:traumatic (?:h[ae]emorrhag\w*|bleeding)|h[ae]emorrhagic shock)\b",
    "seizure": r"\b(?:status epilepticus|(?:ongoing|active|recurrent) seizures?)\b",
    "malaria": r"\b(?:severe|uncomplicated) malaria\b",
    "thyroid radioiodine blockade": r"\b(?:thyroid (?:block(?:ade|ing)|exposure)|radioiodine uptake)\b",
    "acute pain": r"\b(?:acute|severe|moderate) pain\b",
}
FORMULATIONS = {
    "auto-injector": r"\bauto[- ]?injector\b",
    "concentrated injection": r"\b(?:prefilled syringe|concentrated injection)\b",
    "nebulizer solution": r"\bnebulis(?:er|ation)|\bnebuliz(?:er|ation)\b",
    "nasal spray": r"\bnasal spray\b",
    "tablet": r"\btablets?\b",
    "capsule": r"\bcapsules?\b",
}
SPECIAL_SETTINGS = {
    "renal": r"\b(?:kidney disease|renal (?:failure|impairment|dysfunction))\b",
    "pregnancy": r"\b(?:pregnan\w*|maternal|obstetric|lactat\w*)\b",
    "premedication": r"\b(?:premedicat\w*|prophylactic|before antivenom)\b",
    "dose titration": r"\b(?:titrate|increase the dose|decrease the dose)\b",
}
ROUTE_PATTERNS = {label: re.compile(expr, re.IGNORECASE if label != "intranasal" else 0)
                  for label, expr in ROUTES.items()}
# An uppercase IN abbreviation is the only case-sensitive alternative.
ROUTE_PATTERNS["intranasal"] = re.compile(
    r"(?i:\b(?:intranasal\w*|nasal spray)\b)|\bIN(?=\s+(?i:naloxone|dose|spray))"
)


@dataclass(frozen=True)
class DrugHit:
    canonical: str
    spelling: str
    start: int
    end: int


@dataclass(frozen=True)
class Reading:
    source: Source
    page: int | None
    line: int
    offset: int
    quote: str
    drug: str
    drug_spelling: str
    attribution: str
    label_quote: str
    label_offset: int | None
    measurement: Dose
    profile: tuple[tuple[str, str], ...]
    review: tuple[str, ...]


def drug_pattern(lexicon):
    choices = sorted(lexicon, key=lambda alias: (-len(alias), alias))
    return re.compile(
        r"(?<!\w)(?:" + "|".join(map(re.escape, choices)) + r")(?!\w)",
        re.IGNORECASE,
    )


def hits(text, aliases, names):
    return tuple(DrugHit(aliases[match[0].casefold()], match[0], *match.span())
                 for match in names.finditer(text))


def distance(start, end, left, right):
    return max(start - right, left - end, 0)


def nearest(hits, value, sentence):
    # A direct "amount of [formulation] drug" association beats the prior clause.
    explicit = [
        hit for hit in hits
        if value.end <= hit.start and re.fullmatch(
            r"\s*(?:\[[^\[\]]*\]|\([^()]*\))?\s*of\s+"
            r"(?:(?:a\s+)?(?:\d+\s*:\s*[\d ]+|solution(?:\s+of)?|diluted)\s+)?",
            sentence[value.end:hit.start], re.IGNORECASE,
        )
    ]
    if len({hit.canonical for hit in explicit}) == 1:
        return explicit[0]
    ranked = sorted(hits, key=lambda hit: distance(value.start, value.end, hit.start, hit.end))
    if not ranked:
        return None
    closest = ranked[0]
    best = distance(value.start, value.end, closest.start, closest.end)
    if best > 135:
        return None
    competitor = [distance(value.start, value.end, hit.start, hit.end) for hit in ranked
                  if hit.canonical != closest.canonical]
    if competitor and min(competitor) - best < 16:
        return None
    return closest


def windows(sentence, value):
    """Keep distinct age-band parentheticals from bleeding into the main dosage."""
    bracketed = tuple(BRACKETS.finditer(sentence))
    group = next((match[0] for match in bracketed
                  if match.start() <= value.start < match.end() and PEDIATRIC.search(match[0])), "")
    main = list(sentence)
    for match in bracketed:
        if PEDIATRIC.search(match[0]):
            main[match.start():match.end()] = " " * len(match[0])
    return "".join(main), group


def found_labels(text, mapping):
    return [label for label, expr in mapping.items() if re.search(expr, text, re.IGNORECASE)]


def route_label(text, sentence, value, drug):
    # Markers immediately after a value or its medication disambiguate multi-drug clauses.
    ends = (value.end, drug.end) if drug else (value.end,)
    for end in ends:
        direct = sentence[end:end + 24]
        leading = [label for label, expr in ROUTE_PATTERNS.items()
                   if (match := expr.search(direct)) and not direct[:match.start()].strip()]
        if len(leading) == 1:
            return leading[0]
    local = [label for label, expr in ROUTE_PATTERNS.items() if expr.search(text)]
    if not local:
        local = [label for label, expr in ROUTE_PATTERNS.items() if expr.search(sentence)]
    return local[0] if len(local) == 1 else ""


def population(sentence, value, main, age_group):
    if age_group:
        ages = found_labels(age_group, PATIENT_TYPES)
    else:
        lower = max(0, value.start - 55)
        upper = min(len(main), value.end + 55)
        ages = found_labels(main[lower:upper], PATIENT_TYPES)
    if len(ages) == 1:
        return ages[0]
    if not ages and not age_group and PEDIATRIC.search(sentence) and not PEDIATRIC.search(main):
        return "adult"
    return ""


def frequency(local):
    times = re.findall(
        r"(?i)\b(?:every\s+|q)\s*(\d+(?:[.–-]\d+)?)\s*(h(?:ours?)?|m(?:in(?:utes?)?)?)\b", local,
    )
    values = {f"every {value} {'h' if unit.lower().startswith('h') else 'min'}" for value, unit in times}
    for label, pattern in (
        ("every 24 h", r"\b(?:once (?:a day|daily)|q\.?d\.?)\b"),
        ("every 12 h", r"\b(?:twice (?:a day|daily)|b\.?i\.?d\.?)\b"),
        ("as needed", r"\b(?:as needed|p\.?r\.?n\.?)\b"),
    ):
        if re.search(pattern, local, re.IGNORECASE):
            values.add(label)
    if not values and SINGLE_USE.search(local):
        values.add("initial or one-time")
    return next(iter(values)) if len(values) == 1 else ""


def profile(sentence, span, drug, nearby):
    main, subgroup = windows(sentence, span)
    subject = subgroup or main
    indications = found_labels(sentence, INDICATIONS)
    if ("anaphylaxis" in indications and "antivenom-associated anaphylaxis" not in indications
            and re.search(r"\bantivenom\b", nearby, re.IGNORECASE)):
        indications.append("antivenom-associated anaphylaxis")
    if "antivenom-associated anaphylaxis" in indications:
        indications = [label for label in indications if label != "anaphylaxis"]
    if not indications:
        indications = found_labels(nearby, INDICATIONS)
    formulas = found_labels(subject, FORMULATIONS)
    details = {
        "population": population(sentence, span, main, subgroup),
        "route": route_label(subject, sentence, span, drug),
        "indication": indications[0] if len(indications) == 1 else "",
        "frequency": frequency(subject) or (frequency(main) if subgroup and SINGLE_USE.search(main) else ""),
        "formulation": formulas[0] if len(formulas) == 1 else "",
        "special setting": ", ".join(found_labels(subject, SPECIAL_SETTINGS)),
    }
    return tuple(details.items())


def local_label(fragments, index, aliases, names):
    for prior in range(index - 1, max(-1, index - 3), -1):
        offset, quote, text = fragments[prior]
        heading = HEADING.fullmatch(text)
        if not heading or len(text) > 110:
            continue
        options = hits(heading["name"], aliases, names)
        if len({hit.canonical for hit in options}) == 1:
            return options[0], quote, offset
    return None, "", None


def dose_role(source, value, sentence):
    # The WHO list is a product/formulation catalog. A bare numeric presentation is strength.
    if ("essential-medicines" in source.document.casefold() and value.role == "dose"
            and not re.search(r"(?i)\b(?:administer|give|per day|daily)\b", sentence)):
        return Dose(value.unit, value.low, value.high, "strength", value.original, value.start, value.end)
    return value


def review_leads(value, sentence, all_values, context):
    if value.role not in {"dose", "maximum", "concentration"}:
        return ()
    mentions_pediatric = context["population"] in {"newborn", "infant", "child", "adolescent"}
    main, subgroup = windows(sentence, value)
    active = subgroup or main
    leads = []
    if value.unit in {"mg/mL", "ratio"} and ":" in value.original:
        leads.append("ratio concentration notation")
    if value.role in {"dose", "maximum"}:
        if value.unit in {"mL", "mL/kg"} and not any(
            item.role == "concentration" for item in all_values
        ) and not re.search(r"(?i)\bconcentration\b", sentence):
            leads.append("volume dose without a concentration in this excerpt")
        if re.search(r"(?i)(?:[µμu]g|mcg|micrograms?)\b", value.original):
            leads.append("microgram scale")
        has_child_weight = any(
            not re.search(r"(?i)\badults?\b", active[max(0, bound.start() - 22):bound.start()])
            for bound in WEIGHT_BASIS.finditer(active)
        )
        if mentions_pediatric and "/kg" not in value.unit and not has_child_weight:
            if re.search(r"(?i)\b(?:years?|months?|neonat\w*|newborns?|adolescents?)\b", active):
                leads.append("pediatric fixed dose with an age descriptor")
            else:
                leads.append("pediatric fixed dose with no stated weight basis")
    return tuple(leads)


def scan_medications(source, page_number, raw_page, aliases, names, *, location=None):
    fragments = tuple(snippets(raw_page))
    animal_care = bool(ANIMAL_CARE.search(SPACE.sub(" ", raw_page)))
    for index, (offset, quote, sentence) in enumerate(fragments):
        if not DOSE_SIGNAL.search(sentence):
            continue
        original_values = parse_doses(sentence)
        if not original_values:
            continue
        local = hits(sentence, aliases, names)
        label, label_quote, label_offset = (None, "", None)
        if not local:
            label, label_quote, label_offset = local_label(fragments, index, aliases, names)
            if label is None:
                continue
        nearby = " ".join(item[2] for item in fragments[max(0, index - 2):index + 2])
        obvious = bool(ADMIN.search(sentence)) and not NON_CLINICAL.search(sentence)
        for original in original_values:
            value = dose_role(source, original, sentence)
            drug = nearest(local, value, sentence) if local else label
            if drug is None:
                continue
            if (value.role in {"dose", "maximum"} and not obvious and
                    not ("essential-medicines" in source.document.casefold() or label)):
                # Keep the exact text and number for review without promoting it to an administration.
                value = Dose(value.unit, value.low, value.high, "ambiguous", value.original, value.start, value.end)
            details = dict(profile(sentence, value, drug if local else None, nearby))
            if animal_care:
                details["population"] = "animal"
            leads = review_leads(value, sentence, original_values, details)
            assert raw_page[offset:offset + len(quote)] == quote
            if label_offset is not None:
                assert raw_page[label_offset:label_offset + len(label_quote)] == label_quote
            yield Reading(
                source, location if location is not None else (
                    page_number if source.document.casefold().endswith(".pdf") else None),
                raw_page.count("\n", 0, offset) + 1, offset, quote, drug.canonical,
                drug.spelling, "same excerpt" if local else "adjacent heading",
                label_quote, label_offset, value, tuple(details.items()), leads,
            )


def comparison_key(reading):
    details = dict(reading.profile)
    if (reading.measurement.role not in {"dose", "maximum"}
            or details["population"] == "animal"
            or not all(details[field] for field in ("population", "route", "indication", "frequency"))):
        return None
    return reading.drug, reading.measurement.unit, reading.measurement.role, reading.profile


def dose_disagrees(first, second):
    if first.unit != second.unit or first.role != second.role:
        return False
    slack = max(.000001, .04 * max(abs(first.high), abs(second.high)))
    return first.low > second.high + slack or second.low > first.high + slack


def magnitude_trap(first, second):
    if first.unit != second.unit or not first.unit.startswith("mg"):
        return False
    microgram = re.compile(r"(?i)(?:[µμu]g|mcg|micrograms?)\b")
    if bool(microgram.search(first.original)) == bool(microgram.search(second.original)):
        return False
    doses = sorted((first.high, second.high))
    return doses[0] > 0 and 950 <= doses[1] / doses[0] <= 1050


def groups(readings):
    buckets = defaultdict(list)
    for row in readings:
        key = comparison_key(row)
        if key is not None:
            buckets[key].append(row)
    for key, entries in sorted(buckets.items()):
        if len({entry.source.document for entry in entries}) < 2:
            continue
        matched = set()
        unit_scale = False
        for first, second in combinations(entries, 2):
            if (first.source.document != second.source.document
                    and dose_disagrees(first.measurement, second.measurement)):
                matched.update((first, second))
                unit_scale |= magnitude_trap(first.measurement, second.measurement)
        if matched:
            yield {
                "drug": key[0], "unit": key[1], "role": key[2], "profile": dict(key[3]),
                "possible_thousandfold_unit_scale": unit_scale,
                "rows": [asdict(entry) for entry in entries if entry in matched],
            }


def dose_corpus(kit, cache=None):
    sources, inventory = load_corpus(kit, cache)
    essential = [page for source, pages in sources
                 if "essential-medicines" in source.document.casefold() for page in pages]
    aliases = {SPACE.sub(" ", alias.casefold()).strip(): name
               for alias, name in build_lexicon(essential).items() if alias.strip()}
    names = drug_pattern(aliases)
    sources, _ = load_corpus(kit, cache)
    return sources, inventory, aliases, names, len(essential)


def audit_doses(kit, cache=None):
    sources, inventory, aliases, names, essentials_pages = dose_corpus(kit, cache)
    readings = [reading for source, pages in sources for number, page in enumerate(pages, 1)
                for reading in scan_medications(source, number, page, aliases, names)]
    return {
        "inventory": inventory, "aliases": len(aliases), "essentials_pages": essentials_pages,
        "rows": [asdict(reading) for reading in readings],
        "drugs": dict(sorted(Counter(row.drug for row in readings).items())),
        "roles": dict(sorted(Counter(row.measurement.role for row in readings).items())),
        "review_counts": dict(sorted(Counter(lead for row in readings for lead in row.review).items())),
        "comparison_candidates": list(groups(readings)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kit", type=Path)
    parser.add_argument("--pdfbox-cache", type=Path)
    args = parser.parse_args()
    json.dump(audit_doses(args.kit, args.pdfbox_cache), sys.stdout, ensure_ascii=True, indent=2)
    print()


if __name__ == "__main__":
    main()
