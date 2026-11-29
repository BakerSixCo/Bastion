"""Locate age, weight and ceiling evidence for pediatric medication readings."""

from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations
import re

from dose_readings import parse_doses
from dosing import (
    BRACKETS, PEDIATRIC, ROUTE_PATTERNS, SPACE, Reading,
    dose_disagrees, hits, magnitude_trap, profile, windows,
)


CHILD_TYPES = {"newborn", "infant", "child", "adolescent"}
ADMINISTERED = {"dose", "minimum", "maximum"}
ADULT = re.compile(r"\badults?\b", re.I)
AGE_UNIT = r"days?|weeks?|wks?|months?|mos?|years?|yrs?"
AMOUNT = r"\d{1,3}(?:\.\d+)?"
BOUND = r"<=|>=|[<>≤≥]|(?:at least|over|under|at most|less than|more than|greater than|no more than|up to)"
LINK = r"(?:to|through|[-–—−])"
AGE = re.compile(
    rf"(?<![\w/.])(?P<first>{AMOUNT})(?:\s*(?P<first_unit>{AGE_UNIT})\b)?"
    rf"(?:\s*{LINK}\s*(?P<second>{AMOUNT}))?\s*(?P<unit>{AGE_UNIT})\b", re.I,
)
WEIGHT = re.compile(
    rf"(?<![\w/.])(?P<first>{AMOUNT})(?:\s*{LINK}\s*(?P<second>{AMOUNT}))?"
    r"\s*(?P<unit>kg|kilograms?|lbs?|pounds?)\b", re.I,
)
COHORT_PREFIX = re.compile(r"\b(?:age[ds]?|body\s+weight|weigh(?:s|ing)?|weight)\s*[:=]?\s*$", re.I)
BOUND_PREFIX = re.compile(rf"(?P<bound>{BOUND})\s*$", re.I)
BAND_AFTER = re.compile(r"^\s*(?:of age\b|old\b|and (?:over|under|older|younger)\b|[- ]old\b)", re.I)
TIME_CONTEXT = re.compile(r"(?:\b(?:for|after|before|every|within|in|x)\s*|/)$", re.I)
AGE_ANCHOR = re.compile(r"\b(?:aged?|(?:for|in) children|(?:newborn|infant|child|children)\s*[:(,]?)\s*$", re.I)
DURATION_TAIL = re.compile(r"^\s*(?:course|duration|of (?:therapy|treatment)|after|before|until)\b", re.I)
CLAUSE_EDGE = re.compile(r"[;\uf06c\uf09f\uf0a7\u2022\u25aa]")
WEIGHT_DENOMINATOR = re.compile(r"/(?:kg)(?:/|$)")
PATIENT_JOIN = re.compile(r"\b(?:adults?\s+and\s+children|children\s+and\s+adults?)\b", re.I)
SAFETY_NOTICE = re.compile(r"\b(?:out of (?:the )?reach|away from|shown in the table|child-resistant)\b", re.I)


@dataclass(frozen=True)
class Band:
    printed: str
    key: tuple[str, float, float]


@dataclass(frozen=True)
class Pediatric:
    row: Reading
    age: Band | None
    weight: Band | None
    basis: str
    attribution: str
    active: tuple[int, int]
    section: int | None = None

    def cohort(self):
        return self.age.key if self.age else (), self.weight.key if self.weight else ()


def _age_scale(unit):
    unit = unit.casefold()
    if unit.startswith("y"):
        return 12
    if unit.startswith("m"):
        return 1
    return 7 if unit.startswith(("w",)) else 1


def _band(match, text, age):
    before = text[max(0, match.start() - 35):match.start()]
    after = text[match.end():match.end() + 25]
    prefix = BOUND_PREFIX.search(before)
    suffix = BAND_AFTER.match(after)
    is_range = bool(match["second"])
    if not age and "/" in text[max(0, match.start() - 2):match.start()]:
        return None
    if age:
        explicit_age = bool(suffix or AGE_ANCHOR.search(before))
        if (TIME_CONTEXT.search(before) or DURATION_TAIL.search(after)) and not explicit_age:
            return None
        if not (explicit_age or prefix):
            return None
    elif not (is_range or prefix or suffix or COHORT_PREFIX.search(before)):
        return None

    unit = match["unit"].casefold()
    if age:
        dimension = "month" if unit.startswith(("m", "y")) else "day"
        first_unit = match["first_unit"] or unit
        if first_unit.casefold().startswith(("m", "y")) != (dimension == "month"):
            return None
        low = float(match["first"]) * _age_scale(first_unit)
        high = float(match["second"]) * _age_scale(unit) if is_range else low
        if low > (216 if dimension == "month" else 5480):
            return None
    else:
        dimension = "kg"
        scale = 0.45359237 if unit.startswith(("lb", "pound")) else 1
        low = float(match["first"]) * scale
        high = float(match["second"]) * scale if is_range else low
    if low > high:
        return None

    relation = "range" if is_range else "exact"
    start, end = match.span()
    if prefix:
        value = prefix["bound"].casefold()
        relation = {"<=": "le", "≤": "le", "up to": "le", "at most": "le",
                    "<": "lt", "under": "lt", "less than": "lt", ">=": "ge",
                    "≥": "ge", "at least": "ge", ">": "gt", "over": "gt",
                    "more than": "gt", "greater than": "gt", "no more than": "le"}[value]
        start -= len(before) - prefix.start()
    if suffix:
        printed = suffix[0].casefold()
        if "and" in printed:
            relation = "le" if "under" in printed or "younger" in printed else "ge"
        end += suffix.end()
    return Band(text[start:end], (f"{dimension}:{relation}", round(low, 5), round(high, 5)))


