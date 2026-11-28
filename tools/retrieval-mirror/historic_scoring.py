"""Retrieval-only evidence checks for the historic-source exposure audit."""
from dataclasses import dataclass
import re


_KIT_WHITESPACE = re.compile(r"[\t\n\x0b\f\r \u00a0]+")
_SECTION = re.compile(r"^### Evidence (\d+) — ([^\n]+)\n(.*?)(?=^#{2,3} |\Z)", re.DOTALL | re.MULTILINE)
_SOURCE_QUOTE = re.compile(
    r"^\*\*([^*\n]+)\*\* · PDF p\. (\d+) · [^\n]*\n\n\x60{3}text\n(.*?)\n\x60{3}$",
    re.DOTALL | re.MULTILINE,
)


def _kit_normalize(text):
    return _KIT_WHITESPACE.sub(" ", text).strip().casefold()


def _normalized(text):
    return " ".join(text.casefold().split())


def matching_passages(case, passages):
    """Return passage-level proxy matches, or None for an unscored case."""
    # KitRetrievalEvalTest.kt:57–63,156–161: exact file and case-insensitive
    # whitespace-collapsed phrase must be in the same document passage.
    if "expected_file" in case:
        filename = case["expected_file"]
        if not filename:
            return None
        phrase = _kit_normalize(case["expected_phrase"])
        if not phrase:
            raise ValueError(f"Empty expected phrase in case {case['id']}")
        return [
            passage for passage in passages
            if passage.file == filename and passage.zim_path is None
            and phrase in _kit_normalize(passage.plain_text)
        ]

    # gscore.pl:14,21 uses a case-insensitive literal substring in each
    # passage independently. These cues measure lexical coverage only.
    if case.get("cat") != "answerable":
        return None
    cues = [cue.casefold() for cue in case["expect"]]
    if not cues or not all(cues):
        raise ValueError(f"Missing expected cue in case {case['id']}")
    matches = []
    for passage in passages:
        body = passage.plain_text.casefold()
        if any(cue in body for cue in cues):
            matches.append(passage)
    return matches


@dataclass(frozen=True)
class ReviewedEvidence:
    section: int
    quantity: str
    file: str
    page: int
    quote: str


def load_reviewed_evidence(path):
    """Load reviewed disagreement sections from Lane D's audit report."""
    records = []
    for section, quantity, body in _SECTION.findall(path.read_text(encoding="utf-8")):
        for filename, page, quote in _SOURCE_QUOTE.findall(body):
            records.append(ReviewedEvidence(int(section), quantity, filename, int(page), _normalized(quote)))
    if not records:
        raise ValueError(f"No reviewed disagreement excerpts found in {path}")
    return tuple(records)


def reviewed_evidence_hits(passage, observations):
    """Find complete reviewed excerpts inside one retrieved passage."""
    if passage.zim_path is not None:
        return ()
    body = _normalized(passage.plain_text)
    return tuple(
        evidence for evidence in observations if evidence.file == passage.file and evidence.quote in body
    )
