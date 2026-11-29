"""Parse medication quantities without assigning them to a drug or patient."""

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Dose:
    unit: str
    low: float
    high: float
    role: str
    original: str
    start: int
    end: int


FRACTIONS = {"¼": .25, "½": .5, "¾": .75, "⅓": 1/3, "⅔": 2/3, "⅛": .125}
WORDS = {"one and a half": 1.5, "one half": .5, "one quarter": .25, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "half": .5}
VULGAR = f"[{''.join(FRACTIONS)}]"
NUMBER = (
    rf"(?:\d+\s+\d+/\d+|\d*\s*{VULGAR}|\d+/\d+|"
    rf"\d{{1,3}}(?:,\d{{3}})+(?:\.\d+)?|\d+(?:\.\d+)?|\.\d+|one[- ]half|one[- ]quarter|{'|'.join(WORDS)})"
)
MASS = (
    r"(?:milligrams?|mgs?|micrograms?|mcgs?|[µμu]g|nanograms?|ng|"
    r"grams?|gms?\.?|g)"
)
VOLUME = (
    r"(?:millilit(?:er|re)s?|mL|cc|microlit(?:er|re)s?|mcL|[µμu]L|"
    r"lit(?:er|re)s?|L)"
)
MASS_FORM = rf"{MASS}(?:\s+(?:base|elemental))?"
ACTIVITY = r"(?:international units?|I\.?U\.?|units?|U|milliequivalents?|mEq|mmol)"
FORM = (
    r"(?:tablets?|tabs?|capsules?|caps?|suppositor(?:y|ies)|puffs?|"
    r"teaspoons?|tsp\.?|tablespoons?|tbsp\.?)"
)
DROPS = r"(?:drops?|gtts?)"
TIME = r"(?:24\s*(?:h(?:rs?)?|hours?)|days?|d|hours?|hrs?|h|minutes?|mins?|min)"
KILOGRAM = r"(?:kilograms?|kgs?)(?:\s+(?:of\s+)?(?:body\s+weight|b\.?\s*w\.?))?"
DENOMINATOR = rf"(?:{KILOGRAM}|{VOLUME}|{TIME}|doses?)"
DENOM = rf"\s*(?:/|\bper\b|[-‑]per[-‑])\s*{DENOMINATOR}\b"
WEIGHT = rf"(?:{DENOM}){{0,2}}"
PERCENT = r"(?:%|percent)(?:\s*(?:\(\s*)?[wv]\s*/\s*[wv](?:\s*\))?)?"
UNIT = rf"(?:(?:{MASS_FORM}|{VOLUME}|{ACTIVITY}){WEIGHT}|{PERCENT}|{DROPS}(?:{DENOM})?|{FORM})"
NUMBER_START = r"(?<![\w,./:])"
UNIT_END = r"(?![\w]|/(?!\s))"
NUMBER_UNIT = r"(?:\s*[-‐‑]\s*|\s+|\s*(?=%|[a-zµμ]))"
SEPARATOR = r"\b(?:to|through|and)\b|[-‐‑–—−]"
SIMPLE = re.compile(
    rf"{NUMBER_START}(?P<number>{NUMBER}){NUMBER_UNIT}(?P<unit>{UNIT}){UNIT_END}",
    re.I,
)
RANGE = re.compile(
    rf"{NUMBER_START}(?:(?P<between>between)\s+)?(?P<low>{NUMBER})"
    rf"(?:{NUMBER_UNIT}(?P<low_unit>{UNIT}){UNIT_END})?"
    rf"\s*(?P<separator>{SEPARATOR})\s*(?P<high>{NUMBER})"
    rf"{NUMBER_UNIT}(?P<high_unit>{UNIT}){UNIT_END}",
    re.I,
)
RATIO = re.compile(
    r"(?<![\w,.:])(?P<first>[1-9]\d{0,2})\s*[:∶]\s*"
    r"(?P<second>[1-9]\d{0,2}(?:,\d{3})+|[1-9]\d{1,6})(?![\w,.:])",
)
UNIT_PARTS = re.compile(rf"(?P<base>{MASS}|{VOLUME}|{ACTIVITY})(?:\s+(?P<substance>base|elemental))?(?P<denom>{WEIGHT})$", re.I)
DENOM_PART = re.compile(rf"(?:/|\bper\b|[-‑]per[-‑])\s*(?P<unit>{DENOMINATOR})\b", re.I)
MAXIMUM = re.compile(
    r"\b(?:max(?:imum)?(?:\s+(?:daily|initial|single|recommended|total|adult|pediatric|IV|IM|oral|rectal|dose|of|is)){0,6}|"
    r"up to|do not exceed|not to exceed|never exceed|not (?:more|greater) than|at most|ceiling(?:\s+of)?|(?:daily|single)\s+limit(?:\s+of)?)"
    r"\s*[:=]?\s*$",
    re.I,
)
MAXIMUM_AFTER = re.compile(
    r"^\s*(?:is (?:the )?|daily |total |\(\s*)?(?:max(?:imum)?|daily limit)\b",
    re.I,
)
MINIMUM = re.compile(r"\b(?:at least|not less than|min(?:imum)?(?: dose)?(?: of| is)?)\s*[:=]?\s*$", re.I)
FORMULATION = r"(?:solution|suspension|emulsion|ointment|cream|concentration|strength|dilution|formulation|ampou?les?|vials?)"
FORMULATION_LEFT = re.compile(
    rf"\b{FORMULATION}(?:\s+(?:at|of|is|in|with|ratio|as)){{0,3}}\s*[:=]?\s*$",
    re.I,
)
FORMULATION_RIGHT = re.compile(rf"^(?:\s+[\w-]+){{0,2}}\s+{FORMULATION}\b", re.I)
FORM_RIGHT = re.compile(rf"^\s*(?:per\s+|/\s*)?(?:{FORM}|ampou?les?|vials?)\b", re.I)
STRENGTH_LEFT = re.compile(rf"\b(?:strength|available as|supplied as|contains?)\s*(?:of|:|=)?\s*$", re.I)
RATIO_EQUIVALENT_RIGHT = re.compile(rf"^\s*[\[(]?\s*{NUMBER}{NUMBER_UNIT}{MASS}\s*/\s*{VOLUME}\b", re.I)
RATIO_DOSE_LEFT = re.compile(
    rf"{NUMBER}{NUMBER_UNIT}{MASS}(?:\s*(?:\[[^\]]{{0,65}}\]|\([^)]{{0,65}}\)))?"
    r"\s+(?:of|from|using)\s+(?:the\s+)?$",
    re.I,
)
RATIO_PRODUCT_RIGHT = re.compile(
    r"^\s+[a-z][\w.-]*(?:\s+[a-z][\w.-]*){0,2}\s*[\[(][^)\]]{0,40}\b(?:dose|dosage)\b",
    re.I,
)
RATIO_WV_RIGHT = re.compile(r"^\s*[\[(]?\s*w\s*/\s*v\b", re.I)
CLINICAL_LEVEL_LEFT = re.compile(
    r"\b(?:serum|plasma|blood|urine|trough|peak)\b.{0,35}"
    r"\b(?:concentration|level|of|is|was|measure\w*|assay)",
    re.I,
)
RATIO_NOISE = re.compile(
    r"\b(?:odds|hazard|risk|prevalence|incidence|dilution of (?:blood|serum)|"
    r"CPR|compressions?|rescue breaths?|hazard)\b",
    re.I,
)
PERCENT_NOISE = re.compile(
    r"\b(?:risk|mortality|efficacy|saturation|confidence interval|probability|of (?:subjects|patients|cases))\b",
    re.I,
)
FORMULA_PREFIX = re.compile(r"\b(?:atomic mass|molecular weight|body mass|lean body mass)\s*[:=]?\s*$", re.I)


