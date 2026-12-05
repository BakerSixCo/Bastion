"""Archive the whole knowledge base before it is rebuilt from current government sources (owner 2026-12-02:
"wipe out knowledge base and start fresh … everything we currently have archived but indexed so we know every
topic we are working with so we don't lose something").

Nothing is moved or deleted. Kit files (gitignored, large) are hard-linked into the archive: no extra disk space,
and they survive when the active kit is cleared later. Git-tracked files (cards, flows, register, app assets) are
copied. Every archived file is hashed and compared with its source and, where the register has one, with the
register's SHA-256.

    python -I tools/archive/archive_kb.py [--date YYYY-MM-DD]

Writes tools/archive/<date>/files/... (gitignored) and tools/archive/<date>/index/manifest.json (committed).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "tools" / "kit"

# (category, source folder, glob, recursive, link: True for gitignored kit files, False to copy tracked files)
SOURCES = [
    ("kit-docs", KIT / "docs", "*", False, True),
    ("kit-docs-reference", KIT / "docs" / "reference", "*", False, True),
    ("kit-retired", KIT / "retired", "*", False, True),
    ("kit-incoming", KIT / "incoming", "*", True, True),
    ("zim", KIT, "*.zim", False, True),
    ("cards", ROOT / "tools" / "knowledge" / "cards", "*.json", False, False),
    ("flows", ROOT / "tools" / "knowledge" / "flows", "*", False, False),
    ("app-assets-knowledge", ROOT / "android" / "app" / "src" / "main" / "assets" / "knowledge", "*", False, False),
    ("app-assets-library", ROOT / "android" / "app" / "src" / "main" / "assets" / "library", "*", False, False),
    ("register", KIT, "sources*.json", False, False),
]
SKIP_SUFFIXES = {".apk", ".litertlm", ".part"}   # apps and AI models are not knowledge


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def files_of(folder: Path, pattern: str, recursive: bool):
    if not folder.is_dir():
        return []
    found = folder.rglob(pattern) if recursive else folder.glob(pattern)
    return sorted(p for p in found if p.is_file() and p.suffix.lower() not in SKIP_SUFFIXES
                  and p.name != ".gitignore")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--date", default=time.strftime("%Y-%m-%d"))
    a = ap.parse_args(argv)
    base = ROOT / "tools" / "archive" / a.date
    files_dir, index_dir = base / "files", base / "index"
    index_dir.mkdir(parents=True, exist_ok=True)

    register = json.loads((KIT / "sources.json").read_text(encoding="utf-8"))["entries"]
    by_file = {Path(e["file"]).name: e for e in register}

    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    entries, problems = [], []
    for category, folder, pattern, recursive, link in SOURCES:
        for src in files_of(folder, pattern, recursive):
            rel = src.relative_to(folder)
            dst = files_dir / category / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            if not dst.exists():
                if link:
                    os.link(src, dst)
                else:
                    shutil.copy2(src, dst)
            src_hash, dst_hash = sha256(src), sha256(dst)
            if src_hash != dst_hash:
                problems.append(f"{category}/{rel}: archived copy differs from source")
            entry = {
                "category": category,
                "source": src.relative_to(ROOT).as_posix(),
                "archived": dst.relative_to(base).as_posix(),
                "bytes": src.stat().st_size,
                "sha256": src_hash,
                "how": "hard link" if link else "copy",
            }
            reg = by_file.get(src.name) if category.startswith("kit-docs") else None
            if reg:
                entry["register"] = {k: reg.get(k) for k in (
                    "id", "title", "publisher", "edition", "tier", "licence", "url", "flags",
                    "pubNumber", "editionPrinted", "audience", "subjects") if reg.get(k) is not None}
                if reg.get("sha256") and reg["sha256"] != src_hash:
                    entry["register_sha256_differs"] = reg["sha256"]
                    problems.append(f"{category}/{rel}: SHA-256 differs from the register")
            elif category.startswith("kit-docs"):
                problems.append(f"{category}/{rel}: not in the register")
            entries.append(entry)
            print(f"{category:22} {rel.as_posix()[:80]}", flush=True)

    registered = {Path(e["file"]).name for e in register}
    archived_docs = {Path(e["source"]).name for e in entries if e["category"].startswith("kit-docs")}
    for missing in sorted(registered - archived_docs):
        problems.append(f"register lists {missing}, but no such file is in the kit")

    manifest = {
        "about": "Archive of BASTION's whole knowledge base before the rebuild from current government sources "
                 "(owner 2026-12-02). Files under files/ are hard links (kit) or copies (git-tracked).",
        "date": a.date, "git_commit": commit, "files": len(entries),
        "bytes": sum(e["bytes"] for e in entries),
        "by_category": {c: sum(1 for e in entries if e["category"] == c) for c, *_ in SOURCES},
        "problems": problems, "entries": entries,
    }
    (index_dir / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n",
                                             encoding="utf-8", newline="\n")
    print(json.dumps({k: manifest[k] for k in ("files", "bytes", "by_category")}, indent=1))
    print(f"{len(problems)} problems" + ("".join(f"\n  {p}" for p in problems)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
