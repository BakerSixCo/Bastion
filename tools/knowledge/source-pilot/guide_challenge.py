"""guide-challenge-1 (docs/chatgpt-tasks/guide-challenge-1-plan.md): a bigger sealed test for the Guides topic filter.

Three parts, each unit with four wordings (keyword, question, spoken, misspelled):
  uncovered  a topic no register page holds (questions.check_topic) and the blind auditor finds no page for: nothing
             should be listed
  lay        a situation written for one Guides page: the page, or one sharing a register topic name, should be in
             the first 5, and the blind auditor must also pick one of them
  detail     a covered subject with a detail no page mentions beside it (questions.near_miss): a heldBy page should be
             in the first 5

guide-challenge-1's writer and auditor were fresh Claude Sonnet agents (briefs in guide-challenge/); guide-challenge-2's
parts B and C are written by local Qwen2.5-14B (guide-challenge/qwen_writer.py), part A by Gemini through agy
(guide-challenge/gemini_topics.py), both from the same brief, each raw object naming its writer; its auditor is a fresh
blind Claude agent. The
person tuning the filter never reads a sealed set: build and measure print counts only, and measure refuses a sealed
set without a committed freeze file whose SHA-256 matches. --set-name picks the set (seed, sealed file, raw folder,
manifest, freeze file); the default is guide-challenge-1, unchanged.

    PY=tools/.venv-docling/Scripts/python
    $PY -I tools/knowledge/source-pilot/guide_challenge.py inputs --out DIR        # pages and domains for the agents
    $PY -I ... [--set-name NAME] audit-input [--raw DIR]                           # the auditor's mixed question list
    $PY -I ... [--set-name NAME] build [--raw DIR] [--pilot] [--exclude-raw DIR ...]
    $PY -I ... measure --set FILE [--freeze FILE] [--candidate path.py:factory]
"""
import argparse
import collections
import hashlib
import json
import random
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import matcher  # noqa: E402
import questions  # noqa: E402

SEED = "guide-challenge-1 2026-12-08"
SHAPES = ("keyword", "question", "spoken")          # written; the bars count these
TYPO = "misspelled"                                  # made by code from the question; reported, no bar
PARTS = ("uncovered", "lay", "detail")
DETAIL_KINDS = ("population", "medicine", "condition", "symptom", "place", "gear")
SEALED_SET = HERE / ".sealed" / "guide-challenge-1.jsonl"
PILOT_SET = HERE / "guide-challenge-pilot.jsonl"
MANIFEST = HERE / "guide-challenge-manifest.json"
PILOT_MANIFEST = HERE / "guide-challenge-pilot-manifest.json"
DOMAINS_DOC = ROOT / "docs" / "library-goal.md"
BRIEFS = HERE / "guide-challenge"
PLAN = "docs/chatgpt-tasks/guide-challenge-1-plan.md"
DECOYS = ROOT / "tools" / "knowledge" / "guide-tags" / "decoys.json"

# Each sealed set: its seed (audit order, misspellings), sealed file, raw folder, manifest, freeze file and plan. A
# later set also excludes the earlier sets' raw topics and wordings, every existing question set's topics (fresh slots
# too) and the hidden "not covered" entries' names (guide_tags), and marks topics near a hidden entry (decoyTopic).
SETS = {
    "guide-challenge-1": {"seed": SEED, "set": ".sealed/guide-challenge-1.jsonl", "raw": ".sealed/raw",
                          "manifest": "guide-challenge-manifest.json", "freeze": "guide-challenge-freeze.json",
                          "plan": PLAN, "excludeRaw": [], "freshSlots": False, "decoys": False},
    "guide-challenge-2": {"seed": "guide-challenge-2 2026-12-09", "set": ".sealed/guide-challenge-2.jsonl",
                          "raw": ".sealed/raw-2", "manifest": "guide-challenge-2-manifest.json",
                          "freeze": "guide-challenge-2-freeze.json", "plan": "docs/chatgpt-tasks/guide-challenge-2-plan.md",
                          "excludeRaw": ["guide-challenge/pilot-raw", ".sealed/raw"], "freshSlots": True, "decoys": True},
    "guide-challenge-3": {"seed": "guide-challenge-3 2026-12-09", "set": ".sealed/guide-challenge-3.jsonl",
                          "raw": ".sealed/raw-3", "manifest": "guide-challenge-3-manifest.json",
                          "freeze": "guide-challenge-3-freeze.json", "plan": "docs/chatgpt-tasks/guide-challenge-3-plan.md",
                          "excludeRaw": ["guide-challenge/pilot-raw", ".sealed/raw", ".sealed/raw-2"], "freshSlots": True,
                          "decoys": True},
    "guide-challenge-4": {"seed": "guide-challenge-4 2026-12-09", "set": ".sealed/guide-challenge-4.jsonl",
                          "raw": ".sealed/raw-4", "manifest": "guide-challenge-4-manifest.json",
                          "freeze": "guide-challenge-4-freeze.json", "plan": "docs/chatgpt-tasks/guide-challenge-4-plan.md",
                          "excludeRaw": ["guide-challenge/pilot-raw", ".sealed/raw", ".sealed/raw-2", ".sealed/raw-3"],
                          "freshSlots": True, "decoys": True, "layPerPage": 5},
    # guide-challenge-5's calibration set (docs/chatgpt-tasks/guide-challenge-5-plan.md): unsealed and committed, for
    # tuning the second door only. Three writer families in their own raw files (topics-<writer>.json,
    # lay-<writer>.json), uncovered topics of three kinds, no audit by agents (Claude reads it: the error analysis),
    # and the Gemini dev set's wordings and uncovered topics excluded too. Writer logs and replies stay out of git
    # (tools/gpu/out/).
    "guide-door-calib": {"seed": "guide-door-calib 2026-12-09", "set": "../guide-door/calib/calib.jsonl",
                         "raw": "../guide-door/calib/raw", "manifest": "../guide-door/calib/manifest.json",
                         "freeze": None, "plan": "docs/chatgpt-tasks/guide-challenge-5-plan.md",
                         "excludeRaw": ["guide-challenge/pilot-raw", ".sealed/raw", ".sealed/raw-2", ".sealed/raw-3",
                                        ".sealed/raw-4"],
                         "freshSlots": True, "decoys": True, "layPerPage": 2, "audited": False, "sealed": False,
                         "topicKinds": True, "excludeDev": True, "perWriterFiles": True,
                         "work": "../../gpu/out/guide-door-calib"},
    # guide-challenge-5 (plan and its amendment 12-10): the door's sealed set. Three writer families in their own raw
    # files, every part; uncovered topics by kind (kindKeep kept per domain for named and described, per page for
    # sibling: at most 80 + 80 + 57 = 217 a family against the plan's 200, at least half hard); 3 lay units per page
    # per family; details 1 per page in a seeded page order until 25 a family. Stopping rule (fixed before writing):
    # one first pass and one top-up pass per family and part. Calibration and every earlier set are excluded; the
    # writers' state and replies stay under .sealed/ (raw-5/work/).
    "guide-challenge-5": {"seed": "guide-challenge-5 2026-12-10", "set": ".sealed/guide-challenge-5.jsonl",
                          "raw": ".sealed/raw-5", "manifest": "guide-challenge-5-manifest.json",
                          "freeze": "guide-challenge-5-freeze.json", "plan": "docs/chatgpt-tasks/guide-challenge-5-plan.md",
                          "excludeRaw": ["guide-challenge/pilot-raw", ".sealed/raw", ".sealed/raw-2", ".sealed/raw-3",
                                         ".sealed/raw-4", "../guide-door/calib/raw"],
                          "freshSlots": True, "decoys": True, "layPerPage": 3, "topicKinds": True, "excludeDev": True,
                          "perWriterFiles": True, "kindKeep": {"named": 2, "described": 2, "sibling": 1},
                          "detailPerPage": 1, "detailPerFamily": 25, "work": ".sealed/raw-5/work"},
}
SET_NAME = "guide-challenge-1"
TOPIC_KINDS = ("named", "sibling", "described")     # guide-challenge-5: uncovered topics by kind (plan, calibration)
DEV = ROOT / "tools" / "knowledge" / "guide-tags" / "dev-gemini.jsonl"


def use_set(name):
    """Point the module's set paths and seed at one sealed set (guide-challenge-1 is the default, as before)."""
    global SET_NAME, SEED, SEALED_SET, MANIFEST, FREEZE, PLAN
    cfg = SETS[name]
    SET_NAME, SEED, PLAN = name, cfg["seed"], cfg["plan"]
    SEALED_SET, MANIFEST = HERE / cfg["set"], HERE / cfg["manifest"]
    FREEZE = HERE / cfg["freeze"] if cfg.get("freeze") else None
    return cfg


