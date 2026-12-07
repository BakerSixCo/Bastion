"""QA for documents adjudicated unknown: search their first 30 pages for reader statements the packets may have
missed (pdftotext, as page.py). Prints hits for the adjudicator to read."""
import json, re, subprocess, sys
from pathlib import Path
M = Path(__import__("os").environ.get("BASTION_DATA") or Path(__file__).resolve().parents[4])  # checkout with tools/kit + out/
OUT = M / "tools/library/out/audience"
sys.stdout.reconfigure(encoding="utf-8")
pk = json.loads((OUT / "packets.json").read_text(encoding="utf-8"))["docs"]
adj = [json.loads(x) for x in (OUT / "adjudicated.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
skip = set(sys.argv[1:])
PAT = re.compile(
    r"(?:assist|help|benefit|guide|serve|aid)s? (?:the )?(?:property |building |home|land|private |historic )?owners"
    r"|intended (?:primarily )?(?:for|to (?:help|assist|benefit|guide|serve|provide))"
    r"|(?:is|was) (?:written|prepared|designed|developed) (?:primarily |especially )?(?:for|to help)"
    r"|(?:this|the) (?:book|manual|guide|handbook|publication|bulletin|circular|document|brief|note|report|booklet|"
    r"pamphlet|leaflet|series) is (?:for|addressed to|aimed at|meant for)"
    r"|intended (?:audience|readers?|users?)|target audience|who should (?:read|use)|for use by"
    r"|of (?:special |particular )?(?:interest|value|use) to"
    r"|general reader|guidance of (?:its )?(?:employees|road|the)|briefs ?assist|scope and sequence"
    r"|(?:primarily|especially|mainly) for (?:the )?(?:use|farmers|homeowners|officials|staff|students)", re.I)
NOISE = re.compile(r"not (?:be )?intended to|intended to imply|endorse", re.I)
for r in adj:
    k = r["doc"]
    if r["audience"] != "unknown" or k in skip:
        continue
    path = M / "tools/kit" / pk[k]["pc"]
    if path.suffix.lower() == ".pdf":
        raw = subprocess.run(["pdftotext", "-q", "-enc", "UTF-8", "-f", "1", "-l", "30", str(path), "-"],
                             capture_output=True).stdout.decode("utf-8", "replace")
        pages = [" ".join(p.split()) for p in raw.split("\f")]
    else:
        pages = [" ".join(path.read_text(encoding="utf-8", errors="replace").split())]
    hits = []
    for n, t in enumerate(pages, 1):
        for m in PAT.finditer(t):
            ctx = t[max(0, m.start() - 160):m.end() + 200]
            if NOISE.search(t[max(0, m.start() - 20):m.end() + 60]):
                continue
            hits.append(f"   [p{n}] ...{ctx}...")
    if hits:
        print(f"=== {k} | {pk[k]['file'][:100]}")
        print("\n".join(hits[:4]))