def _bands(expression, text, age):
    return tuple(band for match in expression.finditer(text) if (band := _band(match, text, age)))


def _pediatric_age(band):
    dimension, low, high = band.key
    # An open-ended age starting below adulthood is not a pediatric-only population.
    cap = 216 if dimension.startswith("month") else 5480
    upper = dimension.rsplit(":", 1)[1]
    return upper in {"range", "exact", "le", "lt"} and (high < cap or high == cap and upper == "lt")


def pediatric_reading(row, aliases=None, names=None):
    value = row.measurement
    profile = dict(row.profile)
    if profile["population"] == "animal" or value.role not in ADMINISTERED | {"ambiguous"}:
        return None
    sentence = SPACE.sub(" ", row.quote)
    if SAFETY_NOTICE.search(sentence) and value.role == "ambiguous":
        return None
    main, subgroup = windows(sentence, value)
    fragments = list(main)
    for part in BRACKETS.finditer(sentence):
        if any(_pediatric_age(band) for band in _bands(AGE, part[0], True)):
            fragments[part.start():part.end()] = " " * len(part[0])
            if part.start() <= value.start and value.end <= part.end():
                subgroup = part[0]
    main = "".join(fragments)
    left, right = max(0, value.start - 84), min(len(main), value.end + 62)
    if subgroup:
        left = sentence.rfind(subgroup, 0, value.end + len(subgroup))
        right = left + len(subgroup)
        active = subgroup
    else:
        for edge in CLAUSE_EDGE.finditer(main, left, right):
            if edge.end() <= value.start:
                left = edge.end()
            elif edge.start() >= value.end:
                right = edge.start()
                break
        active = main[left:right]
    cohort = profile["population"]
    age_bands = _bands(AGE, active, True)
    age = age_bands[0] if len(set(age_bands)) == 1 else None
    named_child = bool(PEDIATRIC.search(active))
    shared = bool(PATIENT_JOIN.search(active))
    if ADULT.search(active) and not shared and cohort not in CHILD_TYPES:
        return None
    if not (cohort in CHILD_TYPES and named_child or shared
            or age and _pediatric_age(age) and (named_child or cohort != "adult")):
        return None
    if aliases is not None and names is not None and row.attribution == "same excerpt":
        drugs = hits(sentence, aliases, names)
        local = [hit for hit in drugs if left <= hit.start < right]
        local_drugs = {hit.canonical for hit in local}
        if len({hit.canonical for hit in drugs}) > 1 and not subgroup and local_drugs != {row.drug}:
            return None
        if local and all(hit.start > value.end and re.search(
            r"\b(?:receiv(?:e|ing|ed)|taking)\s*$", sentence[value.end:hit.start], re.I,
        ) for hit in local):
            return None
    if value.unit == "mg" and re.match(r"\s*(?:low )?birth weight", active, re.I):
        return None
    # If different bands share a clause, keep it visible and withhold automatic pairings.
    attribution = "multiple bands" if len(set(age_bands)) > 1 else "explicit cohort"
    weights = _bands(WEIGHT, active, False)
    weight = weights[0] if len(set(weights)) == 1 else None
    if len(set(weights)) > 1:
        attribution = "multiple bands"
    basis = "per kilogram" if WEIGHT_DENOMINATOR.search(value.unit) else (
        "weight band" if weight else "weight basis unresolved" if weights else "no weight in scope"
    )
    return Pediatric(row, age, weight, basis, attribution, (left, right))


def ceiling_for(entry, entries):
    """Find a maximum in a linked same-excerpt trial or a unique shared bracket."""
    row = entry.row
    if row.measurement.role == "maximum":
        return row.measurement
    if row.measurement.role not in ADMINISTERED or entry.attribution == "multiple bands":
        return None
    profile = dict(row.profile)
    choices = [
        peer.row.measurement for peer in entries
        if (peer.row.measurement.role == "maximum"
            and peer.row.drug == row.drug
            and (peer.row.offset == row.offset or entry.section is not None and peer.section == entry.section)
            and peer.attribution != "multiple bands"
            and peer.cohort() == entry.cohort()
            and dict(peer.row.profile)["population"] == profile["population"]
            and dict(peer.row.profile)["route"] == profile["route"]
            and dict(peer.row.profile)["indication"] == profile["indication"])
    ]
    if choices:
        return choices[0] if len(choices) == 1 else None
    sentence = SPACE.sub(" ", row.quote)
    value = row.measurement
    following = sentence[value.end:entry.active[1]]
    # Direct, immediately following parenthetical maxima can lack a drug name.
    bound = re.match(r"^[^.;()]{0,36}\(\s*(?:max(?:imum)?|up to|not to exceed)\b[^()]+\)", following, re.I)
    if bound:
        for cap in parse_doses(sentence[:value.end + bound.end()]):
            if cap.start >= value.end and cap.role == "maximum":
                return cap
    return None


