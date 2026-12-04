"""Library method P1 for the new library: the source register, read from each document (Claude 12-04).

Lane C's lib-register-2 filled 900 entries within minutes with no record of where the values came from. Owner 12-04
("Yes"): Claude reads the documents instead. Each value must be a quote from the document with its file page, and
code (not the reader) accepts it:

    python -I tools/kb-research/register_read.py extract    front-page extracts in tools/library/out/register/
    (readers write out-<batch>.jsonl next to each batch: one line per document, format in READER below)
    python -I tools/kb-research/register_read.py merge      check every quote and write the register

Extract: for each library document on the phone plan (pdf, txt, md; the register's schema has no epub), the text of
file pages 1-12 with pdftotext, whitespace squashed exactly as test_kit.py squashes it: pages 1-4 from the start,
then passages around words that state purpose, audience, edition or supersession.

Merge: a value is kept only if its quote is on the page it names (dashes, quotes and ligatures may differ; the
document's own characters are stored). pubNumber must be printed in the first 10 pages. A subject needs its own
quote. A document whose issuer marks it historic ("Historic, archived document") is flagged historic and outdated
for every subject, with that notice as the evidence. Documents with no accepted subject are not registered and are
listed (no text layer, or nothing quotable). Base fields (id, title, publisher, licence, url) come from Lane C's entry
for the same SHA-256 where there is one, else from the reviewed catalog (docs/kb-research/review/sources.json).
Writes tools/kit/sources.json (old kit entries unchanged), the app's library/historic.json (the phone labels those
files), docs/kb-research/library/register-evidence.json and docs/kb-research/library/register-report.md.
"""
import json, re, subprocess, sys, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "tools" / "kit"
LIB = ROOT / "docs" / "kb-research" / "library"
WORK = ROOT / "tools" / "library" / "out" / "register"
PLAN = KIT / "phone-plan.json"
SOURCES = KIT / "sources.json"
SCHEMA = KIT / "sources.schema.json"
HISTORIC = ROOT / "android" / "app" / "src" / "main" / "assets" / "library" / "historic.json"
CATALOG = ROOT / "docs" / "kb-research" / "review" / "sources.json"
LANE_C = WORK / "lane-c-lib-register-2.json"  # git show chatgpt/lib-register-2:tools/kit/sources.json
PAGES = 12
BATCH_CHARS = 330_000
PART_CHARS = 85_000
KEY = re.compile(
    r"supersed|rescind|replac(?:es|ed)|cancel(?:s|led)|obsolete|purpose|scope|intended|audience|written for|"
    r"designed for|applicab|edition|revis|change \d|foreword|preface|historic|archived|this (?:publication|manual|"
    r"guide|handbook|document|report|bulletin|booklet|fact ?sheet|circular|pamphlet|book|standard|plan)", re.I)

# Areas the readers asked for (12-04), reviewed into one controlled list: a requested name maps to its canonical area.
MEDICAL_AREAS = {"first-aid", "trauma-care", "burns", "wound-care", "eye-injury", "cold-injury", "heat-illness",
                 "altitude-illness", "envenomation", "drowning", "infection", "medicines", "obstetrics", "cbrn-medical",
                 "triage", "caregiving"}  # test_kit.py MEDICAL before 12-04
NEW_MEDICAL = ["clinical-medicine", "military-medicine", "mental-health", "chronic-disease", "pediatrics",
               "reproductive-health", "rehabilitation", "surgery", "dermatology", "eye-care", "substance-use",
               "poisoning", "prehospital-care", "public-health", "aerospace-medicine", "diving-medicine",
               "maritime-medicine", "casualty-evacuation"]
NEW_OTHER = ["nutrition", "health-systems", "occupational-safety", "forestry", "woodworking", "metalworking",
             "museum-collections", "historic-preservation", "history", "civil-engineering", "surveying", "engineering",
             "education", "library-science", "language-literacy", "mathematics", "physics", "chemistry", "astronomy",
             "earth-science", "biology", "agriculture", "pest-management", "wildland-fire", "search-and-rescue",
             "law-enforcement", "military-profession", "logistics", "economics-finance", "statistics", "social-science",
             "cybersecurity", "camp-management", "water-supply", "aviation", "mountaineering"]
