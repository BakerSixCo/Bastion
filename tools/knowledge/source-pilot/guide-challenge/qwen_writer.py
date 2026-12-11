"""guide-challenge-2 writer: local Qwen2.5-14B-Instruct writes the raw set from writer-brief.md (parts A, B, C).

Decision 22 (no people; another family means a local model): the writer is a family that wrote no tags (Claude), no
dev set (Gemini) and is not the ranker (EmbeddingGemma). It runs behind tools/gpu/with_llama_server.py (llama.cpp
Vulkan on the PC's GPU, 127.0.0.1 only; this script makes no other network use):

    python -I tools/gpu/with_llama_server.py --model tools/kit/pc-eval/models/Qwen2.5-14B-Instruct-Q4_K_M.gguf \
        --alias qwen2.5-14b --ctx 12288 -- tools/.venv-docling/Scripts/python.exe -I \
        tools/knowledge/source-pilot/guide-challenge/qwen_writer.py

One request per domain (part A) or per page (parts B, C), with a JSON schema, a fixed seed per request and
temperature 0.8. Each returned object is checked by code the way guide_challenge.py build checks it (wordings present
and holding their terms, keyword length, spoken numbers as words, no repeated wording, a topic no register page holds
and no earlier set, question set or hidden "not covered" entry names, a detail no page beside the subject mentions);
objects that fail are dropped and counted, never edited, and the request is repeated with the used topics or questions
listed until the target is met or the rounds run out. Each kept topic is marked decoyTopic by code
(guide_challenge.near_decoy). The build re-checks everything, and the blind auditor runs after this.

The seal: this script prints and logs counts only. Questions, prompts and responses are written only under .sealed/
(raw-2/: topics.json, lay.json, detail.json; raw-2/writer/: state, requests). It resumes from its state file.

guide-challenge-5's calibration set (--set-name guide-door-calib; unsealed, tools/knowledge/guide-door/calib/raw/): two
local families write in turn (Qwen2.5-14B, then Phi-4 with --model phi-4), each into its own files
(topics-<model>.json, lay-<model>.json; state and requests under tools/gpu/out/guide-door-calib/writer-<model>/, out of
git). Part A asks by kind of topic (writer-brief.md): named and described per domain, sibling per page (with every page
title, so it can pick one no page covers). The other writers' kept rows count as seen.

    python -I tools/gpu/with_llama_server.py --model tools/kit/pc-eval/models/phi-4-Q4_K.gguf --alias phi-4 \
        --ctx 16384 -- tools/.venv-docling/Scripts/python.exe -I \
        tools/knowledge/source-pilot/guide-challenge/qwen_writer.py --set-name guide-door-calib --model phi-4 --parts AB

guide-challenge-5 (sealed; .sealed/raw-5/, state and requests under .sealed/raw-5/work/): the same per-writer files and
kinds, parts A, B and C, with the set's own targets (kindKeep per domain or page, 3 situations per page, details 1 per
page in a seeded page order until 25 a family). One first pass and one --topup pass per part, as fixed in the set's
entry.
"""
import argparse
import collections
import hashlib
import json
import re
import sys
import time
import traceback
from pathlib import Path
from urllib.request import ProxyHandler, Request, build_opener

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
ROOT = PILOT.parents[2]
sys.path.insert(0, str(PILOT))
import guide_challenge as gc  # noqa: E402
import matcher  # noqa: E402
import questions  # noqa: E402

SET_NAME = "guide-challenge-2"   # --set-name (guide-challenge-3 since 12-09)
BRIEF = HERE / "writer-brief.md"
DEV = ROOT / "tools" / "knowledge" / "guide-tags" / "dev-gemini.jsonl"
OUT_DIR = ROOT / "tools" / "gpu" / "out"            # counts-only logs: <set>-writer.log
TEMPERATURE, TOP_P = 0.8, 0.95
# target kept per group, objects asked per request, rounds per group, response token cap
PLAN = {"A": {"target": 6, "ask": 8, "rounds": 5, "max_tokens": 3000},
        "B": {"target": 3, "ask": 3, "rounds": 4, "max_tokens": 1200},
        "C": {"target": 2, "ask": 4, "rounds": 5, "max_tokens": 2000}}
