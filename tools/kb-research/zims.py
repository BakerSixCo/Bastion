"""Library rebuild step 3: download the planned Kiwix ZIMs and verify them (kb-research).

The list below is the plan's ZIMs (review list and gap fills) that are not already current in tools/kit/, at the newest
file in Kiwix's catalogue (docs/kb-research/kiwix-catalog.json, read 2026-12-03). Each file goes to
tools/kit/library/zim/ (never committed; nothing here copies it to a phone), one at a time, resuming a partial file.
Verified by the SHA-256 Kiwix publishes beside the file (<url>.sha256) or, for the Internet Archive copy, the SHA-1 in
the item's file list; and by the ZIM header's magic number. Writes docs/kb-research/library/zims.json.

Left out, with reasons: armypubs_en_all_2024-12 (a December 2024 snapshot that mixes superseded editions; the current
Army publications are fetched one by one), gutenberg_en_all (221 GB: does not fit; per-subject ZIMs to be chosen).
Already current in tools/kit/: appropedia, energypedia, ifixit, medlineplus.gov, nhs.uk medicines, wwwnc.cdc.gov,
wikipedia_en_medicine (WikiMed), wiktionary, wikivoyage.

    python tools/kb-research/zims.py [--only NAME,NAME]
"""
import hashlib, json, re, sys, time, urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "tools" / "kit" / "library" / "zim"
MANIFEST = ROOT / "docs" / "kb-research" / "library" / "zims.json"
UA = "BASTION-library-fetch/1.0 (offline reference kit; one request at a time per host)"
KIWIX = "https://download.kiwix.org/zim/"

# (file, Kiwix folder, review/gap-fill source ids)
WANT = [
    ("wikipedia_en_all_nopic_2026-06.zim", "wikipedia", ["GF-wikipedia-en"]),
    ("mdwiki_en_all_maxi_2025-11.zim", "other", ["GF-mdwiki-zim", "F0108"]),
    ("wikibooks_en_all_nopic_2026-10.zim", "wikibooks", ["GF-wikibooks-en"]),
    ("wikisource_en_all_nopic_2026-09.zim", "wikisource", ["GF-wikisource-en"]),
    ("wikiversity_en_all_nopic_2026-11.zim", "wikiversity", ["GF-wikiversity-en"]),
    ("vikidia_en_all_nopic_2026-09a.zim", "vikidia", ["GF-vikidia-en"]),
    ("phet_en_all_2026-11.zim", "phet", ["GF-phet-simulations"]),
    ("theworldfactbook_en_all_2026-02.zim", "other", ["GF-cia-world-factbook-2020", "F0893", "F1017"]),
    ("ready.gov_en_all_2026-10.zim", "zimit", ["F0321"]),
    ("beready.campaign.gov.uk_en_all_2026-11a.zim", "zimit", ["F0323"]),
]
# The plan's ZIMs already current in tools/kit/ (not downloaded again; coverage.py counts them as the new library's)
KEPT_IN_KIT = ["appropedia_en_all_maxi_2026-02.zim", "energypedia_en_all_nopic_2026-06.zim", "ifixit_en_all_2025-12.zim",
               "medlineplus.gov_en_all_2025-01.zim", "nhs.uk_en_medicines_2026-09b.zim", "wwwnc.cdc.gov_en_all_2024-11.zim",
               "wikipedia_en_medicine_nopic_2026-10.zim", "wiktionary_en_all_nopic_2026-11.zim",
               "wikivoyage_en_all_maxi_2026-09.zim"]
OSE = ("osewiki_en_all_2019-08.zim", "https://archive.org/download/osewiki_en_all_2019-08/",
       ["GF-open-source-ecology-wiki"])
ZIM_MAGIC = (72173914).to_bytes(4, "little")  # 0x044D495A, the first four bytes of every ZIM file


def get(url, start=0):
    h = {"User-Agent": UA}
    if start:
        h["Range"] = f"bytes={start}-"
    return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=120)


def expected(file, folder):
    if folder is None:  # Internet Archive item: SHA-1 from its file list
        xml = get(OSE[1] + "osewiki_en_all_2019-08_files.xml").read().decode("utf-8", "replace")
        m = re.search(r'<file name="' + re.escape(file) + r'".*?<sha1>([0-9a-f]{40})</sha1>', xml, re.S)
        return ("sha1", m.group(1)) if m else (None, None)
    txt = get(KIWIX + folder + "/" + file + ".sha256").read().decode().split()
    return ("sha256", txt[0]) if txt and re.fullmatch(r"[0-9a-f]{64}", txt[0]) else (None, None)


