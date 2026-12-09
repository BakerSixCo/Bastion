"""Builds the phone's meaning-hybrid files from the frozen hybrid (guide_hybrid.py, unchanged since the
guide-challenge-1 freeze): the page-name vectors asset and the golden cases for the phone's parity tests.

    tools/.venv-litert/Scripts/python -I tools/knowledge/source-pilot/guide_hybrid_build.py
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import guide_test as gt  # noqa: E402
from guide_hybrid import DOC, HIGH, LOW, MODEL_FILE, MODEL_SHA256, QUERY, Hybrid  # noqa: E402

ROOT = HERE.parents[2]
ASSET = ROOT / "android" / "app" / "src" / "main" / "assets" / "knowledge" / "guides-vectors.bin"
GOLDEN = ROOT / "android" / "app" / "src" / "androidTest" / "assets" / "guides-hybrid-golden.json"   # read by the JVM test too
PARITY = ("Phone parity (set before the phone is run): for every case the phone lists the PC's pages in the PC's order, "
          "except that a case may differ only where a page's PC score is within 0.005 of a floor, and at most 1% of "
          "cases may differ; for the cases with a PC query vector, the phone's query vector has cosine >= 0.999 with it.")


def build():
    """The phone's page-name vectors (guides-vectors.bin) and the hybrid's golden cases (guides-hybrid-golden.json).

    guides-vectors.bin, little-endian: b"BGV1", int32 dim, int32 pages, int32 rows; per page an int16 byte length and
    its UTF-8 id; per row an int32 page index, an int16 byte length and the UTF-8 name, then dim float32 values."""
    import struct
    import guides_build
    import measure
    import questions
    h = Hybrid()
    pages = gt.pages_with_names()
    names = {p["id"]: sorted(set(p["names"])) for p in pages}
    dim = len(h.rows[0][1])
    out = bytearray(b"BGV1") + struct.pack("<iii", dim, len(pages), len(h.rows))
    for p in pages:
        b = p["id"].encode("utf-8")
        out += struct.pack("<h", len(b)) + b
    k = 0
    for i, p in enumerate(pages):
        for name in names[p["id"]]:
            page, vec = h.rows[k]
            assert page == i
            b = name.encode("utf-8")
            out += struct.pack("<ih", i, len(b)) + b + struct.pack(f"<{dim}f", *vec)
            k += 1
    assert k == len(h.rows)
    ASSET.write_bytes(bytes(out))
    asked = [i["question"] for i in measure.load(questions.TUNING)]
    asked += [i["question"] for i in measure.load(HERE / "paraphrases-tuning.jsonl")] + guides_build.EXTRA
    asked += [json.loads(x)["question"] for x in (HERE / "guide-challenge-pilot.jsonl").read_text(encoding="utf-8").splitlines() if x]
    asked = list(dict.fromkeys(asked))
    cases = []
    for n, q in enumerate(asked):
        best, rare, unknown = h.scores(q)
        listed, _ = h(q)
        top = sorted(range(len(h.ids)), key=lambda i: (-best[i], i))[:8]
        case = {"q": q, "pages": listed, "unknown": unknown, "rare": sorted(rare),
                "top": [[h.ids[i], round(best[i], 6)] for i in top]}
        if n % 10 == 0:
            case["vector"] = h.embed(QUERY + q)
        cases.append(case)
    h.embed.save()
    doc = {"about": "guide_hybrid.py build: the frozen hybrid (guide-challenge-1) on the tuning questions, their "
                    "paraphrases, guides_build.py's typed checks and the unsealed pilot; the phone's hybrid must list "
                    "the same pages", "parity": PARITY,
           "model": {"file": MODEL_FILE.split("/")[-1], "sha256": MODEL_SHA256, "runtime": "LiteRT-LM 0.19.1, CPU"},
           "query": QUERY, "doc": DOC, "high": HIGH, "low": LOW, "limit": gt.LIMIT,
           "vectors": {"file": "guides-vectors.bin", "sha256": hashlib.sha256(ASSET.read_bytes()).hexdigest(),
                       "rows": len(h.rows), "dim": dim},
           "cases": cases}
    GOLDEN.write_text(json.dumps(doc, ensure_ascii=False) + chr(10), encoding="utf-8", newline=chr(10))
    print(f"{len(h.rows)} names of {len(pages)} pages -> {ASSET.name} ({ASSET.stat().st_size // 1024} KB); "
          f"{len(cases)} cases -> {GOLDEN.name} ({GOLDEN.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(build())
