"""Computes Qwen3-Embedding-8B vectors with llama.cpp (the official Windows CPU build, b13083) from Qwen's own GGUF file,
for the texts guide_dense.py lists. PC-side only: llama.cpp's server listens on 127.0.0.1 for this script and is
stopped at the end. Any Python 3 runs it (standard library only):

    python -I tools/knowledge/embed-test/gguf_embed.py tools/knowledge/embed-test/out/vectors-qwen3-embedding-8b.todo.json

Files are read from the PC's model folder (BASTION_MODELS, default ~/.cache/bastion-models) and checked against their
pinned SHA-256; nothing is downloaded here. Last-token pooling (the model card); the script checks that the server adds
the end-of-text token the pooling needs, and adds it itself if not. Vectors are L2-normalised here and added to
out/vectors-qwen3-embedding-8b.json.
"""
import hashlib
import json
import math
import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

MODEL = "qwen3-embedding-8b/Qwen3-Embedding-8B-Q4_K_M.gguf"
MODEL_SHA256 = "3fcd3febec8b3fd64435204db75bf0dd73b91e8d0661e0331acfe7e7c3120b85"
SERVER = "llama.cpp/b13083/bin/llama-server.exe"
ZIP = "llama.cpp/b13083/llama-b13083-bin-win-cpu-x64.zip"
ZIP_SHA256 = "0401bb6f108bbeec905d55883cf9406cf2407edbb7220ed6f8f74811388b304c"
EOS = "<|endoftext|>"
THREADS = int(os.environ.get("GGUF_THREADS", "4"))     # leave cores to the library conversion
BATCH = 16


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 22), b""):
            h.update(block)
    return h.hexdigest()


def post(port, path, body, timeout=600):
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main(todo):
    root = Path(os.environ.get("BASTION_MODELS", Path.home() / ".cache" / "bastion-models"))
    for path, pinned in ((root / MODEL, MODEL_SHA256), (root / ZIP, ZIP_SHA256)):
        if sha256(path) != pinned:
            sys.exit(f"{path}: SHA-256 is not the pinned {pinned}")
    texts = json.loads(Path(todo).read_text(encoding="utf-8"))
    out = Path(todo).with_name(Path(todo).name.replace(".todo.json", ".json"))
    vectors = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    port = free_port()
    log = open(out.with_suffix(".server.log"), "w", encoding="utf-8")
    server = subprocess.Popen([str(root / SERVER), "-m", str(root / MODEL), "--host", "127.0.0.1", "--port", str(port),
                               "--embedding", "--pooling", "last", "-c", "4096", "-b", "4096", "-ub", "4096",
                               "-t", str(THREADS), "--parallel", "1"], stdout=log, stderr=subprocess.STDOUT)
    try:
        for _ in range(600):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=5) as r:
                    if json.loads(r.read()).get("status") == "ok":
                        break
            except OSError:
                pass
            if server.poll() is not None:
                sys.exit(f"llama-server exited ({server.returncode}); see {log.name}")
            time.sleep(1)
        else:
            sys.exit("llama-server did not become ready in 10 minutes")
        # Does the server add the end-of-text token? Tokenize with special tokens and look at the last one.
        toks = post(port, "/tokenize", {"content": "hello", "add_special": True, "with_pieces": True})["tokens"]
        last = toks[-1]["piece"] if isinstance(toks[-1], dict) else None
        append = last != EOS
        print(f"server adds {EOS}: {not append} (last piece {last!r}); threads {THREADS}", file=sys.stderr)
        if append:
            probe = post(port, "/tokenize", {"content": "hello" + EOS, "add_special": True, "parse_special": True,
                                             "with_pieces": True})["tokens"]
            if probe[-1]["piece"] != EOS:
                sys.exit(f"cannot add {EOS} as one token: {probe[-3:]}")
        todo_texts = [t for t in texts if t not in vectors]
        start = time.time()
        for i in range(0, len(todo_texts), BATCH):
            part = todo_texts[i:i + BATCH]
            data = post(port, "/v1/embeddings", {"input": [t + EOS if append else t for t in part]})["data"]
            for t, d in zip(part, sorted(data, key=lambda d: d["index"])):
                v = d["embedding"]
                n = math.sqrt(sum(x * x for x in v)) or 1.0
                vectors[t] = [round(x / n, 6) for x in v]
            done = i + len(part)
            if done % 160 < BATCH or done == len(todo_texts):
                rate = (time.time() - start) / done
                print(f"  {done}/{len(todo_texts)} ({time.time() - start:.0f} s, ~{rate * (len(todo_texts) - done) / 60:.0f}"
                      " min left)", file=sys.stderr)
                out.write_text(json.dumps(vectors), encoding="utf-8")       # a restart resumes from here
        out.write_text(json.dumps(vectors), encoding="utf-8")
        print(f"{len(texts)} texts, {time.time() - start:.0f} s; {len(vectors)} vectors in {out}")
    finally:
        server.terminate()
        server.wait(30)
        log.close()


if __name__ == "__main__":
    main(sys.argv[1])