def fastest(url):
    """Kiwix lists its mirrors in <url>.meta4 (metalink). Time 8 MB from each and use the fastest: speeds differ
    tenfold (1.1 to 11.9 MB/s measured 2026-12-03). The publisher's checksum still decides whether the file is good."""
    if not url.startswith(KIWIX):
        return url
    try:
        meta = get(url + ".meta4").read().decode("utf-8", "replace")
    except Exception:
        return url
    best, rate = url, 0.0
    for m in [u for u in re.findall(r"<url[^>]*>(.*?)</url>", meta) if u.endswith(".zim")][:6]:
        try:
            t = time.time()
            with get(m, 0) as r:
                n = 0
                while n < 8 << 20 and time.time() - t < 20:
                    b = r.read(1 << 20)
                    if not b:
                        break
                    n += len(b)
            if n / (time.time() - t) > rate:
                best, rate = m, n / (time.time() - t)
        except Exception:
            continue
    print(f"  mirror {best.split('/')[2]} ({rate / 1e6:.1f} MB/s)", flush=True)
    return best


def download(url, dest):
    part = dest.with_suffix(dest.suffix + ".part")
    url = fastest(url)
    for attempt in range(8):
        have = part.stat().st_size if part.exists() else 0
        try:
            with get(url, have) as r:
                if have and r.status != 206:  # server ignored the range: start again
                    have = 0
                total = have + int(r.headers.get("Content-Length") or 0)
                with open(part, "ab" if have else "wb") as f:
                    last = time.time()
                    while True:
                        b = r.read(1 << 22)
                        if not b:
                            break
                        f.write(b)
                        if time.time() - last > 60:
                            print(f"  {dest.name}: {f.tell() / 1e9:.1f} of {total / 1e9:.1f} GB", flush=True)
                            last = time.time()
            if total and part.stat().st_size >= total:
                part.replace(dest)
                return None
        except Exception as e:  # dropped connection: resume from where the file stops
            print(f"  {dest.name}: {type(e).__name__} {str(e)[:80]}; resuming (try {attempt + 1})", flush=True)
            time.sleep(20)
    return "download did not finish after 8 tries"


def digest(path, algo):
    h = hashlib.new(algo)
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    only = set(args[args.index("--only") + 1].split(",")) if "--only" in args else None
    OUT.mkdir(parents=True, exist_ok=True)
    done = {z["file"]: z for z in json.loads(MANIFEST.read_text(encoding="utf-8"))["zims"]} if MANIFEST.exists() else {}
    items = [(f, KIWIX + d + "/" + f, d, ids) for f, d, ids in WANT] + [(OSE[0], OSE[1] + OSE[0], None, OSE[2])]
    for file, url, folder, ids in items:
        if only and file not in only or done.get(file, {}).get("status") == "ok":
            continue
        dest = OUT / file
        rec = {"file": file, "url": url, "sources": ids, "fetched": date.today().isoformat()}
        print(file, flush=True)
        algo, want = expected(file, folder)
        if not dest.exists():
            err = download(url, dest)
            if err:
                done[file] = {**rec, "status": "fetch-error", "detail": err}
                continue
        with open(dest, "rb") as f:
            magic = f.read(4)
        rec.update(bytes=dest.stat().st_size, sha256=digest(dest, "sha256"))
        got = rec["sha256"] if algo == "sha256" else digest(dest, algo) if algo else None
        if magic != ZIM_MAGIC:
            rec.update(status="bad-file", detail="no ZIM header")
        elif not want:
            rec.update(status="ok-unverified", detail="the publisher's checksum could not be read")
        elif got != want:
            rec.update(status="checksum-mismatch", expected=f"{algo} {want}")
        else:
            rec.update(status="ok", checked=f"{algo} matches the publisher's")
        print(f"  {rec['status']}  {rec['bytes'] / 1e9:.2f} GB", flush=True)
        done[file] = rec
        MANIFEST.write_text(json.dumps({"updated": date.today().isoformat(), "zims": sorted(done.values(),
                                        key=lambda z: z["file"])}, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
