"""Fetch the card review results from bakersix.com/bastion/review/results and summarize them (owner 12-06).

The review runs on three sites, one per kind of reviewer (medical, survival, preparedness), each with one shareable
link; the site, its batches and its deliberate test errors live in the private Baker Six site repository
(review/build.py there). The owner key is read from %USERPROFILE%\\.bastion-review\\keys.json (outside git).
Ratings are private reviewer data: they are written to tools/clinician-review/results/ (gitignored) and must never be
committed.

    python -I tools/clinician-review/fetch_results.py [--write-contributors]

With --write-contributors, the names of reviewers who opted in to credit (after a finished batch; trinity 2026-12-06)
replace the reviewer list in CONTRIBUTORS.md, grouped by kind of reviewer, alphabetical. Glance at them before
committing: the review link is shared, so a name could be junk.
"""
import json, os, sys, urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
keys = json.loads((Path(os.environ.get("USERPROFILE", Path.home())) / ".bastion-review" / "keys.json").read_text())
req = urllib.request.Request("https://bakersix.com/bastion/review/results",
                             headers={"Authorization": "Bearer " + keys["owner"], "User-Agent": "bastion-review-fetch"})
with urllib.request.urlopen(req, timeout=30) as r:
    data = json.load(r)

out = HERE / "results"
out.mkdir(exist_ok=True)
stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
(out / f"review-{stamp}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

who = {(x["site"], x["rid"]): x for x in data["reviewers"]}
for site, s in data["sites"].items():
    rows = [a for a in data["assignments"] if a["site"] == site]
    people = {a["rid"] for a in rows}
    print(f"\n== {site}: {len(people)} reviewers, target {s['target']} finished review(s) per batch")
    for b in s["batches"]:
        mine = [a for a in rows if a["batch"] == b["n"]]
        fin = [a for a in mine if a["finished"]]
        seeds = [it for it in b["items"] if it.get("seed")]
        print(f"  batch {b['n']}: {len(b['items'])} cards, ~{b['minutes']} min planned; "
              f"{len(fin)} finished, {len(mine) - len(fin)} in progress; {len(seeds)} test error(s)")
        for a in mine:
            body = a["body"] or {"cards": {}, "ms": {}}
            ratings = Counter(v.get("r") for c in body["cards"].values() for v in c.get("lines", {}).values() if v.get("r"))
            mins = sum(body.get("ms", {}).values()) / 60000
            caught = []
            for it in seeds:
                sd = data["seeds"][it["seed"]]
                r = body["cards"].get(it["id"], {}).get("lines", {}).get(sd["line"], {}).get("r", "")
                caught.append(f"{sd['class']}: {'caught' if r and r != 'ok' else 'missed' if a['finished'] else 'not yet'}")
            p = who.get((site, a["rid"]), {})
            print(f"    {a['rid'][:6]} {p.get('role') or 'role not given'}, {p.get('years') or '?'} yrs; "
                  f"{'finished ' + a['finished'][:16] if a['finished'] else 'last saved ' + a['updated'][:16]}; "
                  f"{len(body['cards'])}/{len(b['items'])} cards touched, {mins:.0f} min on cards; {dict(ratings)}"
                  + (f"; {', '.join(caught)}" if caught else ""))
credits = data.get("credits", [])
print(f"\ncredit: {len(credits)} name(s) opted in", ", ".join(f"{c['name']} ({c['site']})" for c in credits))
if "--write-contributors" in sys.argv:
    heads = {"medical": "Medical cards", "survival": "Survival skills cards", "preparedness": "Emergency preparedness cards"}
    md = lambda n: "".join("\\" + ch if ch in "\\`*_[]<>#|" else ch for ch in n)   # names are shown as plain text
    lines = []
    for site, head in heads.items():
        names = sorted({c["name"] for c in credits if c["site"] == site}, key=str.casefold)
        if names:
            lines.append(f"**{head}:** " + ", ".join(md(n) for n in names) + "  ")
    cf = HERE.parents[1] / "CONTRIBUTORS.md"
    t = cf.read_text(encoding="utf-8")
    a, b = t.index("-->", t.index("<!-- reviewers:start")) + 3, t.index("<!-- reviewers:end -->")
    cf.write_text(t[:a] + "\n" + ("\n".join(lines) or "No reviewers listed yet.") + "\n" + t[b:], encoding="utf-8")
    print("wrote", cf)
print("\nsaved:", out / f"review-{stamp}.json", file=sys.stderr)
