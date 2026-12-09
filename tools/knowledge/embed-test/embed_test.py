"""Does meaning-based ranking (an embedding model) beat plain search? The PC test the ai-role trinity set (2026-12-07,
item 3; build-sheet decision 19): hybrid with plain search, strict hits first, the abstention floor kept, adopted only
if recall@5 rises and near-miss displays on the 142 negatives do not.

    tools/.venv-docling/Scripts/python -I tools/knowledge/embed-test/embed_test.py --model bge-small
    tools/.venv-docling/Scripts/python -I tools/knowledge/embed-test/embed_test.py --model embeddinggemma

Method (standard hybrid retrieval: lexical first, dense candidates fused after them, a similarity floor for
abstention):
  strict   the frozen product matcher (source-pilot/matcher.py:factory, all question terms on the card, title hit),
           unchanged and always first.
  dense    every card the matcher can list (its card text with its heading path) ranked by cosine similarity to the
           question. Dense-only cards with similarity >= the floor fill the slots after the strict hits, best first,
           up to k = 5. With strict hits first and dense hits after, reciprocal rank fusion gives this same order.
  floor    swept. A floor is usable only where near-miss displays stay at the strict matcher's own count.
  sets     the tuning set (publisher-worded positives, the same positives with their heading masked, the 142
           near-miss negative groups) and the lay paraphrase tuning set. The sealed holdout is never opened here.
Scoring reuses measure.py (recall@5 per unit and item, false matches per negative unit).

This repeats one-list-1 (docs/chatgpt-tasks/one-list-1-report.md) for the card list, with the vectors computed here
instead of read from untracked NPU output. bge-small, 2026-12-08: the same pattern (no negative listed only above the
highest negative's 0.80; at 0.82, lay recall@5 16/87 units, masked 21/86). Since decision 20 the card list is no longer
on the phone; guide_dense.py measures the Guides topic filter, which is.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent / "source-pilot"
sys.path.insert(0, str(PILOT))
import measure  # noqa: E402
import matcher as product  # noqa: E402
import questions  # noqa: E402

MODELS = {
    # BAAI, MIT licence, 33M parameters; CLS pooling; a query instruction for short questions (model card).
    "bge-small": {"repo": "BAAI/bge-small-en-v1.5", "pool": "cls",
                  "query": "Represent this sentence for searching relevant passages: ", "doc": "{title}\n{text}"},
    # Google EmbeddingGemma 300M (Gemma terms), from unsloth's ungated copy of the same weights; mean pooling, two
    # dense layers, normalised; its own retrieval prompts (config_sentence_transformers.json, model card).
    "embeddinggemma": {"repo": "unsloth/embeddinggemma-300m", "pool": "mean+dense",
                       "query": "task: search result | query: ", "doc": "title: {title} | text: {text}",
                       # bfloat16 to fit beside the library conversion (model card: float32 or bfloat16, not float16).
                       "dtype": "bfloat16"},
}
MODELS["embeddinggemma-2"] = {
    # Google EmbeddingGemma 2 (Apache-2.0, not gated), the LiteRT-LM file the phone would load, run by Google's litert-lm
    # 0.19.1 (the app's version) through litert_embed.py in tools/.venv-litert. File embeddinggemma-2-740m.litertlm,
    # litert-community/embeddinggemma-2-740m-litert-lm at 2a07a303, 484,622,336 bytes, SHA-256
    # e7a8a2204b91e0f96e92960e84a09a89212e1633dcb7575a9bf3378b4df77f4c. Prompts from google/embeddinggemma-2's card.
    "repo": "litert-community/embeddinggemma-2-740m-litert-lm", "runtime": "litert",
    "query": "task: search result | query: ", "doc": "title: {title} | text: {text}"}
MODELS["qwen3-embedding-8b"] = {
    # The flagship ceiling test (owner 12-08 "Yes", "You clear space then go"): Alibaba's Qwen3-Embedding-8B, Apache-2.0,
    # first on the RTEB retrieval leaderboard in late-November 2026 snapshots. Qwen's own 4-bit file
    # (Qwen/Qwen3-Embedding-8B-GGUF, Qwen3-Embedding-8B-Q4_K_M.gguf, 4.68 GB, SHA-256
    # 3fcd3febec8b3fd64435204db75bf0dd73b91e8d0661e0331acfe7e7c3120b85), run on the CPU by llama.cpp b13083's official
    # Windows build through gguf_embed.py (last-token pooling, as the card says). 4-bit because the library conversion
    # holds most of the PC's memory. Query instruction: the card's own default for retrieval, not tuned here.
    "repo": "Qwen/Qwen3-Embedding-8B-GGUF", "runtime": "llamacpp", "dim": 4096,
    "query": "Instruct: Given a web search query, retrieve relevant passages that answer the query\nQuery:",
    "doc": "{title}\n{text}"}
FLOORS = [round(0.30 + 0.02 * i, 2) for i in range(36)]   # 0.30 .. 1.00


def vectors_file(name):
    return HERE / "out" / f"vectors-{name}.json"


class Encoder:
    def __init__(self, name):
        import torch
        self.torch, self.spec, self.name = torch, MODELS[name], name
        self.cache, self.missing = {}, []
        if self.spec.get("runtime"):
            # Vectors computed outside (litert_embed.py, gguf_embed.py); texts not there yet are collected (missing)
            # and get a zero vector, so a first run lists them and no score from it is used.
            f = vectors_file(name)
            if f.exists():
                self.cache = {t: torch.tensor(v) for t, v in json.loads(f.read_text(encoding="utf-8")).items()}
            return
        from transformers import AutoModel, AutoTokenizer
        # The files downloaded once (URLs and SHA-256 in docs/status.md); nothing is fetched here.
        cache = Path.home() / ".cache" / "huggingface" / "hub" / ("models--" + self.spec["repo"].replace("/", "--"))
        path = next((cache / "snapshots").iterdir())
        self.tok = AutoTokenizer.from_pretrained(path)
        self.model = AutoModel.from_pretrained(path, dtype=getattr(torch, self.spec.get("dtype", "float32"))).eval()
        self.dense = []
        if self.spec["pool"] == "mean+dense":
            from safetensors.torch import load_file
            for d in ("2_Dense", "3_Dense"):
                self.dense.append(load_file(str(path / d / "model.safetensors"))["linear.weight"].float())

    def encode(self, texts, batch=16):
        torch = self.torch
        if self.spec.get("runtime"):
            for t in texts:
                if t not in self.cache:
                    self.missing.append(t)
                    self.cache[t] = torch.zeros(self.spec.get("dim", 768))
            return [self.cache[t] for t in texts]
        todo = [t for t in dict.fromkeys(texts) if t not in self.cache]
        for i in range(0, len(todo), batch):
            part = todo[i:i + batch]
            enc = self.tok(part, padding=True, truncation=True, max_length=512, return_tensors="pt")
            with torch.no_grad():
                out = self.model(**enc).last_hidden_state.float()
            if self.spec["pool"] == "cls":
                vec = out[:, 0]
            else:
                mask = enc["attention_mask"].unsqueeze(-1).float()
                vec = (out * mask).sum(1) / mask.sum(1)
                for w in self.dense:
                    vec = vec @ w.T
            vec = torch.nn.functional.normalize(vec, dim=-1)
            for t, v in zip(part, vec):
                self.cache[t] = v
        return [self.cache[t] for t in texts]


def card_texts(sections, register, files):
    """sid -> (title, text) for every card the product matcher can list, read through the sections given (masked
    sections carry a shorter indexPath)."""
    cards, _ = product.build_cards(register, files, product.PARAMETERS["cardDate"])
    by_id = {(s["id"], s["sha256"], tuple(s["path"])): s for s in sections}
    out = {}
    for sid, card in product.card_sections(cards, register):
        s = by_id.get(sid)
        if s is None or sid in out:
            continue
        heading = list(s.get("indexPath", s["path"]))
        out[sid] = (" > ".join([s.get("title", "")] + heading), product.card_text(card))
    return out


def dense_ranking(encoder, question, texts):
    spec = encoder.spec
    ids = list(texts)
    docs = [spec["doc"].format(title=t, text=x) for t, x in (texts[i] for i in ids)]
    q = encoder.encode([spec["query"] + question])[0]
    vecs = encoder.encode(docs)
    scores = [float(q @ v) for v in vecs]
    return sorted(zip([measure.as_id(i) for i in ids], scores), key=lambda p: -p[1])


def listing(strict, dense, floor, k=measure.CANDIDATE_LIMIT):
    listed = list(strict[:k])
    for sid, score in dense:
        if len(listed) >= k or score < floor:
            break
        if sid not in listed:
            listed.append(sid)
    return listed


def prepare(items, encoder, sections, register, files):
    """Per item: the strict list and the dense ranking, for the item as asked and (heading questions) masked."""
    factory = product.factory
    strict_matcher = factory(sections, register=register, files=files)
    texts = card_texts(sections, register, files)
    rows = []
    for n, item in enumerate(items, 1):
        q = item["question"]
        row = {"item": item, "strict": measure.ranked(strict_matcher, q, measure.CANDIDATE_LIMIT),
               "dense": dense_ranking(encoder, q, texts)}
        if item["kind"] in questions.POSITIVE_KINDS and measure.heading_question(item):
            hidden = measure.masked(sections, q)
            row["strictMasked"] = measure.ranked(factory(hidden, register=register, files=files), q,
                                                 measure.CANDIDATE_LIMIT)
            row["denseMasked"] = dense_ranking(encoder, q, card_texts(hidden, register, files))
        rows.append(row)
        if n % 50 == 0:
            print(f"  {n}/{len(items)}", file=sys.stderr)
    return rows


def score(rows, floor, page_topics, listable):
    pos, masked, neg = [], [], []
    for r in rows:
        item = r["item"]
        listed = listing(r["strict"], r["dense"], floor)
        if item["kind"] in questions.POSITIVE_KINDS:
            pos.append(measure.score_positive(item, listed, page_topics, listable))
            if "strictMasked" in r:
                masked.append(measure.score_positive(item, listing(r["strictMasked"], r["denseMasked"], floor),
                                                     page_topics, listable))
        else:
            neg.append(measure.score_negative(item, listed))
    out = {}
    if pos:
        s = measure.positive_summary(pos)
        out["positives"] = {"units": f'{s["recallK"]["unitCount"]}/{s["recallK"]["units"]}',
                            "items": f'{s["recallK"]["itemCount"]}/{s["recallK"]["items"]}',
                            "wrongAboveRight": s["wrongAboveRight"]["itemCount"]}
    if masked:
        s = measure.positive_summary(masked)
        out["masked"] = {"units": f'{s["recallK"]["unitCount"]}/{s["recallK"]["units"]}',
                         "items": f'{s["recallK"]["itemCount"]}/{s["recallK"]["items"]}'}
    if neg:
        s = measure.negative_summary(neg)
        f = s["falseMatch"]
        out["negatives"] = {"units": f'{f["unitCount"]}/{f["units"]}', "items": f'{f["itemCount"]}/{f["items"]}'}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--model", choices=sorted(MODELS), required=True)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    args = ap.parse_args(argv)
    register, files = questions.REGISTER, questions.FILES
    sections = questions.section_universe(register, files)
    page_topics = measure.page_topics_of(register)
    listable = set(product.listable(register, files))
    encoder = Encoder(args.model)
    args.out.mkdir(parents=True, exist_ok=True)
    result = {"model": args.model, "repo": MODELS[args.model]["repo"], "floors": {}}
    sets = {"tuning": measure.load(questions.TUNING),
            "paraphrases": measure.load(PILOT / "paraphrases-tuning.jsonl")}
    prepared = {name: prepare(items, encoder, sections, register, files) for name, items in sets.items()}
    # The similarity of the best dense card, per negative item: where a floor has to sit to list nothing for it.
    negatives = [r for r in prepared["tuning"] if r["item"]["kind"] not in questions.POSITIVE_KINDS]
    result["negativeBest"] = sorted(round(r["dense"][0][1], 4) for r in negatives)
    for floor in FLOORS + [math.inf]:
        key = "strict only" if floor == math.inf else f"{floor:.2f}"
        result["floors"][key] = {name: score(rows, floor, page_topics, listable) for name, rows in prepared.items()}
    (args.out / f"{args.model}.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(f"{args.model} ({MODELS[args.model]['repo']})")
    print("floor  | negatives listing (units, items) | masked recall@5 (units, items) | lay paraphrases recall@5 (units, items) | publisher recall@5")
    for key, r in result["floors"].items():
        t, p = r["tuning"], r["paraphrases"]
        print(f'{key:>11} | {t["negatives"]["units"]:>7} {t["negatives"]["items"]:>7} | {t["masked"]["units"]:>6} '
              f'{t["masked"]["items"]:>6} | {p["positives"]["units"]:>6} {p["positives"]["items"]:>7} | '
              f'{t["positives"]["units"]}')
    best = result["negativeBest"]
    print(f"best dense similarity over the {len(best)} negative items: min {best[0]}, median {best[len(best)//2]}, "
          f"max {best[-1]}")


if __name__ == "__main__":
    main()
