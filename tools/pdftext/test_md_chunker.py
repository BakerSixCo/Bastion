"""Kotlin-compatible spans for the copied Lane B chunker."""

import unittest

from md_chunker import chunk, chunk_bodies, slice_utf16, utf16_length


class MarkdownChunkerTests(unittest.TestCase):
    def test_heading_is_metadata_and_nested_title_uses_path(self):
        text = "# Document\r\nOpening words.\r\n## First\r\nSome body.\r\n### Detail\r\nAn answer."
        rows = list(chunk_bodies(text))
        self.assertEqual(
            [(span.heading, body) for span, body in rows],
            [("Document", "Opening words."), ("First", "Some body."), ("First \u203a Detail", "An answer.")],
        )

    def test_spans_count_utf16_and_preserve_original_body(self):
        text = "# Heading\n\n\U0001f4da catalogue.\n\n## Later\nHeld text."
        spans = chunk(text)
        self.assertEqual(spans[1].start, utf16_length(text[:text.index("\nHeld")]))
        self.assertEqual(slice_utf16(text, spans[0].start, spans[0].end).strip(), "\U0001f4da catalogue.")

    def test_long_heading_free_body_splits_at_hard_limit(self):
        rows = list(chunk_bodies("a" * 1010))
        self.assertEqual([len(body) for _, body in rows], [1000, 10])
        self.assertEqual([span.start for span, _ in rows], [0, 1000])


if __name__ == "__main__":
    unittest.main()
