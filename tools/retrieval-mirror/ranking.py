"""Query preparation, scoring and source policy from BASTION's Android retrieval."""

from collections import Counter
from collections.abc import Callable, Sequence, Set
from dataclasses import dataclass
from enum import IntEnum
import math
import re
import struct


# ai/Grounding.kt:42–80
STOPWORDS = frozenset("""
    a an and are as at be by can do does for from
    how i if in into is it its me my of on or should
    so than that the their them then there these they this
    to was we what when where which who why will with
    would you your about tell give please much many long
    up out off per get got use used using also any
    some most more very just has have had been being
""".split())
CAN_VERB = re.compile(
    r"\b(how (?:do|should|would|can) (?:i|we|you)|how to|want to|need to|safe to|safely|pressure|water bath) can\b",
    re.IGNORECASE,
)
ALSO_CALLED = (
    (re.compile(r"\bgreen beans?\b", re.IGNORECASE), "snap beans"),
    (re.compile(r"\btylenol\b", re.IGNORECASE), "paracetamol"),
    (re.compile(r"\b(advil|motrin)\b", re.IGNORECASE), "ibuprofen"),
    (re.compile(r"\bbenadryl\b", re.IGNORECASE), "diphenhydramine"),
)


def plain(question: str) -> str:
    question = CAN_VERB.sub(lambda match: match[1] + " canning", question)
    for pattern, also in ALSO_CALLED:
        question = pattern.sub(lambda match: match[0] + " " + also, question)
    return question


def utf16_length(text: str) -> int:
    """Count Kotlin String.length units, including a unit for each half of a surrogate pair."""
    return len(text.encode("utf-16-le", errors="surrogatepass")) // 2


# Kotlin Char.isWhitespace uses Java's isWhitespace or isSpaceChar. This is
# Python's whitespace set with NEL (U+0085) excluded.
KOTLIN_WHITESPACE = "\t\n\v\f\r\u001c\u001d\u001e\u001f \u00a0\u1680" + (
    "\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a"
    "\u2028\u2029\u202f\u205f\u3000"
)


def kotlin_strip(text: str) -> str:
    return text.strip(KOTLIN_WHITESPACE)


# Python's Unicode \w adds underscore to letters and numbers. Removing underscore
# gives the \p{L}\p{N} runs used by ai/Grounding.kt:90,254 and data/Retrieval.kt:200.
WORD = re.compile(r"[^\W_]+")
SUBJECT_WORD = re.compile(r"(?:[^\W_]|['-])+")


def word_tokens(text: str) -> list[str]:
    return WORD.findall(text)


# ai/Grounding.kt:213–223
def stem(word: str) -> str:
    length = utf16_length(word)
    if word.endswith("ies") and length > 4:
        return word[:-3] if length >= 6 else word
    if word.endswith(("sses", "xes", "ches", "shes")):
        return word[:-2] if length >= 5 else word
    if word.endswith("ing") and length > 5:
        return word[:-3]
    if word.endswith("ed") and length > 4 and not word.endswith("eed"):
        return word[:-2]
    if word.endswith("s") and not word.endswith(("ss", "us", "is")) and length > 3:
        return word[:-1]
    return word


# ai/Grounding.kt:88–94,231–235
def key_terms(question: str, max_terms: int = 8) -> list[str]:
    if max_terms < 0:
        raise ValueError("max_terms must be nonnegative")
    candidates = (
        stem(word)
        for word in word_tokens(plain(question).lower())
        if utf16_length(word) >= 2 and word not in STOPWORDS
    )
    return list(dict.fromkeys(candidates))[:max_terms]


def keyword_query(question: str) -> str | None:
    terms = key_terms(question)
    return ' OR '.join(f'"{term}*"' for term in terms) if terms else None


# ai/Grounding.kt:5–27,237–249 and data/TextUtil.kt:9–11,43–61.
MARK_START = "\u0001"
MARK_END = "\u0002"
HIGHLIGHT_SPLIT = re.compile(r"\s+")
MARK_REMOVAL = str.maketrans("", "", MARK_START + MARK_END)


