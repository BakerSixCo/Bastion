"""guide-hybrid: the Guides topic filter with meaning-based ranking (guide-dense trinity point 5, "both"), on the file
and runtime the phone would use: EmbeddingGemma 2 (Apache-2.0; embeddinggemma-2-740m.litertlm, SHA-256 pinned in
embed-test/litert_embed.py) through Google's LiteRT-LM 0.19.1 (the app's version), CPU backend.

A page's meaning score is the best cosine between the question and one of its names (title, register topic names,
publisher headings; never its text). A page is listed when its score is at or above HIGH, or when it holds a rare
query word (guide_v2.py: the phone's common-terms rule with the Snowball stemmer) and its score is at or above LOW;
best score first, at most 5. Words no page holds are named on screen, as now.

Runs in tools/.venv-litert (litert-lm 0.19.1, snowballstemmer 3.0.1; no torch, no numpy):

    tools/.venv-litert/Scripts/python -I tools/knowledge/source-pilot/guide_hybrid.py            # tuning + pilot

Vectors of page names and of tuning and pilot questions are kept in embed-test/out/ (gitignored). Questions from a
sealed set are embedded in memory only and never written.
"""
import collections
import hashlib
import json
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import guide_test as gt  # noqa: E402
import guide_v2  # noqa: E402

MODEL_FILE = "embeddinggemma-2-740m/embeddinggemma-2-740m.litertlm"
MODEL_SHA256 = "e7a8a2204b91e0f96e92960e84a09a89212e1633dcb7575a9bf3378b4df77f4c"
QUERY = "task: search result | query: "
DOC = "title: {title} | text: {text}"
HIGH, LOW = 0.73, 0.62      # tuning sweep 12-08: lay 85/86, covered 86 (= words), nothing listed 17 (words 13)
CACHE = HERE.parent / "embed-test" / "out" / "vectors-embeddinggemma-2.json"


class Embedder:
    def __init__(self):
        import litert_lm
        root = Path(os.environ.get("BASTION_MODELS", Path.home() / ".cache" / "bastion-models"))
        model = root / MODEL_FILE
        h = hashlib.sha256()
        with open(model, "rb") as f:
            for block in iter(lambda: f.read(1 << 20), b""):
                h.update(block)
        if h.hexdigest() != MODEL_SHA256:
            sys.exit(f"{model}: SHA-256 is not the pinned {MODEL_SHA256}")
        self.engine = litert_lm.EmbeddingEngine(str(model), backend=litert_lm.Backend.CPU())
        self.options = litert_lm.EmbeddingOptions(normalize=True)
        self.disk = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
        self.memory, self.added = {}, 0

    def __call__(self, text, keep=True):
        v = self.disk.get(text) or self.memory.get(text)
        if v is None:
            v = [round(x, 6) for x in self.engine.compute_embedding(text, self.options).embedding]
            if keep:
                self.disk[text] = v
                self.added += 1
            else:
                self.memory[text] = v
        return v

    def save(self):
        if self.added:
            CACHE.write_text(json.dumps(self.disk), encoding="utf-8")
            self.added = 0


class Hybrid:
    def __init__(self, embed=None, high=HIGH, low=LOW, keep=True):
        self.embed, self.high, self.low, self.keep = embed or Embedder(), high, low, keep
        self.words = guide_v2.Filter(guide_v2.pages())
        self.terms_of = self.words.terms_of
        self.ids, self.rows = [], []                      # rows: (page index, name vector)
        for i, p in enumerate(gt.pages_with_names()):
            self.ids.append(p["id"])
            for name in sorted(set(p["names"])):
                self.rows.append((i, self.embed(DOC.format(title=p["title"], text=name))))
        self.embed.save()
        self.cached = {}

    def scores(self, question):
        if question not in self.cached:
            q = self.embed(QUERY + question, keep=self.keep)
            best = [-1.0] * len(self.ids)
            for i, v in self.rows:
                s = math.fsum(a * b for a, b in zip(q, v))
                if s > best[i]:
                    best[i] = s
            saved, gt.LIMIT = gt.LIMIT, len(self.ids)
            try:
                rare, unknown = self.words(question)
            finally:
                gt.LIMIT = saved
            self.cached[question] = (best, set(rare), unknown)
        return self.cached[question]

    def __call__(self, question):
        best, rare, unknown = self.scores(question)
        order = sorted(range(len(self.ids)), key=lambda i: (-best[i], i))
        listed = [self.ids[i] for i in order
                  if best[i] >= self.high or (self.ids[i] in rare and best[i] >= self.low)]
        return listed[:gt.LIMIT], unknown

    def at(self, high, low):
        """The same scores at other floors (for the tuning sweep)."""
        other = object.__new__(Hybrid)
        other.__dict__.update(self.__dict__)
        other.high, other.low = high, low
        return other


def candidate():
    """The frozen candidate's factory: sealed questions are embedded in memory only."""
    return Hybrid(keep=False)


def main():
    import guide_honest
    import guide_tuned
    import measure
    import questions
    items = measure.load(questions.TUNING)
    paraphrases = measure.load(HERE / "paraphrases-tuning.jsonl")
    pilot = [json.loads(x) for x in (HERE / "guide-challenge-pilot.jsonl").read_text(encoding="utf-8").splitlines() if x]
    h = Hybrid()
    for it in items + paraphrases + pilot:
        h.scores(it["question"])
    h.embed.save()
    topics = {p["id"]: set(p["topics"]) for p in gt.pages_with_names()}
    print("high, low | lay exact / same-topic of 87 | uncovered nothing listed / honest of 27 | covered of 95 | pilot lay of 6")
    for high in (0.70, 0.71, 0.72, 0.73, 0.74, 0.75, 0.76):
        for low in (0.58, 0.60, 0.62, 0.63, 0.64, 0.66, 0.68):
            if low > high:
                continue
            f = h.at(high, low)
            lay, unc, cov = guide_tuned.score(f, items, paraphrases)
            same, hon = collections.defaultdict(list), collections.defaultdict(list)
            for it in paraphrases:
                want = it["answer"][0]["id"]
                same[measure.unit_of(it)].append(any(p == want or topics[p] & topics[want] for p in f(it["question"])[0]))
            for it in items:
                if it["kind"] == "neg-topic":
                    hon[measure.unit_of(it)].append(guide_honest.honest(f, it["question"], it["check"]["terms"])[0])
            pl = collections.defaultdict(list)
            for it in pilot:
                if it["part"] == "lay" and it["shape"] != "misspelled":
                    pl[it["unit"]].append(bool(set(f(it["question"])[0]) & set(it["right"])))
            print(f"  {high:.2f}, {low:.2f} | {lay[0]} / {sum(all(v) for v in same.values())} | {unc[0]} / "
                  f"{sum(all(v) for v in hon.values())} | {cov[0]} | {sum(all(v) for v in pl.values())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
