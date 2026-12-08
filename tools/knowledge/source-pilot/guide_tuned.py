"""guide-tuned-1 (guide-dense trinity 12-08, 3/3: "compare against a tuned word search"): standard lexical tuning of
the Guides topic filter on the tuning set, before any model is considered again. The holdout is never read.

    tools/.venv-docling/Scripts/python -I tools/knowledge/source-pilot/guide_tuned.py

Same pages and names as guide_test.py (title, topic names, publisher headings). Methods, all standard:
  stop   corpus stop words: query terms held by at least a share s of the pages are dropped (document-frequency
         stop list, chosen from the pages, never from the questions).
  mm     minimum-should-match (Lucene/Elasticsearch): a page is listed only if it holds at least a share m of the
         remaining query terms.
  cover  an IDF-weighted coverage floor: the matched terms' share of the query's total IDF is at least c.
  common Elasticsearch's common-terms rule (cutoff_frequency): terms held by at least a share f of the pages are
         common; a page is listed only if it holds at least one rare term (a word no page holds counts as rare), and
         a query of common terms only needs all of them.
Three numbers per variant (units are scored like guide-test-1: a group passes only if every question in it does):
  lay        right page in the first 5 for the 87 lay paraphrase groups (bar 80%).
  uncovered  nothing listed for the 27 uncovered-topic questions (bar 95%).
  covered    trinity 12-08 point 5: for a covered subject with an uncovered qualifier (age, negation, population,
             contraindication, subsymptom, adjacent), a page that holds the subject is in the first 5. No bar was set
             before measuring, so it is reported, not gated.
"""
import collections
import itertools
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import guide_test as gt  # noqa: E402
import matcher  # noqa: E402
import measure  # noqa: E402
import questions  # noqa: E402

QUALIFIED = ("neg-age", "neg-negation", "neg-population", "neg-contraindication", "neg-subsymptom", "neg-adjacent")
STOP = (1.01, 0.5, 0.3, 0.2, 0.15, 0.1)          # 1.01 = no stop list
MM = (0.0, 0.34, 0.5, 0.67, 1.0)
COVER = (0.0, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8)
COMMON = (None, 0.02, 0.04, 0.06, 0.08, 0.1, 0.15, 0.2, 0.3)


class Tuned:
    def __init__(self, pages, stop=1.01, mm=0.0, cover=0.0, common=None):
        self.pages, self.mm, self.cover = pages, mm, cover
        df = collections.Counter(w for p in pages for w in p["words"])
        n = len(pages)
        self.idf = {w: gt.math.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in df.items()}
        self.stop = {w for w, c in df.items() if c >= stop * n}
        self.common = set() if common is None else {w for w, c in df.items() if c >= common * n}

    def __call__(self, question):
        terms = [t for t in matcher.terms_of(question) if t not in self.stop]
        unknown = [t for t in terms if t not in self.idf]
        if not terms:
            return [], unknown
        weight = {t: self.idf.get(t, max(self.idf.values())) for t in terms}   # an unknown word weighs most
        total = sum(weight.values())
        rare = [t for t in terms if t not in self.common]
        scored = []
        for order, p in enumerate(self.pages):
            hit = [t for t in terms if t in p["words"]]
            if not hit or len(hit) < self.mm * len(terms) - 1e-9:
                continue
            if self.common and (not any(t in rare for t in hit) if rare else len(hit) < len(terms)):
                continue
            if sum(weight[t] for t in hit) < self.cover * total - 1e-9:
                continue
            scored.append((-sum(self.idf[t] for t in hit), order, p["id"]))
        scored.sort()
        return [pid for _, _, pid in scored[:gt.LIMIT]], unknown


def score(f, items, paraphrases):
    r = gt.run("tuned", items, paraphrases, f)
    groups = collections.defaultdict(list)
    for it in items:
        if it["kind"] in QUALIFIED:
            listed, _ = f(it["question"])
            groups[measure.unit_of(it)].append(bool(set(listed) & set(it["check"].get("heldBy", []))))
    covered = sum(all(v) for v in groups.values()), len(groups)
    return r["layGroups"], r["nothingListed"].get("neg-topic", (0, 0)), covered


def main():
    items = measure.load(questions.TUNING)
    paraphrases = measure.load(HERE / "paraphrases-tuning.jsonl")
    rows = []
    for stop, mm, cover, common in itertools.product(STOP, MM, COVER, COMMON):
        lay, unc, cov = score(Tuned(gt.PAGES, stop, mm, cover, common), items, paraphrases)
        rows.append((stop, mm, cover, common, lay, unc, cov))
    a = rows[0]
    print(f"filter A (no stop list, any word): lay {a[4][0]}/{a[4][1]}, uncovered nothing listed {a[5][0]}/{a[5][1]}, "
          f"covered subject listed {a[6][0]}/{a[6][1]}")
    for f in COMMON[1:]:
        r = next(x for x in rows if x[:4] == (1.01, 0.0, 0.0, f))
        print(f"  common terms only, cutoff {f}: lay {r[4][0]}/{r[4][1]}, uncovered {r[5][0]}/{r[5][1]}, "
              f"covered {r[6][0]}/{r[6][1]}")
    stops = {s: sorted(Tuned(gt.PAGES, s).stop) for s in STOP if s <= 1}
    for s, words in stops.items():
        print(f"  stop list at share {s}: {len(words)} words: {' '.join(words[:25])}{' ...' if len(words) > 25 else ''}")
    # The frontier: for each count of uncovered topics with nothing listed, the best lay recall (then covered).
    best = {}
    for row in rows:
        k = row[5][0]
        if k not in best or (row[4][0], row[6][0]) > (best[k][4][0], best[k][6][0]):
            best[k] = row
    print("uncovered nothing listed | best lay groups | covered subject listed | stop share, mm, cover, common")
    for k in sorted(best):
        s, mm, c, cm, lay, unc, cov = best[k]
        mark = " <- both bars" if lay[0] >= 0.8 * lay[1] and unc[0] >= 0.95 * unc[1] else ""
        print(f"  {unc[0]:>2}/{unc[1]} | {lay[0]:>2}/{lay[1]} | {cov[0]:>3}/{cov[1]} | {s}, {mm}, {c}, {cm}{mark}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
