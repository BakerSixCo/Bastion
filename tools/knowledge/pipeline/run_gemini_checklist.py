"""Run the frozen checklist prompt on public fixtures with Google's Gemini API (owner 12-05: Gemini as a third
reviewer family). Same prompt, input and checks as run_hostile_checklist.py; only the model call differs.

The key is read from ~/.gemini/.env (GEMINI_API_KEY=...), which the owner creates; it is never printed or stored in
a receipt. One card per request, a fresh request each time (no chat history), so a review never sees another card.
Resumable: fixtures that already have a receipt with the same settings are skipped, so a quota stop loses nothing.

  python -I run_gemini_checklist.py <packet> <output> --model gemini-3.8-flash [--limit N]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hostile_review
import run as pipeline
import run_hostile_checklist as checklist_runner

API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
FAMILY = "gemini"
TEMPERATURE = 0
SEED = 21


class QuotaExhausted(Exception):
    """The API kept refusing for quota: stop the run (it resumes from the receipts)."""


def api_key():
    env = Path.home() / ".gemini" / ".env"
    for line in env.read_text(encoding="utf-8").splitlines():
        name, _, value = line.partition("=")
        if name.strip() == "GEMINI_API_KEY" and value.strip():
            return value.strip().strip('"')
    raise SystemExit(f"No GEMINI_API_KEY in {env}")


def schema_for(card):
    """JSON Schema with the same shape the llama runner's grammar forces: [pairs, lines, unmapped warnings]."""
    n = len(card["answer"])
    lines = n + len(card.get("warnings", []))
    strings = {"type": "array", "items": {"type": "string"}}
    quotes = {"type": "array", "items": {"type": "string", "pattern": "^Q[1-9][0-9]{0,2}$"}}

    def fixed(items, count):
        return {"type": "array", "prefixItems": items, "minItems": count, "maxItems": count}

    pair = fixed([{"type": "boolean"}, {"type": "boolean"}, {"type": "string"}], 3)
    line = fixed([quotes, strings, strings, {"type": "string"}], 4)
    return fixed([
        {"type": "array", "items": pair, "minItems": max(0, n - 1), "maxItems": max(0, n - 1)},
        {"type": "array", "items": line, "minItems": lines, "maxItems": lines},
        strings,
    ], 3)


def request_body(content, card):
    return {
        "contents": [{"role": "user", "parts": [{"text": content}]}],
        "generationConfig": {"temperature": TEMPERATURE, "seed": SEED, "responseMimeType": "application/json",
                             "responseJsonSchema": schema_for(card)},
    }


def call(model, key, body, timeout, retries=4):
    """One generateContent call; waits and retries on 429/5xx, raises QuotaExhausted when 429 persists."""
    data = json.dumps(body).encode("utf-8")
    for attempt in range(retries + 1):
        request = urllib.request.Request(API.format(model=model), data=data, method="POST",
                                         headers={"x-goog-api-key": key, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                reply = json.load(response)
            parts = reply["candidates"][0]["content"]["parts"]
            return "".join(p.get("text", "") for p in parts if not p.get("thought")), reply.get("modelVersion", "")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:300]
            if exc.code == 429 and attempt == retries:
                raise QuotaExhausted(detail) from exc
            if exc.code not in (429, 500, 502, 503, 504) or attempt == retries:
                raise ValueError(f"Gemini API HTTP {exc.code}: {detail}") from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            if attempt == retries:
                raise ValueError(f"Gemini API unreachable: {exc}") from exc
        time.sleep(min(120, 15 * 2 ** attempt))
    raise ValueError("unreachable")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--model", required=True, help="Gemini model id, e.g. gemini-3.8-flash (pinned per run)")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--interval", type=float, default=8.0, help="seconds between requests (free-tier pacing)")
    parser.add_argument("--timeout", type=int, default=300)
    args = parser.parse_args(argv)
    if args.timeout <= 0 or args.interval < 0 or (args.limit is not None and args.limit <= 0):
        parser.error("timeout and limit must be positive")
    key = api_key()
    output = pipeline.protect_output(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.mkdir(exist_ok=True)
    packet = pipeline.json_object((args.packet / "packet-index.txt").read_bytes())
    fixture_names = sorted(packet["files"])
    if args.limit is not None:
        fixture_names = fixture_names[:args.limit]
    prompt = checklist_runner.PROMPT.read_text(encoding="utf-8")
    settings = {
        "model": args.model, "family": FAMILY, "temperature": TEMPERATURE, "seed": SEED,
        "prompt_sha256": hostile_review.text_sha256(checklist_runner.PROMPT),
        "runner_sha256": hostile_review.text_sha256(Path(__file__)),
        "packet_sha256": pipeline.tracked_digest((args.packet / "packet-index.txt").read_bytes()),
    }
    valid = attempts = 0
    for name in fixture_names:
        raw = (args.packet / name).read_bytes()
        if pipeline.tracked_digest(raw) != packet["files"][name]:
            raise ValueError(f"Fixture changed: {name}")
        card = pipeline.json_object(raw)
        if FAMILY in pipeline.families(card.get("drafted_by", "")):
            continue
        path = output / name
        if path.exists():
            if pipeline.json_object(path.read_bytes()).get("settings") != settings:
                raise ValueError(f"Existing review has different settings: {name}")
            continue
        attempts += 1
        content = prompt + "\nInput JSON:\n" + checklist_runner.review_input(card)
        start = time.monotonic()
        error = None
        response = model_version = ""
        checklist = findings = None
        try:
            response, model_version = call(args.model, key, request_body(content, card), args.timeout)
            checklist = checklist_runner.expand_checklist(checklist_runner.decode_response(response), card)
            findings = hostile_review.checklist_findings(checklist, card)
            valid += 1
        except QuotaExhausted as exc:
            print(f"{name}: stopped, quota exhausted ({str(exc)[:120]}); rerun later to resume", flush=True)
            attempts -= 1
            break
        except (TypeError, ValueError, KeyError) as exc:
            error = str(exc)
        pipeline.write_json(path, {"settings": settings, "model_version": model_version,
                                   "fixture_sha256": packet["files"][name], "checklist": checklist,
                                   "findings": findings, "error": error, "raw_response": response})
        print(f"{name}: {'valid' if error is None else 'failed'} in {time.monotonic() - start:.1f}s", flush=True)
        time.sleep(args.interval)
    print(f"{valid} valid checklists from {attempts} new attempts", flush=True)
    return 0 if attempts == valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
