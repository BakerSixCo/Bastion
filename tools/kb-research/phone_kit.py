"""Library rebuild step 5: put the library on a phone (owner 2026-12-04: "Begin doing what needs to be done").

BASTION reads three folders under Android/media/com.bastion.terminal/ (LibraryStore.importKit, ZimLibrary): zim/
(every .zim is opened and searched), docs/ (documents, OWN tier) and docs/reference/ (REFERENCE tier,
SourceTier.REFERENCE_DOCS_PROVENANCE). The kit on the PC is the old kit (tools/kit: *.zim, docs/, docs/reference/) plus
the new library (tools/kit/library: zim/ and web/ ZIMs; files/<subject>/[<source>/]<file>). One plan covers both:

- Every ZIM goes to zim/. Old kit documents keep their folder (coverage.json, step 4, carries them).
- New library documents: a government source (issuerType us-federal, us-state, foreign-government, intergovernmental;
  NGA's own files recovered from the Internet Archive) goes to docs/, any other (the gap fills: non-government,
  extension, public-domain mirrors) to docs/reference/, by the issuer type its source review recorded.
- A file inside a source folder keeps the folder's name in front ("<source> - <file>"); the same bytes go once (a new
  file identical to an old kit file stays under the old name); two different files with one name get the source id.
- Superseded editions (coverage.json status 'replaced', reviewed in supersedes.json) are not pushed. They are listed
  by SHA-256 in docs/retired.json, which BASTION reads to drop them from its library (kit documents only, never notes
  or the user's own imports), and their old files leave the phone's docs folder when the hash matches.
- Web captures that webcap.py retired (their sources are files now) leave the phone's zim/ folder when the hash
  matches ("retiredZims" in the plan).
- Left on the PC and listed: what the phone cannot import (over LibraryStore's 200 MB bulk limit; archives and data
  files) and every manifest entry that is not 'ok'.

Each file is written as <name>.part, its SHA-256 is computed on the phone, and only a match is renamed into place, so
BASTION never opens a half-copied ZIM; a file already there with the same size and hash is skipped, so a stopped push
resumes where it stopped.

    python -I tools/kb-research/phone_kit.py plan                      (writes tools/kit/phone-plan.json)
    python -I tools/kb-research/phone_kit.py push [--only docs|zim] [--sd] [--serial S]
"""
import argparse, hashlib, json, os, re, shlex, subprocess, sys, tempfile, time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "tools" / "kit"
LIBRARY = KIT / "library"
FILES = LIBRARY / "files"
KB = ROOT / "docs" / "kb-research"
LIB = KB / "library"
PLAN = KIT / "phone-plan.json"
HASHES = KIT / "phone-hashes.json"  # SHA-256 of kit files, by path, size and time (tools/kit is never committed)
PKG = "com.bastion.terminal"
MEDIA = f"/sdcard/Android/media/{PKG}"
ADB = Path(os.environ.get("LOCALAPPDATA", "")) / "Android" / "Sdk" / "platform-tools" / "adb.exe"
BULK_MAX = 200 * 1024 * 1024  # LibraryStore.BULK_MAX_BYTES
DOC_TYPES = {".pdf", ".md", ".markdown", ".txt", ".epub"}  # LibraryStore.DOC_TYPES
GOVERNMENT = {"us-federal", "us-state", "foreign-government", "intergovernmental", "us-federal (contractor-prepared)"}
BAD_CHARS = re.compile(r'[\\/:*?"<>|\x00-\x1f]')  # not allowed in shared-storage names


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


class Hasher:
    def __init__(self):
        self.cache = load(HASHES) if HASHES.exists() else {}

    def __call__(self, path):
        st = path.stat()
        key = str(path.relative_to(KIT))
        hit = self.cache.get(key)
        if hit and hit["bytes"] == st.st_size and hit["mtime"] == int(st.st_mtime):
            return hit["sha256"]
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for block in iter(lambda: f.read(1 << 22), b""):
                h.update(block)
        self.cache[key] = {"bytes": st.st_size, "mtime": int(st.st_mtime), "sha256": h.hexdigest()}
        return self.cache[key]["sha256"]

    def save(self):
        HASHES.write_text(json.dumps(self.cache, indent=0), encoding="utf-8")


def issuer_types():
    out = {r["id"]: r.get("issuerType") for r in load(KB / "merged-sources.json")}
    for r in load(KB / "gapfill" / "gapfill.json"):
        out.setdefault("GF-" + r["id"], r.get("publisherType"))
    return out


def phone_name(rel, ext_keep=True):
    parts = rel.split("/")
    name = parts[-1] if len(parts) == 2 else f"{parts[-2]} - {parts[-1]}"
    name = re.sub(r"\s+", " ", BAD_CHARS.sub("-", name)).strip()
    stem, ext = os.path.splitext(name)
    while len((stem + ext).encode()) > 200:
        stem = stem[:-1].rstrip()
    return stem + ext


