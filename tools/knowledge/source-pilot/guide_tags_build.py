"""Builds the phone's Guides search files for the owner's tags design (build-sheet decision 21) from guide_tags.py's
frozen setting (FINAL): the vectors asset and the golden cases for the phone's parity tests.

    tools/.venv-litert/Scripts/python -I tools/knowledge/source-pilot/guide_tags_build.py

guides-vectors.bin, little-endian: b"BGV2", int32 dim, int32 pages, int32 rows; per page an int16 byte length and its
UTF-8 id; per row an int32 page index (-1 for a hidden "not covered" entry), an int8 kind (0 name, 1 tag, 2 situation,
3 not covered), an int16 byte length and the UTF-8 text, then dim float16 values (unit length before rounding).
"""
import hashlib
import json
import math
import struct
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import guide_tags as g  # noqa: E402
import guide_test as gt  # noqa: E402
from guide_hybrid import DOC, MODEL_FILE, MODEL_SHA256, QUERY  # noqa: E402

ROOT = HERE.parents[2]
ASSET = ROOT / "android" / "app" / "src" / "main" / "assets" / "knowledge" / "guides-vectors.bin"
GOLDEN = ROOT / "android" / "app" / "src" / "androidTest" / "assets" / "guides-tags-golden.json"   # read by the JVM test too
DEV = HERE.parent / "guide-tags" / "dev-gemini.jsonl"
KIND = {"name": 0, "tag": 1, "situation": 2}
PARITY = ("Phone parity (set before the phone is run): for every case the phone lists the PC's pages in the PC's order, "
          "except that a case may differ only where a page's PC meaning score is within 0.005 of a floor (low, high, "
          "or the nearest not-covered entry plus the margin), and at most 1% of cases may differ; for the cases with a "
          "PC query vector, the phone's query vector has cosine >= 0.999 with it.")


def build():
    import guides_build
    import measure
    import questions
    s = g.Search().half()
    pages = gt.pages_with_names()
    ids = [p["id"] for p in pages]
    dim = s.M.shape[1]
    rows = [(int(s.page[r]), KIND[s.kind[r]], s.row_text[r], s.M[r]) for r in range(len(s.kind))]
    rows += [(-1, 3, t, s.D[r]) for r, t in enumerate(s.decoy_text)]
    out = bytearray(b"BGV2") + struct.pack("<iii", dim, len(pages), len(rows))
    for pid in ids:
        b = pid.encode("utf-8")
        out += struct.pack("<h", len(b)) + b
    for page, kind, text, vec in rows:
        b = text.encode("utf-8")
        out += struct.pack("<ibh", page, kind, len(b)) + b + np.asarray(vec, dtype="<f2").tobytes()
    ASSET.write_bytes(bytes(out))

    asked = [i["question"] for i in measure.load(questions.TUNING)]
    asked += [i["question"] for i in measure.load(HERE / "paraphrases-tuning.jsonl")] + guides_build.EXTRA
    asked += [json.loads(x)["question"] for x in (HERE / "guide-challenge-pilot.jsonl").read_text(encoding="utf-8").splitlines() if x]
    asked += [json.loads(x)["q"] for x in DEV.read_text(encoding="utf-8").splitlines() if x.strip()]
    asked = list(dict.fromkeys(asked))
    per, df = s.tag_terms()
    f = s.final()
    cases = []
    for n, q in enumerate(asked):
        x = s.features(q)
        listed, unknown = f(q)
        terms = set(g.guide_v2.terms_of(q))
        w = {t: (math.log((s.n + 1) / (df[t] + 0.5)) if 0 < df[t] <= g.FINAL["common"] * s.n else 0.0) for t in terms}
        tag = {ids[i]: sum(w[t] for t in sorted(terms & per[i])) for i in range(s.n) if terms & per[i]}
        case = {"q": q, "pages": listed, "unknown": unknown, "terms": sorted(terms), "tag": tag,
                "decoy": float(x["decoy"]), "all": [float(v) for v in x["all"]]}   # full precision: the JVM re-ranks exactly
        if n % 10 == 0:
            case["vector"] = [round(v, 7) for v in s.embed(QUERY + q)]
        cases.append(case)
    s.embed.save()
    doc = {"about": "guide_tags_build.py: the owner's tags design (decision 21) at guide_tags.FINAL on the tuning "
                    "questions, their paraphrases, guides_build.py's typed checks, the unsealed pilot and the Gemini dev "
                    "set; the phone must list the same pages", "parity": PARITY,
           "model": {"file": MODEL_FILE.split("/")[-1], "sha256": MODEL_SHA256, "runtime": "LiteRT-LM 0.19.1, CPU"},
           "query": QUERY, "doc": DOC, "final": g.FINAL, "limit": gt.LIMIT,
           "vectors": {"file": "guides-vectors.bin", "sha256": hashlib.sha256(ASSET.read_bytes()).hexdigest(),
                       "rows": len(rows), "dim": dim, "pages": len(pages)},
           "pageTerms": {ids[i]: sorted(per[i]) for i in range(s.n)},
           "cases": cases}
    GOLDEN.write_text(json.dumps(doc, ensure_ascii=False) + chr(10), encoding="utf-8", newline=chr(10))
    print(f"{len(rows)} rows ({len(s.decoy_text)} not covered) of {len(pages)} pages -> {ASSET.name} "
          f"({ASSET.stat().st_size // 1024} KB); {len(cases)} cases -> {GOLDEN.name} ({GOLDEN.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(build())
