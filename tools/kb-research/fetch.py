"""Library rebuild step 3: download and verify the sources that are single files (kb-research, owner 2026-12-02).

Reads the review list (docs/kb-research/review/sources.json) and the checked gap fills and re-checks
(docs/kb-research/gapfill/gapfill.json). Downloads every included source whose address is a file (PDF, EPUB, ZIP,
CSV, 7z) into tools/kit/library/files/<id>/ (never committed), then verifies it:
  - the bytes are what the name says (a PDF opens and has pages; a ZIP/EPUB passes its CRC test; a 7z header is intact)
  - SHA-256, and for files recovered from the Internet Archive, that it equals the checksum recorded at re-check
  - the edition: a year named in the record's edition appears in the first pages (edCheck: match / mismatch / no-year)
Writes docs/kb-research/library/manifest.json (committed). Resumable: a file already verified is not fetched again.

Sites that refuse scripts: the file comes from the Internet Archive's capture that browser_check.py proved byte for byte
identical to the publisher's live file (read in the app's browser pane; owner approved 2026-12-03); its record keeps the
publisher's address (publisherUrl) and that check (liveCheck). Kiwix ZIMs: zims.py. The client name is generic; no
browser is imitated. One request at a time per host.

Reviewed corrections in docs/kb-research/library/overrides.json come before the finder's choice (resolve.py).

    python tools/kb-research/fetch.py [--limit N] [--only ID,ID] [--max-mb 2000] [--verify-all] [--prune]
"""
import hashlib, json, re, ssl, sys, threading, time, urllib.error, urllib.parse, urllib.request, zipfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "docs" / "kb-research"
STORE = ROOT / "tools" / "kit" / "library" / "files"
MANIFEST = KB / "library" / "manifest.json"
UA = "BASTION-library-fetch/1.0 (offline reference kit; one request at a time per host)"
EXT = (".pdf", ".epub", ".zip", ".csv", ".7z", ".txt", ".tar.gz", ".gz")
HOST_GAP = 2.0  # seconds between requests to the same host

# Hosts whose chain Python cannot build from the Windows store (2026-12-04): armypubs.army.mil's edge at
# 214.48.244.62 sends no intermediate (browsers fetch it from the certificate's AIA address; Python does not), and
# Windows holds DigiCert Global Root G2 only after something asks for it. Such a host is verified against its CA's own
# certificates alone, full verification and host name check kept: the intermediate from DigiCert's AIA address
# (SHA-256 95:88:EF:74…F6:14, the same bytes the publisher's other edges send) and the root from Mozilla's bundle
# (SHA-256 CB3CCBB7…AB1CB5F, DigiCert's published fingerprint). Mixing them into the Windows store fails: OpenSSL
# then builds the chain through another certificate in that store with the same name.
CERTS = Path(__file__).resolve().parent / "certs"
HOST_CAS = {"armypubs.army.mil": ["DigiCertGlobalRootG2.pem", "DigiCertEVRSACAG2.pem"]}
TLS = {}
for _host, _pems in HOST_CAS.items():
    TLS[_host] = ssl.create_default_context(cafile=str(CERTS / _pems[0]))
    for _pem in _pems[1:]:
        TLS[_host].load_verify_locations(cafile=str(CERTS / _pem))

PDF_LOCK = threading.Lock()
host_lock = defaultdict(threading.Lock)
host_last = defaultdict(float)


def is_file_url(u):
    path = (u or "").lower().split("?")[0].split("#")[0]
    return u.startswith(("https://", "http://")) and " " not in u and path.endswith(EXT)


