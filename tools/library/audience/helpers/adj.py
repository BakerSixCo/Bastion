"""Append adjudications: each argument is KEY|audience|page|quote|note  (or KEY|unknown|||note); optional
evidence file after a 6th bar: KEY|audience|page|quote|note|sibling phone file. Each quote is checked on its page
now (the same check merge applies), and a line that fails is not written. A leading "!" (e.g. "!D0040|...")
replaces an earlier adjudication of that document (series evidence found later)."""
import json, sys
from pathlib import Path
M = Path(__import__("os").environ.get("BASTION_DATA") or Path(__file__).resolve().parents[4])  # checkout with tools/kit + out/
W = Path(sys.argv[1])
import os
os.environ["BASTION_DATA"] = str(M)
sys.path.insert(0, str(W / "tools" / "library" / "audience"))
import audience as au
sys.stdout.reconfigure(encoding="utf-8")
data = au.load_packets()
path = au.OUT / "adjudicated.jsonl"
done = au.adjudications(data)
lines = []
replace = set()
for spec in sys.argv[2:]:
    override = spec.startswith("^")  # overrule an agreement the packet fault left uninformed
    spec = spec.lstrip("^")
    again = spec.startswith("!")
    parts = spec.lstrip("!").split("|")
    key, value, page, quote, note = (parts + [""] * 5)[:5]
    sib = parts[5] if len(parts) > 5 else ""
    doc = data["docs"][key]
    if key in done and not again:
        print(f"{key}: already adjudicated, skipped")
        continue
    r = {"doc": key, "audience": value}
    if value != "unknown":
        src = au.sibling_path(data, sib) if sib else None
        text = au.verify(doc, quote, int(page), src)
        if text is None:
            print(f"{key}: QUOTE NOT ON PAGE {page}: {quote!r}")
            continue
        r.update(quote=quote, page=int(page))
        if sib:
            r["file"] = sib
    if note:
        r["note"] = note
    if override:
        r["override"] = True
    if again:
        replace.add(key)
    lines.append(json.dumps(r, ensure_ascii=False))
    print(f"{key}: {value} ok" + (" (replaces the earlier decision)" if again else ""))
old = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
kept = [x for x in old if x.strip() and json.loads(x)["doc"] not in replace]
path.write_text("".join(x + "\n" for x in kept + lines), encoding="utf-8")
print(f"{len(lines)} written; {len(kept) + len(lines)} adjudicated in all")
