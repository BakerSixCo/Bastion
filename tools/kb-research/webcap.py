"""Library rebuild step 3: web pages and sites captured as ZIM files (kb-research).

Sources that are web pages or sites, not files, are captured with zimit, openZIM's own crawler (the one Kiwix uses
to make ZIMs of websites): a real Chromium browser that records every page, then writes a ZIM the phone opens like
any other. Pinned image ghcr.io/openzim/zimit:3.2.0 (sha256:7d2d7f6a20d9...), run in Docker on the PC.

One ZIM per website, holding every source on that site: the phone searches every ZIM for each question, so a few
large ZIMs answer faster than hundreds of small ones. Each source keeps its own scope inside that ZIM:
  page   the address and the pages under it (a single page, or an index and what it lists); a home page only itself
  site   everything under the address's folder (a site or section, or any address that names a folder), to a link
         depth of 3
plus any PDF on the same site that those pages link, by http:// or https://. Limits per site: 400 pages per source
(at most 4000), 4 GB, 6 hours. Two crawl workers per site, three sites at a time, each site with its own
browser identifying itself as "+Zimit". Results go to docs/kb-research/library/webcap.json.

zimit writes its crawl and ZIM in a Docker volume (bastion-webcap, on Docker's own Linux disk), never straight into a
Windows folder: crawls written through the Windows folder mount came out corrupt (12-03: 9 of 65 sites, gzip errors
inside the WARC files on disk). Each finished ZIM is copied out with `docker cp` to tools/kit/library/web/ (never
committed) and its sha256 checked on both sides. A failed site's crawl stays in the volume (`kept`) until it is
captured again.

Video and audio files are not recorded (`--blockRules`, MEDIA_BLOCK, and no autoplay behaviour), like Kiwix's own
"nopic/novid" ZIMs: on 12-04 they were 14.6 GB of the 36.3 GB captured (53 videos, 2.9 GB of science.nasa.gov's 4 GB;
NPS, CDC and EPA alike), the phone searches text, and a site's size limit should go to its pages. `again HOST,...`
sets a captured site up to be captured again (its old ZIM is replaced when the new one is copied out).

A source whose address forwards off its site would put another publisher's pages in this site's ZIM, which the phone
rates by the ZIM's name (heat.gov's news items forward to grist.org). A reviewed `skipRx` list on a site in
webcap.json keeps such addresses out of the crawl, and `verify` lists any off-site pages with text it finds.

A site left with no sources (every one now a file, through the reviewed overrides) is retired by `plan`: its ZIM moves
to tools/kit/library/web/retired/, which the phone kit does not carry.

A site whose crawl hits its page or size limit can miss sources; re-crawling it would miss them again. `parts` (run
after `verify`) gives the sources a site's ZIM lacks their own second capture, `<host>#2` in webcap.json, written as
`bastion-web_<host>_part2_<month>.zim` (the host stays followed by "_" so SourceTier still rates it). `verify` counts
a source as captured when its site's ZIM or its part has it with real text.

`verify` (libzim) then checks each ZIM's own checksum, opens it and checks every source's own address is in it with
real text, not an error or a block page. A site source whose own page is thin (a frameset, a short contents page)
counts when at least 3 pages under its folder carry text; a script-only page does not.

    python tools/kb-research/webcap.py plan                 # webcap.json: sites and their sources
    python tools/kb-research/webcap.py run [--only HOST,...]   # capture what is not captured yet
    tools\\.venv-npu\\Scripts\\python -I tools/kb-research/webcap.py verify
    python tools/kb-research/webcap.py parts                # a second capture for sources a site's ZIM missed
    python tools/kb-research/webcap.py again HOST,...       # capture these sites again (e.g. after a rule change)
"""
import hashlib, json, os, re, shlex, shutil, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "docs" / "kb-research"
LIB = KB / "library"
PLAN = LIB / "webcap.json"
OUT = ROOT / "tools" / "kit" / "library" / "web"
IMAGE = "ghcr.io/openzim/zimit:3.2.0"
DOCKER_BIN = Path(r"C:\Program Files\Docker\Docker\resources\bin")
DOCKER_ENV = dict(os.environ, PATH=str(DOCKER_BIN) + os.pathsep + os.environ.get("PATH", ""))  # its credential helper
VOLUME = "bastion-webcap"  # zimit's /output: crawls and ZIMs, on Docker's Linux disk (see the module notes)
SITE_FMT = re.compile(r"site|pages|booklet|book\b|website|section|service|tool|database|application|app\b|map files"
                      r"|repository|pdf", re.I)