def _number(value):
    value = value.casefold().strip().replace("-", " ")
    if value in WORDS:
        return float(WORDS[value])
    if value[-1] in FRACTIONS:
        return float(value[:-1].strip() or 0) + FRACTIONS[value[-1]]
    if "/" in value:
        whole, _, fraction = value.rpartition(" ")
        numerator, denominator = map(int, fraction.split("/"))
        if denominator == 0:
            return None
        return float(whole or 0) + numerator / denominator
    try:
        return float(value.replace(",", ""))
    except ValueError:
        return None


def _volume(value):
    if value in {"mcl", "µl", "μl", "ul"} or value.startswith("microlit"):
        return .001
    if value == "l" or value.startswith("lit"):
        return 1000.0
    return 1.0


def _denominator(token):
    token = token.casefold().strip()
    if token.startswith(("kg", "kilogram")):
        return "kg", 1.0
    if re.fullmatch(VOLUME, token, re.I):
        return "mL", _volume(token)
    if token.startswith("24") or token.startswith("day") or token == "d":
        return "day", 1.0
    if token.startswith("h"):
        return "h", 1.0
    if token.startswith("min"):
        return "min", 1.0
    return "dose", 1.0


def _unit(text):
    clean = text.casefold().strip()
    if re.fullmatch(PERCENT, clean, re.I):
        if re.search(r"w\s*/\s*v", clean):
            return "mg/mL", 10.0
        return "%", 1.0
    if re.fullmatch(rf"{DROPS}(?:{DENOM})?", clean, re.I):
        denom = DENOM_PART.search(clean)
        if denom:
            dimension, divisor = _denominator(denom["unit"])
            return f"drop/{dimension}", 1.0 / divisor
        return "drop", 1.0
    parts = UNIT_PARTS.fullmatch(text)
    if parts:
        base = parts["base"].casefold().replace(".", "")
        if re.fullmatch(MASS, parts["base"], re.I):
            unit = "mg"
            if base.startswith(("micro", "mcg", "ug", "µg", "μg")):
                factor = .001
            elif base.startswith(("nano", "ng")):
                factor = 1e-6
            elif base.startswith(("milli", "mg")):
                factor = 1.0
            else:
                factor = 1000.0
        elif re.fullmatch(VOLUME, base, re.I):
            unit, factor = "mL", _volume(base)
        else:
            unit, factor = "units", 1.0
            if base in {"meq", "milliequivalent", "milliequivalents"}:
                unit = "mEq"
            elif base == "mmol":
                unit = "mmol"
        if parts["substance"] and unit == "mg":
            unit += " " + parts["substance"].casefold()
        for match in DENOM_PART.finditer(parts["denom"]):
            denom, denominator_factor = _denominator(match["unit"])
            unit += f"/{denom}"
            factor /= denominator_factor
        return unit, factor
    form = clean.rstrip(".")
    if form.startswith(("tablet", "tab")):
        return "tablet", 1.0
    if form.startswith(("capsule", "cap")):
        return "capsule", 1.0
    if form.startswith("suppositor"):
        return "suppository", 1.0
    if form.startswith("teaspoon") or form == "tsp":
        return "tsp", 1.0
    if form.startswith("tablespoon") or form == "tbsp":
        return "tbsp", 1.0
    return form.rstrip("s"), 1.0


