"""Bundle inventory, trusted copy fallback and publication-date regressions."""

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import sqlite3
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from bundle_sweep import (
    POST_DISASTER, Bundle, archive_location, inventory, publication, read_bundle, selected_rules,
)
from audit_core import Rule, scan_page
from corpus import Source


class ArchiveFixture:
    def __init__(self, path, blob):
        self.path = path
        self.blob = blob

    def has_entry_by_path(self, path):
        return path == self.path

    def get_entry_by_path(self, path):
        return SimpleNamespace(get_item=lambda: SimpleNamespace(
            mimetype="application/pdf", content=self.blob,
        ))


class BundleSweepTest(unittest.TestCase):
    def test_csv_and_sqlite_must_agree(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("create table docs(id integer,title text,filename text,provenance text,sha256 text)")
        db.execute("insert into docs values (1,'Title','files/a.pdf','From (a.zim)','digest')")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "doc-inventory.csv"
            path.write_text("doc_id,filename,provenance\n1,files/a.pdf,From (a.zim)\n", encoding="utf-8")
            row, = inventory(path, db)
            self.assertEqual((row.archive, row.path), ("a.zim", "files/a.pdf"))
            path.write_text("doc_id,filename,provenance\n1,files/a.pdf,From (b.zim)\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "provenance mismatch"):
                inventory(path, db)

    def test_byte_identical_alternate_preserves_original_archive_name(self):
        payload = b"recorded PDF bytes"
        row = Bundle(1, "source.zim", "files/a.pdf", "Title", sha256(payload).hexdigest())
        alternate = ArchiveFixture(row.path, payload)
        with patch("bundle_sweep.pdf_text", return_value=["Original page"]) as extract:
            kind, values, opening, note, pages, used = read_bundle(row, {POST_DISASTER: alternate}, None)
        extract.assert_called_once_with(payload)
        self.assertEqual((kind, values, opening, pages), ("PDF page", {1: "Original page"}, "Original page", 1))
        self.assertEqual((note, used, row.archive), ("byte-identical cross-archive copy",
                                                    POST_DISASTER, "source.zim"))

    def test_different_bytes_fall_back_to_exported_chunks(self):
        row = Bundle(1, "source.zim", "files/a.pdf", "Title", sha256(b"historical").hexdigest())
        archive = ArchiveFixture(row.path, b"alternate")
        with patch("bundle_sweep.pdf_text") as extract, \
             patch("bundle_sweep.text_chunks", return_value={2: "Exported record"}), \
             patch("bundle_sweep.exported_opening", return_value="Opening"):
            result = read_bundle(row, {POST_DISASTER: archive}, None)
        extract.assert_not_called()
        self.assertEqual(result[0], "indexed chunk")
        self.assertIsNone(result[-1])

    def test_edition_inference_preserves_uncertainty(self):
        self.assertEqual(publication("Course", "Course\n\n23 DECEMBER 2002\n")[0], "2002")
        self.assertEqual(publication("Course", "Course\n\n2004\n")[0], "2004")
        self.assertEqual(publication("Bundle package 2026", "Course\n© 2005\n")[0], None)
        self.assertEqual(publication("Course", "SURVIVAL MANUAL\nSUMMER 2002")[0], "2002")
        history = "First edition: 1994\nSecond edition: 2002\nThird revised edition: 2004"
        self.assertIsNone(publication("Food preparation", history)[0])
        row = Bundle(1, POST_DISASTER, "files/Food Preparation (14).pdf", "Food preparation", "")
        self.assertEqual(publication(row.title, history, row)[0], "2004")

    def test_prefilter_retains_multiline_and_snippet_anchored_reads(self):
        source = Source("fixture.pdf", "2001", "reference", (), "fixture")
        text = "Notes.\n\nA cold\nwater bath takes 4 minutes."
        rules = (
            Rule("bath", r"cold\s+water", ("duration",)),
            Rule("snippet", r"^A cold", ("duration",)),
            Rule("absent", r"unrelated topic", ("duration",)),
        )
        selected = selected_rules(text, rules)
        self.assertEqual(selected, rules[:2])
        self.assertEqual(list(scan_page(source, 1, text, selected)),
                         list(scan_page(source, 1, text, rules)))

    def test_indexed_chunk_is_never_reported_as_pdf_page(self):
        @dataclass
        class Row:
            source: Source
            page: int

        item = Row(Source("bundle.zim::a", None, "reference", (), "test"), 12)
        provenance = {"archive": "bundle.zim", "path": "a", "doc_id": 44,
                      "locator_type": "indexed chunk"}
        result = archive_location(item, {item.source.document: provenance})
        self.assertIsNone(result["page"])
        self.assertEqual((result["chunk"], result["doc_id"]), (12, 44))


if __name__ == "__main__":
    unittest.main()