LOCK = threading.Lock()
MEDIA_BLOCK = (r"\.(mp4|m4v|webm|mov|avi|mkv|mpe?g|m3u8|ts|mp3|m4a|wav|ogg|oga|flac)([?#].*)?$"  # see the notes
               r"|^https?://[^/]+\.googlevideo\.com/videoplayback")  # YouTube's streams: most of the video (12-04)


def load():
    return json.loads(PLAN.read_text(encoding="utf-8")) if PLAN.exists() else {"sites": {}}


def save(d):
    d["updated"] = date.today().isoformat()
    PLAN.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def sources():
    """The sources to capture: state web-capture, browser-state sources that are web pages (library_report's
    reasons), and every reviewed override with a 'web' address (one address or a list: the pages a person or the file
    finder chose, 12-04); less any the reviewed overrides turned into files only (Project Gutenberg books)."""
    st = json.loads((LIB / "status.json").read_text(encoding="utf-8"))["states"]
    rows = {r["id"]: r for r in json.loads((KB / "review" / "sources.json").read_text(encoding="utf-8"))}
    gf = {("RC-" if g.get("sourceIds") else "GF-") + g["id"]: g
          for g in json.loads((KB / "gapfill" / "gapfill.json").read_text(encoding="utf-8"))}
    pages = json.loads((LIB / "pages-browser.json").read_text(encoding="utf-8"))
    over = json.loads((LIB / "overrides.json").read_text(encoding="utf-8"))["sources"]
    browser = {s["id"] for s in st.get("browser", [])}
    ids = [s["id"] for s in st.get("web-capture", []) + st.get("browser", [])]
    ids += sorted(i for i, o in over.items() if o.get("web") and i not in ids)
    out = []
    for i in dict.fromkeys(ids):
        r, g, o = rows.get(i, {}), gf.get(i, {}), over.get(i, {})
        fmt = r.get("fmt") or g.get("format") or ""
        title = (r.get("ti") or g.get("title") or "")[:120]
        webs = o.get("web") or []
        webs = [webs] if isinstance(webs, str) else list(webs)
        if webs:  # chosen by a person or the finder: each address as given, a folder address as a section
            for url in webs:
                folder = urlsplit(url).path.endswith("/") and urlsplit(url).path != "/"
                out.append({"id": i, "url": url, "scope": "site" if folder else "page", "fmt": fmt[:40], "title": title})
            continue
        url = r.get("url") or g.get("url") or g.get("download") or ""
        if i in over or not url.startswith("http"):
            continue
        p = pages.get(i)
        is_web = re.search(r"html|web|page|site", fmt, re.I)
        if i in browser and not ((p and p["status"] == "no-pdf-link") or (not p and is_web)):
            continue
        folder = urlsplit(url).path.endswith("/") and urlsplit(url).path != "/"  # an address that names a section
        scope = "site" if (SITE_FMT.search(fmt) or folder) and not (p and p["status"] == "no-pdf-link") else "page"
        out.append({"id": i, "url": url, "scope": scope, "fmt": fmt[:40], "title": title})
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
    """The crawl's scope. Either scheme: sites link their own pages by http:// as well as https:// (NC State's
    handbook links its chapters by http://). A page source takes in the pages under it too (a guidelines index and its
    guidelines); a site's home page as a page source is only itself, never the whole site."""
    parts = []
    for s in seeds:
        u = urlsplit(s["url"])
        if s["scope"] == "page" and (u.path or "/") == "/":
            parts.append("^https?://" + re.escape(u.netloc) + r"/?([?#].*)?$")
        elif s["scope"] == "page":
            parts.append("^https?://" + re.escape(u.netloc + u.path.rstrip("/")) + r"([/?#].*)?$")
        else:
            parts.append("^https?://" + re.escape(prefix(s["url"]).split("://", 1)[1]))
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
    for host in [h for h in d["sites"] if h not in by and not d["sites"][h].get("zim") and not d["sites"][h].get("of")]:
        del d["sites"][host]
    for key in [h for h, v in d["sites"].items() if (v.get("of") or h) not in by and v.get("zim")]:
        site = d["sites"][key]  # every source on it is now a file or dropped (reviewed overrides): retire its ZIM
        (OUT / "retired").mkdir(exist_ok=True)
        if (OUT / site["zim"]).exists():
            shutil.move(str(OUT / site["zim"]), str(OUT / "retired" / site["zim"]))
        site["retired"] = {"zim": site.pop("zim"), "sha256": site.pop("sha256", None), "on": date.today().isoformat(),
                           "why": "no source left on this site (reviewed overrides)"}
        print(f"{key:40} retired: {site['retired']['zim']} moved to {OUT.name}/retired/")
    for key in [h for h, v in d["sites"].items() if (v.get("of") or h) not in by and not v.get("zim")
                and not v.get("retired")]:
        del d["sites"][key]
    save(d)
    n = sum(len(v["seeds"]) for v in d["sites"].values())
    print(f"{n} sources on {len(d['sites'])} sites; "
          f"{sum(1 for v in d['sites'].values() for s in v['seeds'] if s['scope'] == 'site')} are sites or sections")


