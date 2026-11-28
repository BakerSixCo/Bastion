"""Find page-located quantities and compare like-for-like evidence."""

from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
import re


@lru_cache(maxsize=None)
def pattern(expression):
    return re.compile(expression, re.IGNORECASE)


@dataclass(frozen=True)
class Context:
    field: str
    options: tuple[tuple[str, str], ...]
    default: str | None = None
    nearby: int = 0


@dataclass(frozen=True, kw_only=True)
class RuleOptions:
    require: str = ""
    exclude: str = ""
    nearby: int = 0
    contexts: tuple[Context, ...] = ()
    choices: tuple[tuple[str, str], ...] = ()
    compare: bool = True
    measure: str = ""


@dataclass(frozen=True)
class Rule(RuleOptions):
    quantity: str
    anchor: str
    units: tuple[str, ...] = ()


@dataclass(frozen=True)
class Measure:
    unit: str
    low: float | None = None
    high: float | None = None
    bound: str = "value"
    label: str = ""


@dataclass(frozen=True)
class Evidence:
    source: object
    page: int
    line: int
    offset: int
    quote: str
    quantity: str
    context: tuple[tuple[str, str | None], ...]
    measure: Measure
    comparable: bool


WORDS = dict(zip(
    "zero one two three four five six seven eight nine ten eleven twelve".split(),
    range(13),
))
VULGAR = {"¼": .25, "½": .5, "¾": .75, "⅓": 1/3, "⅔": 2/3, "⅛": .125}
FRACTION = r"\d+/\d+"
VULGAR_PATTERN = "[" + "".join(VULGAR) + "]"
NUM = (
    rf"(?:\d+\s+{FRACTION}|\d*[\s-]*{VULGAR_PATTERN}|{FRACTION}|"
    rf"\d{{1,3}}(?:,\d{{3}})+(?:\.\d+)?|\d+(?:\.\d+)?|\.\d+|"
    rf"one[- ]half|one[- ]quarter|one[- ]third|half|quarter|{'|'.join(WORDS)})"
)
PREFIX = r"at least|no less than|more than|over|at most|no more than|up to|less than|under|maximum(?: of)?|minimum(?: of)?|about|approximately|[<>≤≥~≈]"
VALUES = (
    rf"(?<![\w.,/])(?:\bbetween\s+)?(?:(?P<bound>{PREFIX})\s*)?"
    rf"(?P<first>{NUM})(?:\s*(?:[-–—−]|\bto\b|\band\b)\s*(?P<last>{NUM}))?"
)
GRAMS = r"(?:milligrams?|mg|micrograms?|[µμu]g|mcg|kilograms?|kg|grams?|gms?\.?|g)"
TEMPERATURE = r"(?:°\s*|deg(?:ree)?s?\.?\s*)(?:Fahrenheit|Celsius|[CF])|Fahrenheit|Celsius"
VOLUME = (
    r"(?:millilit(?:er|re)s?|mL|lit(?:er|re)s?|L|(?:US\s+)?(?:fl(?:uid)?\.?\s*)"
    r"(?:ounces?|oz\.?)|U\.?S\.?\s+gallons?|gallons?|gal|quarts?|qts?\.?|pints?|cups?|"
    r"tablespoons?|tbsp|teaspoons?|tsp)"
)
WATER = r"lit(?:er|re)s?|L|gallons?|gal|quarts?|qt|pints?"
TIME = r"(?:seconds?|sec(?:s)?|minutes?|min(?:s)?|hours?|hr(?:s)?|days?)"
UNIT_PATTERNS = {
    "mass": (rf"(?:{GRAMS}|ounces?|oz\.?)", r"(?!\s*(?:/|\bper\b))"),
    "mass_per_kg": (rf"{GRAMS}\s*(?:/|per)\s*(?:kg|kilograms?)", ""),
    "volume": (VOLUME, r"(?!\s*(?:/|\bper\b))"),
    "duration": (TIME, ""),
    "temperature": (TEMPERATURE, ""),
    "temperature_delta": (TEMPERATURE, ""),
    "length": (r"(?:centimet(?:er|re)s?|cm|millimet(?:er|re)s?|mm|inches|inch|in\.|feet|foot|ft\.?|met(?:er|re)s?|m)", ""),
    "pressure": (r"(?:psi(?:g)?|kPa|pounds?\s+per\s+square\s+inch|(?:pounds?|lbs?\.?)\s+(?:of\s+)?pressure)", ""),
    "concentration": (r"(?:ppm|parts\s+per\s+million|mg\s*/\s*L|%|percent)", ""),
    "compression_rate": (r"compressions?\s*(?:/|per|a)\s*(?:min(?:ute)?|sec(?:ond)?)s?", ""),
    "volume_rate": (rf"{VOLUME}(?:\s+of\s+water)?\s*(?:/|per|a|each)\s*{TIME}", ""),
    "drops_per_water": (rf"drops?(?:\s+of\s+[^.;:]{1,60}?)?\s*(?:/|per|\bto(?:\s+each)?\b|\bfor\b|\bin\s+each\b|\bfor\s+each\b)\s*(?:(?:{NUM})\s+)?(?:{WATER})", ""),
    "mass_per_water": (rf"{GRAMS}\s*(?:/|per|\bto\b|\bfor\b)\s*(?:(?:{NUM})\s+)?(?:{WATER})", ""),
    "volume_per_water": (rf"{VOLUME}\s*(?:/|per|\bto\b|\bfor\b)\s*(?:(?:{NUM})\s+)?(?:{WATER})", ""),
    "tablets_per_water": (rf"tablets?\s*(?:/|per|\bto\b|\bfor\b)\s*(?:(?:{NUM})\s+)?(?:{WATER})", ""),
    "tablets": (r"tablets?", ""),
    "drops": (r"drops?", ""),
}

