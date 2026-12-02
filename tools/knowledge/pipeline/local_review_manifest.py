"""Hash a complete blinded local-review receipt set without scoring it."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


sys.path.insert(0, str(Path(__file__).resolve().parent))
import run as pipeline
from run_hostile_checklist import GENERATED_TOKENS_PER_SECOND, model_arguments, review_budget


def manifest(packet, receipts, runner_hash, prompt_hash, model, family, timeout_floor, gpu_layers=99,
             tokens_per_second=GENERATED_TOKENS_PER_SECOND):
    raw_index = (packet / "packet-index.txt").read_bytes()
    packet_hash = pipeline.tracked_digest(raw_index)
    index = pipeline.json_object(raw_index)["files"]
    if set(index) != {path.name for path in receipts.glob("*.json")}:
        raise ValueError("Review receipts do not cover the exact packet")
    digests = {}
    structurally_valid = 0
    for name, fixture_hash in sorted(index.items()):
        if Path(name).name != name:
            raise ValueError("Packet index contains an invalid fixture filename")
        fixture = (packet / name).read_bytes()
        if pipeline.tracked_digest(fixture) != fixture_hash:
            raise ValueError(f"Fixture digest changed: {name}")
        card = pipeline.json_object(fixture)
        tokens, timeout = review_budget(card, timeout_floor, tokens_per_second)
        raw = (receipts / name).read_bytes()
        receipt = pipeline.json_object(raw)
        expected = {
            "packet_sha256": packet_hash, "runner_sha256": runner_hash,
            "prompt_sha256": prompt_hash, "model": model, "family": family,
            "arguments": [*model_arguments(gpu_layers), "-n", str(tokens)], "timeout_seconds": timeout,
        }
        if receipt.get("fixture_sha256") != fixture_hash or receipt.get("settings") != expected:
            raise ValueError(f"Review receipt differs from the frozen inputs: {name}")
        structurally_valid += receipt["error"] is None
        digests[name] = pipeline.tracked_digest(raw)
    return {
        "packet_sha256": packet_hash, "runner_sha256": runner_hash,
        "prompt_sha256": prompt_hash, "model": model, "family": family,
        "timeout_floor_seconds": timeout_floor, "gpu_layers": gpu_layers,
        "tokens_per_second": tokens_per_second,
        "structurally_valid": structurally_valid, "files": digests,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    parser.add_argument("receipts", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--runner-sha256", required=True)
    parser.add_argument("--prompt-sha256", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--family", required=True, choices=("gemma", "qwen", "mistral", "phi"))
    parser.add_argument("--timeout-floor", type=int, default=210)
    parser.add_argument("--gpu-layers", type=int, default=99)
    parser.add_argument("--tokens-per-second", type=int, default=GENERATED_TOKENS_PER_SECOND)
    args = parser.parse_args(argv)
    try:
        output = pipeline.protect_output(args.output)
        if output.is_relative_to(args.receipts.resolve()):
            raise ValueError("Store the manifest outside the receipt directory")
        value = manifest(
            args.packet, args.receipts, args.runner_sha256, args.prompt_sha256,
            args.model, args.family, args.timeout_floor, args.gpu_layers, args.tokens_per_second,
        )
        pipeline.write_json(output, value)
    except (KeyError, OSError, TypeError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    print(pipeline.tracked_digest(output.read_bytes()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