def _context(sentence, start, end):
    before = sentence[max(0, start - 76):start].rsplit(";", 1)[-1]
    after = sentence[end:end + 64].split(";", 1)[0]
    return before, after


def _role(unit, before, after):
    if unit == "drop/mL":
        return "strength"
    if unit.endswith("/mL"):
        return "ambiguous" if CLINICAL_LEVEL_LEFT.search(before) else "concentration"
    if unit == "%":
        if PERCENT_NOISE.search(before[-22:] + " " + after[:18]):
            return "ambiguous"
        return "strength"
    if MAXIMUM.search(before) or MAXIMUM_AFTER.search(after):
        return "maximum"
    if MINIMUM.search(before):
        return "minimum"
    if unit in {"mg", "units", "mEq", "mmol"} and (FORM_RIGHT.search(after) or STRENGTH_LEFT.search(before)):
        return "strength"
    return "dose"


def parse_doses(sentence: str) -> tuple[Dose, ...]:
    """Find normalized quantities while preserving their exact input spans."""
    doses = []
    claimed = []

    def append(start, end, low, high, unit, role):
        doses.append(Dose(unit, low, high, role, sentence[start:end], start, end))
        claimed.append((start, end))

    for found in RANGE.finditer(sentence):
        if found["separator"].casefold() == "and" and not found["between"]:
            continue
        unit, high_factor = _unit(found["high_unit"])
        low_unit, low_factor = _unit(found["low_unit"] or found["high_unit"])
        if low_unit != unit:
            continue
        low, high = _number(found["low"]), _number(found["high"])
        if low is None or high is None or low * low_factor > high * high_factor:
            continue
        start, end = found.span()
        before, after = _context(sentence, start, end)
        if found["between"]:
            before += " "
        append(start, end, low * low_factor, high * high_factor, unit, _role(unit, before, after))

    for found in SIMPLE.finditer(sentence):
        start, end = found.span()
        if any(start < old_end and end > old_start for old_start, old_end in claimed):
            continue
        before, after = _context(sentence, start, end)
        if FORMULA_PREFIX.search(before):
            continue
        amount = _number(found["number"])
        if amount is None:
            continue
        unit, factor = _unit(found["unit"])
        append(start, end, amount * factor, amount * factor, unit, _role(unit, before, after))

    for found in RATIO.finditer(sentence):
        start, end = found.span()
        before, after = _context(sentence, start, end)
        if RATIO_NOISE.search(before[-35:] + " " + after[:24]):
            continue
        wv = bool(RATIO_WV_RIGHT.search(after))
        formulation = (
            wv or FORMULATION_LEFT.search(before) or FORMULATION_RIGHT.search(after)
            or RATIO_EQUIVALENT_RIGHT.search(after) or RATIO_DOSE_LEFT.search(before)
            or RATIO_PRODUCT_RIGHT.search(after)
        )
        if not formulation:
            continue
        fraction = int(found["first"]) / int(found["second"].replace(",", ""))
        unit, value = ("mg/mL", fraction * 1000) if wv else ("ratio", fraction)
        append(start, end, value, value, unit, "concentration")

    return tuple(sorted(doses, key=lambda dose: dose.start))
