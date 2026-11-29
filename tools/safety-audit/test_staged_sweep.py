"""Checks for explicit staging scope, readability and safe evidence locators."""

from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

from staged_sweep import artifacts, extract, page_in_scope, stage_files, slim_locator
from corpus import Source


class StagedSweepTest(unittest.TestCase):
    def test_only_nominated_batch_roots_are_included(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            roots = {x: root / x for x in ("lane-e", "claude")}
            for relative in ("lane-e/kit-8", "lane-e/.review-kit-8",
                             "lane-e/kit-13", "claude/kit-10-claude"):
                folder = root / relative
                folder.mkdir(parents=True)
                (folder / "one.md").write_text("Safety reference.", encoding="utf-8")
            actual, missing = stage_files(roots)
        self.assertEqual([(owner, batch) for owner, batch, _ in actual],
                         [("lane-e", "kit-8"), ("claude", "kit-10-claude")])
        self.assertIn("lane-e/kit-10", missing)

    def test_explicit_batches_leave_other_roots_unread(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "kit-13").mkdir()
            (root / "kit-13" / "one.md").write_text("Staged safety.", encoding="utf-8")
            result, missing = stage_files({"lane-e": root}, {"lane-e": ("kit-13",)})
        self.assertEqual([(owner, batch) for owner, batch, _ in result], [("lane-e", "kit-13")])
        self.assertEqual(missing, [])

    def test_text_count_is_separate_from_control_character_readability(self):
        self.assertEqual(artifacts("readable text"), 0)
        self.assertEqual(artifacts("Example\x07\ufffd\ue000\r\n"), 3)
        self.assertEqual(extract(Path("held.pdf"), b"HTML")[1], "file lacks PDF signature")

    def test_restricted_document_locator_releases_document_metadata(self):
        evidence = SimpleNamespace(
            source=Source("batch/file.pdf", None, "reference", (), "fixture"),
            page=5, line=12, offset=99,
        )
        row = {"sha256": "digest", "filename": "file.pdf", "clinical_page_filter": True}
        locator = slim_locator(evidence, {evidence.source.document: row})
        self.assertEqual(locator, {"source": "batch/file.pdf", "sha256": "digest"})
        self.assertTrue(page_in_scope("kit-8-claude", "First aid for local injury"))
        self.assertFalse(page_in_scope("kit-8-claude", "Administrative annex"))
        self.assertTrue(page_in_scope("kit-11", "General prevention survey"))


if __name__ == "__main__":
    unittest.main()
