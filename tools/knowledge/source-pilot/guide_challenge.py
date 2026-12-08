"""guide-challenge-1 (docs/chatgpt-tasks/guide-challenge-1-plan.md): a bigger sealed test for the Guides topic filter.

Three parts, each unit with four wordings (keyword, question, spoken, misspelled):
  uncovered  a topic no register page holds (questions.check_topic) and the blind auditor finds no page for: nothing
             should be listed
  lay        a situation written for one Guides page: the page, or one sharing a register topic name, should be in
             the first 5, and the blind auditor must also pick one of them
  detail     a covered subject with a detail no page mentions beside it (questions.near_miss): a heldBy page should be
             in the first 5

The writer and auditor are fresh Claude Sonnet agents (briefs in guide-challenge/). The person tuning the filter never
reads the sealed set: build and measure print counts only, and measure refuses a sealed set without a committed
freeze file whose SHA-256 matches.

    PY=tools/.venv-docling/Scripts/python
    $PY -I tools/knowledge/source-pilot/guide_challenge.py inputs --out DIR        # pages and domains for the agents
    $PY -I ... audit-input --raw DIR                                               # the auditor's mixed question list
    $PY -I ... build --raw DIR [--pilot] [--exclude-raw PILOT_DIR]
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


def variants(part, unit, row, right, extra):
    w = wordings(row)
    w["spoken"] = spoken(w["spoken"])
    items = [dict(part=part, unit=unit, shape=s, question=w[s], right=right, **extra) for s in SHAPES]
    m = misspell(w["question"], unit)
    if m:
        items.append(dict(part=part, unit=unit, shape=TYPO, question=m[0], right=right,
                          typo={"word": m[1], "as": m[2], "op": m[3]}, **extra))
    return items, bool(m)


def build(raw, all_pages, gpages, exclude_raw=None):
    """(items, counts, dropped). all_pages: questions.pilot_pages of every register entry; gpages: guide_pages()."""
    topics, lay, detail = read_raw(raw)
    audit = read_audit(raw)
    gids = {p["id"] for p in gpages}
    topics_of = {p["id"]: set(p["topics"]) for p in gpages}
    # Every topic is new: none overlaps the existing question sets' topics (tuning and holdout) or the pilot's.
    excluded_terms = {questions.fold(x) for slot in questions.TOPIC_SLOTS for x in slot["terms"]}
    excluded_text = set()
    if exclude_raw:
        et, el, ed = read_raw(exclude_raw)
        excluded_terms |= {questions.fold(x) for t in et for x in t.get("terms", [])}
        excluded_text = {questions.fold(r.get(s, "")) for r in el + ed for s in SHAPES}
    dropped = collections.Counter()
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
        if not reason and overlaps(terms, seen_terms):
            reason = "overlaps an earlier topic"
        if not reason and not all(contains_any(terms, v) for v in wordings(t).values()):
            reason = "a wording has none of its key terms"
        check = questions.check_topic(all_pages, {"terms": terms}) if not reason else None
        if not reason and not check["passed"]:
            reason = "a register page holds a key term"
        if not reason and f"u{i}" not in audit:
            reason = "not audited"
        if not reason and audit[f"u{i}"]:
            reason = "the auditor found a page"
        if reason:
            dropped[f"uncovered: {reason}"] += 1
            continue
        n += 1
        unit = f"u-{n:04d}"
        new, ok = variants("uncovered", unit, t, [], {"domain": t.get("domain", ""), "topic": t.get("topic", ""),
                                                      "check": dict(check, auditor=[])})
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
        if not reason and f"l{i}" not in audit:
            reason = "not audited"
        if not reason and not set(audit[f"l{i}"]) & set(right):
            reason = "the auditor picked no right page"
        if reason:
            dropped[f"lay: {reason}"] += 1
            continue
        n += 1
        unit = f"l-{n:04d}"
        new, ok = variants("lay", unit, s, right, {"page": page, "check": {"auditor": audit[f"l{i}"]}})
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
        if part == "uncovered":
            c["byDomain"] = dict(sorted(collections.Counter(
                it["domain"].split(".")[0] for it in mine if it["shape"] == "question").items(),
                key=lambda kv: int(kv[0]) if kv[0].isdigit() else 99))
        if part == "detail":
            c["byKind"] = dict(collections.Counter(it["kind"] for it in mine if it["shape"] == "question"))
        counts[part] = c
    return items, counts, dict(sorted(dropped.items()))


def cmd_build(args):
    raw = Path(args.raw)
    out = PILOT_SET if args.pilot else SEALED_SET
    manifest_path = PILOT_MANIFEST if args.pilot else MANIFEST
    entries = json.loads(questions.REGISTER.read_text(encoding="utf-8"))["entries"]
    all_pages = questions.pilot_pages(entries, questions.FILES)
    items, counts, dropped = build(raw, all_pages, guide_pages(), args.exclude_raw)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps(it, ensure_ascii=False) + "\n" for it in items), encoding="utf-8")
    raw_files = {p.name: sha256_file(p) for p in sorted(raw.glob("*.json"))}
    manifest = {
        "plan": "docs/chatgpt-tasks/guide-challenge-1-plan.md",
        "set": {"file": out.relative_to(HERE).as_posix(), "sha256": sha256_file(out), "lines": len(items),
                "sealed": not args.pilot},
        "seed": SEED,
        "registerPagesChecked": len(all_pages),
        "briefs": {p.name: sha256_file(p) for p in sorted(BRIEFS.glob("*.md"))},
        "raw": raw_files,
        "counts": counts,
        "dropped": dropped,
    }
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
                              "(docs/chatgpt-tasks/guide-challenge-1-plan.md, 'When it is opened')")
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
    misspelled line."""
    unit_ok = collections.defaultdict(dict)          # (part, unit) -> {shape: passed}
    for it in items:
        listed, _ = f(it["question"])
        ok = not listed if it["part"] == "uncovered" else bool(set(listed) & set(it["right"]))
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
            r["listed"] = k
            r["upperBound"] = round(clopper_pearson_upper(k, len(units)), 4)
            r["bar"] = bool(units) and r["upperBound"] <= 0.05
        else:
            r["bar"] = bool(units) and passed >= 0.8 * len(units)
        out[part] = r
    out["allBars"] = all(out[p]["bar"] for p in PARTS)
    return out