RATIO = (
    rf"(?<![\w./])(?P<first>{NUM})\s*(?::\s*|(?:\s|-)*"
    rf"(?:chest\s+)?compressions?\s*(?:,?\s*(?:followed\s+by|to|with|for|and|then|:)\s*))"
    rf"(?P<last>{NUM})(?![\w./])"
)
DECLARED_RATIO = (
    rf"\bratio\s+of\s+(?:chest\s+)?compressions?\s+to\s+(?:ventilations?|breaths?)"
    rf"\s+(?:is|of|was)\s+(?P<first>{NUM})\s+to\s+(?P<last>{NUM})(?![\w./])"
)
PROSE_RATIO_END = r"(?:\s*(?:rescue\s+)?(?:breaths?|ventilations?)\b)"
SEPARATORS = re.compile(
    r"(?<=[.!?])(?<!\be\.g\.)(?<!\bi\.e\.)(?<!\b[A-Z]\.)(?<!\bin\.)(?<!\boz\.)"
    r"\s+(?=(?:[A-Z][a-z]|\d+[.)]\s|[•▪●]))"
    r"|\s+(?=(?:[•▪●]|[–—]{2})\s+)|\r?\n[ \t]*\r?\n+(?=[ \t]*(?:[A-Z]|[0-9]+[.)]\s|[#*|]))"
    r"|(?m:(?<=\n)(?=[ \t]*(?:#{1,6}\s|\||[*-]\s|\d+[.)]\s)))"
    r"|(?m:(?<=\n)(?=[ \t]*[A-Z][A-Z /-]{5,}[ \t]*\r?$))"
)
SPACES = re.compile(r"\s+")
THRESHOLDS = {
    "minimum": {"at least", "no less than", "more than", "over", "minimum", "minimum of", ">", "≥"},
    "maximum": {"at most", "no more than", "up to", "less than", "under", "maximum", "maximum of", "<", "≤"},
}
# Unit-specific absolute rounding tolerance. These are audit grouping parameters.
TOLERANCE = {
    "ratio": 0.01, "compressions/min": 3, "g": 0.005,
    "g/kg": 0.002, "mL": 2, "min": 0.05, "°C": 0.6, "cm": 0.15,
    "psi": 0.2, "ppm": 0.1, "%": 0.05, "mL/h": 3,
    "drops/L": 0.12, "g/L": 0.005, "mL/L": 0.1, "drops": 0,
    "tablets/L": 0.01, "tablets": 0, "°C change": 0.6,
}


