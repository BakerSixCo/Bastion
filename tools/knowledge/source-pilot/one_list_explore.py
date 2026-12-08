"""One-list search test (owner 12-07 "Yes"; search-list trinity 12-07): can plain word search, or meaning-based
ranking, list cards below the strict matches with an abstention floor that keeps near-miss negatives out and still
finds lay wording? Tuning set only; the sealed holdout is never read (measure.load refuses it).

    tools/.venv-docling/Scripts/python -I tools/knowledge/source-pilot/one_list_explore.py

Every list is: strict matches first (matcher-1's rule), then the other cards that pass the floor, at most 5.
Plain floors: share of the question's terms on the card (IDF-weighted or not), or at most m terms missing.
Meaning-based: cosine of cached embeddings (tools/npu/out/matcher-3, bge-small-en-v1.5 and EmbeddingGemma, computed
from the same card texts and questions; untracked), alone or fused with the plain ranking (reciprocal rank fusion).
Results: docs/chatgpt-tasks/one-list-1-report.md.
"""
import functools
import json
import math
import sys
from pathlib import Path

import numpy as np
SP = Path(__file__).resolve().parent; sys.path.insert(0, str(SP))
import matcher, measure, questions

class PlainList(matcher.CardMatcher):
    def __init__(self, *a, floor="cover", theta=0.5, weighted=True, **kw):
        super().__init__(*a, **kw); self.floor, self.theta, self.weighted = floor, theta, weighted
    def idf(self, matched):
        df = max((self.document_frequency.get(w, 0) for w in matched), default=0)
        n = len(self.cards); return math.log(1 + (n - df + 0.5) / (df + 0.5))
    def __call__(self, q):
        terms = matcher.terms_of(q, self.use_stem)
        if not terms: return []
        forms = [self.forms(t) for t in terms]
        w = [self.idf(f) if self.weighted else 1.0 for f in forms]
        strict, plain = [], []
        for order, c in enumerate(self.cards):
            title = sum(1 for f in forms if f & c["heading"])
            if title < 1: continue
            have = [bool(f & c["all"]) for f in forms]
            s = self.bm25(c, forms) + 2.0 * title
            if all(have):
                focus = len(c["last"] & set(terms)) / len(c["last"]) if c["last"] else 0.0
                strict.append(((-title, -focus, -s, order), c["sid"])); continue
            cov = sum(x for x, h in zip(w, have) if h) / sum(w)
            miss = sum(1 for h in have if not h)
            ok = cov >= self.theta if self.floor == "cover" else (miss <= self.theta)
            if self.floor == "none": ok = True
            if ok: plain.append(((-s, order), c["sid"]))
        strict.sort(); plain.sort()
        return ([sid for _, sid in strict] + [sid for _, sid in plain])[:self.limit]

def fac(sections, **p):
    cards, _ = matcher.build_cards()
    return PlainList(cards, sections, **dict(matcher.PARAMETERS, **p))

universe = questions.section_universe(questions.REGISTER, questions.FILES)
topics = measure.page_topics_of(questions.REGISTER)
ids = matcher.listable()
items = measure.load(questions.TUNING); para = measure.load(SP / "paraphrases-tuning.jsonl")
def row(name, make=None, **p):
    f = functools.partial(make or fac, **p)
    a = measure.evaluate(items, f, universe, topics, listable=ids)
    b = measure.evaluate(para, f, universe, topics, listable=ids)
    pc, lc = a["positives"]["carded"], b["positives"]["carded"]
    neg = a["negatives"]["pooled"]["falseMatch"]
    kinds = " ".join(f"{k[4:]}:{v['falseMatch']['unitCount']}/{v['falseMatch']['units']}" for k, v in sorted(a["negatives"]["byKind"].items()))
    print(f"{name:28s} pub r5 {pc['recallK']['unitCount']}/{pc['recallK']['units']} r1 {pc['recall1']['unitCount']} war {a['positives']['pooled']['wrongAboveRight']['unitCount']} | lay r5 {lc['recallK']['unitCount']}/{lc['recallK']['units']} items {lc['recallK']['itemCount']}/{lc['recallK']['items']} r1 {lc['recall1']['unitCount']} war {b['positives']['pooled']['wrongAboveRight']['unitCount']} | neg {neg['unitCount']}/{neg['units']} | {kinds}", flush=True)

