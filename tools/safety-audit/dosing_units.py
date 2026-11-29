"""Conservative unit-notation review leads; this module never computes a dose."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import re
from typing import TYPE_CHECKING

from dose_readings import Dose, parse_doses

if TYPE_CHECKING:
    from dosing import Reading


MICROGRAM_NOTATION = "explicit microgram notation"
MIXED_MASS_NOTATION = "microgram and milligram notation in one reading"
VOLUME_CONCENTRATION_MISSING = "administered volume without a linked concentration"
RATIO_NOTATION = "ratio strength notation"
RATIO_BASIS_UNSTATED = "ratio strength without an explicit mass-volume basis"
DROP_NO_EQUIVALENCE = "drop dose without a linked mL equivalence"
DROP_EQUIVALENCE = "explicit drop-to-mL equivalence"
DROP_FACTOR_NOTATION = "explicit drop-to-mL equipment or formulation factor"

_ADMINISTERED_ROLES = {"dose", "maximum", "minimum"}
_SPACE = re.compile(r"\s+")
_MASS_NOTATION = re.compile(
    r"(?<![a-zµμ])(?:(?P<micro>micrograms?|mcgs?|[µμu]gs?)|"
    r"(?P<milli>milligrams?|mgs?))(?![a-zµμ])",
    re.IGNORECASE,
)
# Space-grouped denominators occur in source text as well as comma-grouped ones.
_RATIO = re.compile(
    r"(?<![\w.,:/])(?:[1-9]\d{0,2})\s*[:∶]\s*"
    r"(?:[1-9]\d{0,2}(?:[ ,]\d{3})+|[1-9]\d{1,6})(?![\w:/]|[.,]\d)"
)
_WV_AFTER = re.compile(r"^\s*[\[(]?\s*w\s*/\s*v\b", re.IGNORECASE)
_STRENGTH_WORD = re.compile(
    r"\b(?:concentration|strength|dilution|solution|suspension|formulation)\b",
    re.IGNORECASE,
)
# Any foreign name, alternative or number blocks the link. Do not infer preferred
# strengths from the nearest number in an otherwise multi-drug excerpt.
_BRIDGE_WORD = re.compile(
    r"\b(?:a|an|the|of|from|in|at|as|with|using|to|is|contains|"
    r"solution|suspension|concentration|strength|dilution|formulation|"
    r"diluted|labeled|labelled|supplied|vial|ampoule|ampule|"
    r"give|administer|inject|infuse|apply|dose|"
    r"oral|orally|iv|im|io|sc|subcutaneous|intravenous|intramuscular|"
    r"equivalent|equals|corresponds|w\s*/\s*v)\b",
    re.IGNORECASE,
)
_BRIDGE_PUNCTUATION = re.compile(r"[\s()[\],:=\-–—]*")
_EQUIVALENCE = re.compile(
    r"(?:=|[\[(]|\b(?:equals|equivalent\s+to|corresponds\s+to)\b)",
    re.IGNORECASE,
)
_LINK_LIMIT = 96
_NAME_LIMIT = 64


@dataclass(frozen=True)
class RatioNotation:
    original: str
    basis: str  # We report the text's statement; we do not convert the ratio.


def mass_notation(original: str) -> frozenset[str]:
    """Return the scale words printed in a measurement, rather than its normalized unit."""
    scales = {"micro": "mcg", "milli": "mg"}
    return frozenset(scales[match.lastgroup] for match in _MASS_NOTATION.finditer(original))


@lru_cache(maxsize=256)
def _parsed(text: str) -> tuple[Dose, ...]:
    return parse_doses(text)


def _amount_span(text: str, amount: Dose) -> tuple[int, int] | None:
    original = _SPACE.sub(" ", amount.original)
    if not original:
        return None
    if text[amount.start:amount.end] == original:
        return amount.start, amount.end
    matches = list(re.finditer(re.escape(original), text))
    return matches[0].span() if len(matches) == 1 else None


def _name(reading: Reading) -> re.Pattern[str]:
    spelling = _SPACE.sub(" ", reading.drug_spelling.strip() or reading.drug.strip())
    return re.compile(rf"(?<!\w){re.escape(spelling)}(?!\w)", re.IGNORECASE)


def _bridge(text: str, name: re.Pattern[str]) -> bool:
    if len(text) > _LINK_LIMIT:
        return False
    rest = _BRIDGE_WORD.sub("", name.sub("", text))
    return bool(_BRIDGE_PUNCTUATION.fullmatch(rest))


def _between(text: str, first: tuple[int, int], second: tuple[int, int]) -> str | None:
    left, right = sorted((first, second))
    return text[left[1]:right[0]] if left[1] <= right[0] else None


def _group_tail_is_scoped(
    text: str, gap: str, right_end: int, name: re.Pattern[str]
) -> bool:
    """A parenthetical association must close without naming another product."""
    opened = max(gap.rfind("("), gap.rfind("["))
    closed = max(gap.rfind(")"), gap.rfind("]"))
    if opened <= closed:
        return True
    closing = ")" if gap[opened] == "(" else "]"
    tail = text[right_end:right_end + _NAME_LIMIT]
    close_index = tail.find(closing)
    return close_index >= 0 and _bridge(tail[:close_index], name)


def _same_product(
    text: str,
    first: tuple[int, int],
    second: tuple[int, int],
    name: re.Pattern[str],
    *,
    has_adjacent_heading: bool = False,
) -> bool:
    gap = _between(text, first, second)
    if gap is None or not _bridge(gap, name):
        return False
    start = min(first[0], second[0])
    end = max(first[1], second[1])
    if not _group_tail_is_scoped(text, gap, end, name):
        return False
    if name.search(gap):
        return True
    before = text[max(0, start - _NAME_LIMIT):start]
    after = text[end:end + _NAME_LIMIT]
    return (
        any(_bridge(before[match.end():], name) for match in name.finditer(before))
        or any(_bridge(after[:match.start()], name) for match in name.finditer(after))
        or has_adjacent_heading
    )


def _volume_dose(amount: Dose) -> bool:
    return amount.role in _ADMINISTERED_ROLES and amount.unit.split("/", 1)[0] == "mL"


def _drop_dose(amount: Dose) -> bool:
    return (
        amount.role in _ADMINISTERED_ROLES
        and amount.unit.split("/", 1)[0] == "drop"
        and amount.unit != "drop/mL"
    )


def _concentration(amount: Dose) -> bool:
    return amount.role == "concentration" and amount.unit in {
        "mg/mL", "units/mL", "mEq/mL", "mmol/mL",
    }


def _distinct_strength(strengths: list[Dose]) -> Dose | None:
    different = {(value.unit, value.low, value.high) for value in strengths}
    return strengths[0] if len(different) == 1 else None


def _heading_strength(reading: Reading, name: re.Pattern[str]) -> Dose | None:
    if reading.attribution != "adjacent heading" or not reading.label_quote:
        return None
    heading = _SPACE.sub(" ", reading.label_quote).strip()
    if not name.search(heading):
        return None
    return _distinct_strength([
        amount for amount in _parsed(heading)
        if _concentration(amount)
        and _bridge(heading[:amount.start], name)
        and _bridge(heading[amount.end:], name)
    ])


def linked_concentration(reading: Reading) -> Dose | None:
    """Return a unique, explicitly linked concentration rather than borrow another drug's."""
    text = _SPACE.sub(" ", reading.quote).strip()
    span = _amount_span(text, reading.measurement)
    if span is None:
        return None
    name = _name(reading)
    local = [
        amount for amount in _parsed(text)
        if _concentration(amount)
        and _same_product(
            text, span, (amount.start, amount.end), name,
            has_adjacent_heading=reading.attribution == "adjacent heading",
        )
    ]
    return _distinct_strength(local) if local else _heading_strength(reading, name)