def dev_exclusions():
    """(folded wordings, folded uncovered questions) of the Gemini dev set (tools/knowledge/guide-tags/), for sets that
    exclude it: no wording may repeat one of its lines, and no topic may have a key term in one of its uncovered lines."""
    rows = [json.loads(x) for x in DEV.read_text(encoding="utf-8").splitlines() if x.strip()] if DEV.exists() else []
    return ({questions.fold(r.get("q", "")) for r in rows},
            [questions.fold(r.get("q", "")) for r in rows if r.get("page") == "NONE"])


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ---------------------------------------------------------------------------------------------------------------
# Inputs for the agents

def guide_pages(register=questions.REGISTER, files=questions.FILES):
    """The 57 Guides pages (carded, with section rows, as guide_test.pages): id, title, topic names, headings."""
    entries = json.loads(Path(register).read_text(encoding="utf-8"))["entries"]
    heads = collections.defaultdict(list)
    for s in questions.section_universe(register, files):
        for name in s["path"]:
            if name not in heads[s["id"]]:
                heads[s["id"]].append(name)
    return [{"id": e["id"], "title": e["title"], "topics": list(e["topics"]), "headings": heads[e["id"]]}
            for e in entries if not questions.withheld(e) and e["id"] in heads]


def domains(doc=DOMAINS_DOC):
    """The library's 36 domains: [{domain, subjects}] from library-goal.md's "### N. Name" sections."""
    out, current = [], None
    for line in Path(doc).read_text(encoding="utf-8").splitlines():
        m = re.match(r"^### (\d+\. .+?)\s*$", line)
        if m:
            current = {"domain": m.group(1), "subjects": []}
            out.append(current)
        elif current is not None and line.startswith("* "):
            current["subjects"].append(line[2:].strip())
        elif line.startswith("## "):
            current = None
    return out


