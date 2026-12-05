"""Find the pages that stop warc2zim with "Too much loss of data during title indexing" (openzim/warc2zim#460).

libzim indexes each entry's title with Xapian and refuses the whole ZIM when 240 or more bytes of one title are not
indexed (src/writer/xapianIndexer.cpp, MAX_INDEXABLE_TITLE_WORD_SIZE): words over 240 bytes are dropped, and spaces and
punctuation are never indexed, so a title padded with whitespace or a very long PDF metadata title trips it. This reads
a crawl kept by zimit --keep and lists those entries, with titles taken the way warc2zim takes them (an HTML page's
<title> text stripped at the ends; a PDF's own metadata title). Run inside the pinned zimit image, which has warcio
and zimscraperlib (webcap.py does this):

    docker run --rm -v <web folder>:/output --entrypoint /app/zimit/bin/python3 <image> /output/webcap_titles.py /output/.tmpX
"""
import glob, html, json, re, sys, unicodedata

from warcio.archiveiterator import ArchiveIterator
from zimscraperlib.zim.indexing import get_pdf_title

LIMIT = 240  # MAX_INDEXABLE_TITLE_WORD_SIZE
ANCHOR = "0posanchor "  # ANCHOR_TERM, indexed in front of every title


def lost(title):
    """Bytes of the title libzim would not index (an estimate: Xapian's words taken as runs of word characters)."""
    t = ANCHOR + "".join(c for c in unicodedata.normalize("NFKD", title) if not unicodedata.combining(c))
    kept = sum(len(w.encode()) for w in re.findall(r"\w+", t) if len(w.encode()) <= LIMIT)
    return len(t.encode()) - kept


def main(tmp):
    bad = []
    for path in glob.glob(f"{tmp}/**/*.warc.gz", recursive=True):
        with open(path, "rb") as f:
            for rec in ArchiveIterator(f):
                if rec.rec_type != "response" or not rec.http_headers:
                    continue
                ctype = rec.http_headers.get_header("Content-Type") or ""
                url = rec.rec_headers.get_header("WARC-Target-URI")
                title = ""
                if "html" in ctype:
                    body = rec.content_stream().read(500_000).decode("utf-8", "replace")
                    m = re.search(r"(?is)<title[^>]*>(.*?)</title>", body)
                    title = html.unescape(m.group(1)).strip() if m else ""
                elif "pdf" in ctype:
                    try:
                        title = get_pdf_title(content=rec.content_stream().read())
                    except Exception:
                        title = ""
                if title and lost(title) >= LIMIT:
                    bad.append({"url": url, "lost": lost(title), "title": title[:300]})
    print(json.dumps(bad, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
