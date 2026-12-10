"""Builds the phone's files for the Guides "revised" search (guide-challenge-4's primary, passed 12-09:
guide_tags.revised_candidate, i.e. Search(keep=False).half().revised("tags")): the tag search's vectors asset and the
golden cases for the phone's parity tests. The names-only hybrid's own asset (guides-vectors.bin) is guide_hybrid_build.py's
and is not touched here.

    tools/.venv-litert/Scripts/python -I tools/knowledge/source-pilot/guide_tags_build.py

guides-tags-vectors.bin, little-endian: b"BGV2", int32 dim, int32 pages, int32 rows; per page an int16 byte length and
its UTF-8 id; per row an int32 page index (-1 for a hidden "not covered" entry), an int8 kind (0 name, 1 tag,
2 situation, 3 not covered), an int16 byte length and the UTF-8 text, then dim float16 values (unit length before
rounding).

The golden cases are unsealed questions only (the tuning questions, their paraphrases, guides_build.py's typed checks,
the unsealed pilot and the Gemini dev set); nothing under .sealed/ is read. Each case's listed pages and unknown words
are revised_candidate()'s; the parts (the hybrid's and the tag search's scores and lists) let the JVM test re-rank
every case exactly.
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
import guide_hybrid  # noqa: E402
import guide_tags as g  # noqa: E402
import guide_test as gt  # noqa: E402
from guide_hybrid import DOC, MODEL_FILE, MODEL_SHA256, QUERY  # noqa: E402

ROOT = HERE.parents[2]
ASSETS = ROOT / "android" / "app" / "src" / "main" / "assets" / "knowledge"
ASSET = ASSETS / "guides-tags-vectors.bin"
HYBRID_ASSET = ASSETS / "guides-vectors.bin"      # guide_hybrid_build.py's; checked, never written here
GOLDEN = ROOT / "android" / "app" / "src" / "androidTest" / "assets" / "guides-revised-golden.json"   # read by the JVM test too
DEV = HERE.parent / "guide-tags" / "dev-gemini.jsonl"
KIND = {"name": 0, "tag": 1, "situation": 2}
PARITY = ("Phone parity (set before the phone is run): every case lists the PC's pages in the PC's order and names the "
          "PC's unknown words, with no exception; for the cases with a PC query vector, the phone's query vector has "
          "cosine >= 0.999 with it.")


def write_asset(s):
    pages = gt.pages_with_names()
    dim = s.M.shape[1]
    rows = [(int(s.page[r]), KIND[s.kind[r]], s.row_text[r], s.M[r]) for r in range(len(s.kind))]
    rows += [(-1, 3, t, s.D[r]) for r, t in enumerate(s.decoy_text)]
    out = bytearray(b"BGV2") + struct.pack("<iii", dim, len(pages), len(rows))
    for p in pages:
        b = p["id"].encode("utf-8")
        out += struct.pack("<h", len(b)) + b
    for page, kind, text, vec in rows:
        b = text.encode("utf-8")
        out += struct.pack("<ibh", page, kind, len(b)) + b + np.asarray(vec, dtype="<f2").tobytes()
    ASSET.write_bytes(bytes(out))
    return len(rows), dim


def build():
    import guides_build
    import measure
    import questions
    s = g.Search().half()                      # the parts, on the same float16 vectors
    n_rows, dim = write_asset(s)
    revised = g.revised_candidate()            # the frozen primary itself gives every case's pages and unknown words
    same = s.revised("tags")
    tags, hyb = s.final(), s.shipped()
    ids = list(s.ids)

    asked = [i["question"] for i in measure.load(questions.TUNING)]
    asked += [i["question"] for i in measure.load(HERE / "paraphrases-tuning.jsonl")] + guides_build.EXTRA
    asked += [json.loads(x)["question"] for x in (HERE / "guide-challenge-pilot.jsonl").read_text(encoding="utf-8").splitlines() if x]
    asked += [json.loads(x)["q"] for x in DEV.read_text(encoding="utf-8").splitlines() if x.strip()]
    asked = list(dict.fromkeys(asked))
    per, df = s.tag_terms()
    cases = []
    for n, q in enumerate(asked):
        listed, unknown = revised(q)
        assert (listed, unknown) == same(q), q
        x = s.features(q)
        ranked, t_unknown = tags(q)
        h_listed, h_unknown = hyb(q)
        assert unknown == h_unknown and (listed == [] if not h_listed else listed), q
        best, rare, _ = s.hybrid.scores(q)
        terms = set(g.guide_v2.terms_of(q))
        w = {t: (math.log((s.n + 1) / (df[t] + 0.5)) if 0 < df[t] <= g.FINAL["common"] * s.n else 0.0) for t in terms}
        tag = {ids[i]: sum(w[t] for t in sorted(terms & per[i])) for i in range(s.n) if terms & per[i]}
        case = {"q": q, "pages": listed, "unknown": unknown,
                "hybrid": {"pages": h_listed, "rare": sorted(rare), "best": [float(v) for v in best]},
                "tags": {"pages": ranked, "unknown": t_unknown, "terms": sorted(terms), "tag": tag,
                         "decoy": float(x["decoy"]), "all": [float(v) for v in x["all"]]}}   # full precision: exact re-rank
        if n % 10 == 0:
            case["vector"] = s.embed(QUERY + q)
        cases.append(case)
    s.embed.save()
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()   # noqa: E731
    doc = {"about": "guide_tags_build.py: guide-challenge-4's primary, guide_tags.revised_candidate (the names-only "
                    "hybrid decides whether anything is listed and names the unknown words; the tag search at "
                    "guide_tags.FINAL on float16 vectors orders the pages, then the hybrid's own pages; first 5), on the "
                    "tuning questions, their paraphrases, guides_build.py's typed checks, the unsealed pilot and the "
                    "Gemini dev set; the phone must list the same pages", "parity": PARITY,
           "model": {"file": MODEL_FILE.split("/")[-1], "sha256": MODEL_SHA256, "runtime": "LiteRT-LM 0.19.1, CPU"},
           "query": QUERY, "doc": DOC, "order": "tags", "final": g.FINAL, "high": guide_hybrid.HIGH,
           "low": guide_hybrid.LOW, "limit": gt.LIMIT,
           "vectors": {"tags": {"file": ASSET.name, "sha256": sha(ASSET), "rows": n_rows, "dim": dim, "pages": s.n},
                       "hybrid": {"file": HYBRID_ASSET.name, "sha256": sha(HYBRID_ASSET), "rows": len(s.hybrid.rows)}},
           "pageTerms": {ids[i]: sorted(per[i]) for i in range(s.n)},
           "cases": cases}
    GOLDEN.write_text(json.dumps(doc, ensure_ascii=False) + chr(10), encoding="utf-8", newline=chr(10))
    listed = sum(bool(c["pages"]) for c in cases)
    print(f"{n_rows} rows ({len(s.decoy_text)} not covered) of {s.n} pages -> {ASSET.name} ({ASSET.stat().st_size // 1024} KB); "
          f"{len(cases)} cases ({listed} list a page) -> {GOLDEN.name} ({GOLDEN.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(build())
