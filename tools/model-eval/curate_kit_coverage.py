"""Curate a kit retrieval-coverage eval set from the GPU-generated candidate questions.

The GPU job tools/gpu/gen_eval_questions.py proposed 1-3 questions per kit page (29,693 questions over
10,132 pages). Those are RAW MATERIAL: model-written, unverified. This tool turns a small sample of them
into a careful eval set in three stages:

  select  code filters (no "this document"/figure/trivia/yes-no questions, no cover/contents/glossary
          pages, no owner-gated or historic-flagged documents), locate the page sentences that answer each
          question, then a seeded sample stratified by document and topic        -> kit-coverage-picks.json
  show    print one review batch: each question with the sentences that answer it, for a human (Claude)
          to accept with an anchor phrase copied from the page, or reject       -> decisions go in
          kit-coverage-review.tsv  (id <TAB> A <TAB> anchor   |   id <TAB> R <TAB> reason)
  build   verify every accepted anchor is a word-for-word substring of the page text the generator saw
          (fail-closed: a non-verbatim anchor is dropped, never fixed up), verify every trap question's key
          terms never co-occur on any kit page, split tuning / frozen holdout by topic
                                              -> kit-coverage-v1.json, kit-coverage-v1-holdout.json

Output uses KitRetrievalEvalTest's kit-questions.json schema (cases: id, topic, question, expected_file,
expected_phrase; traps have both null), so it runs on the merged on-device harness unchanged.
Never tune retrieval on the holdout file.

  python -I tools/model-eval/curate_kit_coverage.py select            # round 1 (kc001-kc142)
  python -I tools/model-eval/curate_kit_coverage.py select --append   # round 2 (kc143-kc270), stricter
  python -I tools/model-eval/curate_kit_coverage.py show 0 25
  python -I tools/model-eval/curate_kit_coverage.py build
Both selects are seeded, so running them in order rebuilds kit-coverage-picks.json exactly.
"""

import argparse
import collections
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "tools" / "kit" / ".textcache"
# Phone-faithful text: PdfBox-Android on the host JVM, made by tools/pdftext (pdftext-parity-1). The phone's
# extraction differs from the PC cache (e.g. adjacent columns interleaved into a sentence), so every anchor must
# also be found here, or the device test would score a false MISS.
PHONE_CACHE = ROOT / "tools" / "kit" / ".textcache-pdfbox"
KIT = ROOT / "tools" / "kit" / "docs"
CAND = ROOT / "tools" / "gpu" / "out" / "candidate-questions.jsonl"
MANIFEST = ROOT / "tools" / "kit" / "sources.json"
HERE = Path(__file__).resolve().parent
PICKS = HERE / "kit-coverage-picks.json"
REVIEW = HERE / "kit-coverage-review.tsv"
TRAPS = HERE / "kit-coverage-traps.json"
OUT_TUNE = HERE / "kit-coverage-v1.json"
OUT_HOLD = HERE / "kit-coverage-v1-holdout.json"

SEEN_CHARS = 4500            # gen_eval_questions.py showed the model page_text[:4500]
SECTION_CHARS = 3500         # same section split as the generator for .md/.txt sources
SEED = 20261128
HOLDOUT_SHARE = 0.4
TOPIC_CAP = {"electronics": 18}

TOPICS = [
    (r"Heat-Stress|Cold-Weather|Altitude|Drowning|Frostbite|Hypothermia|Snakebite|Spider", "environmental-injury"),
    (r"AFRRI|02\.83|02\.85|Potassium-Iodide|Nuclear-Detonation", "cbrn"),
    (r"TCCC|JTS-CPG|Basic-Emergency-Care", "trauma-care"),
    (r"Ships-Medicine|Pregnancy|Essential-Medicines|NCCIH|Holistic", "general-medicine"),
    (r"Water|Waste|Sanitation|Hygiene", "water-sanitation"),
    (r"NEETS-Module-1[07]|NIFOG|FCC|NCVEC|SAME-Codes|USCG", "radio-comms"),
    (r"NEETS", "electronics"),
    (r"Land-Navigation|Map-Symbols|ATAK", "navigation"),
    (r"IRPG|Are-You-Ready", "incident-response"),
    (r"Rabbit|Poultry|Canning|FSIS", "food-production"),
    (r"Forest-Products|Mushrooms", "foraging"),
    (r"Idaho", "hunting-fishing-regs"),
]

