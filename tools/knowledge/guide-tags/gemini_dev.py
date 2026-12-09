"""Gemini (agy, gemini-4-carbon-high) writes a development set of everyday situations for the Guides tags work.
It sees only pages.txt (page ids, titles, topic names, section headings), never the tags or page text."""
import json, subprocess, sys
from pathlib import Path

home = Path.home()
agy = home / "AppData/Local/Microsoft/WinGet/Packages/Google.AntigravityCLI_Microsoft.Winget.Source_8wekyb3d8bbwe/agy.exe"
work = home / ".bastion-gemini" / "agy-work" / "guide-dev"
out = Path(sys.argv[1])

prompt = """Read the file pages.txt in the current folder. It lists 57 official first-aid and outdoor-safety guide pages
(id, title, topic names, section headings) in an offline phone app for people outdoors or in a disaster.

Write a test set of search inputs, as JSON Lines (one JSON object per line, nothing else in your reply):

1. For EVERY one of the 57 pages, 6 inputs from a worried person with no training who needs that page right now:
   3 with "shape": "typed" (2 to 8 words, as typed fast into a phone search box) and 3 with "shape": "spoken" (one
   sentence said aloud to the phone). Use everyday words. Describe what happened or what they see; at least half must
   NOT name the medical condition or the page's subject. Do not copy the page's technical words unless such a person
   would really use them. Vary who, where and how it happened. Each line: {"page": "<page id>", "shape": ..., "q": ...}

2. 120 inputs (60 typed, 60 spoken) about emergencies, injuries, illnesses or outdoor problems that NONE of the 57
   pages covers (check every title, topic and heading; if a page plausibly covers it, do not use it). Vary them widely.
   Each line: {"page": "NONE", "shape": ..., "q": ...}

Output only the JSON Lines: 462 lines in total."""

p = subprocess.run([str(agy), "--print", prompt, "--output-format", "json", "--sandbox", "--model", "gemini-4-carbon-high",
                    "--disable-slash-commands", "--print-timeout", "2400s"], cwd=work, capture_output=True, text=True,
                   encoding="utf-8", timeout=2600)
s = p.stdout.find("{")
r, _ = json.JSONDecoder().raw_decode(p.stdout[s:]) if s >= 0 else ({"status": "NO JSON", "error": p.stderr[-800:]}, 0)
if r.get("status") != "SUCCESS":
    print("FAILED", r.get("status"), str(r.get("error"))[:500]); sys.exit(1)
rows, bad = [], 0
for line in (r.get("response") or "").splitlines():
    line = line.strip().strip(",")
    if not line.startswith("{"):
        continue
    try:
        o = json.loads(line)
        if o.get("q") and o.get("page") and o.get("shape") in ("typed", "spoken"):
            rows.append(o)
        else:
            bad += 1
    except json.JSONDecodeError:
        bad += 1
out.write_text("".join(json.dumps(o, ensure_ascii=False) + "\n" for o in rows), encoding="utf-8")
print(len(rows), "rows,", bad, "unreadable;", sum(o["page"] == "NONE" for o in rows), "uncovered")