def _key(entry):
    row = entry.row
    profile = dict(row.profile)
    if (row.measurement.role not in ADMINISTERED or entry.attribution == "multiple bands"
            or not all(profile[field] for field in ("route", "indication", "frequency"))
            or not (entry.age or entry.weight or profile["population"] in CHILD_TYPES)):
        return None
    return (row.drug, row.measurement.unit, row.measurement.role, row.profile, entry.cohort())


def pediatric_pairs(entries):
    """Pair only different documents with the same encoded regimen and band."""
    groups = defaultdict(list)
    for entry in entries:
        key = _key(entry)
        if key is not None:
            groups[key].append(entry.row)
    for rows in groups.values():
        for first, second in combinations(rows, 2):
            if first.source.document != second.source.document and dose_disagrees(
                first.measurement, second.measurement,
            ):
                yield first, second, magnitude_trap(first.measurement, second.measurement)

TABLE_PRODUCT = re.compile(
    r"^(?:\s*\([^)]{1,40}\))?\s*(?:(?:oral|rectal|intravenous)\s+)?(?:solution|tablet|capsule|suspension|injection|syrup|ampoule)\b", re.I,
)
TABLE_ANY_PRODUCT = re.compile(
    r"^[A-Z][a-zA-Z'-]{1,30}(?:\s+(?:Oral|Rectal|Intravenous))?\s+"
    r"(?:Solution|Tablet|Capsule|Suspension|Injection|Syrup|Ampoule):", re.I,
)
TABLE_CHILD = re.compile(
    r"^(?:\(?[\w ]{1,35}\)\s+)?(?:(?:adults?\s+and\s+)?children|child|p(?:a)?ediatrics?|"
    r"infants?|newborns?|adolescents?)\b(?:[^:]{0,30}:)", re.I,
)
TABLE_NEXT = re.compile(r"^\s*(?:adult|contraindication|adverse effects|notes?|precautions)s?\s*:", re.I)
TABLE_NOISE = re.compile(r"\s+[\u2022\u25aa\uf0a7]\s+")
TABLE_NOTE = re.compile(r"^(?:monitor|note|do not|if |see |may cause|give for )\b", re.I)


def table_pediatric(source, page, text, aliases, names):
    """Read explicit child sections under a named product heading in text-layer tables."""
    product = None
    header = None
    expired = 0
    for raw in re.finditer(r"[^\r\n]+", text):
        line = TABLE_NOISE.split(raw[0], maxsplit=1)[0].strip()
        if not line:
            continue
        offset = raw.start() + len(raw[0]) - len(raw[0].lstrip())
        sentence = SPACE.sub(" ", line)
        lead = re.match(r"^(?:[–—-]\s*)?", sentence).end()
        named = names.match(sentence, lead)
        if named and TABLE_PRODUCT.match(sentence[named.end():]):
            product = aliases[named[0].casefold()], named[0], line, offset
            header = None
            expired = 0
            continue
        if TABLE_ANY_PRODUCT.match(sentence):
            product = header = None
            continue
        if product is None:
            continue
        if TABLE_NEXT.match(sentence):
            header = None
            continue
        if header is not None and named and aliases[named[0].casefold()] != product[0]:
            product = header = None
            continue
        child = TABLE_CHILD.match(sentence)
        if child:
            header = child[0], offset
            expired = 0
        if header is None:
            continue
        expired += 1
        if expired > 10 or TABLE_NOTE.match(sentence):
            continue
        bands = _bands(AGE, header[0], True)
        weights = _bands(WEIGHT, header[0], False)
        age = bands[0] if len(bands) == 1 else None
        weight = weights[0] if len(weights) == 1 else None
        for value in parse_doses(sentence):
            if value.role not in ADMINISTERED or (child and value.start < child.end()):
                continue
            context = dict(profile(sentence, value, None, header[0]))
            route_end = re.split(r"\b(?:or|and)\b|[.;]", sentence[value.end:], 1, flags=re.I)[0]
            route_choices = [label for label, pattern in ROUTE_PATTERNS.items() if pattern.search(route_end)]
            if len(route_choices) == 1:
                context["route"] = route_choices[0]
            context["population"] = "child"
            name, spelling, label, label_offset = product
            assert text[offset:offset + len(line)] == line
            assert text[label_offset:label_offset + len(label)] == label
            row = Reading(source, page, text.count("\n", 0, offset) + 1, offset, line,
                          name, spelling, "product table", label, label_offset, value,
                          tuple(context.items()), ())
            basis = ("per kilogram" if WEIGHT_DENOMINATOR.search(value.unit)
                     else "weight band" if weight else "no weight in scope")
            yield Pediatric(row, age, weight, basis, "product table", (0, len(sentence)),
                            header[1])
