"""The product matcher for source cards (task matcher-1), PC side: a code shortlist plus a subject check.

    tools/.venv-docling/Scripts/python -I tools/knowledge/source-pilot/matcher.py --files <snapshot folder>

It follows the method BASTION already uses on the phone for radio cards (CardRouter.candidates for the shortlist,
CardChoiceEvidence.supportsChoice for the subject check), made strict for a pick-from-list menu:

  cards      only what the card builder accepted: tools/knowledge/source_cards.py run on html_tree's rows for the pilot
             register, at a pinned build date (CARD_DATE). Rejected units are never listed.
  terms      the question's words, folded, minus a small function-word list (FUNCTION_WORDS), lightly stemmed
             (plural, -ing, -ed, a final e, a doubled consonant).
  check      a card is listed only if its title path (the heading path, and the page title) plus its own rows' text
             holds every content term. Spelling slack: equal stems; and, for a term no card holds at all (a typo),
             one edit or a 1-2 letter longer or shorter word, on words of 5 letters or more (the phone's
             matchesSpelling). At least one term must be in the heading path itself: the phone takes subject evidence
             from a card's title, not its text, which can mention topics other cards cover (subjectMatches).
  rank       title hits first (terms in the heading path), then how much of the card's own heading the question
             covers, then term weight in the text (BM25), then register order. At most LIMIT (5) are listed.
  abstain    no card passes the check: an empty list (the phone shows "No matching source found").

No model is called at match time and no synonym is added: a word the publisher did not write on the card does not
match it, unless it is in one of the card's asks (task asks-1):

  asks       question wordings per card, written by a local model from the card alone and code-checked (asks.py),
             used only when PARAMETERS["asks"] names the asks file. A card is also listed when one of its asks holds
             every content term of the question (spelling slack as above), and either the question has a title hit
             (askRule "title", the same rule as the text path) or covers at least askCover of that ask's terms
             (askRule "cover"). Ranking puts the better-covered ask next after title hits. An ask is never the only
             evidence for a card the text path rejects unless that rule holds; asks written for another card text or
             prompt are ignored. When measure.py masks a heading, an ask equal to the masked heading is hidden too.

Term rule options (task matcher-2), both off in the matcher-1 setting; each is a standard IR method, measured as a
named variant (TERM_VARIANTS, --terms), never tuned to a miss list:

  stopList   "snowball": FUNCTION_WORDS plus the Snowball project's published English stop list (BSD;
             stopwords-en-snowball.txt, an unchanged copy of Apache Lucene's snowball/english_stop.txt, read as Lucene's
             getSnowballWordSet does). "snowball+common" also adds the words the same file lists, commented out, as
             "among the commonest in English". Stop words are removed before stemming (Lucene's order).
  cutoff     minimum-should-match by collection frequency (Lucene/Elasticsearch common-terms practice): a term held by
  slack      at least `cutoff` of the cards (its spelling forms' highest document frequency / cards) is common; every
             other term must still be on the card, and at most `slack` common terms may be missing; a question of
             common terms only needs every term (the common-terms query's conjunction). None: every term.
  coord      with slack, fewer missing terms rank first (Lucene's classic coord factor); a no-op when nothing may miss.

A section is (register id, sha256, heading path). The matcher reads the heading path the scorer gives it
(indexPath when measure.py masks a heading question), so masking hides the heading from the check too.

The run here prints the product's tuning numbers beside the baseline, the positives whose labelled section is not a
card (with recall among carded labels), and what each design choice costs. It refuses the sealed holdout
(measure.load), and only measure.py, under the frozen protocol, ever opens that.
"""
from __future__ import annotations

import argparse
import contextlib
import functools
import hashlib
import importlib.util
import io
import json
import math
from pathlib import Path
import re
import sys
import tempfile
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import questions  # noqa: E402