VEC = {}
OUT = SP.parents[2] / "tools" / "npu" / "out" / "matcher-3"
FMT = {"bge": ("Represent this sentence for searching relevant passages: {q}", "{p}\n"),
       "gemma": ("task: search result | query: {q}", "title: {p} | text:")}
def vectors(name):
    z = np.load(f"{OUT}/{name}.npz"); v = dict(zip(z["keys"], z["vecs"]))
    rows = [json.loads(l) for l in open(f"{OUT}/pending-{name}.jsonl", encoding="utf-8")]
    t = {r["text"]: v[r["key"]] / np.linalg.norm(v[r["key"]]) for r in rows}
    return t
class Dense(PlainList):
    def __init__(self, *a, model="bge", tau=0.0, mode="hybrid", **kw):
        super().__init__(*a, **kw); self.tau, self.mode = tau, mode
        self.t = VEC[model]; qf, cf = FMT[model]; self.qf = qf
        texts = list(self.t)
        M = []
        for c in self.cards:
            pre = cf.format(p=" > ".join(c["sid"][2]))
            hit = [x for x in texts if x.startswith(pre)]
            M.append(self.t[hit[0]] if hit else np.zeros_like(next(iter(self.t.values()))))
        self.M = np.stack(M); self.missing = sum(1 for m in M if not m.any())
    def __call__(self, q):
        terms = matcher.terms_of(q, self.use_stem)
        if not terms: return []
        forms = [self.forms(t) for t in terms]
        qv = self.t.get(self.qf.format(q=q))
        if qv is None: return []
        cos = self.M @ qv
        strict, bm = [], []
        for i, c in enumerate(self.cards):
            title = sum(1 for f in forms if f & c["heading"])
            s = self.bm25(c, forms) + 2.0 * title
            if title >= 1 and all(f & c["all"] for f in forms):
                focus = len(c["last"] & set(terms)) / len(c["last"]) if c["last"] else 0.0
                strict.append(((-title, -focus, -s, i), i))
            if s > 0: bm.append((-s, i))
        strict.sort(); bm.sort()
        dr = {i: r for r, i in enumerate(np.argsort(-cos))}
        br = {i: r for r, (_, i) in enumerate(bm)}
        if self.mode == "dense": fused = sorted(range(len(self.cards)), key=lambda i: -cos[i])
        else: fused = sorted(set(dr) , key=lambda i: -(1/(60+dr[i]) + (1/(60+br[i]) if i in br else 0)))
        out = [i for _, i in strict]
        for i in fused:
            if len(out) >= self.limit: break
            if i not in out and cos[i] >= self.tau: out.append(i)
        return [self.cards[i]["sid"] for i in out[:self.limit]]
def fac_dense(sections, **p):
    cards, _ = matcher.build_cards()
    return Dense(cards, sections, **dict(matcher.PARAMETERS, **p))


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="backslashreplace")

    row("strict (matcher-1)", floor="cover", theta=1.01)
    row("no floor", floor="none")
    for t in (0.4, 0.5, 0.6, 0.7, 0.8): row(f"idf cover>={t}", theta=t)
    for t in (0.5, 0.6, 0.7): row(f"plain cover>={t}", theta=t, weighted=False)
    for m in (1, 2): row(f"missing<={m}", floor="miss", theta=m)

    VEC.update({m: vectors(m) for m in ("bge", "gemma")})
    for model in ("bge", "gemma"):
        m = fac_dense(universe, model=model)
        negtop = sorted(float(np.max(m.M @ m.t[m.qf.format(q=i["question"])])) for i in items
                        if i["kind"] not in questions.POSITIVE_KINDS)
        cuts = [round(negtop[int(q * (len(negtop) - 1))], 3) for q in (.5, .9, .95, 1.0)]
        print(model, "negatives' top cosine at 50/90/95/100%:", cuts)
        for mode in ("dense", "hybrid"):
            for tau in [0.0] + cuts:
                row(f"{model} {mode} cos>={tau}", fac_dense, model=model, mode=mode, tau=tau)