KEYWORD_WORDS = {"A": 3, "B": 3, "C": 5}
FILES = {"A": "topics.json", "B": "lay.json", "C": "detail.json"}
# part A by kind of topic (a set with topicKinds): kept per domain (named, described) or per page (sibling)
KIND_PLAN = {"named": {"target": 3, "ask": 6, "rounds": 5, "max_tokens": 2600},
             "described": {"target": 3, "ask": 6, "rounds": 5, "max_tokens": 2600},
             "sibling": {"target": 2, "ask": 4, "rounds": 5, "max_tokens": 1800}}
ATTEMPTS = 3                       # per round, for a failed request or unparseable reply
DRY_ROUNDS = 2                     # stop a group after this many rounds in a row keep nothing (about 2 min a round)


# ---------------------------------------------------------------------------------------------------------------
# Brief and prompts

def brief_prompt(part):
    """The system prompt: writer-brief.md's opening (without the file-handling sentences, which are for agents), its
    three-wordings paragraph and the part's section, then how to reply."""
    text = BRIEF.read_text(encoding="utf-8")
    head, *sections = re.split(r"\n(?=## )", text)
    paras = [p.strip() for p in head.split("\n\n") if p.strip() and not p.startswith("# ")]
    opening = " ".join(paras[0].split())
    opening = " ".join(s for s in re.split(r"(?<=\.)\s+", opening) if "file" not in s.lower())
    wordings = next(p for p in paras if p.startswith("Every object"))
    section = next(s for s in sections if s.startswith(f"## Part {part}")).strip()
    return (f"{opening}\n\n{wordings}\n\n{section}\n\nThe user message is your task. Reply with one JSON object "
            "only, in the form it asks for.")


def schema(part, key, n, kind=None):
    string = {"type": "string", "minLength": 1}
    terms = {"type": "array", "items": string, "minItems": 1, "maxItems": 12}
    if part == "A" and kind == "sibling":
        fields = {"kind": {"type": "string", "enum": [kind]}, "near": {"type": "string", "enum": [key]},
                  "topic": string, "terms": terms}
    elif part == "A" and kind:
        fields = {"kind": {"type": "string", "enum": [kind]}, "domain": {"type": "string", "enum": [key]},
                  "topic": string, "terms": terms}
    elif part == "A":
        fields = {"domain": {"type": "string", "enum": [key]}, "topic": string, "terms": terms}
    elif part == "B":
        fields = {"page": {"type": "string", "enum": [key]}}
    else:
        fields = {"page": {"type": "string", "enum": [key]}, "kind": {"type": "string", "enum": list(gc.DETAIL_KINDS)},
                  "subjectTerms": terms, "detailTerms": terms}
    fields.update({"keyword": string, "question": string, "spoken": string})
    item = {"type": "object", "properties": fields, "required": list(fields), "additionalProperties": False}
    name = {"A": "topics", "B": "situations", "C": "details"}[part]
    return name, {"type": "object", "properties": {name: {"type": "array", "items": item, "minItems": n, "maxItems": n}},
                  "required": [name], "additionalProperties": False}