ROOT = HERE.parents[2]
SOURCE_CARDS = ROOT / "tools" / "knowledge" / "source_cards.py"
CARD_DATE = "2026-12-07"          # the pilot's card build date (source-cards-1 report); recheckBy must be later
LIMIT = 5
PARAMETERS = {"limit": LIMIT, "cardDate": CARD_DATE, "stem": True, "edits": True, "editMin": 5, "pageTitle": True,
              "text": True, "inherited": False, "minTitle": 1, "rank": "title", "asks": None, "askRule": "title",
              "askCover": 0.5, "stopList": None, "cutoff": None, "slack": 0, "coord": True}

# Function words: articles, pronouns, auxiliaries, prepositions, conjunctions, question words and contraction pieces.
# Everything else in a question is a content term and must be on the card.
FUNCTION_WORDS = frozenset("""
a an the and or but nor of to in on at for with by from as into onto about after before over under than then so if
is are was were be been being am do does did done doing have has had having it its this that these those there here
i me my mine myself we us our you your yours he him his she her they them their what when where who whom whose why
which how can could should would will shall may might must not no also just very etc please tell
don doesn didn isn aren wasn weren won wouldn shouldn couldn haven hasn hadn cannot ca ll ve re
""".split())
TOKEN = re.compile(r"[^\W_]+")
DOUBLED = re.compile(r"([b-df-hj-km-np-rtv-y])\1\Z")      # a doubled consonant, not l, s or z (Porter's rule)
STOP_FILE = HERE / "stopwords-en-snowball.txt"
STOP_NOTE = "Just for the record"        # the line before the file's commented list of the commonest English words


def snowball_words(path=STOP_FILE, common=False):
    """The Snowball stop list as Lucene's getSnowballWordSet reads it (each line's text before '|', split on white
    space); common=True adds the words the file lists, commented out, after its STOP_NOTE line. Each word is folded
    and split like a question (tokens), so "don't" stops "don", as FUNCTION_WORDS does."""
    words, note = [], False
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        words += line.split("|", 1)[0].split()
        if STOP_NOTE in line:
            note = True
        elif note and common:
            commented = re.fullmatch(r"\s*\|\s*([^\s|]+)\s*", line)
            if commented:
                words.append(commented.group(1))
    return frozenset(piece for word in words for piece in tokens(word) if len(piece) >= 2)


@functools.lru_cache(maxsize=None)
def stop_words(name=None):
    """The words never taken as content terms: FUNCTION_WORDS, plus a published list when `name` names one."""
    if name is None:
        return FUNCTION_WORDS
    if name not in ("snowball", "snowball+common"):
        raise ValueError(f"unknown stop list {name!r}")
    return FUNCTION_WORDS | snowball_words(common=name == "snowball+common")


def stem(word):
    """Light stemming, applied alike to question and card: plural, -ing, -ed, a final e, a doubled consonant."""
    def cut(n):
        return word[:-n] if len(word) - n >= 3 else word
    suffix = True
    if word.endswith("ies") and len(word) > 4:
        out = cut(3) + "y" if len(word) - 3 >= 3 else word
    elif word.endswith("sses"):
        out = cut(2)
    elif re.search(r"(x|ch|sh|ss)es\Z", word):
        out = cut(2)
    elif word.endswith("ing") and len(word) > 5:
        out = cut(3)
    elif word.endswith("ed") and len(word) > 4 and not word.endswith("eed"):
        out = cut(2)
    elif word.endswith("s") and not word.endswith(("ss", "us", "is")) and len(word) > 3:
        out = cut(1)
    else:
        out, suffix = word, False
    if suffix and out != word and DOUBLED.search(out):
        out = out[:-1]
    if out.endswith("e") and len(out) >= 4:
        out = out[:-1]
    return out


def tokens(text):
    """Folded words: case and apostrophes folded, possessive 's dropped."""
    folded = re.sub(r"'s\b", "", questions.fold(text))
    return TOKEN.findall(folded)


def terms_of(text, use_stem=True, stop=FUNCTION_WORDS):
    """Distinct content terms of a text, in order."""
    out = []
    for word in tokens(text):
        if len(word) < 2 or word in stop:
            continue
        term = stem(word) if use_stem else word
        if term not in out:
            out.append(term)
    return out


def words_of(text, use_stem=True):
    """Every word of a card's text as a term (function words too: a question's terms never include them)."""
    return [stem(word) if use_stem else word for word in tokens(text)]