def mark_terms(text: str, terms: Sequence[str]) -> str:
    raw = (token.strip('"* ') for token in HIGHLIGHT_SPLIT.split(" ".join(terms)))
    highlight_terms = dict.fromkeys(token for token in raw if utf16_length(token) >= 2)
    lowered = text.lower()
    ranges = []
    for token in highlight_terms:
        token = token.lower()
        start = lowered.find(token)
        while start >= 0 and len(ranges) < 500:
            end = start + len(token)
            ranges.append((2 * utf16_length(lowered[:start]), 2 * utf16_length(lowered[:end])))
            start = lowered.find(token, end)
    if not ranges:
        return text
    encoded = text.encode("utf-16-le", errors="surrogatepass")
    out = bytearray()
    pos = 0
    # Kotlin sorts by start only, so query term order breaks equal-start ties.
    for start, end in sorted(ranges, key=lambda span: span[0]):
        if start < pos:
            continue
        if end > len(encoded):
            raise IndexError("highlight range is outside the original text")
        out.extend(encoded[pos:start])
        out.extend(b"\x01\x00")
        out.extend(encoded[start:end])
        out.extend(b"\x02\x00")
        pos = end
    out.extend(encoded[pos:])
    return out.decode("utf-16-le", errors="surrogatepass")


def plain_text(marked_text: str) -> str:
    return marked_text.translate(MARK_REMOVAL)


# ai/Grounding.kt:97–142
ASPECT_WORDS = frozenset("""
    treat treated treating treatment treatments symptom symptoms
    sign signs cause causes caused first aid manage management
    cure prevent prevention diagnose diagnosis best way
    stop help need know rate dose steps deal handle
    build building built make making construct assemble
""".split())
ASPECT_STEMS = frozenset(map(stem, ASPECT_WORDS))


def subject_phrases(question: str) -> list[str]:
    phrases = []
    current = []
    for word in SUBJECT_WORD.findall(plain(question)):
        lowered = word.lower()
        if lowered in STOPWORDS or lowered in ASPECT_WORDS:
            if 1 <= len(current) <= 4:
                phrases.append(" ".join(current))
            current.clear()
        else:
            current.append(word)
    if 1 <= len(current) <= 4:
        phrases.append(" ".join(current))
    return list(dict.fromkeys(phrases))


def subject_terms(question: str) -> list[str]:
    terms = key_terms(question)
    return [term for term in terms if term not in ASPECT_STEMS] or terms


# ai/Grounding.kt:144–206. Order in ASPECT_MATCHES is the priority in aspect().
ASPECT_HEADINGS = {
    "treatment": re.compile(
        r"treatment|management|first aid|therapy|prehospital|initial care|emergency", re.IGNORECASE
    ),
    "symptoms": re.compile(r"sign|symptom|presentation|clinical features", re.IGNORECASE),
    "cause": re.compile(
        r"cause|etiology|aetiology|risk factor|pathophysiology|mechanism", re.IGNORECASE
    ),
    "prevention": re.compile(r"prevention|prophylaxis|prevent|avoid|protect", re.IGNORECASE),
    "dose": re.compile(
        r"dos(e|age|ing)|how much|how to take|how and when|how to use|how often", re.IGNORECASE
    ),
    "overview": re.compile(
        r"overview|introduction|basics|principle|how .{0,20}works?|function|definition|what is|description|background",
        re.IGNORECASE,
    ),
    "caution": re.compile(
        r"who can|cannot|should not|caution|warning|contraindic|precaution|before taking", re.IGNORECASE
    ),
    "build": re.compile(
        r"construct|build|design|instruction|how to|step|procedure|method|materials|assembl|install|making",
        re.IGNORECASE,
    ),
}
ASPECT_MATCHES = (
    ("treatment", re.compile(
        r"\b(treat\w*|first aid|what to do|what do i do|what should i do|deal with|handle|help with|manage\w*|cure|how to stop|how do i stop)\b"
    )),
    ("symptoms", re.compile(r"\b(symptoms?|signs?|how do i know|recogni[sz]e)\b")),
    ("cause", re.compile(r"\b(caus\w*|why does|risk factors?)\b")),
    ("prevention", re.compile(r"\b(prevent\w*|avoid)\b")),
    ("caution", re.compile(r"\b(who (should|can|must)(n't| not)|is it safe (for|to)|safe to take|can i take)\b")),
    ("dose", re.compile(r"\b(dos(e|age)|how (much|many|often)\b.{0,40}\b(take|give|use)|maximum)\b")),
    ("build", re.compile(r"\b(build\w*|make|making|construct\w*|assemble)\b")),
    ("overview", re.compile(r"^\s*(how (does|do)\b.{0,60}\bwork|what (is|are) (a |an |the )?\w)")),
)
FIRST_AID = re.compile(r"first aid|prehospital|pre-hospital|initial|emergency", re.IGNORECASE)
NOT_PRACTICAL = re.compile(
    r"research|in development|history|epidemiology|society|culture|econom|cost|budget|timeline|examples|etymology|terminology|other animals|awareness",
    re.IGNORECASE,
)


