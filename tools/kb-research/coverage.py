"""Library rebuild step 4: gap check (kb-research; owner 2026-12-02: archive everything first "so nothing is lost").

Every topic of the knowledge base archived before the rebuild (tools/archive/2026-12-02, step 1) is looked up in the new
library (step 3), so whatever the rebuild leaves out is listed for a person to judge, never lost silently. The method is
a content-migration coverage audit: map each old item to the new collection, check its topics there, list the misses.

  1. Kept: an old document whose SHA-256 is a new library file, or a ZIM the new library keeps (zims.py), and the PDFs
     inside such a ZIM.
  2. Replaced or pending: an old document that is the same publication as a source in the review list, reviewed by
     hand in library/supersedes.json. The owner's library method drops only superseded editions of the same
     publication, so these are the only old documents that leave: replaced once that source is downloaded, carried
     until then (pending).
  3. Carry: every other old document and ZIM goes into the new library. A byte-for-byte copy of another old file is
     counted once, as a duplicate. Stack Exchange stays FORUM tier: browsing only, never searched for answers.
  4. Topics, for the reader: how much of each old item the new library covers anyway. Topic lines (index/topics.tsv:
     the publisher's outline or printed contents where the document has one, else guessed headings) are cut to their
     content words; one-word and structural lines ("Contents", "Appendix A") are not counted. The rest are looked up
     in a full-text index of every page of the new library (SQLite FTS5, Porter stemming): 'near' when all the words
     are close together on one page, 'title' when a ZIM of the new library (not Wiktionary) has an article of that
     title, else 'none'. A low share never drops anything; it shows what only the old item holds.
  5. Cards (rebuilt from the new library in step 5): each quote is looked for word for word (three 10-word runs as
     phrases); covered when every quote is found.

    tools\\.venv-docling\\Scripts\\python -I tools/kb-research/coverage.py text   (pypdfium2: page text into the index)
    tools\\.venv-npu\\Scripts\\python -I tools/kb-research/coverage.py zim        (libzim: the new ZIMs' titles)
    python -I tools/kb-research/coverage.py check                              (stdlib: coverage.json, coverage.md)
"""
import html as htmlmod, json, re, sqlite3, sys, time, zipfile
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zims import KEPT_IN_KIT  # noqa: E402  (the plan's ZIMs already current in tools/kit)

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "tools" / "kit"
FILES = KIT / "library" / "files"
NEWZIM = KIT / "library" / "zim"
IDX = KIT / "library-index"  # large; tools/kit is never committed
TEXT_DB, TITLES_DB = IDX / "pages.db", IDX / "zim-titles.db"  # two files: the text and zim parts run at once
ARCH = ROOT / "tools" / "archive" / "2026-12-02"
LIB = ROOT / "docs" / "kb-research" / "library"
KB = ROOT / "docs" / "kb-research"

STOP = set("""a an and are as at be been but by can could do does for from had has have how i if in into is it its may
might must no nor not of on or our shall should so such than that the their them then there these they this those to
up us was we were what when where which while who whom why will with within without would you your yours about above
after again against all also any because before below between both during each few further here more most other out
over own same some under until very via vs versus per upon""".split())
STRUCT = set("""chapter chapters section sections part parts appendix appendices annex annexes introduction overview
contents content table tables figure figures fig references reference bibliography index glossary acknowledgments
acknowledgements acknowledgment preface foreword summary conclusion conclusions purpose scope background definitions
definition abbreviations acronyms page pages note notes general vol volume edition unit units lesson lessons module
modules title cover front back matter list lists further reading resources resource additional appendixes chap pp
introductory supplement supplementary attachment attachments enclosure tab exhibit""".split())
ROMAN = re.compile(r"^(?=[ivx]+$)x{0,3}(ix|iv|v?i{0,3})$")  # i to xxxix: list numbering, not DC, cm or mix


