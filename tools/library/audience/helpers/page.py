"""Adjudication aid: print file page N of a packet document (or grep a pattern over pages 1..L)."""
import json, re, subprocess, sys
from pathlib import Path
M = Path(__import__("os").environ.get("BASTION_DATA") or Path(__file__).resolve().parents[4])  # checkout with tools/kit + out/
pk = json.loads((M / "tools/library/out/audience/packets.json").read_text(encoding="utf-8"))["docs"]
key, arg = sys.argv[1], sys.argv[2]
path = M / "tools/kit" / pk[key]["pc"]
width = int(sys.argv[3]) if len(sys.argv) > 3 else 2500
sys.stdout.reconfigure(encoding="utf-8")
if path.suffix.lower() != ".pdf":
    text = " ".join(path.read_text(encoding="utf-8", errors="replace").split())
    pages = [text]
else:
    last = int(arg) if arg.isdigit() else 60
    out = subprocess.run(["pdftotext", "-q", "-enc", "UTF-8", "-f", "1", "-l", str(last), str(path), "-"],
                         capture_output=True).stdout.decode("utf-8", "replace")
    pages = [" ".join(p.split()) for p in out.split("\f")]
print(pk[key]["file"])
if arg.isdigit():
    print(f"[p{arg}] {pages[int(arg) - 1][:width]}")
else:
    for n, t in enumerate(pages, 1):
        for m in re.finditer(arg, t, re.I):
            print(f"[p{n}] ...{t[max(0, m.start() - 250):m.end() + 250]}...")
