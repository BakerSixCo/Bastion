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
All 50 pilot pages are checked, withheld ones too, so a withheld page that covers a topic also drops the negative.
A negative that fails its check is dropped and counted (manifest "dropped").

Split: a fixed seed; about 30% tuning (committed, questions-tuning.jsonl) and 70% holdout (.sealed/holdout.jsonl,
gitignored), stratified by kind and source (positives: kind and register entry; negatives: kind, with every variant
of one slot topic on the same side). The holdout is never printed; questions-manifest.json records only its SHA-256
and its counts by kind and by publisher.

Section rows come from tools/library/html_tree.py. Until html-tree-1 merges, --html-tree names a folder holding a copy
of html_tree.py and pack.py (outside git); after the merge, the default (tools/library) needs no argument.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass, field
import hashlib
from html.parser import HTMLParser
import importlib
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
SEALED = HERE / ".sealed" / "holdout.jsonl"
HTML_TREE_HOME = ROOT / "tools" / "library"

SEED = "source-questions-1 2026-12-07"
TUNING_SHARE = 0.3
NOT_CARDED = "Not carded:"
CONSTRUCTED = "(constructed negative)"
POSITIVE_KINDS = ("faq", "heading")
NEGATIVE_KINDS = ("neg-topic", "neg-age", "neg-negation", "neg-identify")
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

def html_tree_module(folder=None):
    """html_tree (task html-tree-1). After the merge it is tools/library/html_tree.py; until then `folder` is a copy."""
    home = str(Path(folder).resolve()) if folder else str(HTML_TREE_HOME)
    if home not in sys.path:
        sys.path.insert(0, home)
    return importlib.import_module("html_tree")


def section_rows(tree, entry, register_dir, files_dir):
    """(rows, reason): html_tree's rows for one register entry, or None and why there are none."""
    if entry.get("format") != "html":
        return None, "not HTML: PDF section rows come from the Docling route, not built for the pilot"
    result, rows = tree.page(entry, register_dir, files_dir)
    if not rows:
        return None, "html_tree: " + str(result.get("reason") or "no rows")
    return rows, None


def sections_of(entry, rows):
    """Every section (a heading path with rows) of a page, as labels, in reading order."""
    seen = {}
    for row in rows:
        seen.setdefault(tuple(row["path"]), None)
    return [label(entry, path) for path in seen]


def section_universe(register_path=REGISTER, files_dir=FILES, html_tree_dir=None):
    """Every section a card could come from: html_tree's sections of each carded (not withheld) page, each with its
    register title. Pages without section rows give none."""
    register = json.loads(Path(register_path).read_text(encoding="utf-8"))
    tree = html_tree_module(html_tree_dir)
    out = []
    for entry in register["entries"]:
        if withheld(entry):
            continue
        rows, _ = section_rows(tree, entry, Path(register_path).parent, Path(files_dir))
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

    def __post_init__(self):
        self.text = fold(self.text)
        self.folded_headings = [fold(h) for h in [self.title] + list(self.headings)]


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

def term_pattern(term):
    """A key term as a whole-word pattern on folded text: spaces also match hyphens, a trailing * any word ending."""
    term = fold(term)
    star = term.endswith("*")
    body = r"[\s-]+".join(re.escape(part) for part in term.rstrip("*").split())
    return re.compile(r"(?<!\w)" + body + (r"\w*" if star else "") + r"(?!\w)")


def find_terms(terms, text):
    return sorted({t for t in terms if term_pattern(t).search(text)})


def hits_in(pages, terms, layers):
    """[{id, layer, terms}] for every page and layer ("headings" = title and h1-h6, "text") holding a key term."""
    out = []
    for page in pages:
        for layer in layers:
            source = " | ".join(page.folded_headings) if layer == "headings" else page.text
            found = find_terms(terms, source)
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


def topic_pages(pages, terms):
    held = [p.id for p in pages if not p.withheld and find_terms(terms, " | ".join(p.folded_headings))]
    mentioning = [p for p in pages if find_terms(terms, " | ".join(p.folded_headings)) or find_terms(terms, p.text)]
    return held, mentioning