def connect(text=True, titles=True):
    IDX.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(TEXT_DB if text else TITLES_DB)
    if text:
        db.executescript("""
            create table if not exists docs(sha256 text primary key, file text, pages int, error text);
            create virtual table if not exists pages using fts5(body, file unindexed, page unindexed,
                tokenize='porter unicode61 remove_diacritics 2');""")
    if titles:
        if text:
            db.execute("attach database ? as z", (str(TITLES_DB),))
        pre = "z." if text else ""
        db.executescript(f"""
            create table if not exists {pre}titles(t text primary key, zim text) without rowid;
            create table if not exists {pre}zims(file text primary key, titles int);""")
    return db


def norm_title(t):
    return re.sub(r"\s+", " ", (t or "").replace("_", " ")).strip().lower()


# ---------------------------------------------------------------- text (pypdfium2)

def strip_html(s):
    s = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", s)
    return htmlmod.unescape(re.sub(r"<[^>]+>", " ", s))


def page_texts(path):
    suf = path.suffix.lower()
    if suf == ".pdf":
        import pypdfium2 as pdfium
        doc = pdfium.PdfDocument(str(path))
        try:
            out = []
            for i in range(len(doc)):
                pg = doc[i]
                tp = pg.get_textpage()
                out.append(tp.get_text_range())
                tp.close()
                pg.close()
            return out
        finally:
            doc.close()
    if suf == ".epub":
        with zipfile.ZipFile(path) as z:
            return [strip_html(z.read(n).decode("utf-8", "replace")) for n in sorted(z.namelist())
                    if n.lower().endswith((".xhtml", ".html", ".htm"))]
    return None  # zip, 7z, gz, csv: data sets, not pages


def read_one(rec):
    try:
        return rec, page_texts(FILES / rec["file"]), None
    except Exception as e:
        return rec, [], f"{type(e).__name__}: {e}"[:200]


def part_text():
    from multiprocessing import Pool
    man = json.loads((LIB / "manifest.json").read_text(encoding="utf-8"))
    db = connect(titles=False)
    have = {r[0] for r in db.execute("select sha256 from docs")}
    todo, seen = [], set(have)
    for f in man["files"]:
        if f["status"] == "ok" and f["sha256"] not in seen:
            seen.add(f["sha256"])
            todo.append({"sha256": f["sha256"], "file": f["file"]})
    print(f"{len(todo)} files to read; {len(have)} already in the index", flush=True)
    t0, pages_in = time.time(), 0
    with Pool(6) as pool:  # PDFium is not thread-safe; separate processes are
        for n, (rec, pages, err) in enumerate(pool.imap_unordered(read_one, todo), 1):
            rows = [(t, rec["file"], i + 1) for i, t in enumerate(pages or []) if t and t.strip()]
            db.executemany("insert into pages(body, file, page) values (?,?,?)", rows)
            db.execute("insert into docs values (?,?,?,?)", (rec["sha256"], rec["file"], len(pages or []),
                                                             err or (None if pages is not None else "data file")))
            db.commit()
            pages_in += len(rows)
            if err or n % 50 == 0 or n == len(todo):
                print(f"{n}/{len(todo)} files, {pages_in} pages, {time.time() - t0:.0f} s"
                      + (f"  ERROR {rec['file'][:60]}: {err}" if err else ""), flush=True)


# ---------------------------------------------------------------- zim titles (libzim)

def new_zims():
    return sorted(NEWZIM.glob("*.zim")) + [KIT / n for n in KEPT_IN_KIT if (KIT / n).exists()]


def part_zim():
    from libzim.reader import Archive
    db = connect(text=False)
    done = {r[0] for r in db.execute("select file from zims")}
    for z in new_zims():
        if z.name in done or z.name.startswith("wiktionary"):
            continue
        a = Archive(str(z))
        get = a._get_entry_by_id if hasattr(a, "_get_entry_by_id") else a.get_entry_by_id
        t0, n, buf = time.time(), 0, []
        for i in range(a.entry_count):
            try:
                en = get(i)
                if not en.is_redirect and "html" not in en.get_item().mimetype:
                    continue
                t = norm_title(en.title)
            except Exception:
                continue
            if t:
                buf.append((t, z.name))
            if len(buf) >= 200_000:
                db.executemany("insert or ignore into titles values (?,?)", buf)
                n += len(buf)
                buf = []
        db.executemany("insert or ignore into titles values (?,?)", buf)
        n += len(buf)
        db.execute("insert into zims values (?,?)", (z.name, n))
        db.commit()
        print(f"{z.name:55} {n:>10} titles  {time.time() - t0:.0f} s", flush=True)