def _explicit_ratio_basis(text: str, match: re.Match[str], name: re.Pattern[str]) -> str:
    if _WV_AFTER.search(text[match.end():]):
        return "w/v stated"
    for candidate in _parsed(text):
        if candidate.unit != "mg/mL" or not _concentration(candidate):
            continue
        span = candidate.start, candidate.end
        gap = _between(text, match.span(), span)
        if (
            gap is not None and _EQUIVALENCE.search(gap) and _bridge(gap, name)
            and _group_tail_is_scoped(text, gap, max(match.end(), span[1]), name)
        ):
            return "paired concentration stated"
    return "unstated"


def ratio_notations(reading: Reading) -> tuple[RatioNotation, ...]:
    """Identify ratio strength text linked to the reading and report only the stated basis."""
    text = _SPACE.sub(" ", reading.quote).strip()
    span = _amount_span(text, reading.measurement)
    if span is None:
        return ()
    name = _name(reading)
    ratios = []
    for match in _RATIO.finditer(text):
        basis = _explicit_ratio_basis(text, match, name)
        parsed_ratio = (
            reading.measurement.role == "concentration"
            and span[0] == match.start()
            and span[1] <= match.end()
            and bool(_RATIO.fullmatch(reading.measurement.original))
        )
        gap = _between(text, span, match.span())
        nearby = text[max(0, match.start() - 30):match.end() + 24]
        linked_strength = (
            gap is not None
            and (basis != "unstated" or _STRENGTH_WORD.search(nearby))
            and _same_product(
                text, span, match.span(), name,
                has_adjacent_heading=reading.attribution == "adjacent heading",
            )
        )
        if parsed_ratio or linked_strength:
            ratios.append(RatioNotation(match.group(), basis))
    return tuple(dict.fromkeys(ratios))