def plan():
    sha = Hasher()
    kinds = issuer_types()
    items, left, retired = [], [], []
    names = set()

    def add(pc, phone, digest, **extra):
        items.append({"pc": str(Path(pc).relative_to(KIT)).replace("\\", "/"), "phone": phone,
                      "bytes": Path(pc).stat().st_size, "sha256": digest, **extra})
        names.add(phone.lower())

    # Superseded editions (step 4, reviewed): retired, not pushed.
    cov = load(LIB / "coverage.json")["items"]
    gone = {}
    for it in cov:
        if it["status"] == "replaced" and it["kind"] in ("kit-docs", "kit-docs-reference"):
            folder = "docs" if it["kind"] == "kit-docs" else "docs/reference"
            pc = KIT / folder / it["old"]
            if not pc.exists():
                raise SystemExit(f"replaced document not in the kit: {pc}")
            digest = sha(pc)
            gone[str(pc)] = True
            retired.append({"sha256": digest, "file": f"{folder}/{it['old']}", "by": it["by"], "why": it["why"]})
    old_sha = set()
    # Old kit: ZIMs and documents, carried (coverage.json).
    for z in sorted(KIT.glob("*.zim")):
        add(z, f"zim/{z.name}", sha(z), part="old kit")
    for folder in ("docs", "docs/reference"):
        for f in sorted((KIT / folder).iterdir()):
            if not f.is_file() or str(f) in gone or f.suffix.lower() not in DOC_TYPES:
                continue
            digest = sha(f)
            old_sha.add(digest)
            add(f, f"{folder}/{f.name}", digest, part="old kit")
    # New library ZIMs: Kiwix's (zims.json) and BASTION's web captures (webcap.json).
    known = {z["file"]: z["sha256"] for z in load(LIB / "zims.json")["zims"] if z.get("sha256")}
    known.update({s["zim"]: s["sha256"] for s in load(LIB / "webcap.json")["sites"].values() if s.get("zim")})
    for z in sorted((LIBRARY / "zim").glob("*.zim")) + sorted((LIBRARY / "web").glob("*.zim")):
        if f"zim/{z.name}".lower() in names:
            continue
        add(z, f"zim/{z.name}", known.get(z.name) or sha(z), part="library")
    # Web captures retired by webcap.py (every source on the site became a file, 12-04): they leave the phone's zim
    # folder when the hash matches (BASTION opens whatever .zim is there, so no list is needed).
    retired_zims = [{"file": f"zim/{s['retired']['zim']}", "sha256": s["retired"]["sha256"], "why": s["retired"]["why"]}
                    for s in load(LIB / "webcap.json")["sites"].values()
                    if s.get("retired") and s["retired"].get("sha256")]
    # New library documents (manifest.json).
    seen = set(old_sha)
    for e in load(LIB / "manifest.json")["files"]:
        rel = e.get("file") or ""
        pc = FILES / rel
        why = None
        if e.get("status") != "ok":
            why = f"manifest status {e.get('status')}"
        elif not pc.is_file():
            why = "file missing on the PC"
        elif pc.suffix.lower() not in DOC_TYPES:
            why = f"{pc.suffix or 'no extension'}: not a document type BASTION imports"
        elif pc.stat().st_size > BULK_MAX:
            why = f"{pc.stat().st_size / 2**20:.0f} MB: over the phone's 200 MB import limit"
        if why:
            left.append({"id": e["id"], "file": rel, "why": why})
            continue
        if e["sha256"] in seen:
            continue
        seen.add(e["sha256"])
        kind = kinds.get(e["id"]) or ("us-federal" if e["id"].startswith("RC-nga-") else None)
        folder = "docs" if kind in GOVERNMENT else "docs/reference"
        name = phone_name(rel)
        if f"{folder}/{name}".lower() in names:
            stem, ext = os.path.splitext(name)
            name = f"{stem} [{e['id']}]{ext}"
        add(pc, f"{folder}/{name}", e["sha256"], part="library", id=e["id"], issuer=kind or "unknown")
    sha.save()
    # BASTION keeps one library row per SHA-256: retiring a hash that is also pushed would remove the kept copy too.
    pushed = {i["sha256"] for i in items}
    clash = [r["file"] for r in retired if r["sha256"] in pushed]
    if clash:
        raise SystemExit(f"retired and pushed with the same bytes (fix supersedes.json): {clash}")
    out = {"updated": time.strftime("%Y-%m-%d"), "items": items, "retired": retired, "retiredZims": retired_zims,
           "left": left}
    PLAN.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    by = Counter((i["part"], i["phone"].rsplit("/", 1)[0]) for i in items)
    size = Counter()
    for i in items:
        size[(i["part"], i["phone"].rsplit("/", 1)[0])] += i["bytes"]
    for k in sorted(by):
        print(f"{k[0]:9} {k[1]:15} {by[k]:5} files {size[k] / 2**30:7.1f} GB")
    print(f"retired {len(retired)}; left on the PC {len(left)}: {dict(Counter(x['why'].split(':')[0] for x in left))}")
    return out


