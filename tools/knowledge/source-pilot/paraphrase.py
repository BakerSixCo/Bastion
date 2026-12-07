"""Lay paraphrases of the positives' publisher questions, written by Gemini (task asks-1), to measure asks.

    tools/.venv-docling/Scripts/python -I tools/knowledge/source-pilot/paraphrase.py tuning --agy <agy.exe>
    tools/.venv-docling/Scripts/python -I tools/knowledge/source-pilot/paraphrase.py holdout --agy <agy.exe> \
        --sealed <checkout>/tools/knowledge/source-pilot/.sealed/holdout.jsonl

Publisher wording repeats a card's heading; real users paraphrase. Gemini (the AI Ultra subscription through its
CLI, agy; no API key) rewrites each positive's publisher question as PER_QUESTION lay paraphrases from the question
alone: it never sees a card, its text or its asks, and the asks writer (a local model, asks.py) never sees these.

Each paraphrase is code-checked (CHECKS) and becomes an item of its own: the source item's answer, alternatives,
topics, kind, family and unit (group), with its own qid (<source qid>-p<n>) and a paraphrase label (source qid, model,
prompt hash). Without a heading-path evidence it is never scored masked. measure.py scores the file as it scores
publisher wording; units are the source's, so a unit is a hit only if every paraphrase of it is.

  tuning   reads the tuning set, writes PARAPHRASES_TUNING (tracked) and its pin in MANIFEST.
  holdout  reads the sealed holdout inside this script only, sends its positive questions to Gemini and writes the
           paraphrases to a sealed file beside it (SEALED_NAME). It prints and records only that file's SHA-256 (in
           MANIFEST) and counts; no question or paraphrase text is printed or logged, and errors are named by type.
"""
from __future__ import annotations

import argparse
import datetime
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import questions  # noqa: E402

MODEL = "gemini-4-neon-high"
PER_QUESTION = 2
PER_CALL = 40
TIMEOUT = 900
PARAPHRASES_TUNING = HERE / "paraphrases-tuning.jsonl"
MANIFEST = HERE / "paraphrases-manifest.json"
SEALED_NAME = "paraphrases-holdout.jsonl"
INSTRUCTIONS = """You are helping test the search of an offline phone app for people in the backcountry.
For each numbered question below, write 2 different ways a lay person might ask the same thing when typing it on a
phone in the field. Keep the meaning: the same thing asked, about the same subject, place or group of people. Use
everyday words and change the wording: other words for the same things, a different sentence shape. Do not answer.
Do not add facts, numbers, names or conditions that are not in the question. Each rewrite is one question ending
with a question mark.
Reply with JSON only, no other text: {"q1": ["rewrite 1", "rewrite 2"], "q2": [...], ...}

Questions:"""
PROMPT_SHA256 = questions.sha256_text(INSTRUCTIONS)
CHECKS = ("a question: ends with '?' and holds a word",
          "not the source question (case, spacing and punctuation folded)",
          "not a repeat of the other paraphrase of the same question")
QUOTA = ("RESOURCE_EXHAUSTED", "QUOTA", "RATE_LIMIT")


class GeminiError(Exception):
    """agy failed; the message never holds question text."""


def arguments(agy, content, timeout=TIMEOUT, model=MODEL):
    """The agy command line (as the reviewer lanes run it: print mode, JSON out, sandboxed, no slash commands)."""
    return [str(agy), "--print", content, "--output-format", "json", "--sandbox", "--model", model,
            "--disable-slash-commands", "--print-timeout", f"{timeout}s"]


def response_text(stdout):
    start = stdout.find("{")
    if start < 0:
        raise GeminiError("agy printed no JSON")
    result, _ = json.JSONDecoder().raw_decode(stdout[start:])
    if result.get("status") == "SUCCESS":
        return result.get("response", "")
    error = str(result.get("error", "")).upper()
    raise GeminiError("quota" if any(word in error for word in QUOTA) else f"agy status {result.get('status')}")


def ask_gemini(agy, workdir, content):
    done = subprocess.run(arguments(agy, content), cwd=workdir, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=TIMEOUT + 60)
    return response_text(done.stdout)


def brief(batch):
    return INSTRUCTIONS + "\n" + "\n".join(f"q{n}: {questions.ws(text)}" for n, text in enumerate(batch, 1))


def parse_reply(text, count):
    """{index: [rewrites]} from Gemini's JSON reply (code fences allowed); GeminiError if it is not that."""
    body = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", str(text).strip())
    start = body.find("{")
    try:
        reply, _ = json.JSONDecoder().raw_decode(body[start:]) if start >= 0 else (None, 0)
    except json.JSONDecodeError:
        reply = None
    if not isinstance(reply, dict):
        raise GeminiError("reply is not a JSON object")
    out = {}
    for n in range(1, count + 1):
        value = reply.get(f"q{n}")
        if isinstance(value, list):
            out[n] = [questions.ws(v) for v in value if isinstance(v, str)][:PER_QUESTION]
    return out


def bare(text):
    return re.sub(r"[^\w]+", " ", questions.fold(text)).strip()


def check_paraphrase(text, source, earlier=()):
    """None if the paraphrase passes every check (CHECKS), else the reason."""
    if not text.endswith("?") or not re.search(r"[^\W\d_]", text):
        return "not a question"
    if bare(text) == bare(source):
        return "same as the source"
    if any(bare(text) == bare(other) for other in earlier):
        return "repeat"
    return None


