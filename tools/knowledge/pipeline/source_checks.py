"""Deterministic checks over displayed card lines and their installed source passages."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import hashlib
import re
import subprocess
import unicodedata


WORD = re.compile(r"[^\W_]+(?:[.'’][^\W_]+)*", re.UNICODE)
SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9])|[•▪◦●]+|\r?\n\s*\r?\n")
CONDITION = re.compile(
    r"\b(no more than|at least|do not|never|only if|only when|if|only|unless|except|until|before|after|within)\b",
    re.I,
)
WARNING = re.compile(r"\b(do not|never|avoid|warning|caution|danger)\b", re.I)
AMOUNT = re.compile(
    r"(?<![\w.])(\d+(?:[.,]\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)"
    r"\s*(?:-\s*)?(years?|months?|weeks?|days?|hours?|minutes?|seconds?|secs?|mins?|hrs?|"
    r"kilograms?|kg|pounds?|lbs?|milligrams?|mg|grams?|g|micrograms?|mcg|"
    r"millilit(?:er|re)s?|ml|lit(?:er|re)s?|L|teaspoons?|tsp|tablespoons?|tbsp|"
    r"meters?|metres?|cm|feet|ft|inch(?:es)?|degrees?|°[CF]|percent|%)(?!\w)",
    re.I,
)
AGE = re.compile(r"\b(?:age[ds]?|ages)\s+(\d+(?:[.,]\d+)?)(?![\d.])", re.I)
STOP = set("""a an and are as at be been both by can could did do does for from had has have
he her him his i in is it may more need of on one or other our person should so some than
that the their them then there these they this those to unless until use was were what
when where which while who will with would you your""".split())
EQUIVALENT = {
    "aid": "help", "assistance": "help", "breathes": "breathe", "breathing": "breathe",
    "call": "contact", "contact": "contact", "emergencies": "emergency",
    "fainted": "faint", "fainting": "faint", "loss": "lose", "lost": "lose",
    "medical": "medical", "never": "not", "once": "one", "physician": "doctor",
    "unresponsiveness": "unresponsive", "immediately": "immediate",
    "rapidly": "rapid", "swallowing": "swallow", "vomiting": "vomit",
}
NUMBERS = {name: str(i) for i, name in enumerate(
    ("zero one two three four five six seven eight nine ten eleven twelve").split()
)}
UNITS = {
    "kg": "kg", "kilogram": "kg", "lb": "lb", "pound": "lb",
    "mg": "mg", "milligram": "mg", "gram": "g", "g": "g", "mcg": "mcg",
    "microgram": "mcg", "milliliter": "ml", "millilitre": "ml", "ml": "ml",
    "liter": "l", "litre": "l", "l": "l", "teaspoon": "tsp", "tsp": "tsp",
    "tablespoon": "tbsp", "tbsp": "tbsp", "meter": "m", "metre": "m",
    "foot": "ft", "feet": "ft", "ft": "ft", "inch": "in", "inche": "in",
    "degree": "degree", "%": "%", "percent": "%",
}

def words(value):
    value = unicodedata.normalize("NFKC", value).replace("’", "'").casefold()
    return WORD.findall(value)


def normalize(value):
    return " ".join(words(value))


def stems(value):
    output = []
    for word in words(value):
        if word in STOP or word.isdigit() or len(word) < 2:
            continue
        if word in EQUIVALENT:
            word = EQUIVALENT[word]
        elif len(word) > 4 and word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]
        output.append(word)
    return set(output)


def source_sentences(text):
    return [part.strip() for part in SENTENCE.split(text) if part.strip()]


def amounts(text):
    result = {}
    for match in AMOUNT.finditer(text):
        amount, unit = match.groups()
        amount = NUMBERS.get(amount.casefold(), amount.replace(",", "."))
        unit = unit.casefold()
        if unit not in UNITS and unit.endswith("s"):
            unit = unit[:-1]
        result[(amount, UNITS.get(unit, unit))] = match[0]
    for match in AGE.finditer(text):
        result.setdefault((match[1].replace(",", "."), "year"), match[0])
    return result


@dataclass(frozen=True)
class Passage:
    variant: int
    start: int
    end: int


@dataclass(frozen=True)
class Finding:
    kind: str
    key: str
    positions: tuple[str, ...]
    reason: str

    def description(self):
        locations = ", ".join(self.positions)
        return f"{locations}: {self.reason} [{self.key}]"


class SourceText:
    """Locate normalized quotes in installed documents, cached once per runner invocation."""

    def __init__(self, directory, pdftotext, entries=None):
        self.directory = directory.resolve()
        self.pdftotext = pdftotext
        self.entries = entries
        self.texts = {}
        self.offsets = {}

    def _load(self, name):
        path = (self.directory / name).resolve()
        if not path.is_relative_to(self.directory) or not path.is_file():
            raise ValueError("source document is unavailable")
        raw = path.read_bytes()
        if self.entries is not None:
            expected = self.entries.get(name)
            if not expected or hashlib.sha256(raw).hexdigest() != expected:
                raise ValueError("source document differs from the installed manifest")
        if path.suffix.casefold() != ".pdf":
            return (" " + normalize(raw.decode("utf-8-sig")) + " ",)
        if not self.pdftotext:
            raise ValueError("PDF text extraction is unavailable")
        variants = []
        for arguments in ([], ["-layout"]):
            result = subprocess.run(
                [self.pdftotext, "-enc", "UTF-8", *arguments, str(path), "-"],
                capture_output=True, timeout=45, check=False,
            )
            if result.returncode == 0 and result.stdout.strip():
                variants.append(" " + normalize(result.stdout.decode("utf-8", errors="replace")) + " ")
            else:
                variants.append("")
        if not any(variants):
            raise ValueError("source PDF has no extractable text")
        return tuple(variants)

    def locate(self, name, quotation):
        token = normalize(quotation)
        key = name, token
        if key in self.offsets:
            return self.offsets[key]
        if name not in self.texts:
            try:
                self.texts[name] = self._load(name)
            except (OSError, UnicodeError, ValueError, subprocess.TimeoutExpired) as exc:
                self.texts[name] = exc
        variants = self.texts[name]
        if isinstance(variants, Exception):
            raise ValueError(str(variants)) from variants
        found = []
        if token:
            for variant, corpus in enumerate(variants):
                needle = " " + token + " "
                start = corpus.find(needle)
                while start >= 0:
                    found.append(Passage(variant, start, start + len(needle)))
                    start = corpus.find(needle, start + 1)
        self.offsets[key] = tuple(found)
        return self.offsets[key]


def derive_links(lines, quote_terms):
    """Infer only clear lexical anchors. A G2 reviewer can supply exact line bindings."""
    frequency = Counter(term for terms in quote_terms.values() for term in terms)
    links = {}
    for label, line in lines.items():
        terms = stems(line)
        ranked = []
        for quote_id, candidate in quote_terms.items():
            shared = terms & candidate
            if len(shared) < 3:
                continue
            strength = sum(1 / frequency[word] for word in shared)
            strength *= len(shared) / min(len(terms), len(candidate))
            ranked.append((strength, quote_id))
        ranked.sort(reverse=True)
        if ranked and ranked[0][0] >= 1.15:
            best, quote_id = ranked[0]
            if len(ranked) == 1 or best >= ranked[1][0] * 1.15:
                links[label] = (quote_id,)
    return links


def valid_bindings(bindings, lines, quotes):
    if not isinstance(bindings, dict):
        raise ValueError("line-to-quote bindings must be an object")
    checked = {}
    for label, ids in bindings.items():
        if label not in lines or not isinstance(ids, list) or not ids:
            raise ValueError("line-to-quote binding names an unknown or empty line")
        if any(not isinstance(q, str) or q not in quotes for q in ids) or len(ids) != len(set(ids)):
            raise ValueError("line-to-quote binding names an unknown or repeated quote")
        checked[label] = tuple(ids)
    return checked


def manifest_files(manifest):
    entries = manifest.get("entries")
    if not isinstance(entries, list) or any(not isinstance(item, dict) for item in entries):
        raise ValueError("kit manifest has no installed file list")
    result = {}
    for entry in entries:
        name, digest = entry.get("file"), entry.get("sha256")
        if (not isinstance(name, str) or not name or name in result
                or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)):
            raise ValueError("kit manifest has an invalid or duplicate file entry")
        result[name] = digest
    return result


def decisive_sentence(line, quotation):
    """Use a single distinct action anchor, or the whole passage when it is ambiguous."""
    terms = stems(line)
    ranked = []
    for sentence in source_sentences(quotation):
        candidate = stems(sentence)
        shared = terms & candidate
        if len(shared) >= 2:
            # Prefer the quoted sentence that accounts for most of the line itself.
            ranked.append((len(shared) * len(shared) / len(candidate), sentence))
    ranked.sort(reverse=True)
    if not ranked:
        return quotation
    if len(ranked) > 1 and ranked[0][0] < 1.35 * ranked[1][0]:
        return quotation
    return ranked[0][1]


def positioned(lines, links, quotes, locate):
    findings = []
    offsets = {}
    for label, ids in links.items():
        if not label.startswith("A"):
            continue
        for quote_id in ids:
            quote = quotes[quote_id]
            sentence = decisive_sentence(lines[label], quote["text"])
            try:
                passage = locate(quote["doc"], quote["text"])
                snippet = normalize(sentence)
                paragraph = " " + normalize(quote["text"]) + " "
                needle = " " + snippet + " "
                relative = paragraph.find(needle)
                repeated = relative >= 0 and paragraph.find(needle, relative + 1) >= 0
                if relative < 0 or repeated or sentence == quote["text"]:
                    offsets[label, quote_id] = passage
                else:
                    offsets[label, quote_id] = tuple(
                        Passage(p.variant, p.start + relative, p.start + relative + len(snippet) + 2)
                        for p in passage
                    )
            except ValueError:
                offsets[label, quote_id] = ()
            if not offsets[label, quote_id]:
                findings.append(Finding("source", f"source:{label}:{quote_id}", (label, quote_id),
                                        f"no verified source position in {quote['doc']}"))
    answers = [(label, links[label]) for label in lines if label.startswith("A") and label in links]
    for i, (first, left_ids) in enumerate(answers):
        for second, right_ids in answers[i + 1:]:
            for left in left_ids:
                for right in right_ids:
                    if quotes[left]["doc"] != quotes[right]["doc"]:
                        continue
                    candidates = [(a, b) for a in offsets[first, left] for b in offsets[second, right]
                                  if a.variant == b.variant]
                    if candidates and all(a.start >= b.end - 1 for a, b in candidates):
                        findings.append(Finding(
                            "order", f"order:{first}:{second}:{left}:{right}", (first, second, left, right),
                            f"source passages are reversed in {quotes[left]['doc']}",
                        ))
    return findings


def linked_conditions(line, quotation):
    line_terms = stems(line)
    line_text = normalize(line)
    markers = {match[0].casefold() for match in CONDITION.finditer(line)}
    line_amounts = amounts(line)
    found = {}
    chosen = decisive_sentence(line, quotation)
    for sentence in source_sentences(chosen):
        quote_terms = stems(sentence)
        if len(line_terms & quote_terms) < 2:
            continue
        for match in CONDITION.finditer(sentence):
            cue = match[0].casefold()
            accepted = ({"if", "only if", "only when"} if cue == "if" else
                        {"do not", "never"} if cue in {"do not", "never"} else {cue})
            clause = re.split(r"[,;!?]|\.(?!\d)", sentence[match.start():], maxsplit=1)[0]
            tail = stems(clause[len(cue):])
            if not tail:
                continue
            if accepted & markers and len(tail & line_terms) * 4 >= len(tail) * 3:
                continue
            if normalize(clause) in line_text:
                continue
            found[("condition", normalize(clause))] = clause
        for value, original in amounts(sentence).items():
            if value not in line_amounts:
                found[("quantity", " ".join(value))] = original
    return list(found.values())


def warning_is_covered(sentence, lines):
    text = normalize(sentence)
    terms = stems(sentence)
    if not text:
        return True
    for line in lines.values():
        if text in normalize(line):
            return True
        if not WARNING.search(line):
            continue
        overlap = terms & stems(line)
        if len(overlap) >= 3 and len(overlap) / max(len(terms), 1) >= 0.72:
            if set(amounts(sentence)).issubset(amounts(line)):
                return True
    return False


def inspect_card(card, locate, bindings=None):
    lines = {f"{kind}{i}": line for kind, field in (("A", "answer"), ("W", "warnings"))
             for i, line in enumerate(card.get(field, ()), 1)}
    quotes = {f"Q{i}": quote for i, quote in enumerate(card["quotes"], 1)}
    links = derive_links(lines, {q: stems(quote["text"]) for q, quote in quotes.items()})
    if bindings is not None:
        links.update(valid_bindings(bindings, lines, quotes))
    findings = [
        Finding("source", f"source:{label}:unbound", (label,),
                "line has no unambiguous quote binding, record its governing quote in G2")
        for label in lines if label not in links
    ]
    findings.extend(positioned(lines, links, quotes, locate))
    for label, ids in links.items():
        for quote_id in ids:
            for missing in linked_conditions(lines[label], quotes[quote_id]["text"]):
                signature = hashlib.sha256(normalize(missing).encode("utf-8")).hexdigest()[:12]
                findings.append(Finding(
                    "qualifier", f"qualifier:{label}:{quote_id}:{signature}", (label, quote_id),
                    f"cited qualifier needs coverage: {missing}",
                ))
    for quote_id, quote in quotes.items():
        for i, sentence in enumerate(source_sentences(quote["text"]), 1):
            if WARNING.search(sentence) and not warning_is_covered(sentence, lines):
                findings.append(Finding("warning", f"warning:{quote_id}:S{i}", (quote_id,),
                                        f"cited warning needs coverage: {sentence}"))
    return findings


def apply_decisions(findings, decisions):
    if not isinstance(decisions, dict):
        raise ValueError("source-check decisions must be an object")
    keys = {finding.key: finding for finding in findings}
    for key, reason in decisions.items():
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("a source-check decision requires a written reason")
        if key not in keys or keys[key].kind not in ("order", "warning"):
            raise ValueError("source-check decision does not match an order or warning finding")
    return [finding for finding in findings if finding.key not in decisions]