def one_edit(term, word):
    """One substitution, adjacent swap, insertion or deletion (the phone's matchesSpelling)."""
    difference = abs(len(term) - len(word))
    if difference > 1:
        return False
    first = next((i for i in range(len(term)) if i >= len(word) or term[i] != word[i]), len(term))
    if difference == 0:
        return (term[first + 1:] == word[first + 1:] or
                (first + 1 < len(term) and term[first] == word[first + 1] and term[first + 1] == word[first]
                 and term[first + 2:] == word[first + 2:]))
    if len(term) < len(word):
        return term[first:] == word[first + 1:]
    return term[first + 1:] == word[first:]


def spelling_match(term, word, edit_min=5):
    """Slack for a term no card holds: a word 1-2 letters longer or shorter with the same start, or one edit away."""
    if term == word:
        return True
    if min(len(term), len(word)) < edit_min:
        return False
    difference = abs(len(term) - len(word))
    if difference <= 2 and (word.startswith(term) or term.startswith(word)):
        return True
    return one_edit(term, word)


# ---------------------------------------------------------------------------------------------------------------
# Cards

def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


@functools.lru_cache(maxsize=None)
def source_cards():
    return _load("bastion_source_cards", SOURCE_CARDS)


@functools.lru_cache(maxsize=4)
def _built(register, files, date):
    builder = source_cards()
    tree = builder.load_html_tree()
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        rows = folder / "rows"
        rows.mkdir()
        with contextlib.redirect_stdout(io.StringIO()):
            tree.build(Path(register), rows, Path(files))
        args = SimpleNamespace(html_register=Path(register), html_rows=rows, html_files=Path(files), date=date,
                               out=folder / "cards", rejects=folder / "rejects.jsonl",
                               page_only=folder / "page-only.json", subject=None, audience=None,
                               patterns=builder.PATTERNS, terms=builder.MEDICAL_TERMS)
        summary = builder.build(args, log=lambda *_: None)
        cards = [json.loads((folder / "cards" / f"{card}.json").read_text(encoding="utf-8"))
                 for card in summary["cards"]]
    return tuple(cards), summary["units"]


def build_cards(register=questions.REGISTER, files=questions.FILES, date=CARD_DATE):
    """(cards, units): the card builder's accepted cards for the register's HTML snapshots, and how many units it
    read. Built in a temporary folder; nothing is written beside the register."""
    return _built(str(Path(register).resolve()), str(Path(files).resolve()), str(date))


def card_sections(cards, register=questions.REGISTER):
    """Each card as (section id, card): the section is (register id, sha256, heading path)."""
    entries = json.loads(Path(register).read_text(encoding="utf-8"))["entries"]
    ids = {entry["sha256"]: entry["id"] for entry in entries}
    return [((ids[card["sha256"]], card["sha256"], tuple(card["path"])), card) for card in cards]


def cards_pin(register=questions.REGISTER, files=questions.FILES, date=CARD_DATE):
    """What the matcher lists from, for the frozen protocol: the builder and its data, the date, and the cards."""
    cards, units = build_cards(register, files, date)
    builder = source_cards()
    listed = sorted(json.dumps([sid[0], sid[1], list(sid[2]), card["id"]]) for sid, card in
                    card_sections(cards, register))
    return {"builder": questions.text_sha256(SOURCE_CARDS),
            "patterns": questions.text_sha256(builder.PATTERNS),
            "medicalTerms": questions.text_sha256(builder.MEDICAL_TERMS),
            "buildDate": date, "units": units, "cards": len(cards),
            "sha256": hashlib.sha256("\n".join(listed).encode("utf-8")).hexdigest()}


# ---------------------------------------------------------------------------------------------------------------
# The matcher

def card_text(card, inherited=False):
    rows = list(card["rows"]) + (list(card.get("inherited") or []) if inherited else [])
    parts = []
    for row in rows:
        parts.append(row.get("text") or "")
        for cells in row.get("cells") or []:
            parts.extend(str(cell) for cell in cells)
    return "\n".join(parts)


