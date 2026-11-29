"""Approve explicitly selected current cards after the owner's pipeline release stamp."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import subprocess
import sys


sys.path.insert(0, str(Path(__file__).resolve().parent))
import run as pipeline


OWNER_QUEUE = "origin/claude/hello-e9r4rq:docs/chatgpt-tasks/QUEUE.md"
APPROVER = f"pipeline {pipeline.RELEASE_VERSION}"
STAMP = f"Card pipeline {pipeline.RELEASE_VERSION} passed the planted-error test"


def stamp_present(text):
    for line in text.splitlines():
        stripped = re.sub(r"^[-*] ", "", line.strip())
        if stripped.startswith("**") and stripped.endswith("**"):
            stripped = stripped[2:-2]
        if stripped in {STAMP, f"{STAMP}."}:
            return True
    return False


def release_is_authorized():
    try:
        record = pipeline.invoke(["git", "show", OWNER_QUEUE], timeout=20)
        return record.returncode == 0 and stamp_present(record.stdout.decode("utf-8"))
    except (OSError, UnicodeError, subprocess.TimeoutExpired):
        return False


def approved_card(raw, verdict):
    if verdict["status"] != "ready" or verdict["card_sha256"] != pipeline.tracked_digest(raw):
        return None
    version = verdict.get("card_version")
    gates = verdict.get("gates", {})
    if (verdict.get("pipeline") != pipeline.PIPELINE_NAME or not isinstance(version, str)
            or not pipeline.VERSION.fullmatch(version) or not isinstance(gates, dict)
            or set(gates) != set(pipeline.GATES)
            or any(not isinstance(result, dict) or result.get("pass") is not True or result.get("reasons") != []
                   or result.get("card_version") != version for result in gates.values())):
        return None
    card = pipeline.json_object(raw)
    if card.get("status") not in ("draft", "reviewed") or card.get("id") != verdict["id"]:
        return None
    card["status"] = "approved"
    card["approved_by"] = APPROVER
    card["approval_verdict"] = verdict
    return card


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cards", nargs="+", type=Path, help="Original card files, or their directory")
    parser.add_argument("--kit-docs", type=Path, default=Path(os.environ.get("KIT_DOCS", pipeline.ROOT / "tools/kit/docs")))
    parser.add_argument("--results", type=Path, default=pipeline.RESULTS)
    args = parser.parse_args()
    try:
        if not release_is_authorized():
            parser.exit(2, f"Owner queue has no standalone release stamp: {STAMP}\n")
        paths = pipeline.card_paths(args.cards)
        if any(path.parent != pipeline.CARDS.resolve() for path in paths):
            raise ValueError("Only original card files are eligible for approval")
        verdicts = pipeline.evaluate(paths, args.results, args.kit_docs.resolve())
        if not release_is_authorized():
            parser.exit(2, "Owner queue release stamp changed during evaluation\n")
        applied = 0
        for path in paths:
            card = approved_card(path.read_bytes(), verdicts[path.stem])
            if card is not None:
                pipeline.write_json(path, card)
                applied += 1
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    print(f"{applied} of {len(paths)} card(s) approved")
    return 0 if applied == len(paths) else 1


if __name__ == "__main__":
    raise SystemExit(main())
