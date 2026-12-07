"""Library method P1: the intended audience of register entries that have none (Claude 12-07).

Source cards may quote only sources whose audience is recorded (medical topics: lay only; other topics: lay,
trained or official; clinician never). 911 of the 1,919 register entries had no `audience`. This codes them by the
register's own method (library-method.md, P1 row): two independent coders of different model families, blind to
each other, each giving a value, a verbatim quote and its page; code checks every quote; disagreements and
unverified answers are adjudicated blind from the same evidence.

    python -I audience.py packets                 evidence packets from each document's own pages (pdftotext)
    python -I audience.py code --coder gemini     run one coder (resumable; run the two coders at the same time)
    python -I audience.py code --coder claude
    python -I audience.py compare                 verify quotes, agreement and kappa, write the adjudication packet
    (the adjudicator writes out/audience/adjudicated.jsonl, one line per adjudicated document)
    python -I audience.py merge                   audience-coded.json and docs/library-audience-report.md

`tools/kit/` is frozen: the register is read, never written. Results go to this folder (audience-coded.json) and the
report. Working data (packets, coder answers, page cache) go to tools/library/out/audience/ (never committed).
Kit files are read from BASTION_DATA (default: this checkout), so a worktree can read the main checkout's kit.

Coders run through the Antigravity CLI (agy) on the owner's subscription: one fresh `agy` conversation per batch,
sandboxed, in an empty work folder, prompt on stdin (stream-json) so a batch is not limited by the command line.
A reply that is not a JSON array of valid objects fails closed (the batch is retried, then left for adjudication).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA = Path(os.environ.get("BASTION_DATA") or ROOT)
sys.path.insert(0, str(ROOT / "tools" / "kb-research"))
from register_read import locate, squash  # noqa: E402  the register's own quote check

SOURCES = ROOT / "tools" / "kit" / "sources.json"       # frozen: read only
KIT = DATA / "tools" / "kit"
PLAN = KIT / "phone-plan.json"
OUT = DATA / "tools" / "library" / "out" / "audience"
PROMPT = HERE / "CODER.md"
CODED = HERE / "audience-coded.json"
REPORT = ROOT / "docs" / "library-audience-report.md"

VALUES = ("lay", "trained", "clinician", "official")
ANSWERS = VALUES + ("unknown",)
CODERS = {"gemini": "gemini-4-neon-high", "claude": "claude-sonnet-5-5-high"}
AGY = Path.home() / "AppData" / "Local" / "Microsoft" / "WinGet" / "Packages" / \
    "Google.AntigravityCLI_Microsoft.Winget.Source_8wekyb3d8bbwe" / "agy.exe"
WORKDIR = Path.home() / ".bastion-gemini" / "agy-work"
QUOTA = ("RESOURCE_EXHAUSTED", "QUOTA", "RATE_LIMIT")
SEED = 20261207
BATCH = 20
READ_PAGES = 30            # pages searched for audience statements
DOC_CHARS = 4200           # evidence packet ceiling per document
CALIBRATION_PER_VALUE = 10
AUDIT_SAMPLE = 40
QUOTE_WORDS = 40           # the prompt asks for 30; a little slack before an answer is refused

TIGHT = re.compile(  # a statement of the reader: shown first, with more of what follows it
    r"intended audience|target(?:ed)? (?:audience|readers?|users?)|(?:primary|principal) audience|audience (?:for|of) "
    r"this|(?:intended|written|designed|prepared|developed|meant|aimed) (?:primarily |specifically |mainly |chiefly )?"
    r"(?:for|at) |for (?:the )?use (?:of|by) |who should (?:use|read)|this (?:manual|guide|guidebook|handbook|"
    r"publication|book|document|bulletin|booklet|pamphlet|fact ?sheet|course|report|series|brief|note|card|leaflet) "
    r"(?:is|was|has been) (?:for|written|designed|intended|prepared|meant|addressed)", re.I)
STRONG = re.compile(
    r"intended (?:for|to|as|primarily|audience)|target(?:ed)? (?:audience|readers?|users?)|audience|"
    r"written (?:for|primarily|to help|by \w+ for)|designed (?:for|to help|as a|primarily)|prepared (?:for|as a)|"
    r"(?:for|to) (?:the )?use (?:of|by)|(?:meant|aimed) (?:for|at)|who should (?:use|read)|users? of this|"
    r"readers? (?:of|who|will)|this (?:publication|manual|guide|guidebook|handbook|document|report|bulletin|booklet|"
    r"fact ?sheet|circular|pamphlet|book|course|brief|note|card|standard|plan|text|leaflet|series|curriculum|"
    r"field manual|training)\b[^.]{0,60}?\b(?:for|to help|assists?|provides?|gives?)\b|"
    r"\bfor (?:farmers|homeowners|landowners|teachers|educators|students|volunteers|employers|workers|officials|"
    r"planners|emergency managers|managers|physicians|clinicians|nurses|health ?care (?:providers|professionals|"
    r"workers)|soldiers|commanders|families|parents|the (?:general )?public|consumers|travell?ers|operators|"
    r"technicians|engineers|inspectors|extension)", re.I)
NOISE = re.compile(r"not (?:be )?intended to|intended to imply|endorse|\.{5,}|(?:\. ){4,}|…{2,}", re.I)  # disclaimers, contents
WEAK = re.compile(r"purpose|scope|foreword|preface|introduction|applicab|about this|how to use", re.I)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def text_sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def pdftotext() -> str:
    found = os.environ.get("PDFTOTEXT") or shutil.which("pdftotext")
    if not found and shutil.which("git"):  # Git for Windows ships poppler in ucrt64
        candidate = Path(shutil.which("git")).resolve().parents[1] / "ucrt64" / "bin" / "pdftotext.exe"
        found = str(candidate) if candidate.exists() else None
    if not found:
        raise SystemExit("pdftotext not found (set PDFTOTEXT)")
    return found


def read_pages(path: Path, first: int = 1, last: int = READ_PAGES) -> list[str]:
    """Whitespace-squashed text of file pages first..last (register_read's form); a text file is one page."""
    if path.suffix.lower() != ".pdf":
        return [squash(path.read_text(encoding="utf-8", errors="replace"))] if first == 1 else []
    r = subprocess.run([pdftotext(), "-q", "-enc", "UTF-8", "-f", str(first), "-l", str(last), str(path), "-"],
                       capture_output=True)
    pages = r.stdout.decode("utf-8", errors="replace").split("\f")
    if pages and not pages[-1].strip():
        pages = pages[:-1]
    return [squash(p) for p in pages][:last - first + 1]


@lru_cache(maxsize=4096)
def page_text(path_str: str, page: int) -> str:
    pages = read_pages(Path(path_str), page, page)
    return pages[0] if pages else ""


# --------------------------------------------------------------------------------------------------- resolve files

def register() -> list[dict]:
    return json.loads(SOURCES.read_text(encoding="utf-8"))["entries"]


def resolve(entries: list[dict], plan: dict) -> dict[str, dict]:
    """Register id -> {"pc": path relative to tools/kit, "how": ...} the way convert.py does: the phone plan maps
    each phone name to its PC file (matched by SHA-256). Entries retired from the plan (a library copy replaced
    them) keep their old kit file, docs/<file>. A planned file absent on disk is "file missing", never guessed."""
    by_sha = {i["sha256"]: i for i in plan["items"] if i.get("sha256")}
    retired = {r["sha256"]: r for r in plan.get("retired", [])}
    out = {}
    for e in entries:
        item = by_sha.get(e["sha256"])
        if item:
            rel, how = item["pc"], "phone plan"
        elif e["sha256"] in retired:
            rel, how = retired[e["sha256"]]["file"], "retired from the phone plan; old kit file"
        else:
            out[e["id"]] = {"pc": None, "how": "not on the phone plan", "exists": False}
            continue
        out[e["id"]] = {"pc": rel, "how": how, "exists": (KIT / rel).is_file()}
    return out


# --------------------------------------------------------------------------------------------------- packets

def windows(pages: list[str], pattern, before: int, after: int) -> list[tuple[int, int, int]]:
    """(page, start, end) of a passage around every match, skipping disclaimers and contents lines."""
    found = []
    for n, text in enumerate(pages, 1):
        for m in pattern.finditer(text):
            if NOISE.search(text[max(0, m.start() - 20):m.end() + 60]):
                continue
            found.append((n, max(0, m.start() - before), min(len(text), m.end() + after)))
    return found


def packet(key: str, entry: dict, pages: list[str]) -> str:
    """The title-page start of pages 1-3, then passages that state a reader (TIGHT), then passages with audience
    or purpose words (STRONG, WEAK), each shown once, until DOC_CHARS."""
    head = (f"=== {key} | file: {entry['file']} | catalog (context, not evidence): {entry.get('title')} / "
            f"{entry.get('publisher')} | pages read: {len(pages)}")
    lines, used, shown = [head], len(head), defaultdict(list)
    if not any(pages):
        lines.append("(no text layer on the pages read: likely a scan)")
        return "\n".join(lines)
    heads = [1500] if len(pages) == 1 else [900, 500, 300]
    for n, keep in enumerate(heads, 1):
        if n <= len(pages) and pages[n - 1]:
            lines.append(f"[p{n}] {pages[n - 1][:keep]}")
            used += min(keep, len(pages[n - 1]))
            shown[n].append((0, keep))
    for pattern, before, after, most in ((TIGHT, 150, 450, 5), (STRONG, 250, 250, 4), (WEAK, 200, 200, 2)):
        taken = 0
        for n, a, b in windows(pages, pattern, before, after):
            if taken >= most:
                break
            if any(a < y and x < b for x, y in shown[n]):
                continue  # overlaps a passage already shown
            if used + (b - a) > DOC_CHARS:
                continue
            lines.append(f"[p{n} …] {pages[n - 1][a:b]}")
            used += b - a
            shown[n].append((a, b))
            taken += 1
    return "\n".join(lines)


def calibration_sample(entries: list[dict], files: dict) -> list[str]:
    """Already-coded entries, CALIBRATION_PER_VALUE per value, mixed blind into the coders' batches: the coders and
    the definitions are checked against the register's existing codes."""
    rng = random.Random(SEED)
    picked = []
    for value in VALUES:
        pool = sorted(e["id"] for e in entries if e.get("audience") == value and files[e["id"]]["exists"])
        picked += rng.sample(pool, CALIBRATION_PER_VALUE)
    return picked


def make_packets(_args) -> int:
    entries = register()
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    files = resolve(entries, plan)
    todo = [e for e in entries if not e.get("audience")]
    calib = set(calibration_sample(entries, files))
    work = todo + [e for e in entries if e["id"] in calib]
    rng = random.Random(SEED)
    order = sorted(work, key=lambda e: e["id"])
    rng.shuffle(order)
    docs, missing = {}, []
    for k, e in enumerate(order, 1):
        f = files[e["id"]]
        if not f["exists"]:
            missing.append({"id": e["id"], "file": e["file"], "pc": f["pc"], "why": f["how"] if f["pc"] is None
                            else "file missing"})
            continue
        path = KIT / f["pc"]
        pages = read_pages(path)
        key = f"D{len(docs) + 1:04d}"
        docs[key] = {"id": e["id"], "sha256": e["sha256"], "file": e["file"], "pc": f["pc"], "how": f["how"],
                     "calibration": e["id"] in calib, "noText": not any(pages), "pagesRead": len(pages),
                     "text": packet(key, e, pages)}
        if len(docs) % 50 == 0:
            print(f"{len(docs)} packets", flush=True)
    keys = list(docs)
    batches = [keys[i:i + BATCH] for i in range(0, len(keys), BATCH)]
    OUT.mkdir(parents=True, exist_ok=True)
    data = {"seed": SEED, "batch": BATCH, "docs": docs, "batches": batches, "missing": missing,
            "calibration": sorted(calib)}
    (OUT / "packets.json").write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{len(todo)} entries without audience + {len(calib)} calibration: {len(docs)} packets in {len(batches)} "
          f"batches, {len(missing)} not readable ({Counter(m['why'] for m in missing)}), "
          f"{sum(d['noText'] for d in docs.values())} with no text layer")
    return 0