class CardMatcher:
    """Lists the cards whose title path and text hold every content term of the question, best first, at most
    `limit`; lists nothing otherwise."""

    def __init__(self, cards, sections, limit=LIMIT, stem=True, edits=True, editMin=5, pageTitle=True, text=True,
                 inherited=False, minTitle=1, rank="title", register=questions.REGISTER, asks=None, askRule="title",
                 askCover=0.5, stopList=None, cutoff=None, slack=0, coord=True, **_):
        self.limit, self.use_stem, self.edits, self.edit_min, self.rank = limit, stem, edits, editMin, rank
        self.min_title, self.ask_rule, self.ask_cover = minTitle, askRule, askCover
        self.stop, self.cutoff, self.slack, self.coord = stop_words(stopList), cutoff, slack, coord
        asks = asks or {}
        by_id = {(s["id"], s["sha256"], tuple(s["path"])): s for s in sections}
        self.cards = []
        seen = set()
        for sid, card in card_sections(cards, register):
            section = by_id.get(sid)
            if section is None or sid in seen:      # not a section the scorer knows, or the same section twice
                continue
            seen.add(sid)
            heading = list(section.get("indexPath", section["path"]))
            heading_words = set(words_of(" ".join(heading), stem))
            last = set(terms_of(heading[-1], stem, self.stop)) if heading else set()
            page = set(words_of(section.get("title", ""), stem)) if pageTitle else set()
            body = words_of(card_text(card, inherited), stem) if text else []
            counts = {}
            for word in body:
                counts[word] = counts.get(word, 0) + 1
            hidden = {bare(p) for p in section["path"]} - {bare(p) for p in heading}
            wordings = [set(terms_of(ask, stem, self.stop)) for ask in asks.get(card["id"], ())
                        if bare(ask) not in hidden]
            self.cards.append({"sid": sid, "heading": heading_words, "last": last, "page": page, "counts": counts,
                               "length": len(body), "all": heading_words | page | set(counts),
                               "asks": [w for w in wordings if w]})
        self.vocabulary = set().union(*(c["all"].union(*c["asks"]) for c in self.cards)) if self.cards else set()
        self.average = (sum(c["length"] for c in self.cards) / len(self.cards)) if self.cards else 0.0
        self.document_frequency = {}
        for c in self.cards:
            for word in c["all"]:
                self.document_frequency[word] = self.document_frequency.get(word, 0) + 1

    def forms(self, term):
        """The card words a question term matches: itself, and for a term no card holds, its spelling neighbours."""
        if term in self.vocabulary or not self.edits:
            return {term}
        return {term} | {word for word in self.vocabulary if spelling_match(term, word, self.edit_min)}

    def bm25(self, card, forms):
        score = 0.0
        n = len(self.cards)
        for matched in forms:
            tf = sum(card["counts"].get(word, 0) for word in matched)
            df = max(self.document_frequency.get(word, 0) for word in matched) if matched else 0
            idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
            norm = 1.2 * (0.25 + 0.75 * card["length"] / self.average) if self.average else 1.2
            score += idf * tf * 2.2 / (tf + norm) if tf else 0.0
        return score

    def common(self, matched):
        """A term (its matched card words) is common when at least `cutoff` of the cards hold it."""
        if self.cutoff is None or not self.cards:
            return False
        return max(self.document_frequency.get(word, 0) for word in matched) / len(self.cards) >= self.cutoff

    def missing(self, forms, common, words):
        """How many question terms `words` lacks, or None when that is not allowed: every rare term must be there and
        at most `slack` common ones may miss (none without a cutoff). A question of common terms only needs them all
        (Elasticsearch's common-terms query turns that case into a conjunction)."""
        gaps = [i for i, matched in enumerate(forms) if not matched & words]
        slack = self.slack if not all(common) else 0
        if len(gaps) > slack or not all(common[i] for i in gaps):
            return None
        return len(gaps)

    def ask_match(self, card, forms, common=None):
        """(share, gap): the best share of an ask's terms the question covers, among the card's asks that cover the
        question by the term rule, and the fewest question terms such an ask misses; (0, None) when none does."""
        common = common if common is not None else [False] * len(forms)
        best, gap = 0.0, None
        for ask in card["asks"]:
            missed = self.missing(forms, common, ask)
            if missed is None:
                continue
            best = max(best, sum(1 for term in ask if any(term in matched for matched in forms)) / len(ask))
            gap = missed if gap is None else min(gap, missed)
        return best, gap

    def __call__(self, question):
        terms = terms_of(question, self.use_stem, self.stop)
        if not terms:
            return []
        forms = [self.forms(term) for term in terms]
        common = [self.common(matched) for matched in forms]
        listed = []
        for order, card in enumerate(self.cards):
            title = sum(1 for matched in forms if matched & card["heading"])
            cover, ask_gap = self.ask_match(card, forms, common)
            text_gap = self.missing(forms, common, card["all"])
            by_text = title >= self.min_title and text_gap is not None
            by_ask = cover > 0 and (title >= self.min_title if self.ask_rule == "title" else cover >= self.ask_cover)
            if not (by_text or by_ask):
                continue
            gap = min(g for g in (text_gap if by_text else None, ask_gap if by_ask else None) if g is not None)
            focus = len(card["last"] & set(terms)) / len(card["last"]) if card["last"] else 0.0
            weight = self.bm25(card, forms)
            key = (-title, -cover, -focus, -weight, order) if self.rank == "title" else (-weight, order)
            if self.coord:
                key = (gap,) + key
            listed.append((key, card["sid"]))
        listed.sort()
        return [sid for _, sid in listed[:self.limit]]


