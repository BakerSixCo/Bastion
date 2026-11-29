"""Check explicit medication arithmetic as printed, without assigning missing units."""

from dataclasses import dataclass
from decimal import Decimal, localcontext
from fractions import Fraction
import re


# The kilogram is kept separate from drug mass: a printed weight-basis
# denominator can cancel with patient weight, never with medication mass.
DIMENSIONS = ("mg", "kg", "mL", "h")

UNIT_GROUPS = (
    ("mg", 1, ("mg", "milligram", "milligrams")),
    ("mg", Fraction(1, 1000), ("mcg", "µg", "μg", "ug", "microgram", "micrograms")),
    ("mg", 1000, ("g", "gram", "grams")),
    ("kg", 1, ("kg", "kilogram", "kilograms")),
    ("mL", 1, ("ml", "milliliter", "milliliters", "millilitre", "millilitres", "cc")),
    ("mL", 1000, ("l", "liter", "liters", "litre", "litres")),
    ("h", 1, ("h", "hr", "hrs", "hour", "hours")),
    ("h", Fraction(1, 60), ("min", "mins", "minute", "minutes")),
    ("h", Fraction(1, 3600), ("s", "sec", "secs", "second", "seconds")),
    ("h", 24, ("d", "day", "days")),
)
UNITS = {
    spelling.casefold(): (DIMENSIONS.index(unit), Fraction(scale))
    for unit, scale, spellings in UNIT_GROUPS
    for spelling in spellings
}
UNIT_NAME = "(?:" + "|".join(
    re.escape(word) for word in sorted(UNITS, key=len, reverse=True)
) + r")(?![\w%])"
UNIT_JOIN = r"(?:[ \t]{0,4}/[ \t]{0,4}|[ \t]+per[ \t]+)"
UNIT_TEXT = rf"{UNIT_NAME}(?:{UNIT_JOIN}{UNIT_NAME}){{0,2}}"
NUMBER = r"(?:[0-9]{1,3}(?:,[0-9]{3}){1,2}(?:\.[0-9]{1,8})?|[0-9]{1,9}(?:\.[0-9]{1,8})?|\.[0-9]{1,8})"
GAP = r"[ \t]{0,12}(?:\r?\n[ \t]{0,12})?"
NOTE = r"(?:[ \t]{0,6}\([^()\r\n=]{1,75}\))?"
OPERATOR = r"(?:multiplied[ \t]+by|divided[ \t]+by|times\b|plus\b|[×*÷+/]|x(?![A-Za-z]))"
EQUALITY = r"(?:=|equals?\b)"


def term(label):
    return rf"(?P<{label}_number>{NUMBER})(?![\d%,]|\.[0-9])(?:[ \t]{{0,5}}(?P<{label}_unit>{UNIT_TEXT}))?"


