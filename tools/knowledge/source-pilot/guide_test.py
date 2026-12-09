"""guide-test-1 (docs/chatgpt-tasks/guide-test-1-plan.md): the guide screen's topic filter, measured on the tuning set
before any phone code. Pages are found by their title, register topic names and the publisher's headings only; card
text is never matched and no model is used. The sealed holdout is never read (measure.load refuses it).

    tools/.venv-docling/Scripts/python -I tools/knowledge/source-pilot/guide_test.py [--json out.json]
"""
import argparse
import collections
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import matcher  # noqa: E402
import measure  # noqa: E402
import questions  # noqa: E402

LIMIT = 5


def pages(register=questions.REGISTER, files=questions.FILES):
    """Each page: id, title, topics, and the set of stemmed words in its title, topic names and headings."""
    return [{"id": p["id"], "title": p["title"], "topics": p["topics"], "words": set(matcher.words_of(" ".join(p["names"])))}
            for p in pages_with_names(register, files)]


def pages_with_names(register=questions.REGISTER, files=questions.FILES):
    """Each page the prototype shows: id, title, topics, and its names (title, topic names, headings) as text."""
    entries = json.loads(Path(register).read_text(encoding="utf-8"))["entries"]
    heads = collections.defaultdict(set)
    for s in questions.section_universe(register, files):
        heads[s["id"]].update(s["path"])
    out = []
    for e in entries:
        if questions.withheld(e) or e["id"] not in heads:      # the same pages the prototype shows
            continue
        out.append({"id": e["id"], "title": e["title"], "topics": e["topics"],
                    "names": [e["title"], *e["topics"], *sorted(heads[e["id"]])]})
    return out


class Filter:
    """mode "any" (filter A, guide-test-1), "all" (filter B), or "common" (on the phone since 12-08, guide-tuned-1):
    Elasticsearch's common-terms rule over A. A word held by at least a fifth of the pages is common; a page is listed
    only if it holds at least one rare query word (a word no page holds counts as rare), and a query of common words
    only needs all of them. Ranking stays A's."""

    def __init__(self, pages, mode):
        self.pages, self.mode = pages, mode
        self.terms_of = matcher.terms_of          # the stemmer of the unknown words it returns (guide_honest.honest)
        df = collections.Counter(w for p in pages for w in p["words"])
        self.df = df
        n = len(pages)
        self.idf = {w: math.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in df.items()}

    def __call__(self, question):
        """(listed page ids, words no page holds)"""
        terms = matcher.terms_of(question)
        unknown = [t for t in terms if t not in self.idf]
        rare = {t for t in terms if 5 * self.df.get(t, 0) < len(self.pages)}     # integer test: no rounding
        scored = []
        for order, p in enumerate(self.pages):
            hit = [t for t in terms if t in p["words"]]
            if not hit or (self.mode == "all" and len(hit) < len(terms)):
                continue
            if self.mode == "common" and (not any(t in rare for t in hit) if rare else len(hit) < len(terms)):
                continue
            scored.append((-sum(self.idf[t] for t in hit), order, p["id"]))
        scored.sort()
        return [pid for _, _, pid in scored[:LIMIT]], unknown


def run(mode, items, paraphrases, f=None):
    """f: any filter with Filter's call shape (embed-test/guide_dense.py passes its own); default the word filter."""
    f = f or Filter(PAGES, mode)
    groups = collections.defaultdict(list)
    for it in paraphrases:
        listed, _ = f(it["question"])
        groups[measure.unit_of(it)].append(it["answer"][0]["id"] in listed)
    lay_items = sum(sum(v) for v in groups.values()), sum(len(v) for v in groups.values())
    lay_groups = sum(all(v) for v in groups.values()), len(groups)
    neg = collections.defaultdict(lambda: collections.defaultdict(list))
    for it in items:
        if it["kind"] in questions.POSITIVE_KINDS:
            continue
        listed, _ = f(it["question"])
        neg[it["kind"]][measure.unit_of(it)].append(bool(listed))
    negatives = {k: (sum(not any(v) for v in u.values()), len(u)) for k, u in sorted(neg.items())}
    return {"mode": mode, "layGroups": lay_groups, "layItems": lay_items, "nothingListed": negatives}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args(argv)
    items = measure.load(questions.TUNING)
    paraphrases = measure.load(HERE / "paraphrases-tuning.jsonl")
    results = [run(mode, items, paraphrases) for mode in ("any", "all", "common")]
    for r in results:
        g, i = r["layGroups"], r["layItems"]
        t = r["nothingListed"].get("neg-topic", (0, 0))
        print(f"variant {r['mode']}: lay right page in top {LIMIT}: groups {g[0]}/{g[1]} ({g[0] / g[1]:.0%}; bar 80%), "
              f"questions {i[0]}/{i[1]} | uncovered topics with nothing listed {t[0]}/{t[1]} "
              f"({t[0] / t[1]:.0%}; bar 95%)")
        print("   nothing listed, by kind: " + ", ".join(f"{k[4:]} {a}/{b}" for k, (a, b) in r["nothingListed"].items()))
    if args.json:
        args.json.write_text(json.dumps(results, indent=1), encoding="utf-8")
    return 0


PAGES = pages()

if __name__ == "__main__":
    sys.exit(main())
