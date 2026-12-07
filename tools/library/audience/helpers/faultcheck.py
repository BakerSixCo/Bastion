"""Agreed documents whose packet dropped a stated reader: show the agreed value, quote and the dropped statement."""
import json, os, sys
from pathlib import Path
M = Path(__import__("os").environ.get("BASTION_DATA") or Path(__file__).resolve().parents[4])  # checkout with tools/kit + out/
os.environ["BASTION_DATA"] = str(M)
sys.path.insert(0, str(Path(sys.argv[1]) / "tools" / "library" / "audience"))
import audience as au
sys.stdout.reconfigure(encoding="utf-8")
seen = set(sys.argv[2:])
data = au.load_packets()
rows = json.loads((au.OUT / "compare.json").read_text(encoding="utf-8"))["rows"]
adj = au.adjudications(data)
n = 0
for key, r in sorted(rows.items()):
    doc = data["docs"][key]
    if r["how"] != "agreed" or doc["calibration"] or key in seen or adj.get(key, {}).get("override"):
        continue
    missed = au.dropped(doc)
    if missed:
        n += 1
        print(f"=== {key} agreed {r['audience']} p{r['page']} {r['quote'][:150]!r} | {doc['file'][:90]}")
        for m in missed:
            print("   " + m[:600])
print(n, "agreed documents with a dropped statement")