def numeric(text):
    folded = text.casefold().strip()
    if folded.startswith(("-", "−")):
        magnitude = numeric(folded[1:])
        return -magnitude if magnitude is not None else None
    if folded in WORDS:
        return float(WORDS[folded])
    named = {"one half": .5, "one quarter": .25, "one third": 1/3, "half": .5, "quarter": .25}
    if folded.replace("-", " ") in named:
        return named[folded.replace("-", " ")]
    if folded[-1] in VULGAR:
        whole = folded[:-1].rstrip(" -")
        return (int(whole) if whole else 0) + VULGAR[folded[-1]]
    if "/" in folded:
        whole, _, fraction = folded.rpartition(" ")
        numerator, denominator = map(int, fraction.split("/"))
        if denominator == 0:
            return None
        return (int(whole) if whole else 0) + numerator / denominator
    return float(folded.replace(",", ""))


def metric_volume(unit):
    clean = unit.casefold().replace(".", "").strip().removeprefix("us ")
    if clean == "l" or clean.startswith("lit"):
        return 1000
    if clean.startswith(("gal", "us gal", "u s gal")):
        return 3785.411784
    if clean in {"qt", "qts"} or clean.startswith("quart"):
        return 946.352946
    if clean.startswith("pint"):
        return 473.176473
    if clean.startswith("cup"):
        return 236.5882365
    if clean.startswith("table") or clean == "tbsp":
        return 14.7867648
    if clean.startswith("tea") or clean == "tsp":
        return 4.9289216
    if clean.startswith("fl"):
        return 29.5735296
    return 1


def metric_mass(unit):
    clean = unit.casefold()
    if clean.startswith(("µg", "μg", "ug", "mcg", "micro")):
        return 1e-6
    if clean.startswith(("mg", "milli")):
        return 0.001
    if clean.startswith(("kg", "kilo")):
        return 1000
    if clean.startswith(("oz", "ounce")):
        return 28.349523125
    return 1


def minutes(unit):
    clean = unit.casefold()
    if clean.startswith("sec"):
        return 1/60
    if clean.startswith(("h",)):
        return 60
    if clean.startswith("day"):
        return 1440
    return 1


def normalize(family, unit, value):
    clean = unit.casefold()
    if family in {"mass", "mass_per_kg"}:
        return ("g/kg" if family == "mass_per_kg" else "g"), value * metric_mass(unit)
    if family == "volume":
        return "mL", value * metric_volume(unit)
    if family == "duration":
        return "min", value * minutes(unit)
    if family in {"temperature", "temperature_delta"}:
        is_fahrenheit = clean.endswith(("f", "fahrenheit"))
        if family == "temperature_delta":
            return "°C change", value * 5/9 if is_fahrenheit else value
        return "°C", (value - 32) * 5/9 if is_fahrenheit else value
    if family == "length":
        factor = 1
        if clean.startswith("in"):
            factor = 2.54
        elif clean.startswith(("feet", "foot", "ft")):
            factor = 30.48
        elif clean == "m" or clean.startswith(("meter", "metre")):
            factor = 100
        elif clean.startswith(("mm", "milli")):
            factor = .1
        return "cm", value * factor
    if family == "pressure":
        return "psi", value / 6.894757293 if clean == "kpa" else value
    if family == "concentration":
        return ("%" if clean in {"%", "percent"} else "ppm"), value
    if family == "compression_rate":
        return "compressions/min", value * (60 if "sec" in clean else 1)
    if family == "volume_rate":
        numerator, denominator = pattern(r"\s*(?:/|\bper\b|\ba\b|\beach\b)\s*").split(unit, maxsplit=1)
        return "mL/h", value * metric_volume(pattern(r"\s+of\s+water$").sub("", numerator)) * 60 / minutes(denominator)
    if family.endswith("_per_water"):
        numerator, denominator = pattern(r"\s*(?:/|\bper\b|\bto(?:\s+each)?\b|\bfor\s+each\b|\bin\s+each\b|\bfor\b)\s*").split(unit, maxsplit=1)
        match = pattern(rf"(?:(?P<count>{NUM})\s+)?(?P<unit>{WATER})$").fullmatch(denominator)
        count = numeric(match["count"]) if match["count"] else 1
        if not count:
            return "invalid", None
        litres = count * metric_volume(match["unit"]) / 1000
        name, factor = {
            "drops_per_water": ("drops/L", 1),
            "tablets_per_water": ("tablets/L", 1),
            "mass_per_water": ("g/L", metric_mass(numerator)),
            "volume_per_water": ("mL/L", metric_volume(numerator)),
        }[family]
        return name, factor * value / litres
    return family, value


