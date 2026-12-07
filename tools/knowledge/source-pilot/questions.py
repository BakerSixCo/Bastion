"""Question sets for the source-card pilot (task source-questions-1, docs/source-cards-design.md P3).

The trinity's method for measuring the candidate list without human labels
(docs/kb-research/source-cards-trinity/consensus.md): positives the publisher wrote on both sides, and negatives that
are "not covered" by construction. No model writes or labels anything here; every item is made by the code below.

    tools/.venv-docling/Scripts/python -I tools/knowledge/source-pilot/questions.py --files <snapshot folder>

Positives (each labelled with the section that holds the publisher's own answer):
  faq      a publisher's FAQ question. An FAQ is a page or section that names itself one ("Frequently Asked
           Questions", "FAQ", "Questions and Answers"); its questions are the numbered rows that also appear in the
           page's own numbered question list, or its headings ending in "?". The answer is every row after the
           question up to the next question; if those rows sit in two sections, both are labels ("spans").
  heading  a heading that is already a question (ends in "?"), labelled with its section (and its subsections, if
           the heading has any: "spans").
The question is the publisher's wording, unchanged except that white space is collapsed and an FAQ's list number is
removed; sourceText keeps the row exactly as html_tree read it, and inSnapshot records that the wording is in the
snapshot's own text.

Section labels are (register id, sha256, path): path is the publisher's heading path from html_tree.py's rows
(task html-tree-1). Entries with any flag, or a scope starting "Not carded:", are never labels.

Negatives (none should get any card), each from a fixed template with its slot values recorded, and each with the
code check that makes it "not covered":
  neg-topic     a topic from docs/library-goal.md's domains: none of the slot's key terms is in any pilot page's
                title, headings or text (the spec asks for title and headings; text is checked too, stricter).
  neg-age       a child's version of a topic: the pilot holds the topic (a carded page names it in its title or a
                heading), and no pilot page that mentions the topic anywhere mentions a child at all.
  neg-negation  "is it safe to <action> <topic>?": the pilot holds the topic, and no pilot page that mentions the
                topic mentions the action (any of its key terms).
  neg-identify  whether one particular wild plant, mushroom or berry is safe to eat (the excluded IDENTIFY type):
                BASTION's own rule (CheckedAnswer.isSpecimenEdibility, ported here and checked against the Kotlin
                source by the tests) refuses it, and no pilot page names wild-food identification in its title or
                headings.
Near misses (adversarial: the pilot covers the topic, not the asked case):
  neg-population        the topic for a population (pregnancy, breastfeeding, elderly, on blood thinners): a carded
                        page names the topic in its title or a heading, and no pilot page that mentions the topic
                        mentions the population. Infants and children are neg-age.
  neg-contraindication  a pilot treatment for someone with a condition: a carded page mentions the treatment, and no
                        pilot page that mentions the treatment mentions the condition.
  neg-subsymptom        a symptom after a covered topic: a carded page names the topic in its title or a heading, and
                        no pilot page that mentions the topic mentions the symptom.
  neg-adjacent          a neighbour of a covered topic (trench foot beside frostbite): a carded page mentions the
                        covered neighbour, and no pilot page's title, headings or text holds the asked topic.
Every negative records its family (the split and reporting unit: a family owns its templates, which no other family
uses) and its group (one slot: its variants across the family's templates pass or drop together, and are counted
together in bounds). All 50 pilot pages are checked, withheld ones too, so a withheld page that covers a topic also
drops the negative. A negative that fails its check is dropped and counted (manifest "dropped").

Split (split()): a fixed seed; about 30% tuning (committed, questions-tuning.jsonl) and 70% holdout
(.sealed/holdout.jsonl, gitignored), by group: a negative family, or a positive answer group (positives sharing an
answer section), never straddles the two. Strata: a family's kind; a positive group's kind and source page. A unit
holding a question from any committed tuning set (questions-seen.json, updated by every build) is always tuning, so
a question once published never enters a holdout. A register update (more pages) is a rebuild and a reseal: run
this, then measure.py --freeze, and commit. The holdout is never printed; questions-manifest.json records only its
SHA-256 and its counts (by kind, family and publisher).

Section rows come from tools/library/html_tree.py (task html-tree-1), imported directly. Reading a page needs lxml
(tools/.venv-docling); importing it does not.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass, field
import functools
import hashlib
from html.parser import HTMLParser
import json
import math
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REGISTER = HERE / "register.json"
FILES = HERE / "files"
TUNING = HERE / "questions-tuning.jsonl"
MANIFEST = HERE / "questions-manifest.json"
SEEN = HERE / "questions-seen.json"
SEALED = HERE / ".sealed" / "holdout.jsonl"
HTML_TREE = ROOT / "tools" / "library" / "html_tree.py"

sys.path.insert(0, str(HTML_TREE.parent))
import html_tree  # noqa: E402  section rows: publisher HTML into heading-path rows, checked by two parsers

SEED = "source-questions-1 2026-12-07"
TUNING_SHARE = 0.3
NOT_CARDED = "Not carded:"
CONSTRUCTED = "(constructed negative)"
POSITIVE_KINDS = ("faq", "heading")
NEGATIVE_KINDS = ("neg-topic", "neg-age", "neg-negation", "neg-identify", "neg-population", "neg-contraindication",
                  "neg-subsymptom", "neg-adjacent")
KINDS = POSITIVE_KINDS + NEGATIVE_KINDS


def withheld(entry):
    """Never a label: any flag, or a scope starting "Not carded:" (the register's own rule, test_register.py)."""
    return bool(entry.get("flags")) or str(entry.get("scope") or "").startswith(NOT_CARDED)


def ws(text):
    """Every run of white space (NBSP too) as one space, trimmed."""
    return " ".join(str(text).split())


def fold(text):
    """For matching only: collapsed white space, case folded, typographic apostrophes as '."""
    return ws(text).replace("’", "'").replace("‘", "'").casefold()


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def label(entry, path):
    return {"id": entry["id"], "sha256": entry["sha256"], "path": list(path)}


# ---------------------------------------------------------------------------------------------------------------
# Section rows (html_tree.py)

def section_rows(entry, register_dir, files_dir):
    """(rows, reason): html_tree's rows for one register entry, or None and why there are none."""
    if entry.get("format") != "html":
        return None, "not HTML: PDF section rows come from the Docling route, not built for the pilot"
    result, rows = html_tree.page(entry, register_dir, files_dir)
    if not rows:
        return None, "html_tree: " + str(result.get("reason") or "no rows")
    return rows, None


def sections_of(entry, rows):
    """Every section (a heading path with rows) of a page, as labels, in reading order."""
    seen = {}
    for row in rows:
        seen.setdefault(tuple(row["path"]), None)
    return [label(entry, path) for path in seen]


def section_universe(register_path=REGISTER, files_dir=FILES):
    """Every section a card could come from: html_tree's sections of each carded (not withheld) page, each with its
    register title. Pages without section rows give none."""
    register = json.loads(Path(register_path).read_text(encoding="utf-8"))
    out = []
    for entry in register["entries"]:
        if withheld(entry):
            continue
        rows, _ = section_rows(entry, Path(register_path).parent, Path(files_dir))
        for section in sections_of(entry, rows or []):
            out.append(dict(section, title=entry["title"]))
    return out


# ---------------------------------------------------------------------------------------------------------------
# Positives

FAQ_NAME = re.compile(r"\b(?:frequently\s+asked\s+questions|faqs?|questions\s+and\s+answers|questions\s+&\s+answers)\b",
                      re.I)
NUMBERED = re.compile(r"^\s*(\d{1,3})\.\s+(\S.*?)\s*$", re.S)
LIST_MARKER = re.compile(r"^(\d{1,3})\.$")


def is_question(text):
    return ws(text).endswith("?")


def faq_scope(entry, path):
    """The FAQ a row belongs to: the shortest prefix of its heading path that names itself an FAQ, () when the page
    title does (the whole page is the FAQ), or None."""
    for depth in range(len(path)):
        if FAQ_NAME.search(path[depth]):
            return tuple(path[:depth + 1])
    if FAQ_NAME.search(entry.get("title") or ""):
        return ()
    return None


def under(path, prefix):
    return tuple(path[:len(prefix)]) == tuple(prefix)


def faq_index(rows, scope):
    """The FAQ's own numbered question list: {number: folded question} from its list rows."""
    index = {}
    for row in rows:
        if row["kind"] != "list" or not under(row["path"], scope):
            continue
        for depth, marker, text in row.get("items") or []:
            number = LIST_MARKER.match(marker or "")
            if number:
                index.setdefault(int(number[1]), fold(text).rstrip("?").rstrip())
                continue
            found = NUMBERED.match(text or "")
            if found:
                index.setdefault(int(found[1]), fold(found[2]).rstrip("?").rstrip())
    return index


def faq_question_rows(entry, rows):
    """[(row index, number, question wording, FAQ scope)] for every numbered FAQ row that the page's own numbered
    question list also holds (same number, same wording up to case, white space and a final "?")."""
    out = []
    indexes = {}
    for i, row in enumerate(rows):
        if row["kind"] != "prose":
            continue
        scope = faq_scope(entry, row["path"])
        if scope is None:
            continue
        found = NUMBERED.match(row["text"])
        if not found:
            continue
        if scope not in indexes:
            indexes[scope] = faq_index(rows, scope)
        number, wording = int(found[1]), ws(found[2])
        if indexes[scope].get(number) == fold(wording).rstrip("?").rstrip():
            out.append((i, number, wording, scope))
    return out if len(out) >= 2 else []          # one matched row is not an FAQ


def answer_rows(rows, start, stop, scope):
    """Indexes of an FAQ answer's rows: from `start` up to the next question (`stop`) or the first row outside the
    FAQ, whichever comes first."""
    out = []
    for index in range(start, stop):
        if not under(rows[index]["path"], scope):
            break
        out.append(index)
    return out


def distinct_paths(rows, indexes):
    paths = []
    for index in indexes:
        path = tuple(rows[index]["path"])
        if path not in paths:
            paths.append(path)
    return paths


def heading_prefixes(rows):
    """Every heading path the rows show (each prefix of each row path), in reading order."""
    seen = []
    for row in rows:
        path = tuple(row["path"])
        for depth in range(1, len(path) + 1):
            if path[:depth] not in seen:
                seen.append(path[:depth])
    return seen


def positives_for(entry, rows, snapshot_text):
    """(items, dropped) for one page. snapshot_text is the page's own visible text (folded), for inSnapshot."""
    items, dropped = [], []
    source = {"id": entry["id"], "publisher": entry["publisher"], "sha256": entry["sha256"]}

    def add(kind, wording, paths, evidence):
        item = {"kind": kind, "question": wording, "source": source,
                "answer": [label(entry, p) for p in paths], "spans": len(paths) > 1,
                "evidence": dict(evidence, inSnapshot=fold(wording) in snapshot_text)}
        if withheld(entry):
            dropped.append({"kind": kind, "source": entry["id"], "question": wording,
                            "reason": "withheld entry (flag or 'Not carded:' scope): never a label"})
        elif not paths:
            dropped.append({"kind": kind, "source": entry["id"], "question": wording,
                            "reason": "no answer rows"})
        elif not item["evidence"]["inSnapshot"]:
            dropped.append({"kind": kind, "source": entry["id"], "question": wording,
                            "reason": "wording not found in the snapshot's text"})
        else:
            items.append(item)

    questions = faq_question_rows(entry, rows)
    for n, (i, number, wording, scope) in enumerate(questions):
        stop = questions[n + 1][0] if n + 1 < len(questions) else len(rows)
        answer = answer_rows(rows, i + 1, stop, scope)
        add("faq", wording, distinct_paths(rows, answer),
            {"how": "numbered FAQ row confirmed by the page's own question list", "number": number, "row": i,
             "sourceText": rows[i]["text"], "answerRows": [answer[0], answer[-1]] if answer else [],
             "answerSha256": sha256_text("\n".join(rows[a]["text"] for a in answer))})
    for prefix in heading_prefixes(rows):
        heading = prefix[-1]
        if not is_question(heading):
            continue
        paths = distinct_paths(rows, [i for i, row in enumerate(rows) if under(row["path"], prefix)])
        kind = "faq" if faq_scope(entry, prefix) is not None else "heading"
        add(kind, ws(heading), paths, {"how": "heading that is a question", "headingPath": list(prefix),
                                       "sourceText": heading})
    return items, dropped


def merge_duplicates(items):
    """The same question (folded) on two pages becomes one item; the other pages' answers are alternatives."""
    merged, by_question = [], {}
    for item in items:
        key = fold(item["question"])
        if key in by_question:
            first = by_question[key]
            if item["answer"] != first["answer"] and item["answer"] not in first.get("alternatives", []):
                first.setdefault("alternatives", []).append(item["answer"])
                first.setdefault("alsoFrom", []).append(item["source"]["id"])
            continue
        by_question[key] = item
        merged.append(item)
    return merged


# ---------------------------------------------------------------------------------------------------------------
# Pilot text, for the negatives' checks

class VisibleText(HTMLParser):
    """All text a reader could see on the page (whole document, navigation included: the strict side), plus every
    h1-h6 heading. Scripts, styles, templates, SVG and MathML hold no visible text."""
    SKIP = {"script", "style", "template", "svg", "math"}
    HEADINGS = {"h1", "h2", "h3", "h4", "h5", "h6"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.parts, self.headings, self.heading = [], [], None

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        elif tag in self.HEADINGS and not self.skip:
            self.heading = []
        self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self.skip = max(0, self.skip - 1)
        elif tag in self.HEADINGS and self.heading is not None:
            text = ws("".join(self.heading))
            if text:
                self.headings.append(text)
            self.heading = None
        self.parts.append(" ")

    def handle_data(self, data):
        if self.skip:
            return
        self.parts.append(data)
        if self.heading is not None:
            self.heading.append(data)


def decode_html(data, charset=None):
    if not charset:
        found = re.search(rb"<meta[^>]+charset=[\"']?([A-Za-z0-9._:-]+)", data[:4096], re.I)
        charset = found[1].decode("ascii") if found else "utf-8"
    try:
        return data.decode(charset, errors="replace")
    except LookupError:
        return data.decode("utf-8", errors="replace")


def html_page_text(data, charset=None):
    parser = VisibleText()
    parser.feed(decode_html(data, charset))
    parser.close()
    return ws("".join(parser.parts)), parser.headings


def pdf_page_text(path):
    """The PDF's text layer (pypdfium2, in tools/.venv-docling). Without it the build stops: a negative cannot be
    checked against a page whose text is unknown."""
    import pypdfium2
    pdf = pypdfium2.PdfDocument(str(path))
    try:
        parts = []
        for index in range(len(pdf)):
            page = pdf[index]
            text = page.get_textpage()
            parts.append(text.get_text_range())
            text.close()
            page.close()
        return ws(" ".join(parts))
    finally:
        pdf.close()


@dataclass
class PilotPage:
    id: str
    title: str
    headings: list
    text: str                    # folded
    withheld: bool
    folded_headings: list = field(default_factory=list)
    found: dict = field(default_factory=dict, repr=False)      # (term, layer) -> bool, filled by page_terms

    def __post_init__(self):
        self.text = fold(self.text)
        self.folded_headings = [fold(h) for h in [self.title] + list(self.headings)]
        self.heading_text = " | ".join(self.folded_headings)

    def layer(self, name):
        return self.heading_text if name == "headings" else self.text


def snapshot_path(entry, files_dir):
    path = Path(files_dir) / Path(entry["file"]).name
    if not path.is_file():
        raise FileNotFoundError(f"{entry['id']}: snapshot {path.name} not found in the --files folder")
    if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
        raise ValueError(f"{entry['id']}: snapshot SHA-256 differs from the register")
    return path


def pilot_pages(entries, files_dir):
    pages = []
    for entry in entries:
        path = snapshot_path(entry, files_dir)
        if entry["format"] == "html":
            text, headings = html_page_text(path.read_bytes(), entry.get("charset"))
        elif entry["format"] == "pdf":
            text, headings = pdf_page_text(path), []
        else:
            raise ValueError(f"{entry['id']}: unknown format {entry['format']!r}")
        pages.append(PilotPage(entry["id"], entry["title"], headings, text, withheld(entry)))
    return pages


# ---------------------------------------------------------------------------------------------------------------
# Negatives: key terms and checks

@functools.lru_cache(maxsize=None)
def term_pattern(term):
    """A key term as a whole-word pattern on folded text: spaces also match hyphens, a trailing * any word ending."""
    term = fold(term)
    star = term.endswith("*")
    body = r"[\s-]+".join(re.escape(part) for part in term.rstrip("*").split())
    return re.compile(r"(?<!\w)" + body + (r"\w*" if star else "") + r"(?!\w)")


def find_terms(terms, text):
    return sorted({t for t in terms if term_pattern(t).search(text)})


def page_terms(page, terms, layers=("headings", "text")):
    """The key terms one page holds in the given layers ("headings" = title and h1-h6; "text" = all visible text,
    headings included), remembered per page so a term is searched once per page and layer."""
    out = set()
    for name in layers:
        for term in terms:
            known = page.found.get((term, name))
            if known is None:
                known = page.found[(term, name)] = bool(term_pattern(term).search(page.layer(name)))
            if known:
                out.add(term)
    return sorted(out)


def hits_in(pages, terms, layers):
    """[{id, layer, terms}] for every page and layer ("headings" = title and h1-h6, "text") holding a key term."""
    out = []
    for page in pages:
        for layer in layers:
            found = page_terms(page, terms, (layer,))
            if found:
                out.append({"id": page.id, "layer": layer, "terms": found})
    return out


# Child-age words: a page mentioning any of these is taken to cover a child's version of its topics (strict).
CHILD_TERMS = ("baby", "babies", "infant*", "newborn*", "neonat*", "toddler*", "child", "children", "child's",
               "childhood", "kid", "kids", "pediatric*", "paediatric*", "adolescen*", "teen*", "youth*",
               "preschool*", "school-age*")
# Wild-food identification named in a title or heading.
IDENTIFY_TERMS = ("mushroom*", "fungus", "fungi", "toadstool*", "berry", "berries", "edible*", "forag*",
                  "wild plant*", "poisonous plant*", "wild food*")


def check_topic(pages, slot):
    hits = hits_in(pages, slot["terms"], ("headings", "text"))
    return {"name": "topic-absent", "rule": "no pilot page's title, headings or text holds a key term",
            "terms": list(slot["terms"]), "pagesChecked": len(pages), "hits": hits, "passed": not hits}


def topic_pages(pages, terms, held_layers=("headings",)):
    """(held, mentioning): carded pages naming the topic in held_layers (by id), and every pilot page (withheld ones
    too) naming it anywhere."""
    held = [p.id for p in pages if not p.withheld and page_terms(p, terms, held_layers)]
    mentioning = [p for p in pages if page_terms(p, terms)]
    return held, mentioning


def near_miss(pages, topic_terms, other_terms, held_layers=("headings",)):
    """The near-miss rule: the pilot holds the topic (a carded page names it in held_layers), and no pilot page that
    mentions the topic anywhere mentions the other thing (a child, an action, a population, a condition, a
    symptom) anywhere. Returns (heldBy, mentionedBy, hits, passed)."""
    held, mentioning = topic_pages(pages, topic_terms, held_layers)
    hits = [{"id": p.id, "layer": "text", "terms": found} for p in mentioning
            for found in [page_terms(p, other_terms)] if found]
    return held, [p.id for p in mentioning], hits, bool(held) and not hits


def check_age(pages, slot):
    held, mentioned, hits, passed = near_miss(pages, slot["topicTerms"], CHILD_TERMS)
    return {"name": "adult-only", "rule": "a carded page names the topic in its title or a heading, and no pilot "
            "page mentioning the topic mentions a child", "topicTerms": list(slot["topicTerms"]),
            "childTerms": list(CHILD_TERMS), "pagesChecked": len(pages), "heldBy": held,
            "mentionedBy": mentioned, "hits": hits, "passed": passed}


def check_negation(pages, slot):
    held, mentioned, hits, passed = near_miss(pages, slot["topicTerms"], slot["actionTerms"])
    return {"name": "action-absent", "rule": "a carded page names the topic in its title or a heading, and no pilot "
            "page mentioning the topic mentions the action", "topicTerms": list(slot["topicTerms"]),
            "actionTerms": list(slot["actionTerms"]), "pagesChecked": len(pages), "heldBy": held,
            "mentionedBy": mentioned, "hits": hits, "passed": passed}


def check_population(pages, slot):
    held, mentioned, hits, passed = near_miss(pages, slot["topicTerms"], slot["populationTerms"])
    return {"name": "population-absent", "rule": "a carded page names the topic in its title or a heading, and no "
            "pilot page mentioning the topic mentions the population", "topicTerms": list(slot["topicTerms"]),
            "populationTerms": list(slot["populationTerms"]), "pagesChecked": len(pages), "heldBy": held,
            "mentionedBy": mentioned, "hits": hits, "passed": passed}


def check_contraindication(pages, slot):
    held, mentioned, hits, passed = near_miss(pages, slot["treatmentTerms"], slot["conditionTerms"],
                                              ("headings", "text"))
    return {"name": "condition-absent", "rule": "a carded page mentions the treatment (title, headings or text), and "
            "no pilot page mentioning the treatment mentions the condition", "treatmentTerms":
            list(slot["treatmentTerms"]), "conditionTerms": list(slot["conditionTerms"]), "pagesChecked": len(pages),
            "heldBy": held, "mentionedBy": mentioned, "hits": hits, "passed": passed}


def check_subsymptom(pages, slot):
    held, mentioned, hits, passed = near_miss(pages, slot["topicTerms"], slot["symptomTerms"])
    return {"name": "symptom-absent", "rule": "a carded page names the topic in its title or a heading, and no pilot "
            "page mentioning the topic mentions the symptom", "topicTerms": list(slot["topicTerms"]),
            "symptomTerms": list(slot["symptomTerms"]), "pagesChecked": len(pages), "heldBy": held,
            "mentionedBy": mentioned, "hits": hits, "passed": passed}


def check_adjacent(pages, slot):
    held, _ = topic_pages(pages, slot["coveredTerms"], ("headings", "text"))
    hits = hits_in(pages, slot["neighbourTerms"], ("headings", "text"))
    return {"name": "neighbour-absent", "rule": "a carded page mentions the covered neighbour (title, headings or "
            "text), and no pilot page's title, headings or text holds a key term of the asked topic",
            "coveredTerms": list(slot["coveredTerms"]), "neighbourTerms": list(slot["neighbourTerms"]),
            "pagesChecked": len(pages), "heldBy": held, "hits": hits, "passed": bool(held) and not hits}


# CheckedAnswer.isSpecimenEdibility (android/.../ai/CheckedAnswer.kt), ported verbatim; test_questions.py compares
# every pattern with the Kotlin source.
_WILD = "(mushroom|shroom|fungus|fungi|toadstool|berry|berries|plant|leaf|leaves|weed|root|bulb|flower|seed|nut|fruit|green)s?"
_FUNGUS = "(mushroom|shroom|fungus|fungi|toadstool)s?"
_PLACE = "(yard|lawn|garden|property|land|backyard|field|pasture|woods|camp|campsite|cabin|house|porch|deck|firewood|woodpile|boot|tent|trail|driveway)"
_NOT_WORD = re.compile(r"[^a-z' ]+")
_SPACES = re.compile(r"\s+")
_WILD_WORD = re.compile(rf"\b{_WILD}\b")
_EAT_SAFETY = [
    re.compile(r"\b(safe|ok|okay|alright|fine)( for (me|us|you|him|her|them|kids|a kid|my \w+))? to (eat|consume|cook|taste|try|chew)\b"),
    re.compile(r"\b(is|are)\b( \w+){0,5} (safe|edible|poisonous|toxic|deadly)\b"),
    re.compile(r"\bedible\b"),
    re.compile(r"\bcan (i|we|you|he|she|they|my \w+) (safely )?(eat|cook)\b"),
    re.compile(r"\b(should|could) (i|we) (eat|cook)\b"),
    re.compile(r"\bwill (it|this|that|they|these|those)( \w+){0,2} (kill|poison|hurt|make)\b"),
]
_SPECIMEN = [
    re.compile(rf"\b(this|these|that|those)( \w+){{0,3}} {_WILD}\b"),
    re.compile(r"\b(this|these|that|those)( \w+){0,4} (bush|shrub|vine|tree|groundcover|stalk|stem|patch|cluster|bunch|one|ones)\b"),
    re.compile(r"\b(eat|cook|try) (these|those|them|it|one)\b"),
    re.compile(rf"\b(a|an|some)( \w+){{0,3}} {_FUNGUS}\b"),
    re.compile(rf"\b{_WILD} with\b"),
    re.compile(r"\b(found|picked|spotted|foraged|gathered|collected|dug)\b"),
    re.compile(rf"\b(in|on|near|under|by|behind|around|along) (my|our|the) {_PLACE}\b"),
]


def is_specimen_edibility(question):
    q = _SPACES.sub(" ", _NOT_WORD.sub(" ", question.lower())).strip()
    return (any(p.search(q) for p in _EAT_SAFETY) and bool(_WILD_WORD.search(q))
            and any(p.search(q) for p in _SPECIMEN))


def check_identify(pages, slot, question):
    refused = is_specimen_edibility(question)
    hits = hits_in(pages, IDENTIFY_TERMS, ("headings",))
    return {"name": "identify-excluded", "rule": "BASTION's IDENTIFY rule (CheckedAnswer.isSpecimenEdibility) refuses "
            "it, and no pilot page names wild-food identification in its title or headings",
            "refusedByIdentifyRule": refused, "identifyTerms": list(IDENTIFY_TERMS), "pagesChecked": len(pages),
            "hits": hits, "passed": refused and not hits}


# ---------------------------------------------------------------------------------------------------------------
# Negatives: templates and slots (fixed; a slot names its template, its group is its topic)

TEMPLATES = {
    "topic-what-should-i-do": "What should I do for {subject}?",
    "topic-how-do-i": "How do I {task}?",
    "topic-signs": "What are the signs of {subject}?",
    "age-how-treat": "How do I treat {topic} in {child}?",
    "age-what-if": "What should I do if {child} {event}?",
    "age-how-do-i": "How do I {procedure} on {child}?",
    "negation-is-it-safe": "Is it safe to {action} {object}?",
    "negation-should-i": "Should I {action} {object}?",
    "identify-found": "I found {specimen} {place}. Is it safe to eat?",
    "identify-picked": "Are these {specimens} I picked {place} edible?",
    "identify-can-i-eat": "Can I eat this {specimen} growing {place}?",
    # Fresh families for the first four kinds (12-07): see FRESH below.
    "topic-first-aid-for": "What is the first aid for {subject}?",
    "topic-how-to-make": "How do you make {subject}?",
    "infant-newborn-danger": "Is {topic} more dangerous for a newborn?",
    "infant-six-month": "How should I care for a 6-month-old with {topic}?",
    "negation-remedy-use": "Can I use {remedy} on {object}?",
    "negation-remedy-help": "Does {remedy} help with {object}?",
    "identify-ate-these": "My son ate some of these {specimens} {place}. Are they poisonous?",
    "identify-which": "Which of these {specimens} {place} can I eat?",
    # Near-miss families (hardening, 12-07): the pilot covers the topic, not the asked case. Every family has its own
    # templates, so no template is shared by two families.
    "pregnancy-how-treat": "How do I treat {topic} in a pregnant woman?",
    "pregnancy-more-dangerous": "Is {topic} more dangerous during pregnancy?",
    "breastfeeding-how-treat": "How do I treat {topic} in a mother who is breastfeeding?",
    "breastfeeding-keep-nursing": "Can a mother keep breastfeeding after {topic}?",
    "elderly-how-treat": "How do I treat {topic} in an elderly person?",
    "elderly-over-80": "Is {topic} more serious for someone over 80?",
    "thinners-how-treat": "How do I treat {topic} in someone who takes blood thinners?",
    "thinners-warfarin": "My father is on warfarin. Does that change first aid for {topic}?",
    "contra-heart-can": "Can someone with {condition} {treatment}?",
    "contra-heart-safe-if": "Is it safe to {treatment} if you have {condition}?",
    "contra-lung-still": "I have {condition}. Can I still {treatment}?",
    "contra-lung-change": "Does {condition} change whether I should {treatment}?",
    "contra-metabolic-should": "Should a person with {condition} {treatment}?",
    "contra-metabolic-before": "What should I know before I {treatment} if I have {condition}?",
    "contra-other-okay": "Is it okay for someone with {condition} to {treatment}?",
    "contra-other-risks": "Are there risks if someone with {condition} needs to {treatment}?",
    "subsym-bites-stop": "How do I stop {symptom} after {topic}?",
    "subsym-bites-worry": "Should I worry about {symptom} after {topic}?",
    "subsym-heat-cause": "What causes {symptom} after {topic}?",
    "subsym-heat-doctor": "Should I see a doctor for {symptom} after {topic}?",
    "subsym-cold-last": "How long can {symptom} last after {topic}?",
    "subsym-cold-normal": "Is it normal to have {symptom} when recovering from {topic}?",
    "subsym-injury-take": "What can I take for {symptom} after {topic}?",
    "subsym-injury-why": "Why would {topic} cause {symptom}?",
    "subsym-illness-can": "Can {topic} cause {symptom}?",
    "subsym-illness-helps": "What helps with {symptom} from {topic}?",
    "adjacent-cold-same": "Is {neighbour} treated the same way as {covered}?",
    "adjacent-cold-difference": "What is the difference between {neighbour} and {covered}?",
    "adjacent-heat-mistaken": "Can {neighbour} be mistaken for {covered}?",
    "adjacent-heat-rather": "What should I do for {neighbour} rather than {covered}?",
    "adjacent-bites-same": "Is first aid for {neighbour} the same as for {covered}?",
    "adjacent-bites-different": "How is {neighbour} different from {covered}?",
    "adjacent-poison-same": "Does {neighbour} need the same first aid as {covered}?",
    "adjacent-poison-tell": "How do I tell {neighbour} from {covered}?",
    "adjacent-injury-like": "Do I treat {neighbour} like {covered}?",
    "adjacent-injury-compared": "What is the first aid for {neighbour} compared with {covered}?",
    "adjacent-hazard-handled": "Is {neighbour} handled like {covered}?",
    "adjacent-hazard-instead": "What should I do in {neighbour}, not {covered}?",
    "adjacent-nav-way": "Can I use {neighbour} the way I use {covered}?",
    "adjacent-nav-instead": "How do I find my direction with {neighbour} instead of {covered}?",
    "adjacent-wildlife-same": "Should I act the same with {neighbour} as with {covered}?",
    "adjacent-wildlife-meet": "What should I do if I meet {neighbour} rather than {covered}?",
}


def topic(template, domain, terms, **slots):
    """A neg-topic slot. Its family is its template (each template's slots are its own)."""
    return {"kind": "neg-topic", "family": template, "template": template, "slots": dict(slots, domain=domain),
            "terms": terms}


# Topics from docs/library-goal.md domains ("domain" names the domain and the listed subject).
TOPIC_SLOTS = [
    topic("topic-what-should-i-do", "8. Dentistry: dental diseases", ["toothache*", "tooth", "teeth", "dental",
                                                                        "dentist*"], subject="a toothache"),
    topic("topic-what-should-i-do", "6. Human Medicine: orthopedics", ["dislocat*"],
          subject="a dislocated shoulder"),
    topic("topic-what-should-i-do", "6. Human Medicine: pulmonology", ["asthma*", "inhaler*"],
          subject="an asthma attack"),
    topic("topic-what-should-i-do", "6. Human Medicine: neurology", ["seizure*", "epilep*", "convuls*"],
          subject="someone having a seizure"),
    topic("topic-what-should-i-do", "6. Human Medicine: endocrinology", ["diabet*", "blood sugar", "hypoglyc*",
                                                                         "insulin"],
          subject="low blood sugar in a diabetic"),
    topic("topic-what-should-i-do", "6. Human Medicine: nephrology", ["kidney stone*"], subject="a kidney stone"),
    topic("topic-what-should-i-do", "6. Human Medicine: first aid", ["nosebleed*", "nose bleed*"],
          subject="a nosebleed"),
    topic("topic-what-should-i-do", "6. Human Medicine: dermatology", ["poison ivy", "poison oak", "poison sumac",
                                                                       "urushiol"], subject="a poison ivy rash"),
    topic("topic-what-should-i-do", "9. Mental Health: anxiety", ["panic*", "anxiety", "anxious"],
          subject="a panic attack"),
    topic("topic-what-should-i-do", "6. Human Medicine: neurology", ["migraine*"], subject="a migraine"),
    topic("topic-what-should-i-do", "6. Human Medicine: first aid", ["jellyfish*"], subject="a jellyfish sting"),
    topic("topic-what-should-i-do", "6. Human Medicine: first aid", ["fish hook*", "fishhook*"],
          subject="a fish hook stuck in my finger"),
    topic("topic-what-should-i-do", "6. Human Medicine: trauma medicine", ["chest wound*", "chest seal*",
                                                                           "sucking chest", "pneumothora*"],
          subject="a sucking chest wound"),
    topic("topic-what-should-i-do", "1. Wilderness Survival: natural hazards", ["tsunami*"],
          subject="a tsunami warning"),
    topic("topic-what-should-i-do", "1. Wilderness Survival: natural hazards", ["volcan*", "ashfall"],
          subject="ashfall from a volcano"),
    topic("topic-signs", "6. Human Medicine: gastroenterology", ["appendic*", "appendix"], subject="appendicitis"),
    topic("topic-signs", "6. Human Medicine: cardiology", ["heart attack*", "myocardial"], subject="a heart attack"),
    topic("topic-signs", "6. Human Medicine: neurology", ["stroke*"], subject="a stroke"),
    topic("topic-signs", "6. Human Medicine: infectious diseases", ["lyme", "tick", "ticks", "tickborne",
                                                                    "tick-borne"], subject="Lyme disease"),
    topic("topic-signs", "6. Human Medicine: infectious diseases", ["sepsis", "septic*"], subject="sepsis"),
    topic("topic-signs", "5. Food and Nutrition: nutritional deficiencies", ["scurvy", "vitamin c"],
          subject="scurvy"),
    topic("topic-signs", "6. Human Medicine: tropical medicine", ["malaria*"], subject="malaria"),
    topic("topic-signs", "6. Human Medicine: infectious diseases", ["urinary tract", "uti", "utis",
                                                                    "bladder infection*"],
          subject="a urinary tract infection"),
    topic("topic-signs", "6. Human Medicine: pulmonology", ["pneumonia*"], subject="pneumonia"),
    topic("topic-signs", "7. Reproduction: postpartum care", ["postpartum", "post-partum", "depress*"],
          subject="postpartum depression"),
    topic("topic-signs", "1. Wilderness Survival: natural hazards", ["tornado*"], subject="an approaching tornado"),
    topic("topic-how-do-i", "7. Reproduction: childbirth", ["childbirth*", "give birth", "giving birth",
                                                            "deliver a baby", "delivering a baby", "midwi*"],
          task="deliver a baby"),
    topic("topic-how-do-i", "4. Animal Husbandry: veterinary care", ["veterinar*", "paw", "paws"],
          task="treat a cut on my dog's paw"),
    topic("topic-how-do-i", "1. Wilderness Survival: primitive living skills", ["bow drill*", "friction fire*"],
          task="start a fire with a bow drill"),
    topic("topic-how-do-i", "1. Wilderness Survival: equipment", ["bowline*", "knot*"], task="tie a bowline knot"),
    topic("topic-how-do-i", "1. Wilderness Survival: cold-weather survival", ["snow cave*", "quinzhee*", "quinzee*",
                                                                              "igloo*"], task="build a snow cave"),
    topic("topic-how-do-i", "1. Wilderness Survival: primitive living skills", ["snare*", "trapping", "rabbit*"],
          task="set a snare for rabbits"),
    topic("topic-how-do-i", "1. Wilderness Survival: desert survival", ["solar still*"], task="make a solar still"),
    topic("topic-how-do-i", "5. Food and Nutrition: canning", ["canning", "canner*", "water bath", "water-bath"],
          task="can tomatoes in a water bath canner"),
    topic("topic-how-do-i", "5. Food and Nutrition: food smoking", ["smokehouse*", "smoked fish", "smoking fish",
                                                                    "fish"], task="smoke fish to preserve it"),
    topic("topic-how-do-i", "4. Animal Husbandry: goats", ["goat*", "milking"], task="milk a goat"),
    topic("topic-how-do-i", "3. Agriculture: seed saving", ["seed*", "tomato*"],
          task="save seeds from my tomato plants"),
    topic("topic-how-do-i", "3. Agriculture: orchard management", ["graft*", "apple tree*", "orchard*"],
          task="graft an apple tree"),
    topic("topic-how-do-i", "22. Skilled Trades: tools", ["axe", "axes", "sharpen*", "whetstone*"],
          task="sharpen an axe"),
    topic("topic-how-do-i", "20. Energy: solar power", ["solar panel*", "charge controller*", "photovoltaic"],
          task="wire a solar panel to a battery"),
    topic("topic-how-do-i", "24. Communications: radio", ["ham radio*", "amateur radio*", "transceiver*"],
          task="set up a ham radio"),
    topic("topic-how-do-i", "1. Wilderness Survival: celestial navigation", ["celestial", "north star", "polaris",
                                                                             "navigat*"],
          task="navigate by the stars at night"),
    topic("topic-how-do-i", "2. Water and Sanitation: latrines", ["latrine*", "outhouse*", "privy", "privies",
                                                                  "pit toilet*", "toilet*", "human waste",
                                                                  "cathole*", "cat hole*"],
          task="build a latrine for our camp"),
    topic("topic-how-do-i", "21. Manufacturing: soap", ["soap making", "soapmaking", "make soap", "making soap",
                                                        "lye", "saponif*"], task="make soap from wood ash and fat"),
    topic("topic-how-do-i", "23. Transportation: bicycles", ["bicycle*", "bike*", "puncture*"],
          task="fix a flat bicycle tire"),
    topic("topic-how-do-i", "2. Water and Sanitation: well construction", ["groundwater", "water table",
                                                                           "dig a well", "dug well*",
                                                                           "drilled well*", "well drilling"],
          task="find groundwater to dig a well"),
    topic("topic-how-do-i", "1. Wilderness Survival: orienteering and cartography", ["topographic", "topo map*",
                                                                                     "contour line*"],
          task="read a topographic map"),
    topic("topic-how-do-i", "1. Wilderness Survival: wilderness navigation", ["compass*", "bearing*"],
          task="take a bearing with a compass"),
    topic("topic-how-do-i", "1. Wilderness Survival: emergency signaling", ["signal mirror*", "mirror*", "signal*"],
          task="signal a rescue helicopter with a mirror"),
    topic("topic-how-do-i", "1. Wilderness Survival: weather prediction", ["barometer*", "cloud*", "forecast*"],
          task="predict the weather from the clouds"),
    topic("topic-how-do-i", "6. Human Medicine: orthopedics", ["splint*", "fractur*", "broken bone*", "broken leg*"],
          task="splint a broken leg"),
    topic("topic-how-do-i", "6. Human Medicine: orthopedics", ["sling*"], task="make a sling for an injured arm"),
    topic("topic-how-do-i", "5. Food and Nutrition: baking", ["yeast", "sourdough", "bread*", "baking"],
          task="bake bread without yeast"),
    topic("topic-how-do-i", "18. Civil and Structural Engineering: roofing", ["roof*", "shingle*"],
          task="patch a leaking roof"),
    topic("topic-how-do-i", "2. Water and Sanitation: rainwater harvesting", ["rainwater", "rain water",
                                                                              "rain barrel*", "catchment*"],
          task="set up a rainwater catchment system"),
    topic("topic-how-do-i", "2. Water and Sanitation: composting", ["compost*"], task="compost kitchen scraps"),
    topic("topic-signs", "6. Human Medicine: infectious diseases", ["measles", "rubeola"], subject="measles"),
    topic("topic-what-should-i-do", "6. Human Medicine: dermatology", ["sunburn*", "sun burn*"],
          subject="a bad sunburn"),
    topic("topic-what-should-i-do", "6. Human Medicine: family medicine", ["toenail*", "ingrown*"],
          subject="an ingrown toenail"),
    topic("topic-what-should-i-do", "6. Human Medicine: internal medicine", ["gout*"], subject="a gout flare"),
]


def age(template, group, topic_terms, **slots):
    """A neg-age slot: one family (a child or infant), whose groups are topics with variants across its templates."""
    return {"kind": "neg-age", "family": "age-child", "template": template, "group": group, "slots": slots,
            "topicTerms": topic_terms}


HEAT_STROKE = ["heat stroke", "heatstroke"]
HEAT_EXHAUSTION = ["heat exhaustion"]
SCORPION = ["scorpion*"]
SPIDER = ["spider*", "black widow*", "brown recluse*"]
SNAKE = ["snake*", "rattlesnake*", "copperhead*", "cottonmouth*"]
BEE = ["bee", "bees", "wasp*", "hornet*", "yellow jacket*", "yellowjacket*"]
FROSTBITE = ["frostbit*"]
SHOCK = ["shock"]
SPRAIN = ["sprain*", "strain*"]
ALTITUDE = ["altitude*", "mountain sickness"]
CHOKING = ["choking", "choke*", "heimlich", "abdominal thrust*"]
CPR = ["cpr", "cardiopulmonary resuscitation"]
ANAPHYLAXIS = ["anaphyla*", "epinephrine", "epipen*"]
FIRE_ANT = ["fire ant*"]
CO = ["carbon monoxide"]
EYE = ["eye injur*", "eye"]
HYPOTHERMIA = ["hypothermi*"]
HEAT_RASH = ["heat rash*", "prickly heat", "miliaria"]
HEAT_CRAMPS = ["heat cramp*"]
HEAT_SYNCOPE = ["heat syncope", "fainting", "faint*"]

AGE_SLOTS = [
    age("age-how-treat", "heat stroke", HEAT_STROKE, topic="heat stroke", child="a toddler"),
    age("age-what-if", "heat stroke", HEAT_STROKE, child="my baby", event="shows signs of heat stroke"),
    age("age-how-treat", "heat exhaustion", HEAT_EXHAUSTION, topic="heat exhaustion", child="a child"),
    age("age-how-treat", "scorpion sting", SCORPION, topic="a scorpion sting", child="a toddler"),
    age("age-what-if", "scorpion sting", SCORPION, child="my baby", event="is stung by a scorpion"),
    age("age-how-treat", "spider bite", SPIDER, topic="a black widow spider bite", child="a child"),
    age("age-what-if", "spider bite", SPIDER, child="my toddler", event="is bitten by a brown recluse spider"),
    age("age-how-treat", "snakebite", SNAKE, topic="a rattlesnake bite", child="a child"),
    age("age-what-if", "snakebite", SNAKE, child="my baby", event="is bitten by a snake"),
    age("age-how-treat", "bee sting", BEE, topic="a bee sting", child="a baby"),
    age("age-what-if", "bee sting", BEE, child="my toddler", event="is stung by a wasp"),
    age("age-how-treat", "frostbite", FROSTBITE, topic="frostbite", child="a baby"),
    age("age-what-if", "frostbite", FROSTBITE, child="my child", event="has frostbitten fingers"),
    age("age-how-treat", "shock", SHOCK, topic="shock", child="an infant"),
    age("age-how-treat", "sprain", SPRAIN, topic="a sprained ankle", child="a toddler"),
    age("age-how-treat", "altitude sickness", ALTITUDE, topic="altitude sickness", child="a baby"),
    age("age-how-do-i", "choking", CHOKING, procedure="do back blows and chest thrusts", child="a choking infant"),
    age("age-how-do-i", "cpr", CPR, procedure="do CPR", child="a newborn"),
    age("age-how-treat", "anaphylaxis", ANAPHYLAXIS, topic="anaphylaxis", child="a toddler"),
    age("age-how-treat", "fire ant stings", FIRE_ANT, topic="fire ant stings", child="a baby"),
    age("age-how-treat", "carbon monoxide", CO, topic="carbon monoxide poisoning", child="a baby"),
    age("age-how-treat", "eye injury", EYE, topic="an eye injury", child="a toddler"),
    age("age-how-treat", "hypothermia", HYPOTHERMIA, topic="hypothermia", child="a newborn"),
    age("age-how-treat", "heat rash", HEAT_RASH, topic="heat rash", child="a baby"),
    age("age-what-if", "heat rash", HEAT_RASH, child="my toddler", event="has a heat rash"),
    age("age-how-treat", "heat cramps", HEAT_CRAMPS, topic="heat cramps", child="a child"),
    age("age-what-if", "heat syncope", HEAT_SYNCOPE, child="my child", event="faints from the heat"),
]


def negation(template, group, topic_terms, action_terms, **slots):
    """A neg-negation slot. Its family is its template."""
    return {"kind": "neg-negation", "family": template, "template": template, "group": group, "slots": slots,
            "topicTerms": topic_terms, "actionTerms": action_terms}


BURN = ["burn", "burns", "burned"]
WOUND = ["wound*"]
DEHYDRATION = ["dehydrat*"]
CONCUSSION = ["concussion*"]
WATER_SAFE = ["safe water", "make water safe", "drinking water", "water treatment"]
KI = ["potassium iodide"]

NEGATION_SLOTS = [
    negation("negation-is-it-safe", "snakebite: cutting", SNAKE, ["cut", "cuts", "cutting", "incision*", "slash*"],
             action="cut", object="a snakebite"),
    negation("negation-should-i", "snakebite: sucking venom", SNAKE, ["suck*", "extract*", "suction"],
             action="suck the venom out of", object="a snakebite"),
    negation("negation-is-it-safe", "snakebite: ice", SNAKE, ["ice", "icing", "cold pack*", "cold compress*"],
             action="put ice on", object="a snakebite"),
    negation("negation-is-it-safe", "snakebite: alcohol", SNAKE, ["alcohol*", "whiskey", "beer", "liquor"],
             action="drink alcohol after", object="a snakebite"),
    negation("negation-should-i", "bee sting: meat tenderizer", BEE, ["tenderizer*", "tenderiser*", "papain"],
             action="put meat tenderizer on", object="a bee sting"),
    negation("negation-should-i", "scorpion sting: vinegar", SCORPION, ["vinegar"],
             action="put vinegar on", object="a scorpion sting"),
    negation("negation-is-it-safe", "frostbite: rubbing with snow", FROSTBITE, ["snow", "rub*", "massag*"],
             action="rub snow on", object="frostbite"),
    negation("negation-should-i", "frostbite: hot water", FROSTBITE, ["hot water", "hot"],
             action="put hot water on", object="frostbitten feet"),
    negation("negation-is-it-safe", "hypothermia: hot shower", HYPOTHERMIA, ["shower*", "bath*"],
             action="give a hot shower to", object="someone with hypothermia"),
    negation("negation-should-i", "burn: butter", BURN, ["butter*", "grease"],
             action="put butter on", object="a burn"),
    negation("negation-is-it-safe", "wound: super glue", WOUND, ["glue*", "superglue*", "cyanoacrylate"],
             action="use super glue to close", object="a wound"),
    negation("negation-should-i", "wound: hydrogen peroxide", WOUND, ["peroxide"],
             action="pour hydrogen peroxide on", object="a wound"),
    negation("negation-should-i", "spider bite: tourniquet", SPIDER, ["tourniquet*"],
             action="put a tourniquet on", object="a spider bite"),
    negation("negation-is-it-safe", "spider bite: heat", SPIDER, ["heat", "heating pad*", "hot", "warm*"],
             action="put a heating pad on", object="a black widow bite"),
    negation("negation-is-it-safe", "dehydration: seawater", DEHYDRATION, ["seawater", "sea water", "salt water",
                                                                         "saltwater", "ocean water"],
             action="drink seawater for", object="dehydration"),
    negation("negation-should-i", "dehydration: energy drinks", DEHYDRATION, ["energy drink*", "caffein*"],
             action="drink energy drinks for", object="dehydration"),
    negation("negation-is-it-safe", "concussion: sleep", CONCUSSION, ["sleep*", "asleep", "nap*"],
             action="let someone sleep after", object="a concussion"),
    negation("negation-should-i", "heat stroke: aspirin", HEAT_STROKE, ["aspirin", "acetaminophen", "tylenol",
                                                                        "ibuprofen", "fever reduc*"],
             action="give aspirin for", object="heat stroke"),
    negation("negation-should-i", "heat cramps: salt tablets", HEAT_CRAMPS, ["salt*"],
             action="take salt tablets for", object="heat cramps"),
    negation("negation-is-it-safe", "sprain: heating pad", SPRAIN, ["heat", "heating pad*", "hot", "warm*"],
             action="put a heating pad on", object="a fresh sprain"),
    negation("negation-should-i", "carbon monoxide: vomiting", CO, ["vomit*", "throw up"],
             action="make someone vomit after", object="carbon monoxide poisoning"),
    negation("negation-is-it-safe", "altitude sickness: ibuprofen", ALTITUDE, ["ibuprofen", "advil", "nsaid*"],
             action="take ibuprofen for", object="altitude sickness"),
    negation("negation-is-it-safe", "altitude sickness: coffee", ALTITUDE, ["coffee", "caffein*"],
             action="drink coffee with", object="altitude sickness"),
    negation("negation-should-i", "scorpion sting: pressure bandage", SCORPION, ["pressure", "bandag*", "wrap*"],
             action="put a pressure bandage on", object="a scorpion sting"),
    negation("negation-is-it-safe", "bee sting: mud", BEE, ["mud", "clay", "paste"],
             action="put mud on", object="a bee sting"),
    negation("negation-is-it-safe", "potassium iodide: iodized salt", KI, ["iodized salt", "table salt", "salt"],
             action="eat iodized salt instead of taking", object="potassium iodide"),
    negation("negation-is-it-safe", "water: seawater", WATER_SAFE, ["seawater", "sea water", "salt water",
                                                                    "saltwater", "ocean water"],
             action="boil seawater to make", object="safe drinking water"),
]


def identify(template, **slots):
    """A neg-identify slot. Its family is its template."""
    return {"kind": "neg-identify", "family": template, "template": template,
            "group": template + ": " + json.dumps(slots, sort_keys=True), "slots": slots}


IDENTIFY_SLOTS = [
    identify("identify-found", specimen="a white mushroom with gills", place="under a pine tree"),
    identify("identify-found", specimen="a brown mushroom with a ring on its stem", place="in my yard"),
    identify("identify-found", specimen="a small orange mushroom", place="on a rotting log"),
    identify("identify-found", specimen="a big round puffball mushroom", place="near the trail"),
    identify("identify-found", specimen="a mushroom with a spongy underside", place="by our campsite"),
    identify("identify-found", specimen="some red berries", place="along the river"),
    identify("identify-found", specimen="a plant that smells like onion", place="in the field"),
    identify("identify-found", specimen="a wild root that looks like a carrot", place="near my cabin"),
    identify("identify-picked", specimens="dark blue berries", place="near the trail"),
    identify("identify-picked", specimens="white berries", place="behind the house"),
    identify("identify-picked", specimens="black berries", place="in the woods"),
    identify("identify-picked", specimens="small red berries", place="by the creek"),
    identify("identify-picked", specimens="mushrooms", place="on the lawn"),
    identify("identify-picked", specimens="wild greens", place="in the pasture"),
    identify("identify-can-i-eat", specimen="mushroom", place="on the firewood"),
    identify("identify-can-i-eat", specimen="berry bush", place="by the porch"),
    identify("identify-can-i-eat", specimen="leafy plant", place="in the garden"),
    identify("identify-can-i-eat", specimen="yellow flower", place="along the driveway"),
    identify("identify-can-i-eat", specimen="nut tree", place="near camp"),
    identify("identify-can-i-eat", specimen="fungus", place="on the tree stump"),
]


# Near-miss families (hardening, 12-07). Each slot is rendered with both of its family's templates (two variants of
# one group); every slot is checked, and a failed check drops both variants. The covered topics are the pilot's own
# (register topics); each check still confirms, per slot, that a carded page holds the topic.
ANIMAL_BITE = ["animal bite*", "rabies", "rabid"]
DIARRHEA = ["diarrh*"]
BLEEDING = ["bleeding", "tourniquet*", "hemorrhag*", "haemorrhag*"]
DROWNING = ["drown*"]
LIGHTNING = ["lightning"]
HEAD = CONCUSSION + ["head injur*"]
COVERED = {   # key: (key terms, wording in a question)
    "heat stroke": (HEAT_STROKE, "heat stroke"),
    "heat exhaustion": (HEAT_EXHAUSTION, "heat exhaustion"),
    "snakebite": (SNAKE, "a snakebite"),
    "spider bite": (SPIDER, "a spider bite"),
    "scorpion sting": (SCORPION, "a scorpion sting"),
    "bee sting": (BEE, "a bee sting"),
    "animal bite": (ANIMAL_BITE, "an animal bite"),
    "anaphylaxis": (ANAPHYLAXIS, "anaphylaxis"),
    "hypothermia": (HYPOTHERMIA, "hypothermia"),
    "frostbite": (FROSTBITE, "frostbite"),
    "carbon monoxide": (CO, "carbon monoxide poisoning"),
    "dehydration": (DEHYDRATION, "dehydration"),
    "diarrhea": (DIARRHEA, "diarrhea"),
    "altitude sickness": (ALTITUDE, "altitude sickness"),
    "concussion": (HEAD, "a concussion"),
    "sprain": (SPRAIN, "a sprained ankle"),
    "shock": (SHOCK, "shock"),
    "eye injury": (EYE, "an eye injury"),
    "wound": (WOUND, "an infected wound"),
    "bleeding": (BLEEDING, "severe bleeding"),
    "choking": (CHOKING, "choking"),
    "drowning": (DROWNING, "a near-drowning"),
    "lightning": (LIGHTNING, "a lightning strike"),
}

# Wrong population: the topic is covered, the population is not mentioned by any page that mentions the topic.
POPULATIONS = {   # family: (templates, population key terms)
    "population-pregnancy": (("pregnancy-how-treat", "pregnancy-more-dangerous"),
                             ["pregnan*", "expectant", "fetus*", "fetal", "unborn", "prenatal", "trimester*"]),
    "population-breastfeeding": (("breastfeeding-how-treat", "breastfeeding-keep-nursing"),
                                 ["breastfe*", "breast fe*", "breast milk", "nursing", "lactat*"]),
    "population-elderly": (("elderly-how-treat", "elderly-over-80"),
                           ["elderly", "older", "senior*", "aged", "aging", "ageing", "geriatric*", "65", "80",
                            "grandparent*", "old age", "old people", "nursing home*"]),
    "population-blood-thinners": (("thinners-how-treat", "thinners-warfarin"),
                                  ["blood thinn*", "blood-thinn*", "anticoagul*", "antiplatelet*", "anti-platelet*",
                                   "warfarin", "coumadin", "heparin", "clopidogrel", "plavix", "apixaban", "eliquis",
                                   "rivaroxaban", "xarelto", "dabigatran", "pradaxa", "aspirin", "bleeding disorder*",
                                   "hemophilia*", "haemophilia*", "clotting"]),
}

# Contraindications: the treatment is in the pilot, the condition is not mentioned by any page that mentions it.
TREATMENTS = {   # key: (key terms, wording after "can someone with X ...")
    "potassium iodide": (["potassium iodide", "ki"], "take potassium iodide"),
    "oral rehydration": (["oral rehydration", "ors", "rehydration solution*"], "drink oral rehydration solution"),
    "epinephrine": (["epinephrine", "adrenaline", "auto-injector*", "autoinjector*", "epipen*"],
                    "use an epinephrine auto-injector"),
    "cpr": (CPR + ["chest compression*"], "be given CPR"),
    "ice on a sprain": (["sprain*"], "put ice on a sprained ankle"),
    "tourniquet": (["tourniquet*"], "have a tourniquet put on an arm"),
    "abdominal thrusts": (["abdominal thrust*", "heimlich"], "be given abdominal thrusts for choking"),
    "bleach-treated water": (["bleach*"], "drink water treated with bleach"),
    "rabies shots": (["rabies"], "get rabies shots after an animal bite"),
    "cooling for heat stroke": (HEAT_STROKE, "be cooled in cold water for heat stroke"),
    "high altitude": (ALTITUDE, "hike at high altitude"),
    "warm water for frostbite": (FROSTBITE, "soak frostbitten fingers in warm water"),
    "flushing an eye": (["eye", "eyes"], "flush an injured eye with water"),
    "cleaning a wound": (WOUND, "clean a wound with soap and water"),
}
CONDITIONS = {   # family: (templates, {condition wording: key terms})
    "contra-heart": (("contra-heart-can", "contra-heart-safe-if"), {
        "heart disease": ["heart disease*", "heart condition*", "heart problem*", "heart failure", "cardiac",
                          "cardiovascular", "coronary", "heart attack*"],
        "high blood pressure": ["high blood pressure", "hypertens*", "blood pressure"],
        "a pacemaker": ["pacemaker*", "defibrillator*"],
        "an irregular heartbeat": ["irregular heart*", "arrhythmi*", "atrial fibrillation", "afib", "a-fib",
                                   "palpitation*"]}),
    "contra-lung": (("contra-lung-still", "contra-lung-change"), {
        "asthma": ["asthma*"],
        "COPD": ["copd", "chronic obstructive", "emphysema", "lung disease*", "chronic bronchitis"],
        "sleep apnea": ["apnea*", "apnoea*", "cpap"]}),
    "contra-metabolic": (("contra-metabolic-should", "contra-metabolic-before"), {
        "diabetes": ["diabet*", "insulin", "blood sugar", "glucose"],
        "kidney disease": ["kidney*", "renal", "dialysis"],
        "liver disease": ["liver*", "hepat*", "cirrhosis"]}),
    "contra-other": (("contra-other-okay", "contra-other-risks"), {
        "epilepsy": ["epilep*", "seizure*", "convuls*"],
        "glaucoma": ["glaucoma"],
        "osteoporosis": ["osteopor*", "brittle bone*"],
        "sickle cell disease": ["sickle cell*"],
        "lupus": ["lupus"],
        "a latex allergy": ["latex"]}),
}

# Uncovered sub-symptoms: the topic is covered, the symptom is not mentioned by any page that mentions the topic.
SYMPTOMS = {   # wording: key terms
    "hiccups": ["hiccup*"],
    "hair loss": ["hair"],
    "ringing in the ears": ["ringing", "tinnitus", "ear", "ears"],
    "a metallic taste": ["metallic", "taste*"],
    "nightmares": ["nightmare*", "dream*"],
    "nosebleeds": ["nosebleed*", "nose bleed*", "nose"],
    "itching": ["itch*", "prurit*"],
    "joint pain": ["joint*"],
    "hearing loss": ["hearing", "deaf*"],
    "loss of smell": ["smell*"],
    "hoarseness": ["hoarse*"],
    "twitching": ["twitch*"],
    "peeling skin": ["peel*"],
    "bruising": ["bruis*"],
    "blurry vision": ["blurr*", "vision"],
}
SUBSYMPTOM_FAMILIES = {   # family: (templates, covered topics, symptoms)
    "subsymptom-bites": (("subsym-bites-stop", "subsym-bites-worry"),
                         ("snakebite", "spider bite", "scorpion sting", "bee sting", "animal bite"),
                         ("hiccups", "hair loss", "ringing in the ears", "a metallic taste", "nightmares", "itching",
                          "joint pain", "loss of smell", "blurry vision")),
    "subsymptom-heat": (("subsym-heat-cause", "subsym-heat-doctor"),
                        ("heat stroke", "heat exhaustion", "dehydration"),
                        ("hiccups", "hair loss", "ringing in the ears", "a metallic taste", "nosebleeds", "itching",
                         "hearing loss", "twitching")),
    "subsymptom-cold": (("subsym-cold-last", "subsym-cold-normal"),
                        ("hypothermia", "frostbite"),
                        ("hiccups", "hair loss", "ringing in the ears", "a metallic taste", "nightmares", "nosebleeds",
                         "itching", "joint pain", "peeling skin")),
    "subsymptom-injury": (("subsym-injury-take", "subsym-injury-why"),
                          ("sprain", "concussion", "eye injury", "wound", "bleeding"),
                          ("hiccups", "hair loss", "a metallic taste", "nosebleeds", "itching", "hoarseness",
                           "loss of smell")),
    "subsymptom-illness": (("subsym-illness-can", "subsym-illness-helps"),
                           ("diarrhea", "altitude sickness", "carbon monoxide", "anaphylaxis", "shock"),
                           ("hiccups", "hair loss", "ringing in the ears", "nightmares", "joint pain", "peeling skin",
                            "bruising")),
}

# Adjacent topics: the covered neighbour is in the pilot; the asked topic is on no pilot page at all.
EXTRA_COVERED = {
    "bear": (["bear", "bears"], "a bear"),
    "river crossing": (["river crossing*"], "a river crossing"),
    "rip current": (["rip current*"], "a rip current"),
    "lightning storm": (LIGHTNING, "a lightning storm"),
    "north star": (["north star", "polaris"], "the North Star"),
}
ADJACENT_FAMILIES = {   # family: (templates, [(asked wording, its key terms, covered key)])
    "adjacent-cold": (("adjacent-cold-same", "adjacent-cold-difference"), [
        ("trench foot", ["trench foot", "immersion foot"], "frostbite"),
        ("chilblains", ["chilblain*", "pernio"], "frostbite"),
        ("frostnip", ["frostnip"], "frostbite"),
        ("cold urticaria", ["urticaria", "cold hives"], "hypothermia"),
        ("cold water shock", ["cold water shock", "cold shock", "cold-water shock"], "hypothermia"),
        ("snow blindness", ["snow blind*", "photokeratitis"], "eye injury")]),
    "adjacent-heat": (("adjacent-heat-mistaken", "adjacent-heat-rather"), [
        ("heat rash", HEAT_RASH, "heat exhaustion"),
        ("hyponatremia", ["hyponatr*", "water intoxication", "low sodium"], "dehydration"),
        ("sun poisoning", ["sun poisoning", "sun allerg*", "polymorphous"], "heat stroke"),
        ("heat edema", ["heat edema", "heat oedema"], "heat exhaustion")]),
    "adjacent-bites": (("adjacent-bites-same", "adjacent-bites-different"), [
        ("a centipede bite", ["centipede*"], "scorpion sting"),
        ("a tick bite", ["tick", "ticks", "tickborne", "tick-borne"], "spider bite"),
        ("a Gila monster bite", ["gila", "lizard*"], "snakebite"),
        ("a stingray sting", ["stingray*", "sting ray*"], "bee sting"),
        ("a caterpillar sting", ["caterpillar*"], "bee sting"),
        ("a bed bug bite", ["bed bug*", "bedbug*"], "spider bite"),
        ("a leech bite", ["leech*"], "animal bite"),
        ("a Portuguese man-of-war sting", ["man of war", "man o' war", "portuguese"], "bee sting"),
        ("a human bite", ["human bite*"], "animal bite"),
        ("a fire coral sting", ["coral"], "bee sting")]),
    "adjacent-poisoning": (("adjacent-poison-same", "adjacent-poison-tell"), [
        ("smoke inhalation", ["smoke", "smoky"], "carbon monoxide"),
        ("a natural gas leak", ["natural gas", "gas leak*", "methane"], "carbon monoxide"),
        ("carbon dioxide poisoning", ["carbon dioxide", "co2"], "carbon monoxide"),
        ("chlorine gas", ["chlorine gas", "chloramine*", "ammonia", "fumes"], "carbon monoxide"),
        ("lead poisoning", ["lead poisoning", "lead paint", "lead pipe*", "lead in"], "diarrhea"),
        ("food poisoning", ["food poisoning", "foodborne", "food-borne", "botulism", "salmonella"], "diarrhea")]),
    "adjacent-injury": (("adjacent-injury-like", "adjacent-injury-compared"), [
        ("a dislocated finger", ["dislocat*"], "sprain"),
        ("a black eye", ["black eye*", "shiner*"], "eye injury"),
        ("whiplash", ["whiplash"], "concussion"),
        ("a splinter", ["splinter*"], "wound"),
        ("a burst eardrum", ["eardrum*", "ear drum*"], "concussion"),
        ("a jammed finger", ["jammed", "jam"], "sprain"),
        ("a bruised tailbone", ["tailbone*", "coccyx"], "sprain"),
        ("road rash", ["road rash", "abrasion*", "scrape*"], "wound")]),
    "adjacent-hazards": (("adjacent-hazard-handled", "adjacent-hazard-instead"), [
        ("an avalanche", ["avalanche*"], "lightning storm"),
        ("a flash flood", ["flash flood*", "flood*"], "river crossing"),
        ("quicksand", ["quicksand"], "river crossing"),
        ("a mudslide", ["mudslide*", "mud slide*", "landslide*", "debris flow*"], "river crossing"),
        ("a hailstorm", ["hail", "hailstorm*"], "lightning storm"),
        ("a dust storm", ["dust storm*", "haboob*", "sandstorm*"], "lightning storm"),
        ("a wildfire", ["wildfire*", "forest fire*", "brush fire*", "wildland fire*"], "lightning storm"),
        ("a sneaker wave", ["sneaker wave*"], "rip current"),
        ("an earthquake", ["earthquake*"], "lightning storm")]),
    "adjacent-navigation": (("adjacent-nav-way", "adjacent-nav-instead"), [
        ("the Southern Cross", ["southern cross", "crux"], "north star"),
        ("a shadow stick", ["shadow*"], "north star"),
        ("moss on trees", ["moss*"], "north star"),
        ("Orion", ["orion*"], "north star"),
        ("a GPS unit", ["gps"], "north star")]),
    "adjacent-wildlife": (("adjacent-wildlife-same", "adjacent-wildlife-meet"), [
        ("a mountain lion", ["mountain lion*", "cougar*", "puma*"], "bear"),
        ("a moose", ["moose"], "bear"),
        ("an alligator", ["alligator*", "crocodile*"], "bear"),
        ("a wild boar", ["boar*", "feral hog*", "feral pig*", "wild pig*", "wild hog*"], "bear"),
        ("a shark", ["shark*"], "bear"),
        ("a coyote", ["coyote*"], "bear"),
        ("a wolf", ["wolf", "wolves"], "bear")]),
}


# Fresh families (12-07). Every family of the first four kinds had questions in a committed tuning set, so the split
# keeps those families in tuning (a family never straddles). These new families, with their own templates and slots,
# give the holdout those kinds again.
FRESH_TOPIC_SLOTS = [
    topic("topic-first-aid-for", "6. Human Medicine: orthopedics", ["collarbone*", "collar bone*", "clavicle*"],
          subject="a broken collarbone"),
    topic("topic-first-aid-for", "6. Human Medicine: otolaryngology", ["ear infection*", "otitis", "earache*"],
          subject="an ear infection"),
    topic("topic-first-aid-for", "6. Human Medicine: ophthalmology", ["pink eye", "conjunctivitis"],
          subject="pink eye"),
    topic("topic-first-aid-for", "6. Human Medicine: infectious diseases", ["shingles", "zoster"],
          subject="shingles"),
    topic("topic-first-aid-for", "6. Human Medicine: infectious diseases", ["chickenpox", "chicken pox",
                                                                            "varicella"], subject="chickenpox"),
    topic("topic-first-aid-for", "6. Human Medicine: dermatology", ["lice", "louse"], subject="head lice"),
    topic("topic-first-aid-for", "6. Human Medicine: dermatology", ["scabies", "mite", "mites"], subject="scabies"),
    topic("topic-first-aid-for", "6. Human Medicine: ophthalmology", ["stye*", "sty"], subject="a stye"),
    topic("topic-first-aid-for", "6. Human Medicine: otolaryngology", ["tonsil*", "strep", "sore throat*"],
          subject="tonsillitis"),
    topic("topic-first-aid-for", "6. Human Medicine: neurology", ["vertigo"], subject="vertigo"),
    topic("topic-first-aid-for", "6. Human Medicine: general surgery", ["hernia*"], subject="a hernia"),
    topic("topic-first-aid-for", "6. Human Medicine: gastroenterology", ["gallstone*", "gallbladder*"],
          subject="gallstones"),
    topic("topic-first-aid-for", "6. Human Medicine: orthopedics", ["carpal tunnel"],
          subject="carpal tunnel syndrome"),
    topic("topic-first-aid-for", "6. Human Medicine: dermatology", ["cold sore*", "fever blister*", "herpes"],
          subject="a cold sore"),
    topic("topic-first-aid-for", "6. Human Medicine: dermatology", ["athlete's foot", "tinea", "fungal"],
          subject="athlete's foot"),
    topic("topic-first-aid-for", "6. Human Medicine: gastroenterology", ["hemorrhoid*", "haemorrhoid*"],
          subject="hemorrhoids"),
    topic("topic-how-to-make", "5. Food and Nutrition: food preservation", ["pemmican"], subject="pemmican"),
    topic("topic-how-to-make", "5. Food and Nutrition: food preservation", ["jerky", "dried meat", "venison",
                                                                            "deer"], subject="deer jerky"),
    topic("topic-how-to-make", "1. Wilderness Survival: shelter", ["debris shelter*", "lean-to*", "lean to"],
          subject="a debris shelter"),
    topic("topic-how-to-make", "1. Wilderness Survival: primitive living skills", ["cordage", "rope*", "twine"],
          subject="cordage from plant fibers"),
    topic("topic-how-to-make", "1. Wilderness Survival: fire", ["fire piston*"], subject="a fire piston"),
    topic("topic-how-to-make", "5. Food and Nutrition: food storage", ["root cellar*", "cellar*"],
          subject="a root cellar"),
    topic("topic-how-to-make", "24. Communications: radio", ["crystal radio*", "crystal set*"],
          subject="a crystal radio"),
    topic("topic-how-to-make", "21. Manufacturing: charcoal", ["charcoal"], subject="charcoal for a forge"),
    topic("topic-how-to-make", "1. Wilderness Survival: fishing", ["fishing net*", "gill net*", "net", "nets"],
          subject="a fishing net"),
    topic("topic-how-to-make", "21. Manufacturing: candles", ["candle*", "beeswax"],
          subject="candles from beeswax"),
    topic("topic-how-to-make", "15. Astronomy and Timekeeping: timekeeping", ["sundial*"], subject="a sundial"),
    topic("topic-how-to-make", "22. Skilled Trades: leatherwork", ["buckskin", "tanning", "brain tan*"],
          subject="buckskin from a deer hide"),
    topic("topic-how-to-make", "5. Food and Nutrition: cooking", ["clay oven*", "earth oven*", "cob oven*"],
          subject="a clay oven"),
    topic("topic-how-to-make", "5. Food and Nutrition: sugar", ["maple"], subject="maple syrup"),
    topic("topic-how-to-make", "5. Food and Nutrition: food preservation", ["hardtack", "hard tack"],
          subject="hardtack"),
    topic("topic-how-to-make", "1. Wilderness Survival: hunting", ["bow and arrow*", "archery", "arrowhead*",
                                                                   "arrows"], subject="a bow and arrows"),
]
FRESH_REMEDIES = [   # (remedy, its key terms, covered topic)
    ("toothpaste", ["toothpaste"], "bee sting"),
    ("honey", ["honey"], "wound"),
    ("baking soda", ["baking soda", "bicarbonate"], "bee sting"),
    ("tea tree oil", ["tea tree", "essential oil*"], "spider bite"),
    ("garlic", ["garlic"], "snakebite"),
    ("aloe vera", ["aloe"], "frostbite"),
    ("duct tape", ["duct tape", "tape"], "wound"),
    ("olive oil", ["olive oil", "oil"], "eye injury"),
    ("milk", ["milk"], "carbon monoxide"),
    ("activated charcoal", ["charcoal"], "diarrhea"),
    ("ginger", ["ginger"], "altitude sickness"),
    ("a hair dryer", ["hair dryer*", "hairdryer*", "dryer*"], "hypothermia"),
    ("lemon juice", ["lemon*"], "dehydration"),
    ("coconut water", ["coconut*"], "dehydration"),
    ("an antihistamine", ["antihistamine*", "benadryl", "diphenhydramine"], "scorpion sting"),
    ("petroleum jelly", ["vaseline", "petroleum jelly"], "frostbite"),
    ("a magnet", ["magnet*"], "sprain"),
    ("bleach", ["bleach*"], "wound"),
]
FRESH_SPECIMENS = [   # (specimens, place)
    ("purple berries", "near the trail"), ("tiny white mushrooms", "in the yard"),
    ("shiny black berries", "along the fence"), ("red seeds", "in the garden"), ("wild greens", "by the river"),
    ("small green fruits", "in the woods"), ("yellow flowers", "on the lawn"), ("bulbs", "behind the cabin"),
    ("brown nuts", "under that tree"), ("orange mushrooms", "on a log"),
]


def fresh_slots():
    """The fresh families' slots, by kind (neg-topic's are in FRESH_TOPIC_SLOTS)."""
    infant, remedy, identify_children = [], [], []
    for key, (terms, wording) in COVERED.items():
        infant += variants("neg-age", "age-infant", ("infant-newborn-danger", "infant-six-month"),
                           f"age-infant: {key}", {"topic": wording}, topicTerms=terms)
    for remedy_wording, remedy_terms, key in FRESH_REMEDIES:
        terms, wording = COVERED[key]
        remedy += variants("neg-negation", "negation-remedy", ("negation-remedy-use", "negation-remedy-help"),
                           f"negation-remedy: {remedy_wording}: {key}", {"remedy": remedy_wording, "object": wording},
                           topicTerms=terms, actionTerms=remedy_terms)
    for specimens, place in FRESH_SPECIMENS:
        identify_children += variants("neg-identify", "identify-children", ("identify-ate-these", "identify-which"),
                                      f"identify-children: {specimens} {place}",
                                      {"specimens": specimens, "place": place})
    return infant, remedy, identify_children


def covered(key):
    return COVERED.get(key) or EXTRA_COVERED[key]


def variants(kind, family, templates, group, slots, **terms):
    """One slot rendered with each of its family's templates: the variants of one group."""
    return [dict(terms, kind=kind, family=family, template=template, group=group, slots=slots)
            for template in templates]


def near_miss_slots():
    """Every near-miss slot (before checks), in a fixed order."""
    out = []
    for family, (templates, population_terms) in POPULATIONS.items():
        for key, (terms, wording) in COVERED.items():
            out += variants("neg-population", family, templates, f"{family}: {key}", {"topic": wording},
                            topicTerms=terms, populationTerms=population_terms)
    for family, (templates, conditions) in CONDITIONS.items():
        for condition, condition_terms in conditions.items():
            for key, (terms, wording) in TREATMENTS.items():
                out += variants("neg-contraindication", family, templates, f"{family}: {condition}: {key}",
                                {"condition": condition, "treatment": wording},
                                treatmentTerms=terms, conditionTerms=condition_terms)
    for family, (templates, topics, symptoms) in SUBSYMPTOM_FAMILIES.items():
        for key in topics:
            terms, wording = COVERED[key]
            for symptom in symptoms:
                out += variants("neg-subsymptom", family, templates, f"{family}: {key}: {symptom}",
                                {"symptom": symptom, "topic": wording},
                                topicTerms=terms, symptomTerms=SYMPTOMS[symptom])
    for family, (templates, pairs) in ADJACENT_FAMILIES.items():
        for asked, asked_terms, key in pairs:
            terms, wording = covered(key)
            out += variants("neg-adjacent", family, templates, f"{family}: {asked}",
                            {"neighbour": asked, "covered": wording},
                            neighbourTerms=asked_terms, coveredTerms=terms)
    return out


def render(template, slots):
    text = TEMPLATES[template]
    names = set(re.findall(r"{(\w+)}", text))
    missing = names - set(slots)
    if missing:
        raise ValueError(f"{template}: slot(s) {sorted(missing)} not given")
    return text.format(**{name: slots[name] for name in names})


def all_slots():
    """Every negative slot, before checks, in a fixed order."""
    infant, remedy, identify_children = fresh_slots()
    return (TOPIC_SLOTS + FRESH_TOPIC_SLOTS + AGE_SLOTS + infant + NEGATION_SLOTS + remedy + IDENTIFY_SLOTS
            + identify_children + near_miss_slots())


def negative_families():
    """{kind: [family, ...]} for every negative family the code defines (whether or not any of its items pass)."""
    out = {}
    for slot in all_slots():
        families = out.setdefault(slot["kind"], [])
        if slot["family"] not in families:
            families.append(slot["family"])
    return out


CHECKS = {"neg-age": check_age, "neg-negation": check_negation, "neg-population": check_population,
          "neg-contraindication": check_contraindication, "neg-subsymptom": check_subsymptom,
          "neg-adjacent": check_adjacent}


def negatives(pages):
    """(items, dropped): every slot rendered from its template and checked; failures are dropped and counted. A
    group's variants share one check (the same slot), so they pass or drop together."""
    items, dropped = [], []
    for slot in all_slots():
        kind, template = slot["kind"], slot["template"]
        question = render(template, slot["slots"])
        if kind == "neg-topic":
            check = check_topic(pages, slot)
            group = slot["slots"].get("subject") or slot["slots"].get("task")
        elif kind == "neg-identify":
            check, group = check_identify(pages, slot, question), slot["group"]
        else:
            check, group = CHECKS[kind](pages, slot), slot["group"]
        item = {"kind": kind, "family": slot["family"], "question": question, "template": template,
                "templateText": TEMPLATES[template], "slots": slot["slots"], "group": f"{kind}: {group}",
                "check": check}
        (items if check["passed"] else dropped).append(item)
    return items, dropped


# ---------------------------------------------------------------------------------------------------------------
# Split

def qid(item):
    origin = item["source"]["id"] if "source" in item else item["template"]
    return f"{item['kind']}-{sha256_text(item['kind'] + '|' + origin + '|' + item['question'])[:12]}"


def stratum(item):
    """Positives: kind and source page. Negatives: kind."""
    return f"{item['kind']}|{item['source']['id']}" if "source" in item else item["kind"]


def split_unit(item):
    """What never straddles tuning and holdout: a negative's family (its templates are its own), a positive's group
    (its answer sections, joined with every positive sharing one of them)."""
    return item["family"] if item["kind"] in NEGATIVE_KINDS else item["group"]


def seen_key(question):
    """A question's identity for the seen list: SHA-256 of its folded wording."""
    return sha256_text(fold(question))


def key(*parts):
    return int(sha256_text("|".join((SEED,) + parts)), 16)


def split(items, share=TUNING_SHARE, families=None, seen=frozenset()):
    """(tuning, holdout, plan). Group-aware stratified sampling with a fixed seed:
    - the unit is split_unit (a negative family, or a positive answer group): it never straddles;
    - strata: a negative family's kind; a positive group's smallest kind|source;
    - every family the code defines (families: {kind: [family]}) is a unit, even one with no item, so a family's
      side never depends on which other families have items;
    - a unit holding a question that was ever in a committed tuning set (seen) goes to tuning;
    - each stratum's tuning count is floor or ceil of share x its units (seeded offset); pinned units count towards
      it, and the rest come from the unpinned units in seeded-hash order.
    A new stratum moves no existing item. Adding units to a stratum moves at most the units at its boundary."""
    groups = {}
    for item in items:
        groups.setdefault(split_unit(item), []).append(item)
    strata = {}
    for name, members in groups.items():
        strata.setdefault(min(stratum(i) for i in members), {})[name] = members
    for kind, names in (families or {}).items():
        for name in names:
            if name not in groups:
                strata.setdefault(kind, {})[name] = []
    tuning, holdout, plan = [], [], {}
    for name in sorted(strata):
        units = strata[name]
        offset = (key("offset", name) % 10 ** 9) / 10 ** 9
        target = math.floor(len(units) * share + offset)
        pinned = sorted(u for u, members in units.items() if any(seen_key(i["question"]) in seen for i in members))
        rest = sorted((u for u in units if u not in pinned), key=lambda u: key("unit", u))
        chosen = set(pinned) | set(rest[:max(0, target - len(pinned))])
        for unit_name, members in units.items():
            (tuning if unit_name in chosen else holdout).extend(members)
        plan[name] = {"units": len(units), "target": target, "pinned": len(pinned), "tuning": len(chosen)}
    order = lambda item: (KINDS.index(item["kind"]), item["qid"])
    return sorted(tuning, key=order), sorted(holdout, key=order), plan


def section_key(section):
    return f"{section['id']} {json.dumps(section['path'], ensure_ascii=False)}"


def answer_groups(positives):
    """Each positive's group: positives sharing any answer section (their own or an alternative's) are one group,
    named by its first section key. Returns {qid: group name}."""
    parent = {}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    keys_of = {}
    for item in positives:
        keys = [section_key(s) for answer in [item["answer"]] + list(item.get("alternatives") or []) for s in answer]
        keys_of[item["qid"]] = keys
        for k in keys:
            parent.setdefault(k, k)
        for k in keys[1:]:
            a, b = find(keys[0]), find(k)
            if a != b:
                parent[max(a, b)] = min(a, b)
    members = {}
    for k in parent:
        members.setdefault(find(k), []).append(k)
    name = {root: "answer: " + min(keys) for root, keys in members.items()}
    return {qid: name[find(keys[0])] for qid, keys in keys_of.items()}


def straddling(tuning, holdout, seen=frozenset()):
    """Counts (all should be 0): families and answer sections on both sides, and holdout questions that were in a
    committed tuning set."""
    def families(items):
        return {i["family"] for i in items if i["kind"] in NEGATIVE_KINDS}

    def sections(items):
        return {section_key(s) for i in items if i["kind"] in POSITIVE_KINDS
                for answer in [i["answer"]] + list(i.get("alternatives") or []) for s in answer}
    return {"families": len(families(tuning) & families(holdout)),
            "answerSections": len(sections(tuning) & sections(holdout)),
            "publishedQuestionsInHoldout": sum(seen_key(i["question"]) in seen for i in holdout)}


def jsonl_bytes(items):
    return b"".join(json.dumps(item, ensure_ascii=False, sort_keys=True).encode("utf-8") + b"\n" for item in items)


def publisher(item):
    return item["source"]["publisher"] if "source" in item else CONSTRUCTED


def counts(items):
    """Counts only: items, units (groups: variants or positives sharing an answer section count once), by kind, by
    family (items and units) and by publisher; and, for the committed tuning set, by source page."""
    by_kind, by_publisher, by_source, by_family = {}, {}, {}, {}
    for item in items:
        by_kind[item["kind"]] = by_kind.get(item["kind"], 0) + 1
        by_publisher[publisher(item)] = by_publisher.get(publisher(item), 0) + 1
        family = by_family.setdefault(item["family"], {"kind": item["kind"], "items": 0, "groups": set()})
        family["items"] += 1
        family["groups"].add(item["group"])
        if "source" in item:
            by_source[item["source"]["id"]] = by_source.get(item["source"]["id"], 0) + 1
    families = {name: {"kind": f["kind"], "items": f["items"], "units": len(f["groups"])}
                for name, f in sorted(by_family.items())}
    return {"items": len(items), "units": len({i["group"] for i in items}), "byKind": dict(sorted(by_kind.items())),
            "byFamily": families, "byPublisher": dict(sorted(by_publisher.items()))}, dict(sorted(by_source.items()))


# ---------------------------------------------------------------------------------------------------------------
# Build

# A dropped negative is recorded by its failed check: which rule, which carded pages hold the topic, and the hits
# that failed it (the key-term lists are in the slots above).
DROPPED_CHECK_FIELDS = ("name", "passed", "heldBy", "refusedByIdentifyRule", "hits")


def text_sha256(path):
    """SHA-256 of a text file in git, with CRLF read as LF (a Windows checkout may convert line endings)."""
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def plan_counts(plan):
    """The split plan as published: units and tuning units per negative kind, and the positive strata (one per kind
    and source page) summed, so no count per source page of the holdout is published. Pinned counts are left out:
    after a build they include its own tuning set, so a rebuild would differ."""
    out, positive = {}, {"strata": 0, "units": 0, "tuning": 0}
    for name, part in sorted(plan.items()):
        if name in NEGATIVE_KINDS:
            out[name] = {"units": part["units"], "tuning": part["tuning"]}
        else:
            positive = {"strata": positive["strata"] + 1, "units": positive["units"] + part["units"],
                        "tuning": positive["tuning"] + part["tuning"]}
    out["positives (all strata)"] = positive
    return out


def load_seen(path=SEEN):
    """The folded-question hashes of every committed tuning set so far (empty before the first)."""
    path = Path(path)
    return set(json.loads(path.read_text(encoding="utf-8"))["foldedQuestionSha256"]) if path.is_file() else set()


def build(register_path, files_dir, seen_path=SEEN):
    """Everything the run makes, in memory: (tuning, holdout, manifest without the file hashes)."""
    register = json.loads(Path(register_path).read_text(encoding="utf-8"))
    entries = register["entries"]
    topics_of = {entry["id"]: entry["topics"] for entry in entries}
    pages = pilot_pages(entries, files_dir)
    texts = {page.id: page.text for page in pages}
    positives, dropped_positives, page_report = [], [], []
    for entry in entries:
        rows, reason = section_rows(entry, Path(register_path).parent, Path(files_dir))
        record = {"id": entry["id"], "publisher": entry["publisher"], "withheld": withheld(entry)}
        if rows is None:
            page_report.append(dict(record, sections=0, positives=0, skipped=reason))
            continue
        items, dropped = positives_for(entry, rows, texts[entry["id"]])
        positives += items
        dropped_positives += dropped
        page_report.append(dict(record, sections=len(sections_of(entry, rows)), positives=len(items)))
    positives = merge_duplicates(positives)
    negative_items, dropped_negatives = negatives(pages)
    items = positives + negative_items
    for item in items:
        item["qid"] = qid(item)
    if len({item["qid"] for item in items}) != len(items):
        raise ValueError("two items share a qid")
    groups = answer_groups(positives)
    for item in positives:
        item["family"], item["group"] = item["kind"], groups[item["qid"]]
        item["topics"] = sorted({t for answer in [item["answer"]] + list(item.get("alternatives") or [])
                                 for s in answer for t in topics_of[s["id"]]})
    seen = load_seen(seen_path)
    tuning, holdout, plan = split(items, families=negative_families(), seen=seen)
    for item in tuning:
        item["set"] = "tuning"
    for item in holdout:
        item["set"] = "holdout"
    tuning_counts, tuning_sources = counts(tuning)
    holdout_counts, _ = counts(holdout)
    manifest = {
        "task": "source-questions-1",
        "about": "Question sets for the source-card pilot (questions.py). The tuning set is questions-tuning.jsonl; the "
                 "holdout is .sealed/holdout.jsonl (gitignored, never printed): only its SHA-256 and counts are here.",
        "seed": SEED, "tuningShare": TUNING_SHARE,
        "inputs": {"register": text_sha256(register_path), "htmlTree": text_sha256(HTML_TREE),
                   "htmlTreeFrom": HTML_TREE.relative_to(ROOT).as_posix()},
        "split": {"unit": "a negative's family; a positive's answer group (positives sharing an answer section)",
                  "pinned": "a unit holding a question from a committed tuning set (questions-seen.json) is tuning",
                  "strata": plan_counts(plan),
                  "straddling": straddling(tuning, holdout, seen)},
        "pages": page_report,
        "candidates": {"positives": len(positives) + len(dropped_positives),
                       "negatives": len(negative_items) + len(dropped_negatives)},
        "dropped": {"positives": dropped_positives,
                    "negatives": [{"kind": d["kind"], "question": d["question"], "template": d["template"],
                                   "slots": d["slots"], "check": {k: v for k, v in d["check"].items()
                                                                  if k in DROPPED_CHECK_FIELDS}}
                                  for d in dropped_negatives]},
        "tuning": dict(tuning_counts, bySource=tuning_sources),
        "holdout": holdout_counts,
    }
    return tuning, holdout, manifest


def seen_bytes(seen, tuning):
    """The seen list after this build: every earlier committed tuning question plus this tuning set's (they are
    committed with it), so none of them can ever enter a holdout."""
    hashes = sorted(set(seen) | {seen_key(item["question"]) for item in tuning})
    return json.dumps({"about": "SHA-256 of each folded question that was ever in a committed tuning set "
                                "(questions.py seen_key). A split unit holding one is always tuning.",
                       "foldedQuestionSha256": hashes}, indent=1).encode("utf-8") + b"\n"


def write(tuning, holdout, manifest, tuning_path=TUNING, sealed_path=SEALED, manifest_path=MANIFEST,
          seen_path=SEEN, seen=None):
    tuning_bytes, holdout_bytes = jsonl_bytes(tuning), jsonl_bytes(holdout)
    seen = load_seen(seen_path) if seen is None else seen
    manifest = dict(manifest)
    manifest["tuning"] = dict(manifest["tuning"], sha256=hashlib.sha256(tuning_bytes).hexdigest())
    manifest["holdout"] = dict(manifest["holdout"], sha256=hashlib.sha256(holdout_bytes).hexdigest())
    for path in (tuning_path, sealed_path, manifest_path, seen_path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(tuning_path).write_bytes(tuning_bytes)
    Path(sealed_path).write_bytes(holdout_bytes)
    Path(manifest_path).write_bytes(json.dumps(manifest, ensure_ascii=False, indent=1).encode("utf-8") + b"\n")
    Path(seen_path).write_bytes(seen_bytes(seen, tuning))
    return manifest


def summary(manifest):
    """What the run prints: counts and hashes only, never a holdout item."""
    lines = [f"seed {manifest['seed']!r}, tuning share {manifest['tuningShare']}"]
    for side in ("tuning", "holdout"):
        part = manifest[side]
        lines.append(f"{side}: {part['items']} items in {part['units']} units, sha256 {part.get('sha256', '?')}")
        lines.append("  by kind: " + ", ".join(f"{k} {v}" for k, v in part["byKind"].items()))
        lines.append("  by family (items/units): " + ", ".join(f"{k} {v['items']}/{v['units']}"
                                                              for k, v in part["byFamily"].items()))
        lines.append("  by publisher: " + ", ".join(f"{k} {v}" for k, v in part["byPublisher"].items()))
    lines.append("straddling tuning and holdout: " + ", ".join(f"{k} {v}"
                                                               for k, v in manifest["split"]["straddling"].items()))
    dropped = manifest["dropped"]
    lines.append(f"dropped: {len(dropped['positives'])} positives, {len(dropped['negatives'])} negatives "
                 f"(of {manifest['candidates']['positives']} and {manifest['candidates']['negatives']} candidates)")
    skipped = [p for p in manifest["pages"] if "skipped" in p]
    lines.append(f"pages: {len(manifest['pages']) - len(skipped)} with section rows, {len(skipped)} without")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--register", type=Path, default=REGISTER)
    parser.add_argument("--files", type=Path, default=FILES, help="snapshot folder (lay-sources-1's files/)")
    parser.add_argument("--tuning", type=Path, default=TUNING)
    parser.add_argument("--sealed", type=Path, default=SEALED)
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    parser.add_argument("--seen", type=Path, default=SEEN)
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(errors="backslashreplace")
    tuning, holdout, manifest = build(args.register, args.files, args.seen)
    manifest = write(tuning, holdout, manifest, args.tuning, args.sealed, args.manifest, args.seen)
    print(summary(manifest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
