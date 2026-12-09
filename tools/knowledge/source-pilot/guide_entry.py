"""guide-entry-1: do official entry terms, and a subject gate, make the Guides topic filter better? Tuning set only (the
sealed holdout and the guide-challenge set are never read), scored like guide_tuned.py: lay groups with the right page
in the first 5 (bar 80%), uncovered topics with nothing listed (bar 95%), covered subjects with a qualifier still
listing a heldBy page (reported).

    tools/.venv-docling/Scripts/python -I tools/knowledge/source-pilot/guide_entry.py

Variants, fixed before measuring:
  common     the phone's filter (Elasticsearch's common-terms rule over title, topic names and headings)
  E          common, with each page's entry terms (tools/knowledge/entry-terms/entry-terms.json, by register topic)
             added to its names
  G          subject gate: a page is listed only if a rare query word is in its subject names (title, topic names,
             entry terms); a query of common words only needs all of them in the page's names and one in its subject
             names. Headings still count in the ranking. G-noentry: without entry terms. G-notitle: subject names are
             topic names and entry terms only (titles hold publisher words such as "Frequently Asked Questions").
"""
import collections
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import guide_test as gt  # noqa: E402
import guide_tuned  # noqa: E402
import matcher  # noqa: E402
import measure  # noqa: E402
import questions  # noqa: E402

ENTRY = HERE.parent / "entry-terms" / "entry-terms.json"


def entry_names():
    """{register topic: [entry names]}"""
    doc = json.loads(ENTRY.read_text(encoding="utf-8"))
    return {topic: [e["name"] for e in names] for topic, names in doc["topics"].items()}


def page_sets(entry=True, title=True):
    """Each Guides page with words (all names) and subject (subject names), as stemmed word sets."""
    names = entry_names() if entry else {}
    out = []
    for p in gt.PAGES:
        extra = [n for t in p["topics"] for n in names.get(t, [])]
        subject = ([p["title"]] if title else []) + list(p["topics"]) + extra
        out.append({"id": p["id"], "words": set(p["words"]) | set(matcher.words_of(" ".join(extra))),
                    "subject": set(matcher.words_of(" ".join(subject)))})
    return out


class Gated:
    def __init__(self, pages, gate=True):
        self.pages, self.gate = pages, gate
        self.df = collections.Counter(w for p in pages for w in p["words"])
        n = len(pages)
        self.idf = {w: math.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in self.df.items()}

    def __call__(self, question):
        terms = matcher.terms_of(question)
        unknown = [t for t in terms if t not in self.idf]
        rare = {t for t in terms if 5 * self.df.get(t, 0) < len(self.pages)}
        scored = []
        for order, p in enumerate(self.pages):
            hit = [t for t in terms if t in p["words"]]
            if not hit:
                continue
            listing = [t for t in hit if t in p["subject"]] if self.gate else hit
            if rare:
                if not any(t in rare for t in listing):
                    continue
            elif len(hit) < len(terms) or not listing:
                continue
            scored.append((-sum(self.idf[t] for t in hit), order, p["id"]))
        scored.sort()
        return [pid for _, _, pid in scored[:gt.LIMIT]], unknown


def main():
    items = measure.load(questions.TUNING)
    paraphrases = measure.load(HERE / "paraphrases-tuning.jsonl")
    variants = {
        "common (phone)": gt.Filter(gt.PAGES, "common"),
        "common, rebuilt here": Gated(page_sets(entry=False), gate=False),
        "E (entry terms)": Gated(page_sets(entry=True), gate=False),
        "G-noentry (gate)": Gated(page_sets(entry=False), gate=True),
        "G (gate + entry terms)": Gated(page_sets(entry=True), gate=True),
        "G-notitle (gate + entry terms, no title)": Gated(page_sets(entry=True, title=False), gate=True),
    }
    print("variant | lay groups (bar 70/87) | uncovered nothing listed (bar 26/27) | covered subject listed")
    for name, f in variants.items():
        lay, unc, cov = guide_tuned.score(f, items, paraphrases)
        mark = " <- both bars" if lay[0] >= 0.8 * lay[1] and unc[0] >= 0.95 * unc[1] else ""
        print(f"  {name}: {lay[0]}/{lay[1]} | {unc[0]}/{unc[1]} | {cov[0]}/{cov[1]}{mark}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