def cmd_inputs(args):
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    pages = guide_pages()
    (out / "pages.json").write_text(json.dumps([{k: p[k] for k in ("id", "title", "topics")} for p in pages],
                                               indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "pages-full.json").write_text(json.dumps(pages, indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "domains.json").write_text(json.dumps(domains(), indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"inputs: {len(pages)} pages, {len(domains())} domains -> {out}")
    return 0


# ---------------------------------------------------------------------------------------------------------------
# Writer output, auditor input

def read_raw(raw):
    """(topics, lay, detail): each the concatenation of NAME.json or NAME-*.json in file-name order (several writer
    agents may each write one file)."""
    raw = Path(raw)
    def load(name):
        files = sorted(raw.glob(f"{name}.json")) + sorted(raw.glob(f"{name}-*.json"))
        return [row for f in files for row in json.loads(f.read_text(encoding="utf-8"))]
    return load("topics"), load("lay"), load("detail")


def read_audit(raw):
    """{qid: pages} from audit.json or audit-*.json (not audit-questions*.json)."""
    out = {}
    for f in sorted(Path(raw).glob("audit*.json")):
        if f.name.startswith("audit-questions"):
            continue
        for a in json.loads(f.read_text(encoding="utf-8")):
            out[a["qid"]] = list(a.get("pages") or [])
    return out


def audit_questions(topics, lay):
    """The auditor's list: each uncovered topic's and each lay situation's question wording, mixed by a fixed seed so
    the auditor cannot tell which part a question came from. qid = part letter + index."""
    rows = [{"qid": f"u{i}", "question": t.get("question", "")} for i, t in enumerate(topics)]
    rows += [{"qid": f"l{i}", "question": s.get("question", "")} for i, s in enumerate(lay)]
    random.Random(SEED + "|audit").shuffle(rows)
    return rows


def cmd_audit_input(args):
    topics, lay, _ = read_raw(args.raw)
    rows = audit_questions(topics, lay)
    n = max(1, args.parts)
    for k in range(n):
        name = "audit-questions.json" if n == 1 else f"audit-questions-{k + 1}.json"
        (Path(args.raw) / name).write_text(json.dumps(rows[k::n], indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"audit-input: {len(rows)} questions in {n} file(s)")
    return 0


# ---------------------------------------------------------------------------------------------------------------
# Shapes

def spoken(text):
    """What the offline recognizer gives: lower case, no punctuation (apostrophes kept), single spaces."""
    return " ".join(re.sub(r"[^a-z0-9' ]+", " ", text.lower().replace("’", "'")).split())


ROWS = ("qwertyuiop", "asdfghjkl", "zxcvbnm")
OFFSET = (0.0, 0.25, 0.75)
KEY_AT = {c: (r, i + OFFSET[r]) for r, row in enumerate(ROWS) for i, c in enumerate(row)}
NEIGHBOURS = {c: sorted(d for d, (r2, x2) in KEY_AT.items() if d != c and abs(r2 - r) <= 1 and abs(x2 - x) <= 1.0)
              for c, (r, x) in KEY_AT.items()}


def typo_word(word, rng):
    """One synthetic typo in an interior letter: dropped, doubled, swapped with the next, or a keyboard neighbour."""
    for _ in range(20):
        op = rng.choice(("drop", "double", "swap", "neighbour"))
        i = rng.randrange(1, len(word) - 1)
        if op == "drop":
            out = word[:i] + word[i + 1:]
        elif op == "double":
            out = word[:i] + word[i] + word[i:]
        elif op == "swap":
            out = word[:i] + word[i + 1] + word[i] + word[i + 2:]
        else:
            near = NEIGHBOURS.get(word[i])
            if not near:
                continue
            out = word[:i] + rng.choice(near) + word[i + 1:]
        if out != word:
            return out, op
    return None, None


def misspell(question, unit):
    """(misspelled question, the word, the typo, the operation) or None: one typo in the longest content word (4+
    letters, not a function word; the first on ties), seeded by the unit id."""
    words = [(m.start(), m.group()) for m in re.finditer(r"[A-Za-z]+", question)]
    content = [(s, w) for s, w in words if len(w) >= 4 and w.lower() not in matcher.FUNCTION_WORDS]
    if not content:
        return None
    start, word = max(content, key=lambda sw: (len(sw[1]), -sw[0]))
    bad, op = typo_word(word.lower(), random.Random(f"{SEED}|{unit}"))
    if bad is None:
        return None
    return question[:start] + bad + question[start + len(word):], word.lower(), bad, op


# ---------------------------------------------------------------------------------------------------------------
# Build

def contains_any(terms, text):
    folded = questions.fold(text)
    return any(questions.term_pattern(t).search(folded) for t in terms)


def overlaps(terms, others):
    """Two key-term lists name the same thing: a term of one matches inside a term of the other (whole words)."""
    plain = lambda t: t.rstrip("*")
    return any(questions.term_pattern(a).search(plain(b)) or questions.term_pattern(b).search(plain(a))
               for a in terms for b in others)


def wordings(row):
    return {s: str(row.get(s) or "").strip() for s in SHAPES}


def exclusions(exclude_raw=(), fresh_slots=False):
    """(topic terms, wordings) a new set must not repeat: the existing question sets' topic terms (tuning and holdout;
    with fresh_slots the fresh families' too), and each excluded raw folder's topic terms and lay/detail wordings."""
    slots = questions.TOPIC_SLOTS + (questions.FRESH_TOPIC_SLOTS if fresh_slots else [])
    terms = {questions.fold(x) for slot in slots for x in slot["terms"]}
    text = set()
    for raw in exclude_raw or ():
        et, el, ed = read_raw(raw)
        terms |= {questions.fold(x) for t in et for x in t.get("terms", [])}
        text |= {questions.fold(r.get(s, "")) for r in el + ed for s in SHAPES}
    return terms, text


def decoys(path=DECOYS):
    """guide_tags' hidden "not covered" entries: [(folded name, [folded examples])]."""
    return [(questions.fold(d["name"]), [questions.fold(x) for x in d.get("examples", [])])
            for d in json.loads(Path(path).read_text(encoding="utf-8"))]


def near_decoy(terms, hidden):
    """(names a hidden entry, near one): a key term overlaps a hidden entry's name; or overlaps its name or is in
    one of its examples (decoyTopic: the tuned search has seen this topic's neighbourhood)."""
    names = overlaps(terms, [name for name, _ in hidden])
    return names, names or any(contains_any(terms, x) for _, examples in hidden for x in examples)


def variants(part, unit, row, right, extra):
    if "writer" in row:                              # guide-challenge-2: results per writer family too
        extra = dict(extra, writer=row["writer"])
    w = wordings(row)
    w["spoken"] = spoken(w["spoken"])
    items = [dict(part=part, unit=unit, shape=s, question=w[s], right=right, **extra) for s in SHAPES]
    m = misspell(w["question"], unit)
    if m:
        items.append(dict(part=part, unit=unit, shape=TYPO, question=m[0], right=right,
                          typo={"word": m[1], "as": m[2], "op": m[3]}, **extra))
    return items, bool(m)


def build(raw, all_pages, gpages, exclude_raw=None, fresh_slots=False, hidden=None, audited=True, kinds=False,
          dev=False):
    """(items, counts, dropped). all_pages: questions.pilot_pages of every register entry; gpages: guide_pages();
    exclude_raw: a raw folder or a list of them; hidden: decoys() for a set that must avoid the hidden entries.
    audited=False (the calibration set) skips the blind auditor's checks; kinds=True requires each topic's kind
    (TOPIC_KINDS): a described topic's wordings hold none of its key terms, the others' each hold one; dev=True also
    excludes the Gemini dev set's wordings and any topic with a key term in one of its uncovered lines."""
    topics, lay, detail = read_raw(raw)
    audit = read_audit(raw) if audited else {}
    gids = {p["id"] for p in gpages}
    topics_of = {p["id"]: set(p["topics"]) for p in gpages}
    # Every topic is new: none overlaps the existing question sets' topics (tuning and holdout) or the excluded raw
    # folders' (the pilot's; for a later set the earlier sets' too).
    if isinstance(exclude_raw, (str, Path)):
        exclude_raw = [exclude_raw]
    excluded_terms, excluded_text = exclusions(exclude_raw, fresh_slots)
    dev_text, dev_uncovered = dev_exclusions() if dev else (set(), [])
    excluded_text = excluded_text | dev_text
    if dev and hidden:
        excluded_text |= {x for _, examples in hidden for x in examples}
    dropped = collections.Counter()
    by_writer = collections.defaultdict(collections.Counter)    # guide-challenge-2: what each writer lost
    items, seen_text, seen_terms = [], set(), set()
    typo_missing = collections.Counter()

    def fresh(row):
        texts = {questions.fold(v) for v in wordings(row).values()}
        if any(not t for t in texts):
            return "a wording is empty"
        if texts & (seen_text | excluded_text):
            return "same wording as another unit or the pilot"
        return None

    n = 0
    for i, t in enumerate(topics):
        terms = [questions.fold(x) for x in t.get("terms", []) if str(x).strip()]
        reason = fresh(t)
        if not reason and not terms:
            reason = "no key terms"
        if not reason and overlaps(terms, excluded_terms):
            reason = "overlaps a topic of the existing question sets or the pilot"
        named, near = near_decoy(terms, hidden) if hidden else (False, None)
        if not reason and named:
            reason = "overlaps a hidden not-covered entry's name"
        if not reason and overlaps(terms, seen_terms):
            reason = "overlaps an earlier topic"
        if not reason and any(contains_any(terms, x) for x in dev_uncovered):
            reason = "a key term is in an uncovered line of the dev set"
        kind = t.get("kind", "named") if kinds else None
        if not reason and kinds and kind not in TOPIC_KINDS:
            reason = "unknown topic kind"
        if not reason and kind == "described":
            if any(contains_any(terms, v) for v in wordings(t).values()):
                reason = "a described wording names its topic"
        elif not reason and not all(contains_any(terms, v) for v in wordings(t).values()):
            reason = "a wording has none of its key terms"
        check = questions.check_topic(all_pages, {"terms": terms}) if not reason else None
        if not reason and not check["passed"]:
            reason = "a register page holds a key term"
        if audited and not reason and f"u{i}" not in audit:
            reason = "not audited"
        if audited and not reason and audit[f"u{i}"]:
            reason = "the auditor found a page"
        if reason:
            dropped[f"uncovered: {reason}"] += 1
            if "writer" in t:
                by_writer[t["writer"]][f"uncovered: {reason}"] += 1
            continue
        n += 1
        unit = f"u-{n:04d}"
        extra = {"domain": t.get("domain", ""), "topic": t.get("topic", ""),
                 "check": dict(check, auditor=[]) if audited else dict(check)}
        if hidden:
            extra["decoyTopic"] = near
        if kinds:
            extra["kind"] = kind
            if t.get("near"):
                extra["near"] = t["near"]
        new, ok = variants("uncovered", unit, t, [], extra)
        typo_missing["uncovered"] += not ok
        items += new
        seen_text |= {questions.fold(v) for v in wordings(t).values()}
        seen_terms |= set(terms)

    n = 0
    for i, s in enumerate(lay):
        page = s.get("page")
        reason = fresh(s)
        if not reason and page not in gids:
            reason = "not a Guides page"
        right = sorted(p for p in gids if p == page or topics_of[p] & topics_of.get(page, set())) if not reason else []
        if audited and not reason and f"l{i}" not in audit:
            reason = "not audited"
        if audited and not reason and not set(audit[f"l{i}"]) & set(right):
            reason = "the auditor picked no right page"
        if reason:
            dropped[f"lay: {reason}"] += 1
            if "writer" in s:
                by_writer[s["writer"]][f"lay: {reason}"] += 1
            continue
        n += 1
        unit = f"l-{n:04d}"
        new, ok = variants("lay", unit, s, right, {"page": page,
                                                   "check": {"auditor": audit[f"l{i}"]} if audited else {}})
        typo_missing["lay"] += not ok
        items += new
        seen_text |= {questions.fold(v) for v in wordings(s).values()}

    n = 0
    for d in detail:
        subject = [questions.fold(x) for x in d.get("subjectTerms", []) if str(x).strip()]
        other = [questions.fold(x) for x in d.get("detailTerms", []) if str(x).strip()]
        reason = fresh(d)
        if not reason and (not subject or not other):
            reason = "no subject or detail terms"
        if not reason and d.get("kind") not in DETAIL_KINDS:
            reason = "unknown detail kind"
        if not reason and not all(contains_any(subject, v) and contains_any(other, v) for v in wordings(d).values()):
            reason = "a wording lacks a subject or detail term"
        held = []
        if not reason:
            held, mentioned, hits, passed = questions.near_miss(all_pages, subject, other)
            held = sorted(set(held) & gids)
            if not passed:
                reason = "a page mentioning the subject mentions the detail" if hits else "no page names the subject"
            elif not held:
                reason = "the subject's page is not a Guides page"
        if reason:
            dropped[f"detail: {reason}"] += 1
            if "writer" in d:
                by_writer[d["writer"]][f"detail: {reason}"] += 1
            continue
        n += 1
        unit = f"d-{n:04d}"
        new, ok = variants("detail", unit, d, held, {"page": d.get("page"), "kind": d["kind"],
                                                     "check": {"subjectTerms": subject, "detailTerms": other,
                                                               "heldBy": held, "mentionedBy": mentioned}})
        typo_missing["detail"] += not ok
        items += new
        seen_text |= {questions.fold(v) for v in wordings(d).values()}

    counts = {}
    for part in PARTS:
        mine = [it for it in items if it["part"] == part]
        units = {it["unit"] for it in mine}
        c = {"units": len(units), "items": len(mine),
             "byShape": dict(collections.Counter(it["shape"] for it in mine)),
             "noTypo": typo_missing[part]}
        if any("writer" in it for it in mine):
            c["byWriter"] = dict(collections.Counter(it.get("writer", "") for it in mine if it["shape"] == "question"))
        if part == "uncovered":
            c["byDomain"] = dict(sorted(collections.Counter(
                it["domain"].split(".")[0] for it in mine if it["shape"] == "question").items(),
                key=lambda kv: int(kv[0]) if kv[0].isdigit() else 99))
            if hidden:
                c["decoyTopic"] = sum(bool(it["decoyTopic"]) for it in mine if it["shape"] == "question")
            if kinds:
                c["byKind"] = dict(collections.Counter(it["kind"] for it in mine if it["shape"] == "question"))
                c["byWriterAndKind"] = dict(sorted(collections.Counter(
                    f"{it.get('writer', '')}/{it['kind']}" for it in mine if it["shape"] == "question").items()))
        if part == "detail":
            c["byKind"] = dict(collections.Counter(it["kind"] for it in mine if it["shape"] == "question"))
        counts[part] = c
    if by_writer:
        counts["droppedByWriter"] = {w: dict(sorted(c.items())) for w, c in sorted(by_writer.items())}
    return items, counts, dict(sorted(dropped.items()))


def cmd_build(args):
    cfg = SETS[SET_NAME]
    raw = Path(args.raw)
    out = PILOT_SET if args.pilot else SEALED_SET
    manifest_path = PILOT_MANIFEST if args.pilot else MANIFEST
    entries = json.loads(questions.REGISTER.read_text(encoding="utf-8"))["entries"]
    all_pages = questions.pilot_pages(entries, questions.FILES)
    exclude = args.exclude_raw if args.exclude_raw is not None else [HERE / x for x in cfg["excludeRaw"]]
    items, counts, dropped = build(raw, all_pages, guide_pages(), exclude, cfg["freshSlots"],
                                   decoys() if cfg["decoys"] else None, cfg.get("audited", True),
                                   cfg.get("topicKinds", False), cfg.get("excludeDev", False))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps(it, ensure_ascii=False) + "\n" for it in items), encoding="utf-8")
    raw_files = {p.name: sha256_file(p) for p in sorted(raw.glob("*.json"))}
    manifest = {
        "plan": PLAN,
        "set": {"file": out.relative_to(HERE).as_posix(), "sha256": sha256_file(out), "lines": len(items),
                "sealed": not args.pilot and cfg.get("sealed", True)},
        "seed": SEED,
        "registerPagesChecked": len(all_pages),
        "briefs": {p.name: sha256_file(p) for p in sorted(BRIEFS.glob("*.md"))},
        "raw": raw_files,
        "counts": counts,
        "dropped": dropped,
    }
    if cfg["decoys"]:
        manifest["writer"] = {p.name: sha256_file(p) for p in sorted(BRIEFS.glob("*.py"))}
        manifest["decoys"] = sha256_file(DECOYS)
    manifest_path.write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"set": manifest["set"], "counts": counts, "dropped": dropped}, indent=1))
    return 0


