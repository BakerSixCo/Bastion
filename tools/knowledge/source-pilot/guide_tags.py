"""guide-tags: the owner's tags design for the Guides search (build-sheet decision 21), measured on the PC with the
phone's model and runtime (EmbeddingGemma 2 on LiteRT-LM 0.19.1, CPU; guide_hybrid.Embedder).

The owner (12-09): "Each article could have a dozen or so tags based on key words that would be used. AI extracts
context from a user into keywords that then match the tags with the best results first meaning if something match 5/5
and something else is 4/5 then 5/5 would be displayed first but others would be displayed all the way down to a
threshold."

Tags and short situations per page are written from each page's own text (tools/knowledge/guide-tags/), every one with
a verbatim supporting snippet, checked here by code. They are never shown.

Candidates (all list at most 5 pages, best first):
- hybrid: what ships now (names only; guide_hybrid.py, frozen).
- owner:  the owner's design. The question's keywords (content words and adjacent pairs) are matched to each page's
          tags and names by meaning (cosine >= tau). A page's score is the number of keywords it matches ("5/5 before
          4/5"); `weighted` counts a keyword that matches fewer pages for more (IDF), the standard refinement. A keyword
          that matches more than a fifth of the pages counts for nothing (the common-terms rule). Ties: whole-question
          meaning. Listed down to a floor.
- whole:  the trinity's 12-08 version: the whole question against names, tags and situations; listed if the best
          cosine is >= high, or the page holds a rare query word and its cosine is >= low.

    tools/.venv-litert/Scripts/python -I tools/knowledge/source-pilot/guide_tags.py merge <tags-part*.json> <pages dir>
    tools/.venv-litert/Scripts/python -I tools/knowledge/source-pilot/guide_tags.py measure <dev.jsonl>
"""
import collections
import json
import math
import os
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import guide_test as gt  # noqa: E402
import guide_v2  # noqa: E402
import measure  # noqa: E402
from guide_hybrid import DOC, QUERY, Embedder, Hybrid  # noqa: E402

TAGS = HERE.parent / "guide-tags" / "tags.json"
DECOYS = HERE.parent / "guide-tags" / "decoys.json"     # hidden "not covered" entries (name + everyday examples)
WORD = re.compile(r"[a-z]+(?:'[a-z]+)?")
SIM = "task: sentence similarity | query: "   # EmbeddingGemma's prompt for comparing two short texts
# The setting ported to the phone (tuned on the Gemini dev set 12-09; measure-dev-1.md). Frozen for the sealed test.
FINAL = dict(low=0.63, high=0.72, common=0.2, min_score=0.0, margin=-0.02, tau=None, fuse=5)
GENERIC = set("""help emergency first aid safety injury hurt sick ill signs sign symptoms symptom treatment care outdoors
camping hiking prevention danger""".split())


def collapse(text):
    return " ".join(text.split())