Q_BAD = re.compile(r"""
    \b(this|the)\s+(page|document|manual|text|chapter|section|passage|book|guide|publication|handbook|module|
        appendix|article|source|pamphlet|placard)\b
  | \baccording\s+to\b | \bauthors?\b | \bmentioned\b | \bthe\s+following\b
  | \b(listed|shown|described|given|noted|stated)\s+(above|below|here)\b
  | \b(figure|fig\.|table|illustration|diagram|chart|photo(graph)?|image|picture|pictured|drawing|caption|
        graph|label(l?ed)?)\b
  | \b(phone|telephone|fax|e-?mail|website|web\s*site|url|address|isbn|copyright|edition|published|publisher|
        stock\s+number|nsn|form\s+number|page\s+number|paragraph|acronym|abbreviation|stands?\s+for)\b
  | \b(question|exercise|quiz|example|review)\b
""", re.I | re.X)
# Added for round 2 after round-1 review showed these mark admin trivia; round 1 is reproduced without them.
Q_ADMIN = re.compile(r"\b(osut|acft|examination|briefing|jurisdictions?|nomenclature|vanity|eoc|master)\b", re.I)
DISTINCT_SHARE = 0.8   # another document's page holding this share of the question's words also answers it
YES_NO = re.compile(r"^(is|are|does|do|can|could|should|will|would|has|have|was|were|did|may|must)\b", re.I)
HEADING = re.compile(r"^((table\s+of\s+)?contents|index|glossary|references|bibliography|acknowledg\w*|"
                     r"foreword|preface|summary\s+of\s+changes)\b", re.I)

STOP = set("""a an the of to in on for and or with by from at as is are be was were what which who whom whose
when where why how do does did can could should would will may might must shall that this these those it its
into about over under than then there their they them you your yours we our us he she his her if not no any
each per such other more most less least many much some all also only between during before after while used
use using called name named give list type types kind way ways one two""".split())


def words(s):
    return [w for w in re.findall(r"[a-z0-9]+", s.lower()) if len(w) >= 3 and w not in STOP]


def stems(s):
    return {w[:5] for w in words(s)}


def norm(s):
    return re.sub(r"\s+", " ", s).strip().casefold()


def sections(text):
    blocks = re.split(r"\n(?=#{1,6} )|\n\s*\n", text)
    cur = ""
    for b in blocks:
        if cur and len(cur) + len(b) > SECTION_CHARS:
            yield cur
            cur = ""
        cur += b + "\n\n"
    if cur.strip():
        yield cur


def page_texts():
    """Reproduce gen_eval_questions.pages() exactly, so (doc, page) means the text the model saw."""
    out = {}
    for f in sorted(CACHE.glob("*.txt")):
        doc = f.name[:-4]
        raw = f.read_text(encoding="utf-8", errors="replace")
        parts = raw.split("\f") if (doc.lower().endswith(".pdf") or "\f" in raw) else list(sections(raw))
        for i, text in enumerate(parts, start=1):
            text = re.sub(r"[ \t]+", " ", text).strip()
            if len(text) >= 200:
                out[(doc, i)] = text
    return out


def phone_text(doc):
    """The whole document as the phone extracts it (normalized), or None if no phone-faithful text exists."""
    cached = PHONE_CACHE / (doc + ".txt")
    if cached.is_file():
        return norm(cached.read_text(encoding="utf-8", errors="replace").replace("\f", " "))
    source = KIT / doc
    if source.suffix.lower() in (".md", ".txt") and source.is_file():
        return norm(source.read_text(encoding="utf-8", errors="replace"))   # the phone indexes these as is
    return None