def docker(*args):
    return subprocess.run([str(DOCKER_BIN / "docker.exe"), *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", env=DOCKER_ENV)


def in_volume(line):
    """A shell line run in the work volume, mounted at /output."""
    return docker("run", "--rm", "-v", f"{VOLUME}:/output", "--entrypoint", "sh", IMAGE, "-c", line)


def bad_titles(tmp):
    """Pages in a kept crawl whose title stops libzim (webcap_titles.py, run in the zimit image, which has warcio)."""
    out = docker("run", "--rm", "-v", f"{VOLUME}:/output", "-v", f"{Path(__file__).parent.as_posix()}:/tools:ro",
                 "--entrypoint", "/app/zimit/bin/python3", IMAGE, "/tools/webcap_titles.py", "/output/" + tmp)
    return json.loads(out.stdout) if out.returncode == 0 else []


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def copy_out(name, host):
    """Copy a finished ZIM from the volume to OUT with docker cp; its sha256 must match on both sides. Returns the
    sha256, or None when there is no ZIM or the copy differs (the copy is then deleted; the volume keeps the ZIM)."""
    r = in_volume("sha256sum /output/" + shlex.quote(name))
    if r.returncode != 0:
        return None
    want = r.stdout.split()[0]
    box = "webcap-copy-" + re.sub(r"[^a-z0-9-]", "-", host)
    docker("rm", "-f", box)
    docker("create", "--name", box, "-v", f"{VOLUME}:/output", IMAGE)
    try:
        docker("cp", f"{box}:/output/{name}", str(OUT / name))
    finally:
        docker("rm", "-f", box)
    if not (OUT / name).exists() or sha256(OUT / name) != want:
        (OUT / name).unlink(missing_ok=True)
        return None
    in_volume("rm -f /output/" + shlex.quote(name))
    return want


def crawl_seeds(seeds):
    """The seed addresses, each page once: two sources often name the same page (".../aim_html/" and
    ".../aim_html/index.html"), and the crawler then records the second as a duplicate ("revisit"), which warc2zim
    refuses as the main page (www.faa.gov, 12-04). The first seed is the ZIM's main page."""
    out, seen = [], set()
    for s in seeds:
        u = urlsplit(s["url"])
        key = (u.netloc.lower(), re.sub(r"/index\.html?$", "/", u.path or "/").rstrip("/"), u.query)
        if key not in seen:
            seen.add(key)
            out.append(s["url"])
    return out


def capture(key, retry=True):
    with LOCK:
        site = load()["sites"][key]
    host = site.get("of", key)  # a part capture (`<host>#2`) crawls its parent's host
    tag = re.sub(r"[^a-z0-9-]", "-", key)
    seeds = site["seeds"]
    if site.get("kept"):  # an earlier failed attempt's crawl: this attempt crawls afresh
        in_volume("rm -rf /output/" + shlex.quote(site["kept"]))
        shutil.rmtree(OUT / site["kept"], ignore_errors=True)  # from before the volume (12-03)
    limit = min(4000, 400 * len(seeds))
    (OUT / "logs").mkdir(parents=True, exist_ok=True)
    log = OUT / "logs" / f"{key.replace('#', '-')}.log"
    month = datetime.now().strftime("%Y-%m")
    zim = OUT / f"{site['name']}_{month}.zim"
    ids = ", ".join(s["id"] for s in seeds)
    cmd = [str(DOCKER_BIN / "docker.exe"), "run", "--rm", "--name", "webcap-" + tag,
           "-v", f"{VOLUME}:/output", IMAGE, "zimit",
           "--seeds", ",".join(crawl_seeds(seeds)), "--scopeType", "custom",
           "--scopeIncludeRx", include_rx(host, seeds), "--depth", "3",
           "--name", site["name"], "--title", host[:30],
           "--description", f"{len(seeds)} BASTION library sources from {host}, captured {month}"[:80],
           "--long-description", f"Captured with zimit for BASTION's offline library. Sources: {ids}"[:4000],
           "-w", "2", "--pageLimit", str(limit), "--sizeSoftLimit", str(4 * 10**9), "--timeSoftLimit", str(6 * 3600),
           "--blockRules", MEDIA_BLOCK, "--behaviors", "autofetch,autoscroll,siteSpecific",  # no autoplay: no video
           "--userAgentSuffix", "+Zimit", "--keep"]  # --keep: the crawl stays for a failed ZIM step; removed on success
    skip = ["^" + re.escape(x["url"]) + "$" for x in site.get("exclude", [])]  # pages whose title stops libzim
    skip += site.get("skipRx", [])  # reviewed: addresses that forward off the site (heat.gov's news items, 12-04)
    if skip:
        cmd += ["--scopeExcludeRx", "|".join(skip)]
    t0 = time.time()
    with open(log, "w", encoding="utf-8") as fh:
        p = subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT, env=DOCKER_ENV)
        died = None
        while p.poll() is None:  # zimit 3.2 hangs after warc2zim fails (seen 12-03): stop the container 2 min on
            time.sleep(15)
            tail = log.read_text(encoding="utf-8", errors="replace")[-5000:]
            if "Traceback (most recent call last)" in tail or time.time() - t0 > 8 * 3600:
                died = died or time.time()
                if time.time() - died > 120:
                    docker("kill", cmd[4])
        rc = p.wait()
    text = log.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"Output to tempdir: /output/(\.tmp\w+)", text)
    tmp = m.group(1) if m else None
    in_volume(f"rm -rf /output/{shlex.quote(zim.name)}*.tmp")  # libzim's unfinished files (the index is a folder)
    if rc != 0 and tmp and retry and "Too much loss of data during title indexing" in text:
        bad = bad_titles(tmp)  # openzim/warc2zim#460: leave those pages out and crawl again, once
        if bad:
            in_volume("rm -rf /output/" + tmp)
            with LOCK:
                d = load()
                d["sites"][key]["exclude"] = bad
                save(d)
            print(f"{key:40} leaving out {len(bad)} page(s) whose title stops libzim; crawling again", flush=True)
            return capture(key, retry=False)
    stats = {}
    for line in text.splitlines():
        if '"Crawl statistics"' in line:
            try:
                det = json.loads(line)["details"]
                stats = {k: det.get(k) for k in ("crawled", "total", "failed", "excluded")}
                stats["limitHit"] = (det.get("limit") or {}).get("hit")
            except Exception:
                pass
    res = {"exit": rc, "minutes": round((time.time() - t0) / 60, 1), "captured": date.today().isoformat(), **stats,
           "pageLimit": limit}
    digest = copy_out(zim.name, tag)
    if digest:
        res.update(zim=zim.name, bytes=zim.stat().st_size, sha256=digest)
    if tmp and rc == 0 and digest:
        in_volume("rm -rf /output/" + tmp)
    elif tmp:
        res["kept"] = tmp  # the crawl, in the volume, for a person to look at or convert again
    with LOCK:
        d = load()
        d["sites"][key].pop("kept", None)
        d["sites"][key].pop("zimCheck", None)  # a new ZIM: verify checks it again
        d["sites"][key].pop("offsite", None)
        d["sites"][key].update(res)
        save(d)
    print(f"{key:40} exit {rc}  {stats.get('crawled')} pages, {stats.get('failed')} failed  "
          f"{(res.get('bytes') or 0) / 1e6:.0f} MB  {res['minutes']} min", flush=True)


