"""Extract the kit with the app's pinned PdfBox-Android on a host JVM."""

import argparse
import os
from pathlib import Path
import re
import runpy
import shutil
import struct
import subprocess
import tempfile
import unicodedata

from normalize2 import KOTLIN_WHITESPACE, apply_normalize2


HERE = Path(__file__).resolve().parent
DEFAULT_KIT = HERE.parents[2] / "Bastion" / "tools" / "kit"


def normalize_pdf(raw):
    """Port DocExtract.kt:143–149, including its non-overlapping regex matches."""
    text = raw.replace("\r", "")
    pieces = []
    start = 0
    for match in re.finditer("-\n", text):
        hyphen, after = match.span()
        if (hyphen > start and after < len(text) and text[hyphen - 1].isalpha()
                and unicodedata.category(text[after]) == "Ll"):
            pieces.extend((text[start:hyphen], text[after]))
            start = after + 1
    pieces.append(text[start:])
    text = re.sub(r"[ \t]+", " ", "".join(pieces))
    return re.sub(r"\n{3,}", "\n\n", text).strip(KOTLIN_WHITESPACE)


def write_cache(staged, destination, use_normalize2=False):
    temporary = None
    try:
        with staged.open("rb") as source, tempfile.NamedTemporaryFile(
            dir=destination.parent, prefix=".pdftext-", suffix=".tmp", delete=False
        ) as output:
            temporary = Path(output.name)
            while length_bytes := source.read(4):
                size, = struct.unpack(">I", length_bytes)
                page = source.read(size)
                if len(page) != size:
                    raise ValueError(f"Truncated staged page in {staged.name}")
                text = page.decode("utf-8")
                if use_normalize2:
                    normalized = apply_normalize2(normalize_pdf(text.replace("\ufffd", " ")))
                else:
                    normalized = normalize_pdf(text)
                if "\f" in normalized:
                    raise ValueError(f"Extracted page contains a form feed in {staged.name}")
                output.write(normalized.encode("utf-8") + b"\f")
        os.replace(temporary, destination)
    finally:
        if temporary:
            temporary.unlink(missing_ok=True)


def pdfs_under(docs):
    pdfs = sorted(
        (path for path in docs.rglob("*") if path.is_file() and path.suffix.lower() == ".pdf"),
        key=lambda path: path.as_posix().lower(),
    )
    seen = set()
    for path in pdfs:
        name = path.name.lower()
        if name in seen:
            raise SystemExit(f"Duplicate PDF basename cannot be stored in the flat cache: {path.name}")
        seen.add(name)
    return pdfs


def extract(args):
    kit = args.kit.resolve()
    docs = kit / "docs"
    phone_cache = (kit / ".textcache-pdfbox").resolve()
    output = args.output.resolve() if args.output else phone_cache
    if args.stream_order and output == phone_cache:
        raise SystemExit("--stream-order requires a separate --output directory")
    if args.normalize2 and output == phone_cache:
        raise SystemExit("--normalize2 requires a separate --output directory")
    if args.timings and output == phone_cache:
        raise SystemExit("--timings requires a separate --output directory")
    pdfs = pdfs_under(docs)
    if args.pdf:
        wanted = {name.lower() for name in args.pdf}
        missing = wanted - {path.name.lower() for path in pdfs}
        if missing:
            raise SystemExit(f"Selected PDF(s) not found: {', '.join(sorted(missing))}")
        pdfs = [path for path in pdfs if path.name.lower() in wanted]
    if not pdfs:
        raise SystemExit(f"No PDFs found under {docs}")

    staging = runpy.run_path(str(HERE.parent / "pdfbox-text-test.py"))
    aar = (args.aar or staging["find_aar"]()).resolve()
    sdk = (args.android_jar or staging["find_android_jar"]()).resolve()
    if not sdk.is_file():
        raise SystemExit(f"Local Android SDK JAR does not exist: {sdk}")

    with tempfile.TemporaryDirectory(prefix="bastion-pdftext-") as directory:
        root = Path(directory)
        library, resources = staging["stage_library"](root, aar, aar, set())
        sources = [HERE / "KitPdfText.java"]
        for filename, constant in {
            "android/util/Log.java": "LOG",
            "android/graphics/PointF.java": "POINT",
            "android/graphics/Path.java": "GRAPHICS_PATH",
        }.items():
            source = root / filename
            source.parent.mkdir(parents=True, exist_ok=True)
            source.write_text(staging[constant], encoding="utf-8")
            sources.append(source)

        classes = root / "classes"
        classes.mkdir()
        javac = staging["java_tool"]("javac")
        java = staging["java_tool"]("java")
        compile_cp = os.pathsep.join(map(str, (library, sdk)))
        subprocess.run([
            javac, "-J-Xmx1g", "-encoding", "UTF-8", "-cp", compile_cp, "-d", classes, *sources
        ], check=True)
        print("Compiled KitPdfText with the pinned PdfBox-Android AAR.", flush=True)

        manifest = root / "pdfs.txt"
        manifest.write_text("\n".join(map(str, pdfs)) + "\n", encoding="utf-8")
        run_cp = os.pathsep.join(map(str, (classes, library, resources, sdk)))
        raw_pages = root / "raw-pages"
        subprocess.run([
            java, "-Xmx1g", f"-Dpdfbox.fontcache={root}", "-cp", run_cp, "KitPdfText",
            raw_pages, manifest, "false" if args.stream_order else "true",
            *(["timing"] if args.timings else []),
        ], check=True)

        output.mkdir(parents=True, exist_ok=True)
        for pdf in pdfs:
            write_cache(raw_pages / (pdf.name + ".pages"), output / (pdf.name + ".txt"), args.normalize2)
        if args.timings:
            args.timings.mkdir(parents=True, exist_ok=True)
            for filename in ("document-times.tsv", "page-times.tsv"):
                shutil.copyfile(raw_pages / filename, args.timings / filename)
            print(f"Wrote PdfBox timing TSVs to {args.timings}", flush=True)
        print(f"Wrote {len(pdfs)} PDF caches to {output}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit", type=Path, default=DEFAULT_KIT, help="kit directory containing docs/")
    parser.add_argument("--output", type=Path, help="cache destination (default: KIT/.textcache-pdfbox)")
    parser.add_argument("--stream-order", action="store_true",
                        help="measure sortByPosition=false in a separate output directory")
    parser.add_argument("--normalize2", action="store_true",
                        help="test the current U+FFFD cleanup plus proposed separator changes in a separate cache")
    parser.add_argument("--timings", type=Path,
                        help="write per-document and per-page host timing TSVs to this directory")
    parser.add_argument("--pdf", action="append", help="extract only this PDF basename; repeat to select more")
    parser.add_argument("--aar", type=Path, help="path to the pinned cached AAR")
    parser.add_argument("--android-jar", type=Path, help="local SDK Android 35 platform JAR")
    try:
        extract(parser.parse_args())
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.returncode) from None


if __name__ == "__main__":
    main()
