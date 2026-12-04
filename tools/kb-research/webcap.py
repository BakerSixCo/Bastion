"""Library rebuild step 3: web pages and sites captured as ZIM files (kb-research).

Sources that are web pages or sites, not files, are captured with zimit, openZIM's own crawler (the one Kiwix uses
to make ZIMs of websites): a real Chromium browser that records every page, then writes a ZIM the phone opens like
any other. Pinned image ghcr.io/openzim/zimit:3.2.0 (sha256:7d2d7f6a20d9...), run in Docker on the PC.

One ZIM per website, holding every source on that site: the phone searches every ZIM for each question, so a few
large ZIMs answer faster than hundreds of small ones. Each source keeps its own scope inside that ZIM:
  page   the address itself (a single page, or a page whose text is the source)
  site   everything under the address's folder (a site or section, or any address that names a folder), to a link
         depth of 3
plus any PDF on the same site that those pages link. Limits per site: 30 pages per page source and 400 per site
source (at most 4000), 4 GB, 6 hours. Two crawl workers per site, three sites at a time, each site with its own
browser identifying itself as "+Zimit". Captures go to tools/kit/library/web/ (never committed); results to
docs/kb-research/library/webcap.json.

`verify` (libzim) then opens each ZIM and checks every source's own address is in it with real text, not an error or
a block page.

    python tools/kb-research/webcap.py plan                 # webcap.json: sites and their sources
    python tools/kb-research/webcap.py run [--only HOST,...]   # capture what is not captured yet
    tools\\.venv-npu\\Scripts\\python -I tools/kb-research/webcap.py verify
"""
import hashlib, json, os, re, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "docs" / "kb-research"
LIB = KB / "library"
PLAN = LIB / "webcap.json"
OUT = ROOT / "tools" / "kit" / "library" / "web"
IMAGE = "ghcr.io/openzim/zimit:3.2.0"
DOCKER_BIN = Path(r"C:\Program Files\Docker\Docker\resources\bin")
SITE_FMT = re.compile(r"site|pages|booklet|book\b|website|section|service|tool|database|application|app\b|map files"
                      r"|repository|pdf", re.I)
LOCK = threading.Lock()


def load():
    return json.loads(PLAN.read_text(encoding="utf-8")) if PLAN.exists() else {"sites": {}}


def save(d):
    d["updated"] = date.today().isoformat()
    PLAN.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def sources():
    """The sources to capture: state web-capture, and browser-state sources that are web pages (library_report's
    reasons), less any the reviewed overrides turned into files (Project Gutenberg books)."""
    st = json.loads((LIB / "status.json").read_text(encoding="utf-8"))["states"]
    rows = {r["id"]: r for r in json.loads((KB / "review" / "sources.json").read_text(encoding="utf-8"))}
    gf = {("RC-" if g.get("sourceIds") else "GF-") + g["id"]: g
          for g in json.loads((KB / "gapfill" / "gapfill.json").read_text(encoding="utf-8"))}
    pages = json.loads((LIB / "pages-browser.json").read_text(encoding="utf-8"))
    over = json.loads((LIB / "overrides.json").read_text(encoding="utf-8"))["sources"]
    out = []
    for s in st.get("web-capture", []) + st.get("browser", []):
        i = s["id"]
        r, g = rows.get(i, {}), gf.get(i, {})
        fmt = r.get("fmt") or g.get("format") or ""
        url = r.get("url") or g.get("url") or g.get("download") or ""
        if i in over or not url.startswith("http"):
            continue
        p = pages.get(i)
        is_web = re.search(r"html|web|page|site", fmt, re.I)
        if s in st.get("browser", []) and not ((p and p["status"] == "no-pdf-link") or (not p and is_web)):
            continue
        folder = urlsplit(url).path.endswith("/") and urlsplit(url).path != "/"  # an address that names a section
        scope = "site" if (SITE_FMT.search(fmt) or folder) and not (p and p["status"] == "no-pdf-link") else "page"
        out.append({"id": i, "url": url, "scope": scope, "fmt": fmt[:40], "title": (r.get("ti") or g.get("title"))[:120]})
    return out


def prefix(url):
    """A site source's scope: the folder of its address (the address itself when it names a folder or a page with no
    extension, which then also takes in its sub-pages)."""
    u = urlsplit(url)
    path = u.path or "/"
    last = path.rsplit("/", 1)[-1]
    if "." in last or last.lower().startswith("index"):
        path = path[: len(path) - len(last)]
    return f"{u.scheme}://{u.netloc}{path}"


def include_rx(host, seeds):
    parts = []
    for s in seeds:
        if s["scope"] == "page":
            parts.append("^" + re.escape(s["url"].split("#")[0]) + r"([?#].*)?$")
        else:
            parts.append("^" + re.escape(prefix(s["url"])))
    parts.append("^https?://" + re.escape(host) + r"/.*\.pdf([?#].*)?$")  # PDFs those pages link, on the same site
    return "|".join(parts)


def plan():
    d = load()
    by = {}
    for s in sources():
        by.setdefault(urlsplit(s["url"]).netloc.lower(), []).append(s)
    for host, seeds in sorted(by.items()):
        site = d["sites"].setdefault(host, {})
        site["seeds"] = seeds
        site["name"] = "bastion-web_" + re.sub(r"[^a-z0-9.-]", "-", host)
    for host in [h for h in d["sites"] if h not in by and not d["sites"][h].get("zim")]:
        del d["sites"][host]
    save(d)
    n = sum(len(v["seeds"]) for v in d["sites"].values())
    print(f"{n} sources on {len(d['sites'])} sites; "
          f"{sum(1 for v in d['sites'].values() for s in v['seeds'] if s['scope'] == 'site')} are sites or sections")


