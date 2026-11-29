from contextlib import closing
import unittest

from build_index import add_document, connect
from bundle_ablation import WindowRetriever, bundle_docs, imported_archive
from zim_search import ZimLibrary


def provenance(archive):
    return f"From “Archive (test)” ({archive}) · PDF text layer extracted · 2026-11-28 05:00 · SHA-256 123456789abc…"


class BundleAblationTest(unittest.TestCase):
    def test_matches_only_bundle_import_provenance(self):
        self.assertEqual(imported_archive(provenance("test.ZIM")), "test.ZIM")
        for name in ("subdir/archive.zim", "C:archive.zim", " archive.zim", ".zim", "archive.epub", "a\x7f.zim"):
            with self.subTest(name=name):
                self.assertIsNone(imported_archive(provenance(name)))
        self.assertIsNone(imported_archive("note mentioning (archive.zim)"))

    def test_exclusion_keeps_the_live_fts_candidate_window(self):
        with closing(connect()) as db:
            add_document(db, "files/archive.pdf", "Orchids grow in some forests.",
                         provenance=provenance("zimgit-post-disaster_en_test.zim"))
            add_document(db, "owner.md", "An orchid has delicate petals.")
            bundles = bundle_docs(db)
            self.assertEqual(len(bundles), 1)
            stock = WindowRetriever(db, ZimLibrary(), set())
            filtered = WindowRetriever(db, ZimLibrary(), bundles.keys())
            original = stock.retrieve_library("orchid")
            ablated = filtered.retrieve_library("orchid")
            self.assertEqual(stock.window, filtered.window)
            self.assertEqual(len(stock.window), 2)
            self.assertIn("files/archive.pdf", [p.file for p in original])
            self.assertEqual([p.file for p in ablated], ["owner.md"])