SYNONYMS = {
    "primary-care": "clinical-medicine", "medical-laboratory": "clinical-medicine", "hearing-care": "clinical-medicine",
    "palliative-care": "clinical-medicine", "geriatrics": "clinical-medicine", "psychology": "mental-health",
    "child-development": "education", "preventive-medicine": "public-health", "aviation-medicine": "aerospace-medicine",
    "medical-profession": "health-systems", "quality-improvement": "health-systems",
    "occupational-health": "occupational-safety", "wood-products": "forestry", "metallurgy": "metalworking",
    "fasteners": "tools", "technical-drawing": "engineering", "writing": "language-literacy",
    "writing-style": "language-literacy", "sign-language": "language-literacy", "braille": "language-literacy",
    "geology": "earth-science", "hydrology": "earth-science", "soil-science": "earth-science",
    "climate-science": "earth-science", "mining": "earth-science", "botany": "biology", "forensics": "law-enforcement",
    "leadership": "military-profession", "military-leadership": "military-profession",
    "military-drill": "military-profession", "military-training": "military-profession",
    "military-education": "military-profession", "civil-affairs": "military-profession",
    "intelligence": "military-profession", "knowledge-management": "military-profession",
    "religious-affairs": "military-profession", "religious-support": "military-profession",
    "risk-management": "military-profession", "economics": "economics-finance", "business": "economics-finance",
    "personal-finance": "economics-finance", "auditing": "economics-finance", "vital-statistics": "statistics",
    "sociology": "social-science", "data-preservation": "library-science",
    "space-medicine": "aerospace-medicine", "military-family": "military-profession",
    "emergency-medicine": "clinical-medicine", "publishing": "library-science",
    "satellite-navigation": "land-navigation", "rigging": "engineering",
    "computing": "electronics", "land-use": "agriculture",
    "cbrn-defense": "hazards", "biosecurity": "public-health", "medical-ethics": "health-systems",
}

READER = """One JSON object per line, one line per document in the batch:
{"doc": <DOC number>, "sha": "<12 hex from the DOC line>",
 "pubNumber": {"text": "...", "page": N} or null,
 "editionPrinted": {"text": "...", "page": N} or null,
 "supersedes": [{"quote": "...", "page": N}] or [],
 "audience": {"value": "lay|trained|clinician|official", "quote": "...", "page": N} or null,
 "subjects": [{"area": "<enum or new-area>", "class": 1|2|3, "quote": "...", "page": N}],
 "historic": {"quote": "...", "page": N} or null,
 "note": "short, only if something is odd"}"""


def squash(text):
    return " ".join(text.split())


FOLD = str.maketrans({"‐": "-", "‑": "-", "‒": "-", "–": "-", "—": "-", "−": "-",
                      "‘": "'", "’": "'", "“": '"', "”": '"', " ": " ", "­": ""})


def fold(text):
    """Lower-case comparison form; returns (folded, index map into the original)."""
    out, where = [], []
    for i, ch in enumerate(text):
        if unicodedata.category(ch) == "Cc" and ch != " ":
            continue  # control characters in a text layer (a backspace inside a title) are not typed in a quote
        for c in unicodedata.normalize("NFKC", ch).translate(FOLD).casefold():
            if c == " " and out and out[-1] == " ":
                continue
            out.append(c)
            where.append(i)
    return "".join(out), where


def locate(quote, page_text):
    """The document's own text for `quote` on this page, or None."""
    if not quote or not page_text:
        return None
    if quote in page_text:
        return quote
    fq, _ = fold(squash(quote))
    fp, where = fold(page_text)
    at = fp.find(fq.strip())
    if at < 0 or not fq.strip():
        return None
    end = at + len(fq.strip()) - 1
    return page_text[where[at]:where[end] + 1]


def pdf_pages(path, last=PAGES):
    r = subprocess.run(["pdftotext", "-q", "-enc", "UTF-8", "-f", "1", "-l", str(last), str(path), "-"],
                       capture_output=True)
    return [squash(p) for p in r.stdout.decode("utf-8", errors="replace").split("\f")][:last]


def doc_pages(path, last=PAGES):
    if path.suffix.lower() == ".pdf":
        return pdf_pages(path, last)
    return [squash(path.read_text(encoding="utf-8", errors="replace"))]


def pages_for(ix, r):
    """The pages a reading is checked against: the first PAGES, or up to the page its audience quote cites (the
    audience pass looked for a stated reader further in, e.g. a guideline's "Target audience" section)."""
    page = str(((r or {}).get("audience") or {}).get("page") or "")
    return doc_pages(KIT / ix["pc"], max(PAGES, int(page) if page.isdigit() else 0))