def aspect(question: str) -> str | None:
    lowered = question.lower()
    return next((name for name, pattern in ASPECT_MATCHES if pattern.search(lowered)), None)


def aspect_weight(kind: str | None, heading: str | None, article_title: str) -> float:
    if kind is None or heading is None or heading.lower() == article_title.lower():
        return 1.0
    *parents, leaf = heading.split(" › ")
    pattern = ASPECT_HEADINGS[kind]
    if NOT_PRACTICAL.search(leaf):
        return 0.6
    if kind == "treatment" and FIRST_AID.search(leaf):
        return 1.8
    if pattern.search(leaf):
        return 1.4
    if any(pattern.search(parent) for parent in parents):
        return 1.2
    return 1.0


# ai/Retriever.kt:60–71,201
YEAR = re.compile(r"(19|20)\d\d")


def subject_of(question: str) -> tuple[list[str], list[str]]:
    terms = subject_terms(question) if aspect(question) is not None else key_terms(question)
    rank = [term for term in terms if not YEAR.fullmatch(term)] or terms
    phrases = [
        phrase for phrase in subject_phrases(question)
        if rank and 2 * sum(term in rank for term in key_terms(phrase)) >= len(rank)
    ]
    return rank, phrases


# ai/Grounding.kt:291–294,349–364
VOTE_LINE = re.compile(r"(?m)^-?\d{1,5}\n\n(?=\S)")
LINK_LINE = re.compile(r"^[-*•]\s+.{3,140}\([^()]{3,90}\)\s*$")
SITE_BANNER = re.compile(
    r"skip navigation|official websites use \.gov|go to slide \d+ out of", re.IGNORECASE
)
LINE_BREAK = re.compile(r"\r\n|\n|\r")


def strip_vote_counts(text: str) -> str:
    return VOTE_LINE.sub("", text)


def is_page_furniture(text: str) -> bool:
    if SITE_BANNER.search(text):
        return True
    lines = [stripped for line in LINE_BREAK.split(text) if (stripped := kotlin_strip(line))]
    return len(lines) >= 2 and sum(LINK_LINE.fullmatch(line) is not None for line in lines) * 5 >= len(lines) * 4


# data/Retrieval.kt:166–198
@dataclass(frozen=True)
class Scored:
    id: int
    doc_id: int
    score: float
    term_tf: tuple[int, ...] = ()
    term_df: tuple[int, ...] = ()
    rows: int = 0


@dataclass(frozen=True)
class Item:
    id: int
    doc_id: int
    text: str


