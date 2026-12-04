"""Library rebuild step 3b: find the file behind each landing page (kb-research).

Most sources in the review list point at a publisher's page, not at the PDF itself. For every source whose format is
PDF and whose page answered the link check, this reads the page (generic client name, one request at a time per host)
and scores every linked PDF against the source: its file name named in the research notes (strongest), its
publication number, and the words of its title. The best link is accepted only when it is clearly best; everything
else is listed for a person or the browser. Writes docs/kb-research/library/resolved.json (committed); fetch.py then
downloads the accepted files and verifies them like any other.

    python tools/kb-research/resolve.py [--limit N] [--only ID,ID]
"""
import html, json, re, sys, threading, time, urllib.error, urllib.parse, urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "docs" / "kb-research"
OUT = KB / "library" / "resolved.json"
UA = "BASTION-library-fetch/1.0 (offline reference kit; one request at a time per host)"
HOST_GAP = 2.0
STOP = set("the and for with from this that into your their what when how are was were use using guide manual "
           "handbook edition volume vol part chapter national united states department office series technical "
           "information pdf file download version revised revision update updated new free".split())

host_lock = defaultdict(threading.Lock)
host_last = defaultdict(float)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self._href, self._text = [], None, []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self._href, self._text = dict(attrs).get("href"), []

    def handle_data(self, data):
        if self._href is not None:
            self._text.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self._href:
            self.links.append((self._href, " ".join(self._text).strip()))
            self._href = None


def get(url):
    host = url.split("/")[2]
    with host_lock[host]:
        wait = HOST_GAP - (time.time() - host_last[host])
        if wait > 0:
            time.sleep(wait)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                ctype = r.headers.get("Content-Type", "")
                return r.geturl(), ctype, r.read(3_000_000), None
        except urllib.error.HTTPError as e:
            return url, "", b"", f"HTTP {e.code}"
        except Exception as e:
            return url, "", b"", type(e).__name__
        finally:
            host_last[host] = time.time()


FILE_BUTTON = 4
# A row the research kept only for the owner to decide on, because it is not the latest edition (e.g. F0033, the
# withdrawn 22nd Ship Captain's Medical Guide): never downloaded.
OUTDATED = re.compile(r"(?i)fails the 'latest only' rule")


def is_file_button(url, anchor):
    """The publisher's own link to the document, as some sites write it: Army Publishing Directorate's "PDF" link,
    WHO's "Download (24.8 MB)" button to its IRIS repository, OSTI's full-text link (/servlets/purl/<id>)."""
    a = re.sub(r"\s+", " ", anchor or "").strip()
    return (a.upper() == "PDF" or bool(re.match(r"(?i)download\b.*\(\s*[\d.]+\s*[kmg]b\s*\)", a))
            or bool(re.search(r"/servlets/purl/\d+$", url)))


def words(s):
    return {w for w in re.findall(r"[a-z0-9]+", (s or "").lower()) if len(w) > 2 and w not in STOP}


def norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def score(link_url, anchor, title, pub, named):
    name = urllib.parse.unquote(link_url.split("?")[0].rstrip("/").split("/")[-1])
    s = 0.0
    if named and any(norm(n) == norm(name) for n in named):
        s += 10
    if pub and len(norm(pub)) >= 3 and (norm(pub) in norm(name) or norm(pub) in norm(anchor)):
        s += 5
    elif pub and len(re.sub(r"\D", "", pub)) >= 3 and re.sub(r"\D", "", pub) in re.sub(r"\D", "", name):
        s += 3  # Army files spell 3-90.97 as 3_90x97: the digits still match
    s += FILE_BUTTON if is_file_button(link_url, anchor) else 0
    s += len(words(title) & (words(name) | words(anchor)))
    return s, name


