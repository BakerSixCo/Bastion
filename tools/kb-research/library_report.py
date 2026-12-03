"""Library rebuild step 3: where every source stands (kb-research).

Reads the review list, the downloads (library/manifest.json), the file finder (library/resolved.json) and the
reviewed corrections (library/overrides.json); writes library/status.json with one state per source:

  downloaded        its files are on the PC, open, and show the expected edition
  downloaded-check  on the PC, but the edition was not found in the pages read, or the size is far from the estimate
  zim               a Kiwix ZIM (sized and fetched separately)
  web-capture       a web page or site, not a file: to be captured (zimit) on the PC
  browser           the site refuses scripts or failed: fetched in the built-in browser
  find-file         a landing page where no single file is clearly the source's own: chosen by a person
  other-format      an app, a data set or another format handled by hand
  dropped           not downloaded, with the reason (outdated edition, licence, withdrawn by the issuer)

    python tools/kb-research/library_report.py
"""
import json, re, sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIB = ROOT / "docs" / "kb-research" / "library"


def load(p, default):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    rows = json.loads((ROOT / "docs" / "kb-research" / "review" / "sources.json").read_text(encoding="utf-8"))
    man = load(LIB / "manifest.json", {"files": [], "duplicates": {}})
    res = {r["id"]: r for r in load(LIB / "resolved.json", {"sources": []})["sources"]}
    over = load(LIB / "overrides.json", {"sources": {}})["sources"]
    files = defaultdict(list)
    for f in man["files"]:
        files[f["id"]].append(f)
    for dup, base in man.get("duplicates", {}).items():
        files.setdefault(dup, files.get(base, []))
    out = {}
    for x in rows:
        i, fmt = x["id"], (x.get("fmt") or "").lower()
        fs = files.get(i, [])
        ok = [f for f in fs if f["status"] == "ok"]
        why = ""
        if "drop" in over.get(i, {}):
            st, why = "dropped", over[i]["drop"]
        elif "fails the 'latest only' rule" in (x.get("why") or "").lower():
            st, why = "dropped", "not the latest edition (kept in the review for the owner)"
        elif "zim" in fmt:
            st = "zim"
        elif ok:
            st = "downloaded"
            eds = {f.get("edCheck") for f in ok}
            got = sum(f.get("bytes") or 0 for f in ok) / 1e6
            ratio = got / x["mb"] if x.get("mb") else 1
            if "match" not in eds and eds != {"data-file"}:
                st, why = "downloaded-check", "edition not found in the pages read"
            if not 0.25 <= ratio <= 6:
                st, why = "downloaded-check", (why + "; " if why else "") + f"{got:.1f} MB against about {x['mb']} MB"
        elif fs:
            st, why = "browser", "; ".join(sorted({f["status"] + ": " + (f.get("detail") or "")[:60] for f in fs}))
        elif x.get("ln") in ("blocked", "server error", "error", "gone", "unchecked"):
            st, why = "browser", "link check: " + x["ln"]
        elif "pdf" in fmt or fmt.startswith(("epub", "zip", "csv", "7z", "tar")):
            r = res.get(i)
            st = "find-file"
            why = (r["status"] + (": " + r.get("detail", "") if r.get("detail") else "")) if r else "not looked at"
            if r and r["status"] == "page-error":
                st = "browser"
        elif re.search(r"html|web|page|site", fmt):
            st = "web-capture"
        else:
            st = "other-format"
        out[i] = {"state": st, "title": x["ti"][:120], "why": why}
    summary = Counter(v["state"] for v in out.values())
    by = defaultdict(list)
    for i, v in sorted(out.items()):
        by[v["state"]].append({"id": i, **{k: v[k] for k in ("title", "why") if v[k]}})
    (LIB / "status.json").write_text(json.dumps({"updated": date.today().isoformat(), "summary": dict(summary),
                                                 "bytes": man.get("bytes"), "states": by},
                                                indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(dict(summary.most_common()))


if __name__ == "__main__":
    main()
