"""Computes EmbeddingGemma 2 vectors with Google's LiteRT-LM runtime (the app's version, 0.19.1), from the same
.litertlm file the phone would load, for the texts guide_dense.py lists. Runs in its own venv (no torch):

    tools/.venv-litert/Scripts/python -I tools/knowledge/embed-test/litert_embed.py tools/knowledge/embed-test/out/vectors-embeddinggemma-2.todo.json

The model file is read from the PC's model folder (BASTION_MODELS, default ~/.cache/bastion-models); it is never
downloaded here. Vectors are L2-normalised by the engine and added to out/vectors-embeddinggemma-2.json.
"""
import json
import os
import sys
import time
from pathlib import Path

import litert_lm

FILE = "embeddinggemma-2-740m/embeddinggemma-2-740m.litertlm"
SHA256 = "e7a8a2204b91e0f96e92960e84a09a89212e1633dcb7575a9bf3378b4df77f4c"


def main(todo):
    root = Path(os.environ.get("BASTION_MODELS", Path.home() / ".cache" / "bastion-models"))
    model = root / FILE
    import hashlib
    h = hashlib.sha256()
    with open(model, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    if h.hexdigest() != SHA256:
        sys.exit(f"{model}: SHA-256 {h.hexdigest()} is not the pinned {SHA256}")
    texts = json.loads(Path(todo).read_text(encoding="utf-8"))
    out = Path(todo).with_name(Path(todo).name.replace(".todo.json", ".json"))
    vectors = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    engine = litert_lm.EmbeddingEngine(str(model), backend=litert_lm.Backend.CPU())
    options = litert_lm.EmbeddingOptions(normalize=True)
    start = time.time()
    for n, t in enumerate(texts, 1):
        if t not in vectors:
            vectors[t] = [round(x, 6) for x in engine.compute_embedding(t, options).embedding]
        if n % 100 == 0:
            print(f"  {n}/{len(texts)} ({time.time() - start:.0f} s)", file=sys.stderr)
    out.write_text(json.dumps(vectors), encoding="utf-8")
    print(f"{len(texts)} texts, {time.time() - start:.0f} s; {len(vectors)} vectors in {out}")


if __name__ == "__main__":
    main(sys.argv[1])
