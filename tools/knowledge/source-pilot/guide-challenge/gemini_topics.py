"""guide-challenge-2 part A (uncovered topics): Gemini writes them through agy (owner 12-09: "Use yourself and Gemini if
needed"; Qwen2.5-14B kept about 1 topic in 13 requests, so it writes parts B and C only).

agy is invoked as tools/knowledge/guide-tags/gemini_dev.py does: the AI Ultra subscription only (agy's own sign-in; API
key variables are removed from its environment), --print, --sandbox, --model gemini-4-carbon-high, --output-format json,
in a work folder under ~/.bastion-gemini/agy-work/ that holds only its inputs: the part A brief (qwen_writer's, the same
text Qwen got), the batch's domains, and the topic names that already exist (topic names only: the existing question
sets', the pilot's and guide-challenge-1's raw topics, the hidden "not covered" entries' names, never their examples,
and the topics kept so far). Several domains per request, about twice the target per domain.

Every object goes through qwen_writer.Checks.topic, the same code checks, exclusions and decoyTopic marking as Qwen's
part A; failures are dropped and counted, never edited. Kept topics go to .sealed/raw-2/topics-gemini.json with
writer "gemini". The script prints and logs counts only, never Gemini's reply; replies are kept under .sealed/raw-2/gemini/,
and the work folder's inputs are deleted after each batch. It resumes from its state file.

    tools/.venv-docling/Scripts/python.exe -I tools/knowledge/source-pilot/guide-challenge/gemini_topics.py
"""
import argparse
import collections
import json
import os
import re
import subprocess
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import qwen_writer as qw  # noqa: E402
gc, questions = qw.gc, qw.questions

AGY = Path.home() / ("AppData/Local/Microsoft/WinGet/Packages/"
                     "Google.AntigravityCLI_Microsoft.Winget.Source_8wekyb3d8bbwe/agy.exe")
WORK = Path.home() / ".bastion-gemini" / "agy-work" / "guide-challenge-2"
MODEL = "gemini-4-carbon-high"
OUT = qw.PILOT / ".sealed" / "raw-2"
LOG = qw.ROOT / "tools" / "gpu" / "out" / "guide-challenge-2-gemini.log"
PER_DOMAIN_ASK = 10              # about twice the target (about 188 topics over 40 domains)
PER_DOMAIN_KEEP = 6
DOMAINS_PER_BATCH = 8
ATTEMPTS = 3


def log(line):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + line + "\n")
    print(line, flush=True)


def brief():
    """qwen_writer's part A system prompt (writer-brief.md's opening, three wordings, part A), its reply line replaced."""
    return qw.brief_prompt("A").rsplit("\n\n", 1)[0] + "\n"


def prompt(domains, n):
    total = n * len(domains)
    return (f"Read the files brief.md, domains.json and existing-topics.txt in the current folder. Do not read any other "
            f"file and do not search the web. brief.md is your instructions (part A of a writer brief). For each of the "
            f"{len(domains)} domains in domains.json, write {n} topics. existing-topics.txt lists topics that already "
            f"exist elsewhere, one per line: do not write those, or anything close to them.\n\n"
            f"Output JSON Lines only: one JSON object per line with exactly the fields domain, topic, terms, keyword, "
            f"question, spoken, as brief.md describes, and nothing else in your reply: {total} lines in total.")


def agy_env():
    """The subscription only: no API key or cloud credential reaches agy."""
    return {k: v for k, v in os.environ.items()
            if "API_KEY" not in k.upper() and k.upper() not in ("GOOGLE_APPLICATION_CREDENTIALS", "GOOGLE_CLOUD_PROJECT")}


def ask(text):
    """(status, response text). Never printed."""
    p = subprocess.run([str(AGY), "--print", text, "--output-format", "json", "--sandbox", "--model", MODEL,
                        "--disable-slash-commands", "--print-timeout", "2400s"], cwd=WORK, capture_output=True,
                       text=True, encoding="utf-8", timeout=2600, env=agy_env())
    s = p.stdout.find("{")
    try:
        r, _ = json.JSONDecoder().raw_decode(p.stdout[s:]) if s >= 0 else ({"status": "NO JSON"}, 0)
    except json.JSONDecodeError:
        r = {"status": "UNREADABLE"}
    return str(r.get("status")), r.get("response") or "", r


def parse(response):
    rows, bad = [], 0
    for line in response.splitlines():
        line = line.strip().strip(",")
        if not line.startswith("{"):
            continue
        try:
            o = json.loads(line)
        except json.JSONDecodeError:
            bad += 1
            continue
        if isinstance(o, dict):
            rows.append(o)
        else:
            bad += 1
    return rows, bad


def domain_of(value, batch):
    """The batch domain an object names: its exact string, or the one with the same leading number."""
    value = str(value or "").strip()
    if value in batch:
        return value
    m = re.match(r"^(\d+)\.", value)
    hits = [d for d in batch if m and d.startswith(m.group(1) + ".")]
    return hits[0] if len(hits) == 1 else None