def user_prompt(part, group, n, static_names, used, kind=None):
    name, _ = schema(part, "", n, kind)
    fields = ", ".join(schema(part, "", n, kind)[1]["properties"][name]["items"]["properties"])
    if part == "A" and kind:
        out = ("Topics that already exist elsewhere. Do not write these, or anything close to them:\n"
               + "; ".join(static_names) + "\n\n")
        if used:
            out += "Topics already written for this test. Do not repeat them, or anything close to them:\n" + \
                   "; ".join(used) + "\n\n"
        if kind == "sibling":
            page = {k: group[k] for k in ("id", "title", "topics")}
            out += ("Every page in pages.json (titles): " + "; ".join(page_titles()) + "\n\n"
                    f"Page from pages.json: {json.dumps(page, ensure_ascii=False)}\n"
                    f"Write {n} topics of kind sibling for this page: each right next to its subject and covered by no "
                    "page in pages.json, each about a different thing.")
        else:
            out += (f"Domain from domains.json: {json.dumps(group, ensure_ascii=False)}\n"
                    f"Write {n} topics of kind {kind} for this domain, spread over its subjects.")
            if kind == "described":
                out += " Tell each without its name: no wording may contain any of its terms."
    elif part == "A":
        out = ("Topics that already exist elsewhere. Do not write these, or anything close to them:\n"
               + "; ".join(static_names) + "\n\n")
        if used:
            out += "Topics already written for this test. Do not repeat them, or anything close to them:\n" + \
                   "; ".join(used) + "\n\n"
        out += (f"Domain from domains.json: {json.dumps(group, ensure_ascii=False)}\n"
                f"Write {n} topics for this domain, spread over its subjects.")
    else:
        page = {k: group[k] for k in ("id", "title", "topics")}
        out = f"Page from pages.json: {json.dumps(page, ensure_ascii=False)}\n"
        if part == "B":
            out += f"Write {n} situations for this page."
            if used:
                out += ("\nSituations already written for this page (write different ones: a different person, "
                        "symptom or moment):\n" + "\n".join(f"- {u}" for u in used))
        else:
            out += f"Write {n} questions for this page, each with one added detail."
            if used:
                out += ("\nQuestions already written or tried for this page (write different ones, with other "
                        "details, of other kinds where possible):\n" + "\n".join(f"- {u}" for u in used))
    return out + f'\n\nReply as {{"{name}": [...]}} with exactly {n} objects, each with the fields {fields}.'


_TITLES = []


def page_titles():
    if not _TITLES:
        _TITLES.extend(p["title"] for p in gc.guide_pages())
    return _TITLES


def writer_file(part, model):
    """The raw file a writer's part goes to: one per writer in a set with perWriterFiles (topics-<model>.json)."""
    if gc.SETS[SET_NAME].get("perWriterFiles"):
        return FILES[part].replace(".json", f"-{model}.json")
    return FILES[part]


# ---------------------------------------------------------------------------------------------------------------
# The endpoint

def seed_of(*parts):
    return int.from_bytes(hashlib.sha256("|".join(map(str, (gc.SEED, "writer") + parts)).encode()).digest()[:4],
                          "big") % 2 ** 31


