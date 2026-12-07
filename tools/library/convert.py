"""Library method P2 (docs/library-method.md): convert kit PDFs to Docling documents on the PC.

Layout-aware conversion (Docling): reading order, section headers, table structure, and the page and box of every
element, so the phone can show the original page with the passage highlighted. Runs offline from the models in
~/.cache/docling/models (downloaded once, owner OK 2026-12-02). Resumable: one JSON per document per page range;
ranges already written are skipped. Order (owner 12-07, source cards first): documents the cards quote; then those a
source card may use (lay, official or trained audience, not historic); then audience not yet recorded; then
clinician and historic documents (library search only, never carded). Smallest first within each group.
Input (2026-12-04): every PDF the phone holds, by tools/kit/phone-plan.json (kb-research/phone_kit.py plan), old kit
and new library alike, under the name the phone gives it (the name cards cite). Retired editions are not on the plan.

    tools\\.venv-docling\\Scripts\\python -I tools/library/convert.py            # all kit PDFs
    tools\\.venv-docling\\Scripts\\python -I tools/library/convert.py --only TB-MED-508 --dry

Output: tools/library/out/docling/<pdf stem>/p<first>-<last>.json (DoclingDocument) and run.json (versions,
settings, per-range timing). Output is generated data: never committed.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CARDS = ROOT / "tools" / "knowledge" / "cards"
OUT = ROOT / "tools" / "library" / "out" / "docling"
ARTIFACTS = Path.home() / ".cache" / "docling" / "models"
RANGE = 100          # pages per output file: bounds memory on long documents (the 2,780-page Constitution)
THREADS = 4          # leave CPU for the GPU and NPU queue runners


PLAN = ROOT / "tools" / "kit" / "phone-plan.json"


def kit_pdfs() -> list[tuple[str, Path]]:
    """(phone name, PC file) for every PDF in the phone plan's docs/ and docs/reference/."""
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    out = {}
    for i in plan["items"]:
        if i["phone"].startswith("docs/") and i["phone"].lower().endswith(".pdf"):
            name = i["phone"].rsplit("/", 1)[1]
            if name in out:
                raise SystemExit(f"two phone documents named {name}: the output folder would be shared")
            out[name] = PLAN.parent / i["pc"]
    return sorted(out.items())


def card_docs() -> set[str]:
    used = set()
    for f in CARDS.glob("*.json"):
        for q in json.loads(f.read_text(encoding="utf-8")).get("quotes", []):
            used.add(q["doc"])
    return used


REGISTER = ROOT / "tools" / "kit" / "sources.json"


def card_rank(first: set[str]) -> "callable":
    """0 quoted by cards, 1 usable by source cards, 2 audience not recorded, 3 clinician or historic."""
    entries = {Path(e["file"]).stem: e for e in json.loads(REGISTER.read_text(encoding="utf-8"))["entries"]}

    def rank(name: str) -> int:
        if name in first:
            return 0
        e = entries.get(Path(name).stem, {})
        if "historic" in (e.get("flags") or []) or e.get("audience") == "clinician":
            return 3
        return 1 if e.get("audience") in ("lay", "official", "trained") else 2
    return rank


def page_count(path: Path) -> int:
    import pypdfium2 as pdfium
    doc = pdfium.PdfDocument(str(path))
    try:
        return len(doc)
    finally:
        doc.close()


def converter(threads: int = THREADS, device: str = "cpu"):
    """device "xpu" runs Docling's layout and table models on the Intel Arc GPU; it needs the environment with
    Intel's GPU build of PyTorch (tools/.venv-docling-xpu, 12-05)."""
    from docling.datamodel.accelerator_options import AcceleratorDevice, AcceleratorOptions
    from docling.datamodel.base_models import InputFormat
    from docling.datamodel.pipeline_options import PdfPipelineOptions, TableFormerMode
    from docling.document_converter import DocumentConverter, PdfFormatOption

    opts = PdfPipelineOptions(artifacts_path=str(ARTIFACTS))
    opts.do_ocr = False                      # every kit PDF has a text layer (checked 2026-12-02)
    opts.do_table_structure = True
    opts.table_structure_options.mode = TableFormerMode.ACCURATE   # dose and timing tables matter
    opts.table_structure_options.do_cell_matching = True           # cell text from the PDF's own text layer
    opts.accelerator_options = AcceleratorOptions(num_threads=threads, device=AcceleratorDevice(device))
    settings = {"do_ocr": False, "table_mode": "accurate", "cell_matching": True, "threads": threads, "range": RANGE}
    if device != "cpu":
        settings["device"] = device
    return DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=opts)}), settings


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", help="convert only PDFs whose name contains this text")
    ap.add_argument("--threads", type=int, default=THREADS, help="CPU threads (default %(default)s)")
    ap.add_argument("--device", choices=("cpu", "xpu"), default="cpu",
                    help="where the layout and table models run (xpu = Intel GPU, needs tools/.venv-docling-xpu)")
    ap.add_argument("--dry", action="store_true", help="list the work, convert nothing")
    a = ap.parse_args(argv)

    rank = card_rank(card_docs())
    work = []
    for name, pdf in kit_pdfs():
        if a.only and a.only.lower() not in name.lower():
            continue
        try:
            pages = page_count(pdf)
        except Exception as e:   # unreadable PDF: listed, not converted
            print(f"  cannot open {name}: {type(e).__name__}: {e}"[:200], flush=True)
            continue
        work.append((rank(name), pages, name, pdf))
    work.sort(key=lambda w: (w[0], w[1], w[2]))
    total = sum(w[1] for w in work)
    print(f"{len(work)} PDFs, {total} pages ({sum(1 for w in work if w[0] == 0)} quoted by cards go first)", flush=True)
    if a.dry:
        for r, pages, name, _ in work:
            print(f"  {r} {pages:5} {name}")
        return 0

    import docling
    from importlib.metadata import version
    conv, settings = converter(a.threads, a.device)
    done_pages = converted = 0
    started = time.time()
    for _, pages, name, pdf in work:
        dest = OUT / Path(name).stem
        dest.mkdir(parents=True, exist_ok=True)
        log_path = dest / "run.json"
        log = json.loads(log_path.read_text(encoding="utf-8")) if log_path.exists() else {
            "pdf": pdf.relative_to(ROOT).as_posix(), "pages": pages, "docling": version("docling"),
            "settings": settings, "ranges": {}}
        for lo in range(1, pages + 1, RANGE):
            hi = min(lo + RANGE - 1, pages)
            rng = f"p{lo:04d}-{hi:04d}.json"
            if (dest / rng).exists():
                done_pages += hi - lo + 1
                continue
            t = time.time()
            try:
                res = conv.convert(pdf, page_range=(lo, hi))
                tmp = dest / (rng + ".part")
                res.document.save_as_json(tmp)
                os.replace(tmp, dest / rng)
                log["ranges"][rng] = {"seconds": round(time.time() - t, 1), "status": str(res.status), "device": a.device}
            except Exception as e:   # one bad range must not stop the library; it is recorded and retried next run
                log["ranges"][rng] = {"seconds": round(time.time() - t, 1), "error": f"{type(e).__name__}: {e}"[:300]}
            log_path.write_text(json.dumps(log, indent=1), encoding="utf-8")
            done_pages += hi - lo + 1
            converted += hi - lo + 1
            rate = (time.time() - started) / converted
            print(f"{time.strftime('%H:%M')} {pdf.name[:60]} {rng} | {done_pages}/{total} pages | "
                  f"~{(total - done_pages) * rate / 3600:.1f} h left", flush=True)
    print("done", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