def load_packets() -> dict:
    return json.loads((OUT / "packets.json").read_text(encoding="utf-8"))


# --------------------------------------------------------------------------------------------------- coders

class QuotaExhausted(Exception):
    pass


def agy_arguments(agy: Path, model: str, timeout: int) -> list[str]:
    return [str(agy), "--print=", "--input-format", "stream-json", "--output-format", "stream-json", "--sandbox",
            "--model", model, "--disable-slash-commands", "--print-timeout", f"{timeout}s"]


def stdin_message(content: str) -> bytes:
    return (json.dumps({"event": "user", "message": {"role": "user", "content": content}}) + "\n").encode("utf-8")


def response_text(stdout: str) -> str:
    """The answer from agy's stream-json output (its final result event); QuotaExhausted or ValueError otherwise."""
    result = None
    for line in stdout.splitlines():
        line = line.strip()
        if line.startswith("{") and '"result"' in line:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get("event") == "result":
                result = event.get("result") or {}
    if result is None:
        raise ValueError("agy printed no result event")
    if result.get("status") == "SUCCESS":
        return result.get("response", "")
    error = str(result.get("error", "")) or "agy reported no error text"
    if any(word in error.upper() for word in QUOTA):
        raise QuotaExhausted(error[:300])
    raise ValueError(f"agy {result.get('status')}: {error[:300]}")