def bare(text):
    """Folded text without punctuation, for comparing an ask with a heading."""
    return " ".join(tokens(text))


def asks_for(cards, name):
    """card id -> its kept asks, from the asks file `name` beside this file (asks.py); only asks written for the
    card's current text and the current prompt."""
    import asks as writer
    records = writer.load_asks(HERE / name)
    out = {}
    for card in cards:
        record = records.get(card["id"])
        if record and record["cardSha256"] == writer.card_input(card)[1] and \
                record.get("promptSha256") == writer.PROMPT_SHA256:
            out[card["id"]] = [ask["text"] for ask in record["asks"]]
    return out


def factory(sections, register=questions.REGISTER, files=questions.FILES, **parameters):
    """measure.py's plug-in: factory(sections) -> matcher. measure.py passes its register and snapshot folder."""
    chosen = dict(PARAMETERS, **parameters)
    cards, _ = build_cards(register, files, chosen["cardDate"])
    if chosen["asks"]:
        chosen["asks"] = asks_for(cards, chosen["asks"])
    return CardMatcher(cards, sections, register=register, **chosen)


def asks_pin():
    """The asks file the product matcher reads (asks.pin), or None when it reads none."""
    if not PARAMETERS["asks"]:
        return None
    import asks as writer
    return writer.pin(HERE / PARAMETERS["asks"])


def listable(register=questions.REGISTER, files=questions.FILES):
    """Every section the matcher can ever list: its cards (measure.py's carded measures)."""
    cards, _ = build_cards(register, files, PARAMETERS["cardDate"])
    return {sid for sid, _ in card_sections(cards, register)}


# ---------------------------------------------------------------------------------------------------------------
# The tuning report

CHOICES = [
    ("product", {}),
    ("no title hit needed", {"minTitle": 0}),
    ("no spelling slack (exact words)", {"stem": False, "edits": False}),
    ("stems only, no one-edit slack", {"edits": False}),
    ("heading path only (no page title)", {"pageTitle": False}),
    ("with inherited rows", {"inherited": True}),
    ("title path only (no card text)", {"text": False}),
    ("ranked by BM25 only", {"rank": "bm25"}),
]


