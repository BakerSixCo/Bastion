"""guide-v2: the phone's Guides filter ("common", guide_test.py) with the Snowball English stemmer (Porter2, BSD-3,
snowballstem.org; Python package snowballstemmer 3.0.1) in place of matcher.py's light stemmer, so inflections meet
("dehydrated" and "dehydration" were different terms). Tokens, function words, the common-terms rule, IDF ranking
and the limit of 5 are unchanged. guide-entry-1 found the light stemmer split them (docs/chatgpt-tasks/guide-entry-1-report.md).

    tools/.venv-docling/Scripts/python -I tools/knowledge/source-pilot/guide_v2.py           # tuning-set table
    guide_challenge.py measure --candidate tools/knowledge/source-pilot/guide_v2.py:candidate ...

Variant "general" (measured here, not the candidate unless it wins): a query word is also common when it is among the
commonest English words (wordfreq 3.1.1 Zipf frequency at or above a threshold), whatever the pages hold.
"""
import collections
import functools
import math
import sys
from pathlib import Path

import snowballstemmer

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import guide_test as gt  # noqa: E402
import guide_tuned  # noqa: E402
import matcher  # noqa: E402
import measure  # noqa: E402
import questions  # noqa: E402

_SNOWBALL = snowballstemmer.stemmer("english")


@functools.lru_cache(maxsize=None)
def stem(word):
    return _SNOWBALL.stemWord(word)


def terms_of(text):
    """matcher.terms_of with the Snowball stem."""
    out = []
    for word in matcher.tokens(text):
        if len(word) < 2 or word in matcher.FUNCTION_WORDS:
            continue
        t = stem(word)
        if t not in out:
            out.append(t)
    return out


def words_of(text):
    return [stem(w) for w in matcher.tokens(text)]


def pages():
    """guide_test.pages() with Snowball stems: the same pages and names."""
    return [{**p, "words": set(words_of(" ".join(p["names"])))} for p in gt.pages_with_names()]


class Filter:
    def __init__(self, pages, general=None):
        self.pages, self.general = pages, general or set()
        self.terms_of = terms_of
        self.df = collections.Counter(w for p in pages for w in p["words"])
        n = len(pages)
        self.idf = {w: math.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in self.df.items()}

    def __call__(self, question):
        """(listed page ids, terms no page holds)"""
        terms = terms_of(question)
        unknown = [t for t in terms if t not in self.idf]
        typed = {stem(w): w for w in matcher.tokens(question)}
        rare = {t for t in terms if 5 * self.df.get(t, 0) < len(self.pages) and typed.get(t) not in self.general}
        scored = []
        for order, p in enumerate(self.pages):
            hit = [t for t in terms if t in p["words"]]
            if not hit or (not any(t in rare for t in hit) if rare else len(hit) < len(terms)):
                continue
            scored.append((-sum(self.idf[t] for t in hit), order, p["id"]))
        scored.sort()
        return [pid for _, _, pid in scored[:gt.LIMIT]], unknown


def candidate():
    """The frozen candidate's factory (guide_challenge.py measure --candidate)."""
    return Filter(pages())


def general_words(zipf):
    import wordfreq
    return {w for w in wordfreq.top_n_list("en", 20000) if wordfreq.zipf_frequency(w, "en") >= zipf}


def main():
    import guide_honest
    items = measure.load(questions.TUNING)
    paraphrases = measure.load(HERE / "paraphrases-tuning.jsonl")
    ps = pages()
    topics = {p["id"]: set(p["topics"]) for p in ps}
    variants = {"phone (light stem)": gt.Filter(gt.PAGES, "common"), "v2 Snowball": Filter(ps)}
    for z in (6.0, 5.5, 5.0):
        variants[f"v2 + general Zipf>={z}"] = Filter(ps, general_words(z))
    print("variant | lay exact / same-topic (bar 70/87) | uncovered nothing listed / honest (bar 26/27) | covered")
    for name, f in variants.items():
        lay, unc, cov = guide_tuned.score(f, items, paraphrases)
        groups = collections.defaultdict(list)
        for it in paraphrases:
            listed, _ = f(it["question"])
            want = it["answer"][0]["id"]
            groups[measure.unit_of(it)].append(any(p == want or topics[p] & topics[want] for p in listed))
        hon = collections.defaultdict(list)
        for it in items:
            if it["kind"] == "neg-topic":
                hon[measure.unit_of(it)].append(guide_honest.honest(f, it["question"], it["check"]["terms"])[0])
        same = sum(all(v) for v in groups.values())
        h = sum(all(v) for v in hon.values())
        print(f"  {name}: {lay[0]} / {same} of {lay[1]} | {unc[0]} / {h} of {unc[1]} | {cov[0]}/{cov[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