def ask(endpoint, model, system, user, part, key, n, seed, max_tokens, kind=None):
    """(rows, record): the parsed objects (or None on failure) and what to keep in the sealed request log."""
    name, sch = schema(part, key, n, kind)
    body = {"model": model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": TEMPERATURE, "top_p": TOP_P, "seed": seed, "max_tokens": max_tokens,
            "response_format": {"type": "json_schema", "json_schema": {"name": name, "schema": sch, "strict": True}}}
    record = {"part": part, "key": key, "n": n, "seed": seed, "user": user, **({"kind": kind} if kind else {})}
    t = time.time()
    try:
        req = Request(endpoint, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
        with build_opener(ProxyHandler({})).open(req, timeout=1800) as r:
            reply = json.loads(r.read().decode("utf-8"))
    except Exception as e:  # noqa: BLE001  counted, the round retries
        record.update(error=type(e).__name__, seconds=round(time.time() - t, 1))
        return None, record
    choice = reply.get("choices", [{}])[0]
    content = (choice.get("message") or {}).get("content") or ""
    record.update(content=content, finish=choice.get("finish_reason"), usage=reply.get("usage"),
                  seconds=round(time.time() - t, 1))
    try:
        rows = json.loads(content)[name]
        if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
            raise ValueError
    except (ValueError, KeyError, TypeError):
        record["error"] = "unparseable"
        return None, record
    return rows, record


# ---------------------------------------------------------------------------------------------------------------
# Checks (guide_challenge.build's, run here so the auditor gets usable questions; build runs them again)

class Checks:
    def __init__(self):
        cfg = gc.SETS[SET_NAME]
        self.excluded_terms, self.excluded_text = gc.exclusions([PILOT / x for x in cfg["excludeRaw"]], True)
        # Also never repeat a tuning wording word for word: the dev set's and the hidden entries' examples.
        self.hidden = gc.decoys()
        self.excluded_text |= {questions.fold(x) for _, examples in self.hidden for x in examples}
        if DEV.exists():
            self.excluded_text |= {questions.fold(json.loads(line).get("q", ""))
                                   for line in DEV.read_text(encoding="utf-8").splitlines() if line.strip()}
        self.kinds = bool(cfg.get("topicKinds"))
        self.dev_uncovered = gc.dev_exclusions()[1] if cfg.get("excludeDev") else []
        entries = json.loads(questions.REGISTER.read_text(encoding="utf-8"))["entries"]
        self.all_pages = questions.pilot_pages(entries, questions.FILES)
        self.gids = {p["id"] for p in gc.guide_pages()}
        self.seen_text, self.seen_terms = set(), set()

    def common(self, part, row):
        w = gc.wordings(row)
        if any(not v for v in w.values()):
            return "a wording is empty"
        if not 1 <= len(w["keyword"].split()) <= KEYWORD_WORDS[part]:
            return "keyword too long"
        if re.search(r"\d", w["spoken"]):
            return "spoken has digits"
        if {questions.fold(v) for v in w.values()} & (self.seen_text | self.excluded_text):
            return "same wording as another unit or an earlier set"
        return None

    def topic(self, row):
        terms = [questions.fold(x) for x in row.get("terms") or [] if str(x).strip()]
        reason = self.common("A", row)
        if not reason and not str(row.get("topic") or "").strip():
            reason = "no topic name"
        if not reason and not terms:
            reason = "no key terms"
        if not reason and gc.overlaps(terms, self.excluded_terms):
            reason = "overlaps a topic of the existing question sets, the pilot or guide-challenge-1"
        named, near = gc.near_decoy(terms, self.hidden)
        if not reason and named:
            reason = "overlaps a hidden not-covered entry's name"
        if not reason and gc.overlaps(terms, self.seen_terms):
            reason = "overlaps an earlier topic"
        if not reason and any(gc.contains_any(terms, x) for x in self.dev_uncovered):
            reason = "a key term is in an uncovered line of the dev set"
        kind = row.get("kind", "named") if self.kinds else None
        if not reason and self.kinds and kind not in gc.TOPIC_KINDS:
            reason = "unknown topic kind"
        if not reason and kind == "described":
            if any(gc.contains_any(terms, v) for v in gc.wordings(row).values()):
                reason = "a described wording names its topic"
        elif not reason and not all(gc.contains_any(terms, v) for v in gc.wordings(row).values()):
            reason = "a wording has none of its key terms"
        if not reason and not questions.check_topic(self.all_pages, {"terms": terms})["passed"]:
            reason = "a register page holds a key term"
        return reason, {"decoyTopic": bool(near)}, terms

    def lay(self, row):
        return self.common("B", row), {}, []

    def detail(self, row):
        subject = [questions.fold(x) for x in row.get("subjectTerms") or [] if str(x).strip()]
        other = [questions.fold(x) for x in row.get("detailTerms") or [] if str(x).strip()]
        reason = self.common("C", row)
        if not reason and (not subject or not other):
            reason = "no subject or detail terms"
        if not reason and row.get("kind") not in gc.DETAIL_KINDS:
            reason = "unknown detail kind"
        if not reason and not all(gc.contains_any(subject, v) and gc.contains_any(other, v)
                                  for v in gc.wordings(row).values()):
            reason = "a wording lacks a subject or detail term"
        if not reason:
            held, _, hits, passed = questions.near_miss(self.all_pages, subject, other)
            if not passed:
                reason = "a page mentioning the subject mentions the detail" if hits else "no page names the subject"
            elif not set(held) & self.gids:
                reason = "the subject's page is not a Guides page"
        return reason, {}, []

    def check(self, part, row):
        return {"A": self.topic, "B": self.lay, "C": self.detail}[part](row)

    def keep(self, row, terms):
        self.seen_text |= {questions.fold(v) for v in gc.wordings(row).values()}
        self.seen_terms |= set(terms)


# ---------------------------------------------------------------------------------------------------------------
# The run

class Run:
    def __init__(self, args):
        self.args = args
        self.out = Path(args.out)
        cfg = gc.SETS[SET_NAME]
        self.work = (PILOT / cfg["work"] / f"writer-{args.model}") if cfg.get("work") else self.out / "writer"
        self.state_path = self.work / "state.json"
        self.requests_path = self.work / "requests.jsonl"
        self.log_path = Path(args.log)
        self.state = {"done": [], "rows": {"A": [], "B": [], "C": []},
                      "stats": {p: {"requests": 0, "failedRequests": 0, "unparseable": 0, "returned": 0, "kept": 0,
                                    "rejected": {}, "short": [], "seconds": 0.0} for p in "ABC"}}
        if self.state_path.exists():
            self.state = json.loads(self.state_path.read_text(encoding="utf-8"))
        self.checks = Checks()
        others = []
        if cfg.get("perWriterFiles"):   # the other writers' kept rows (their files so far) count as seen too
            mine = {writer_file(p, args.model) for p in "ABC"}
            others = [(p, row) for p in "ABC" for f in sorted(self.out.glob(FILES[p].replace(".json", "-*.json")))
                      if f.name not in mine for row in json.loads(f.read_text(encoding="utf-8"))]
        for part, row in others + [(p, r) for p in "ABC" for r in self.state["rows"][p]]:
            terms = [questions.fold(x) for x in row.get("terms") or []] if part == "A" else []
            self.checks.keep(row, terms)
        self.other_topics = [row["topic"] for part, row in others if part == "A" and row.get("topic")]
        self.other_rows_a = [row for part, row in others if part == "A"]

    def log(self, line):
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + line + "\n")
        print(line, flush=True)

    def save(self):
        for rows in self.state["rows"].values():    # every raw object names its writer (reported per family)
            for row in rows:
                row.setdefault("writer", self.args.model)
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.state_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.state, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(self.state_path)
        self.out.mkdir(parents=True, exist_ok=True)
        for part in FILES:
            if not self.state["rows"][part] and gc.SETS[SET_NAME].get("perWriterFiles"):
                continue
            (self.out / writer_file(part, self.args.model)).write_text(
                json.dumps(self.state["rows"][part], indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    def record(self, rec):
        self.requests_path.parent.mkdir(parents=True, exist_ok=True)
        with self.requests_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    def group(self, part, key, group, system, static_names, have=(), offset=0, kind=None):
        """Ask for one domain or page until its target is kept. have: its rows kept earlier (a top-up), which count
        toward the target; offset: added to the round in the seed (a top-up asks with new seeds); kind: part A's kind
        of topic (a set with topicKinds)."""
        plan, st = (KIND_PLAN[kind] if kind else PLAN[part]), self.state["stats"][part]
        need = plan["target"] - len(have)
        rejected = collections.Counter(st["rejected"])
        kept, spare, used = [], [], [(f"({r.get('kind')}) {r.get('question')}" if part == "C" else r.get("question"))
                                     for r in have]
        if part == "A" and kind:          # by kind: only the names near this domain or page (a short prompt)
            static_names, used = self.related_names(kind, key, group)
        elif part == "A":
            used = self.other_topics + [r["topic"] for r in self.state["rows"]["A"]]
        dry = 0
        for rnd in range(plan["rounds"]):
            if len(kept) >= need or (part == "C" and rnd >= 2 and len(kept) + len(spare) >= need):
                break
            if dry >= DRY_ROUNDS:                   # a saturated domain or page: stop asking
                st["stoppedDry"] = st.get("stoppedDry", 0) + 1
                break
            before = (len(kept), len(spare))
            n = plan["ask"] if part != "B" else need - len(kept)
            user = user_prompt(part, group, n, static_names, used, kind)
            rows = None
            for attempt in range(ATTEMPTS):
                seed = seed_of(part, key, rnd + offset, attempt) if not kind else \
                    seed_of(part, kind, key, rnd + offset, attempt, self.args.model)
                rows, rec = ask(self.args.endpoint, self.args.model, system, user, part, key, n, seed,
                                plan["max_tokens"], kind)
                st["requests"] += 1
                st["seconds"] = round(st["seconds"] + rec.get("seconds", 0), 1)
                rec.update(round=rnd, attempt=attempt)
                self.record(rec)
                if rows is not None:
                    break
                st["unparseable" if rec.get("error") == "unparseable" else "failedRequests"] += 1
            if rows is None:
                dry += 1
                continue
            st["returned"] += len(rows)
            for row in rows:
                if kind == "sibling":
                    row = dict(row, kind=kind, near=key, domain="")
                elif kind:
                    row = dict(row, kind=kind, domain=key)
                else:
                    row = dict(row, **({"domain": key} if part == "A" else {"page": key}))
                used.append(row.get("topic") if part == "A" else
                            (f"({row.get('kind')}) {row.get('question')}" if part == "C" else row.get("question")))
                reason, extra, terms = self.checks.check(part, row)
                if not reason and len(kept) >= need:
                    reason = "more than the target"
                if not reason and part == "C" and row["kind"] in {k["kind"] for k in list(have) + kept}:
                    spare.append(row)               # a second detail of one kind waits for one of another kind
                    continue
                if reason:
                    rejected[reason] += 1
                else:
                    row.update(extra)
                    kept.append(row)
                    self.checks.keep(row, terms)
            dry = dry + 1 if (len(kept), len(spare)) == before else 0
        for row in spare:                           # fill from the second-of-a-kind details, re-checked
            reason = self.checks.check(part, row)[0] or ("more than the target" if len(kept) >= need else None)
            if reason:
                rejected[reason] += 1
            else:
                kept.append(row)
                self.checks.keep(row, [])
        if len(kept) < need:
            st["short"].append({"group": key, "kept": len(have) + len(kept), **({"kind": kind} if kind else {})})
        st["kept"] += len(kept)
        st["rejected"] = dict(sorted(rejected.items()))
        self.state["rows"][part] += kept
        return len(kept)

    def related_names(self, kind, key, group):
        """(existing topic names, topics written for this set) to list in a by-kind request: for a domain, those of the
        same domain and those sharing a word with its name or subjects; for a page (sibling), those near the same page
        and those sharing a word with its title or topic names. The code checks still test every topic against all."""
        if not hasattr(self, "static_entries"):
            self.static_entries = [(n, dom, word_keys(n)) for n, dom in static_entries()]
        if kind == "sibling":
            words = word_keys(group["title"] + " " + " ".join(group["topics"]))
            same = lambda dom, near: near == key
        else:
            words = word_keys(group["domain"] + " " + " ".join(group["subjects"]))
            number = group["domain"].split(".")[0]
            same = lambda dom, near: dom == number
        static = [n for n, dom, k in self.static_entries if same(dom, None) or k & words]
        rows = [r for r in self.other_rows_a + self.state["rows"]["A"] if r.get("topic")]
        used = [r["topic"] for r in rows if same(str(r.get("domain") or "").split(".")[0], r.get("near"))
                or word_keys(r["topic"]) & words]
        return list(dict.fromkeys(static)), list(dict.fromkeys(used))

    def topup(self, part):
        """One more pass, with new seeds, over the part's pages that are short of the target (part B or C)."""
        t0 = time.time()
        st = self.state["stats"][part]
        passes = st.get("topUps", 0) + 1
        pages = {p["id"]: p for p in gc.guide_pages()}
        domains = {d["domain"]: d for d in gc.domains()}
        system, static = brief_prompt(part), static_names()
        short = [(s.get("kind"), s["group"]) for s in st["short"]]
        self.log(f"top-up {passes} of part {part}: {len(short)} short groups, part kept {st['kept']}")
        cap = gc.SETS[SET_NAME].get("detailPerFamily") if part == "C" else None
        for i, (kind, key) in enumerate(short, 1):
            if cap and len(self.state["rows"]["C"]) >= cap:
                self.log(f"C top-up: the cap of {cap} is kept")
                break
            if kind:                    # part A by kind: a domain (named, described) or a page (sibling)
                where = "near" if kind == "sibling" else "domain"
                have = [r for r in self.state["rows"][part] if r.get("kind") == kind and r.get(where) == key]
                group = pages[key] if kind == "sibling" else domains[key]
            else:
                have = [r for r in self.state["rows"][part] if r["page"] == key]
                group = pages[key]
            st["short"] = [s for s in st["short"] if (s.get("kind"), s["group"]) != (kind, key)]
            n = self.group(part, key, group, system, static, have=have, offset=1000 * passes, kind=kind)
            self.save()
            self.log(f"{part} top-up {i}/{len(short)}: kept {n}; part kept {st['kept']}, requests {st['requests']}, "
                     f"short groups {len(st['short'])}")
        st["topUps"] = passes
        self.finish(t0)

    def run(self, parts, limit):
        t0 = time.time()
        pages = gc.guide_pages()
        doms = gc.domains()
        static = static_names()
        groups = {"A": [(d["domain"], d) for d in doms], "B": [(p["id"], p) for p in pages],
                  "C": [(p["id"], p) for p in pages]}
        kinds = gc.SETS[SET_NAME].get("topicKinds")
        if kinds:                       # part A by kind: named and described per domain, sibling per page
            groups["A"] = ([("named", d["domain"], d) for d in doms] + [("described", d["domain"], d) for d in doms]
                           + [("sibling", p["id"], p) for p in pages])
        self.log(f"start: parts {''.join(parts)}, {len(doms)} domains, {len(pages)} pages, {len(static)} excluded "
                 f"topic names, {len(self.checks.excluded_terms)} excluded terms, {len(self.checks.excluded_text)} "
                 f"excluded wordings, resumed groups {len(self.state['done'])}")
        cap = gc.SETS[SET_NAME].get("detailPerFamily")
        if cap:                         # details: pages in a seeded order per writer, until the family's cap
            groups["C"] = detail_order(groups["C"], self.args.model)
        for part in parts:
            system = brief_prompt(part)
            if kinds and part == "A":
                todo = [g for g in groups[part] if f"A|{g[0]}|{g[1]}" not in self.state["done"]][:limit or None]
            else:
                todo = [(None, k, g) for k, g in groups[part] if f"{part}|{k}" not in self.state["done"]][:limit or None]
            for i, (kind, key, group) in enumerate(todo, 1):
                if part == "C" and cap and len(self.state["rows"]["C"]) >= cap:
                    self.log(f"C: the cap of {cap} is kept; {len(todo) - i + 1} pages not asked")
                    break
                n = self.group(part, key, group, system, static, kind=kind)
                self.state["done"].append(f"A|{kind}|{key}" if kind else f"{part}|{key}")
                self.save()
                st = self.state["stats"][part]
                self.log(f"{part} {i}/{len(todo)}: kept {n}; part kept {st['kept']}, requests {st['requests']}, "
                         f"failed {st['failedRequests']}, unparseable {st['unparseable']}, short groups "
                         f"{len(st['short'])}, model seconds {st['seconds']:.0f}")
        self.finish(t0)

    def finish(self, t0):
        summary = {"set": SET_NAME, "model": self.args.model, "temperature": TEMPERATURE, "topP": TOP_P,
                   "plan": PLAN, "brief": gc.sha256_file(BRIEF), "writer": gc.sha256_file(Path(__file__)),
                   "kept": {p: len(self.state["rows"][p]) for p in "ABC"},
                   "decoyTopic": sum(bool(r.get("decoyTopic")) for r in self.state["rows"]["A"]),
                   "topicKinds": dict(collections.Counter(r.get("kind", "") for r in self.state["rows"]["A"])),
                   "detailKinds": dict(collections.Counter(r["kind"] for r in self.state["rows"]["C"])),
                   "domainsKept": len({r["domain"] for r in self.state["rows"]["A"]}),
                   "stats": self.state["stats"], "wallSeconds": round(time.time() - t0)}
        (self.work / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
        self.log_path.with_name(self.log_path.stem + "-summary.json").write_text(json.dumps(summary, indent=1) + "\n",
                                                                                 encoding="utf-8")
        self.log("done: " + json.dumps({k: summary[k] for k in ("kept", "decoyTopic", "detailKinds", "domainsKept")}))


def detail_order(groups, model):
    """A set with detailPerFamily: the pages in an order seeded by the set and the writer, so each family's capped
    details spread over different pages."""
    import random
    groups = list(groups)
    random.Random(f"{gc.SEED}|detail|{model}").shuffle(groups)
    return groups


def static_names():
    """Part A's "topics that already exist elsewhere": the existing question sets' topics (fresh slots too), the
    earlier sets' raw topics (the pilot's, guide-challenge-1's; read here, never printed) and the hidden entries'
    names."""
    names = [s["slots"].get("subject") or s["slots"].get("domain")
             for s in questions.TOPIC_SLOTS + questions.FRESH_TOPIC_SLOTS]
    for raw in gc.SETS[SET_NAME]["excludeRaw"]:
        names += [t.get("topic", "") for t in gc.read_raw(PILOT / raw)[0]]
    names += [d["name"] for d in json.loads(gc.DECOYS.read_text(encoding="utf-8"))]
    return list(dict.fromkeys(x.strip() for x in names if x and x.strip()))


def static_entries():
    """static_names() with each name's domain number where it has one (question-set slots, earlier raw topics); the
    hidden entries' names have none."""
    out = [(s["slots"].get("subject") or s["slots"].get("task") or s["slots"].get("domain"),
            str(s["slots"].get("domain", "")).split(".")[0])
           for s in questions.TOPIC_SLOTS + questions.FRESH_TOPIC_SLOTS]
    for raw in gc.SETS[SET_NAME]["excludeRaw"]:
        out += [(t.get("topic", ""), str(t.get("domain", "")).split(".")[0]) for t in gc.read_raw(PILOT / raw)[0]]
    out += [(d["name"], None) for d in json.loads(gc.DECOYS.read_text(encoding="utf-8"))]
    return [(n.strip(), d) for n, d in out if n and n.strip()]


def word_keys(text):
    """Crude word keys for picking related names: the first five letters of each word of 4+ letters, not a function
    word."""
    return {w[:5] for w in re.findall(r"[a-z]+", questions.fold(text)) if len(w) >= 4 and w not in matcher.FUNCTION_WORDS}


def dry_run():
    """Prompt sizes only (characters; about 3.5 per token), no endpoint."""
    static = static_names()
    used = ["x" * 30] * 230
    sizes = {}
    for part, groups in (("A", gc.domains()), ("B", gc.guide_pages()), ("C", gc.guide_pages())):
        system = brief_prompt(part)
        n = PLAN[part]["ask"]
        sizes[part] = max(len(system) + len(user_prompt(part, g, n, static, used if part == "A" else used[:12]))
                          for g in groups)
    print(json.dumps({"staticNames": len(static), "maxPromptChars": sizes,
                      "maxPromptTokensApprox": {k: round(v / 3.5) for k, v in sizes.items()}}))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--endpoint", default="http://127.0.0.1:8080/v1/chat/completions")
    ap.add_argument("--model", default="qwen2.5-14b")
    ap.add_argument("--set-name", default="guide-challenge-2", choices=[s for s in gc.SETS if s != "guide-challenge-1"])
    ap.add_argument("--out", help="default: the set's raw folder")
    ap.add_argument("--log", help="default: tools/gpu/out/<set>-writer.log")
    ap.add_argument("--parts", default="ABC")
    ap.add_argument("--limit", type=int, default=0, help="groups per part (a smoke run); 0 = all")
    ap.add_argument("--topup", choices=("A", "B", "C"),
                    help="one more pass over that part's short pages (A: short domains and pages by kind), new seeds")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if not a.endpoint.startswith("http://127.0.0.1:"):
        ap.error("the endpoint must be the local server on 127.0.0.1")
    global SET_NAME
    SET_NAME = a.set_name
    cfg = gc.use_set(SET_NAME)
    if cfg.get("layPerPage"):               # a set's own part B target (guide-challenge-4: 5); others keep PLAN's
        PLAN["B"] = dict(PLAN["B"], target=cfg["layPerPage"])
    for kind, keep in (cfg.get("kindKeep") or {}).items():    # guide-challenge-5: kept per domain or page, by kind
        KIND_PLAN[kind] = dict(KIND_PLAN[kind], target=keep)
    if cfg.get("detailPerPage"):            # guide-challenge-5: 1 per page, pages in a seeded order, up to a cap
        PLAN["C"] = dict(PLAN["C"], target=cfg["detailPerPage"])
    a.out = a.out or str(PILOT / cfg["raw"])
    a.log = a.log or str(OUT_DIR / (f"{SET_NAME}-{a.model}-writer.log" if cfg.get("perWriterFiles")
                                    else f"{SET_NAME}-writer.log"))
    if a.dry_run:
        dry_run()
        return 0
    run = Run(a)
    try:
        if a.topup:
            run.topup(a.topup)
        else:
            run.run([p for p in "ABC" if p in a.parts], a.limit)
    except BaseException as e:  # noqa: BLE001  counts only: the exception's type and where, never its message
        where = ", ".join(f"{Path(f.filename).name}:{f.lineno}" for f in traceback.extract_tb(e.__traceback__)[-3:])
        run.log(f"stopped: {type(e).__name__} at {where}")
        run.save()
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