# ---------------------------------------------------------------------------------------------------------------
# Measure

def clopper_pearson_upper(k, n, conf=0.95):
    """One-sided upper bound on a rate from k of n, by bisection on the binomial tail (no scipy needed)."""
    if n == 0:
        return 1.0
    if k >= n:
        return 1.0
    from math import comb
    tail = lambda p: sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))
    lo, hi = 0.0, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if tail(mid) > 1 - conf:
            lo = mid
        else:
            hi = mid
    return hi


def sealed_guard(path, freeze):
    """A set under .sealed/ is read only with a committed, unmodified freeze file naming its SHA-256."""
    if ".sealed" not in Path(path).resolve().parts:
        return
    if not freeze:
        raise PermissionError(f"{Path(path).name} is sealed: measure it once, with a committed freeze file "
                              f"({PLAN}, 'When it is opened')")
    freeze = Path(freeze).resolve()
    rel = freeze.relative_to(ROOT).as_posix()
    tracked = subprocess.run(["git", "ls-files", "--error-unmatch", rel], cwd=ROOT, capture_output=True).returncode
    clean = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", rel], cwd=ROOT).returncode
    if tracked or clean:
        raise PermissionError(f"{rel} must be committed and unmodified before the sealed set is opened")
    if json.loads(freeze.read_text(encoding="utf-8")).get("set", {}).get("sha256") != sha256_file(path):
        raise PermissionError(f"{rel} does not name this set's SHA-256")


def load_set(path, freeze=None):
    sealed_guard(path, freeze)
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def evaluate(f, items):
    """Aggregates only (never a question): per part, units passing over the written shapes, per shape, and the
    misspelled line. Uncovered (bar set before opening, 12-08): honest, i.e. nothing listed or a word of the topic's
    key terms named on screen as in no guide (guide_honest.py); nothing listed is reported beside it with its bound."""
    import guide_honest
    unit_ok = collections.defaultdict(dict)          # (part, unit) -> {shape: passed}
    quiet = collections.defaultdict(dict)
    for it in items:
        listed, _ = f(it["question"])
        if it["part"] == "uncovered":
            ok = guide_honest.honest(f, it["question"], it["check"]["terms"])[0]
            quiet[it["unit"]][it["shape"]] = not listed
        else:
            ok = bool(set(listed) & set(it["right"]))
        unit_ok[(it["part"], it["unit"])][it["shape"]] = ok
    out = {}
    for part in PARTS:
        units = {u: s for (p, u), s in unit_ok.items() if p == part}
        passed = sum(all(s.get(x, False) for x in SHAPES) for s in units.values())
        per_shape = {x: (sum(s.get(x, False) for s in units.values()), len(units)) for x in SHAPES}
        typo = [s[TYPO] for s in units.values() if TYPO in s]
        r = {"units": len(units), "passed": passed, "byShape": per_shape, TYPO: (sum(typo), len(typo))}
        if part == "uncovered":
            k = len(units) - passed
            r["notHonest"] = k
            r["upperBound"] = round(clopper_pearson_upper(k, len(units)), 4)
            r["bar"] = bool(units) and r["upperBound"] <= 0.05
            q = sum(all(s.get(x, False) for x in SHAPES) for s in quiet.values())
            r["nothingListed"] = q
            r["nothingListedUpperBound"] = round(clopper_pearson_upper(len(quiet) - q, len(quiet)), 4)
        else:
            r["bar"] = bool(units) and passed >= 0.8 * len(units)
        out[part] = r
    out["allBars"] = all(out[p]["bar"] for p in PARTS)
    units = {(p, u): all(s.get(x, False) for x in SHAPES) for (p, u), s in unit_ok.items()}
    units.update({("quiet", u): all(s.get(x, False) for x in SHAPES) for u, s in quiet.items()})
    return out, units


def mcnemar_one_sided(better, worse):
    """Exact one-sided McNemar p: P(X >= better) for X ~ Binomial(better + worse, 1/2)."""
    import math
    n = better + worse
    return sum(math.comb(n, k) for k in range(better, n + 1)) / 2 ** n if n else 1.0


def decide(units, baseline, words, hybrid):
    """The pre-registered ship rules (freeze file "decision"), from paired unit results."""
    def count(name, part):
        return sum(ok for (p, _), ok in units[name].items() if p == part)
    def worse_none(a, b):          # a no worse than b on every part
        return (count(a, "lay") >= count(b, "lay") and count(a, "detail") >= count(b, "detail")
                and count(a, "uncovered") >= count(b, "uncovered") and count(a, "quiet") >= count(b, "quiet"))
    lay = [k for k in units[hybrid] if k[0] == "lay"]
    better = sum(units[hybrid][k] and not units[words][k] for k in lay)
    worse = sum(units[words][k] and not units[hybrid][k] for k in lay)
    p = mcnemar_one_sided(better, worse)
    rule3 = (p < 0.05 and count(hybrid, "uncovered") >= count(words, "uncovered")
             and count(hybrid, "quiet") >= count(words, "quiet") and count(hybrid, "detail") >= count(words, "detail") - 2)
    return {"wordsReplacesPhone": worse_none(words, baseline),
            "hybridLay": {"better": better, "worse": worse, "p": round(p, 6)},
            "hybridReplacesWords": rule3}


# ---------------------------------------------------------------------------------------------------------------
# Freeze and the one opening (plan: "When it is opened")

FREEZE = HERE / "guide-challenge-freeze.json"
HOLDOUT = HERE / ".sealed" / "holdout.jsonl"
HOLDOUT_PARAPHRASES = HERE / ".sealed" / "paraphrases-holdout.jsonl"
PRIMARY = "tools/knowledge/source-pilot/guide_hybrid.py:candidate"
PINNED_CODE = ("guide_hybrid.py", "guide_v2.py", "guide_test.py", "matcher.py", "questions.py", "guide_honest.py", "guide_challenge.py",
               "guide_tuned.py", "measure.py", "register.json")
QUALIFIED = ("neg-age", "neg-negation", "neg-population", "neg-contraindication", "neg-subsymptom", "neg-adjacent")


def code_pins():
    import importlib.metadata
    pins = {name: sha256_file(HERE / name) for name in PINNED_CODE}
    for package in ("snowballstemmer", "litert-lm", "lxml", "html5lib"):
        pins[package] = importlib.metadata.version(package)
    pins["embeddinggemma-2-740m.litertlm"] = "e7a8a2204b91e0f96e92960e84a09a89212e1633dcb7575a9bf3378b4df77f4c"
    pins["library-html"] = sha256_tree(questions.FILES)
    return pins


def sha256_tree(folder):
    """One SHA-256 over every file under a folder (relative path and bytes), in path order."""
    h = hashlib.sha256()
    for f in sorted(Path(folder).rglob("*")):
        if f.is_file():
            h.update(f.relative_to(folder).as_posix().encode() + b"\0" + hashlib.sha256(f.read_bytes()).digest())
    return h.hexdigest()


def only_set_1(what):
    if SET_NAME != "guide-challenge-1":
        raise SystemExit(f"{what} is guide-challenge-1's; {SET_NAME}'s is defined with its plan ({PLAN})")


