"""Build cards.json for the clinician review page (owner 12-06; card gate acceptance method, clinician census).

Only what the phone shows plus the sources: title, kind, the questions it answers, answer lines, warnings and quotes.
Blind by design: no review notes, status, drafter, reviewer, gate results or conflict notes. Each card carries the
SHA-256 of exactly this content, so every rating is tied to the text that was rated.

    python -I tools/clinician-review/build.py
"""
import hashlib, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CARDS = HERE.parents[1] / "tools" / "knowledge" / "cards"
out = []
for f in sorted(CARDS.glob("*.json")):
    c = json.loads(f.read_text(encoding="utf-8"))
    rec = {"id": c["id"], "title": c["title"], "kind": c["kind"], "asks": c.get("asks", []),
           "answer": c["answer"], "warnings": c.get("warnings", []),
           "quotes": [{"doc": q["doc"], "text": q["text"]} for q in c["quotes"]]}
    rec["hash"] = hashlib.sha256(json.dumps(rec, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]
    out.append(rec)
out.sort(key=lambda r: r["title"].lower())
(HERE / "cards.json").write_text("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in out) + "\n]\n", encoding="utf-8")
print(len(out), "cards,", (HERE / "cards.json").stat().st_size // 1024, "KB")
