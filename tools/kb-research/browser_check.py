"""Library rebuild step 3: files from sites that refuse scripts, taken from the Internet Archive and proven current.

Sites such as fema.gov and cdc.gov answer scripts with 403 but open normally in the app's built-in browser pane, and
the pane hands a PDF to a save dialog rather than to disk. So each file is fetched by script from the Internet Archive's
raw capture of the publisher's own address, and kept only if it is byte for byte the file the publisher serves now:

  1. In the browser pane, a page on the publisher's site reads the live file and reports its size, SHA-256 and SHA-1
     (written by hand from the pane's answer into library/browser-checked.json, "live").
  2. `cdx` asks the Internet Archive's index for the captures of that address; each capture's digest is the SHA-1 of
     its bytes (base 32). A capture whose digest equals the live SHA-1 is the same file ("archive").
  3. fetch.py downloads that capture and checks its SHA-256 against the live one before keeping it.

No browser is imitated and nothing goes past bot protection: the publisher is read only by the browser a person can see;
the scripts talk only to the Internet Archive, which allows them. A file with no matching capture stays in the browser
list (saved by a person from the pane, or captured later).

    python tools/kb-research/browser_check.py pages      # landing pages: read the archived page, let the finder choose
    python tools/kb-research/browser_check.py pagelive FILE  # the pane's live-page link hashes ("id hash count")
    python tools/kb-research/browser_check.py live FILE  # add the pane's answers (tab-separated: id, status, type,
                                                         # redirected-to, last-modified, bytes, first bytes, sha256, sha1)
    python tools/kb-research/browser_check.py cdx      # look up captures for entries that have none yet
    python tools/kb-research/browser_check.py match    # pick the capture that equals the live file
"""
import base64, hashlib, html, json, re, sys, time, urllib.parse, urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import resolve  # noqa: E402  (the finder's rules, applied to archived landing pages)

ROOT = Path(__file__).resolve().parents[2]
LIB = ROOT / "docs" / "kb-research" / "library"
CHECKED = LIB / "browser-checked.json"
PAGES = LIB / "pages-browser.json"
UA = "BASTION-library-fetch/1.0 (offline reference kit; one request at a time per host)"
CDX = "https://web.archive.org/cdx/search/cdx?output=json&fl=timestamp,digest,length,statuscode,mimetype&limit=-8&url="


def load():
    return json.loads(CHECKED.read_text(encoding="utf-8")) if CHECKED.exists() else {"files": []}


def save(d):
    d["updated"] = date.today().isoformat()
    d["files"].sort(key=lambda f: (f["id"], f["url"]))
    CHECKED.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def b32(sha1_hex):
    return base64.b32encode(bytes.fromhex(sha1_hex)).decode()


def captures(url):
    req = urllib.request.Request(CDX + urllib.parse.quote(url, safe=""), headers={"User-Agent": UA})
    for attempt in range(4):
        try:
            rows = json.loads(urllib.request.urlopen(req, timeout=90).read() or b"[]")
            return [dict(zip(rows[0], r)) for r in rows[1:]] if rows else []
        except Exception as e:
            print(f"  cdx {type(e).__name__}; waiting", flush=True)
            time.sleep(15 * (attempt + 1))
    return None


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read(3_000_000)
        except Exception as e:
            print(f"  {type(e).__name__} {url[:80]}; waiting", flush=True)
            time.sleep(15 * (attempt + 1))
    return None


def landing_pages():
    rows = {r["id"]: r for r in json.loads((LIB.parent / "review" / "sources.json").read_text(encoding="utf-8"))}
    st = json.loads((LIB / "status.json").read_text(encoding="utf-8"))["states"]["browser"]
    return [rows[s["id"]] for s in st if not re.search(r"\.pdf($|[?#])", rows[s["id"]]["url"], re.I)
            and "pdf" in (rows[s["id"]].get("fmt") or "").lower()]


def linkset(page, links):
    """The page's file links, as the finder counts them (resolve.py), sorted and hashed. The browser pane computes the
    same over the live page (LINKSET_JS): equal hashes mean the archived page links exactly the files the live one does."""
    out = set()
    for h, a in links:
        u = urllib.parse.urljoin(page, html.unescape(h or "").strip()).split("#")[0]  # browsers drop edge spaces
        if u.startswith(("http://", "https://")) and (re.search(r"\.pdf($|\?)", u, re.I) or "pdf" in a.lower()
                                                     or resolve.is_file_button(u, a)):
            out.add(urllib.parse.unquote(u))
    return hashlib.sha1("\n".join(sorted(out)).encode()).hexdigest()[:12], len(out)