# Sets 2 and 3: a meaning-search primary against the names-only hybrid; freeze, pins and the one opening come from the
# set's entry in TAGGED below (plans: docs/chatgpt-tasks/guide-challenge-2-plan.md, guide-challenge-3-plan.md).
# The plan's pins, plus guide_v2.py (the Snowball terms both meaning candidates import).
PINNED_CODE_2 = ("guide_tags.py", "guide_hybrid.py", "guide_v2.py", "guide_test.py", "guide_honest.py",
                 "guide_challenge.py", "questions.py", "matcher.py", "measure.py", "register.json")
TAG_FILES = (ROOT / "tools" / "knowledge" / "guide-tags" / "tags.json", DECOYS)
ASSET = ROOT / "android" / "app" / "src" / "main" / "assets" / "knowledge" / "guides-vectors.bin"
GOLDEN = ROOT / "android" / "app" / "src" / "androidTest" / "assets" / "guides-tags-golden.json"   # removed in a8d46f8d
HYBRID_GOLDEN = ROOT / "android" / "app" / "src" / "androidTest" / "assets" / "guides-hybrid-golden.json"
TAGS_SPEC = "tools/knowledge/source-pilot/guide_tags.py:candidate"
HYBRID_SPEC = "tools/knowledge/source-pilot/guide_hybrid.py:candidate"
PHONE_SPEC = "guide_test.py Filter mode common"
TAGGED = {
    "guide-challenge-2": {
        "primary": "tags", "baseline": "hybrid", "golden": "tags", "goldenFile": GOLDEN,
        "primaryText": TAGS_SPEC + " (guide_tags.FINAL on float16 vectors as the phone stores them; EmbeddingGemma 2 on "
                                   "LiteRT-LM 0.19.1, CPU; the search in the app since 5ac015e3)",
        "candidates": {"tags": TAGS_SPEC,
                       "hybrid": HYBRID_SPEC + " (names-only meaning search, the phone's 12-08 to 12-09; high 0.73, "
                                               "low 0.62)",
                       "phone": PHONE_SPEC + " (the word search the phone uses without the model; reported)"},
        "decision": [
            "1. tags stays the phone's search if, against hybrid on this set, paired by unit: more lay units pass, exact "
            "one-sided McNemar p < 0.05; uncovered honest is at least hybrid's; uncovered nothing listed is at least "
            "hybrid's; detail is at least hybrid's minus 2 units.",
            "2. Otherwise the phone goes back to the hybrid for release, until a revised tag search passes a fresh "
            "sealed set. The tag code stays in the repository for that.",
            "3. Either way: nothing is retuned on this set; it is spent once opened. Every candidate's bars are "
            "reported; a candidate passing all three is certified for this set.",
            "4. Reported, no bar: results by writer (Gemini, Qwen); uncovered results on the fresh subset (decoyTopic "
            "false); per shape and misspelled.",
        ],
        "outcomes": ("rule 1: tags stays the phone's search", "rule 2: the phone goes back to the hybrid for release"),
        "results": "guide-challenge-2/results.json",
    },
    "guide-challenge-3": {
        "primary": "revised", "baseline": "hybrid", "golden": "hybrid", "goldenFile": HYBRID_GOLDEN,
        "primaryText": "tools/knowledge/source-pilot/guide_tags.py:revised_candidate (Search(keep=False).half()"
                       ".revised(\"tags\"): the hybrid's threshold lists, the tags (guide_tags.FINAL) order; float16 "
                       "vectors as the phone stores them; EmbeddingGemma 2 on LiteRT-LM 0.19.1, CPU)",
        "candidates": {"revised": "tools/knowledge/source-pilot/guide_tags.py:revised_candidate",
                       "hybrid": HYBRID_SPEC + " (names-only meaning search, the phone's search now; high 0.73, "
                                               "low 0.62)",
                       "tags": TAGS_SPEC + " (the 12-09 tag search; reported)",
                       "phone": PHONE_SPEC + " (the word search the phone uses without the model; reported)"},
        "decision": [
            "1. revised replaces the hybrid on the phone if, against the hybrid on this set, paired by unit, all four "
            "hold: more lay units pass, with an exact one-sided McNemar p < 0.05; uncovered honest is at least the "
            "hybrid's; uncovered nothing listed is at least the hybrid's; detail is at least the hybrid's minus 2 "
            "units. It then needs a JVM golden test and an emulator parity check of the same frozen code before "
            "release.",
            "2. Otherwise the phone keeps the hybrid.",
            "3. Either way: nothing is retuned on this set, and it is spent once opened; every candidate's bars are "
            "reported.",
            "4. Reported, with no bar: results by writer, the fresh subset (decoyTopic false), and per shape and "
            "misspelled.",
        ],
        "outcomes": ("rule 1: revised replaces the hybrid on the phone (after a JVM golden test and an emulator "
                     "parity check)", "rule 2: the phone keeps the hybrid"),
        "results": "guide-challenge-3/results.json",
    },
    "guide-challenge-4": {
        "primary": "revised", "baseline": "hybrid", "golden": "hybrid", "goldenFile": HYBRID_GOLDEN,
        "primaryText": "tools/knowledge/source-pilot/guide_tags.py:revised_candidate (Search(keep=False).half()"
                       ".revised(\"tags\"): the hybrid's threshold lists, the tags (guide_tags.FINAL) order; float16 "
                       "vectors as the phone stores them; EmbeddingGemma 2 on LiteRT-LM 0.19.1, CPU)",
        "candidates": {"revised": "tools/knowledge/source-pilot/guide_tags.py:revised_candidate",
                       "hybrid": HYBRID_SPEC + " (names-only meaning search, the phone's search now; high 0.73, "
                                               "low 0.62)",
                       "tags": TAGS_SPEC + " (the 12-09 tag search; reported)",
                       "phone": PHONE_SPEC + " (the word search the phone uses without the model; reported)"},
        "decision": [
            "1. revised replaces the hybrid on the phone if, against the hybrid on this set, paired by unit, all four "
            "hold: more lay units pass, with an exact one-sided McNemar p < 0.05; uncovered honest is at least the "
            "hybrid's; uncovered nothing listed is at least the hybrid's; detail is at least the hybrid's minus 2 "
            "units. It then needs a JVM golden test and an emulator parity check of the same frozen code before "
            "release.",
            "2. Otherwise the phone keeps the hybrid.",
            "3. Either way: nothing is retuned on this set, and it is spent once opened; every candidate's bars are "
            "reported.",
            "4. Reported, with no bar: results by writer, the fresh subset (decoyTopic false), and per shape and "
            "misspelled.",
        ],
        "outcomes": ("rule 1: revised replaces the hybrid on the phone (after a JVM golden test and an emulator "
                     "parity check)", "rule 2: the phone keeps the hybrid"),
        "results": "guide-challenge-4/results.json",
    },
    # guide-challenge-5 (docs/chatgpt-tasks/guide-challenge-5-plan.md and its amendment 12-10): revised plus the door
    # against revised. The freeze also pins the door's code and tests, the calibration result and the chosen rule.
    "guide-challenge-5": {
        "primary": "door", "baseline": "revised", "golden": "hybrid", "goldenFile": HYBRID_GOLDEN, "rules": "door",
        "primaryText": "tools/knowledge/source-pilot/guide_door.py:candidate (revised, plus door 2 where the hybrid "
                       "lists nothing: guide_door.CHOSEN, rule O at theta 0.30, at most one page, the hybrid's unknown "
                       "words; Search(keep=False).half(), float16 vectors as the phone stores them; EmbeddingGemma 2 on "
                       "LiteRT-LM 0.19.1, CPU)",
        "candidates": {"door": "tools/knowledge/source-pilot/guide_door.py:candidate",
                       "revised": "tools/knowledge/source-pilot/guide_tags.py:revised_candidate (the phone's search "
                                  "now, 12-09)",
                       "hybrid": HYBRID_SPEC + " (names-only meaning search; reported)"},
        "decision": [
            "1. door replaces revised on the phone if, against revised on this set, paired by unit, all four hold: "
            "(1) more lay units pass, with an exact one-sided McNemar p < 0.05; (2) uncovered not-honest units have a "
            "one-sided 95% upper bound <= 5% (the standing bar); (3) uncovered honest is at least revised's minus 1% of "
            "the uncovered units, rounded down; (4) detail is at least revised's minus 2 units. It then needs a JVM "
            "golden test, an emulator parity check, and the owner's OK for the S24+.",
            "2. Otherwise the phone keeps revised.",
            "3. Reported, with no bar: each part by writer family; uncovered by kind (named, sibling, described); per "
            "shape and misspelled; nothing listed; the discordant units. Nothing is retuned; the set is spent once "
            "opened.",
        ],
        "outcomes": ("rule 1: door replaces revised on the phone (after a JVM golden test, an emulator parity check "
                     "and the owner's OK for the S24+)", "rule 2: the phone keeps revised"),
        "results": "guide-challenge-5/results.json",
        "extraPins": ("guide_door.py", "test_door.py", "test_honest.py"),
        "tests": ("test_honest.py", "test_door.py"),
    },
}
CALIBRATION = ROOT / "tools" / "knowledge" / "guide-door" / "calib" / "calibration.json"