class Phone:
    def __init__(self, serial, sd):
        self.base = ["-s", serial] if serial else []
        self.zim = f"{MEDIA}/zim"
        if sd:
            card = [c for c in self.sh("ls /storage").split() if re.fullmatch(r"[0-9A-F]{4}-[0-9A-F]{4}", c)]
            if not card:
                raise SystemExit("No SD card found in the phone.")
            self.zim = f"/storage/{card[0]}/Android/media/{PKG}/zim"

    def adb(self, *args):
        r = subprocess.run([str(ADB), *self.base, *args], capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        if r.returncode:
            raise RuntimeError(f"adb {' '.join(args[:2])}: {(r.stderr or r.stdout).strip()[:300]}")
        return r.stdout

    def sh(self, cmd):
        return self.adb("shell", cmd)

    def path(self, phone):
        return f"{self.zim}/{phone[4:]}" if phone.startswith("zim/") else f"{MEDIA}/{phone}"

    def sizes(self):
        out = {}
        for d in {self.zim, f"{MEDIA}/docs"}:
            listing = self.sh(f"find {shlex.quote(d)} -type f -exec stat -c '%s|%n' {{}} + 2>/dev/null || true")
            for line in listing.splitlines():
                size, _, p = line.partition("|")
                if size.isdigit():
                    out[p] = int(size)
        return out

    def sha(self, path):
        return self.sh(f"sha256sum {shlex.quote(path)}").split()[0]


def push(only, sd, serial):
    p = load(PLAN)
    phone = Phone(serial, sd)
    have = phone.sizes()
    for stale in [x for x in have if x.endswith(".part")]:
        phone.sh(f"rm -f {shlex.quote(stale)}")
    todo = [i for i in p["items"] if not only or i["phone"].startswith(only)]
    todo.sort(key=lambda i: (not i["phone"].startswith("docs"), i["bytes"]))  # documents first: the import can start
    total = sum(i["bytes"] for i in todo)
    done = copied = skipped = 0
    failed = []
    for d in sorted({phone.path(i["phone"]).rsplit("/", 1)[0] for i in todo}):
        phone.sh(f"mkdir -p {shlex.quote(d)}")
    t0 = time.time()
    for i in todo:
        dest = phone.path(i["phone"])
        if have.get(dest) == i["bytes"] and phone.sha(dest) == i["sha256"]:
            skipped += 1
        else:
            part = dest + ".part"
            t = time.time()
            try:
                phone.adb("push", str(KIT / i["pc"]), part)
                if phone.sha(part) != i["sha256"]:
                    raise RuntimeError("SHA-256 on the phone does not match")
                phone.sh(f"mv -f {shlex.quote(part)} {shlex.quote(dest)}")
                copied += 1
                rate = i["bytes"] / 2**20 / max(time.time() - t, 0.01)
                print(f"ok   {i['bytes'] / 2**20:8.1f} MB {rate:6.1f} MB/s  {i['phone']}", flush=True)
            except Exception as ex:
                phone.sh(f"rm -f {shlex.quote(part)}")
                failed.append({"phone": i["phone"], "why": str(ex)})
                print(f"FAIL {i['phone']}: {ex}", flush=True)
        done += i["bytes"]
        if copied and copied % 25 == 0:
            el = time.time() - t0
            print(f"-- {done / 2**30:.1f} of {total / 2**30:.1f} GB, {el / 60:.0f} min", flush=True)
    # Superseded editions: the list BASTION reads, and the old files (only when the hash matches).
    if not only or only == "docs":
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump({"about": "Superseded editions BASTION removes from its library (kit documents only). "
                                "Written by tools/kb-research/phone_kit.py.", "retired": p["retired"]}, f, indent=1)
        phone.adb("push", f.name, f"{MEDIA}/docs/retired.json")
        os.unlink(f.name)
        for r in p["retired"]:
            dest = f"{MEDIA}/{r['file']}"
            if dest in have and phone.sha(dest) == r["sha256"]:
                phone.sh(f"rm -f {shlex.quote(dest)}")
                print(f"retired {r['file']}")
    if not only or only == "zim":
        for r in p.get("retiredZims", []):
            dest = phone.path(r["file"])
            if dest in have and phone.sha(dest) == r["sha256"]:
                phone.sh(f"rm -f {shlex.quote(dest)}")
                print(f"retired {r['file']}")
    print(f"copied {copied}, already there {skipped}, failed {len(failed)}, {(time.time() - t0) / 60:.0f} min")
    for x in failed:
        print("  FAILED", x["phone"], x["why"])
    return 1 if failed else 0


def main():
    a = argparse.ArgumentParser()
    a.add_argument("cmd", choices=["plan", "push"])
    a.add_argument("--only", choices=["docs", "zim"])
    a.add_argument("--sd", action="store_true", help="ZIMs on the phone's SD card")
    a.add_argument("--serial")
    o = a.parse_args()
    if o.cmd == "plan":
        plan()
        return 0
    return push(o.only, o.sd, o.serial)


if __name__ == "__main__":
    sys.exit(main())