def jobs():
    """One job per file: (source id, url, file name, expected sha256 or None, edition text, title)."""
    out = []
    # Reviewed corrections come first: a source listed there is fetched only as listed, or not at all.
    over = json.loads((KB / "library" / "overrides.json").read_text(encoding="utf-8"))["sources"]
    rows = {x["id"]: x for x in json.loads((KB / "review" / "sources.json").read_text(encoding="utf-8"))}
    for sid, o in over.items():
        x = rows.get(sid, {})
        names = o.get("names") or []  # optional: a readable name for each file, when the address has none
        shas = o.get("sha256") or []  # optional: the live file's SHA-256 read in the browser pane (an archive copy)
        for k, u in enumerate(o.get("files", [])):
            out.append((sid, u, names[k] if k < len(names) else None, (shas[k] if k < len(shas) else None) or None,
                        x.get("ed") or "", x.get("ti") or ""))
    seen = set(over)
    # Files from sites that refuse scripts: the Internet Archive's capture that is byte for byte the file the publisher
    # serves now, as read in the browser pane (browser_check.py). The live SHA-256 is the checksum the copy must match.
    gfr = {("RC-" if r.get("sourceIds") else "GF-") + r["id"]: r
           for r in json.loads((KB / "gapfill" / "gapfill.json").read_text(encoding="utf-8"))}
    bc = KB / "library" / "browser-checked.json"
    for f in json.loads(bc.read_text(encoding="utf-8"))["files"] if bc.exists() else []:
        live = f.get("live") or {}
        if f["id"] in over or not f.get("archive") or not live.get("sha256"):
            continue
        x, g = rows.get(f["id"], {}), gfr.get(f["id"], {})
        out.append((f["id"], f["archive"]["url"], None, live["sha256"], x.get("ed") or g.get("edition") or "",
                    x.get("ti") or g.get("title") or ""))
        VIA[f["archive"]["url"]] = {"publisherUrl": live.get("final") or f["url"],
                                    "liveCheck": f"identical to the publisher's file read {live['checked']} "
                                                 f"(last modified {live.get('lastModified') or 'not given'})"}
        seen.add(f["id"])
    for r in json.loads((KB / "gapfill" / "gapfill.json").read_text(encoding="utf-8")):
        if r.get("verdict") != "include" or "zim" in str(r.get("format") or "").lower():
            continue
        rid = ("RC-" if r.get("sourceIds") else "GF-") + r["id"]
        if rid in seen:
            continue
        if r.get("files"):
            for f in r["files"]:
                out.append((rid, f["archive"], f["name"], f["sha256"], r.get("edition") or "", r.get("title") or ""))
        elif is_file_url(r.get("download") or ""):
            out.append((rid, r["download"], None, None, r.get("edition") or "", r.get("title") or ""))
        seen.add(rid)
    for x in rows.values():
        if x["id"] in seen or x["id"].startswith(("GF-", "RC-")) or "fails the 'latest only' rule" in x["why"].lower():
            continue  # (the last: kept in the review only for the owner to decide on; not the latest edition)
        if x.get("ln") == "ok" and is_file_url(x.get("url") or ""):
            out.append((x["id"], x["url"], None, None, x.get("ed") or "", x.get("ti") or ""))
            seen.add(x["id"])
    # Files found behind landing pages (resolve.py), accepted only when clearly the source's own file.
    res = KB / "library" / "resolved.json"
    for r in json.loads(res.read_text(encoding="utf-8"))["sources"] if res.exists() else []:
        if r["id"] not in rows or r["id"] in seen:
            continue
        x = rows[r["id"]]
        if r["status"] == "accepted":
            out.append((x["id"], r["file"], None, None, x.get("ed") or "", x.get("ti") or ""))
        elif r["status"] == "chapters" and r.get("ownPage"):  # a book in chapters, on the book's own page
            for u in r["parts"]:
                out.append((x["id"], u, None, None, x.get("ed") or "", x.get("ti") or ""))
    # Two review rows for one book (e.g. Emergency War Surgery and one of its chapters): fetch the file once, under
    # the first row; the library step maps the others to it (DUPLICATES).
    first, keep = {}, []
    for j in out:
        if j[1] in first and first[j[1]] != j[0]:
            DUPLICATES.setdefault(j[0], first[j[1]])
            continue
        first.setdefault(j[1], j[0])
        keep.append(j)
    return place(keep, rows)


DUPLICATES = {}  # source id -> the source id whose download it shares
VIA = {}  # Internet Archive address -> the publisher's address and the live check it was matched against


def readable(s, n):
    """A file or folder name a person can read: no characters Windows or Android refuse, cut at a word."""
    s = re.sub(r"\s*:\s+", " - ", s or "")  # "Technical Guide No. 44: Bed Bugs" -> "... No. 44 - Bed Bugs"
    s = re.sub(r"\s+", " ", re.sub(r'[<>:"/\\|?*\x00-\x1f]', " ", s)).strip(" .")
    if len(s) > n:
        s = s[:n].rsplit(" ", 1)[0].rstrip(" ,;:-–(")
    return s or "Untitled"


def title_name(t, n):
    """A title as a name: when too long, first drop the asides in brackets, and never end inside one."""
    if len(t or "") > n:
        t = re.sub(r"\s*\([^()]*\)", "", t)
    t = readable(t, n)
    if t.count("(") > t.count(")"):
        t = t[: t.rfind("(")].rstrip(" ,;:-–") or t
    return t