def line(name, result):
    import measure
    pos, neg = result["positives"]["pooled"], result["negatives"]["pooled"]["falseMatch"]
    inside, masked = result["positives"]["carded"]["recallK"], result["masked"]["pooled"]["recallK"]
    return (f"| {name} | {pos['recall1']['unitCount']}/{pos['recall1']['units']} | "
            f"{pos['recallK']['unitCount']}/{pos['recallK']['units']} ({measure.pct(pos['recallK']['unitRate'])}) | "
            f"{inside['unitCount']}/{inside['units']} | {pos['wrongAboveRight']['unitCount']} | "
            f"{pos['inapplicable']['perPositive']:.2f} | {neg['unitCount']}/{neg['units']} | "
            f"{masked['unitCount']}/{masked['units']} |")


def bounded(t):
    import measure
    return f"{t['unitCount']}/{t['units']} ({measure.pct(t.get('lower95', t.get('upper95')))})"


ASK_VARIANTS = [("asks, title hit needed", {"askRule": "title"}),
                ("asks, covers half the ask", {"askRule": "cover", "askCover": 0.5}),
                ("asks, covers two thirds of the ask", {"askRule": "cover", "askCover": 2 / 3}),
                ("asks, covers the whole ask", {"askRule": "cover", "askCover": 1.0})]


MATCHER_1 = {"asks": None, "stopList": None, "cutoff": None, "slack": 0}   # the matcher-1 term rule, for comparison
TERM_VARIANTS = [("matcher-1: every term", {}),
                 ("stop list: Snowball", {"stopList": "snowball"}),
                 ("stop list: Snowball + its commonest words", {"stopList": "snowball+common"})]
TERM_VARIANTS += [(f"min-should-match: common = on {cutoff:.0%} of cards, {slack} may miss",
                   {"cutoff": cutoff, "slack": slack}) for cutoff in (0.01, 0.02, 0.05, 0.10, 0.20) for slack in (1, 2)]
# Step 3: the best of each (Snowball, the only stop list with no false match; 5%, the lowest cutoff with none), then
# with the kept asks (asks-1), and without coord.
TERM_VARIANTS += [(f"Snowball + min-should-match 5%, {slack} may miss",
                   {"stopList": "snowball", "cutoff": 0.05, "slack": slack}) for slack in (1, 2)]
TERM_VARIANTS += [("Snowball + asks (title hit)", {"stopList": "snowball", "asks": True, "askRule": "title"}),
                  ("Snowball + 5%, 2 may miss + asks (title hit)",
                   {"stopList": "snowball", "cutoff": 0.05, "slack": 2, "asks": True, "askRule": "title"}),
                  ("Snowball + 5%, 2 may miss + asks (covers half)",
                   {"stopList": "snowball", "cutoff": 0.05, "slack": 2, "asks": True, "askRule": "cover",
                    "askCover": 0.5}),
                  ("Snowball + 5%, 2 may miss, no coord", {"stopList": "snowball", "cutoff": 0.05, "slack": 2,
                                                          "coord": False})]


def comparison(items, paraphrases, run, universe, topics, card_ids, asks_file, variants=None, carded=False):
    """The asks-1 table, in its order: publisher wording, masked heading, paraphrases, negatives; baseline (no asks)
    first. Recall columns give units and the 95% lower bound; wrong above right and false match the upper bound.
    variants: (name, change) rows instead (matcher-2); carded adds paraphrase recall among carded units."""
    import measure
    rows = ["| matcher | publisher recall@5 | publisher wrong above right | masked recall@5 | paraphrase recall@5 "
            "(items) | " + ("paraphrase recall@5, carded units (items) | " if carded else "")
            + "paraphrase wrong above right | false match |", "|---|---|---|---|---|---|---|" + ("---|" if carded else "")]
    if variants is None:
        variants = [("baseline: no asks", {"asks": None})]
        if asks_file:
            variants += [(name, dict(change, asks=asks_file)) for name, change in ASK_VARIANTS]
    for name, change in variants:
        made = functools.partial(run, **change)
        main = measure.evaluate(items, made, universe, topics, listable=card_ids)
        para_all = measure.evaluate(paraphrases, made, universe, topics, listable=card_ids)["positives"]
        para, pub = para_all["pooled"], main["positives"]["pooled"]
        inside = para_all["carded"]["recallK"]
        rows.append(f"| {name} | {bounded(pub['recallK'])} | {bounded(pub['wrongAboveRight'])} | "
                    f"{bounded(main['masked']['pooled']['recallK'])} | {bounded(para['recallK'])} "
                    f"({para['recallK']['itemCount']}/{para['recallK']['items']}) | "
                    + (f"{bounded(inside)} ({inside['itemCount']}/{inside['items']}) | " if carded else "")
                    + f"{bounded(para['wrongAboveRight'])} | {bounded(main['negatives']['pooled']['falseMatch'])} |")
    return "\n".join(rows)


