"""Offline integration checks for PDF assets, normalization, and cache page framing."""

import argparse
import csv
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from extract import HERE, normalize_pdf, pdfs_under


def write_page_fixture(path):
    def stream(content):
        return b"<< /Length %d >>\nstream\n" % len(content) + content + b"endstream"

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R 4 0 R 5 0 R] /Count 3 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] "
        b"/Resources << /Font << /F1 6 0 R >> >> /Contents 7 0 R >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] "
        b"/Resources << /Font << /F1 6 0 R >> >> /Contents 8 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
        stream(b"BT /F1 12 Tf 50 130 Td (coding) Tj 0 14 Td (Test en-) Tj ET\n"),
        stream(b"BT /F1 12 Tf 50 144 Td (Tail    page) Tj ET\n"),
    ]
    data = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for number, obj in enumerate(objects, 1):
        offsets.append(len(data))
        data.extend(b"%d 0 obj\n" % number + obj + b"\nendobj\n")
    xref = len(data)
    data.extend(b"xref\n0 %d\n0000000000 65535 f \n" % len(offsets))
    for offset in offsets[1:]:
        data.extend(b"%010d 00000 n \n" % offset)
    data.extend(b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(offsets), xref))
    path.write_bytes(data)


class ExtractionTests(unittest.TestCase):
    aar = None
    android_jar = None

    def test_doc_extract_normalization(self):
        self.assertEqual(normalize_pdf("\u00a0 A\t  B\r\n\r\n\nc-\nd \x1f"), "A B\n\ncd")
        self.assertEqual(normalize_pdf("a-\nb-\nc | .-\nd-\ne | f-\nG"), "ab-\nc | .-\nde | f-\nG")
        self.assertEqual(normalize_pdf("\u0085\u00e9-\n\u00e9\u0085"), "\u0085\u00e9\u00e9\u0085")
        self.assertEqual(normalize_pdf("a\u2011b\ufeff"), "a\u2011b\ufeff")

    def test_duplicate_basenames_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            docs = Path(temporary)
            (docs / "reference").mkdir()
            (docs / "same.pdf").touch()
            (docs / "reference" / "SAME.PDF").touch()
            with self.assertRaisesRegex(SystemExit, "Duplicate PDF basename"):
                pdfs_under(docs)

    def test_pinned_pdfbox_and_page_boundaries(self):
        with tempfile.TemporaryDirectory() as temporary:
            kit = Path(temporary)
            docs = kit / "docs"
            reference = docs / "reference"
            reference.mkdir(parents=True)
            for fixture in (HERE.parent / "pdfbox-fixtures").glob("*.pdf"):
                shutil.copyfile(fixture, reference / fixture.name)
            write_page_fixture(docs / "ordered-pages.pdf")
            (docs / "plain.md").write_text("# No extraction needed\n", encoding="utf-8")
            output = kit / ".textcache-pdfbox"
            output.mkdir()
            (output / "ordered-pages.pdf.txt").write_text("stale", encoding="utf-8")

            command = [sys.executable, "-B", HERE / "extract.py", "--kit", kit]
            for flag, value in (("--aar", self.aar), ("--android-jar", self.android_jar)):
                if value:
                    command.extend((flag, value))
            subprocess.run(command, check=True)

            self.assertEqual(sorted(path.name for path in output.iterdir()), [
                "base14-winansi.pdf.txt", "japan1-horizontal.pdf.txt",
                "japan1-vertical.pdf.txt", "ordered-pages.pdf.txt",
            ])
            self.assertEqual((output / "ordered-pages.pdf.txt").read_bytes(), b"Test encoding\f\fTail page\f")
            self.assertEqual((output / "base14-winansi.pdf.txt").read_text(encoding="utf-8"), "Caf\u00e9\f")
            for name in ("japan1-horizontal.pdf", "japan1-vertical.pdf"):
                raw = (output / f"{name}.txt").read_text(encoding="utf-8")
                self.assertTrue(raw.endswith("\f"))
                self.assertEqual(raw.count("\f"), 1)
                self.assertEqual("".join(raw.split()), "\u65e5\u672c")

            stream_cache = kit / "stream"
            timings = kit / "timings"
            failure = subprocess.run([*command, "--stream-order"], capture_output=True, text=True)
            self.assertNotEqual(failure.returncode, 0)
            self.assertIn("requires a separate --output", failure.stderr)
            subprocess.run([
                *command, "--stream-order", "--output", stream_cache, "--pdf", "ordered-pages.pdf",
                "--timings", timings,
            ], check=True)
            first, blank, last, eof = (stream_cache / "ordered-pages.pdf.txt").read_text(encoding="utf-8").split("\f")
            self.assertLess(first.index("coding"), first.index("Test en-"))
            self.assertEqual((blank, last, eof), ("", "Tail page", ""))
            with (timings / "page-times.tsv").open(encoding="utf-8", newline="") as result:
                measured = list(csv.DictReader(result, delimiter="\t"))
            self.assertEqual([row["page"] for row in measured], ["1", "2", "3"])
            self.assertGreater(int(measured[0]["strip_page_ns"]), 0)
            self.assertGreater(int(measured[2]["strip_page_ns"]), 0)
            self.assertEqual(measured[1]["strip_page_ns"], "")
            with (timings / "document-times.tsv").open(encoding="utf-8", newline="") as result:
                document, = csv.DictReader(result, delimiter="\t")
            self.assertEqual(document["pages"], "3")
            self.assertEqual(document["gate_pass"], "true")
            self.assertGreaterEqual(int(document["strip_ns"]),
                                    sum(int(row["strip_page_ns"] or "0") for row in measured))
            self.assertEqual((output / "ordered-pages.pdf.txt").read_bytes(), b"Test encoding\f\fTail page\f")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--aar")
    parser.add_argument("--android-jar")
    options = parser.parse_args()
    ExtractionTests.aar = options.aar
    ExtractionTests.android_jar = options.android_jar
    unittest.main(argv=[sys.argv[0]])
