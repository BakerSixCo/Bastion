"""Writes source-card asks with the local model on the NPU (task asks-1); run by the NPU queue (run_queue.py).

    tools\\.venv-npu\\Scripts\\python -I tools/npu/write_asks.py --input <prompts.jsonl> --out <raw.jsonl>

The prompts come from tools/knowledge/source-pilot/asks.py export: one per card, holding only the card's title path
and text. This script only generates; asks.py check applies the code checks and writes the tracked asks file. It
resumes per card (a card whose card hash and prompt hash are already in --out is skipped), so a stopped run loses at
most the card in progress. Standard library plus openvino_genai only (it runs under -I).
"""
import argparse
import json
from pathlib import Path
import re
import sys
import time

MODEL = Path("tools") / "npu" / "models" / "Qwen3-8B-int4-cw-ov"     # relative to the repository root (the cwd)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--model", type=Path, default=MODEL)
    ap.add_argument("--device", default="NPU")
    ap.add_argument("--max-new-tokens", type=int, default=240)
    ap.add_argument("--limit", type=int, default=0, help="stop after this many new cards (0: all)")
    a = ap.parse_args(argv)
    todo = [json.loads(line) for line in a.input.read_text(encoding="utf-8").splitlines() if line.strip()]
    done = set()
    if a.out.is_file():
        for line in a.out.read_text(encoding="utf-8").splitlines():
            if line.strip():
                record = json.loads(line)
                done.add((record["card"], record["cardSha256"], record["promptSha256"]))
    todo = [r for r in todo if (r["card"], r["cardSha256"], r["promptSha256"]) not in done]
    print(f"{len(done)} cards done, {len(todo)} to write", flush=True)
    if not todo:
        return 0
    import openvino_genai as ov_genai
    cfg = {"MAX_PROMPT_LEN": 4096, "MIN_RESPONSE_LEN": 64} if a.device == "NPU" else {}
    pipe = ov_genai.LLMPipeline(str(a.model), a.device, **cfg)
    gen = ov_genai.GenerationConfig()
    gen.max_new_tokens = a.max_new_tokens
    gen.do_sample = False
    a.out.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with a.out.open("a", encoding="utf-8", newline="\n") as out:
        for n, record in enumerate(todo, 1):
            raw = str(pipe.generate(record["prompt"] + " /no_think", gen))
            raw = re.sub(r"<think>.*?</think>", "", raw, flags=re.S).strip()
            out.write(json.dumps({"card": record["card"], "cardSha256": record["cardSha256"],
                                  "promptSha256": record["promptSha256"], "model": a.model.name,
                                  "device": a.device, "maxNewTokens": a.max_new_tokens, "raw": raw},
                                 ensure_ascii=False) + "\n")
            out.flush()
            if n % 10 == 0 or n == len(todo):
                print(f"{n}/{len(todo)} cards | {(time.time() - t0) / n:.1f} s/card", flush=True)
            if a.limit and n >= a.limit:
                break
    return 0


if __name__ == "__main__":
    sys.exit(main())