def topic_of(doc):
    for pattern, topic in TOPICS:
        if re.search(pattern, doc):
            return topic
    return None


def eligible_docs():
    entries = {e["file"].split("/")[-1]: e for e in json.loads(MANIFEST.read_text(encoding="utf-8"))["entries"]}
    return {d for d, e in entries.items() if "historic" not in (e.get("flags") or [])}


def bad_page(text, page, doc_pages, is_pdf):
    if is_pdf and doc_pages >= 10 and page <= 2:
        return "cover"
    if len(re.findall(r"\.{4,}|(?:\. ){4,}", text)) >= 3:
        return "contents"
    if any(HEADING.match(line.strip()) for line in text.splitlines()[:3]):
        return "front-back-matter"
    if sum(c.isalpha() for c in text) / len(text) < 0.6:
        return "low-alpha"
    return None


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?;:])\s+|\n+", text) if len(s.strip()) >= 25]


def locate(question, text):
    q = stems(question)
    if len(q) < 2:
        return 0.0, []
    scored = []
    for s in sentences(text[:SEEN_CHARS]):
        hit = len(q & stems(s))
        if hit:
            scored.append((hit / len(q), s))
    scored.sort(key=lambda x: -x[0])
    return (scored[0][0] if scored else 0.0), [s for _, s in scored[:3]]


def word_index(texts):
    """stem -> pages containing it, over EVERY cached document (gated and historic ones are on the device too)."""
    index = collections.defaultdict(set)
    for key, text in texts.items():
        for st in stems(text):
            index[st].add(key)
    return index


def elsewhere(question, doc, index):
    """The best page of ANOTHER document holding most of the question's words, or None. A question that another
    manual also answers would score a false MISS on a one-expected-file harness, so it is not distinctive."""
    q = stems(question)
    if len(q) < 3:
        return None
    hits = collections.Counter()
    for st in q:
        for key in index.get(st, ()):
            if key[0] != doc:
                hits[key] += 1
    if not hits:
        return None
    key, n = hits.most_common(1)[0]
    return (key, round(n / len(q), 2)) if n >= DISTINCT_SHARE * len(q) else None