def parse_answers(response: str, keys: list[str]) -> tuple[dict[str, dict], list[str]]:
    """Fail closed: the reply must hold one JSON array of objects; each object must name a document of this batch
    once, with an allowed value, a quote of at most QUOTE_WORDS words and an integer page (null for unknown).
    Returns (valid answers by document, problems). An unparseable reply raises ValueError."""
    text = response.strip()
    fence = re.search(r"```(?:json)?\s*(\[.*\])\s*```", text, re.S)
    if fence:
        text = fence.group(1)
    start, end = text.find("["), text.rfind("]")
    if start < 0 or end < start:
        raise ValueError("no JSON array in the reply")
    items = json.loads(text[start:end + 1])
    if not isinstance(items, list):
        raise ValueError("the reply is not a JSON array")
    wanted, answers, problems = set(keys), {}, []
    for item in items:
        if not isinstance(item, dict):
            problems.append(f"not an object: {str(item)[:80]}")
            continue
        doc, value = str(item.get("doc", "")), item.get("audience")
        quote, page = item.get("quote") or "", item.get("page")
        if doc not in wanted:
            problems.append(f"{doc}: not in this batch")
        elif doc in answers:
            problems.append(f"{doc}: answered twice")
            answers[doc] = None
        elif value not in ANSWERS:
            problems.append(f"{doc}: value {value!r}")
        elif not isinstance(quote, str) or len(quote.split()) > QUOTE_WORDS:
            problems.append(f"{doc}: quote too long or not text")
        elif value != "unknown" and (not quote.strip() or isinstance(page, bool) or not isinstance(page, int)):
            problems.append(f"{doc}: {value} without a quote and an integer page")
        else:
            answers[doc] = {"audience": value, "quote": quote.strip(), "page": page if isinstance(page, int) else None,
                            "note": str(item.get("note") or "")[:300]}
    answers = {k: v for k, v in answers.items() if v is not None}
    problems += [f"{k}: no answer" for k in keys if k not in answers]
    return answers, problems


def claim(path: Path, stale_after: float) -> bool:
    """Several workers of one coder share its batches: a worker takes a batch by creating its claim file first.
    A claim older than stale_after seconds (a worker that died) may be taken over."""
    try:
        if path.exists() and time.time() - path.stat().st_mtime > stale_after:
            path.unlink(missing_ok=True)
        with open(path, "x", encoding="utf-8") as f:
            f.write(str(os.getpid()))
        return True
    except FileExistsError:
        return False