def again(hosts):
    """Capture these sites again: the record of their ZIM moves to `previous` (the file stays, and is replaced when
    the new capture is copied out under the same name)."""
    d = load()
    for h in hosts:
        site = d["sites"][h]
        if site.get("zim"):
            site["previous"] = {k: site.pop(k) for k in ("zim", "bytes", "sha256", "zimCheck", "offsite") if k in site}
            print(f"{h:40} will be captured again")
    save(d)


def run(only=None):
    d = load()
    todo = [h for h, v in d["sites"].items() if not v.get("zim") and not v.get("retired") and (not only or h in only)]
    todo.sort(key=lambda h: len(d["sites"][h]["seeds"]))  # small sites first: early results show problems early
    print(f"{len(todo)} sites to capture", flush=True)
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(capture, todo))


BLOCKED = re.compile(r"access denied|request blocked|are you a robot|captcha|forbidden|enable javascript and cookies"
                     r"|attention required|unusual traffic|page not found|404 not found", re.I)


REFRESH = re.compile(r"""(?is)<meta[^>]+http-equiv=["']?refresh["']?[^>]+content=["']?\s*\d+\s*;\s*url=([^"'>\s]+)""")


def text_of(raw, htmlmod):
    """A page's reading text: no scripts, styles, menus, headers or footers."""
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", re.sub(
        r"(?is)<(script|style|nav|header|footer)\b.*?</\1>", " ", raw))))