def tagged():
    if SET_NAME not in TAGGED:
        raise SystemExit(f"{SET_NAME} has no tagged freeze or opening")
    return TAGGED[SET_NAME]


def make_candidate(name):
    """A candidate of sets 2 and 3 by name (the factories named in the freeze file)."""
    import guide_test as gt
    if name == "phone":
        return gt.Filter(gt.PAGES, "common")
    import guide_hybrid
    import guide_tags
    if name == "door":
        import guide_door
        return guide_door.candidate()
    return {"tags": guide_tags.candidate, "revised": guide_tags.revised_candidate,
            "hybrid": guide_hybrid.candidate}[name]()


def code_pins_2():
    import importlib.metadata
    from guide_hybrid import MODEL_FILE, MODEL_SHA256
    pins = {name: sha256_file(HERE / name) for name in PINNED_CODE_2}
    pins.update({f"guide-tags/{p.name}": sha256_file(p) for p in TAG_FILES})
    pins[ASSET.name] = sha256_file(ASSET)
    for package in ("snowballstemmer", "litert-lm", "lxml", "html5lib", "numpy"):
        pins[package] = importlib.metadata.version(package)
    pins[MODEL_FILE.split("/")[-1]] = MODEL_SHA256          # the Embedder refuses a model file with another SHA-256
    pins["library-html"] = sha256_tree(questions.FILES)
    if SET_NAME in TAGGED and TAGGED[SET_NAME].get("extraPins"):     # guide-challenge-5: the door and its tests
        pins.update({name: sha256_file(HERE / name) for name in TAGGED[SET_NAME]["extraPins"]})
        pins["guide-door/calibration.json"] = sha256_file(CALIBRATION)
    return pins


def golden_parity(f, path=GOLDEN):
    """(same, cases): the phone's golden cases (guide_tags_build.py, guide_hybrid_build.py) on which f lists the same
    pages in the same order and names the same unknown words."""
    cases = json.loads(Path(path).read_text(encoding="utf-8"))["cases"]
    same = 0
    for c in cases:
        listed, unknown = f(c["q"])
        same += list(listed) == c["pages"] and list(unknown) == c["unknown"]
    return same, len(cases)


def golden_matches(t):
    """The set's golden file describes the phone's search on the phone's vector asset (its setting and the asset's
    SHA-256)."""
    import guide_hybrid
    import guide_tags
    gold = json.loads(t["goldenFile"].read_text(encoding="utf-8"))
    setting = (gold.get("final") == guide_tags.FINAL if t["golden"] == "tags" else
               (gold.get("high"), gold.get("low")) == (guide_hybrid.HIGH, guide_hybrid.LOW))
    return setting and gold["vectors"]["sha256"] == sha256_file(ASSET)


def freeze_doc_2(date, golden=None, check=True):
    """Set 2's or 3's freeze document. golden: (same, cases) of the set's golden candidate (run when None); check=False
    skips the set-file and golden-file checks (to compare a spent set's document)."""
    import guide_tags
    t = tagged()
    challenge = json.loads(MANIFEST.read_text(encoding="utf-8"))["set"]
    if check and sha256_file(HERE / challenge["file"]) != challenge["sha256"]:
        raise SystemExit(f"{challenge['file']} is not the set its manifest names")
    if check and not golden_matches(t):
        raise SystemExit(f"{t['goldenFile'].name} is not the {t['golden']} search on the phone's vector asset")
    same, cases = golden or golden_parity(make_candidate(t["golden"]), t["goldenFile"])
    if same != cases:
        raise SystemExit(f"the {t['golden']} candidate differs from the phone's golden cases on {cases - same} of {cases}")
    who = "the primary" if t["golden"] == t["primary"] else f"the {t['golden']} candidate"
    extra = door_freeze(t, check) if t.get("rules") == "door" else {}
    return {
        "about": f"Frozen before {SET_NAME} is opened, once ({PLAN}). guide_challenge.py --set-name {SET_NAME} "
                 "measure --open reads it only while this file is committed and unmodified and every pin holds. No "
                 "holdout is opened with this set.",
        "frozenOn": date,
        "primary": t["primaryText"],
        "final": guide_tags.FINAL,
        "goldenParity": f"{same}/{cases} cases of {t['goldenFile'].name} listed identically by {who} at freeze",
        "candidates": t["candidates"],
        "decision": t["decision"],
        "pins": code_pins_2(),
        "set": {"file": challenge["file"], "sha256": challenge["sha256"]},
        "bars": {
            "uncovered": "honest (nothing listed, or a word of the topic's key terms named as in no guide) on every "
                         "written shape, for units with a one-sided 95% Clopper-Pearson upper bound on not-honest "
                         "units of at most 5%; nothing listed reported beside it",
            "lay": "a right page (the target, or a page sharing a register topic) in the first 5 on every written "
                   "shape, for at least 80% of units",
            "detail": "a heldBy page in the first 5 on every written shape, for at least 80% of units",
            "misspelled": "reported, no bar",
        },
        "results": (HERE / t["results"]).relative_to(ROOT).as_posix(),
        "label": "tested on the PC",
        **extra,
    }


def door_freeze(t, check=True):
    """guide-challenge-5's additions to the freeze: the door's tests pass, CHOSEN is calibrate's choice, and the power of
    the lay part at its actual size (plan amendment 12-10), from the held-out and the external gain rates."""
    import guide_door
    tests = {}
    for name in t["tests"]:
        r = subprocess.run([sys.executable, "-I", str(HERE / name)], cwd=ROOT, capture_output=True, text=True)
        tail = (r.stderr.strip().splitlines() or [""])[-1]
        if check and r.returncode:
            raise SystemExit(f"{name} fails: the set is not frozen")
        tests[name] = tail
    cal = json.loads(CALIBRATION.read_text(encoding="utf-8"))
    chosen = {"rule": cal["chosen"], "threshold": cal["rules"][cal["chosen"]]["final"]}
    if guide_door.CHOSEN != chosen:
        raise SystemExit(f"guide_door.CHOSEN {guide_door.CHOSEN} is not calibrate's choice {chosen}")
    lay = json.loads(MANIFEST.read_text(encoding="utf-8"))["counts"]["lay"]["units"]
    held = cal["power"]["heldOutRate"]
    ext = [sum(x) for x in zip(*(s["layGain"] for s in cal["external"]["sets"].values()))]
    ext_rate = ext[0] / ext[1]
    return {"chosen": chosen,
            "tests": {name: f"passed at freeze ({tail})" for name, tail in tests.items()},
            "power": {"layUnits": lay, "better": guide_door.POWER_BETTER,
                      "heldOutRate": round(held, 4), "powerAtHeldOutRate": round(guide_door.power(held, lay), 4),
                      "externalRate": round(ext_rate, 4), "externalGain": ext,
                      "powerAtExternalRate": round(guide_door.power(ext_rate, lay), 4),
                      "note": "chance of at least 5 better lay units (exact one-sided McNemar p = 0.031 with 0 "
                              "worse) at the set's actual lay size; reported before opening, no bar (amendment 12-10)"},
            "bars": {"uncovered": "door: a one-sided 95% Clopper-Pearson upper bound on not-honest units (honest: "
                                  "nothing listed, or a word of the topic's key terms named as in no guide, on every "
                                  "written shape) of at most 5%; honest at least revised's minus 1% of the uncovered "
                                  "units, rounded down; nothing listed reported",
                     "lay": "a right page (the target, or a page sharing a register topic) in the first 5 on every "
                            "written shape; more units than revised with an exact one-sided McNemar p < 0.05",
                     "detail": "a heldBy page in the first 5 on every written shape; at least revised's minus 2 units",
                     "misspelled": "reported, no bar"}}