def snippets(text, skip, width=200, most=3):
    spans = []
    for m in KEY.finditer(text, skip):
        a, b = max(skip, m.start() - width), min(len(text), m.end() + width)
        if spans and a <= spans[-1][1]:
            spans[-1][1] = b
        else:
            spans.append([a, b])
        if len(spans) >= most:
            break
    return [text[a:b] for a, b in spans]


def targets():
    plan = json.loads(PLAN.read_text(encoding="utf-8"))["items"]
    out = []
    for it in plan:
        if it["part"] != "library" or not it["phone"].startswith("docs/"):
            continue
        if Path(it["phone"]).suffix.lower() not in (".pdf", ".txt", ".md"):
            continue
        out.append(it)
    return out


def catalog():
    return {s["id"]: s for s in json.loads(CATALOG.read_text(encoding="utf-8"))}


def extract():
    WORK.mkdir(parents=True, exist_ok=True)
    cat = catalog()
    docs = sorted(targets(), key=lambda it: (it["pc"].split("/")[2], it.get("id", ""), it["pc"]))
    seen_id = Counter()
    blocks, index = [], []
    for n, it in enumerate(docs, 1):
        path = KIT / it["pc"]
        pages = doc_pages(path)
        c = cat.get(it.get("id"), {})
        sib = seen_id[it.get("id")]
        seen_id[it.get("id")] += 1
        head = (f"=== DOC {n} | sha {it['sha256'][:12]} | file: {it['phone'][5:]} | catalog: title {c.get('ti')!r}, "
                f"issuer {c.get('iss')!r}, pub {c.get('pub')!r}, edition {c.get('ed')!r} | pages read: {len(pages)}")
        lines = [head]
        limits = [1000, 700, 500, 400] if sib == 0 else [450, 250, 0, 0]
        empty = 0
        for p, text in enumerate(pages, 1):
            if not text:
                empty += 1
                if p <= 4:
                    lines.append(f"[p{p}] (no text)")
                continue
            keep = limits[p - 1] if p <= 4 else 0
            if keep:
                lines.append(f"[p{p}] {text[:keep]}")
            for s in snippets(text, keep, most=3 if sib == 0 else 1):
                lines.append(f"[p{p} …] {s}")
        if empty == len(pages):
            lines.append("(no text layer on the pages read: likely a scan)")
        blocks.append("\n".join(lines))
        index.append({"doc": n, "sha256": it["sha256"], "pc": it["pc"], "phone": it["phone"], "id": it.get("id"),
                      "pages": len(pages), "noText": empty == len(pages)})
    batches, cur, size = [], [], 0
    for b, ix in zip(blocks, index):
        if cur and size + len(b) > BATCH_CHARS:
            batches.append(cur)
            cur, size = [], 0
        cur.append((b, ix))
        size += len(b)
    if cur:
        batches.append(cur)
    for k, batch in enumerate(batches, 1):
        parts, part, psize = [], [], 0
        for b, _ in batch:
            if part and psize + len(b) > PART_CHARS:
                parts.append(part)
                part, psize = [], 0
            part.append(b)
            psize += len(b)
        parts.append(part)
        for j, part in enumerate(parts, 1):
            (WORK / f"batch{k:02d}-part{j}.txt").write_text("\n\n".join(part) + "\n", encoding="utf-8")
        for _, ix in batch:
            ix["batch"] = k
        print(f"batch {k:02d}: docs {batch[0][1]['doc']}-{batch[-1][1]['doc']}, {len(parts)} parts, "
              f"{sum(len(b) for b, _ in batch) // 1000} kB")
    (WORK / "index.json").write_text(json.dumps(index, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{len(index)} documents, {sum(i['noText'] for i in index)} with no text layer, {len(batches)} batches")


def year_of(text):
    m = re.search(r"\b(1[89]\d\d|20\d\d)\b", text or "")
    return m.group(1) if m else None


def edition_matches(edition, printed):  # same rule as test_kit.py
    return edition[:4] in printed or re.search(r"[–/-]" + edition[2:4] + r"\b", printed) is not None


def test_squash(text):  # test_kit.py's rule for publication numbers
    return re.sub(r"\s", "", text).replace("–", "-").replace("—", "-").casefold()


def judge(ix, r, pages, areas, audiences):
    """Keep only what is on its page. Returns fields, subjects, subject evidence, historic note, evidence, problems."""
    problems = []
    ev = {"doc": ix["phone"][5:], "sha256": ix["sha256"]}

    def on_page(item, key):
        try:
            p = int(item["page"])
        except Exception:
            return None, None
        if not 1 <= p <= len(pages):
            return None, p
        return locate(str(item.get(key) or ""), pages[p - 1]), p

    e = {}
    pn = r.get("pubNumber")
    if pn and pn.get("text"):
        if test_squash(pn["text"]) and test_squash(pn["text"]) in test_squash(" ".join(pages[:10])):
            e["pubNumber"] = pn["text"].strip()
            ev["pubNumber"] = {"page": pn.get("page")}
        else:
            problems.append(("pubNumber", f"{pn['text']!r} is not printed in the first 10 pages"))
    ep = r.get("editionPrinted")
    if ep and ep.get("text"):
        text, p = on_page(ep, "text")
        if text:
            e["editionPrinted"] = {"text": text, "page": p}
        else:
            problems.append(("editionPrinted", f"{ep['text']!r} is not on page {ep.get('page')}"))
    sup = []
    for s in r.get("supersedes") or []:
        text, p = on_page(s, "quote")
        if text and re.search(r"supersed|superced|rescind|replac|cancel|obsolete", text, re.I):
            sup.append({"quote": text, "page": p})
        else:
            problems.append(("supersedes", f"{s.get('quote')!r} is not on page {s.get('page')} or states no supersession"))
    if sup:
        e["supersedes"] = sup
    au = r.get("audience")
    if au and au.get("value"):
        text, p = on_page(au, "quote")
        if au["value"] not in audiences:
            problems.append(("audience", f"{au['value']!r} is not one of {sorted(audiences)}"))
        elif text:
            e["audience"] = au["value"]
            ev["audience"] = {"page": p, "quote": text}
        else:
            problems.append(("audience", f"quote {au.get('quote')!r} is not on page {au.get('page')}"))
    hist = None
    h = r.get("historic")
    if h and h.get("quote"):
        text, p = on_page(h, "quote")
        if text and re.search(r"historic|archived|no longer|not (?:be )?current|obsolete|superseded", text, re.I):
            hist = f'"{text}" (file page {p})'
        else:
            problems.append(("historic", f"{h.get('quote')!r} is not on page {h.get('page')} or is not a notice"))
    subs, sev = [], []
    for s in r.get("subjects") or []:
        area = SYNONYMS.get(s.get("area"), s.get("area"))
        if area not in areas:
            problems.append(("subject: area not in schema", f"{area!r} (kept as a request for a new area)"))
            continue
        if s.get("class") not in (1, 2, 3) or area in {x["area"] for x in subs}:
            problems.append(("subject: bad class or repeat", f"{area} class {s.get('class')!r}"))
            continue
        text, p = on_page(s, "quote")
        if not text:
            problems.append(("subject: quote not on page", f"{area}: {s.get('quote')!r} is not on page {s.get('page')}"))
            continue
        sub = {"area": area, "class": s["class"]}
        if hist:
            sub["outdated"] = {"evidence": f"The issuer marks the document historic: {hist}"}
        subs.append(sub)
        sev.append({"area": area, "page": p, "quote": text})
    return e, subs, sev, hist, ev, problems


def check(batch, prefix="out"):
    """For a reader: every problem in <prefix>-batchNN-*.jsonl, and documents of the batch with no line."""
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    areas = set(schema["$defs"]["subject"]["properties"]["area"]["enum"])
    audiences = set(schema["$defs"]["entry"]["properties"]["audience"]["enum"])
    index = {i["doc"]: i for i in json.loads((WORK / "index.json").read_text(encoding="utf-8"))}
    if prefix == "out3":  # adjudication packet K
        mine = set(json.loads((WORK / "adj-index.json").read_text(encoding="utf-8"))[str(int(batch))])
    elif prefix == "out4":  # audience packet K
        mine = set(json.loads((WORK / "aud-index.json").read_text(encoding="utf-8"))[str(int(batch))])
    elif prefix == "out5":  # patches: out5-<name>.jsonl, for the documents its sweep index lists (any, for an audit)
        sweep = WORK / "sweep-index.json"
        listed = json.loads(sweep.read_text(encoding="utf-8")).get(batch) if sweep.is_file() else None
        mine = set(listed) if listed else set(index)
    else:
        mine = {n for n, i in index.items() if i["batch"] == int(batch)}
    seen = set()
    bad = 0
    if prefix == "out5":
        pattern = f"out5-{batch}.jsonl"
    else:
        pattern = {"out3": f"out3-adj{int(batch):02d}.jsonl", "out4": f"out4-aud{int(batch):02d}.jsonl"}.get(
            prefix, f"{prefix}-batch{int(batch):02d}-*.jsonl")
    for f in sorted(WORK.glob(pattern)):
        for k, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                r = json.loads(line)
                ix = index[int(r["doc"])]
                assert ix["sha256"].startswith(r["sha"]) and ix["doc"] in mine
            except Exception as x:
                print(f"{f.name} line {k}: not a valid line for this batch ({x!r})")
                bad += 1
                continue
            seen.add(ix["doc"])
            _, subs, _, _, _, problems = judge(ix, r, pages_for(ix, r), areas, audiences)
            if prefix == "out5":  # a patch is checked only on the fields it sets
                problems = [x for x in problems if x[0] in r]
            if prefix == "out4":  # audience only
                problems = [x for x in problems if x[0] == "audience"]
                if not r.get("audience"):
                    print(f"DOC {ix['doc']}: no audience given" + (f" (note: {r['note']})" if r.get("note") else ""))
            for kind, what in problems:
                print(f"DOC {ix['doc']}: {kind}: {what}")
                bad += 1
            if not subs and not ix["noText"] and prefix not in ("out4", "out5"):
                print(f"DOC {ix['doc']}: no subject kept")
                bad += 1
    missing = sorted(mine - seen) if prefix != "out5" or mine != set(index) else []
    if missing:
        print(f"no line yet for DOC {', '.join(map(str, missing))}")
    print(f"batch {batch}: {len(seen)} of {len(mine) if missing or prefix != 'out5' else len(seen)} documents read, "
          f"{bad} problems")


def read_lines(prefix, index):
    out = {}
    for f in sorted(WORK.glob(f"{prefix}-*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
                if index[int(r["doc"])]["sha256"].startswith(r["sha"]):
                    out[int(r["doc"])] = r
            except Exception:
                continue
    return out


def subject_set(r):
    return frozenset((SYNONYMS.get(x.get("area"), x.get("area")), x.get("class")) for x in (r or {}).get("subjects") or [])


def blocks_of():
    blocks = {}
    for f in sorted(WORK.glob("batch*-part*.txt")):
        for b in f.read_text(encoding="utf-8").split("\n\n=== DOC "):
            b = b if b.startswith("=== DOC") else "=== DOC " + b
            m = re.match(r"=== DOC (\d+) ", b)
            if m:
                blocks[int(m.group(1))] = b.strip()
    return blocks


def audience():
    """Documents whose final subjects are medical but that have no audience: one packet for an audience reader."""
    todo = json.loads((WORK / "aud-todo.json").read_text(encoding="utf-8"))
    blocks = blocks_of()
    text = "\n".join(f"##### DOC {n}\n{blocks[int(n)]}\n--- subjects ---\n{json.dumps(subs, ensure_ascii=False)}\n"
                     for n, subs in todo.items())
    (WORK / "aud01.txt").write_text(text, encoding="utf-8")
    (WORK / "aud-index.json").write_text(json.dumps({"1": [int(n) for n in todo]}), encoding="utf-8")
    print(f"{len(todo)} documents -> aud01.txt ({len(text):,} chars)")


SUPERSESSION = re.compile(r"(?i)\b(supersed\w*|superced\w*|cancel(?:s|led|ing)?\b|rescind\w*|replaces|obsolete[sd]?)\b")


def sweep(per_packet="55"):
    """Audit 2 found a supersession stated in a preface and missed. List every registered library document whose
    extract has supersession wording but no supersedes value, with the passages that hold it, for a reader."""
    index = {i["sha256"]: i for i in json.loads((WORK / "index.json").read_text(encoding="utf-8"))}
    patched = {int(json.loads(x)["doc"]) for f in WORK.glob("out5-audit*.jsonl")
               for x in f.read_text(encoding="utf-8").splitlines() if x.strip()}
    blocks = blocks_of()
    todo = []
    for e in json.loads(SOURCES.read_text(encoding="utf-8"))["entries"]:
        if not e["id"].startswith("lib-") or e.get("supersedes") or e["sha256"] not in index:
            continue
        n = index[e["sha256"]]["doc"]
        head, *rest = re.split(r"\n(?=\[p\d+)", blocks.get(n, ""))
        segs = [x for x in rest if SUPERSESSION.search(x)]
        if segs and n not in patched:
            todo.append((n, "\n".join([head, rest[0]] + [x for x in segs if x is not rest[0]])))
    k = int(per_packet)
    packets = [todo[i:i + k] for i in range(0, len(todo), k)]
    names = {}
    for j, packet in enumerate(packets, 1):
        name = f"sup{j:02d}"
        (WORK / f"{name}.txt").write_text("\n\n".join(f"##### DOC {n}\n{t}" for n, t in packet), encoding="utf-8")
        names[name] = [n for n, _ in packet]
    (WORK / "sweep-index.json").write_text(json.dumps(names), encoding="utf-8")
    print(f"{len(todo)} documents -> {', '.join(f'{a} ({len(b)})' for a, b in names.items())}")


def sample(seed, n="40", exclude=""):
    """An audit sample: n registered library entries drawn with seed, minus the DOCs in the exclude files."""
    import random
    index = {i["sha256"]: i for i in json.loads((WORK / "index.json").read_text(encoding="utf-8"))}
    skip = {int(x) for f in filter(None, exclude.split(","))  # earlier samples, comma-separated
            for x in re.findall(r"=== DOC (\d+) ", (WORK / f).read_text(encoding="utf-8"))}
    keep = ("audience", "pubNumber", "editionPrinted", "supersedes", "subjects", "flags")
    pool = [e for e in json.loads(SOURCES.read_text(encoding="utf-8"))["entries"]
            if e["id"].startswith("lib-") and e["sha256"] in index and index[e["sha256"]]["doc"] not in skip]
    picked = random.Random(int(seed)).sample(sorted(pool, key=lambda e: e["id"]), int(n))
    blocks = blocks_of()
    out = []
    for k, e in enumerate(picked, 1):
        values = {f: e[f] for f in keep if f in e}
        values["subjects"] = [{"area": x["area"], "class": x["class"]} for x in values.get("subjects", [])]
        out.append(f"##### ITEM {k}\n{blocks[index[e['sha256']]['doc']]}\n--- register values ---\n"
                   f"{json.dumps(values, ensure_ascii=False)}\n")
    (WORK / f"audit-sample-{seed}.txt").write_text("\n".join(out), encoding="utf-8")
    print(f"{len(out)} items from {len(pool)} entries -> audit-sample-{seed}.txt")


def compare():
    """Double coding: pass 1 (out-) against pass 2 (out2-); disagreements go to adjudication packets."""
    import random
    index = {i["doc"]: i for i in json.loads((WORK / "index.json").read_text(encoding="utf-8"))}
    one, two = read_lines("out", index), read_lines("out2", index)
    blocks = {}
    for f in sorted(WORK.glob("batch*-part*.txt")):
        for b in f.read_text(encoding="utf-8").split("\n\n=== DOC "):
            b = b if b.startswith("=== DOC") else "=== DOC " + b
            m = re.match(r"=== DOC (\d+) ", b)
            if m:
                blocks[int(m.group(1))] = b.strip()
    stats = Counter()
    todo = []
    for n in sorted(index):
        if n not in one or n not in two:
            stats["missing a pass"] += 1
            continue
        a, b = subject_set(one[n]), subject_set(two[n])
        if a == b:
            stats["same areas and classes"] += 1
        elif {x for x, _ in a} == {x for x, _ in b}:
            stats["same areas, class differs"] += 1
            todo.append(n)
        else:
            stats["areas differ"] += 1
            todo.append(n)
    rng = random.Random(20261204)
    packets, cur, size = [], [], 0
    for n in todo:
        pair = [one[n].get("subjects") or [], two[n].get("subjects") or []]
        rng.shuffle(pair)  # the adjudicator does not know which pass is which
        text = (f"##### DOC {n}\n{blocks[n]}\n--- reading A ---\n{json.dumps(pair[0], ensure_ascii=False)}\n"
                f"--- reading B ---\n{json.dumps(pair[1], ensure_ascii=False)}\n")
        if cur and size + len(text) > PART_CHARS * 3:
            packets.append(cur)
            cur, size = [], 0
        cur.append((n, text))
        size += len(text)
    if cur:
        packets.append(cur)
    adj = {}
    for k, packet in enumerate(packets, 1):
        (WORK / f"adj{k:02d}.txt").write_text("\n".join(t for _, t in packet), encoding="utf-8")
        adj[str(k)] = [n for n, _ in packet]
    (WORK / "adj-index.json").write_text(json.dumps(adj), encoding="utf-8")
    print(dict(stats), f"-> {len(todo)} to adjudicate in {len(packets)} packets")


def merge():
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    areas = set(schema["$defs"]["subject"]["properties"]["area"]["enum"])
    audiences = set(schema["$defs"]["entry"]["properties"]["audience"]["enum"])
    index = {i["doc"]: i for i in json.loads((WORK / "index.json").read_text(encoding="utf-8"))}
    lane_c = {e["sha256"]: e for e in json.loads(LANE_C.read_text(encoding="utf-8"))["entries"]
              if e["id"].startswith("lib-")}
    cat = catalog()
    manifest = {f["sha256"]: f for f in json.loads((LIB / "manifest.json").read_text(encoding="utf-8"))["files"]
                if f.get("sha256")}
    reads = {}
    bad_lines = 0
    for f in sorted(WORK.glob("out-*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
                ix = index[int(r["doc"])]
                assert ix["sha256"].startswith(r["sha"])
            except Exception:
                bad_lines += 1
                continue
            reads[ix["doc"]] = r
    two, three, four = read_lines("out2", index), read_lines("out3", index), read_lines("out4", index)
    patches = defaultdict(list)  # out5: audit fixes and sweeps, applied in file order, still checked by judge()
    for f in sorted(WORK.glob("out5-*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                x = json.loads(line)
                if index[int(x["doc"])]["sha256"].startswith(x["sha"]):
                    patches[int(x["doc"])].append(x)
    source_of_subjects = Counter()
    for n, r in reads.items():  # subjects: adjudicated > both passes agree > pass 1 alone
        if n in three:
            r["subjects"] = three[n].get("subjects") or []
            source_of_subjects["adjudicated"] += 1
        elif n in two and subject_set(two[n]) == subject_set(r):
            source_of_subjects["both passes agree"] += 1
        else:
            source_of_subjects["pass 1 only (not yet adjudicated)"] += 1
        if not r.get("audience") and (four.get(n) or {}).get("audience"):  # the audience pass
            r["audience"] = four[n]["audience"]
            source_of_subjects["audience from the audience pass"] += 1
        for x in patches.get(n, []):
            for k in ("subjects", "pubNumber", "editionPrinted", "audience", "historic"):
                if k in x:
                    r[k] = x[k]
            if x.get("supersedes"):
                r["supersedes"] = (r.get("supersedes") or []) + x["supersedes"]
                source_of_subjects["supersedes added by the sweep or an audit"] += 1
            source_of_subjects["patched (audit fix or sweep)"] += 1
    data = json.loads(SOURCES.read_text(encoding="utf-8"))
    old = [e for e in data["entries"] if not e["id"].startswith("lib-")]
    old_sha = {e.get("sha256") for e in old}
    entries, evidence, dropped, unregistered, new_areas = [], [], Counter(), [], Counter()
    agree = Counter()
    pages_cache = {}
    medical = MEDICAL_AREAS | set(NEW_MEDICAL)
    siblings = Counter(i["id"] for i in index.values())
    judged = {}
    aud_todo = {}
    for n, ix in sorted(index.items()):
        r = reads.get(n)
        if ix["sha256"] in old_sha:
            continue  # the same bytes are an old kit document, already registered
        if r is None:
            unregistered.append((ix, "not read"))
            continue
        pages = pages_cache.setdefault(n, pages_for(ix, r))
        judged[n] = judge(ix, r, pages, areas, audiences)
        for kind, _ in judged[n][5]:
            dropped[kind] += 1
        for x in r.get("subjects") or []:
            if SYNONYMS.get(x.get("area"), x.get("area")) not in areas:
                new_areas[x.get("area")] += 1
    # A series shares its audience: a file whose own pages state none takes the one its sibling files state.
    series_audience = defaultdict(Counter)
    first_quote = {}
    for n, (e, *_rest) in judged.items():
        if "audience" in e:
            key = (index[n]["id"], e["audience"])
            series_audience[index[n]["id"]][e["audience"]] += 1
            first_quote.setdefault(key, (index[n]["phone"][5:], _rest[3]["audience"]))
    for n, (e, subs, sev, hist, ev, problems) in judged.items():
        ix = index[n]
        if not subs:
            unregistered.append((ix, "no subject with a quote on its page" + (" (no text layer)" if ix["noText"] else "")))
            continue
        if medical & {x["area"] for x in subs} and "audience" not in e:
            votes = series_audience.get(ix["id"])
            if votes and len(votes) == 1:
                value = next(iter(votes))
                src, q = first_quote[(ix["id"], value)]
                e["audience"] = value
                ev["audience"] = {"file": src, **q}
            else:
                unregistered.append((ix, "medical subject, but no audience is stated in its pages or its series"))
                aud_todo[str(n)] = [{"area": x["area"], "class": x["class"]} for x in subs]
                continue
        ev["subjects"] = sev
        base = lane_c.get(ix["sha256"])
        c = cat.get(ix["id"], {})
        mf = manifest.get(ix["sha256"], {})
        file_name = ix["phone"][5:]
        printed_year = year_of(e["editionPrinted"]["text"]) if e.get("editionPrinted") else None
        if siblings[ix["id"]] > 1:
            edition = printed_year  # a catalog date names the collection, not this file
        else:
            edition = (base or {}).get("edition") or year_of(mf.get("edition") or c.get("ed")) or printed_year
        if base:
            entry = {k: base[k] for k in ("id", "file", "title", "publisher", "edition", "sha256", "origin", "url",
                                         "licence", "tier") if k in base}
            entry["file"] = file_name
            entry["edition"] = edition
        else:
            url = mf.get("url") if (mf.get("url") or "").startswith("https://") else None
            entry = {"id": f"lib-{(ix['id'] or 'x').lower()}-{ix['sha256'][:12]}", "file": file_name,
                     "title": c.get("ti") or mf.get("title") or Path(file_name).stem,
                     "publisher": c.get("iss") or "not recorded", "edition": edition, "sha256": ix["sha256"],
                     "origin": "url" if url else "browser-copy", "url": url,
                     "licence": c.get("lic") or "not recorded",
                     "tier": "reference" if file_name.startswith("reference/") else "own"}
            if url is None:
                entry.pop("url")
        flags = []
        if hist:
            flags.append("historic")
        if e.get("editionPrinted") and entry.get("edition") and not edition_matches(entry["edition"],
                                                                                   e["editionPrinted"]["text"]):
            flags.append("edition-printed-differs")
        if entry.get("url"):
            entry["url"] = entry["url"].replace(" ", "%20")  # the schema wants no spaces
        entry["flags"] = flags
        entry.update(e)
        entry["subjects"] = subs
        if base:
            agree["lane C subjects same"] += {x["area"] for x in base.get("subjects", [])} == {x["area"] for x in subs}
            agree["lane C entries compared"] += 1
            agree["lane C audience same"] += base.get("audience") == entry.get("audience")
        entries.append(entry)
        evidence.append(ev)
    ids = Counter(e["id"] for e in entries)
    for e in entries:
        if ids[e["id"]] > 1:
            e["id"] = f"{e['id']}-{e['sha256'][12:16]}"
    data["entries"] = old + entries
    (WORK / "aud-todo.json").write_text(json.dumps(aud_todo), encoding="utf-8")
    SOURCES.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    historic = sorted({name.rsplit("/", 1)[-1] for x in data["entries"] if "historic" in x["flags"]
                       for name in [x["file"], (x.get("trim") or {}).get("output")] if name})  # test_kit's rule
    HISTORIC.write_text(json.dumps(historic, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (LIB / "register-evidence.json").write_text(json.dumps(
        {"note": "Where each register value of the new library comes from: file page and the document's own words. "
                 "Written by tools/kb-research/register_read.py merge; every quote was found on its page by code.",
         "documents": evidence}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    rep = ["# Library register: read from the documents (Claude 12-04)", "",
           f"- Documents on the phone plan (pdf, txt, md): {len(index)}; already in the old kit: "
           f"{sum(1 for i in index.values() if i['sha256'] in old_sha)}",
           f"- Registered with quoted evidence: {len(entries)}; not registered: {len(unregistered)}; "
           f"unreadable reader lines: {bad_lines}",
           f"- With audience {sum('audience' in e for e in entries)}, printed edition "
           f"{sum('editionPrinted' in e for e in entries)}, publication number {sum('pubNumber' in e for e in entries)}, "
           f"supersedes {sum('supersedes' in e for e in entries)}, historic {sum('historic' in e['flags'] for e in entries)}, "
           f"edition-printed-differs {sum('edition-printed-differs' in e['flags'] for e in entries)}",
           f"- Values dropped because the quote was not on its page: {dict(dropped)}",
           f"- Subjects from: {dict(source_of_subjects)}",
           f"- Against Lane C's unevidenced entries: {dict(agree)}",
           f"- Areas the readers asked for that the schema lacks: {dict(new_areas.most_common())}", "",
           "## Not registered", ""]
    rep += [f"- `{ix['phone'][5:]}`: {why}" for ix, why in unregistered]
    (LIB / "register-report.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
    print("\n".join(rep[:9]))


if __name__ == "__main__":
    {"extract": extract, "merge": merge, "check": check, "compare": compare,
     "audience": audience, "sample": sample, "sweep": sweep}[sys.argv[1]](*sys.argv[2:])