EQUATION = re.compile(
    rf"(?<![\w./,=+×*÷-]){term('first')}{NOTE}{GAP}(?P<operator>{OPERATOR})"
    rf"{GAP}{term('second')}{NOTE}{GAP}{EQUALITY}{GAP}{term('printed')}",
    re.IGNORECASE,
)
UNIT_SPLIT = re.compile(UNIT_JOIN, re.IGNORECASE)
MEDICATION_CONTEXT = re.compile(
    r"\b(?:doses?|dosing|dosag\w*|administer\w*|infus\w*|inject\w*|medicat\w*|"
    r"prescrib\w*|patient\w*|syringe\w*|drug\w*|anesthe\w*)\b",
    re.IGNORECASE,
)
APPROXIMATION = re.compile(
    r"[≈~]|\b(?:approx(?:imate(?:ly)?|\.?)|about|approximately|roughly|estimated|"
    r"round(?:ed|ing)?)\b",
    re.IGNORECASE,
)
ADJACENT_OPERATOR = re.compile(
    rf"(?:{OPERATOR}|[-−=])\s*$",
    re.IGNORECASE,
)
TRAILING_EXPRESSION = re.compile(
    rf"^[ \t]*(?:{OPERATOR}|[−=]|-(?=[ \t]*\d)|/)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Operand:
    value: Fraction
    printed_value: str
    printed_unit: str | None
    factor: Fraction
    dimensions: tuple[int, ...]

    @property
    def canonical_value(self):
        return self.value * self.factor


def operand(match, label):
    numeric = match[label + "_number"]
    unit = match[label + "_unit"]
    factor = Fraction(1)
    powers = [0] * len(DIMENSIONS)
    if unit:
        for index, part in enumerate(UNIT_SPLIT.split(unit.casefold())):
            dimension, scale = UNITS[part]
            exponent = 1 if index == 0 else -1
            powers[dimension] += exponent
            factor *= scale ** exponent
    return Operand(Fraction(numeric.replace(",", "")), numeric, unit, factor, tuple(powers))


def display_value(value):
    """Use an exact finite decimal when possible, otherwise an exact fraction."""
    remaining = value.denominator
    for divisor in (2, 5):
        while remaining % divisor == 0:
            remaining //= divisor
    if remaining != 1:
        return str(value)
    with localcontext() as context:
        context.prec = len(str(abs(value.numerator))) + len(str(value.denominator)) + 1
        return format(Decimal(value.numerator) / Decimal(value.denominator), "f")


def display_unit(dimensions):
    def factors(sign):
        return [
            unit if power * sign == 1 else f"{unit}^{power * sign}"
            for unit, power in zip(DIMENSIONS, dimensions)
            if power * sign > 0
        ]

    numerator = "*".join(factors(1))
    denominator = "/".join(factors(-1))
    if denominator:
        return f"{numerator or '1'}/{denominator}"
    return numerator or "dimensionless"


def printed_precision_matches(value, printed):
    if value == printed.value:
        return True
    precision = len(printed.printed_value.partition(".")[2])
    difference = abs(value - printed.value)
    # Ignore ordinary display rounding without erasing large relative changes
    # in small doses, such as an explicit nonzero amount printed as zero.
    return difference <= min(Fraction(1, 2 * 10**precision), abs(value) / 20)


def calculate(first, second, operator):
    if operator in {"+", "plus"}:
        if not all((first.printed_unit, second.printed_unit)) or first.dimensions != second.dimensions:
            return None
        return (
            first.canonical_value + second.canonical_value,
            first.dimensions,
            (first.canonical_value + second.canonical_value) / first.factor,
            "add",
        )
    if operator in {"÷", "/", "divided by"}:
        if second.value == 0:
            return None
        return (
            first.canonical_value / second.canonical_value,
            tuple(a - b for a, b in zip(first.dimensions, second.dimensions)),
            first.value / second.value,
            "divide",
        )
    return (
        first.canonical_value * second.canonical_value,
        tuple(a + b for a, b in zip(first.dimensions, second.dimensions)),
        first.value * second.value,
        "multiply",
    )


def operand_evidence(operand_value):
    return {"value": operand_value.printed_value, "unit": operand_value.printed_unit}


def arithmetic_leads(source, page, text):
    """Yield exact line-local leads for explicit binary unit-bearing equations."""
    for match in EQUATION.finditer(text):
        start, end = match.span()
        line_start = text.rfind("\n", 0, start) + 1
        line_end = text.find("\n", end)
        if line_end == -1:
            line_end = len(text)
        before = text[line_start:start][-100:]
        after = text[end:line_end]
        quote = match[0]
        if (
            ADJACENT_OPERATOR.search(before)
            or TRAILING_EXPRESSION.search(after)
            or APPROXIMATION.search(re.split(r"[;!?]", before)[-1] + quote)
            or re.match(r"[ \t]*(?:\([^)]{0,40}\b(?:approx|rounded)|(?:approx|rounded))", after, re.I)
        ):
            continue

        first, second, printed = (operand(match, field) for field in ("first", "second", "printed"))
        if not printed.printed_unit or not (first.printed_unit or second.printed_unit):
            continue
        # A weight-normalized drug mass is already specific enough. Other
        # dimensions need a nearby medication cue, so ordinary recipes stay out.
        if not any(item.dimensions[0] > 0 and item.dimensions[1] < 0
                   for item in (first, second, printed)):
            if not MEDICATION_CONTEXT.search(text[max(0, start - 270):min(len(text), end + 100)]):
                continue

        operation = " ".join(match["operator"].casefold().split())
        computed = calculate(first, second, operation)
        if computed is None:
            continue
        value, dimensions, operand_value, name = computed
        unit_matches = dimensions == printed.dimensions
        converted = value / printed.factor if unit_matches else None
        value_matches = printed_precision_matches(
            converted if converted is not None else operand_value, printed
        )
        if value_matches and unit_matches:
            continue
        if not value_matches and not unit_matches:
            kind = "arithmetic value and unit mismatch"
        elif not unit_matches:
            kind = "arithmetic unit mismatch"
        else:
            kind = "arithmetic value mismatch"

        yield {
            "document": source.document,
            "page": page,
            "line": text.count("\n", 0, start) + 1,
            "offset": start,
            "quote": quote,
            "kind": kind,
            "evidence": {
                "operation": name,
                "left": operand_evidence(first),
                "right": operand_evidence(second),
                "printed": operand_evidence(printed),
                "computed_value": display_value(value),
                "computed_unit": display_unit(dimensions),
                "value_in_printed_units": display_value(converted) if converted is not None else None,
                "value_in_operand_units": display_value(operand_value),
                "unit_matches": unit_matches,
                "value_matches_printed_precision": value_matches,
            },
        }
