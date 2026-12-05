"""Record the Kiwix library catalog: every English (and multilingual) ZIM with its date, size and file name.

The catalog (library.kiwix.org, OPDS) is Kiwix's own index of current ZIM files; the download step (step 3 of the
knowledge-base rebuild) takes file names and sizes from it, and checks each file against Kiwix's published checksum.

    python -I tools/kb-research/kiwix_catalog.py            # fetch the catalog
    python -I tools/kb-research/kiwix_catalog.py FILE.xml   # or read a saved copy

Writes docs/kb-research/kiwix-catalog.json, sorted by name and flavour.
"""

import json
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "kb-research" / "kiwix-catalog.json"
URL = "https://library.kiwix.org/catalog/v2/entries?count=-1"
NS = {"a": "http://www.w3.org/2005/Atom"}


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) > 1:
        data = Path(sys.argv[1]).read_bytes()
    else:
        req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=180) as r:
            data = r.read()
    root = ET.fromstring(data)
    rows = []
    for e in root.findall("a:entry", NS):
        lang = e.findtext("a:language", default="", namespaces=NS)
        if not ({"eng", "mul"} & set(lang.split(","))):
            continue
        href, size = "", 0
        for link in e.findall("a:link", NS):
            if link.get("type") == "application/x-zim":
                href, size = link.get("href", ""), int(link.get("length") or 0)
        rows.append({
            "name": e.findtext("a:name", default="", namespaces=NS),
            "flavour": e.findtext("a:flavour", default="", namespaces=NS),
            "language": lang,
            "updated": e.findtext("a:updated", default="", namespaces=NS)[:10],
            "sizeMB": round(size / 1e6),
            "file": href.rsplit("/", 1)[-1].removesuffix(".meta4"),
            "url": href.removesuffix(".meta4"),
            "title": e.findtext("a:title", default="", namespaces=NS),
            "summary": e.findtext("a:summary", default="", namespaces=NS),
        })
    rows.sort(key=lambda r: (r["name"], r["flavour"]))
    OUT.write_text(json.dumps({"fetched": time.strftime("%Y-%m-%d"), "source": URL, "entries": rows},
                              indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(rows)} English/multilingual ZIMs -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