def paraphrase_item(item, text, n):
    out = {key: item[key] for key in ("answer", "alternatives", "topics", "kind", "family", "group", "set", "source",
                                      "spans") if key in item}
    out.update(qid=f"{item['qid']}-p{n}", question=text,
               evidence={"how": "paraphrase of a positive's publisher question", "paraphraseOf": item["qid"]},
               paraphrase={"of": item["qid"], "n": n, "by": MODEL, "promptSha256": PROMPT_SHA256})
    out.setdefault("group", item["qid"])
    return out


def paraphrase(items, agy, workdir, log=print):
    """(paraphrase items, counts) for the positives among items. log gets counts only, never text."""
    positives = [item for item in items if item["kind"] in questions.POSITIVE_KINDS]
    texts = list(dict.fromkeys(item["question"] for item in positives))
    rewrites, failed = {}, 0
    for start in range(0, len(texts), PER_CALL):
        batch = texts[start:start + PER_CALL]
        for attempt in (1, 2):
            try:
                reply = parse_reply(ask_gemini(agy, workdir, brief(batch)), len(batch))
                break
            except (GeminiError, subprocess.TimeoutExpired, OSError) as error:
                log(f"batch {start // PER_CALL + 1} attempt {attempt}: {type(error).__name__}"
                    + (f" ({error})" if isinstance(error, GeminiError) else ""))
                reply = None
        if reply is None:
            failed += len(batch)
            continue
        for n, text in enumerate(batch, 1):
            rewrites[text] = reply.get(n, [])
        log(f"batch {start // PER_CALL + 1}: {len(batch)} questions")
    out, counts = [], {"positives": len(positives), "questions": len(texts), "questionsFailed": failed, "kept": 0,
                       "dropped": {}}
    for item in positives:
        kept = []
        for n, text in enumerate(rewrites.get(item["question"], []), 1):
            reason = check_paraphrase(text, item["question"], kept)
            if reason:
                counts["dropped"][reason] = counts["dropped"].get(reason, 0) + 1
                continue
            kept.append(text)
            out.append(paraphrase_item(item, text, n))
    counts["kept"] = len(out)
    counts["units"] = len({item["group"] for item in out})
    return out, counts


def write(items, path):
    path = Path(path)
    path.write_text("".join(json.dumps(item, ensure_ascii=False, sort_keys=True) + "\n" for item in items),
                    encoding="utf-8", newline="\n")
    return questions.text_sha256(path)


def record(part, pin, manifest=MANIFEST):
    manifest = Path(manifest)
    data = json.loads(manifest.read_text(encoding="utf-8")) if manifest.is_file() else {}
    data.update(model=MODEL, promptSha256=PROMPT_SHA256, checks=list(CHECKS), perQuestion=PER_QUESTION)
    data[part] = pin
    manifest.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def load_set(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("set", choices=("tuning", "holdout"))
    parser.add_argument("--agy", required=True, help="the Antigravity CLI (agy) executable")
    parser.add_argument("--workdir", type=Path, default=Path.home() / ".bastion-gemini" / "agy-work",
                        help="agy's working folder (default: the reviewer lanes' folder)")
    parser.add_argument("--sealed", type=Path, help="holdout: the sealed holdout file")
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    args = parser.parse_args(argv)
    today = datetime.date.today().isoformat()
    if args.set == "tuning":
        import measure
        items = measure.load(questions.TUNING)                 # refuses the sealed holdout
        out, counts = paraphrase(items, args.agy, args.workdir)
        sha = write(out, PARAPHRASES_TUNING)
        record("tuning", {"file": PARAPHRASES_TUNING.name, "sha256": sha, "of": questions.TUNING.name,
                          "ofSha256": questions.text_sha256(questions.TUNING), "written": today, **counts},
               args.manifest)
        print(json.dumps(dict(counts, sha256=sha), indent=1))
        return 0
    if not args.sealed or not args.sealed.is_file():
        print("paraphrase: --sealed must name the sealed holdout file", file=sys.stderr)
        return 2
    manifest = json.loads(questions.MANIFEST.read_text(encoding="utf-8"))
    import measure
    if measure.file_sha256(args.sealed) != manifest["holdout"]["sha256"]:
        print("paraphrase: that file is not the manifest's sealed holdout", file=sys.stderr)
        return 2
    try:
        items = load_set(args.sealed)
        out, counts = paraphrase(items, args.agy, args.workdir,
                                 log=lambda line: print(line.split(" (")[0] if "attempt" in line else line))
        target = args.sealed.parent / SEALED_NAME
        target.write_text("".join(json.dumps(item, ensure_ascii=False, sort_keys=True) + "\n" for item in out),
                          encoding="utf-8", newline="\n")
        sha = measure.file_sha256(target)
    except Exception as error:     # never let a traceback print holdout text
        print(f"paraphrase: holdout run failed ({type(error).__name__})", file=sys.stderr)
        return 1
    record("holdout", {"file": SEALED_NAME, "sha256": sha, "ofSha256": manifest["holdout"]["sha256"],
                       "written": today}, args.manifest)
    print(f"holdout paraphrases sealed beside the holdout: sha256 {sha}; {counts['kept']} kept, "
          f"{counts['questionsFailed']} questions failed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
