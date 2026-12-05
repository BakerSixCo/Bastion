"""Check every source link from both researchers (kb-research-1): does the issuer's page still answer?

Read-only GETs of the first 4 KB with a browser user agent, redirects followed, 25 s timeout, 12 at a time. A link
is `ok` (2xx), `blocked` (401/403/429: the site refuses scripts; a person can open it), `gone` (404/410), `error`
(timeout, DNS, TLS: many .mil sites use DoD certificates that public trust stores lack) or `other`. This says the
page answers; whether it is the latest edition is checked separately.

    python -I tools/kb-research/linkcheck.py
"""

import json
import ssl
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "kb-research" / "linkcheck.json"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def sources():
    fable = json.loads((ROOT / "docs/kb-research/fable/sources.json").read_text(encoding="utf-8"))
    chatgpt = json.loads((ROOT / "docs/kb-research/chatgpt/sources.json").read_text(encoding="utf-8"))
    return [s.get("url") for s in fable + chatgpt if s.get("url")]


def check(url):
    t = time.time()
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Range": "bytes=0-4095", "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=25, context=ssl.create_default_context()) as r:
            code, final = r.status, r.geturl()
    except urllib.error.HTTPError as e:
        code, final = e.code, url
    except ssl.SSLError as e:
        return {"status": "error", "detail": f"TLS: {e.reason}"[:120], "seconds": round(time.time() - t, 1)}
    except Exception as e:
        reason = getattr(e, "reason", e)
        kind = "TLS" if "CERTIFICATE" in str(reason).upper() else type(e).__name__
        return {"status": "error", "detail": f"{kind}: {reason}"[:120], "seconds": round(time.time() - t, 1)}
    status = ("ok" if 200 <= code < 300 else "blocked" if code in (401, 403, 429) else
              "gone" if code in (404, 410) else "other")
    out = {"status": status, "code": code, "seconds": round(time.time() - t, 1)}
    if final != url:
        out["final"] = final
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    urls = sorted(set(sources()))
    print(f"{len(urls)} unique links", flush=True)
    results = {}
    with ThreadPoolExecutor(max_workers=12) as pool:
        for i, (url, res) in enumerate(zip(urls, pool.map(check, urls)), 1):
            results[url] = res
            if i % 100 == 0:
                print(f"{i}/{len(urls)}", flush=True)
    counts = {}
    for r in results.values():
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    OUT.write_text(json.dumps({"checked": time.strftime("%Y-%m-%d %H:%M"), "counts": counts, "links": results},
                              indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(counts)


if __name__ == "__main__":
    main()
