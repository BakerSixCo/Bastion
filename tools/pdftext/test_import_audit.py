"""Regression checks for the offline kit bulk-import projection."""

import csv
import io
from contextlib import redirect_stdout
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from import_audit import audit, eligible_paths, inspect_source, kotlin_letters_digits, likely_binary


class ImportAuditTests(unittest.TestCase):
    def test_kotlin_letters_digits_are_bmp_letters_and_decimal_digits(self):
        self.assertEqual(kotlin_letters_digits("Aa\u00e9\u4e2d2\u0662\u00b2\u2160\u0301\U00010400\U0001d7d9"), 6)
        self.assertEqual(kotlin_letters_digits("123 AZ /%"), 5)

    def test_binary_sniff_counts_low_bytes_and_always_rejects_nul(self):
        self.assertFalse(likely_binary(b"\x01" + b"x" * 49))
        self.assertTrue(likely_binary(b"\x01" * 2 + b"x" * 48))
        self.assertTrue(likely_binary(b"x" * 8191 + b"\x00"))
        self.assertFalse(likely_binary(b"x" * 8192 + b"\x00"))

    def test_scope_matches_bulk_folder_depth_and_extensions(self):
        with TemporaryDirectory() as root:
            docs = Path(root)
            for name in ("UPPER.PDF", "reference/guide.MarkDown", "reference/inner/ignored.pdf",
                         "other/ignored.pdf", "photo.png"):
                candidate = docs / name
                candidate.parent.mkdir(parents=True, exist_ok=True)
                candidate.write_bytes(b"docs")
            self.assertEqual({p.relative_to(docs).as_posix() for p in eligible_paths(docs)},
                             {"UPPER.PDF", "reference/guide.MarkDown"})

    def test_pdf_magic_and_threshold_are_checked_before_plain_text(self):
        with TemporaryDirectory() as root:
            path = Path(root)
            renamed = path / "renamed.MD"
            renamed.write_bytes(b"%PDF" + b"\x00" * 41_996)
            (path / "renamed.MD.txt").write_text("letters" * 3 + "\f\f", encoding="utf-8")
            row, sparse = inspect_source(renamed, path, path)
            self.assertEqual((row.kind, row.outcome, row.pdf_threshold, row.letters_digits),
                             ("PDF", "indexed", 21, 21))
            self.assertEqual([(s.page, s.text_status) for s in sparse], [(2, "whitespace only")])
            (path / "renamed.MD.txt").write_text("x" * 20 + "\f°\f", encoding="utf-8")
            row, sparse = inspect_source(renamed, path, path)
            self.assertEqual(row.outcome, "rejected")
            self.assertEqual(sparse[0].text_status, "zero letters/digits")

    def test_pdf_looking_filename_requires_case_sensitive_magic(self):
        with TemporaryDirectory() as root:
            path = Path(root)
            file = path / "not.pdf"
            file.write_bytes(b"%pdf user text")
            row, pages = inspect_source(file, path, path)
            self.assertEqual((row.kind, row.outcome, pages), ("TEXT", "indexed", []))

    def test_audit_reports_only_accepted_sparse_pages_and_tracks_duplicates(self):
        with TemporaryDirectory() as root:
            kit = Path(root)
            docs, cache, out = kit / "docs", kit / ".textcache-pdfbox", kit / "out"
            docs.mkdir()
            cache.mkdir()
            (docs / "book.pdf").write_bytes(b"%PDF-content")
            (docs / "scan.pdf").write_bytes(b"%PDF-scan")
            (docs / "readme.md").write_bytes(b"test digest")
            (docs / "second.txt").write_bytes(b"test digest")
            (cache / "book.pdf.txt").write_text("x" * 20 + "\f\f°\fx\f", encoding="utf-8")
            (cache / "scan.pdf.txt").write_text("\f", encoding="utf-8")
            with redirect_stdout(io.StringIO()):
                audit(kit, out)
            summary = json.loads((out / "import-summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["outcomes"], {"indexed": 2, "rejected": 1, "skipped": 1})
            with (out / "import-sparse-pages.tsv").open(encoding="utf-8", newline="") as stream:
                rows = list(csv.DictReader(stream, delimiter="\t"))
            self.assertEqual([(r["source"], r["page"], r["letters_digits"]) for r in rows],
                             [("book.pdf", "2", "0"), ("book.pdf", "3", "0"), ("book.pdf", "4", "1")])


if __name__ == "__main__":
    unittest.main()
