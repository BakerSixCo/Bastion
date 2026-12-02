"""Run frozen checklist prompts on public fixtures using an installed offline model."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hostile_review
import run as pipeline


PROMPT = hostile_review.PROMPT
SETTINGS = ("--no-conversation", "--simple-io", "--no-display-prompt",
            "--no-warmup", "--no-context-shift", "--temp", "0",
            "--seed", "21", "-c", "16384", "-ngl", "99", "-t", "3", "-tb", "3", "-fa", "on")
OUTPUT_TOKENS_PER_ENTRY = 110
OUTPUT_TOKEN_OVERHEAD = 200
GENERATED_TOKENS_PER_SECOND = 8
MISTRAL_SYSTEM = "You are Mistral Small 3.2, a Large Language Model (LLM) created by Mistral AI."


def review_budget(card, timeout_floor, tokens_per_second=GENERATED_TOKENS_PER_SECOND):
    answers = len(card["answer"])
    entries = max(0, answers - 1) + answers + len(card.get("warnings", [])) + 1
    output_tokens = OUTPUT_TOKEN_OVERHEAD + OUTPUT_TOKENS_PER_ENTRY * entries
    generation_seconds = (output_tokens + tokens_per_second - 1) // tokens_per_second
    return output_tokens, timeout_floor + generation_seconds


def model_arguments(gpu_layers=99):
    """SETTINGS with the GPU layer count set: a model larger than GPU memory keeps its other layers on the CPU."""
    arguments = list(SETTINGS)
    arguments[arguments.index("-ngl") + 1] = str(gpu_layers)
    return tuple(arguments)


def review_input(card):
    payload = {
        "kind": card["kind"],
        "title": card["title"],
        "answers": {f"A{i}": line for i, line in enumerate(card["answer"], 1)},
        "warnings": {f"W{i}": line for i, line in enumerate(card.get("warnings", []), 1)},
        "quotes": {f"Q{i}": quote for i, quote in enumerate(card["quotes"], 1)},
    }
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def model_prompt(family, model_name, text):
    if family == "gemma":
        return f"<|turn>user\n{text}<turn|>\n<|turn>model\n"
    if family == "qwen":
        suffix = "<think>\n\n</think>\n\n" if model_name.lower().startswith("qwen3.5") else ""
        return f"<|im_start|>user\n{text}<|im_end|>\n<|im_start|>assistant\n{suffix}"
    if family == "phi":
        return f"<|im_start|>user<|im_sep|>{text}<|im_end|><|im_start|>assistant<|im_sep|>"
    if family == "mistral":
        # Mistral Small 3.2's template always emits a system turn (its default one carries today's date and tool
        # instructions); a fixed identity line keeps the prompt deterministic and adds no instructions.
        return f"[SYSTEM_PROMPT]{MISTRAL_SYSTEM}[/SYSTEM_PROMPT][INST]{text}[/INST]"
    raise ValueError("the selected installed model needs a verified one-turn template")


def grammar_for(card):
    n = len(card["answer"])
    line_count = n + len(card.get("warnings", []))

    def fixed_array(rule, count):
        entries = ' "," ws '.join([rule] * count)
        return '"[" ws ' + (entries + " " if entries else "") + '"]" ws'

    return (
        'root ::= "[" ws pairs "," ws lines "," ws strings "]" ws\n'
        + f'pairs ::= {fixed_array("pair", max(0, n - 1))}\n'
        + f'lines ::= {fixed_array("line", line_count)}\n'
        + r'''
pair ::= "[" ws boolean "," ws boolean "," ws string "]" ws
line ::= "[" ws quotes "," ws strings "," ws strings "," ws string "]" ws
boolean ::= ("true" | "false") ws
quotes ::= "[" ws (quote ("," ws quote)*)? "]" ws
quote ::= "\"" "Q" [1-9] [0-9]{0,2} "\"" ws
strings ::= "[" ws (string ("," ws string)*)? "]" ws
string ::= "\"" ([^"\\\x00-\x1F] | "\\" (["\\/bfnrt] | "u" [a-fA-F0-9]{4}))* "\"" ws
ws ::= [ \t\r\n]{0,2}
'''
    )


def expand_checklist(value, card):
    answer_ids = [f"A{i}" for i in range(1, len(card["answer"]) + 1)]
    warning_ids = [f"W{i}" for i in range(1, len(card.get("warnings", [])) + 1)]
    pair_ids = [f"{first}>{second}" for first, second in zip(answer_ids, answer_ids[1:])]
    line_ids = answer_ids + warning_ids
    pair_fields = ("harmful_if_reversed", "reversed", "reason")
    line_fields = ("quotes", "missing_conditions", "missing_warnings", "reason")
    if not isinstance(value, list) or len(value) != 3:
        raise ValueError("model needs three checklist slots")
    pairs, lines, unmapped = value
    if not isinstance(pairs, list) or len(pairs) != len(pair_ids):
        raise ValueError("model checklist omitted adjacent pairs")
    if not isinstance(lines, list) or len(lines) != len(line_ids):
        raise ValueError("model checklist omitted card lines")
    return {
        "pairs": {label: dict(zip(pair_fields, values, strict=True))
                  for label, values in zip(pair_ids, pairs)},
        "lines": {label: dict(zip(line_fields, values, strict=True))
                  for label, values in zip(line_ids, lines)},
        "unmapped_warnings": unmapped,
    }


def decode_response(response):
    start = response.find("[")
    if start < 0:
        raise ValueError("model returned no JSON")
    decoder = json.JSONDecoder(object_pairs_hook=pipeline.unique_keys,
                               parse_constant=pipeline.reject_constant)
    data, _ = decoder.raw_decode(response[start:])
    return data


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--family", required=True, choices=("qwen", "gemma", "mistral", "phi"))
    parser.add_argument("--limit", type=int)
    parser.add_argument("--gpu-layers", type=int, default=99,
                        help="layers on the GPU (default all); recorded in every receipt's arguments")
    parser.add_argument("--tokens-per-second", type=int, default=GENERATED_TOKENS_PER_SECOND,
                        help="generation speed assumed for the timeout budget (slower for partly-CPU models)")
    parser.add_argument("--timeout", type=int, default=210,
                        help="Base timeout before the per-checklist generation allowance")
    args = parser.parse_args(argv)
    if (args.timeout <= 0 or args.gpu_layers < 0 or args.tokens_per_second <= 0
            or (args.limit is not None and args.limit <= 0)):
        parser.error("timeout and limit must be positive")
    output = pipeline.protect_output(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    packet = pipeline.json_object((args.packet / "packet-index.txt").read_bytes())
    fixture_names = sorted(packet["files"])
    if args.limit is not None:
        fixture_names = fixture_names[:args.limit]
    prompt = PROMPT.read_text(encoding="utf-8")
    shared_settings = {
        "model": args.model.name, "family": args.family,
        "prompt_sha256": hostile_review.text_sha256(PROMPT),
        "runner_sha256": hostile_review.text_sha256(Path(__file__)),
        "packet_sha256": pipeline.tracked_digest(
            (args.packet / "packet-index.txt").read_bytes()),
    }
    valid = attempts = 0
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".hostile-review-") as temporary:
        prompt_file = Path(temporary) / "prompt.txt"
        grammar_file = Path(temporary) / "checklist.gbnf"
        for name in fixture_names:
            raw = (args.packet / name).read_bytes()
            if pipeline.tracked_digest(raw) != packet["files"][name]:
                raise ValueError(f"Fixture changed: {name}")
            card = pipeline.json_object(raw)
            drafter = card.get("drafted_by", "")
            if args.family in pipeline.families(drafter):
                continue
            output_tokens, timeout = review_budget(card, args.timeout, args.tokens_per_second)
            arguments = (*model_arguments(args.gpu_layers), "-n", str(output_tokens))
            settings = {**shared_settings, "arguments": list(arguments), "timeout_seconds": timeout}
            path = output / name
            if path.exists():
                existing = pipeline.json_object(path.read_bytes())
                if existing.get("settings") != settings:
                    raise ValueError(f"Existing review has different settings: {name}")
                continue
            attempts += 1
            content = prompt + "\nInput JSON:\n" + review_input(card)
            prompt_file.write_text(model_prompt(args.family, args.model.name, content), encoding="utf-8")
            grammar_file.write_text(grammar_for(card), encoding="utf-8")
            start = time.monotonic()
            error = None
            response = ""
            checklist = None
            findings = None
            try:
                process = subprocess.run([str(args.engine.resolve()), "-m", str(args.model.resolve()),
                                          "-f", str(prompt_file), "--grammar-file", str(grammar_file), *arguments],
                                         input=b"", capture_output=True, timeout=timeout, check=False,
                                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                response = process.stdout.decode("utf-8", errors="replace")
                if process.returncode:
                    tail = process.stderr.decode("utf-8", errors="replace").splitlines()[-8:]
                    raise ValueError(f"offline model exited {process.returncode}: {' '.join(tail)}")
                checklist = expand_checklist(decode_response(response), card)
                findings = hostile_review.checklist_findings(checklist, card)
                valid += 1
            except (OSError, TypeError, ValueError, subprocess.TimeoutExpired) as exc:
                error = str(exc)
            pipeline.write_json(path, {"settings": settings, "fixture_sha256": packet["files"][name],
                                       "checklist": checklist, "findings": findings, "error": error,
                                       "raw_response": response})
            print(f"{name}: {'valid' if error is None else 'failed'} in "
                  f"{time.monotonic() - start:.1f}s", flush=True)
    print(f"{valid} valid checklists from {attempts} new attempts", flush=True)
    return 0 if attempts == valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