def decide_5(units, results, primary="door", baseline="revised", outcomes=None):
    """guide-challenge-5's rule 1 (rule 2 otherwise), from paired unit results and the primary's uncovered bound."""
    def count(name, part):
        return sum(ok for (p, _), ok in units[name].items() if p == part)
    lay = [k for k in units[primary] if k[0] == "lay"]
    better = sum(units[primary][k] and not units[baseline][k] for k in lay)
    worse = sum(units[baseline][k] and not units[primary][k] for k in lay)
    p = mcnemar_one_sided(better, worse)
    n_unc = sum(1 for k in units[primary] if k[0] == "uncovered")
    slack = (n_unc * 1) // 100
    bound = results[primary]["uncovered"]["upperBound"]
    rules = {"layMoreAndMcNemar": count(primary, "lay") > count(baseline, "lay") and p < 0.05,
             "uncoveredBoundAtMost5": bound <= 0.05,
             "uncoveredHonestAtLeastMinus1Percent": count(primary, "uncovered") >= count(baseline, "uncovered") - slack,
             "detailAtLeastMinus2": count(primary, "detail") >= count(baseline, "detail") - 2}
    keep = all(rules.values())
    outcomes = outcomes or TAGGED["guide-challenge-5"]["outcomes"]
    pair = (primary, baseline)
    return {"lay": {primary: count(primary, "lay"), baseline: count(baseline, "lay"), "better": better,
                    "worse": worse, "p": round(p, 6)},
            "uncoveredHonest": {**{n: count(n, "uncovered") for n in pair}, "units": n_unc, "slack": slack,
                                f"{primary}UpperBound": bound},
            "nothingListed": {n: count(n, "quiet") for n in pair},
            "detail": {n: count(n, "detail") for n in pair},
            "rules": rules, "primaryWins": keep, "outcome": outcomes[0] if keep else outcomes[1]}


def reported_5(units, items, primary="door", baseline="revised"):
    """guide-challenge-5's reported numbers beyond reported_2 (no bar): uncovered by kind for every candidate, and the
    discordant units of the primary against the baseline by part, writer and kind. Counts only."""
    meta = {(it["part"], it["unit"]): it for it in items}
    by_kind = {}
    for name, u in units.items():
        cells = collections.defaultdict(lambda: {"honest": [0, 0], "nothingListed": [0, 0]})
        for (part, unit), ok in u.items():
            if part not in ("uncovered", "quiet"):
                continue
            cell = cells[meta[("uncovered", unit)].get("kind", "")]["nothingListed" if part == "quiet" else "honest"]
            cell[0] += ok
            cell[1] += 1
        by_kind[name] = {k: v for k, v in sorted(cells.items())}
    disc = collections.defaultdict(lambda: {"better": 0, "worse": 0})
    for key, ok in units[primary].items():
        base = units[baseline][key]
        if ok == base:
            continue
        part, unit = key
        it = meta[("uncovered", unit)] if part == "quiet" else meta[key]
        side = "better" if ok else "worse"
        name = "uncoveredNothingListed" if part == "quiet" else part
        for cell in (name, f"{name}|{it.get('writer', '')}") + ((f"{name}|{it.get('kind', '')}",)
                                                                  if it["part"] == "uncovered" else ()):
            disc[cell][side] += 1
    return {"uncoveredByKind": by_kind, "discordant": dict(sorted(disc.items()))}


def cmd_freeze_2(args):
    doc = freeze_doc_2(args.date)
    FREEZE.write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8")
    print(f"{doc['goldenParity']}; wrote {FREEZE.name}: commit it, then measure --open once")
    return 0


def decide_2(units, primary="tags", baseline="hybrid", outcomes=TAGGED["guide-challenge-2"]["outcomes"]):
    """The plans' rule 1 (rule 2 otherwise), from paired unit results of the primary and the baseline."""
    def count(name, part):
        return sum(ok for (p, _), ok in units[name].items() if p == part)
    pair = (primary, baseline)
    lay = [k for k in units[primary] if k[0] == "lay"]
    better = sum(units[primary][k] and not units[baseline][k] for k in lay)
    worse = sum(units[baseline][k] and not units[primary][k] for k in lay)
    p = mcnemar_one_sided(better, worse)
    rules = {"layMoreAndMcNemar": count(primary, "lay") > count(baseline, "lay") and p < 0.05,
             "uncoveredHonestAtLeast": count(primary, "uncovered") >= count(baseline, "uncovered"),
             "nothingListedAtLeast": count(primary, "quiet") >= count(baseline, "quiet"),
             "detailAtLeastMinus2": count(primary, "detail") >= count(baseline, "detail") - 2}
    keep = all(rules.values())
    return {"lay": {primary: count(primary, "lay"), baseline: count(baseline, "lay"), "better": better,
                    "worse": worse, "p": round(p, 6)},
            "uncoveredHonest": {n: count(n, "uncovered") for n in pair},
            "nothingListed": {n: count(n, "quiet") for n in pair},
            "detail": {n: count(n, "detail") for n in pair},
            "rules": rules, ("tagsStays" if primary == "tags" else "primaryWins"): keep,
            "outcome": outcomes[0] if keep else outcomes[1]}


def reported_2(units, items):
    """Plan rule 4 (no bar): units passing by writer, and uncovered on the fresh subset (decoyTopic false)."""
    meta = {(it["part"], it["unit"]): it for it in items}
    by_writer = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
    fresh = {"honest": [0, 0], "nothingListed": [0, 0]}
    for (part, unit), ok in units.items():
        it = meta.get(("uncovered", unit)) if part == "quiet" else meta[(part, unit)]
        name = "uncoveredNothingListed" if part == "quiet" else part
        cell = by_writer[it.get("writer", "")][name]
        cell[0] += ok
        cell[1] += 1
        if it["part"] == "uncovered" and it.get("decoyTopic") is False:
            cell = fresh["nothingListed" if part == "quiet" else "honest"]
            cell[0] += ok
            cell[1] += 1
    return {"byWriter": {w: dict(v) for w, v in sorted(by_writer.items())}, "freshUncovered": fresh}


def open_set_2(frozen, items, args):
    """The one opening of set 2 or 3: every candidate of the freeze file, the plan's decision, aggregates only."""
    t = tagged()
    results_path = HERE / t["results"]
    if results_path.exists():
        raise PermissionError(f"{results_path.name} exists: {SET_NAME} was opened once and is spent")
    candidates = {name: make_candidate(name) for name in frozen["candidates"]}
    results, units, reported = {}, {}, {}
    for name, f in candidates.items():
        results[name], units[name] = evaluate(f, items)
        reported[name] = reported_2(units[name], items)
        r = results[name]
        u, l, d = r["uncovered"], r["lay"], r["detail"]
        print(f"{name}: uncovered honest {u['passed']}/{u['units']} (not-honest upper bound {u['upperBound']:.1%}; "
              f"bar <= 5%), nothing listed {u['nothingListed']}/{u['units']} | lay {l['passed']}/{l['units']} "
              f"(bar 80%) | detail {d['passed']}/{d['units']} (bar 80%) | all bars: {'yes' if r['allBars'] else 'no'}",
              flush=True)
    if t.get("rules") == "door":
        decision = decide_5(units, results, t["primary"], t["baseline"], t["outcomes"])
        for name, extra in reported_5(units, items, t["primary"], t["baseline"]).items():
            reported[name] = extra
    else:
        decision = decide_2(units, t["primary"], t["baseline"], t["outcomes"])
    print("decision:", json.dumps(decision), flush=True)
    print("reported:", json.dumps(reported), flush=True)
    out = {"label": "tested on the PC", "plan": PLAN, "freeze": {"file": FREEZE.name, "sha256": sha256_file(FREEZE)},
           "set": frozen["set"], "primary": frozen["primary"].split(" ")[0], "challenge": results,
           "decision": decision, "reported": reported}
    results_path.parent.mkdir(parents=True, exist_ok=True)
    results_path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    if args.json:
        Path(args.json).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {results_path.relative_to(ROOT).as_posix()}")
    return 0