def select(a):
    texts = page_texts()
    index = word_index(texts)
    existing = json.loads(PICKS.read_text(encoding="utf-8")) if a.append else []
    taken = {norm(p["question"]) for p in existing}
    taken_pages = {(p["doc"], p["page"]) for p in existing}
    ok_docs = eligible_docs()
    reasons = collections.Counter()
    pool = collections.defaultdict(list)
    records = [json.loads(line) for line in CAND.read_text(encoding="utf-8").splitlines()]
    pages_per_doc = collections.Counter(r["doc"] for r in records)
    seen_q = set()
    for r in records:
        doc, page = r["doc"], r["page"]
        if doc not in ok_docs:
            reasons["doc-gated-or-historic"] += len(r["questions"])
            continue
        topic = topic_of(doc)
        text = texts.get((doc, page))
        if topic is None or text is None:
            reasons["no-topic-or-page"] += len(r["questions"])
            continue
        why = bad_page(text, page, pages_per_doc[doc], doc.lower().endswith(".pdf"))
        if why:
            reasons["page-" + why] += len(r["questions"])
            continue
        for q in r["questions"]:
            q = q.strip().strip('"').strip()
            n = len(q.split())
            if not q.endswith("?") or not 6 <= n <= 24:
                reasons["q-shape"] += 1
            elif YES_NO.match(q):
                reasons["q-yes-no"] += 1
            elif Q_BAD.search(q) or (a.append and Q_ADMIN.search(q)):
                reasons["q-doc-ref-visual-trivia"] += 1
            elif norm(q) in seen_q or norm(q) in taken:
                reasons["q-duplicate-or-already-picked"] += 1
            else:
                score, sents = locate(q, text)
                qs = stems(q)
                if score < (0.8 if a.append else 0.6):
                    reasons["q-answer-not-located"] += 1
                elif a.append and (sents[0].rstrip().endswith(":") or len(sents[0]) < 40):
                    reasons["q-answer-in-list-or-heading"] += 1     # the answer is the list/table that follows
                elif a.append and any(s.rstrip().endswith("?") and len(qs & stems(s)) >= 0.9 * len(qs)
                                      for s in sents):
                    reasons["q-circular"] += 1                     # copied from a review question on the page
                elif a.append and elsewhere(q, doc, index):
                    reasons["q-non-distinctive"] += 1
                else:
                    seen_q.add(norm(q))
                    pool[doc].append({"doc": doc, "page": page, "topic": topic, "question": q,
                                      "score": round(score, 2), "sentences": sents})
    rng = random.Random(SEED + (1 if a.append else 0))
    picks, per_topic = [], collections.Counter(p["topic"] for p in existing)
    for doc in sorted(pool):
        quota = max(1, min(4, round(pages_per_doc[doc] / 50)))
        cands = pool[doc][:]
        rng.shuffle(cands)
        if a.append:
            cands.sort(key=lambda c: -c["score"])   # stable: best-located first, random within a score
        used_pages = {pg for d, pg in taken_pages if d == doc}
        for c in cands:
            if quota == 0 or per_topic[c["topic"]] >= TOPIC_CAP.get(c["topic"], 10 ** 6) * (2 if a.append else 1):
                break
            if c["page"] in used_pages:
                continue
            used_pages.add(c["page"])
            picks.append(c)
            per_topic[c["topic"]] += 1
            quota -= 1
    for i, p in enumerate(picks, start=len(existing) + 1):
        p["id"] = f"kc{i:03d}"
        p["round"] = 2 if a.append else 1
    PICKS.write_text(json.dumps(existing + picks, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("filtered out:", dict(reasons))
    missing = sorted(d for d in ok_docs & set(pages_per_doc) if d not in pool)
    print(f"eligible docs with no usable question ({len(missing)}):", [m[:50] for m in missing])
    print(f"eligible pool: {sum(map(len, pool.values()))} questions over {len(pool)} docs")
    print(f"picked {len(picks)} for review -> {PICKS.name}")
    print("per topic:", dict(sorted(per_topic.items())))


def show(a):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    picks = json.loads(PICKS.read_text(encoding="utf-8"))
    index = word_index(page_texts())
    for p in picks[a.start:a.end]:
        other = elsewhere(p["question"], p["doc"], index)
        flag = f"  !! ALSO ON {other[0][0][:45]} p{other[0][1]} ({other[1]})" if other else ""
        print(f"[{p['id']}] {p['doc'][:60]} p{p['page']} | {p['topic']} | {p['score']}{flag}")
        print(f"Q: {p['question']}")
        for i, s in enumerate(p["sentences"], start=1):
            print(f"  {i}) {s[:300]}")
        print()


def build(_):
    texts = page_texts()
    picks = {p["id"]: p for p in json.loads(PICKS.read_text(encoding="utf-8"))}
    accepted, rejected, problems = [], 0, []
    for n, line in enumerate(REVIEW.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip() or line.startswith("#"):
            continue
        pid, verdict, value = (line.split("\t") + ["", ""])[:3]
        p = picks.get(pid)
        if p is None:
            problems.append(f"line {n}: unknown id {pid}")
            continue
        if verdict == "R":
            rejected += 1
            continue
        anchor = value.strip()
        page = norm(texts[(p["doc"], p["page"])][:SEEN_CHARS])
        if not re.fullmatch(r"[A-Za-z0-9 ,.%()/'+=&°-]+", anchor):
            problems.append(f"{pid}: anchor has characters the device extractor may render differently: {anchor!r}")
        elif not 3 <= len(anchor.split()) <= 12 or "- " in anchor:
            problems.append(f"{pid}: anchor must be 3-12 words with no line-break hyphen: {anchor!r}")
        elif norm(anchor) not in page:
            problems.append(f"{pid}: anchor is not word-for-word on {p['doc']} p{p['page']}: {anchor!r}")
        elif not (KIT / p["doc"]).is_file():
            problems.append(f"{pid}: {p['doc']} is not in tools/kit/docs")
        elif (phone := phone_text(p["doc"])) is None:
            problems.append(f"{pid}: no phone-faithful text for {p['doc']} (run tools/pdftext/extract.py)")
        elif norm(anchor) not in phone:
            problems.append(f"{pid}: anchor is not in the phone's (PdfBox) text of {p['doc']}: {anchor!r}")
        else:
            accepted.append({"id": pid, "topic": p["topic"], "question": p["question"],
                             "expected_file": p["doc"], "expected_phrase": anchor, "source_page": p["page"]})
    traps = json.loads(TRAPS.read_text(encoding="utf-8"))
    page_norms = [norm(t) for t in texts.values()]
    trap_cases = []
    for i, t in enumerate(traps, start=1):
        terms = [norm(x) for x in t["absent_terms"]]
        clash = next((k for k, pt in zip(texts, page_norms) if all(x in pt for x in terms)), None)
        if clash:
            problems.append(f"trap {i}: all of {t['absent_terms']} co-occur on {clash[0]} p{clash[1]}")
        else:
            trap_cases.append({"id": f"kt{i:02d}", "topic": "unanswerable", "question": t["question"],
                               "expected_file": None, "expected_phrase": None})
    for p in problems:
        print("DROPPED", p)
    index = word_index(texts)
    for c in accepted:
        other = elsewhere(c["question"], c["expected_file"], index)
        if other:
            print(f"CHECK {c['id']}: another document may also answer it: {other[0][0]} p{other[0][1]} ({other[1]})")
    rng = random.Random(SEED)
    by_topic = collections.defaultdict(list)
    for c in accepted + trap_cases:
        by_topic[c["topic"]].append(c)
    tune, hold = [], []
    for topic in sorted(by_topic):
        cs = by_topic[topic]
        rng.shuffle(cs)
        k = round(len(cs) * HOLDOUT_SHARE)
        hold += cs[:k]
        tune += cs[k:]
    about = ("Kit retrieval-coverage eval, curated by Claude 2026-11-28 from GPU-generated candidate questions "
             "(tools/model-eval/curate_kit_coverage.py; review decisions in kit-coverage-review.tsv). Every "
             "expected_phrase is a word-for-word substring of the page the question came from. Same schema as "
             "kit-questions.json, for KitRetrievalEvalTest.")
    for path, cases, note in ((OUT_TUNE, tune, "TUNING set."),
                              (OUT_HOLD, hold, "FROZEN HOLDOUT: measure on it, never tune retrieval on it.")):
        cases.sort(key=lambda c: c["id"])
        path.write_text(json.dumps({"about": f"{about} {note}", "cases": cases}, indent=1, ensure_ascii=False)
                        + "\n", encoding="utf-8")
    print(f"reviewed: {len(accepted) + rejected + len([p for p in problems if not p.startswith('trap')])} "
          f"accepted {len(accepted)}, rejected {rejected}, dropped {len(problems)}; traps kept {len(trap_cases)}")
    print(f"{OUT_TUNE.name}: {len(tune)} cases | {OUT_HOLD.name}: {len(hold)} cases")
    print("per topic (tune/holdout):", {t: (sum(c['topic'] == t for c in tune), sum(c['topic'] == t for c in hold))
                                        for t in sorted(by_topic)})
    return 1 if problems else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sel = sub.add_parser("select")
    sel.add_argument("--append", action="store_true",
                     help="round 2: add new picks (stricter: answer fully located, distinctive) after the existing ones")
    s = sub.add_parser("show")
    s.add_argument("start", type=int)
    s.add_argument("end", type=int)
    sub.add_parser("build")
    a = ap.parse_args()
    return {"select": select, "show": show, "build": build}[a.cmd](a) or 0


if __name__ == "__main__":
    sys.exit(main())
