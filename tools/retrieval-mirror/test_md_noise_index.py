"""Check that Markdown switches work through indexing, retrieval and study parsing."""
from contextlib import closing
import hashlib
import unittest

from build_index import add_document, chunk, connect, slice_utf16
from retrieve import Retriever
from screen_study import parse_variant


class MarkdownNoiseIndexTest(unittest.TestCase):
    def test_cleanup_changes_only_markdown_search_body_and_keeps_source_identity(self):
        source = "# Notes\n\n<!-- body -->\n\n[Visible](https://example.test/indextoken) text.\n"
        digest = hashlib.sha256(source.encode()).hexdigest()
        for filename, expected_url_hits in (("Notes.MARKDOWN", 0), ("Notes.txt", 1), ("Notes.pdf", 1)):
            with self.subTest(filename=filename), closing(connect()) as db:
                add_document(db, filename, source, markdown_cleanup=True, markdown_rows=True)
                self.assertEqual(db.execute("SELECT sha256, size_bytes FROM docs").fetchone()[:],
                                 (digest, len(source.encode())))
                self.assertEqual(db.execute(
                    "SELECT COUNT(*) FROM chunk_fts WHERE chunk_fts MATCH 'indextoken'"
                ).fetchone()[0], expected_url_hits)
                self.assertIn("Visible", Retriever(db).retrieve_library("visible")[0].plain_text)

    def test_opt_in_chunker_recovers_row_and_honors_hard_utf16_limit(self):
        row = "| Special Weather Statement | SPS | Operational |"
        source = "before " * 7 + "\n" + row + "\n" + "after " * 20
        def bodies(keep_rows):
            spans = chunk(source, target=58, max_size=70, markdown_rows=keep_rows)
            self.assertTrue(all(0 < span.end - span.start <= 70 for span in spans))
            return [slice_utf16(source, span.start, span.end) for span in spans]
        self.assertFalse(any(row in body for body in bodies(False)))
        self.assertTrue(any(row in body for body in bodies(True)))

    def test_study_switch_keeps_legacy_default(self):
        self.assertFalse(parse_variant("base=index.db,20000").markdown_headings)
        self.assertTrue(parse_variant("headings=index.db,20000,headings").markdown_headings)


if __name__ == "__main__":
    unittest.main()
