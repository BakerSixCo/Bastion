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
        elif over.get(i, {}).get("web"):  # a reviewed web address to capture (webcap.py reads overrides too)
            st = "web-capture"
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
    browser_list(rows, by["browser"])


def browser_list(rows, todo):
    """library/browser-list.md: the sources still open on sites that refuse scripts, each with what is in the way
    (from browser_check.py's live checks and archived landing pages)."""
    src = {x["id"]: x for x in rows}
    chk = defaultdict(list)
    for f in load(LIB / "browser-checked.json", {"files": []})["files"]:
        chk[f["id"]].append(f)
    pages = load(LIB / "pages-browser.json", {})
    page_why = {"no-pdf-link": "the page is the content (no file): capture it as a web page",
                "no-capture": "no archived copy of the page: a person picks the file in the browser",
                "unclear": "the page links several files: a person picks",
                "no-source-page": "the address is a site's home page: find the source's own page",
                "archive-error": "the Internet Archive refused its copy of the page: a person picks the file in the browser",
                "accepted": "the file the page links did not download (e.g. ERIC holds no full text): find another copy"}

    def why(i):
        for f in chk.get(i, []):
            live = f.get("live") or {}
            if f.get("archive"):  # matched, yet not downloaded: the archive refused the copy (F0864: HTTP 403)
                return "the Internet Archive refused its copy: save it from the browser"
            if "armypubs.army.mil" in f["url"]:
                return "Army Publishing Directorate's certificate chain fails for scripts: retry"
            if not live:
                return "site down when checked (fpl.fs.usda.gov 502, 12-03): retry"
            if live.get("status") in (404, 500) or "text/html" in str(live.get("type")):
                return "dead link or not a file: find the current address"
            if live.get("sha256"):
                return "the live file is newer than any archived copy: save it from the browser"
        p = pages.get(i)
        if p:
            if p.get("same") is False:
                return "the page changed since it was archived: a person picks"
            if "armypubs" in p["page"]:
                return "Army Publishing Directorate's certificate chain fails for scripts: retry"
            return page_why.get(p["status"], p["status"])
        if re.search(r"html|web|page|site", (src[i].get("fmt") or "").lower()):
            return "a web page: capture it as a web page"
        return "not yet checked in the browser"

    lines = [f"| {t['id']} | {t['title'][:80]} | {src[t['id']]['url'].split('/')[2]} | {src[t['id']].get('mb') or ''} "
             f"| {why(t['id'])} |" for t in todo]
    reasons = Counter(why(t["id"]) for t in todo)
    (LIB / "browser-list.md").write_text(
        "# Sources still open on sites that refuse scripts\n\n"
        f"{len(todo)} sources. Files from these sites come from the Internet Archive capture that is byte for byte the "
        "file the publisher serves now (checked in the app's browser pane, tools/kb-research/browser_check.py); what "
        "is left needs one of the steps below.\nGenerated by tools/kb-research/library_report.py.\n\n"
        + "".join(f"- {n} — {r}\n" for r, n in reasons.most_common())
        + "\n| Id | Title | Site | About MB | What is in the way |\n|---|---|---|---|---|\n" + "\n".join(lines) + "\n",
        encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