def cmd_freeze(args):
    if SET_NAME in TAGGED:
        return cmd_freeze_2(args)
    only_set_1("freeze")
    q = json.loads((HERE / "questions-manifest.json").read_text(encoding="utf-8"))["holdout"]
    para = json.loads((HERE / "paraphrases-manifest.json").read_text(encoding="utf-8"))["holdout"]
    challenge = json.loads((HERE / MANIFEST).read_text(encoding="utf-8"))["set"]
    doc = {
        "about": "Frozen before guide-challenge-1 and the source-questions holdout are opened, once "
                 "(docs/chatgpt-tasks/guide-challenge-1-plan.md). guide_challenge.py measure --open reads them only "
                 "while this file is committed and unmodified and every pin holds.",
        "frozenOn": args.date,
        "primary": PRIMARY + " (EmbeddingGemma 2 on LiteRT-LM 0.19.1, CPU; high 0.73, low 0.62)",
        "candidates": {"phone": "guide_test.py Filter mode common (the phone's filter now, light stemmer)",
                       "words": "tools/knowledge/source-pilot/guide_v2.py:candidate (common, Snowball stemmer)",
                       "hybrid": PRIMARY},
        "decision": [
            "1. Every candidate's bars are reported; a candidate passing all three challenge bars is certified.",
            "2. words replaces the phone's filter if on guide-challenge-1 it passes at least as many units as the "
            "phone's filter in lay, detail, uncovered honest and uncovered nothing listed.",
            "3. hybrid then replaces words (only after the phone-vs-PC parity check, trinity step 4) if, against "
            "words on guide-challenge-1: more lay units pass, exact one-sided McNemar p < 0.05; uncovered honest "
            "and uncovered nothing listed are each at least words'; detail is at least words' minus 2 units "
            "(owner rule: meaning-based ranking only if it beats plain search without more near misses).",
            "4. Otherwise the phone keeps what rule 2 leaves it. Nothing is retuned on these sets; they are spent.",
        ],
        "pins": code_pins(),
        "set": {"file": challenge["file"], "sha256": challenge["sha256"]},
        "holdout": {"file": ".sealed/holdout.jsonl", "sha256": q["sha256"],
                    "paraphrases": ".sealed/paraphrases-holdout.jsonl", "paraphrasesSha256": para["sha256"]},
        "bars": {
            "challenge.uncovered": "honest (nothing listed, or a word of the topic's key terms named as in no guide) "
                                   "on every written shape, for units with a one-sided 95% Clopper-Pearson upper "
                                   "bound on not-honest units of at most 5%; nothing listed reported, no bar",
            "challenge.lay": "a right page (the target, or a page sharing a register topic) in the first 5 on every "
                             "written shape, for at least 80% of units",
            "challenge.detail": "a heldBy page in the first 5 on every written shape, for at least 80% of units",
            "holdout.lay": "paraphrase groups: a right page (the answer's page, or one sharing a register topic) in "
                           "the first 5 for every paraphrase, for at least 80% of groups; exact page reported",
            "holdout.covered": "covered subject with a qualifier: a heldBy page in the first 5, at least 80% of groups",
            "holdout.uncovered": "reported, no bar (too few units for a 5% bound): honest and nothing listed",
            "misspelled": "reported, no bar",
        },
    }
    FREEZE.write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {FREEZE.name}: commit it, then measure --open once")
    return 0


def open_guard():
    """The freeze file is committed and unmodified, and every pin still holds."""
    rel = FREEZE.relative_to(ROOT).as_posix()
    tracked = subprocess.run(["git", "ls-files", "--error-unmatch", rel], cwd=ROOT, capture_output=True).returncode
    clean = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", rel], cwd=ROOT).returncode
    if tracked or clean:
        raise PermissionError(f"{rel} must be committed and unmodified before the sealed sets are opened")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    pins = code_pins() if SET_NAME == "guide-challenge-1" else code_pins_2()
    changed = [k for k, v in pins.items() if frozen["pins"].get(k) != v] + [k for k in frozen["pins"] if k not in pins]
    if changed:
        raise PermissionError(f"pins changed since the freeze: {', '.join(changed)}")
    files = [(HERE / frozen["set"]["file"], frozen["set"]["sha256"])]
    if SET_NAME == "guide-challenge-1":          # sets 2 and 3 open no holdout
        files += [(HOLDOUT, frozen["holdout"]["sha256"]), (HOLDOUT_PARAPHRASES, frozen["holdout"]["paraphrasesSha256"])]
    for path, sha in files:
        if sha256_file(path) != sha:
            raise PermissionError(f"{path.name} is not the frozen file")
    return frozen


def evaluate_holdout(f, items, paraphrases, page_topics):
    import guide_honest
    import measure
    lay_exact, lay_topic = collections.defaultdict(list), collections.defaultdict(list)
    for it in paraphrases:
        listed, _ = f(it["question"])
        want = it["answer"][0]["id"]
        lay_exact[measure.unit_of(it)].append(want in listed)
        lay_topic[measure.unit_of(it)].append(any(p == want or page_topics.get(p, set()) & page_topics.get(want, set())
                                                  for p in listed))
    covered, honest, quiet = (collections.defaultdict(list) for _ in range(3))
    for it in items:
        if it["kind"] in QUALIFIED:
            listed, _ = f(it["question"])
            covered[measure.unit_of(it)].append(bool(set(listed) & set(it["check"].get("heldBy", []))))
        elif it["kind"] == "neg-topic":
            ok, listed = guide_honest.honest(f, it["question"], it["check"]["terms"])
            honest[measure.unit_of(it)].append(ok)
            quiet[measure.unit_of(it)].append(not listed)
    count = lambda g: (sum(all(v) for v in g.values()), len(g))
    r = {"layExact": count(lay_exact), "lay": count(lay_topic), "covered": count(covered),
         "uncoveredHonest": count(honest), "uncoveredNothingListed": count(quiet)}
    r["bars"] = {"lay": r["lay"][0] >= 0.8 * r["lay"][1], "covered": r["covered"][0] >= 0.8 * r["covered"][1]}
    return r


def cmd_measure(args):
    import guide_test as gt
    if args.open:
        frozen = open_guard()
        items = [json.loads(x) for x in (HERE / frozen["set"]["file"]).read_text(encoding="utf-8").splitlines() if x.strip()]
        if SET_NAME in TAGGED:
            return open_set_2(frozen, items, args)
        only_set_1("measure --open")
    else:
        items = load_set(args.set, args.freeze)
    import guide_v2
    candidates = {"phone": gt.Filter(gt.PAGES, "common"), "words": guide_v2.candidate()}
    spec = PRIMARY if args.open else args.candidate
    if spec:
        import measure
        module, name, _ = measure.load_module(str(ROOT / spec.rpartition(":")[0]) + ":" + name_of(spec))
        candidates["hybrid" if args.open else spec] = getattr(module, name)()
    results, units = {}, {}
    for name, f in candidates.items():
        results[name], units[name] = evaluate(f, items)
    for name, r in results.items():
        u, l, d = r["uncovered"], r["lay"], r["detail"]
        print(f"{name}: uncovered honest {u['passed']}/{u['units']} (not-honest upper bound {u['upperBound']:.1%}; "
              f"bar <= 5%), nothing listed {u['nothingListed']}/{u['units']} | lay {l['passed']}/{l['units']} "
              f"(bar 80%) | detail {d['passed']}/{d['units']} (bar 80%) | all bars: {'yes' if r['allBars'] else 'no'}")
        for part in PARTS:
            shapes = ", ".join(f"{x} {a}/{b}" for x, (a, b) in r[part]["byShape"].items())
            a, b = r[part][TYPO]
            print(f"   {part}: {shapes}; misspelled {a}/{b} (no bar)")
    out = {"challenge": results}
    if args.open or set(candidates) == {"phone", "words", spec}:
        hybrid = "hybrid" if args.open else spec
        out["decision"] = decide(units, "phone", "words", hybrid) if hybrid in units else None
        print("decision:", json.dumps(out["decision"]))
    if args.open:
        hold = [json.loads(x) for x in HOLDOUT.read_text(encoding="utf-8").splitlines() if x.strip()]
        para = [json.loads(x) for x in HOLDOUT_PARAPHRASES.read_text(encoding="utf-8").splitlines() if x.strip()]
        topics = {p["id"]: set(p["topics"]) for p in gt.PAGES}
        out["holdout"] = {name: evaluate_holdout(f, hold, para, topics) for name, f in candidates.items()}
        for name, r in out["holdout"].items():
            print(f"holdout, {name}: lay {r['lay'][0]}/{r['lay'][1]} (exact page {r['layExact'][0]}) | covered "
                  f"{r['covered'][0]}/{r['covered'][1]} | uncovered honest {r['uncoveredHonest'][0]}/"
                  f"{r['uncoveredHonest'][1]}, nothing listed {r['uncoveredNothingListed'][0]} | bars "
                  f"{'yes' if all(r['bars'].values()) else 'no'}")
    if args.json:
        Path(args.json).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return 0


def name_of(spec):
    return spec.rpartition(":")[2]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--set-name", choices=sorted(SETS), default="guide-challenge-1")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("inputs")
    p.add_argument("--out", required=True)
    p = sub.add_parser("audit-input")
    p.add_argument("--raw", help="default: the set's raw folder")
    p.add_argument("--parts", type=int, default=1)
    p = sub.add_parser("build")
    p.add_argument("--raw", help="default: the set's raw folder")
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--exclude-raw", action="append", help="repeatable; default: the set's (none for set 1)")
    p = sub.add_parser("freeze")
    p.add_argument("--date", required=True)
    p = sub.add_parser("measure")
    p.add_argument("--set")
    p.add_argument("--open", action="store_true", help="the one opening: the frozen primary on the sealed sets")
    p.add_argument("--freeze")
    p.add_argument("--candidate")
    p.add_argument("--json")
    args = parser.parse_args(argv)
    cfg = use_set(args.set_name)
    if getattr(args, "raw", "") is None:
        args.raw = str(HERE / cfg["raw"])
    return {"inputs": cmd_inputs, "audit-input": cmd_audit_input, "build": cmd_build,
            "measure": cmd_measure, "freeze": cmd_freeze}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