def _stated_drop_equivalence(reading: Reading) -> bool:
    amount = reading.measurement
    text = _SPACE.sub(" ", reading.quote).strip()
    span = _amount_span(text, amount)
    if span is None:
        return False
    name = _name(reading)
    for candidate in _parsed(text):
        other = candidate.start, candidate.end
        gap = _between(text, span, other)
        paired = _volume_dose(candidate) if _drop_dose(amount) else _drop_dose(candidate)
        matching_denominators = amount.unit.partition("/")[2] == candidate.unit.partition("/")[2]
        if (
            paired
            and matching_denominators
            and gap is not None
            and _EQUIVALENCE.search(gap)
            and _same_product(
                text, span, other, name,
                has_adjacent_heading=reading.attribution == "adjacent heading",
            )
        ):
            return True
    return False


def unit_leads(reading: Reading) -> tuple[str, ...]:
    """Return stable review labels, not findings about prescribing correctness."""
    amount = reading.measurement
    scales = mass_notation(amount.original)
    ratios = ratio_notations(reading)
    leads = []
    if "mcg" in scales:
        leads.append(MICROGRAM_NOTATION)
    if scales == {"mg", "mcg"}:
        leads.append(MIXED_MASS_NOTATION)
    if _volume_dose(amount) and linked_concentration(reading) is None and not any(
        ratio.basis != "unstated" for ratio in ratios
    ):
        leads.append(VOLUME_CONCENTRATION_MISSING)
    if ratios:
        leads.append(RATIO_NOTATION)
        if any(ratio.basis == "unstated" for ratio in ratios):
            leads.append(RATIO_BASIS_UNSTATED)
    if amount.unit == "drop/mL":
        leads.append(DROP_FACTOR_NOTATION)
    elif _volume_dose(amount) or _drop_dose(amount):
        if _stated_drop_equivalence(reading):
            leads.append(DROP_EQUIVALENCE)
        elif _drop_dose(amount):
            leads.append(DROP_NO_EQUIVALENCE)
    return tuple(leads)
