"""Focused tests for Markdown metrics and indexed body projection."""

from collections import Counter
import unittest

from md_noise import audit_document, marks, merge_ranges, token_counts


def counts(text):
    return Counter(mark.kind for mark in marks(text))


class MarkdownNoiseTests(unittest.TestCase):
    def test_link_types_and_html_are_independent(self):
        text = "[Good label](https://example.test/path_(1)) <https://example.test/raw> <strong>x</strong> &amp;"
        self.assertEqual(counts(text), {"link": 1, "url": 2, "autolink": 1, "html": 3})
        link = next(mark for mark in marks(text) if mark.kind == "link")
        noise = "".join(text[a:b] for a, b in link.pieces)
        self.assertNotIn("Good label", noise)
        urls = [text[mark.start:mark.end] for mark in marks(text) if mark.kind == "url"]
        self.assertEqual(urls, ["https://example.test/path_(1)", "https://example.test/raw"])

    def test_table_pipes_use_row_context(self):
        text = "A | B\r\n---|---\r\na|b\r\n\r\nchoice | other\r\n\r\n|one|two|"
        self.assertEqual(counts(text)["table_pipe"], 6)
        self.assertNotIn("table_pipe", counts(r"escaped \| literal"))

    def test_converted_rows_without_a_markdown_rule(self):
        text = "A | B | C\n\n1 | 2 | 3\n\n4 | 5 | 6\n\n\nOnly | an | isolated line"
        doc, _ = audit_document(text, "example.md")
        self.assertEqual(doc["body_table_pipe"], 6)

    def test_heading_markup_is_separate_from_fts4_body(self):
        text = "# **Guide**\r\n\r\n\U0001f41c body **bold**\r\n"
        doc, chunks = audit_document(text, "example.md")
        self.assertEqual(doc["raw_bold"], 4)
        self.assertEqual((doc["body_bold"], doc["heading_bold"]), (2, 2))
        self.assertEqual((doc["raw_heading_hash"], doc["body_heading_hash"]), (1, 0))
        self.assertEqual((doc["body_utf16"], doc["noise_utf16"]), (16, 4))
        self.assertEqual((doc["noise_chunks"], doc["heading_markup_chunks"]), (1, 1))
        self.assertEqual(chunks[0]["start_utf16"], 15)
        self.assertEqual(chunks[0]["noise_overlap_tokens"], 0)

    def test_source_url_overlaps_without_double_charging_chars(self):
        line = "Source: [publisher](https://example.test/a)"
        doc, _ = audit_document(line, "example.md")
        self.assertEqual((doc["body_source_header"], doc["body_link"], doc["body_url"]), (1, 1, 1))
        self.assertEqual(doc["noise_utf16"], len(line))
        self.assertEqual(doc["body_tokens"], doc["noise_overlap_tokens"])

    def test_ranges_and_token_overlap(self):
        ranges = merge_ranges([(7, 10), (0, 3), (2, 7), (13, 14)])
        self.assertEqual(ranges, [(0, 10), (13, 14)])
        self.assertEqual(token_counts("The quick cat!", 0, 14, ranges), (3, 2))


if __name__ == "__main__":
    unittest.main()