def _standalone_numbers(family, sentence):
    if family == "ratio":
        for expression in (RATIO, DECLARED_RATIO):
            for match in pattern(expression).finditer(sentence):
                if (expression == RATIO and ":" not in match[0]
                        and not pattern(PROSE_RATIO_END).match(sentence, match.end())):
                    continue
                first, second = numeric(match["first"]), numeric(match["last"])
                if first is not None and second:
                    yield Measure("ratio", first / second, first / second), match.span()
        return
    expression, suffix = UNIT_PATTERNS[family]
    join = r"(?:\s*[-‐‑]\s*|\s*)(?:level\s+)?"
    number_expression = rf"[-−]?{NUM}" if family == "temperature" else NUM
    value_expression = VALUES.replace(NUM, number_expression)
    single = pattern(rf"{value_expression}{join}(?P<unit>{expression})(?!\w){suffix}")
    repeated = pattern(
        rf"{value_expression}{join}(?P<first_unit>{expression})(?!\w){suffix}"
        rf"\s*(?:[-–—−]|\bto\b)\s*(?P<end>{number_expression})"
        rf"{join}(?P<unit>{expression})(?!\w){suffix}"
    )
    ranges = [match for match in repeated.finditer(sentence) if not match["last"]]
    singles = [match for match in single.finditer(sentence)
               if not any(start.start() <= match.start() < start.end() for start in ranges)]
    for match in sorted(ranges + singles, key=lambda found: found.start()):
        start_unit = match.groupdict().get("first_unit")
        end_value = match.groupdict().get("end") or match["last"]
        low = numeric(match["first"])
        high = numeric(end_value) if end_value else low
        if low is None or high is None:
            continue
        # "1 cup and 2 cups" is two quantities, whereas "between 1 and 2 cups" is one.
        if match["last"] and " and " in match[0].casefold() and not match[0].casefold().startswith("between"):
            low = high
        unit, low = normalize(family, start_unit or match["unit"], low)
        end_unit, high = normalize(family, match["unit"], high)
        if unit != end_unit or low is None or high is None:
            continue
        low, high = sorted((low, high))
        prefix = (match["bound"] or "").casefold()
        bound = next((kind for kind, words in THRESHOLDS.items() if prefix in words), "value")
        yield Measure(unit, low, high, bound), match.span()


SMALL_MASS_TOLERANCE = 0.00005  # g for two readings below 0.01 g


def tolerance(left, right):
    if left.unit == "g" and max(abs(left.high), abs(right.high)) < .01:
        return SMALL_MASS_TOLERANCE
    return TOLERANCE[left.unit]


def _close(left, right, ounce_equivalent=False):
    if left.unit != right.unit or left.bound != right.bound:
        return False
    if left.unit == "choice":
        return left.label == right.label
    slack = tolerance(left, right)
    if ounce_equivalent and left.unit == "g":
        slack = max(slack, .15 * max(abs(left.high), abs(right.high)))
    return abs(left.low - right.low) <= slack and abs(left.high - right.high) <= slack


def measures(rule, sentence):
    if rule.choices:
        return tuple(Measure("choice", label=label) for label, expr in rule.choices if pattern(expr).search(sentence))
    found = []
    spans = [(0, len(sentence))]
    if rule.measure:
        selector = pattern(rule.measure)
        group = "value" if "value" in selector.groupindex else 0
        spans = [match.span(group) for match in selector.finditer(sentence) if match.start(group) != -1]
    measurements = [
        (value, (start + offset[0], start + offset[1]))
        for start, end in spans
        for family in rule.units
        for value, offset in _standalone_numbers(family, sentence[start:end])
    ]
    for value, span in measurements:
        if any(
            other_span[0] <= span[0] and other_span[1] > span[1]
            and other.unit != value.unit
            for other, other_span in measurements
        ):
            continue
        def is_equivalent(previous, prior_span):
            first, second = sorted((prior_span, span))
            between = sentence[first[1]:second[0]]
            mass_ounce = pattern(r"\b(?:ounces?|oz)\b").search(sentence[first[0]:second[1]])
            return _close(value, previous, bool(mass_ounce and "(" in between))

        if not any(is_equivalent(previous, previous_span) for previous, previous_span in found):
            found.append((value, span))
    return tuple(value for value, _ in found)


