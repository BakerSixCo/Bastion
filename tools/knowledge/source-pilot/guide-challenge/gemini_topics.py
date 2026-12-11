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

guide-challenge-5's calibration set (--set-name guide-door-calib --parts AB; unsealed): Gemini writes part A by kind of
topic (writer-brief.md: named and described per batch of domains, sibling per batch of pages) and part B (situations per
batch of pages) into tools/knowledge/guide-door/calib/raw/topics-gemini.json and lay-gemini.json (run_by_kind). Its
state and replies go to tools/gpu/out/guide-door-calib/gemini/ (out of git).

guide-challenge-5 (sealed; --parts ABC --rounds 2, i.e. one first pass and one top-up pass): the same by kind, plus part
C (details, DETAIL_ASK per page, 1 kept per page in a seeded page order until the family's 25) into
.sealed/raw-5/detail-gemini.json; state and replies under .sealed/raw-5/work/gemini/.
"""
import argparse
import collections
import hashlib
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
# Sets with one raw file per writer (guide-door-calib; guide-challenge-5): part A by kind of topic, part B too.
KIND_ASK = {"named": 6, "described": 6, "sibling": 4}     # asked per domain (named, described) or per page (sibling)
KIND_KEEP = {"named": 3, "described": 3, "sibling": 2}    # kept at most, per domain or page
LAY_ASK = 4                                               # situations asked per page; kept: the set's layPerPage
PAGES_PER_BATCH = 12
DETAIL_ASK = 2                   # guide-challenge-5: details asked per page; kept: detailPerPage, up to detailPerFamily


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


def kind_prompt(kind, groups, n):
    """Part A by kind: named and described for a batch of domains (domains.json), sibling for a batch of pages named by
    id (pages.json lists every page, so a sibling can be one no page covers)."""
    total = n * len(groups)
    head = ("Read the files brief.md, {files} and existing-topics.txt in the current folder. Do not read any other file "
            "and do not search the web. brief.md is your instructions (part A of a writer brief). ")
    tail = ("existing-topics.txt lists topics that already exist elsewhere, one per line: do not write those, or "
            "anything close to them.\n\nOutput JSON Lines only: one JSON object per line with exactly the fields "
            "{fields}, and nothing else in your reply: {total} lines in total.")
    if kind == "sibling":
        ids = ", ".join(p["id"] for p in groups)
        return (head.format(files="pages.json") +
                f"pages.json lists every guide page. For each of these {len(groups)} pages: {ids}, write {n} topics of "
                "kind sibling, as brief.md describes: each right next to that page's subject and covered by no page in "
                "pages.json, each about a different thing. " +
                tail.format(fields='kind ("sibling"), near (the page\'s id), domain (""), topic, terms, keyword, '
                                   'question, spoken', total=total))
    extra = " Tell each without its name: no wording may contain any of its terms." if kind == "described" else ""
    return (head.format(files="domains.json") +
            f"For each of the {len(groups)} domains in domains.json, write {n} topics of kind {kind}, as brief.md "
            f"describes, spread over the domain's subjects.{extra} " +
            tail.format(fields=f'kind ("{kind}"), domain, topic, terms, keyword, question, spoken', total=total))


def lay_prompt(pages, n):
    return ("Read the files brief.md and pages.json in the current folder. Do not read any other file and do not search "
            "the web. brief.md is your instructions (part B of a writer brief). For each of the "
            f"{len(pages)} pages in pages.json, write {n} situations, as brief.md describes.\n\n"
            "Output JSON Lines only: one JSON object per line with exactly the fields page, keyword, question, spoken, "
            f"and nothing else in your reply: {n * len(pages)} lines in total.")


def detail_prompt(pages, n):
    return ("Read the files brief.md and pages.json in the current folder. Do not read any other file and do not search "
            "the web. brief.md is your instructions (part C of a writer brief). For each of the "
            f"{len(pages)} pages in pages.json, write {n} questions, each with one added detail, of different kinds, as "
            "brief.md describes.\n\n"
            "Output JSON Lines only: one JSON object per line with exactly the fields page, kind, subjectTerms, "
            f"detailTerms, keyword, question, spoken, and nothing else in your reply: {n * len(pages)} lines in total.")


def detail_well_formed(row):
    return (isinstance(row.get("page"), str) and isinstance(row.get("kind"), str)
            and all(isinstance(row.get(k), list) and all(isinstance(t, str) for t in row[k])
                    for k in ("subjectTerms", "detailTerms"))
            and all(isinstance(row.get(k), str) for k in ("keyword", "question", "spoken")))


def run_by_kind(a, cfg):
    """A set with one raw file per writer (guide-door-calib, guide-challenge-5): Gemini writes part A by kind of topic
    (KIND_ASK asked and at most KIND_KEEP kept per domain or page) and part B (LAY_ASK asked and the set's layPerPage
    kept per page) into topics-gemini.json and lay-gemini.json, through the same qwen_writer.Checks. Up to --rounds
    passes, each over the domains and pages still short. The other writers' kept rows count as seen. State and replies
    go to the set's work folder (out of git); the log has counts only."""
    state_dir = qw.PILOT / cfg["work"] / "gemini"
    state_path = state_dir / "state.json"
    keep_lay = cfg.get("layPerPage", 2)
    kind_keep = dict(KIND_KEEP, **(cfg.get("kindKeep") or {}))
    lay_ask = max(LAY_ASK, keep_lay + 2)
    keep_detail, detail_cap = cfg.get("detailPerPage", 1), cfg.get("detailPerFamily")
    blank = {"requests": 0, "failedRequests": 0, "returned": 0, "unreadableLines": 0, "kept": 0, "rejected": {},
             "seconds": 0.0}
    state = (json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else
             {"done": [], "rows": {"A": [], "B": []}, "stats": {"A": dict(blank), "B": dict(blank)}})
    state["rows"].setdefault("C", [])
    state["stats"].setdefault("C", dict(blank))
    files = {"A": "topics-gemini.json", "B": "lay-gemini.json", "C": "detail-gemini.json"}
    others = {p: [row for f in sorted(OUT.glob(files[p].replace("-gemini.json", "-*.json"))) if f.name != files[p]
                  for row in json.loads(f.read_text(encoding="utf-8"))] for p in "ABC"}
    checks = qw.Checks()
    for row in others["A"] + state["rows"]["A"]:
        checks.keep(row, [questions.fold(x) for x in row.get("terms") or []])
    for row in others["B"] + state["rows"]["B"] + others["C"] + state["rows"]["C"]:
        checks.keep(row, [])
    count = collections.Counter([(r["kind"], r["near"] if r["kind"] == "sibling" else r["domain"])
                                 for r in state["rows"]["A"]] + [("lay", r["page"]) for r in state["rows"]["B"]]
                                + [("detail", r["page"]) for r in state["rows"]["C"]])
    static = qw.static_names()
    domains = gc.domains()
    pages = [{k: p[k] for k in ("id", "title", "topics")} for p in gc.guide_pages()]
    detail_pages = qw.detail_order(pages, "gemini") if detail_cap else pages
    log(f"start: parts {a.parts}, {len(domains)} domains, {len(pages)} pages, {len(static)} existing topic names, "
        f"other writers' rows {len(others['A'])} topics and {len(others['B'])} situations, resumed batches "
        f"{len(state['done'])}, kept {len(state['rows']['A'])} topics and {len(state['rows']['B'])} situations")
    for rnd in range(1, a.rounds + 1):
        jobs = []
        if "A" in a.parts:
            for kind in ("named", "described", "sibling"):
                groups, key, size = ((pages, "id", PAGES_PER_BATCH) if kind == "sibling" else
                                     (domains, "domain", DOMAINS_PER_BATCH))
                short = [g for g in groups if count[(kind, g[key])] < kind_keep[kind]]
                jobs += [("A", kind, short[i:i + size]) for i in range(0, len(short), size)]
        if "B" in a.parts:
            short = [p for p in pages if count[("lay", p["id"])] < keep_lay]
            jobs += [("B", "lay", short[i:i + PAGES_PER_BATCH]) for i in range(0, len(short), PAGES_PER_BATCH)]
        if "C" in a.parts:
            short = [p for p in detail_pages if count[("detail", p["id"])] < keep_detail]
            jobs += [("C", "detail", short[i:i + PAGES_PER_BATCH]) for i in range(0, len(short), PAGES_PER_BATCH)]
        if a.limit:
            jobs = jobs[:a.limit]
        for part, kind, groups in jobs:
            key = "id" if part in "BC" or kind == "sibling" else "domain"
            name = f"{part}|{kind}|{rnd}|" + hashlib.sha256("|".join(g[key] for g in groups).encode()).hexdigest()[:12]
            if name in state["done"]:
                continue
            if part == "C" and detail_cap and len(state["rows"]["C"]) >= detail_cap:
                continue
            st, rejected = state["stats"][part], collections.Counter(state["stats"][part]["rejected"])
            WORK.mkdir(parents=True, exist_ok=True)
            for f in WORK.iterdir():
                if f.is_file():
                    f.unlink()
            if part == "A":
                (WORK / "brief.md").write_text(brief(), encoding="utf-8")
                if kind == "sibling":
                    (WORK / "pages.json").write_text(json.dumps(pages, indent=1, ensure_ascii=False), encoding="utf-8")
                else:
                    (WORK / "domains.json").write_text(json.dumps(groups, indent=1, ensure_ascii=False),
                                                       encoding="utf-8")
                names = static + [r["topic"] for r in others["A"] + state["rows"]["A"] if r.get("topic")]
                (WORK / "existing-topics.txt").write_text("\n".join(dict.fromkeys(names)) + "\n", encoding="utf-8")
                text = kind_prompt(kind, groups, KIND_ASK[kind])
            else:
                (WORK / "brief.md").write_text(qw.brief_prompt(part).rsplit("\n\n", 1)[0] + "\n", encoding="utf-8")
                (WORK / "pages.json").write_text(json.dumps(groups, indent=1, ensure_ascii=False), encoding="utf-8")
                text = lay_prompt(groups, lay_ask) if part == "B" else detail_prompt(groups, DETAIL_ASK)
            rows = None
            for attempt in range(ATTEMPTS):
                t = time.time()
                status, response, raw = ask(text)
                st["requests"] += 1
                st["seconds"] = round(st["seconds"] + time.time() - t, 1)
                state_dir.mkdir(parents=True, exist_ok=True)
                (state_dir / f"{name.replace('|', '-')}-attempt-{attempt}.json").write_text(
                    json.dumps({"status": raw.get("status"), "response": raw.get("response")}, ensure_ascii=False),
                    encoding="utf-8")
                if status == "SUCCESS":
                    rows, bad = parse(response)
                    st["unreadableLines"] += bad
                    if rows:
                        break
                st["failedRequests"] += 1
                log(f"{part} {kind} round {rnd}: attempt {attempt + 1} failed (status {status[:40]})")
            for f in WORK.iterdir():
                if f.is_file():
                    f.unlink()
            if not rows:
                log(f"{part} {kind} round {rnd}: no usable reply after {ATTEMPTS} attempts")
                continue
            st["returned"] += len(rows)
            ids = {g[key] for g in groups}
            kept = 0
            for row in rows:
                row = dict(row)
                if part == "C":
                    if not detail_well_formed(row):
                        rejected["malformed object"] += 1
                        continue
                    if row["page"] not in ids:
                        rejected["not a page of the batch"] += 1
                        continue
                    reason, slot, terms = checks.detail(row)[0], ("detail", row["page"]), []
                    if not reason and count[slot] >= keep_detail:
                        reason = "more than the target"
                    if not reason and detail_cap and len(state["rows"]["C"]) >= detail_cap:
                        reason = "more than the family's cap"
                    extra = {}
                elif part == "B":
                    if not (isinstance(row.get("page"), str) and all(isinstance(row.get(k), str)
                                                                     for k in ("keyword", "question", "spoken"))):
                        rejected["malformed object"] += 1
                        continue
                    if row["page"] not in ids:
                        rejected["not a page of the batch"] += 1
                        continue
                    reason, slot, terms = checks.lay(row)[0], ("lay", row["page"]), []
                    if not reason and count[slot] >= keep_lay:
                        reason = "more than the target"
                    extra = {}
                else:
                    if not well_formed(row):
                        rejected["malformed object"] += 1
                        continue
                    if str(row.get("kind")) != kind:
                        rejected["not the batch's kind"] += 1
                        continue
                    if kind == "sibling":
                        if row.get("near") not in ids:
                            rejected["not a page of the batch"] += 1
                            continue
                        row["domain"] = ""
                        slot = (kind, row["near"])
                    else:
                        domain = domain_of(row.get("domain"), [g["domain"] for g in groups])
                        if domain is None:
                            rejected["not a domain of the batch"] += 1
                            continue
                        row["domain"] = domain
                        row.pop("near", None)
                        slot = (kind, domain)
                    reason, extra, terms = checks.topic(row)
                    if not reason and count[slot] >= kind_keep[kind]:
                        reason = "more than the target"
                if reason:
                    rejected[reason] += 1
                    continue
                row.update(extra, writer="gemini")
                state["rows"][part].append(row)
                checks.keep(row, terms)
                count[slot] += 1
                kept += 1
            st["kept"] += kept
            st["rejected"] = dict(sorted(rejected.items()))
            state["done"].append(name)
            state_path.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
            OUT.mkdir(parents=True, exist_ok=True)
            for p in "ABC":
                if state["rows"][p]:
                    (OUT / files[p]).write_text(json.dumps(state["rows"][p], indent=1, ensure_ascii=False) + "\n",
                                                encoding="utf-8")
            log(f"{part} {kind} round {rnd}: {len(groups)} groups, returned {len(rows)}, kept {kept}; part {part} kept "
                f"{st['kept']}, requests {st['requests']}, failed {st['failedRequests']}")
    summary = {"model": MODEL, "set": a.set_name, "stats": state["stats"], "batches": len(state["done"]),
               "kept": {p: len(state["rows"][p]) for p in "ABC"},
               "topicKinds": dict(collections.Counter(r["kind"] for r in state["rows"]["A"])),
               "detailKinds": dict(collections.Counter(r["kind"] for r in state["rows"]["C"])),
               "decoyTopic": sum(bool(r.get("decoyTopic")) for r in state["rows"]["A"]),
               "pagesShortOfLay": sum(count[("lay", p["id"])] < keep_lay for p in pages)}
    LOG.with_name(LOG.stem + "-summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    log("done: " + json.dumps({k: summary[k] for k in ("kept", "topicKinds", "detailKinds", "decoyTopic",
                                                         "pagesShortOfLay")}))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--limit", type=int, default=0, help="batches (a smoke run); 0 = all")
    ap.add_argument("--set-name", default="guide-challenge-2", choices=[s for s in gc.SETS if s != "guide-challenge-1"])
    ap.add_argument("--parts", default="A", help="A, B, C or a mix (C: guide-challenge-5; a set with one raw file per writer)")
    ap.add_argument("--rounds", type=int, default=2, help="passes over the short groups (a set with one file per writer)")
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
    if cfg.get("perWriterFiles"):
        return run_by_kind(a, cfg)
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