def edition_year(edition):
    # dates of a copy, not of the text: captured, posted, a Project Gutenberg release (a 1917 book released in 2025)
    ed = re.sub(r"(?i)\b(captured|served|posted|updated|dated|read|accessed|checked|download\w*|page|PG release)\b"
                r"[^;,.)]{0,40}", " ", edition or "")
    m = re.search(r"\b(1[89]\d\d|20[0-3]\d)\b", ed)
    return m.group(1) if m else ""


def place(jobs_, rows):
    """Where each file lives, named for people (owner 12-03: "renamed to a better name instead of weird names used
    for downloads"): <subject>/<title> (<year>).pdf, and a book in several files gets a folder of numbered parts.
    The download address stays in the manifest. Paths stay under Windows' 260 characters (long paths are off)."""
    gf = {("RC-" if r.get("sourceIds") else "GF-") + r["id"]: r
          for r in json.loads((KB / "gapfill" / "gapfill.json").read_text(encoding="utf-8"))}
    parts = defaultdict(list)
    for j in jobs_:
        parts[j[0]].append(j)
    used, out = {}, []
    for sid, js in parts.items():
        x, g = rows.get(sid, {}), gf.get(sid, {})
        subject = readable(x.get("d") or g.get("domain") or "Other", 40)  # the longest subject is 37
        title = title_name(js[0][5] or sid, 60 if len(js) > 1 else 70)
        year = edition_year(js[0][4])
        base = title + (f" ({year})" if year and year not in title else "")
        key = f"{subject}/{base}".lower()
        if used.setdefault(key, sid) != sid:  # two sources with the same title: keep both, told apart by id
            base += f" [{sid}]"
        for i, j in enumerate(js, 1):
            raw = j[2] or urllib.parse.unquote(j[1].split("?")[0].split("#")[0].rstrip("/").split("/")[-1])
            ext = next((e for e in (".tar.gz",) + EXT if raw.lower().endswith(e)), "")
            if len(js) == 1:
                rel = f"{subject}/{base}{ext}"
            else:
                stem = readable(raw[: len(raw) - len(ext)].replace("_", " "), 45)
                if stem.lower() in ("content", "download", "file", "view", "pdf") or stem.isdigit():
                    stem = f"Part {i}"
                rel = f"{subject}/{base}/{i:02d} {stem}{ext}"
            out.append(j + (rel,))
    return out


def on_disk(rel):
    """The file for a job, with the extension added on download when the address had none (WHO, OSTI)."""
    p = STORE / rel
    for c in (p,) + tuple(p.with_name(p.name + "." + k) for k in ("pdf", "epub", "zip")):
        if c.exists():
            return c
    return None


def fetch(url):
    host = url.split("/")[2]
    with host_lock[host]:
        wait = HOST_GAP - (time.time() - host_last[host])
        if wait > 0:
            time.sleep(wait)
        # Some publishers put spaces in file names (Army: "ARN17834_ATP 4-02x2 FINAL WEB.pdf"): escape them.
        req = urllib.request.Request(urllib.parse.quote(url, safe=":/?&=%#+,;@!$'()*~"), headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=600, context=TLS.get(host)) as r:
                return r.read(), r.headers.get("Content-Type", ""), None
        except urllib.error.HTTPError as e:
            return None, "", f"HTTP {e.code}"
        except Exception as e:  # network errors are recorded, not raised
            return None, "", type(e).__name__ + ": " + str(e)[:120]
        finally:
            host_last[host] = time.time()


