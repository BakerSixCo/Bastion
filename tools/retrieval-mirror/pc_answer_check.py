"""Deterministic answer checks from CheckedAnswer.kt at 3ed8e06."""

from collections.abc import Sequence
from dataclasses import dataclass, field
from enum import StrEnum
import re
from typing import Protocol
from unicodedata import decimal

from build_index import slice_utf16
from pc_answer_prompts import ANDROID_REGEX_WHITESPACE, NO_ANSWER, for_model
from ranking import ASPECT_STEMS, key_terms, kotlin_strip, stem, utf16_length


class PassageEvidence(Protocol):
    @property
    def index(self) -> int: ...

    @property
    def label(self) -> str: ...

    @property
    def plain_text(self) -> str: ...


class CheckFailure(StrEnum):
    REFUSAL = "REFUSAL"
    SUBJECT = "SUBJECT"
    NUMBER = "NUMBER"
    PAIR = "PAIR"
    OFF_TARGET = "OFF_TARGET"


@dataclass(frozen=True)
class Decision:
    shown: str
    failed: CheckFailure | None
    missing: list[str] = field(default_factory=list)

    @property
    def is_answer(self) -> bool:
        return self.failed is None


@dataclass(frozen=True)
class CitationCheck:
    cited: frozenset[int]
    invalid: frozenset[int]
    is_no_answer: bool


FILLER = frozenset(map(stem, """
    his her him he she our us someone somebody person people
    guy guys buddy friend kid kids man woman bad good really
    put keep stay go going take find found try get safe safely
    okay ok right wrong term thing things way cover covers while still
    severe severely serious seriously mild minor major big small little
    quick quickly fast real bad worse worst
    without caught catch quart gallon pint
""".split()))

SYNONYMS = (
    ("purif", "disinfect", "sanitiz", "steriliz", "treat"),
    ("leg", "arm", "limb", "extremit"),
    ("rain", "wet", "damp"),
    ("car", "vehicle", "truck", "auto"),
    ("clorox", "bleach"),
    ("tylenol", "paracetamol", "acetaminophen"),
    ("creek", "stream", "river"),
)

# Grounding.kt uses a stricter pattern for selecting cited sources than the
# answer checks use for ignoring citation markers in numeric facts.
SPACE = rf"[{ANDROID_REGEX_WHITESPACE}]"
CITATION_LIST = re.compile(rf"\[(\d{{1,3}}(?:{SPACE}*,{SPACE}*\d{{1,3}})*)]")
CITATION_MARKER = re.compile(rf"\[[\d,{ANDROID_REGEX_WHITESPACE}]+]")
THOUSANDS = re.compile(r"(\d),(\d{3})")
NUMBER = re.compile(r"\d+(?:\.\d+)?")
# Java multiline mode also recognizes standalone CR and Unicode line ends.
LINE_START = r"(?:^|(?<=\r)(?!\n)|(?<=[\x85\u2028\u2029]))"
LIST_NUMBER = re.compile(
    rf"(?:{LINE_START}|(?<=[.!?]{SPACE})){SPACE}*(step{SPACE}+)?\d{{1,2}}[.):]{SPACE}+",
    re.IGNORECASE | re.MULTILINE,
)
REFUSAL = re.compile(
    r"\b(sources?|library|passages?|documents?)\b[^.]{0,120}\b(do|does|did)"
    rf"{SPACE}+not{SPACE}+"
    r"(contain|provide|mention|include|say|cover|address|specify|state|give|list|have)",
    re.IGNORECASE,
)
SENTENCE_END = re.compile(rf"[.!?]({SPACE}|$)|\n")


def is_refusal(answer: str) -> bool:
    text = kotlin_strip(answer)
    if text.lower().startswith(NO_ANSWER.lower()):
        return True
    first_break = SENTENCE_END.search(text)
    opening = text[:first_break.end()] if first_break else text
    opening = slice_utf16(opening, 0, min(utf16_length(opening), 260))
    return NO_ANSWER.lower() in opening.lower() or REFUSAL.search(opening) is not None