def code(args) -> int:
    data = load_packets()
    model = args.model or CODERS[args.coder]
    folder = OUT / args.coder
    folder.mkdir(parents=True, exist_ok=True)
    workdir = Path(args.workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    if any(workdir.iterdir()):
        raise SystemExit(f"the agy work folder must be empty: {workdir}")
    prompt = PROMPT.read_text(encoding="utf-8")
    version = subprocess.run([str(args.agy), "--version"], capture_output=True, text=True, check=False).stdout.strip()
    settings = {"coder": args.coder, "model": model, "client": f"agy {version}", "sandbox": True,
                "input": "stream-json", "prompt_sha256": text_sha(prompt),
                "packets_sha256": sha256(OUT / "packets.json")}
    lo, hi = (int(x) for x in args.batches.split("-")) if args.batches else (1, len(data["batches"]))
    done = failed = 0
    order = list(range(lo, min(hi, len(data["batches"])) + 1))
    for k in reversed(order) if args.reverse else order:
        keys = data["batches"][k - 1]
        path = folder / f"b{k:03d}.json"
        old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
        if old and old["settings"] != settings:
            raise SystemExit(f"{path.name} was coded with other settings; move it away to recode")
        if old and (old["error"] is None or old["attempts"] >= args.attempts):
            continue
        if not claim(folder / f"b{k:03d}.claim", args.timeout + 300):
            continue  # another worker of this coder has it
        content = prompt + "\n\n## Documents\n\n" + "\n\n".join(data["docs"][key]["text"] for key in keys) + "\n"
        start = time.monotonic()
        error, response, answers, problems = None, "", {}, []
        try:
            process = subprocess.run(agy_arguments(args.agy, model, args.timeout), input=stdin_message(content),
                                     cwd=workdir, capture_output=True, timeout=args.timeout + 120, check=False,
                                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            response = response_text(process.stdout.decode("utf-8", errors="replace"))
            answers, problems = parse_answers(response, keys)
        except QuotaExhausted as exc:
            print(f"b{k:03d}: stopped, quota exhausted ({str(exc)[:160]}); rerun later to resume", flush=True)
            return 3
        except (ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
            error = f"{type(exc).__name__}: {str(exc)[:300]}"
        stray = any(workdir.iterdir())
        if stray:
            error = (error + "; " if error else "") + "agy wrote into the work folder"
        record = {"settings": settings, "batch": k, "docs": keys, "attempts": (old or {}).get("attempts", 0) + 1,
                  "seconds": round(time.monotonic() - start, 1), "error": error, "problems": problems,
                  "answers": answers, "raw_response": response}
        tmp = path.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_text(json.dumps(record, indent=1, ensure_ascii=False), encoding="utf-8")
        tmp.replace(path)
        (folder / f"b{k:03d}.claim").unlink(missing_ok=True)
        print(f"b{k:03d}: {'ok' if error is None else 'FAILED ' + error[:120]} ({len(answers)}/{len(keys)} answers, "
              f"{len(problems)} problems) in {record['seconds']}s", flush=True)
        if stray:
            print("agy wrote into the work folder; stopping for a look", flush=True)
            return 1
        done += error is None
        failed += error is not None
        time.sleep(args.interval)
    print(f"{args.coder}: {done} batches coded, {failed} failed this run", flush=True)
    return 0 if failed == 0 else 1


def coder_final(coder: str, attempts: int = 2) -> set[str]:
    """Documents whose batch this coder has finished: answered, or failed on every allowed attempt."""
    keys = set()
    for f in (OUT / coder).glob("b*.json"):
        record = json.loads(f.read_text(encoding="utf-8"))
        if record.get("error") is None or record.get("attempts", 0) >= attempts:
            keys.update(record["docs"])
    return keys


def coder_answers(coder: str, data: dict) -> dict[str, dict]:
    out = {}
    for f in sorted((OUT / coder).glob("b*.json")):
        record = json.loads(f.read_text(encoding="utf-8"))
        if record.get("error") is None:
            out.update(record["answers"])
    return {k: v for k, v in out.items() if k in data["docs"]}


# --------------------------------------------------------------------------------------------------- checking

def verify(doc: dict, quote: str, page, path_override: str | None = None) -> str | None:
    """The document's own text for the quote, if it is on that page (whitespace, case, dashes and quotes folded)."""
    if not quote or not isinstance(page, int) or page < 1:
        return None
    path = KIT / (path_override or doc["pc"])
    if path.suffix.lower() != ".pdf" and page != 1:
        return None
    return locate(quote, page_text(str(path), page))


def kappa(pairs: list[tuple[str, str]]) -> float:
    """Cohen's kappa for two raters over the same items."""
    n = len(pairs)
    if not n:
        return float("nan")
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[c] * cb[c] for c in set(ca) | set(cb)) / (n * n)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def decide(a: dict | None, b: dict | None, verified_a: bool, verified_b: bool) -> str:
    """agreed: both coders gave the same audience (not unknown) and at least one quote is on its page."""
    if a and b and a["audience"] == b["audience"] and a["audience"] in VALUES and (verified_a or verified_b):
        return "agreed"
    return "adjudicate"


def compact(block: str, head: int = 300, passage: int = 450, most: int = 3, reading: int = 420) -> str:
    """A shorter adjudication view of one packet: the title page start, the passages with audience wording and the
    readings. The full packet stays in adjudicate.txt for documents this does not settle."""
    lines = block.split("\n")
    keep, shown = [lines[0]], 0
    for line in lines[1:]:
        if line.startswith("--- reading") or line.startswith("(no text") or " dropped] " in line[:16]:
            keep.append(line[:reading])
        elif line.startswith("[p1] "):
            keep.append(line[:head])
        elif line.startswith("[p") and shown < most and STRONG.search(line):
            keep.append(line[:passage])
            shown += 1
    return "\n".join(keep)


def dropped(doc: dict, pages_shown: int = 3) -> list[str]:
    """Adjudication aid. The run-2 packets dropped any passage that began inside the title-page text shown for pages
    1-3, so a statement just past it ("The Brief is intended to provide owners …") reached neither coder. The
    adjudicator is shown those statements; the coders' packets are left exactly as they were run."""
    pages = read_pages(KIT / doc["pc"], 1, pages_shown)
    heads = [1500] if len(pages) == 1 else [900, 500, 300]
    out = []
    for n, text in enumerate(pages, 1):
        for pattern in (TIGHT, STRONG):
            for m in pattern.finditer(text, max(0, heads[n - 1] - 5)):
                if NOISE.search(text[max(0, m.start() - 20):m.end() + 60]):
                    continue
                passage = text[max(0, m.start() - 150):m.end() + 300]
                if text[m.start():m.end() + 40] not in doc["text"] and not any(passage[150:190] in x for x in out):
                    out.append(f"[p{n} dropped] {passage}")
                break
    return out[:2]


def compare(_args) -> int:
    data = load_packets()
    reg = {e["id"]: e for e in register()}
    g, c = coder_answers("gemini", data), coder_answers("claude", data)
    final = coder_final("gemini") & coder_final("claude")
    done = set(adjudications(data))
    rows, todo, pending = {}, [], []
    for key, doc in data["docs"].items():
        if key not in final:
            pending.append(key)  # a coder has not finished its batch yet
            continue
        a, b = g.get(key), c.get(key)
        qa = verify(doc, a["quote"], a["page"]) if a and a["audience"] in VALUES else None
        qb = verify(doc, b["quote"], b["page"]) if b and b["audience"] in VALUES else None
        how = decide(a, b, qa is not None, qb is not None)
        rows[key] = {"gemini": a, "claude": b, "gemini_verified": qa is not None, "claude_verified": qb is not None,
                     "how": how}
        if how == "agreed":
            best = (a, qa) if qa is not None else (b, qb)
            rows[key].update(audience=best[0]["audience"], quote=best[1], page=best[0]["page"])
        elif not doc["calibration"]:
            todo.append(key)
    both = [k for k in rows if g.get(k) and c.get(k)]
    pairs = [(g[k]["audience"], c[k]["audience"]) for k in both]
    stats = {"documents": len(data["docs"]), "gemini answers": sum(k in g for k in rows),
             "claude answers": sum(k in c for k in rows),
             "both answered": len(both), "raw agreement": round(sum(x == y for x, y in pairs) / max(1, len(pairs)), 4),
             "kappa": round(kappa(pairs), 4),
             "gemini quotes verified": sum(r["gemini_verified"] for r in rows.values()),
             "claude quotes verified": sum(r["claude_verified"] for r in rows.values()),
             "gemini coded (not unknown)": sum(1 for k in rows if (g.get(k) or {}).get("audience") in VALUES),
             "claude coded (not unknown)": sum(1 for k in rows if (c.get(k) or {}).get("audience") in VALUES),
             "agreed": sum(r["how"] == "agreed" for r in rows.values()), "to adjudicate": len(todo),
             "pending (a coder not finished)": len(pending)}
    calib = {}
    for key, doc in data["docs"].items():
        if doc["calibration"] and key in rows:
            calib[key] = {"register": reg[doc["id"]]["audience"],
                          "gemini": (g.get(key) or {}).get("audience"), "claude": (c.get(key) or {}).get("audience"),
                          "agreed": rows[key].get("audience")}
    (OUT / "compare.json").write_text(json.dumps({"stats": stats, "rows": rows, "calibration": calib}, indent=1,
                                                 ensure_ascii=False), encoding="utf-8")
    # Blind adjudication packet: the two readings in a random order, labelled A and B.
    rng = random.Random(SEED + 1)
    blocks, index = [], {}
    for key in (k for k in todo if k not in done):  # adjudicated already: not shown again
        doc, r = data["docs"][key], rows[key]
        pair = [("gemini", r["gemini"], r["gemini_verified"]), ("claude", r["claude"], r["claude_verified"])]
        rng.shuffle(pair)
        index[key] = [p[0] for p in pair]
        reads = []
        for label, (_, ans, ok) in zip("AB", pair):
            if ans is None:
                reads.append(f"--- reading {label}: none (no valid answer)")
            else:
                reads.append(f"--- reading {label}: {ans['audience']} | page {ans['page']} | quote "
                             f"{'on page' if ok else 'NOT on page'}: {ans['quote']!r}"
                             + (f" | note: {ans['note']}" if ans.get("note") else ""))
        blocks.append(doc["text"] + "\n" + "\n".join(dropped(doc) + reads))
    (OUT / "adjudicate.txt").write_text("\n\n".join(blocks) + "\n", encoding="utf-8")
    (OUT / "adjudicate-compact.txt").write_text("\n\n".join(compact(b) for b in blocks) + "\n", encoding="utf-8")
    (OUT / "adjudicate-key.json").write_text(json.dumps(index), encoding="utf-8")
    print(json.dumps(stats, indent=1))
    print(f"adjudication packet: {len(blocks)} documents not yet adjudicated")
    print("calibration (register vs coders):", Counter((v["register"] == v["gemini"], v["register"] == v["claude"])
                                                       for v in calib.values()))
    return 0


# --------------------------------------------------------------------------------------------------- merge

def adjudications(data: dict) -> dict[str, dict]:
    out = {}
    path = OUT / "adjudicated.jsonl"
    if not path.exists():
        return out
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        r = json.loads(line)
        if r["doc"] not in data["docs"] or r.get("audience") not in ANSWERS:
            raise SystemExit(f"adjudicated.jsonl line {n}: bad doc or value")
        out[r["doc"]] = r
    return out


def sibling_path(data: dict, phone_file: str) -> str | None:
    """PC path of another register document by its phone name (evidence from a sibling file of the same
    publication): a packet document, else any register entry resolved through the phone plan."""
    for doc in data["docs"].values():
        if doc["file"] == phone_file:
            return doc["pc"]
    entries = [e for e in register() if e["file"] == phone_file]
    if len(entries) != 1:
        return None
    found = resolve(entries, json.loads(PLAN.read_text(encoding="utf-8")))[entries[0]["id"]]
    return found["pc"] if found["exists"] else None


def merge(_args) -> int:
    data = load_packets()
    cmp = json.loads((OUT / "compare.json").read_text(encoding="utf-8"))
    rows, stats = cmp["rows"], cmp["stats"]
    adj = adjudications(data)
    reg = {e["id"]: e for e in register()}
    out, problems, faults = [], [], []
    for key, doc in data["docs"].items():
        if doc["calibration"]:
            continue
        r = rows.get(key)
        if r is None:
            problems.append(f"{key}: a coder has not finished its batch")
            continue
        item = {"id": doc["id"], "file": doc["file"], "sha256": doc["sha256"]}
        coders = {name: (r[name] or {}).get("audience") for name in ("gemini", "claude")}
        # An agreement stands unless the coders never saw a stated reader (the run-2 packet fault) and the
        # adjudicator, shown that statement, decided otherwise ("override" in the adjudication record).
        if r["how"] == "agreed" and not adj.get(key, {}).get("override"):
            item.update(audience=r["audience"], quote=r["quote"], page=r["page"], how="agreed")
            missed = dropped(doc)
            if missed:
                faults.append((doc["file"], r["audience"], missed[0].split("] ", 1)[1][:260]))
        elif key in adj:
            a = adj[key]
            if a["audience"] in VALUES:
                src = sibling_path(data, a["file"]) if a.get("file") else None
                if a.get("file") and src is None:
                    problems.append(f"{key}: evidence file {a['file']!r} is not a packet document")
                    continue
                text = verify(doc, a.get("quote", ""), a.get("page"), src)
                if text is None:
                    problems.append(f"{key}: adjudicated quote not on page {a.get('page')}")
                    continue
                item.update(audience=a["audience"], quote=text, page=a["page"], how="adjudicated")
                if a.get("file"):
                    item["evidenceFile"] = a["file"]
            else:
                item.update(audience="unknown", quote=None, page=None, how="unknown")
            if a.get("note"):
                item["note"] = a["note"]
        else:
            problems.append(f"{key}: not agreed and not adjudicated")
            continue
        item["coders"] = coders
        out.append(item)
    for m in data["missing"]:
        out.append({"id": m["id"], "file": m["file"], "sha256": reg[m["id"]]["sha256"], "audience": None,
                    "quote": None, "page": None, "how": "file missing",
                    "note": "planned file not on disk" if m["why"] == "file missing" else m["why"]})
    if problems:
        print("\n".join(problems[:50]))
        print(f"{len(problems)} problems: nothing written")
        return 1
    out.sort(key=lambda x: x["id"])
    CODED.write_text(json.dumps({
        "note": "Intended audience for register entries that had none (tools/kit/sources.json, frozen). Each value is "
                "quoted from the document's own page and the quote was found on that page by code. how: agreed (two "
                "independent coders, Gemini and Claude, same value, at least one quote on its page), adjudicated "
                "(decided blind from the evidence by Claude Opus), unknown (the pages do not state or make plain the "
                "audience: never carded), file missing (planned file not on disk). Written by audience.py merge.",
        "models": CODERS, "prompt_sha256": text_sha(PROMPT.read_text(encoding="utf-8")),
        "entries": out}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    write_report(data, cmp, out, adj, faults)
    print(f"{len(out)} entries -> {CODED.name}; report -> {REPORT.name}")
    return 0


def audit_sample(out: list[dict]) -> list[dict]:
    pool = sorted((x for x in out if x["audience"] in VALUES), key=lambda x: x["id"])
    return random.Random(SEED).sample(pool, min(AUDIT_SAMPLE, len(pool)))


METHOD = """## Definitions

The canonical definitions are the register reader's (`docs/kb-research/library/register-audit/READER.md`, repeated
in `AUDIENCE.md`; the values are the `audience` enum of `tools/kit/sources.schema.json`): the audience is who the
document says it is for, or is plainly written for (title page, foreword, purpose, scope), shown by a quote.

- `lay`: the public, households, travellers, farmers, landowners, small businesses.
- `trained`: people with role training who are not clinicians: soldiers, first responders, CERT, volunteers,
  licensed radio operators, technicians, extension agents, teachers.
- `clinician`: medical, nursing, paramedic, pharmacy or veterinary professionals.
- `official`: government officials, emergency managers, planners, regulators, and those a regulation binds.

They say nothing about several common cases, so the coders' prompt (`tools/library/audience/CODER.md`) adds edge
rules. Each was read off how the 958 evidence-backed library codes already fall
(`docs/kb-research/library/register-evidence.json`), not invented:

| Case | Value | Register precedent |
|---|---|---|
| Several audiences named | the primary one; `lay` if the public, homeowners or farmers are among the primary readers | FEMA P-320 "homeowners, builders, and contractors" and P-804 "homeowners, contractors, evaluators … RDPs" are `lay`; "response planners, emergency managers, public health officials, and first responders" is `official` |
| Textbooks for students | medical or nursing students `clinician`; a vocational or professional course `trained`; a general book naming students among the public `lay` | "students and practitioners … national security law" `trained`; "farmers, farm advisors, students and gardeners" `lay`; Textbook of Military Medicine `clinician` |
| Extension bulletins | for farmers, ranchers, homeowners, gardeners `lay`; for extension agents and advisers `trained` | landowner and farmer bulletins `lay` (6 of 7); "a working and teaching tool for extension agents" `trained` |
| Volunteers, CERT | `trained` (in their role); a household preparedness guide `lay` | all 12 Peace Corps Volunteer manuals `trained`; CERT Basic Training `trained` |
| Emergency-manager guidance | `official` | "The intended audience is SLTT emergency management planners." `official` (4 of 6 emergency-manager quotes) |
| Worker safety | plain-language advice to workers `lay`; a trained occupation (operators, lab staff, divers) `trained`; employers' legal duties `official` | "Protecting you and your co-workers from heat exposure" `lay`; "Forklift operators …" and "Avian Flu Laboratory Workers" `trained`; "Employers must …" `official` (13 of 17) |
| Regulations and enforced specifications | `official` | 47 CFR Part 95 operator duties `official` |
| Military doctrine | `trained`; military medical publications for medical personnel `clinician` | all 12 "Soldiers" quotes `trained` |
| Historic yearbooks and bulletins | from their own foreword: for farmers or the public `lay`; nothing stated `unknown` | Yearbook "every American", "farmers and many other persons" `lay` |
| Subject is not audience | the reader, not the people described | "teachers and other school personnel … with students" `trained` |
| Technical and workmanship standards | `trained` (the practitioners who apply them); a specification that government inspectors enforce on businesses `official` | DOE Fundamentals Handbooks for operators `trained`; 47 CFR and FSIS rules `official` |
| Compliance guides for regulated businesses | `official` | OSHA small-entity compliance guide "help small businesses comply" `official` |
| Founding documents and other legal texts with no scope or applicability clause | `unknown` | (adjudication rule; no precedent) |
| Textbook for a general-education course (not vocational or professional), e.g. elementary algebra | `lay` | (adjudication rule; the definitions put role training, not schooling, in `trained`) |
| Forms and checklists | whoever the form says completes it: an inspector from an agency or organization `official` | (adjudication rule) |
| Development manuals "designed for use by Volunteers" that teach farmers or builders through the Volunteer | `trained`; a self-help manual written for the builders themselves `lay` | Peace Corps Volunteer manuals `trained` |
| Series statements that give only a purpose ("designed to provide practical information on …") | `unknown` | (adjudication rule: a purpose is not a reader) |
| Statutory boilerplate ("prepared pursuant to the … Act, which directs the Secretary to make available to government agencies and individuals information …") | not a reader statement: `unknown` unless the document names its readers elsewhere | (adjudication rule: the NPS Briefs and Tech Notes the register coded were coded from their own reader sentences, never from the mandate) |
| Nothing stated or plain | `unknown`: never carded | the register left 2 medical documents unregistered for the same reason |

## Evidence and runs

- Packets: for each document, the start of file pages 1-3, then passages that state a reader ("intended audience",
  "written for", "prepared primarily for", "this manual is for" …) with what follows them, then passages with
  audience or purpose words, from the first 30 file pages (pdftotext, whitespace squashed as `register_read.py`
  does); about 2,800 characters per document. Disclaimers ("not intended to imply endorsement") and contents lines
  are skipped. Files are resolved through `tools/kit/phone-plan.json` by SHA-256, as `tools/library/convert.py`
  does; six old-kit entries retired from the plan in favour of a library copy are read from their old kit file.
- Models: agy offers Claude Sonnet 5.5 only with an effort suffix; `claude-sonnet-5-5-high` was pinned to match
  Gemini's `gemini-4-neon-high`.
- Run 1 was stopped after 4 Gemini and 26 Claude batches because its packets spent their room on disclaimers and
  contents lines and cut off stated readers (an "Intended Audience" section on page 11, a preface on page 10). It
  is kept aside and not used; every result here is from run 2 on the improved packets.
- Known packet fault in run 2: a reader passage that began inside the title-page text already shown for pages 1-3
  was skipped as a duplicate, so a statement just past that text (for example a Preservation Brief's "intended to
  provide owners …") reached neither coder. The coders were not rerun. The adjudication view showed the
  adjudicator every such statement, and the agreed documents that had one are listed below for the audit.

Chapters of one publication whose own pages state no audience were decided at adjudication from the publication's
own front matter in a sibling file (the register merge's series rule); the evidence then names that file
(`evidenceFile`). Bundles of separate publications under one catalog entry never share an audience.
"""


def write_report(data: dict, cmp: dict, out: list[dict], adj: dict, faults: list[tuple] = ()) -> None:
    stats, calib = cmp["stats"], cmp["calibration"]
    how = Counter(x["how"] for x in out)
    dist = Counter(x["audience"] for x in out if x["audience"])
    by_how = defaultdict(Counter)
    for x in out:
        by_how[x["how"]][x["audience"] or "-"] += 1
    cal_g = sum(v["register"] == v["gemini"] for v in calib.values())
    cal_c = sum(v["register"] == v["claude"] for v in calib.values())
    cal_a = [v for v in calib.values() if v["agreed"]]
    lines = [
        "# Library register: audience of the 911 uncoded documents (Claude 12-07)", "",
        "Generated by `tools/library/audience/audience.py merge`; per-document results in "
        "`tools/library/audience/audience-coded.json`. `tools/kit/sources.json` is frozen and was not changed.", "",
        "## Result", "",
        f"- Entries with no audience: {len(out)}. Decided: agreed {how['agreed']}, adjudicated {how['adjudicated']}, "
        f"unknown {how['unknown']}, file missing {how['file missing']}.",
        "- Final audience: " + ", ".join(f"{v} {dist[v]}" for v in VALUES + ("unknown",)) + ".",
        "- By decision: " + "; ".join(f"{h}: " + ", ".join(f"{k} {n}" for k, n in sorted(c.items()))
                                      for h, c in sorted(by_how.items())) + ".", "",
        METHOD,
        "## Coders and agreement", "",
        f"- Coders: Gemini (`{CODERS['gemini']}`) and Claude (`{CODERS['claude']}`), both through the Antigravity CLI "
        "(`agy`, owner's subscription, sandboxed, fresh conversation per batch of 20, prompt on stdin). Same prompt "
        "(`tools/library/audience/CODER.md`) and the same evidence packet; neither saw the other's answers.",
        f"- Documents coded: {stats['documents']} ({len(calib)} of them calibration documents that already had an "
        f"audience, mixed in blind). Valid answers: Gemini {stats['gemini answers']}, Claude {stats['claude answers']}.",
        f"- Agreement on the {stats['both answered']} documents both answered (five categories, unknown included): "
        f"{stats['raw agreement']:.1%}, Cohen's kappa {stats['kappa']:.3f}.",
        f"- Quotes found on their page by code: Gemini {stats['gemini quotes verified']} of "
        f"{stats['gemini coded (not unknown)']} coded answers, Claude {stats['claude quotes verified']} of "
        f"{stats['claude coded (not unknown)']}.",
        f"- Accepted on agreement: {stats['agreed']} (calibration documents included); sent to adjudication: "
        f"{stats['to adjudicate']}.", "",
        "## Calibration: do the definitions reproduce the register's existing codes?", "",
        f"- {len(calib)} already-coded entries ({CALIBRATION_PER_VALUE} per value, seed {SEED}), coded blind under "
        f"the same prompt: Gemini matched the register on {cal_g}, Claude on {cal_c}; where the two agreed "
        f"({len(cal_a)}), the agreed value matched on {sum(v['agreed'] == v['register'] for v in cal_a)}.", "",
        "| Register | Gemini | Claude | Agreed |", "|---|---|---|---|"]
    lines += [f"| {v['register']} | {v['gemini']} | {v['claude']} | {v['agreed'] or '-'} |"
              for v in sorted(calib.values(), key=lambda v: v["register"])]
    series = [x for x in out if x.get("evidenceFile")]
    overrides = [k for k, a in adj.items() if a.get("override")]
    lines += ["", "## Adjudication", "",
              f"- Adjudicated by Claude Opus, blind to which coder gave which reading: {len(adj)} documents "
              f"({how['adjudicated']} given an audience with a quote found on its page by code, {how['unknown']} "
              "unknown).",
              f"- Decided from the publication's own front matter in a sibling file (series rule): {len(series)}.",
              f"- Agreements overruled because the coders never saw a stated reader (packet fault): {len(overrides)}.",
              "", "## Agreed documents whose packet dropped a stated reader (packet fault; for the audit)", "",
              f"{len(faults)} agreed documents had a reader statement on pages 1-3 that their packet left out. The "
              "agreement stands unless listed as overruled above; each is listed with the statement the coders did "
              "not see.", "", "| File | Agreed | Statement not shown to the coders |", "|---|---|---|"]
    lines += [f"| {f} | {v} | {s.replace('|', '/')} |" for f, v, s in faults]
    wrong = [x for x in out if "The file holds" in (x.get("note") or "")]
    lines += ["", "## Files that are not what the catalog says (for the library owner)", ""]
    lines += [f"- `{x['file']}`: {x['note']}" for x in wrong] or ["- None found."]
    lines += ["", "## Unknown", ""]
    lines += [f"- `{x['file']}`" + (f": {x['note']}" if x.get("note") else "") for x in out if x["how"] == "unknown"]
    lines += ["", "## File missing", ""]
    lines += [f"- `{x['file']}` ({x['note']})" for x in out if x["how"] == "file missing"]
    sample = audit_sample(out)
    lines += ["", f"## Blind audit sample ({len(sample)} documents with an audience, seed {SEED})", "",
              "Drawn by code from every entry given an audience (agreed or adjudicated); not audited by Claude.", "",
              "| # | Register id | File | Audience | How | Page |", "|---|---|---|---|---|---|"]
    lines += [f"| {n} | `{x['id']}` | {x['file']} | {x['audience']} | {x['how']} | {x['page']} |"
              for n, x in enumerate(sample, 1)]
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("packets")
    c = sub.add_parser("code")
    c.add_argument("--coder", choices=sorted(CODERS), required=True)
    c.add_argument("--model", help="override the pinned model (recorded in the settings)")
    c.add_argument("--agy", type=Path, default=AGY)
    c.add_argument("--workdir", default=str(WORKDIR))
    c.add_argument("--batches", help="a-b, 1-based, inclusive")
    c.add_argument("--reverse", action="store_true", help="last batch first (a second worker meets the first)")
    c.add_argument("--attempts", type=int, default=2, help="tries per batch before it is left for adjudication")
    c.add_argument("--timeout", type=int, default=1200)
    c.add_argument("--interval", type=float, default=3.0)
    sub.add_parser("compare")
    sub.add_parser("merge")
    a = ap.parse_args(argv)
    return {"packets": make_packets, "code": code, "compare": compare, "merge": merge}[a.cmd](a)


if __name__ == "__main__":
    raise SystemExit(main())