def first_text(path, data):
    """Kind check plus the first pages' text (for the edition check)."""
    name = path.name.lower()
    if data[:4] == b"%PDF" or name.endswith(".pdf"):
        import pypdfium2 as pdfium
        with PDF_LOCK:  # PDFium is not thread-safe: two documents at once fail with "Data format error"
            pdf = pdfium.PdfDocument(data)
            try:
                # The first six pages and the last two: imprint and edition notes sit on either side.
                pages = sorted(set(range(min(6, len(pdf)))) | set(range(max(0, len(pdf) - 2), len(pdf))))
                text = " ".join(pdf[i].get_textpage().get_text_range() for i in pages)
                return "pdf", len(pdf), re.sub(r"\s+", " ", text)
            finally:
                pdf.close()
    if data[:2] == b"PK":
        with zipfile.ZipFile(path) as z:
            bad = z.testzip()
            if bad:
                raise ValueError("zip CRC failed: " + bad)
            return ("epub" if name.endswith(".epub") else "zip"), len(z.namelist()), " ".join(z.namelist()[:20])
    if data[:6] == b"7z\xbc\xaf\x27\x1c":
        import struct, zlib
        off, size, crc = struct.unpack("<QQI", data[12:32])
        if zlib.crc32(data[12:32]) != struct.unpack("<I", data[8:12])[0] or len(data) != 32 + off + size \
                or zlib.crc32(data[32 + off:32 + off + size]) != crc:
            raise ValueError("7z header or length check failed")
        return "7z", None, ""
    if data[:2] == b"\x1f\x8b":
        import gzip, io
        with gzip.GzipFile(fileobj=io.BytesIO(data)) as g:  # read to the end in pieces: checks the CRC, little memory
            head = g.read(600)
            while g.read(1 << 24):
                pass
        return "gzip", None, head.decode("utf-8", "replace")
    head = data[:2000].decode("utf-8", "replace")
    if "<html" in head.lower():
        raise ValueError("an HTML page, not the file")
    return "text", None, head


ORDINAL = r"(first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth|\d+(st|nd|rd|th))"


def ed_check(edition, text):
    """Does the file show the edition the record names? A year or an ordinal edition ("Sixth Edition") must appear
    in the pages read. Years that only say when something was captured, posted or read are not the edition."""
    ed = re.sub(r"(?i)\b(captured|served|posted|updated|dated|read|accessed|checked|download\w*|page)\b[^;,.)]{0,40}",
                " ", edition or "")
    years = set(re.findall(r"\b(19[5-9]\d|20[0-3]\d)\b", ed))
    ords = {m.group(0).lower() for m in re.finditer(ORDINAL + r"\s+edition", ed, re.I)}
    if not years and not ords:
        return "no-year"
    low = spell(text.lower())
    if any(y in text for y in years) or any(spell(o) in low for o in ords):
        return "match"
    return "mismatch"


WORDS = "first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth".split()


def spell(s):
    """'2nd edition' and 'Second Edition' are the same edition: write ordinals as words."""
    return re.sub(r"\b(\d{1,2})(st|nd|rd|th)\b", lambda m: WORDS[int(m.group(1)) - 1] if 0 < int(m.group(1)) <= 12
                  else m.group(0), s)