LINKSET_JS = r"""(async()=>{const s=new Set();for(const a of document.querySelectorAll('a[href]')){let u=a.href.split('#')[0];
if(!/^https?:/.test(u))continue;const t=a.textContent.replace(/\s+/g,' ').trim();if(!(/\.pdf($|\?)/i.test(u)||/pdf/i.test(t)
||t.toUpperCase()==='PDF'||/^download\b.*\(\s*[\d.]+\s*[kmg]b\s*\)/i.test(t)||/\/servlets\/purl\/\d+$/.test(u)))continue;
try{u=decodeURIComponent(u)}catch(e){}s.add(u)}const b=new TextEncoder().encode([...s].sort().join('\n'));
return [...new Uint8Array(await crypto.subtle.digest('SHA-1',b))].map(x=>x.toString(16).padStart(2,'0')).join('')
.slice(0,12)+' '+s.size})()"""


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    d = load()
    if cmd == "pages":
        # Landing pages on sites that refuse scripts: read each from its newest Internet Archive capture and let the
        # finder choose the file; the pane then confirms the live page links the same files (pagelive).
        pages = json.loads(PAGES.read_text(encoding="utf-8")) if PAGES.exists() else {}
        for x in landing_pages():
            if x["id"] in pages:
                continue
            caps = [c for c in captures(x["url"]) or [] if c.get("statuscode") == "200"]
            if not caps:
                pages[x["id"]] = {"page": x["url"], "status": "no-capture"}
            else:
                ts = caps[-1]["timestamp"]
                body = get(f"https://web.archive.org/web/{ts}id_/{x['url']}")
                if body is None:  # the archive refuses this capture: a person picks (delete the entry to retry)
                    pages[x["id"]] = {"page": x["url"], "capture": ts, "status": "archive-error",
                                      "checked": date.today().isoformat()}
            if x["id"] not in pages:
                ctype = "application/pdf" if body[:4] == b"%PDF" else "text/html"
                r = resolve.resolve_page(x, got=(x["url"], ctype, body, None))
                p = resolve.Links()
                try:
                    p.feed(body.decode("utf-8", "replace"))
                except Exception:
                    pass
                h, n = linkset(x["url"], p.links)
                pages[x["id"]] = {"page": x["url"], "capture": ts, "status": r["status"], "linkset": h, "links": n,
                                  **{k: r[k] for k in ("file", "parts", "why", "candidates") if k in r}}
            print(f"{x['id']:8} {pages[x['id']]['status']:14} {x['url'][:70]}", flush=True)
            PAGES.write_text(json.dumps(pages, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
            time.sleep(2)
    elif cmd == "pagelive":
        # The pane's answers for live pages ("id hash count" per line). A page whose live links equal the archived ones
        # gives its chosen file(s) to the live file check, like a direct link.
        pages = json.loads(PAGES.read_text(encoding="utf-8"))
        have = {(f["id"], f["url"]) for f in d["files"]}
        added = 0
        for line in Path(sys.argv[2]).read_text(encoding="utf-8").splitlines():
            c = line.split()
            if len(c) < 3 or c[0] not in pages:
                continue
            p = pages[c[0]]
            p["live"] = {"linkset": c[1], "links": int(c[2]), "checked": date.today().isoformat()}
            p["same"] = c[1] == p.get("linkset")
            files = [p["file"]] if p["status"] == "accepted" else p.get("parts", []) if p["status"] == "chapters" else []
            for u in files if p["same"] else []:
                if (c[0], u) not in have:
                    d["files"].append({"id": c[0], "url": u, "via": p["page"]})
                    have.add((c[0], u))
                    added += 1
        PAGES.write_text(json.dumps(pages, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        save(d)
        print(f"{added} files added for the live check")
    elif cmd == "live":
        by = {f["id"]: f for f in d["files"]}
        by_url = {(f["id"], f["url"]): f for f in d["files"]}
        for line in Path(sys.argv[2]).read_text(encoding="utf-8").splitlines():
            c = line.split("\t")
            # An optional 10th column names the file, for a source with several files (2026-12-04).
            f = by_url.get((c[0], c[9])) if len(c) >= 10 else by.get(c[0]) if c else None
            if len(c) < 9 or f is None:
                continue
            ok = c[1] == "200" and c[6].startswith("%PDF") and len(c[7]) == 64 and len(c[8]) == 40
            f["live"] = {"status": int(c[1]) if c[1].isdigit() else c[1], "type": c[2], "bytes": int(c[5] or 0),
                         "lastModified": c[4], "checked": date.today().isoformat(),
                         **({"sha256": c[7], "sha1": c[8]} if ok else {})}
            if c[3] and c[3] != f["url"]:  # the publisher's link redirects: the file lives at the new address
                f["live"]["final"] = c[3]
                f.pop("captures", None)
        save(d)
        print(sum("sha256" in (f.get("live") or {}) for f in d["files"]), "files read live")
    elif cmd == "cdx":
        for f in d["files"]:
            if "captures" in f:
                continue
            caps = captures((f.get("live") or {}).get("final") or f["url"])
            if caps is None:
                continue
            f["captures"] = [[c["timestamp"], c["digest"], c["length"]] for c in caps if c.get("statuscode") == "200"]
            print(f"{f['id']:10} {len(f['captures'])} captures", flush=True)
            save(d)
            time.sleep(2)  # the archive throttles quick queries
    elif cmd == "match":
        n = 0
        for f in d["files"]:
            live = f.get("live") or {}
            want = b32(live["sha1"]) if live.get("sha1") else None
            hit = [c for c in f.get("captures", []) if want and c[1] == want]
            at = live.get("final") or f["url"]
            f["archive"] = ({"ts": hit[-1][0], "url": f"https://web.archive.org/web/{hit[-1][0]}id_/{at}"}
                            if hit else None)
            n += bool(hit)
        save(d)
        print(f"{n} of {len(d['files'])} have a capture identical to the live file")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