def under(a, url, htmlmod, need=3):
    """Pages under a site source's folder that carry text (300 characters or more), counted up to `need`. A frameset
    or a short contents page is judged by the pages it leads to (USBR's Water Measurement Manual and NIST's e-Handbook
    are framesets; USGS's booklets open on a contents page, 12-04). A script-only site has none: its pages are as thin
    as its front page, since the ZIM keeps the page as served and the phone reads that text."""
    u = urlsplit(prefix(url))
    want = (u.netloc + u.path, "-/" + u.netloc + u.path)
    n = 0
    for i in range(a.all_entry_count):
        e = a.get_entry_by_id(i)
        if e.is_redirect or not e.path.startswith(want):
            continue
        item = e.get_item()
        if "html" in item.mimetype and len(text_of(bytes(item.content).decode("utf-8", "replace"), htmlmod)) >= 300:
            n += 1
            if n >= need:
                break
    return n


GOV = re.compile(r"\.(gov|mil)(\.[a-z]{2})?$")


def offsite(a, host, htmlmod):
    """Pages with text from other, non-government sites. The phone gives a ZIM one tier, from its name, so another
    publisher's pages in it would take this site's tier (heat.gov's news items forward to grist.org articles, 12-04).
    Embeds (videos, maps, CAPTCHA frames) carry no text and are not counted."""
    out = {}
    for i in range(a.all_entry_count):
        e = a.get_entry_by_id(i)
        h = e.path.removeprefix("-/").split("/", 1)[0].lower()
        if e.is_redirect or h == host or "." not in h or GOV.search(h):
            continue
        item = e.get_item()
        if "html" in item.mimetype and len(text_of(bytes(item.content).decode("utf-8", "replace"), htmlmod)) >= 300:
            out[h] = out.get(h, 0) + 1
    return out


def page_check(a, entry, htmlmod, hops=3):
    """A source's page in the ZIM: ok with its text length, thin, or a block or error page. A page that only forwards
    (the site's own <meta http-equiv="refresh">, e.g. CDC's anthrax/index.html to about/index.html) is judged by the
    page it forwards to, which must be in the ZIM too."""
    item = (entry.get_redirect_entry() if entry.is_redirect else entry).get_item()
    if "html" not in item.mimetype:
        return f"ok ({item.mimetype})"
    raw = bytes(item.content).decode("utf-8", "replace")
    m = REFRESH.search(re.sub(r"(?is)<script\b.*?</script>", " ", raw))
    if m and hops:
        target = urljoin("http://zim/" + entry.path, htmlmod.unescape(m.group(1)))[len("http://zim/"):].split("#")[0]
        if not a.has_entry_by_path(target):
            return f"forwards to {target.removeprefix('-/')}, which is not in the ZIM"
        return page_check(a, a.get_entry_by_path(target), htmlmod, hops - 1)
    text = text_of(raw, htmlmod)
    b = BLOCKED.search(text[:3000]) if len(text) < 3000 else None
    return (f"blocked or error page: '{b.group(0)}'" if b else
            f"thin: {len(text)} characters" if len(text) < 300 else f"ok ({len(text)} characters)")