def main(argv=None):
    import measure
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--set", type=Path, default=questions.TUNING, help="question set (default: the tuning set)")
    parser.add_argument("--register", type=Path, default=questions.REGISTER)
    parser.add_argument("--files", type=Path, default=questions.FILES, help="snapshot folder")
    parser.add_argument("--choices", action="store_true", help="also measure each design choice flipped")
    parser.add_argument("--paraphrases", type=Path, help="paraphrases of the set's positives (paraphrase.py): print "
                                                         "the asks-1 comparison, baseline against asks")
    parser.add_argument("--asks", default="asks.jsonl", help="the asks file beside this file, for the comparison")
    parser.add_argument("--terms", action="store_true", help="with --paraphrases: the matcher-2 table of term-rule "
                                                             "variants (TERM_VARIANTS) instead of the asks-1 table")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(errors="backslashreplace")
    try:
        items = measure.load(args.set)                 # refuses the sealed holdout
    except PermissionError as error:
        print(f"matcher: {error}", file=sys.stderr)
        return 2
    universe = questions.section_universe(args.register, args.files)
    topics = measure.page_topics_of(args.register)
    cards, units = build_cards(args.register, args.files)
    card_ids = listable(args.register, args.files)
    print(f"{len(cards)} cards from {units} units ({len(card_ids & {measure.section_id(s) for s in universe})} of "
          f"{len(universe)} sections); card build date {CARD_DATE}")
    run = functools.partial(factory, register=args.register, files=args.files)
    result = measure.evaluate(items, run, universe, topics, listable=card_ids)
    print(measure.report(result, f"product matcher (sha256 {questions.text_sha256(Path(__file__))[:12]})"))
    outside = {}
    for item in items:
        if item["kind"] in questions.POSITIVE_KINDS and not measure.carded(item, card_ids):
            outside.setdefault(item["answer"][0]["id"], []).append(item["qid"])
    print("positives whose labelled section is not a card, by page (items): "
          + ", ".join(f"{page} {len(qids)}" for page, qids in sorted(outside.items())))
    if args.paraphrases:
        try:
            paraphrases = measure.load(args.paraphrases)       # refuses the sealed holdout and anything sealed
        except PermissionError as error:
            print(f"matcher: {error}", file=sys.stderr)
            return 2
        present = (HERE / args.asks).is_file()
        if args.terms:
            variants = [(name, dict(MATCHER_1, **dict(change, asks=args.asks if change.get("asks") else None)))
                        for name, change in TERM_VARIANTS if present or not change.get("asks")]
            print(f"\nmatcher-2 comparison ({len(paraphrases)} paraphrases; {len(variants)} variants):")
            print(comparison(items, paraphrases, run, universe, topics, card_ids, None, variants, carded=True))
            return 0
        print(f"\nasks-1 comparison ({len(paraphrases)} paraphrases; asks file {args.asks}"
              f"{'' if present else ' not written yet: baseline only'}):")
        print(comparison(items, paraphrases, run, universe, topics, card_ids, args.asks if present else None))
    if args.choices:
        print("\n| choice | recall@1 units | recall@5 units | recall@5 carded units | wrong above right units | "
              "inapplicable / positive | false match units | masked recall@5 units |\n"
              "|---|---|---|---|---|---|---|---|")
        print(line("baseline (never abstains)", measure.evaluate(items, measure.baseline(1), universe, topics,
                                                                 listable=card_ids)))
        for name, change in CHOICES:
            print(line(name, measure.evaluate(items, functools.partial(run, **change), universe, topics,
                                              listable=card_ids)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