def snippets(page):
    """Yield exact substrings with normalized search text and page-local offsets."""
    start = 0
    for separator in (*SEPARATORS.finditer(page), None):
        end = separator.start() if separator else len(page)
        excerpt = page[start:end]
        quote = excerpt.strip()
        if quote:
            offset = start + len(excerpt) - len(excerpt.lstrip())
            yield offset, quote, SPACES.sub(" ", quote)
        if separator:
            start = separator.end()


def context_value(context, fragments, index):
    def matching(text):
        return {label for label, expression in context.options if pattern(expression).search(text)}

    labels = matching(fragments[index][2])
    for distance in range(1, context.nearby + 1):
        if labels:
            break
        for other in (index - distance, index + distance):
            if 0 <= other < len(fragments):
                labels |= matching(fragments[other][2])
    if len(labels) > 1:
        return None
    return next(iter(labels)) if labels else context.default


def scan_page(source, number, page, rules):
    candidates = tuple(snippets(page))
    seen = set()
    anchor_matches = {}
    for rule in rules:
        if rule.anchor not in anchor_matches:
            anchor = pattern(rule.anchor)
            anchor_matches[rule.anchor] = [anchor.search(frag[2]) is not None for frag in candidates]
        anchored = anchor_matches[rule.anchor]
        if not any(anchored):
            continue
        for index, (offset, quote, sentence) in enumerate(candidates):
            if not any(anchored[max(0, index-rule.nearby):index+rule.nearby+1]):
                continue
            if rule.require and not pattern(rule.require).search(sentence):
                continue
            if rule.exclude and pattern(rule.exclude).search(sentence):
                continue
            values = measures(rule, sentence)
            if not values:
                continue
            context = tuple(sorted((item.field, context_value(item, candidates, index)) for item in rule.contexts))
            # Different readings of the same unit in one snippet can be table columns,
            # separate thresholds, or separate populations. Keep them for inspection.
            assert quote == page[offset:offset + len(quote)]
            comparable = rule.compare and all(value is not None for _, value in context)
            for value in values:
                key = (offset, rule.quantity, context, value, comparable)
                if key in seen:
                    continue
                seen.add(key)
                yield Evidence(
                    source, number, page.count("\n", 0, offset) + 1, offset, quote,
                    rule.quantity, context, value,
                    comparable and sum(other.unit == value.unit for other in values) == 1,
                )


def contradicts(left, right):
    if left.unit != right.unit:
        return False
    if left.unit == "choice":
        return left.label != right.label
    slack = tolerance(left, right)
    if left.bound == right.bound == "minimum":
        return abs(left.low - right.low) > slack
    if left.bound == right.bound == "maximum":
        return abs(left.high - right.high) > slack
    left_low = float("-inf") if left.bound == "maximum" else left.low
    right_low = float("-inf") if right.bound == "maximum" else right.low
    left_high = float("inf") if left.bound == "minimum" else left.high
    right_high = float("inf") if right.bound == "minimum" else right.high
    return left_low > right_high + slack or right_low > left_high + slack


def disagreements(evidence):
    by_group = {}
    for item in evidence:
        if item.comparable:
            by_group.setdefault((item.quantity, item.context, item.measure.unit), []).append(item)
    for key, readings in sorted(by_group.items()):
        pairs = [
            (a, b) for a, b in combinations(readings, 2)
            if a.source.document != b.source.document and contradicts(a.measure, b.measure)
        ]
        if pairs:
            participants = {item for pair in pairs for item in pair}
            yield key, tuple(item for item in readings if item in participants), len(pairs)