def resolve(x, hop=0):
    r = resolve_page(x)
    if r["status"] in ("unclear", "no-pdf-link") and hop == 0 and r.get("_links"):
        # A publications catalog (e.g. armypubs.army.mil/ProductMaps/PubForm/TC.aspx) links each publication's number
        # to its own details page, which holds the file: follow that one link, only when its text is exactly the
        # source's publication number, on the same site.
        num = norm(re.split(r"\s*[/,;(]\s*", x.get("pub") or "")[0])
        host = x["url"].split("/")[2]
        hits = {u for u, a in r["_links"] if len(num) >= 4 and norm(a) == num and u.split("/")[2] == host}
        if len(hits) == 1:
            r2 = resolve({**x, "url": hits.pop()}, hop=1)
            if r2["status"] in ("accepted", "chapters"):
                r = {**r2, "page": x["url"], "via": r2["page"]}
    r.pop("_links", None)
    return r


def resolve_page(x, got=None):
    """got: (page url, content type, body, error) already read elsewhere (browser_check.py reads a page that refuses
    scripts from its Internet Archive capture, then checks in the browser pane that the live page links the same files)."""
    rec = {"id": x["id"], "page": x["url"], "title": x["ti"][:160], "pub": x.get("pub") or ""}
    parts = urllib.parse.urlsplit(x["url"])
    eric = re.fullmatch(r"id=(ED\d+)", parts.query) if parts.netloc == "eric.ed.gov" else None
    if eric:  # ERIC keeps every full-text document at files.eric.ed.gov/fulltext/<ED number>.pdf
        return {**rec, "status": "accepted", "file": f"https://files.eric.ed.gov/fulltext/{eric.group(1)}.pdf",
                "why": "ERIC's full-text address for the record", "score": 99}
    if parts.path.strip("/") == "" and not parts.query:
        # A site's home page (e.g. F0836 at https://www.govinfo.gov/) is not the source's page: any PDF on it is chance.
        return {**rec, "status": "no-source-page"}
    page, ctype, body, err = got or get(x["url"])
    if err:
        return {**rec, "status": "page-error", "detail": err}
    if "pdf" in ctype.lower() or body[:4] == b"%PDF":
        return {**rec, "status": "accepted", "file": page, "why": "the page itself is the PDF", "score": 99}
    p = Links()
    try:
        p.feed(body.decode("utf-8", "replace"))
    except Exception:
        pass
    # Files the research notes name, unless the note calls that file the old one (F0797: "wmo_407_en-v2.pdf …; an older
    # print volume, not the current edition").
    off = x.get("off") or ""
    named = [m.group(0) for m in re.finditer(r"[\w.\-]+\.pdf", off, re.I)
             if not re.search(r"(?i)older|earlier|superseded|outdated|not the (current|latest)", off[m.end():m.end() + 80])]
    rec["_links"] = [(urllib.parse.urljoin(page, html.unescape(h or "")), a) for h, a in p.links]
    cands = {}
    for href, anchor in p.links:
        href = html.unescape(href or "")
        u = urllib.parse.urljoin(page, href).split("#")[0]  # "file.pdf#page=17" is the same file
        if not u.startswith(("http://", "https://")):
            continue
        if not re.search(r"\.pdf($|[?#])", u, re.I) and "pdf" not in anchor.lower() and not is_file_button(u, anchor):
            continue  # a link counts if it ends in .pdf, says PDF, or is the site's own download button
        sc, name = score(u, anchor, x["ti"], x.get("pub"), named)
        if u not in cands or sc > cands[u]["score"]:
            cands[u] = {"url": u, "anchor": anchor[:120], "name": name, "score": sc}
    ranked = sorted(cands.values(), key=lambda c: -c["score"])
    rec["candidates"] = ranked[:5]
    if not ranked:
        return {**rec, "status": "no-pdf-link"}
    best = ranked[0]
    second = ranked[1]["score"] if len(ranked) > 1 else 0
    clear = best["score"] >= 10 or (best["score"] >= 3 and best["score"] >= 1.5 * max(second, 1)) \
        or (len(ranked) == 1 and best["score"] >= 2)
    # A publication page with exactly one publisher download button (WHO's "Download (6 MB)" to IRIS, OSTI's full
    # text) links the publication itself; chapter and annex links beside it (F0266) must not outscore it.
    buttons = [c for c in ranked if re.match(r"(?i)download\b.*\(\s*[\d.]+\s*[kmg]b\s*\)", c["anchor"].strip())
               or re.search(r"/servlets/purl/\d+$", c["url"])]
    if len(buttons) == 1 and not (named and best["score"] >= 10 and best is not buttons[0]):
        best, clear = buttons[0], True
        second = max((c["score"] for c in ranked if c is not best), default=0)
    # A book published as one PDF per chapter, on its own page (most of the page's files are its parts): a single
    # chapter is never the whole source. A page listing many publications is scored like any other page.
    parts = [c for c in cands.values() if is_chapter(c) or re.search(r"(?i)front|cover|preface|forew|index|append|"
                                                                     r"glossar|content", c["name"])]
    if sum(map(is_chapter, parts)) >= 4 and len(parts) >= 0.6 * len(cands):
        whole = [c for c in cands.values() if not is_chapter(c) and re.search(r"\.pdf($|[?#])", c["url"], re.I)
                 and re.search(r"(?i)full|complete|entire|whole|\bbook\b|\ball\b", c["name"] + " " + c["anchor"])]
        if len(whole) == 1:
            return {**rec, "status": "accepted", "file": whole[0]["url"], "why": "the whole book, beside its chapters",
                    "score": whole[0]["score"]}
        files = whole or parts  # several volumes, each whole; or else every chapter, in page order
        return {**rec, "status": "chapters", "ownPage": True, "parts": [c["url"] for c in files],
                "candidates": ranked[:80]}
    if clear:
        return {**rec, "status": "accepted", "file": best["url"], "why": f"score {best['score']} vs {second}",
                "score": best["score"]}
    return {**rec, "status": "unclear"}