def cmd_measure(args):
    import guide_test as gt
    items = load_set(args.set, args.freeze)
    candidates = {m: gt.Filter(gt.PAGES, m) for m in ("any", "all", "common")}
    if args.candidate:
        import measure
        module, name, _ = measure.load_module(args.candidate)
        candidates[args.candidate] = getattr(module, name)()
    results = {name: evaluate(f, items) for name, f in candidates.items()}
    for name, r in results.items():
        u, l, d = r["uncovered"], r["lay"], r["detail"]
        print(f"{name}: uncovered nothing listed {u['passed']}/{u['units']} (upper bound {u['upperBound']:.1%}; "
              f"bar <= 5%) | lay {l['passed']}/{l['units']} (bar 80%) | detail {d['passed']}/{d['units']} (bar 80%)"
              f" | all bars: {'yes' if r['allBars'] else 'no'}")
        for part in PARTS:
            shapes = ", ".join(f"{x} {a}/{b}" for x, (a, b) in r[part]["byShape"].items())
            a, b = r[part][TYPO]
            print(f"   {part}: {shapes}; misspelled {a}/{b} (no bar)")
    if args.json:
        Path(args.json).write_text(json.dumps(results, indent=1), encoding="utf-8")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("inputs")
    p.add_argument("--out", required=True)
    p = sub.add_parser("audit-input")
    p.add_argument("--raw", required=True)
    p.add_argument("--parts", type=int, default=1)
    p = sub.add_parser("build")
    p.add_argument("--raw", required=True)
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--exclude-raw")
    p = sub.add_parser("measure")
    p.add_argument("--set", required=True)
    p.add_argument("--freeze")
    p.add_argument("--candidate")
    p.add_argument("--json")
    args = parser.parse_args(argv)
    return {"inputs": cmd_inputs, "audit-input": cmd_audit_input, "build": cmd_build,
            "measure": cmd_measure}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
