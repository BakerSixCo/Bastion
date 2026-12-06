"""Run the frozen checklist prompt on public fixtures through the Antigravity CLI (agy), which signs in with the
owner's Google AI Ultra account (owner 12-05) and so reaches Gemini 4 models the free API key cannot.

Same prompt, review input, decoding and checks as run_gemini_checklist.py. Differences, all recorded in the settings:
agy is a coding agent, so its own system prompt comes with every request, and it cannot force the checklist's
fixed-position arrays (its JSON-schema option becomes a tool definition, which has no tuples), so the answer is
decoded and checked exactly like any other reviewer's and a malformed one fails closed. Each card is one fresh
`agy --print` conversation, run sandboxed in an empty folder, so a review never sees another card or the repository.

  python -I run_agy_checklist.py <packet> <output> --agy <agy.exe> --model gemini-4-neon-high [--limit N]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hostile_review
import run as pipeline
import run_hostile_checklist as checklist_runner
from run_gemini_checklist import QuotaExhausted

FAMILY = "gemini"
COMMAND_LINE_LIMIT = 30000   # Windows allows 32,767 characters; keep room for the other arguments
QUOTA_STATUSES = ("RESOURCE_EXHAUSTED", "QUOTA", "RATE_LIMIT")


def arguments(agy, model, content, timeout):
    return [str(agy), "--print", content, "--output-format", "json", "--sandbox", "--model", model,
            "--disable-slash-commands", "--print-timeout", f"{timeout}s"]


def response_text(stdout):
    """The answer text from agy's JSON output; QuotaExhausted for quota errors, ValueError for anything else."""
    start = stdout.find("{")
    if start < 0:
        raise ValueError("agy printed no JSON")
    result, _ = json.JSONDecoder().raw_decode(stdout[start:])
    if result.get("status") == "SUCCESS":
        return result.get("response", "")
    error = str(result.get("error", "")) or "agy reported no error text"
    if any(word in error.upper() for word in QUOTA_STATUSES):
        raise QuotaExhausted(error[:300])
    raise ValueError(f"agy {result.get('status')}: {error[:300]}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--agy", type=Path, required=True)
    parser.add_argument("--model", required=True, help="agy model id, e.g. gemini-4-neon-high (pinned per run)")
    parser.add_argument("--workdir", type=Path, default=Path.home() / ".bastion-gemini" / "agy-work")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--interval", type=float, default=5.0)
    parser.add_argument("--timeout", type=int, default=600)
    args = parser.parse_args(argv)
    if args.timeout <= 0 or args.interval < 0 or (args.limit is not None and args.limit <= 0):
        parser.error("timeout and limit must be positive")
    args.workdir.mkdir(parents=True, exist_ok=True)
    if any(args.workdir.iterdir()):
        parser.error(f"the work folder must be empty: {args.workdir}")
    output = pipeline.protect_output(args.output)
    output.mkdir(parents=True, exist_ok=True)
    packet = pipeline.json_object((args.packet / "packet-index.txt").read_bytes())
    fixture_names = sorted(packet["files"])
    if args.limit is not None:
        fixture_names = fixture_names[:args.limit]
    prompt = checklist_runner.PROMPT.read_text(encoding="utf-8")
    version = subprocess.run([str(args.agy), "--version"], capture_output=True, text=True, check=False).stdout.strip()
    settings = {
        "model": args.model, "family": FAMILY, "client": f"agy {version}", "sandbox": True,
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
        response = ""
        checklist = findings = None
        try:
            if len(content) > COMMAND_LINE_LIMIT:
                raise ValueError(f"card too long for the command line ({len(content)} characters)")
            process = subprocess.run(arguments(args.agy, args.model, content, args.timeout), cwd=args.workdir,
                                     capture_output=True, timeout=args.timeout + 60, check=False,
                                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            response = response_text(process.stdout.decode("utf-8", errors="replace"))
            checklist = checklist_runner.expand_checklist(checklist_runner.decode_response(response), card)
            findings = hostile_review.checklist_findings(checklist, card)
            valid += 1
        except QuotaExhausted as exc:
            print(f"{name}: stopped, quota exhausted ({str(exc)[:120]}); rerun later to resume", flush=True)
            attempts -= 1
            break
        except (TypeError, ValueError, KeyError, subprocess.TimeoutExpired) as exc:
            error = str(exc)
        if any(args.workdir.iterdir()):
            error = (error + "; " if error else "") + "agy wrote into the work folder"
            print(f"{name}: agy wrote into the work folder; stopping for a look", flush=True)
            pipeline.write_json(path, {"settings": settings, "fixture_sha256": packet["files"][name],
                                       "checklist": None, "findings": None, "error": error,
                                       "raw_response": response})
            return 1
        pipeline.write_json(path, {"settings": settings, "fixture_sha256": packet["files"][name],
                                   "checklist": checklist, "findings": findings, "error": error,
                                   "raw_response": response})
        print(f"{name}: {'valid' if error is None else 'failed'} in {time.monotonic() - start:.1f}s", flush=True)
        time.sleep(args.interval)
    print(f"{valid} valid checklists from {attempts} new attempts", flush=True)
    return 0 if attempts == valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