class Bm25:
    K1 = 1.2
    B = 0.75

    # data/Retrieval.kt:133–160. ByteBuffer.int reads signed, native-order int32.
    @staticmethod
    def decode(blob: bytes) -> tuple[int, ...]:
        return struct.unpack_from(f"={len(blob) // 4}i", blob)

    @staticmethod
    def score(mi: Sequence[int]) -> float:
        phrases, columns, rows = mi[:3]
        average_length = max(float(mi[3]), 1.0)
        length = float(mi[3 + columns])
        column_norm = Bm25.K1 * (1 - Bm25.B + Bm25.B * length / average_length)
        x_base = 3 + 2 * columns
        total_score = 0.0
        for index in range(phrases):
            x = x_base + 3 * index * columns
            tf = float(mi[x])
            if tf <= 0:
                continue
            df = float(mi[x + 2])
            idf = math.log((rows - df + 0.5) / (df + 0.5) + 1.0)
            total_score += idf * (tf * (Bm25.K1 + 1)) / (tf + column_norm)
        return total_score

    # data/Retrieval.kt:175–195
    @staticmethod
    def scored(id: int, doc_id: int, mi: Sequence[int]) -> Scored:
        phrases, columns, rows = mi[:3]
        x_base = 3 + 2 * columns
        offsets = range(x_base, x_base + 3 * columns * phrases, 3 * columns)
        tf = tuple(mi[x] for x in offsets)
        df = tuple(mi[x + 2] for x in offsets)
        coord = sum(count > 0 for count in tf) / phrases if phrases else 0.0
        return Scored(id, doc_id, Bm25.score(mi) * coord, tf, df, rows)

    # data/Retrieval.kt:200–222
    @staticmethod
    def score_in_memory(items: Sequence[Item], terms: Sequence[str]) -> list[Scored]:
        if not items or not terms:
            return []
        words = [word_tokens(item.text.lower()) for item in items]
        tf = [[sum(word.startswith(term) for word in passage) for term in terms] for passage in words]
        df = [sum(count > 0 for count in counts) for counts in zip(*tf)]
        total = [sum(counts) for counts in zip(*tf)]
        average = max(sum(map(len, words)) // len(items), 1)
        scored = []
        for item, passage, counts in zip(items, words, tf):
            mi = [len(terms), 1, len(items), average, len(passage)]
            for t in range(len(terms)):
                mi.extend((counts[t], total[t], df[t]))
            scored.append(Bm25.scored(item.id, item.doc_id, mi))
        return scored

    # data/Retrieval.kt:235–283
    @staticmethod
    def select(
        scored: Sequence[Scored],
        length_of: Callable[[int], int],
        k: int = 5,
        per_doc: int = 3,
        char_budget: int = 3000,
        rel_cutoff: float = 0.35,
        rare_fraction: float = 0.2,
    ) -> list[Scored]:
        ranked = sorted(scored, key=lambda row: row.score, reverse=True)
        if not ranked:
            return []
        best = ranked[0]
        kept: list[Scored] = []
        chars = 0
        per_doc_count: Counter[int] = Counter()
        for row in ranked:
            if len(kept) >= k or row.score < best.score * rel_cutoff:
                break
            if per_doc_count[row.doc_id] >= per_doc:
                continue
            length = length_of(row.id)
            if kept and chars + length > char_budget:
                continue
            kept.append(row)
            chars += length
            per_doc_count[row.doc_id] += 1

        # This pass can exceed the document cap, relative cutoff, or budget when
        # retaining required coverage leaves no unpinned passage to remove.
        pinned: set[int] = set()
        for t in range(len(best.term_tf)):
            df = best.term_df[t] if t < len(best.term_df) else 0
            if df == 0 or best.rows == 0 or df / best.rows > rare_fraction:
                continue
            cover = max((row for row in kept if row.term_tf[t] > 0), key=lambda row: row.score, default=None)
            if cover is not None:
                pinned.add(cover.id)
                continue
            cover = next((row for row in ranked if row.term_tf[t] > 0), None)
            if cover is None:
                continue
            kept.append(cover)
            pinned.add(cover.id)
            chars += length_of(cover.id)
            while len(kept) > k or (chars > char_budget and len(kept) > 1):
                victim = min(
                    (row for row in kept if row.id not in pinned),
                    key=lambda row: row.score,
                    default=None,
                )
                if victim is None:
                    break
                kept.remove(victim)
                chars -= length_of(victim.id)
        return sorted(kept, key=lambda row: row.score, reverse=True)


# ai/SourceTier.kt:15–65
class SourceTier(IntEnum):
    OWN = 0
    OFFICIAL = 1
    REFERENCE = 2
    HISTORIC = 3
    FORUM = 4
    UNRATED = 5

    @property
    def used_for_answers(self) -> bool:
        return self <= SourceTier.HISTORIC

    @property
    def is_truth(self) -> bool:
        return self <= SourceTier.OFFICIAL

    @property
    def is_fallback(self) -> bool:
        return self in (SourceTier.REFERENCE, SourceTier.HISTORIC)

    @classmethod
    def for_zim(cls, file: str) -> "SourceTier":
        name = file.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
        return next((tier for pattern, tier in ZIM_RULES if pattern.search(name)), cls.UNRATED)

    @classmethod
    def for_provenance(cls, provenance: str) -> "SourceTier":
        if provenance.startswith(REFERENCE_DOCS_PROVENANCE):
            return cls.REFERENCE
        match = FROM_ZIM.search(provenance)
        return cls.for_zim(match[1]) if match else cls.OWN

    @classmethod
    def for_library_document(
        cls, filename: str, provenance: str, historical_filenames: Set[str],
    ) -> "SourceTier":
        name = filename.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
        return cls.HISTORIC if name in historical_filenames else cls.for_provenance(provenance)


ZIM_RULES = (
    (re.compile(r"stackexchange|stackoverflow|reddit|forum", re.IGNORECASE), SourceTier.FORUM),
    (re.compile(
        r"(^|[._-])(cdc\.gov|medlineplus\.gov|nhs\.uk|irp\.fas\.org|fema\.gov|epa\.gov|who\.int|usda\.gov|nih\.gov|noaa\.gov|ready\.gov)",
        re.IGNORECASE,
    ), SourceTier.OFFICIAL),
    (re.compile(
        r"^(wikipedia|wikimed|ifixit|appropedia|energypedia|zimgit-post-disaster)", re.IGNORECASE
    ), SourceTier.REFERENCE),
)
FROM_ZIM = re.compile(r"\(([^()]+\.zim)\)")
REFERENCE_DOCS_PROVENANCE = "From BASTION's reference docs folder"


# ai/SourceTier.kt:67–116
SAME_TEXT = 0.5
STRONG = 0.5
SHINGLE = 5
DEDUP_TOP = 60


def shingles(text: str) -> set[str]:
    words = word_tokens(text)
    return {" ".join(words[i : i + SHINGLE]) for i in range(len(words) - SHINGLE + 1)}


def jaccard(left: set[str], right: set[str]) -> float:
    common = len(left & right)
    return common / max(len(left) + len(right) - common, 1)


def prefer_truth(
    items: Sequence[tuple[SourceTier, str]], terms: Sequence[str], scores: Sequence[float] | None = None,
) -> set[int]:
    lower = [text.lower() for _, text in items]
    prefixes = [re.compile(r"\b" + re.escape(term)) for term in terms]
    best = max(scores, default=0.0) if scores is not None else 0.0
    truth_covers = bool(prefixes) and any(
        tier.is_truth
        and (scores is None or scores[index] >= STRONG * best)
        and all(prefix.search(lower[index]) for prefix in prefixes)
        for index, (tier, _) in enumerate(items)
    )
    allowed = (
        index for index, (tier, _) in enumerate(items)
        if tier.used_for_answers and not (truth_covers and tier.is_fallback)
    )
    order = sorted(allowed, key=lambda index: (items[index][0], -scores[index] if scores is not None else index))
    kept_shingles: list[set[str]] = []
    keep: set[int] = set()
    for rank, index in enumerate(order):
        if rank >= DEDUP_TOP:
            keep.add(index)
            continue
        current = shingles(lower[index])
        if current and any(jaccard(previous, current) >= SAME_TEXT for previous in kept_shingles):
            continue
        kept_shingles.append(current)
        keep.add(index)
    return keep