def well_formed(row):
    return (isinstance(row.get("terms"), list) and all(isinstance(t, str) for t in row["terms"])
            and all(isinstance(row.get(k), str) for k in ("topic", "keyword", "question", "spoken")))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--limit", type=int, default=0, help="batches (a smoke run); 0 = all")
    ap.add_argument("--set-name", default="guide-challenge-2", choices=[s for s in gc.SETS if s != "guide-challenge-1"])
    a = ap.parse_args()
    global WORK, OUT, LOG                    # the set's work folder, raw folder and counts-only log
    qw.SET_NAME = a.set_name
    cfg = gc.use_set(a.set_name)
    WORK = WORK.parent / a.set_name
    OUT = qw.PILOT / cfg["raw"]
    LOG = LOG.with_name(f"{a.set_name}-gemini.log")
    if not AGY.exists():
        log("stopped: agy not found")
        return 1
    state_path = OUT / "gemini" / "state.json"
    state = (json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else
             {"done": [], "rows": [], "stats": {"requests": 0, "failedRequests": 0, "returned": 0, "unreadableLines": 0,
                                                "kept": 0, "rejected": {}, "seconds": 0.0}})
    st = state["stats"]
    checks = qw.Checks()
    earlier = json.loads((OUT / "topics.json").read_text(encoding="utf-8")) if (OUT / "topics.json").exists() else []
    for row in earlier + state["rows"]:          # Qwen's part A topics first, as the build reads them
        checks.keep(row, [questions.fold(x) for x in row.get("terms") or []])
    per_domain = collections.Counter(r["domain"] for r in earlier + state["rows"])
    static = qw.static_names()
    domains = gc.domains()
    batches = [domains[i:i + DOMAINS_PER_BATCH] for i in range(0, len(domains), DOMAINS_PER_BATCH)]
    log(f"start: {len(domains)} domains in {len(batches)} batches, {PER_DOMAIN_ASK} asked and at most "
        f"{PER_DOMAIN_KEEP} kept per domain, {len(static)} existing topic names, {len(earlier)} Qwen topics kept, "
        f"resumed batches {len(state['done'])}")
    rejected = collections.Counter(st["rejected"])
    todo = [(k, b) for k, b in enumerate(batches, 1) if k not in state["done"]][:a.limit or None]
    for k, batch in todo:
        names = [d["domain"] for d in batch]
        WORK.mkdir(parents=True, exist_ok=True)
        for f in WORK.iterdir():
            if f.is_file():
                f.unlink()
        (WORK / "brief.md").write_text(brief(), encoding="utf-8")
        (WORK / "domains.json").write_text(json.dumps(batch, indent=1, ensure_ascii=False), encoding="utf-8")
        kept_names = [r["topic"] for r in earlier + state["rows"]]
        (WORK / "existing-topics.txt").write_text("\n".join(list(dict.fromkeys(static + kept_names))) + "\n",
                                                  encoding="utf-8")
        rows = None
        for attempt in range(ATTEMPTS):
            t = time.time()
            status, response, raw = ask(prompt(batch, PER_DOMAIN_ASK))
            st["requests"] += 1
            st["seconds"] = round(st["seconds"] + time.time() - t, 1)
            (OUT / "gemini").mkdir(parents=True, exist_ok=True)
            (OUT / "gemini" / f"batch-{k}-attempt-{attempt}.json").write_text(json.dumps(raw, ensure_ascii=False),
                                                                             encoding="utf-8")
            if status == "SUCCESS":
                rows, bad = parse(response)
                st["unreadableLines"] += bad
                if rows:
                    break
            st["failedRequests"] += 1
            log(f"batch {k}: attempt {attempt + 1} failed (status {status[:40]})")
        for f in WORK.iterdir():                 # the inputs hold sealed topic names: keep them under .sealed only
            if f.is_file():
                f.unlink()
        if not rows:
            log(f"batch {k}: no usable reply after {ATTEMPTS} attempts")
            continue
        st["returned"] += len(rows)
        kept = 0
        for row in rows:
            row = dict(row)
            domain = domain_of(row.get("domain"), names)
            if not well_formed(row):
                rejected["malformed object"] += 1
                continue
            if domain is None:
                rejected["not a domain of the batch"] += 1
                continue
            row["domain"] = domain
            reason, extra, terms = checks.topic(row)
            if not reason and per_domain[domain] >= PER_DOMAIN_KEEP:
                reason = "more than the target"
            if reason:
                rejected[reason] += 1
                continue
            row.update(extra, writer="gemini")
            state["rows"].append(row)
            checks.keep(row, terms)
            per_domain[domain] += 1
            kept += 1
        st["kept"] += kept
        st["rejected"] = dict(sorted(rejected.items()))
        state["done"].append(k)
        state_path.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
        (OUT / "topics-gemini.json").write_text(json.dumps(state["rows"], indent=1, ensure_ascii=False) + "\n",
                                                encoding="utf-8")
        log(f"batch {k}/{len(batches)}: returned {len(rows)}, kept {kept}; total kept {st['kept']}, requests "
            f"{st['requests']}, failed {st['failedRequests']}")
    allrows = earlier + state["rows"]
    summary = {"model": MODEL, "batches": len(batches), "done": len(state["done"]), "stats": st,
               "keptTotalPartA": len(allrows), "byWriter": dict(collections.Counter(r.get("writer", "") for r in allrows)),
               "decoyTopic": sum(bool(r.get("decoyTopic")) for r in allrows),
               "domainsWithNone": [d["domain"].split(".")[0] for d in domains if not per_domain[d["domain"]]],
               "byDomain": {d["domain"].split(".")[0]: per_domain[d["domain"]] for d in domains}}
    LOG.with_name(LOG.stem + "-summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    log("done: " + json.dumps({k: summary[k] for k in ("keptTotalPartA", "byWriter", "decoyTopic", "domainsWithNone")}))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BaseException as e:  # noqa: BLE001  counts only: the exception's type and where, never its message
        if isinstance(e, SystemExit):
            raise
        where = ", ".join(f"{Path(f.filename).name}:{f.lineno}" for f in traceback.extract_tb(e.__traceback__)[-3:])
        log(f"stopped: {type(e).__name__} at {where}")
        sys.exit(1)