def is_chapter(c):
    return bool(re.search(r"(chapter|chap|chp|ch)[\s_\-.]*\d|part[\s_\-]*\d|section[\s_\-]*\d",
                          c["name"] + " " + c["anchor"], re.I))


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    limit = int(args[args.index("--limit") + 1]) if "--limit" in args else None
    only = set(args[args.index("--only") + 1].split(",")) if "--only" in args else None
    rows = json.loads((KB / "review" / "sources.json").read_text(encoding="utf-8"))
    todo = [x for x in rows if not x["id"].startswith(("GF-", "RC-")) and x.get("ln") == "ok"
            and not OUTDATED.search(x.get("why") or "")
            and "pdf" in (x.get("fmt") or "").lower()
            and not re.search(r"\.(pdf|epub|zip|csv|7z|txt|gz)$", (x.get("url") or "").lower().split("?")[0])]
    if only:
        todo = [x for x in todo if x["id"] in only]
    prev = {}
    if OUT.exists():
        prev = {r["id"]: r for r in json.loads(OUT.read_text(encoding="utf-8"))["sources"]}
    if "--redo" not in args:  # --redo reads accepted pages again (with --only, after a rule change)
        todo = [x for x in todo if prev.get(x["id"], {}).get("status") != "accepted"]
    for i in [i for i in prev if OUTDATED.search(next((x.get("why") or "" for x in rows if x["id"] == i), ""))]:
        del prev[i]
    if limit:
        todo = todo[:limit]
    print(len(todo), "pages to read", flush=True)
    lock = threading.Lock()

    def save():
        OUT.parent.mkdir(parents=True, exist_ok=True)
        src = sorted(prev.values(), key=lambda r: r["id"])
        summary = defaultdict(int)
        for r in src:
            summary[r["status"]] += 1
        OUT.write_text(json.dumps({"updated": date.today().isoformat(), "summary": dict(summary), "sources": src},
                                  indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    def one(x):
        r = resolve(x)
        with lock:
            prev[x["id"]] = r
            print(f"{r['status']:12} {x['id']}  {(r.get('file') or '')[:90]}", flush=True)
            if len(prev) % 25 == 0:
                save()

    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(one, todo))
    save()
    print(json.loads(OUT.read_text(encoding="utf-8"))["summary"])


if __name__ == "__main__":
    main()