def merge(parts, pages_dir):
    """Merge the writers' files, keeping only items whose snippet is in the page text, word for word."""
    pages = {p["id"]: p for p in gt.pages_with_names()}
    out, dropped = {}, collections.Counter()
    for part in parts:
        for pid, entry in json.loads(Path(part).read_text(encoding="utf-8")).items():
            if pid not in pages:
                dropped["unknown page"] += 1
                continue
            text = collapse((Path(pages_dir) / f"{pid}.txt").read_text(encoding="utf-8"))
            keep = {"tags": [], "situations": []}
            for kind in keep:
                seen = set()
                for item in entry.get(kind, []):
                    t, s = collapse(item.get("t", "")).lower(), collapse(item.get("s", ""))
                    if not t or t in seen:
                        dropped["duplicate or empty"] += 1
                    elif len(s.split()) < 4 or s not in text:
                        dropped["snippet not in page"] += 1
                    elif kind == "tags" and (len(t.split()) > 3 or t in GENERIC):
                        dropped["tag too long or generic"] += 1
                    else:
                        seen.add(t)
                        keep[kind].append({"t": t, "s": s})
            out[pid] = keep
    missing = sorted(set(pages) - set(out))
    TAGS.parent.mkdir(parents=True, exist_ok=True)
    TAGS.write_text(json.dumps({"about": "Hidden search tags per Guides page (build-sheet decision 21). Never shown. "
                                         "Each item's s is a verbatim snippet of the page.", "pages": out},
                               ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    n_t = sum(len(v["tags"]) for v in out.values())
    n_s = sum(len(v["situations"]) for v in out.values())
    print(f"{len(out)} pages, {n_t} tags, {n_s} situations; dropped {dict(dropped)}; missing pages {missing}")
    return 0 if not missing else 1


def keywords(question):
    words = [w for w in WORD.findall(question.lower()) if w not in measure.STOPWORDS and len(w) > 1]
    return list(dict.fromkeys(words + [f"{a} {b}" for a, b in zip(words, words[1:])]))


class Search:
    def __init__(self, embed=None, keep=True):
        self.embed, self.keep = embed or Embedder(), keep
        self.hybrid = Hybrid(self.embed, keep=keep)
        tags = json.loads(TAGS.read_text(encoding="utf-8"))["pages"]
        self.ids = self.hybrid.ids
        rows, kinds, page, texts, self.row_text = [], [], [], [], []
        for i, p in enumerate(gt.pages_with_names()):
            items = [("name", n) for n in sorted(set(p["names"]))]
            items += [("tag", t["t"]) for t in tags.get(p["id"], {}).get("tags", [])]
            items += [("situation", t["t"]) for t in tags.get(p["id"], {}).get("situations", [])]
            for kind, text in items:
                if kind != "situation":
                    texts.append(text)
                rows.append(self.embed(DOC.format(title=p["title"], text=text)))
                self.row_text.append(text)
                kinds.append(kind)
                page.append(i)
        self.embed.save()
        self.M = np.array(rows, dtype=np.float32)
        self.S = np.array([self.embed(SIM + t) for t in texts], dtype=np.float32)   # names and tags, symmetric
        self.embed.save()
        self.kind = np.array(kinds)
        self.page = np.array(page)
        self.n = len(self.ids)
        self.cache = {}
        decoys = json.loads(DECOYS.read_text(encoding="utf-8")) if DECOYS.exists() else []
        self.decoy_text = [t for d in decoys for t in [d["name"]] + d["examples"]]
        drows = [self.embed(DOC.format(title=d["name"], text=t)) for d in decoys for t in [d["name"]] + d["examples"]]
        self.embed.save()
        self.D = np.array(drows, dtype=np.float32).reshape(len(drows), -1) if drows else None

    def _best(self, sims, mask):
        """Best similarity per page over the rows in mask: (pages,) or (pages, k)."""
        out = np.full((self.n,) + sims.shape[1:], -1.0, dtype=np.float32)
        for i in range(self.n):
            m = mask & (self.page == i)
            if m.any():
                out[i] = sims[m].max(axis=0)
        return out

    def features(self, question):
        if question not in self.cache:
            q = np.array(self.embed(QUERY + question, keep=self.keep), dtype=np.float32)
            keys = keywords(question)
            K = np.array([self.embed(QUERY + k, keep=self.keep) for k in keys], dtype=np.float32).reshape(len(keys), len(q))
            Ks = np.array([self.embed(SIM + k, keep=self.keep) for k in keys], dtype=np.float32).reshape(len(keys), len(q))
            whole = self.M @ q
            name_tag = (self.kind == "name") | (self.kind == "tag")
            feats = {
                "keys": keys,
                "names": self._best(whole, self.kind == "name"),
                "all": self._best(whole, np.ones(len(self.kind), dtype=bool)),
                "kw": self._best(self.M @ K.T, name_tag) if len(keys) else np.zeros((self.n, 0), dtype=np.float32),
            }
            feats["decoy"] = float((self.D @ q).max()) if self.D is not None else -1.0
            sym_page = self.page[(self.kind == "name") | (self.kind == "tag")]
            if len(keys):
                sims = self.S @ Ks.T
                feats["kw_sym"] = np.stack([sims[sym_page == i].max(axis=0) for i in range(self.n)])
            else:
                feats["kw_sym"] = np.zeros((self.n, 0), dtype=np.float32)
            best, rare, unknown = self.hybrid.scores(question)
            feats["rare"], feats["unknown"] = rare, unknown
            self.cache[question] = feats
        return self.cache[question]

    def owner(self, tau=0.8, floor=1.0, weighted=True, common=0.2, sym=False, margin=None):
        def f(question):
            x = self.features(question)
            hit = (x["kw_sym"] if sym else x["kw"]) >= tau           # (pages, keywords)
            n_k = hit.sum(axis=0)
            w = np.where((n_k == 0) | (n_k > common * self.n), 0.0,
                         np.log((self.n + 1) / (n_k + 0.5)) if weighted else 1.0)
            score = (hit * w).sum(axis=1)
            order = sorted(range(self.n), key=lambda i: (-score[i], -x["all"][i], i))
            listed = [self.ids[i] for i in order if score[i] >= floor and score[i] > 0
                      and (margin is None or x["all"][i] >= x["decoy"] + margin)][:gt.LIMIT]
            unknown = [k for k, n in zip(x["keys"], n_k) if n == 0 and " " not in k]
            return listed, unknown
        return f

    def tag_terms(self):
        """Each page's words (Snowball stems) from its names and tags, and each word's page count."""
        if not hasattr(self, "_terms"):
            tags = json.loads(TAGS.read_text(encoding="utf-8"))["pages"]
            per = []
            for p in gt.pages_with_names():
                text = " ".join(list(p["names"]) + [t["t"] for t in tags.get(p["id"], {}).get("tags", [])])
                per.append(set(guide_v2.terms_of(text)))
            df = collections.Counter(t for s in per for t in s)
            self._terms = per, df
        return self._terms

    def exact(self, floor=0.0, common=0.2, high=None):
        """The owner's design with exact tag words: the question's words (stemmed) are matched to each page's tag and
        name words; a page's score adds each matched word's weight (rarer counts more; a word on more than `common`
        of the pages counts nothing); best first, down to `floor`. With `high`, a page whose whole-question meaning
        reaches `high` is also listed (after the word matches)."""
        per, df = self.tag_terms()

        def f(question):
            x = self.features(question)
            terms = set(guide_v2.terms_of(question))
            w = {t: (math.log((self.n + 1) / (df[t] + 0.5)) if 0 < df[t] <= common * self.n else 0.0) for t in terms}
            score = [sum(w[t] for t in terms & per[i]) for i in range(self.n)]
            order = sorted(range(self.n), key=lambda i: (-score[i], -x["all"][i], i))
            listed = [self.ids[i] for i in order if score[i] > floor]
            if high is not None:
                listed += [self.ids[i] for i in sorted(range(self.n), key=lambda i: (-x["all"][i], i))
                           if x["all"][i] >= high and self.ids[i] not in listed]
            unknown = sorted(t for t in terms if df[t] == 0)
            return listed[:gt.LIMIT], unknown
        return snowball(f)

    def gated(self, low=0.62, high=0.73, common=0.2, min_score=0.0, margin=None, tau=None, fuse=None):
        """The owner's tag ranking, listed only where meaning agrees: a page with a tag-word match (score above
        `min_score`) is listed if the whole question's best cosine with its names, tags or situations is at least
        `low`; any page at `high` or more is listed too. Ranked by tag score, then meaning."""
        per, df = self.tag_terms()

        def f(question):
            x = self.features(question)
            terms = set(guide_v2.terms_of(question))
            w = {t: (math.log((self.n + 1) / (df[t] + 0.5)) if 0 < df[t] <= common * self.n else 0.0) for t in terms}
            score = [sum(w[t] for t in sorted(terms & per[i])) for i in range(self.n)]   # sorted: same sum as the phone
            if tau is not None:                                   # keywords matched to tags by meaning instead
                hit = x["kw_sym"] >= tau
                n_k = hit.sum(axis=0)
                wk = np.where((n_k == 0) | (n_k > common * self.n), 0.0, np.log((self.n + 1) / (n_k + 0.5)))
                score = list((hit * wk).sum(axis=1))
            keep = [i for i in range(self.n)
                    if ((score[i] > min_score and x["all"][i] >= low) or x["all"][i] >= high)
                    and (margin is None or x["all"][i] >= x["decoy"] + margin)]
            order = sorted(keep, key=lambda i: (-score[i], -x["all"][i], i))
            if fuse is not None:      # reciprocal rank fusion of the tag ranking and the meaning ranking (k = fuse)
                by_tag = {i: r for r, i in enumerate(order)}
                by_meaning = {i: r for r, i in enumerate(sorted(keep, key=lambda i: (-x["all"][i], i)))}
                order = sorted(keep, key=lambda i: (-(1 / (fuse + by_tag[i]) + 1 / (fuse + by_meaning[i])), i))
            unknown = sorted(t for t in terms if df[t] == 0)
            return [self.ids[i] for i in order][:gt.LIMIT], unknown
        return snowball(f)

    def whole(self, high=0.73, low=0.62):
        def f(question):
            x = self.features(question)
            order = sorted(range(self.n), key=lambda i: (-x["all"][i], i))
            listed = [self.ids[i] for i in order
                      if x["all"][i] >= high or (self.ids[i] in x["rare"] and x["all"][i] >= low)][:gt.LIMIT]
            return listed, x["unknown"]
        return snowball(f)

    def half(self):
        """Round the stored vectors to float16, as the phone's asset stores them."""
        self.M = self.M.astype(np.float16).astype(np.float32)
        if self.D is not None:
            self.D = self.D.astype(np.float16).astype(np.float32)
        self.cache = {}
        return self

    def final(self):
        return self.gated(**FINAL)

    def shipped(self):
        return snowball(lambda question: self.hybrid(question))

    def revised(self, order="tags"):
        """After guide-challenge-2 (12-09): the tags rank, the names-only hybrid's threshold lists. Nothing is listed
        unless the hybrid lists something, so uncovered results equal the hybrid's on any set. Then the pages are
        ordered by the tag ranking (FINAL) followed by the hybrid's own pages ("tags"), or by reciprocal rank fusion of
        the two orders, k = 5 ("fuse"); first 5. Unknown words are the hybrid's (page names and headings)."""
        tags, hyb = self.final(), self.shipped()

        def f(question):
            listed, unknown = hyb(question)
            if not listed:
                return [], unknown
            ranked, _ = tags(question)
            if order == "tags":
                return (ranked + [p for p in listed if p not in ranked])[:gt.LIMIT], unknown
            if order == "protect":       # tags-fix trinity 12-09 (2/3): every hybrid page stays; tag pages fill spare slots
                extra = [p for p in ranked if p not in listed][:gt.LIMIT - len(listed)]
                pos = {p: i for i, p in enumerate(ranked + [p for p in listed if p not in ranked])}
                return sorted(listed + extra, key=lambda p: pos[p]), unknown
            score = collections.defaultdict(float)
            for lst in (ranked, listed):
                for r, p in enumerate(lst):
                    score[p] += 1 / (5 + r)
            first = {p: i for i, p in enumerate(ranked + [p for p in listed if p not in ranked])}
            return sorted(score, key=lambda p: (-score[p], first[p]))[:gt.LIMIT], unknown
        return snowball(f)


def snowball(f):
    """Name the stemmer of f's unknown words (Snowball, guide_v2.terms_of) for guide_honest.honest, which has no default
    since guide-challenge-3. owner() returns raw keywords and names none, so judging it fails loudly."""
    f.terms_of = guide_v2.terms_of
    return f


def candidate():
    """guide-challenge-2's primary (frozen): FINAL on the vectors rounded to float16, as the phone runs it. Questions
    from a sealed set are embedded in memory only and never written (keep=False, as guide_hybrid.candidate)."""
    return Search(keep=False).half().final()


def revised_candidate():
    """guide-challenge-3's primary (frozen): the hybrid's threshold lists, the tags order (Search.revised("tags")), on
    float16 vectors as the phone stores them; sealed questions embedded in memory only."""
    return Search(keep=False).half().revised("tags")


def score_dev(f, dev, topics):
    """Covered items: a right page (target, or one sharing a topic name) in the first 5. Uncovered: nothing listed."""
    cov, unc = collections.Counter(), collections.Counter()
    for it in dev:
        listed, _ = f(it["q"])
        if it["page"] == "NONE":
            unc[it["shape"], not listed] += 1
        else:
            want = it["page"]
            ok = any(p == want or topics.get(p, set()) & topics.get(want, set()) for p in listed)
            cov[it["shape"], ok] += 1
    c = {s: (cov[s, True], cov[s, True] + cov[s, False]) for s in ("typed", "spoken")}
    u = {s: (unc[s, True], unc[s, True] + unc[s, False]) for s in ("typed", "spoken")}
    return c, u


def score_tuning(f, items, paraphrases, topics):
    import guide_tuned
    lay, unc, cov = guide_tuned.score(f, items, paraphrases)
    same = collections.defaultdict(list)
    for it in paraphrases:
        want = it["answer"][0]["id"]
        same[measure.unit_of(it)].append(any(p == want or topics[p] & topics[want] for p in f(it["question"])[0]))
    return lay, sum(all(v) for v in same.values()), unc, cov


def cmd_measure(dev_path):
    import questions
    dev = [json.loads(x) for x in Path(dev_path).read_text(encoding="utf-8").splitlines() if x.strip()]
    known = {p["id"] for p in gt.pages_with_names()}
    dev = [it for it in dev if it["page"] == "NONE" or it["page"] in known]
    items = measure.load(questions.TUNING)
    paraphrases = measure.load(HERE / "paraphrases-tuning.jsonl")
    s = Search()
    for it in dev:
        s.features(it["q"])
    for it in items + paraphrases:
        s.features(it["question"])
    s.embed.save()
    topics = {p["id"]: set(p["topics"]) for p in gt.pages_with_names()}
    tags = json.loads(TAGS.read_text(encoding="utf-8"))["pages"]
    print(f"dev: {sum(it['page'] != 'NONE' for it in dev)} covered, {sum(it['page'] == 'NONE' for it in dev)} uncovered; "
          f"tags {sum(len(v['tags']) for v in tags.values())}, situations {sum(len(v['situations']) for v in tags.values())}")
    print("candidate | dev covered typed / spoken | dev uncovered nothing listed typed / spoken | "
          "tuning lay exact, same-topic of 87 | uncovered nothing listed of 27 | covered subject of 95")

    def row(name, f):
        c, u = score_dev(f, dev, topics)
        lay, same, unc, cov = score_tuning(f, items, paraphrases, topics)
        tot = c["typed"][0] + c["spoken"][0], c["typed"][1] + c["spoken"][1]
        print(f"  {name:34s} | {c['typed'][0]}/{c['typed'][1]} {c['spoken'][0]}/{c['spoken'][1]} (= {tot[0]}/{tot[1]}) | "
              f"{u['typed'][0]}/{u['typed'][1]} {u['spoken'][0]}/{u['spoken'][1]} | {lay[0]}, {same} | {unc[0]} | {cov[0]}")

    row("shipped hybrid (names only)", s.shipped())
    only = os.environ.get("GUIDE_TAGS_ONLY")
    if only == "revised":
        row("final (tags gate)", s.final())
        row("revised: hybrid lists, tags order", s.revised("tags"))
        row("revised: hybrid lists, fused order", s.revised("fuse"))
        row("revised: hybrid pages kept, tags fill", s.revised("protect"))
        base = s.shipped()
        for name in ("tags", "protect"):
            f, better, worse = s.revised(name), 0, 0
            for it in dev:
                if it["page"] == "NONE":
                    continue
                hit = [any(p == it["page"] or topics[p] & topics[it["page"]] for p in g(it["q"])[0]) for g in (base, f)]
                better, worse = better + (hit[1] and not hit[0]), worse + (hit[0] and not hit[1])
            print(f"  dev covered lines vs hybrid, revised {name}: {better} better, {worse} worse")
        return 0
    if only == "half":
        row("final, float32", s.final())
        s.half()
        row("final, float16 vectors", s.final())
        return 0
    if only == "fuse":
        for tau in (None, 0.90):
            for margin in (-0.04, -0.02):
                for fuse in (None, 1, 5, 60):
                    row(f"gated {'exact' if tau is None else 'meaning-kw ' + str(tau)} m {margin} fuse {fuse}",
                        s.gated(0.63, 0.72, 0.2, 0.0, margin, tau, fuse))
        return 0
    if only == "mix":
        row("gated 0.63/0.72 decoy margin -0.02", s.gated(0.63, 0.72, 0.2, 0.0, -0.02))
        for tau in (0.86, 0.88, 0.90, 0.92):
            for margin in (-0.04, -0.02):
                row(f"gated meaning-keywords tau {tau} margin {margin}", s.gated(0.63, 0.72, 0.2, 0.0, margin, tau))
        return 0
    if only == "sym":
        for tau in (0.80, 0.84, 0.88, 0.92):
            for weighted in (False, True):
                for floor in ((1.0, 2.0) if not weighted else (1.0, 3.0)):
                    for margin in (None, -0.02):
                        row(f"owner sym tau {tau} {'idf' if weighted else 'count'} floor {floor} margin {margin}",
                            s.owner(tau, floor, weighted, 0.2, True, margin))
        row("gated 0.63/0.72 decoy margin -0.02", s.gated(0.63, 0.72, 0.2, 0.0, -0.02))
        return 0
    if only == "decoys":
        for low, high in ((0.63, 0.72), (0.66, 0.72), (0.69, 0.72)):
            row(f"gated low {low} high {high}", s.gated(low, high))
            for margin in (-0.04, -0.02, 0.0, 0.02):
                row(f"gated {low}/{high} decoy margin {margin}", s.gated(low, high, 0.2, 0.0, margin))
        return 0
    if only == "gated":
        for low in (0.60, 0.63, 0.66, 0.69):
            for high in (0.72, 0.75, 0.78):
                for min_score in (0.0, 2.0):
                    row(f"gated low {low} high {high} min {min_score}", s.gated(low, high, 0.2, min_score))
        return 0
    for tau in (0.70, 0.73, 0.76):
        for weighted in (False, True):
            for floor in ((1.0, 2.0) if not weighted else (1.0, 2.5, 4.0)):
                row(f"owner meaning tau {tau} {'idf' if weighted else 'count'} floor {floor}", s.owner(tau, floor, weighted))
    for floor in (0.0, 1.5, 2.5):
        for common in (0.1, 0.2):
            row(f"owner exact floor {floor} common {common}", s.exact(floor, common))
            for high in (0.73, 0.76, 0.79):
                row(f"owner exact {floor}/{common} + meaning {high}", s.exact(floor, common, high))
    for high in (0.70, 0.73, 0.76, 0.79):
        for low in (0.58, 0.62, 0.66):
            row(f"whole high {high} low {low}", s.whole(high, low))
    return 0


def main(argv):
    if argv[:1] == ["merge"]:
        return merge(argv[1:-1], argv[-1])
    if argv[:1] == ["measure"]:
        return cmd_measure(argv[1])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