def run(job, max_mb):
    sid, url, name, want, edition, title, rel = job
    dest = on_disk(rel) or STORE / rel
    rec = {"id": sid, "title": title[:160], "url": url, "file": dest.relative_to(STORE).as_posix(),
           "edition": edition[:200], "fetched": date.today().isoformat(), **VIA.get(url, {})}
    fresh = not dest.exists()
    if not fresh:
        data = dest.read_bytes()
    else:
        data, ctype, err = fetch(url)
        if err:
            return {**rec, "status": "fetch-error", "detail": err}
        if len(data) > max_mb * 1e6:
            return {**rec, "status": "too-large", "bytes": len(data)}
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    rec.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    if want and rec["sha256"] != want:
        return {**rec, "status": "checksum-mismatch", "expected": want}
    try:
        if not data:
            raise ValueError("empty response")
        kind, parts, text = first_text(dest, data)
    except Exception as e:
        if fresh:  # a block page or empty body just downloaded is not kept: the next run tries again
            dest.unlink(missing_ok=True)
        # A file already on disk is never deleted here: a failed check is reported for a person to look at.
        return {**rec, "status": "bad-file", "detail": str(e)[:160]}
    if kind in ("pdf", "epub", "zip") and not dest.name.lower().endswith("." + kind):
        # WHO's repository serves files as ".../content" and OSTI as ".../6852629": name them by what they are.
        new = dest.with_name(dest.name + "." + kind)
        dest.replace(new)
        dest = new
        rec["file"] = dest.relative_to(STORE).as_posix()
    # Data files (archives, tables) carry no edition statement: their edition is the capture date in the record.
    rec.update(kind=kind, parts=parts, first=text[:400],
               edCheck=ed_check(edition, text) if kind in ("pdf", "epub") or (kind == "text" and "," not in text[:200])
               else "data-file")
    # Is it the right document? Share of the title's words found in the first pages (low = check by hand).
    tw = {w for w in re.findall(r"[a-z]{4,}", title.lower())} - {"with", "from", "that", "this", "guide", "manual"}
    if tw and kind in ("pdf", "text"):
        low = text.lower()
        rec["titleWords"] = round(sum(w in low for w in tw) / len(tw), 2)
    rec["status"] = "ok"
    return rec


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    limit = int(args[args.index("--limit") + 1]) if "--limit" in args else None
    only = set(args[args.index("--only") + 1].split(",")) if "--only" in args else None
    max_mb = float(args[args.index("--max-mb") + 1]) if "--max-mb" in args else 2000
    todo = [j for j in jobs() if not only or j[0] in only]
    done = {}
    if MANIFEST.exists():
        done = {(m["id"], m["url"]): m for m in json.loads(MANIFEST.read_text(encoding="utf-8"))["files"]}
    # Files already downloaded move to their place (a name change, or the first run after plain names, 12-03).
    moved = 0
    for j in todo:
        m = done.get((j[0], j[1]))
        old = on_disk(m["file"]) if m and m.get("file") else None  # (".../content" may be on disk as content.pdf)
        if not old or on_disk(j[6]):
            continue
        new = STORE / j[6]
        if old.suffix.lower() in (".pdf", ".epub", ".zip") and not new.name.lower().endswith(old.suffix.lower()):
            new = new.with_name(new.name + old.suffix.lower())
        new.parent.mkdir(parents=True, exist_ok=True)
        old.replace(new)
        m["file"] = new.relative_to(STORE).as_posix()
        moved += 1
    if moved:
        print(f"moved {moved} files to their plain names", flush=True)
    if "--prune" in args and not only:
        # Files and records no current job asks for (the finder or a reviewed override chose another file, or the
        # source was dropped) are removed: they are public downloads, fetched again if ever needed.
        want = {(j[0], j[1]) for j in todo}
        names = set()
        for j in todo:
            names |= {j[6]} | {f"{j[6]}.{k}" for k in ("pdf", "epub", "zip")}
        # Never remove a file a kept record points to, even if the job's name and the record disagree: stop instead.
        kept = {on_disk(m["file"]).relative_to(STORE).as_posix() for k, m in done.items()
                if k in want and m.get("file") and on_disk(m["file"])}
        if kept - names:
            sys.exit(f"prune stopped: {len(kept - names)} kept records point to files outside the plan, e.g. "
                     f"{sorted(kept - names)[0]}")
        gone = [k for k in done if k not in want]
        for k in gone:
            del done[k]
        removed = 0
        for p in STORE.rglob("*"):
            if p.is_file() and p.relative_to(STORE).as_posix() not in names:
                p.unlink()
                removed += 1
        for d in sorted((d for d in STORE.rglob("*") if d.is_dir()), key=lambda d: -len(d.parts)):
            if not any(d.iterdir()):
                d.rmdir()
        print(f"pruned {len(gone)} records and {removed} files no source asks for", flush=True)
    if "--verify-all" not in args:  # --verify-all re-checks files already on disk (no new download)
        todo = [j for j in todo if done.get((j[0], j[1]), {}).get("status") != "ok"]
    if limit:
        todo = todo[:limit]
    print(f"{len(todo)} files to fetch; {sum(1 for m in done.values() if m.get('status') == 'ok')} already verified",
          flush=True)
    lock = threading.Lock()

    def save():
        MANIFEST.parent.mkdir(parents=True, exist_ok=True)
        files = sorted(done.values(), key=lambda m: (m["id"], m["url"]))
        summary = defaultdict(int)
        for m in files:
            summary[m["status"]] += 1
            if m.get("edCheck"):
                summary["edition " + m["edCheck"]] += 1
        MANIFEST.write_text(json.dumps({"updated": date.today().isoformat(), "summary": dict(summary),
                                        "bytes": sum(m.get("bytes") or 0 for m in files if m["status"] == "ok"),
                                        "duplicates": dict(sorted(DUPLICATES.items())), "files": files},
                                       indent=1, ensure_ascii=False) + "\n",
                            encoding="utf-8", newline="\n")

    def one(j):
        rec = run(j, max_mb)
        with lock:
            done[(j[0], j[1])] = rec
            n = len([1 for m in done.values() if m["status"] == "ok"])
            print(f"{rec['status']:18} {rec.get('edCheck', ''):9} {rec['id']}  {rec['file'][:70]}", flush=True)
            if n % 10 == 0:
                save()

    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(one, todo))
    save()
    print(json.loads(MANIFEST.read_text(encoding="utf-8"))["summary"])


if __name__ == "__main__":
    main()