def capture(host):
    with LOCK:
        site = load()["sites"][host]
    seeds = site["seeds"]
    limit = min(4000, sum(30 if s["scope"] == "page" else 400 for s in seeds))
    (OUT / "logs").mkdir(parents=True, exist_ok=True)
    log = OUT / "logs" / f"{host}.log"
    month = datetime.now().strftime("%Y-%m")
    zim = OUT / f"{site['name']}_{month}.zim"
    ids = ", ".join(s["id"] for s in seeds)
    cmd = [str(DOCKER_BIN / "docker.exe"), "run", "--rm", "--name", "webcap-" + re.sub(r"[^a-z0-9-]", "-", host),
           "-v", f"{OUT.as_posix()}:/output", IMAGE, "zimit",
           "--seeds", ",".join(s["url"] for s in seeds), "--scopeType", "custom",
           "--scopeIncludeRx", include_rx(host, seeds), "--depth", "3",
           "--name", site["name"], "--title", host[:30],
           "--description", f"{len(seeds)} BASTION library sources from {host}, captured {month}"[:80],
           "--long-description", f"Captured with zimit for BASTION's offline library. Sources: {ids}"[:4000],
           "-w", "2", "--pageLimit", str(limit), "--sizeSoftLimit", str(4 * 10**9), "--timeSoftLimit", str(6 * 3600),
           "--userAgentSuffix", "+Zimit"]
    env = dict(os.environ, PATH=str(DOCKER_BIN) + os.pathsep + os.environ.get("PATH", ""))
    t0 = time.time()
    with open(log, "w", encoding="utf-8") as fh:
        rc = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, env=env).returncode
    stats = {}
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        if '"Crawl statistics"' in line:
            try:
                det = json.loads(line)["details"]
                stats = {k: det.get(k) for k in ("crawled", "total", "failed", "excluded")}
                stats["limitHit"] = (det.get("limit") or {}).get("hit")
            except Exception:
                pass
    res = {"exit": rc, "minutes": round((time.time() - t0) / 60, 1), "captured": date.today().isoformat(), **stats,
           "pageLimit": limit}
    if zim.exists():
        h = hashlib.sha256()
        with open(zim, "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""):
                h.update(b)
        res.update(zim=zim.name, bytes=zim.stat().st_size, sha256=h.hexdigest())
    with LOCK:
        d = load()
        d["sites"][host].update(res)
        save(d)
    print(f"{host:40} exit {rc}  {stats.get('crawled')} pages, {stats.get('failed')} failed  "
          f"{(res.get('bytes') or 0) / 1e6:.0f} MB  {res['minutes']} min", flush=True)


def run(only=None):
    d = load()
    todo = [h for h, v in d["sites"].items() if not v.get("zim") and (not only or h in only)]
    todo.sort(key=lambda h: len(d["sites"][h]["seeds"]))  # small sites first: early results show problems early
    print(f"{len(todo)} sites to capture", flush=True)
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(capture, todo))


BLOCKED = re.compile(r"access denied|request blocked|are you a robot|captcha|forbidden|enable javascript and cookies"
                     r"|attention required|unusual traffic|page not found|404 not found", re.I)


def verify():
    from libzim.reader import Archive
    import html as htmlmod
    d = load()
    for host, site in d["sites"].items():
        if not site.get("zim"):
            continue
        a = Archive(str(OUT / site["zim"]))
        for s in site["seeds"]:
            u = urlsplit(s["url"])
            path = u.netloc + (u.path or "/") + (("?" + u.query) if u.query else "")
            entry = None
            for p in (path, path.rstrip("/"), path + "index.html" if path.endswith("/") else path + "/"):
                if a.has_entry_by_path(p):
                    entry = a.get_entry_by_path(p)
                    break
            if entry is None:
                s["check"] = "not in the ZIM"
                continue
            item = (entry.get_redirect_entry() if entry.is_redirect else entry).get_item()
            if "html" not in item.mimetype:
                s["check"] = f"ok ({item.mimetype})"
                continue
            text = bytes(item.content).decode("utf-8", "replace")
            text = re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", re.sub(
                r"(?is)<(script|style|nav|header|footer)\b.*?</\1>", " ", text))))
            m = BLOCKED.search(text[:3000]) if len(text) < 3000 else None
            s["check"] = (f"blocked or error page: '{m.group(0)}'" if m else
                          f"thin: {len(text)} characters" if len(text) < 300 else f"ok ({len(text)} characters)")
        bad = [s["id"] for s in site["seeds"] if not s.get("check", "").startswith("ok")]
        print(f"{host:40} {len(site['seeds']) - len(bad)}/{len(site['seeds'])} ok" + (f"  check: {bad}" if bad else ""))
    save(d)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "plan":
        plan()
    elif cmd == "run":
        only = set(sys.argv[3].split(",")) if len(sys.argv) > 3 and sys.argv[2] == "--only" else None
        run(only)
    elif cmd == "verify":
        verify()
    else:
        sys.exit(__doc__)
