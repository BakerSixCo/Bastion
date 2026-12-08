"""Does meaning-based ranking make the Guides topic filter better? The open half of build-sheet decision 19 ("an
embedding model for ranking only if it beats plain search") applied to decision 20's screen, measured like guide-test-1
(docs/chatgpt-tasks/guide-test-1-report.md): the same 57 pages, the same names (page title, register topic names,
publisher headings; never card text), the same tuning questions and scoring. The sealed holdout is never read.

    tools/.venv-docling/Scripts/python -I tools/knowledge/embed-test/guide_dense.py --model bge-small

Baseline (guide-test-1): A, any word: lay right page in the first 5 for 75/87 groups, nothing listed for 8/27
uncovered topics; B, all words: 2/87 and 27/27. Bars: 80% of lay groups, 95% of uncovered topics.

Variants, each with a cosine floor swept (a page's score is its best-matching name):
  dense   pages at or above the floor, best first, at most 5.
  gate    filter A's ranking, keeping only pages at or above the floor (meaning as a check on word hits).
  fill    filter B's pages first, then pages at or above the floor (strict first, dense after: the trinity's hybrid).
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

import torch

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent / "source-pilot"
sys.path.insert(0, str(PILOT))
sys.path.insert(0, str(HERE))
import guide_test as gt  # noqa: E402
import matcher  # noqa: E402
import measure  # noqa: E402
import questions  # noqa: E402
from embed_test import MODELS, Encoder  # noqa: E402

FLOORS = [round(0.40 + 0.01 * i, 2) for i in range(56)]   # 0.40 .. 0.95


def names_by_page(pages):
    heads = collections.defaultdict(set)
    for s in questions.section_universe(questions.REGISTER, questions.FILES):
        heads[s["id"]].update(s["path"])
    return {p["id"]: sorted({p["title"], *p["topics"], *heads[p["id"]]}) for p in pages}


class Dense:
    def __init__(self, encoder, pages):
        spec = encoder.spec
        self.encoder, self.ids = encoder, [p["id"] for p in pages]
        names = names_by_page(pages)
        self.rows = []                                   # (page index, name vector)
        for i, p in enumerate(pages):
            vecs = encoder.encode([spec["doc"].format(title=p["title"], text=n) for n in names[p["id"]]])
            self.rows += [(i, v) for v in vecs]
        self.owner = torch.tensor([i for i, _ in self.rows])
        self.matrix = torch.stack([v for _, v in self.rows])
        print(f"  {len(self.rows)} names on {len(pages)} pages", file=sys.stderr)

    def scores(self, question):
        q = self.encoder.encode([self.encoder.spec["query"] + question])[0]
        sim = self.matrix @ q
        best = torch.full((len(self.ids),), -1.0).scatter_reduce(0, self.owner, sim, reduce="amax")
        return {pid: float(best[i]) for i, pid in enumerate(self.ids)}


def word_ranking(question, mode):
    """Filter A or B's whole ranking (gt.Filter cuts at 5; the gate needs the pages after that too)."""
    f = WORDS[mode]
    terms = matcher.terms_of(question)
    unknown = [t for t in terms if t not in f.idf]
    scored = []
    for order, p in enumerate(f.pages):
        hit = [t for t in terms if t in p["words"]]
        if not hit or (mode == "all" and len(hit) < len(terms)):
            continue
        scored.append((-sum(f.idf[t] for t in hit), order, p["id"]))
    return [pid for _, _, pid in sorted(scored)], unknown


def variant(name, floor, dense, cache):
    def f(question):
        if question not in cache:
            cache[question] = (dense.scores(question), word_ranking(question, "any"), word_ranking(question, "all"))
        s, (anyw, unknown), (allw, _) = cache[question]
        if name == "dense":
            listed = [pid for pid, v in sorted(s.items(), key=lambda kv: -kv[1]) if v >= floor]
        elif name == "gate":
            listed = [pid for pid in anyw if s[pid] >= floor]
        else:
            listed = allw + [pid for pid, v in sorted(s.items(), key=lambda kv: -kv[1]) if v >= floor and pid not in allw]
        return listed[:gt.LIMIT], unknown
    return f


WORDS = {m: gt.Filter(gt.PAGES, m) for m in ("any", "all")}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--model", choices=sorted(MODELS), required=True)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    args = ap.parse_args(argv)
    items = measure.load(questions.TUNING)
    paraphrases = measure.load(PILOT / "paraphrases-tuning.jsonl")
    dense = Dense(Encoder(args.model), gt.PAGES)
    cache, rows = {}, []
    for mode in ("any", "all"):
        rows.append(("words " + mode, "-", gt.run(mode, items, paraphrases)))
    for name in ("dense", "gate", "fill"):
        for floor in FLOORS:
            rows.append((name, f"{floor:.2f}", gt.run(name, items, paraphrases, variant(name, floor, dense, cache))))
    best = sorted(max(cache[it["question"]][0].values()) for it in items if it["kind"] == "neg-topic")
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / f"guide-{args.model}.json").write_text(json.dumps(
        {"model": args.model, "repo": MODELS[args.model]["repo"], "uncoveredBest": best,
         "rows": [{"variant": n, "floor": fl, **r} for n, fl, r in rows]}, indent=1), encoding="utf-8")
    print(f"{args.model} ({MODELS[args.model]['repo']}); bars: lay groups >= 80%, uncovered topics nothing listed >= 95%")
    print("variant floor | lay groups  questions | uncovered nothing listed | other kinds nothing listed")
    last = None
    for n, fl, r in rows:
        g, i, neg = r["layGroups"], r["layItems"], r["nothingListed"]
        t = neg.get("neg-topic", (0, 0))
        key = (n, g, t)
        if key == last:            # the sweep repeats itself in flat stretches
            continue
        last = key
        mark = " <- both bars" if g[0] >= 0.8 * g[1] and t[0] >= 0.95 * t[1] else ""
        other = ", ".join(f"{k[4:]} {a}/{b}" for k, (a, b) in neg.items() if k != "neg-topic")
        print(f"{n:>11} {fl:>5} | {g[0]:>3}/{g[1]} {i[0]:>4}/{i[1]} | {t[0]:>3}/{t[1]}{mark} | {other}")
    print(f"best page score for the {len(best)} uncovered-topic questions: min {best[0]:.3f}, "
          f"median {best[len(best) // 2]:.3f}, max {best[-1]:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