def check_age(pages, slot):
    held, mentioning = topic_pages(pages, slot["topicTerms"])
    hits = [{"id": p.id, "layer": "text", "terms": find_terms(CHILD_TERMS, p.text)} for p in mentioning
            if find_terms(CHILD_TERMS, p.text)]
    return {"name": "adult-only", "rule": "a carded page names the topic in its title or a heading, and no pilot "
            "page mentioning the topic mentions a child", "topicTerms": list(slot["topicTerms"]),
            "childTerms": list(CHILD_TERMS), "pagesChecked": len(pages), "heldBy": held,
            "mentionedBy": [p.id for p in mentioning], "hits": hits, "passed": bool(held) and not hits}


def check_negation(pages, slot):
    held, mentioning = topic_pages(pages, slot["topicTerms"])
    hits = [{"id": p.id, "layer": "text", "terms": find_terms(slot["actionTerms"], p.text)} for p in mentioning
            if find_terms(slot["actionTerms"], p.text)]
    return {"name": "action-absent", "rule": "a carded page names the topic in its title or a heading, and no pilot "
            "page mentioning the topic mentions the action", "topicTerms": list(slot["topicTerms"]),
            "actionTerms": list(slot["actionTerms"]), "pagesChecked": len(pages), "heldBy": held,
            "mentionedBy": [p.id for p in mentioning], "hits": hits, "passed": bool(held) and not hits}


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
}