# ---------------------------------------------------------------- check (stdlib)

def words(topic):
    out = []
    for w in re.findall(r"[a-z]+", topic.lower()):  # letters only: numbers and codes drop out
        if len(w) < 2 or w in STOP or w in STRUCT or ROMAN.match(w) or w in out:
            continue
        out.append(w)
    if len(out) > 6:  # long headings: the six longest words carry the subject
        keep = set(sorted(out, key=len, reverse=True)[:6])
        out = [w for w in out if w in keep][:6]
    return out


class Finder:
    def __init__(self, db):
        self.db, self.cache = db, {}

    def topic(self, t):
        """'structural' (no content words), 'one-word' (too general to show anything, not counted), 'near' (all its
        words close together on one page; the best-ranked page's file), 'title' (a ZIM article of that title) or
        'none'."""
        ws = words(t)
        if not ws:
            return "structural", None
        if len(ws) == 1:
            return "one-word", None
        key = " ".join(ws)
        if key not in self.cache:
            q = " ".join(f'"{w}"' for w in ws)
            r = self.db.execute("select file from pages where pages match ? order by rank limit 1",
                                (f"NEAR({q}, {4 + 2 * len(ws)})",)).fetchone()
            if r:
                self.cache[key] = ("near", r[0])
            else:
                z = self.db.execute("select zim from titles where t = ?", (norm_title(t),)).fetchone()
                self.cache[key] = ("title", z[0]) if z else ("none", None)
        return self.cache[key]

    def quote(self, text, n=10):
        """A card quote, word for word: three runs of n words (start, middle, end) as FTS phrases. 'verbatim' when one
        file has all three, 'most' when one file has two (a line-break hyphen in the PDF text can split a word),
        else 'none'."""
        toks = re.findall(r"\w+", text.lower())
        if len(toks) < n:
            runs = [toks]
        else:
            runs = [toks[i:i + n] for i in sorted({0, len(toks) // 2 - n // 2, len(toks) - n})]
        hits = Counter()
        for run in runs:
            for (f,) in self.db.execute("select distinct file from pages where pages match ?",
                                        ('"' + " ".join(run) + '"',)):
                hits[f] += 1
        if not hits:
            return "none", None
        f, c = hits.most_common(1)[0]
        return ("verbatim" if c == len(runs) else "most" if c >= 2 else "none"), f


def tsv_topics():
    by = defaultdict(list)
    with open(ARCH / "index" / "topics.tsv", encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.rstrip("\n").split("\t")
            if len(c) >= 3 and c[2].strip():
                by[c[0]].append(c[2])
    return by


def part_check():
    db = connect()
    finder = Finder(db)
    man = json.loads((LIB / "manifest.json").read_text(encoding="utf-8"))
    new_sha = {f["sha256"] for f in man["files"] if f["status"] == "ok"}
    status = json.loads((LIB / "status.json").read_text(encoding="utf-8"))["states"]
    state = {s["id"]: st for st, items in status.items() for s in items}
    kept_zims = {z.name for z in new_zims()}
    arch = json.loads((ARCH / "index" / "manifest.json").read_text(encoding="utf-8"))
    zinfo = json.loads((ARCH / "index" / "topics" / "zim.json").read_text(encoding="utf-8"))
    zpdfs = json.loads((ARCH / "index" / "topics" / "zim-pdfs.json").read_text(encoding="utf-8"))
    topics = tsv_topics()
    items = []

    sup = json.loads((LIB / "supersedes.json").read_text(encoding="utf-8"))["sources"]

    def judge(kind, old, title, lines, kept=None):
        """Kept, replaced or pending (supersedes.json, reviewed), else carried into the new library. The topic share
        says how much of the old item the new library also covers (for the reader; it never drops anything)."""
        it = {"kind": kind, "old": old, "title": title[:150]}
        if kept:
            it.update(status="kept", why=kept)
            items.append(it)
            return
        found, missing, where = Counter(), [], Counter()
        for t in lines:
            cls, src = finder.topic(t)
            found[cls] += 1
            if cls == "none":
                missing.append(t)
            elif src:
                where[src] += 1
        n = found["near"] + found["title"] + found["none"]
        share = (n - found["none"]) / n if n else None
        it.update(topics=n, found=dict(found), share=round(share, 3) if share is not None else None)
        if old in sup:
            by = sup[old]["by"]
            done = state.get(by) in ("downloaded", "downloaded-check")
            it.update(status="replaced" if done else "pending", by=by, byState=state.get(by, "?"), why=sup[old]["why"])
        else:
            it["status"] = "carry"
        if where:
            it["mostIn"] = [{"file": f, "topics": c} for f, c in where.most_common(3)]
        if it["status"] != "replaced":
            it["missing"] = missing[:300]
            it["missingCount"] = len(missing)
        items.append(it)

    # 1-2. documents (kit docs, reference, retired, then incoming: most incoming files are copies of kit documents)
    docs = [e for e in arch["entries"] if e["category"] in ("kit-docs", "kit-docs-reference", "kit-retired")]
    docs += [e for e in arch["entries"] if e["category"] == "kit-incoming"]
    first = {}
    for e in docs:
        name = Path(e["archived"]).name
        if e["sha256"] in first:
            items.append({"kind": e["category"], "old": name, "title": name, "status": "duplicate",
                          "why": f"the same file as {first[e['sha256']]}"})
            continue
        first[e["sha256"]] = name
        title = (e.get("register") or {}).get("title") or Path(name).stem.replace("-", " ")
        judge(e["category"], name, title, topics.get(name, [title]),
              kept="same file in the new library" if e["sha256"] in new_sha else None)
    # 3. ZIM collections: kept, or carried whole (with the PDFs inside them)
    carried_zims = set()
    for path, info in zinfo.items():
        name = Path(path).name
        meta = info.get("meta", {})
        it = {"kind": "zim", "old": name, "title": meta.get("Title", name)}
        if name in kept_zims:
            it.update(status="kept", why="the new library keeps this ZIM")
        else:
            carried_zims.add(name)
            it.update(status="carry", why=("FORUM tier: browsing only, never searched for answers" if
                                           meta.get("Creator") == "Stack Exchange" else
                                           f"not superseded; {info.get('pdfs') or 0} PDFs inside"))
        items.append(it)
    for rel, info in zpdfs.items():
        zim = rel.split("/", 1)[0] + ".zim"
        title = info.get("title") or Path(rel).stem
        kept = ("inside a ZIM the new library keeps" if zim in kept_zims else
                "same file in the new library" if info.get("sha256") in new_sha else
                "inside a ZIM carried whole" if zim in carried_zims else None)
        judge("zim-pdf", rel, title, topics.get(rel, [title]), kept=kept)
    # 4. cards: a quote is available when the new library has it word for word, or when its old document is carried
    # (or pending) into the new library as it is
    carried = {it["old"] for it in items if it["status"] in ("carry", "pending")}
    for f in sorted((ARCH / "files" / "cards").glob("*.json")):
        c = json.loads(f.read_text(encoding="utf-8"))
        qs = [q for q in c.get("quotes", []) if q.get("text")]
        res = []
        for q in qs:
            cls, src = finder.quote(q["text"])
            if cls == "none" and q.get("doc") in carried:
                cls, src = "carried", q["doc"]
            res.append((q.get("doc", ""), cls, src))
        ok = [r for r in res if r[1] != "none"]
        it = {"kind": "card", "old": f.stem, "title": c.get("title", f.stem)[:150], "quotes": len(res),
              "found": dict(Counter(r[1] for r in res)),
              "status": "covered" if res and len(ok) == len(res) else "partial" if ok else "gap"}
        if ok:
            it["mostIn"] = [{"file": x, "topics": n} for x, n in Counter(r[2] for r in ok).most_common(3)]
        if len(ok) < len(res):
            it["missing"] = [f"{d}: {q['text'][:120]}" for (d, cls, _), q in zip(res, qs) if cls == "none"]
            it["missingCount"] = len(it["missing"])
        items.append(it)

    summary = defaultdict(Counter)
    for it in items:
        summary[it["kind"]][it["status"]] += 1
    lines_total = Counter()
    for it in items:
        for k, v in (it.get("found") or {}).items() if it["kind"] != "card" else ():
            lines_total[k] += v
    out = {"updated": date.today().isoformat(), "method": __doc__.split("\n\n")[1].strip(),
           "summary": {k: dict(v) for k, v in summary.items()}, "topicLines": dict(lines_total),
           "indexed": {"files": db.execute("select count(*) from docs").fetchone()[0],
                       "pages": db.execute("select count(*) from pages").fetchone()[0],
                       "zimTitles": db.execute("select count(*) from titles").fetchone()[0]},
           "items": items}
    (LIB / "coverage.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8",
                                       newline="\n")
    report(out)
    print(json.dumps(out["summary"]), json.dumps(out["topicLines"]), json.dumps(out["indexed"]))


def report(out):
    items = out["items"]
    cols = sorted({s for v in out["summary"].values() for s in v})
    md = ["# Gap check: the archived knowledge base against the new library", "",
          "Library rebuild step 4. Generated by tools/kb-research/coverage.py; every missing topic is in coverage.json.",
          "", "How each old item was checked:", "", out["method"], "",
          f"Indexed: {out['indexed']['files']} files, {out['indexed']['pages']} pages, "
          f"{out['indexed']['zimTitles']} ZIM article titles. Topic lines: {out['topicLines']}.", "",
          "| Kind | " + " | ".join(cols) + " |", "|---" * (len(cols) + 1) + "|"]
    for k, v in sorted(out["summary"].items()):
        md.append(f"| {k} | " + " | ".join(str(v.get(c, "")) for c in cols) + " |")
    md += ["", "## Replaced and pending (reviewed: library/supersedes.json)", "",
           "| Old document | Status | By | Why |", "|---|---|---|---|"]
    md += [f"| {it['old'][:80]} | {it['status']} | {it['by']} ({it['byState']}) | {it['why']} |"
           for it in items if it["status"] in ("replaced", "pending")]
    md += ["", "## Carried into the new library", "",
           "Sorted by how much of each the new library also covers (least first): the top of the list is what only "
           "the old kit holds.", "",
           "| Kind | Old item | Topics also in the new library | Some topics only here |", "|---|---|---|---|"]
    carry = sorted((it for it in items if it["status"] == "carry"),
                   key=lambda it: (it["kind"] == "zim", it.get("share") if it.get("share") is not None else -1,
                                   it["old"]))
    for it in carry:
        if it["kind"] == "zim":
            share = it["why"]
        else:
            share = f"{it['share']:.0%} of {it['topics']}" if it.get("share") is not None else "no counted topics"
        miss = "; ".join(m[:45] for m in it.get("missing", [])[:4]).replace("|", "/")
        md.append(f"| {it['kind']} | {it['old'][:80]} | {share} | {miss} |")
    md += ["", "## Cards: quotes found word for word in the new library", "",
           "| Card | Quotes found | Missing (old source: start of quote) |", "|---|---|---|"]
    for it in sorted((i for i in items if i["kind"] == "card"), key=lambda i: (i["status"] != "gap", i["old"])):
        found = sum(v for k, v in it["found"].items() if k != "none")
        miss = "; ".join(m[:70] for m in it.get("missing", [])[:2]).replace("|", "/")
        md.append(f"| {it['old']} | {found} of {it['quotes']} | {miss} |")
    (LIB / "coverage.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    {"text": part_text, "zim": part_zim, "check": part_check}.get(
        sys.argv[1] if len(sys.argv) > 1 else "", lambda: sys.exit(__doc__))()