def check_citations(answer: str, source_count: int) -> CitationCheck:
    indices = frozenset(
        int("".join(str(decimal(char)) for char in kotlin_strip(field)))
        for group in CITATION_LIST.findall(answer)
        for field in group.split(",")
    )
    valid = frozenset(index for index in indices if 1 <= index <= source_count)
    return CitationCheck(valid, indices - valid, is_refusal(answer))


def numbers(text: str) -> list[str]:
    """Read the decimal values used by NUMBER and PAIR in source order."""
    result = []
    for match in NUMBER.finditer(THOUSANDS.sub(r"\1\2", text)):
        whole, _, fraction = match[0].partition(".")
        if not match[0].isascii():
            whole = "".join(str(decimal(digit)) for digit in whole)
            fraction = "".join(str(decimal(digit)) for digit in fraction)
        whole = whole.lstrip("0") or "0"
        fraction = fraction.rstrip("0")
        result.append(f"{whole}.{fraction}" if fraction else whole)
    return result


def missing_subject(question: str, lower_text: str) -> list[str]:
    candidates = [term for term in key_terms(question) if term not in FILLER]
    subject = [term for term in candidates if term not in ASPECT_STEMS] or candidates

    def present(term: str) -> bool:
        return re.search(r"\b" + re.escape(term), lower_text) is not None

    return [
        term
        for term in subject
        if not present(term)
        and not any(
            any(term.startswith(synonym) or synonym.startswith(term) for synonym in group)
            and any(present(synonym) for synonym in group)
            for group in SYNONYMS
        )
    ]


def unpaired(
    question: str,
    facts: str,
    passages: Sequence[PassageEvidence],
    restated: str | None = None,
) -> list[str]:
    """Find answer values absent from a source window about the same subject."""
    wanted = list(dict.fromkeys(numbers(facts)))
    if not wanted:
        return []
    alternate = restated if restated is not None and kotlin_strip(restated) else None
    paired: set[str] = set()
    for passage in passages:
        lines = for_model(passage.plain_text).split("\n")
        for index, line in enumerate(lines):
            nearby_values = numbers(line)
            if not nearby_values or paired.issuperset(nearby_values):
                continue
            nearby = "\n".join([passage.label, *lines[max(0, index - 2):index + 3]]).lower()
            about = not missing_subject(question, nearby)
            if not about and alternate is not None:
                about = not missing_subject(alternate, nearby)
            if about:
                paired.update(nearby_values)
    return [value for value in wanted if value not in paired]


def check(
    question: str,
    answer: str,
    passages: Sequence[PassageEvidence],
    restated: str | None = None,
) -> Decision:
    """Return the trimmed draft or the fixed no-answer text, in the Kotlin check order."""
    draft = kotlin_strip(answer)
    if not draft or not passages or is_refusal(draft):
        return Decision(NO_ANSWER, CheckFailure.REFUSAL)

    cited = check_citations(draft, len(passages)).cited
    sources = [passage for passage in passages if passage.index in cited] or passages
    text = "\n".join(f"{p.label}\n{for_model(p.plain_text)}" for p in sources).lower()
    missing = missing_subject(question, text)
    if missing and (restated is None or not kotlin_strip(restated) or missing_subject(restated, text)):
        return Decision(NO_ANSWER, CheckFailure.SUBJECT, missing)

    known = {n for p in passages for n in numbers(for_model(p.plain_text))}
    facts = LIST_NUMBER.sub("", CITATION_MARKER.sub("", draft))
    invented = list(dict.fromkeys(n for n in numbers(facts) if n not in known))
    if invented:
        return Decision(NO_ANSWER, CheckFailure.NUMBER, invented)

    unmatched = unpaired(question, facts, passages, restated)
    if unmatched:
        return Decision(NO_ANSWER, CheckFailure.PAIR, unmatched)
    return Decision(draft, None)