def verify():
    from libzim.reader import Archive
    import html as htmlmod
    d = load()
    for host, site in d["sites"].items():
        if not site.get("zim"):
            continue
        a = Archive(str(OUT / site["zim"]))
        if site.get("zimCheck") != "ok":  # libzim's MD5 of the whole file; a new capture clears it
            site["zimCheck"] = "ok" if a.has_checksum and a.check() else "checksum failed"
        if site["zimCheck"] != "ok":
            print(f"{host:40} ZIM checksum failed")
            continue
        if "offsite" not in site:
            site["offsite"] = offsite(a, site.get("of", host), htmlmod)
        if site["offsite"]:
            print(f"{host:40} OFF-SITE pages with text (the ZIM's tier would cover them): {site['offsite']}")
        for s in site["seeds"]:
            u = urlsplit(s["url"])
            path = u.netloc + (u.path or "/") + (("?" + u.query) if u.query else "")
            entry = None
            for p in (path, path.rstrip("/"), path + "index.html" if path.endswith("/") else path + "/"):
                p = "-/" + p if a.has_entry_by_path("-/" + p) else p  # zimit 3.2 stores pages as -/<host>/<path>
                if a.has_entry_by_path(p):
                    entry = a.get_entry_by_path(p)
                    break
            if entry is None:
                s["check"] = "not in the ZIM"
                continue
            s["check"] = page_check(a, entry, htmlmod)
            if s["check"].startswith("thin") and s["scope"] == "site" and under(a, s["url"], htmlmod) >= 3:
                s["check"] = f"ok (its own page is {s['check']}; pages under it carry the text)"
        bad = [s["id"] for s in site["seeds"] if not s.get("check", "").startswith("ok")]
        print(f"{host:40} {len(site['seeds']) - len(bad)}/{len(site['seeds'])} ok" + (f"  check: {bad}" if bad else ""))
    for key, part in d["sites"].items():  # a source its part captured counts for its parent too
        parent = d["sites"].get(part.get("of") or "")
        if not parent or not part.get("zim"):
            continue
        got = {(s["id"], s["url"]): s.get("check", "") for s in part["seeds"]}
        for s in parent["seeds"]:
            c = got.get((s["id"], s["url"]), "")
            if not s.get("check", "").startswith("ok") and c.startswith("ok"):
                s["check"] = f"ok in {part['zim']}: {c}"
                print(f"{part['of']:40} {s['id']} captured by {key}")
    save(d)


def parts():
    """After verify: each site's sources that its ZIM lacks ("not in the ZIM") get a part capture of their own. A part
    whose sources change is captured again; one no longer needed (its parent now has them all) is removed."""
    d = load()
    for host in [h for h, v in d["sites"].items() if v.get("zim") and not v.get("of")]:
        site, key = d["sites"][host], host + "#2"
        part = d["sites"].get(key)
        held = ({(s["id"], s["url"]) for s in part["seeds"] if s.get("check", "").startswith("ok")}
                if part and part.get("zim") else set())  # sources the part already holds stay with it
        missing = [{k: v for k, v in s.items() if k != "check"} for s in site["seeds"]
                   if s.get("check") == "not in the ZIM" or (s["id"], s["url"]) in held
                   or (s.get("check", "").startswith("ok in ") and (s["id"], s["url"]) in held)]
        if not missing:
            if part and not part.get("zim"):
                del d["sites"][key]
            continue
        if part and [(s["id"], s["url"]) for s in part["seeds"]] == [(s["id"], s["url"]) for s in missing]:
            continue
        d["sites"][key] = {"of": host, "name": site["name"] + "_part2", "seeds": missing}
        print(f"{key:40} {len(missing)} source(s): {', '.join(s['id'] for s in missing)}")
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
    elif cmd == "parts":
        parts()
    elif cmd == "again" and len(sys.argv) > 2:
        again(sys.argv[2].split(","))
    else:
        sys.exit(__doc__)
