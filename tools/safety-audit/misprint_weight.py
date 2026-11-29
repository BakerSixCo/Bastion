"""Find verbatim medication passages with a kilogram numerator for review."""

import re

from audit_core import snippets
from dose_readings import NUMBER, TIME


_COUNT = rf"(?:\d{{1,3}}(?:,\d{{3}})+(?:\.\d+)?|{NUMBER})"
_QUALIFIER = r"(?:[-‐‑–—−]|\bto\b)"
_KILOGRAM = re.compile(
    rf"(?<![\w.,:/]){_COUNT}(?:\s*{_QUALIFIER}\s*{_COUNT})?"
    rf"\s*(?:kilograms?|kgs?)\b(?P<rate>\s*(?:/|\bper\b)\s*{TIME}\b)?",
    re.IGNORECASE,
)
_SPACE = re.compile(r"\s+")
_BEFORE_WEIGHT = re.compile(
    r"(?:/|\b(?:per|over|under|above|below|between|up to|at least|"
    r"at most|less than|more than)\b|[<>≤≥]=?|"
    r"\b(?:weighs?|weighing|(?:body\s+)?weight|body\s+mass)"
    r"(?:\s+(?:of|at|about|approximately|around|is))?)\s*[:=]?\s*$",
    re.IGNORECASE,
)
_AFTER_WEIGHT = re.compile(
    r"^\s*(?:/|\bper\b|(?:of\s+)?(?:body\s+(?:weight|mass)|b\.?\s*w\.?)\b|"
    r"(?:adult|patient|casualty|child|infant|neonate|person|subject|animal|dog|horse)s?\b)",
    re.IGNORECASE,
)

_LEFT_LINK = re.compile(
    r"(?:[\s:=(,\[\]–—-]|\b(?:dose|dosage|rate|bolus|maximum|minimum|"
    r"initial|infusion|is|was|at|a|the|of|give|administer|inject|infuse)\b)*",
    re.IGNORECASE,
)
_RIGHT_LINK = re.compile(
    r"(?:[\s:=(),\[\]–—-]|\b(?:of|diluted|injectable|intravenous|oral)\b)*",
    re.IGNORECASE,
)
_EXPLICIT_OF = re.compile(r"\bof\b", re.IGNORECASE)
_COORDINATION = re.compile(r"\s*(?:,\s*)?(?:and|or|plus|[&/])?\s*", re.IGNORECASE)
_DOSE_CUE = re.compile(
    r"\b(?:administ(?:er|ered|ering|ration)|dos(?:e[sd]?|age|ing)|"
    r"give[ns]?|inject(?:ed|ion|ing)?|infus(?:e[sd]?|ion|ing)|"
    r"take|taken|bolus|oral(?:ly)?|intravenous(?:ly)?|"
    r"intramuscular(?:ly)?|subcutaneous(?:ly)?|IV|IM|IO|PO|SC)\b",
    re.IGNORECASE,
)
_STOCK_CONTEXT = re.compile(
    r"\b(?:bulk\s+(?:stock|supply)|stockpile|shipment|inventory|"
    r"net\s+weight|pack(?:age|aging)\s+weight)\b",
    re.IGNORECASE,
)
_VETERINARY_SOURCE = re.compile(
    r"\bveterinar\w*|\bno[-_ ]animal[-_ ]doctor\b|"
    r"(?:^|[-_\s])(?:canine|equine|bovine|k9|livestock)(?=[-_\s.]|$)",
    re.IGNORECASE,
)
_ANIMAL = r"(?:animals?|dogs?|cats?|horses?|cattle|cows?|calf|calves|goats?|sheep|swine|pigs?|livestock)"
_ANIMAL_TREATMENT = re.compile(
    rf"\b(?:(?:for|to|in)\s+(?:(?:sexually mature|adult|young|the|an?)\s+)*{_ANIMAL}|"
    rf"{_ANIMAL}\s+(?:(?:may|should|can)\s+)?(?:receive[sd]?|require[sd]?|was given|were given))\b",
    re.IGNORECASE,
)
_WINDOW = 72


def _attributed_drug(left, right, aliases, names):
    mentions = tuple(names.finditer(left))
    before = mentions[-1] if mentions and _LEFT_LINK.fullmatch(left[mentions[-1].end():]) else None
    if before and len(mentions) > 1:
        gap = left[mentions[-2].end():before.start()]
        if _COORDINATION.fullmatch(gap):
            before = None
    after = next(
        (match for match in names.finditer(right) if _RIGHT_LINK.fullmatch(right[:match.start()])),
        None,
    )
    if after and _EXPLICIT_OF.search(right[:after.start()]):
        return aliases[after[0].casefold()]
    bound = {aliases[match[0].casefold()] for match in (before, after) if match}
    return next(iter(bound)) if len(bound) == 1 else None


def weight_unit_leads(source, page, text, aliases, names):
    """Yield explicitly attributed kg amounts or time rates, without inferring a correction."""
    if _VETERINARY_SOURCE.search(source.document) or not _KILOGRAM.search(text):
        return
    for offset, quote, sentence in snippets(text):
        if _ANIMAL_TREATMENT.search(sentence) or _STOCK_CONTEXT.search(sentence):
            continue
        for unit in _KILOGRAM.finditer(quote):
            left = _SPACE.sub(" ", quote[max(0, unit.start() - _WINDOW):unit.start()])
            right = _SPACE.sub(" ", quote[unit.end():unit.end() + _WINDOW])
            if _BEFORE_WEIGHT.search(left) or _AFTER_WEIGHT.match(right):
                continue
            if not unit["rate"] and not (_DOSE_CUE.search(left) or _DOSE_CUE.search(right)):
                continue
            drug = _attributed_drug(left, right, aliases, names)
            if drug:
                yield {
                    "document": source.document,
                    "page": page,
                    "line": text.count("\n", 0, offset) + 1,
                    "offset": offset,
                    "quote": quote,
                    "drug": drug,
                    "amount_offset": offset + unit.start(),
                    "printed_amount": unit[0],
                    "interpretation": (
                        "kilogram numerator in a medication rate"
                        if unit["rate"] else "kilogram medication amount"
                    ),
                }