def topic(template, domain, terms, **slots):
    return {"kind": "neg-topic", "template": template, "slots": dict(slots, domain=domain), "terms": terms}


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
    return {"kind": "neg-age", "template": template, "group": group, "slots": slots, "topicTerms": topic_terms}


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
    return {"kind": "neg-negation", "template": template, "group": group, "slots": slots,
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
    return {"kind": "neg-identify", "template": template, "group": template + ": " + json.dumps(slots,
                                                                                              sort_keys=True),
            "slots": slots}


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


def render(template, slots):
    text = TEMPLATES[template]
    names = set(re.findall(r"{(\w+)}", text))
    missing = names - set(slots)
    if missing:
        raise ValueError(f"{template}: slot(s) {sorted(missing)} not given")
    return text.format(**{name: slots[name] for name in names})


def negatives(pages):
    """(items, dropped): every slot rendered from its template and checked; failures are dropped and counted."""
    items, dropped = [], []
    for slot in TOPIC_SLOTS + AGE_SLOTS + NEGATION_SLOTS + IDENTIFY_SLOTS:
        kind, template = slot["kind"], slot["template"]
        question = render(template, slot["slots"])
        if kind == "neg-topic":
            check = check_topic(pages, slot)
            group = slot["slots"].get("subject") or slot["slots"].get("task")
        elif kind == "neg-age":
            check, group = check_age(pages, slot), slot["group"]
        elif kind == "neg-negation":
            check, group = check_negation(pages, slot), slot["group"]
        else:
            check, group = check_identify(pages, slot, question), slot["group"]
        item = {"kind": kind, "question": question, "template": template, "templateText": TEMPLATES[template],
                "slots": slot["slots"], "group": f"{kind}: {group}", "check": check}
        (items if check["passed"] else dropped).append(item)
    return items, dropped


# ---------------------------------------------------------------------------------------------------------------
# Split

def qid(item):
    origin = item["source"]["id"] if "source" in item else item["template"]
    return f"{item['kind']}-{sha256_text(item['kind'] + '|' + origin + '|' + item['question'])[:12]}"


def stratum(item):
    """Positives: kind and source page. Negatives: kind (slot groups keep variants together)."""
    return f"{item['kind']}|{item['source']['id']}" if "source" in item else item["kind"]


def unit(item):
    return item.get("group") or item["qid"]


def key(*parts):
    return int(sha256_text("|".join((SEED,) + parts)), 16)


def split(items, share=TUNING_SHARE):
    """Systematic stratified sampling: units ordered by a seeded hash within each stratum, every 1/share-th unit
    (from a seeded offset) to tuning. Each stratum gets floor or ceil of share x its units; a new stratum moves no
    existing item; every item of one unit lands on the same side."""
    strata = {}
    for item in items:
        strata.setdefault(stratum(item), {}).setdefault(unit(item), []).append(item)
    tuning, holdout = [], []
    for name in sorted(strata):
        units = sorted(strata[name], key=lambda u: key("unit", u))
        offset = (key("offset", name) % 10 ** 9) / 10 ** 9
        for rank, name_of_unit in enumerate(units):
            chosen = math.floor((rank + 1) * share + offset) - math.floor(rank * share + offset) == 1
            (tuning if chosen else holdout).extend(strata[name][name_of_unit])
    order = lambda item: (KINDS.index(item["kind"]), item["qid"])
    return sorted(tuning, key=order), sorted(holdout, key=order)


def jsonl_bytes(items):
    return b"".join(json.dumps(item, ensure_ascii=False, sort_keys=True).encode("utf-8") + b"\n" for item in items)


def publisher(item):
    return item["source"]["publisher"] if "source" in item else CONSTRUCTED


def counts(items):
    by_kind, by_publisher, by_source = {}, {}, {}
    for item in items:
        by_kind[item["kind"]] = by_kind.get(item["kind"], 0) + 1
        by_publisher[publisher(item)] = by_publisher.get(publisher(item), 0) + 1
        if "source" in item:
            by_source[item["source"]["id"]] = by_source.get(item["source"]["id"], 0) + 1
    return {"items": len(items), "byKind": dict(sorted(by_kind.items())),
            "byPublisher": dict(sorted(by_publisher.items()))}, dict(sorted(by_source.items()))


# ---------------------------------------------------------------------------------------------------------------
# Build

# A dropped negative is recorded by its failed check: which rule, which carded pages hold the topic, and the hits
# that failed it (the key-term lists are in the slots above).
DROPPED_CHECK_FIELDS = ("name", "passed", "heldBy", "refusedByIdentifyRule", "hits")


def text_sha256(path):
    """SHA-256 of a text file in git, with CRLF read as LF (a Windows checkout may convert line endings)."""
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def html_tree_origin(tree):
    """Where html_tree.py came from, without a machine path: its repository path, or a note for an outside copy."""
    try:
        return Path(tree.__file__).resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return "a copy of tools/library/html_tree.py from claude/html-tree-1 (not merged), outside the repository"


def build(register_path, files_dir, html_tree_dir=None):
    """Everything the run makes, in memory: (tuning, holdout, manifest without the file hashes)."""
    register = json.loads(Path(register_path).read_text(encoding="utf-8"))
    entries = register["entries"]
    tree = html_tree_module(html_tree_dir)
    pages = pilot_pages(entries, files_dir)
    texts = {page.id: page.text for page in pages}
    positives, dropped_positives, page_report = [], [], []
    for entry in entries:
        rows, reason = section_rows(tree, entry, Path(register_path).parent, Path(files_dir))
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
    tuning, holdout = split(items)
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
        "inputs": {"register": text_sha256(register_path), "htmlTree": text_sha256(tree.__file__),
                   "htmlTreeFrom": html_tree_origin(tree)},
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


def write(tuning, holdout, manifest, tuning_path=TUNING, sealed_path=SEALED, manifest_path=MANIFEST):
    tuning_bytes, holdout_bytes = jsonl_bytes(tuning), jsonl_bytes(holdout)
    manifest = dict(manifest)
    manifest["tuning"] = dict(manifest["tuning"], sha256=hashlib.sha256(tuning_bytes).hexdigest())
    manifest["holdout"] = dict(manifest["holdout"], sha256=hashlib.sha256(holdout_bytes).hexdigest())
    for path in (tuning_path, sealed_path, manifest_path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(tuning_path).write_bytes(tuning_bytes)
    Path(sealed_path).write_bytes(holdout_bytes)
    Path(manifest_path).write_bytes(json.dumps(manifest, ensure_ascii=False, indent=1).encode("utf-8") + b"\n")
    return manifest


def summary(manifest):
    """What the run prints: counts and hashes only, never a holdout item."""
    lines = [f"seed {manifest['seed']!r}, tuning share {manifest['tuningShare']}"]
    for side in ("tuning", "holdout"):
        part = manifest[side]
        lines.append(f"{side}: {part['items']} items, sha256 {part.get('sha256', '?')}")
        lines.append("  by kind: " + ", ".join(f"{k} {v}" for k, v in part["byKind"].items()))
        lines.append("  by publisher: " + ", ".join(f"{k} {v}" for k, v in part["byPublisher"].items()))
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
    parser.add_argument("--html-tree", type=Path, help="folder holding html_tree.py and pack.py, until html-tree-1 "
                                                       "merges (default: tools/library)")
    parser.add_argument("--tuning", type=Path, default=TUNING)
    parser.add_argument("--sealed", type=Path, default=SEALED)
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(errors="backslashreplace")
    tuning, holdout, manifest = build(args.register, args.files, args.html_tree)
    manifest = write(tuning, holdout, manifest, args.tuning, args.sealed, args.manifest)
    print(summary(manifest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
