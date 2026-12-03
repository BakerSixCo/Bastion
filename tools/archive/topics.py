"""Topic index of the archived knowledge base (see archive_kb.py), so no topic is lost in the rebuild.

For each archived document, its topics, from the most exact source available, recorded as `method`:
  outline   the PDF's own bookmarks (the publisher's structure, with pages)
  contents  the contents page printed in the document (entries with page numbers)
  headings  guessed from the text (numbered or capitalised heading lines): least exact
  markdown  the headings of a Markdown file
  title     nothing better: the register title only
ZIM collections: every article title (redirects and non-HTML entries skipped), written to files/zim-titles/
(gitignored, large); the index keeps counts and checksums. Wiktionary is a dictionary: its titles are words, so
it is counted, not listed.

    tools\\.venv-docling\\Scripts\\python -I tools/archive/topics.py --part docs   (needs pypdfium2)
    tools\\.venv-npu\\Scripts\\python -I tools/archive/topics.py --part zim       (needs libzim)
    python -I tools/archive/topics.py --part summary                           (stdlib: TOPICS.md, topics.tsv)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC_CATEGORIES = ("kit-docs", "kit-docs-reference", "kit-retired", "kit-incoming")
TOP_SHOWN = 25          # top-level topics shown per document in TOPICS.md; all are in topics.tsv

LEADER = re.compile(r"^\s*(?P<t>\S.{2,150}?)\s*(?:\.{3,}|(?:\.\s){3,}|…+|_{3,})\s*(?P<p>[ivxlcdm]{1,6}|[A-Z]{0,2}-?\d{1,4}(?:-\d{1,4})?)\s*$", re.I)
NUMBERED = re.compile(r"^\s*(?P<t>(?:chapter|appendix|part|section|annex)\s+[\dA-Z]{1,4}\b.{0,120}?)\s+(?P<p>[A-Z]{0,2}-?\d{1,4}(?:-\d{1,4})?)\s*$", re.I)
CAPS = re.compile(r"^[A-Z][A-Z0-9 ,&'()/:\-]{3,70}$")


def clean(s: str) -> str:
    s = re.sub(r"\s+", " ", s.replace("\x00", " ")).strip()
    return re.sub(r"^\d{2,4}B(?=[A-Z])", "", s)       # Word bookmark codes leaking into text ("239BOVERVIEW")


# ---------------------------------------------------------------- documents

def pdf_topics(path: Path):
    import pypdfium2 as pdfium
    doc = pdfium.PdfDocument(str(path))
    try:
        pages = len(doc)
        toc = []
        for b in doc.get_toc(max_depth=20):          # pypdfium2 5.x: PdfBookmark with get_title / get_dest
            dest = b.get_dest()
            index = dest.get_index() if dest is not None else None
            toc.append((b.level, clean(b.get_title() or ""), index + 1 if index is not None else None))
        toc = [t for t in toc if t[1]]
        if len(toc) >= 3:
            return pages, "outline", toc
        texts = []
        for i in range(min(pages, 30)):
            tp = doc[i].get_textpage()
            texts.append(tp.get_text_range())
            tp.close()
        found = contents_page(texts)
        if len(found) >= 3:
            return pages, "contents", found
        heads = []
        for i in range(pages):
            if i >= len(texts):
                tp = doc[i].get_textpage()
                texts.append(tp.get_text_range())
                tp.close()
            for line in texts[i].splitlines():
                line = clean(line)
                if CAPS.match(line) and sum(c.isalpha() for c in line) >= 4 and not re.search(r"\d{3,}", line):
                    heads.append((0, line.title() if len(line) > 3 else line, i + 1))
        seen, uniq = set(), []
        for h in heads:
            k = h[1].lower()
            if k not in seen:
                seen.add(k)
                uniq.append(h)
        if uniq:
            return pages, "headings", uniq[:400]
        return pages, "title", []
    finally:
        doc.close()


def contents_page(texts):
    out = []
    for i, text in enumerate(texts):
        head = "\n".join(text.splitlines()[:12]).lower()
        if "contents" not in head and not (out and i == out[-1][2]):
            continue
        hits = []
        for line in text.splitlines():
            m = LEADER.match(line) or NUMBERED.match(line)
            if m:
                t = clean(m.group("t")).rstrip(" .")
                level = 0 if re.match(r"(chapter|appendix|part|annex)\b", t, re.I) else 1
                hits.append((level, t, i + 1))
        if len(hits) >= 3:
            out.extend(hits)
        elif out:
            break
    return out


def markdown_topics(path: Path):
    out = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if m:
            out.append((len(m.group(1)) - 1, clean(m.group(2)), None))
    return out


def text_topics(path: Path):
    out, seen = [], set()
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = clean(line)
        if CAPS.match(line) and sum(c.isalpha() for c in line) >= 4 and line.lower() not in seen:
            seen.add(line.lower())
            out.append((0, line.title(), None))
    return out[:400]


def part_docs(base: Path, manifest: dict):
    out_dir = base / "index" / "topics" / "docs"
    out_dir.mkdir(parents=True, exist_ok=True)
    results = {}
    for e in manifest["entries"]:
        if e["category"] not in DOC_CATEGORIES:
            continue
        path = base / e["archived"]
        suffix = path.suffix.lower()
        try:
            if suffix == ".pdf":
                pages, method, topics = pdf_topics(path)
            elif suffix == ".md":
                pages, method, topics = None, "markdown", markdown_topics(path)
            else:
                pages, method, topics = None, "headings", text_topics(path)
            if not topics:
                method = "title"
        except Exception as ex:   # an unreadable file is recorded, never skipped silently
            pages, method, topics = None, f"error: {type(ex).__name__}: {ex}"[:200], []
        results[e["archived"]] = {"pages": pages, "method": method, "count": len(topics)}
        tsv = out_dir / (Path(e["archived"]).name + ".tsv")
        tsv.write_text("level\ttopic\tpage\n" + "".join(f"{lv}\t{t}\t{pg or ''}\n" for lv, t, pg in topics),
                       encoding="utf-8", newline="\n")
        print(f"{method:9} {len(topics):5}  {Path(e['archived']).name[:90]}", flush=True)
    (base / "index" / "topics" / "docs.json").write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8",
                                                         newline="\n")


# ---------------------------------------------------------------- ZIM collections

def part_zim(base: Path, manifest: dict):
    from libzim.reader import Archive
    titles_dir = base / "files" / "zim-titles"
    titles_dir.mkdir(parents=True, exist_ok=True)
    results = {}
    for e in manifest["entries"]:
        if e["category"] != "zim":
            continue
        path = base / e["archived"]
        a = Archive(str(path))
        meta = {}
        for key in ("Title", "Description", "Creator", "Publisher", "Date", "Language"):
            try:
                meta[key] = a.get_metadata(key).decode("utf-8", "replace")
            except Exception:
                pass
        info = {"meta": meta, "article_count": a.article_count, "entry_count": a.entry_count}
        if "wiktionary" in path.name:
            info["listed"] = False
            info["note"] = "Dictionary: titles are words, counted not listed."
        else:
            get = a._get_entry_by_id if hasattr(a, "_get_entry_by_id") else a.get_entry_by_id
            titles, pdfs = [], 0
            t0 = time.time()
            for i in range(a.entry_count):
                try:
                    en = get(i)
                    if en.is_redirect:
                        continue
                    item = en.get_item()
                    if item.mimetype == "application/pdf":
                        # Some collections are PDF libraries (Military Medicine, Post-Disaster): keep each PDF in the
                        # archive so --part zim-pdfs can index its real title and contents like a kit document.
                        out_pdf = base / "files" / "zim-pdfs" / path.stem / en.path
                        out_pdf.parent.mkdir(parents=True, exist_ok=True)
                        if not out_pdf.exists():
                            out_pdf.write_bytes(bytes(item.content))
                        pdfs += 1
                        titles.append(clean(en.title))
                        continue
                    if "html" not in item.mimetype:
                        continue
                    titles.append(clean(en.title))
                except Exception:
                    continue
            info["pdfs"] = pdfs
            titles = sorted(set(t for t in titles if t), key=str.lower)
            out = titles_dir / (path.stem + ".txt")
            out.write_text("\n".join(titles) + "\n", encoding="utf-8", newline="\n")
            info.update(listed=True, titles=len(titles), titles_file=out.relative_to(base).as_posix(),
                        titles_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
                        sample=titles[:: max(1, len(titles) // 12)][:12], seconds=round(time.time() - t0))
        results[e["archived"]] = info
        print(f"{path.name[:60]:60} {info.get('titles', info['article_count']):>8}", flush=True)
    out_dir = base / "index" / "topics"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "zim.json").write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n", encoding="utf-8",
                                      newline="\n")


def part_zim_pdfs(base: Path, manifest: dict):
    import pypdfium2 as pdfium
    root = base / "files" / "zim-pdfs"
    out_dir = base / "index" / "topics" / "zim-pdfs"
    out_dir.mkdir(parents=True, exist_ok=True)
    results = {}
    for pdf in sorted(root.rglob("*.pdf")) if root.is_dir() else []:
        rel = pdf.relative_to(root).as_posix()
        title = ""
        try:
            doc = pdfium.PdfDocument(str(pdf))
            try:
                title = clean((doc.get_metadata_dict() or {}).get("Title", ""))
                if len(title) < 4 and len(doc):
                    tp = doc[0].get_textpage()
                    first = [clean(x) for x in tp.get_text_range().splitlines() if len(clean(x)) > 3]
                    tp.close()
                    title = " ".join(first[:2])[:150]
            finally:
                doc.close()
            pages, method, topics = pdf_topics(pdf)
            if not topics:
                method = "title"
        except Exception as ex:
            pages, method, topics = None, f"error: {type(ex).__name__}: {ex}"[:200], []
        tsv_name = hashlib.sha1(rel.encode("utf-8")).hexdigest()[:16] + ".tsv"   # short: Windows path limit
        results[rel] = {"title": title, "pages": pages, "method": method, "count": len(topics),
                        "sha256": hashlib.sha256(pdf.read_bytes()).hexdigest(), "tsv": tsv_name}
        tsv = out_dir / tsv_name
        tsv.write_text("level\ttopic\tpage\n" + "".join(f"{lv}\t{t}\t{pg or ''}\n" for lv, t, pg in topics),
                       encoding="utf-8", newline="\n")
        print(f"{method:9} {len(topics):5}  {rel[:70]} | {title[:60]}", flush=True)
    (base / "index" / "topics" / "zim-pdfs.json").write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n",
                                                             encoding="utf-8", newline="\n")


# ---------------------------------------------------------------- summary

def read_tsv(path: Path):
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines()[1:]:
        lv, t, pg = (line.split("\t") + ["", "", ""])[:3]
        rows.append((int(lv) if lv.isdigit() else 0, t, pg))
    return rows


def part_summary(base: Path, manifest: dict):
    idx = base / "index"
    docs = json.loads((idx / "topics" / "docs.json").read_text(encoding="utf-8"))
    zims = json.loads((idx / "topics" / "zim.json").read_text(encoding="utf-8"))
    entries = manifest["entries"]

    all_rows = ["source\tlevel\ttopic\tpage\tmethod"]
    groups = defaultdict(list)
    for e in entries:
        if e["category"] not in DOC_CATEGORIES:
            continue
        name = Path(e["archived"]).name
        d = docs.get(e["archived"], {"method": "missing", "pages": None, "count": 0})
        rows = read_tsv(idx / "topics" / "docs" / (name + ".tsv"))
        for lv, t, pg in rows:
            all_rows.append(f"{name}\t{lv}\t{t}\t{pg}\t{d['method']}")
        reg = e.get("register", {})
        subjects = [s["area"] for s in reg.get("subjects", [])]
        if e["category"] == "kit-docs" and subjects:
            key = subjects[0]
        elif e["category"] == "kit-docs":
            key = "own tier, no subject recorded"
        elif e["category"] == "kit-docs-reference":
            key = "reference tier: " + (reg.get("publisher") or "unknown publisher")
        else:
            key = e["category"].replace("kit-", "kit, ")
        top = min((lv for lv, _, _ in rows), default=0)
        tops = [t for lv, t, _ in rows if lv == top]
        groups[key].append((name, reg, d, subjects, tops))
    (idx / "topics.tsv").write_text("\n".join(all_rows) + "\n", encoding="utf-8", newline="\n")

    methods = defaultdict(int)
    for d in docs.values():
        methods[d["method"].split(":")[0]] += 1
    L = []
    L.append(f"# Knowledge base archive, {manifest['date']}: topic index\n")
    L.append("Owner 2026-12-02: wipe the knowledge base and start fresh from the latest free government sources; "
             "archive everything first, indexed by topic, so nothing is lost. This is that index. Files are under "
             f"`tools/archive/{manifest['date']}/files/` on the PC (hard links, not in git); `index/manifest.json` "
             "has every file's SHA-256; `index/topics.tsv` has every document topic.\n")
    L.append(f"- Archived at commit `{manifest['git_commit'][:12]}`: {manifest['files']} files, "
             f"{manifest['bytes'] / 1e9:.1f} GB, {len(manifest['problems'])} problems.")
    L.append("- By category: " + ", ".join(f"{k} {v}" for k, v in manifest["by_category"].items()) + ".")
    L.append("- How document topics were found: " + ", ".join(f"{k} {v}" for k, v in sorted(methods.items())) +
             " (outline and contents are the publisher's own; headings are guessed; title means nothing better).")
    zp_count = len(json.loads((idx / "topics" / "zim-pdfs.json").read_text(encoding="utf-8"))) \
        if (idx / "topics" / "zim-pdfs.json").exists() else 0
    L.append(f"- Kit document topic lines: {len(all_rows) - 1}. ZIM collections: {len(zims)}, "
             f"{sum(z.get('titles', 0) for z in zims.values()):,} article titles listed (Wiktionary counted, not "
             f"listed), and {zp_count:,} PDFs found inside them, each indexed below. Every topic line, PDFs "
             "included, is in `topics.tsv`.\n")
    L.append("## Documents by subject\n")
    L.append("Grouped by each document's first subject in the source register (own tier) or by publisher "
             "(reference tier). Top-level topics shown; all levels are in `topics.tsv`.\n")
    for key in sorted(groups, key=lambda k: (k.startswith("reference") or k.startswith("kit,"), k)):
        L.append(f"### {key} ({len(groups[key])})\n")
        for name, reg, d, subjects, tops in sorted(groups[key], key=lambda g: g[0].lower()):
            title = reg.get("title") or name
            bits = [b for b in (reg.get("publisher"), reg.get("edition")) if b]
            extra = f" — also: {', '.join(subjects[1:])}" if len(subjects) > 1 else ""
            L.append(f"- **{title}** ({'; '.join(bits) or 'no register entry'}) `{name}` "
                     f"[{d['method']}, {d['count']} topics{', ' + str(d['pages']) + ' pages' if d['pages'] else ''}]{extra}")
            if tops:
                shown = "; ".join(tops[:TOP_SHOWN])
                more = f"; … {len(tops) - TOP_SHOWN} more" if len(tops) > TOP_SHOWN else ""
                L.append(f"  - {shown}{more}")
        L.append("")
    L.append("## ZIM collections\n")
    L.append("Every article title is listed in `files/zim-titles/<zim>.txt` on the PC (not in git: large); "
             "counts and checksums here.\n")
    L.append("| Collection | File | Articles listed | Description |")
    L.append("|---|---|---|---|")
    for arch, z in sorted(zims.items()):
        m = z.get("meta", {})
        n = f"{z['titles']:,}" if z.get("listed") else f"{z['article_count']:,} (dictionary, not listed)"
        L.append(f"| {m.get('Title', '')} | `{Path(arch).name}` | {n} | {m.get('Description', '')[:90]} |")
    L.append("")
    L.append("Sample titles per collection (evenly spaced, for orientation):\n")
    for arch, z in sorted(zims.items()):
        if z.get("listed"):
            L.append(f"- `{Path(arch).name}`: " + "; ".join(z.get("sample", [])))
    L.append("")
    zp_path = idx / "topics" / "zim-pdfs.json"
    zp = json.loads(zp_path.read_text(encoding="utf-8")) if zp_path.exists() else {}
    if zp:
        L.append("## PDFs inside ZIM collections\n")
        L.append("Two collections are PDF libraries. Each PDF was extracted to `files/zim-pdfs/` and indexed like a "
                 "kit document (title from its metadata or first page). Top-level topics shown.\n")
        by_zim = defaultdict(list)
        for rel, v in zp.items():
            by_zim[rel.split("/", 1)[0]].append((rel, v))
        for zname, items in sorted(by_zim.items()):
            L.append(f"### {zname} ({len(items)} PDFs)\n")
            for rel, v in sorted(items, key=lambda x: x[1]["title"].lower() or x[0]):
                rows = read_tsv(idx / "topics" / "zim-pdfs" / v["tsv"])
                for lv, t, pg in rows:
                    all_rows.append(f"{rel}\t{lv}\t{t}\t{pg}\t{v['method']}")
                top = min((lv for lv, _, _ in rows), default=0)
                tops = [t for lv, t, _ in rows if lv == top]
                L.append(f"- **{v['title'] or Path(rel).name}** `{rel.split('/', 1)[1]}` "
                         f"[{v['method']}, {v['count']} topics{', ' + str(v['pages']) + ' pages' if v['pages'] else ''}]")
                if tops:
                    more = f"; … {len(tops) - TOP_SHOWN} more" if len(tops) > TOP_SHOWN else ""
                    L.append(f"  - {'; '.join(tops[:TOP_SHOWN])}{more}")
            L.append("")
        (idx / "topics.tsv").write_text("\n".join(all_rows) + "\n", encoding="utf-8", newline="\n")
    L.append("## Cards and flows (written from the archived sources)\n")
    for e in entries:
        if e["category"] == "cards":
            c = json.loads((base / e["archived"]).read_text(encoding="utf-8"))
            L.append(f"- card `{c.get('id')}`: {c.get('title')} ({len(c.get('asks', []))} phrasings, status "
                     f"{c.get('status') or 'draft'}, approved_by '{c.get('approved_by', '')}')")
    for e in entries:
        if e["category"] == "flows":
            L.append(f"- flow file `{Path(e['archived']).name}`")
    L.append("")
    L.append("## The phone\n")
    L.append("On 2026-12-02 the S24+'s BASTION folders held exactly the PC kit: 190 documents, 120 reference "
             "documents, 19 ZIM collections (names compared). Documents a user imported with the file picker and "
             "notes written on the phone live in BASTION's private storage, which cannot be read from outside on a "
             "release build: they are not in this archive and must be kept (or exported) when the phone's "
             "library is replaced.\n")
    L.append("## Limits of this index\n")
    weak = [(Path(k).name, v["method"]) for k, v in docs.items() if not v["method"].startswith(("outline", "contents", "markdown"))]
    L.append(f"{len(weak)} documents have guessed headings or only a title; their topics are less exact:\n")
    for n, m in sorted(weak):
        L.append(f"- `{n}`: {m}")
    (idx / "TOPICS.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print(f"TOPICS.md: {len(L)} lines; topics.tsv: {len(all_rows) - 1} rows; weak: {len(weak)}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--part", required=True, choices=("docs", "zim", "zim-pdfs", "summary"))
    ap.add_argument("--date", default=time.strftime("%Y-%m-%d"))
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # titles in any script; the console may be cp1252
    base = ROOT / "tools" / "archive" / a.date
    manifest = json.loads((base / "index" / "manifest.json").read_text(encoding="utf-8"))
    {"docs": part_docs, "zim": part_zim, "zim-pdfs": part_zim_pdfs, "summary": part_summary}[a.part](base, manifest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
