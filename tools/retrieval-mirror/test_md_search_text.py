import unittest

from md_search_text import markdown_search_text


class MarkdownSearchTextTest(unittest.TestCase):
    def test_converter_block_and_standalone_body_markers(self):
        source = (
            "# Field reference\r\n\r\n"
            "Source: https://example.test/official-record\r\n"
            "Edition: 2026-11-28\r\n"
            "Credit and licence: Example Archive, public domain.\r\n"
            f"Source HTML SHA-256: {'a' * 64}\r\n"
            "\r\n<!-- body -->\r\nRetain this paragraph.\r\n<!-- end -->\r\n"
        )
        projected = markdown_search_text(source)
        self.assertEqual(projected.count("\r\n"), source.count("\r\n"))
        self.assertTrue(projected.startswith("# Field reference\r\n"))
        self.assertIn("Retain this paragraph.\r\n", projected)
        for noise in ("example.test", "Edition", "Credit", "SHA-256", "<!--"):
            self.assertNotIn(noise, projected)

    def test_exact_source_page_uri_and_dates_are_metadata(self):
        plain = "Source page: https://example.test/page\n"
        dated = "Source page: https://example.test/page (Last Updated: Apr 14, 2025)\n"
        bold = "**Source URL:** <https://example.test/source>\n"
        detached = "<https://example.test/standalone>\n"
        prose = "Source: The example agency documents a separate use for https://example.test/diagram.\n"
        page_prose = "Source page: https://example.test/map (describes the northern trail).\n"
        credit_prose = "Credit and licence: keep this note outside the converter block.\n"
        distinct = plain + dated + bold + detached + prose + page_prose + credit_prose
        self.assertEqual(markdown_search_text(distinct), "\n\n\n\n" + prose + page_prose + credit_prose)

    def test_links_lose_only_markup_and_destinations(self):
        value = (
            'Use [field guide](./manual_(v2).md "ignored title") and ![visible diagram](diagram.png). '
            'The link [contact](<mailto:staff@example.test>) uses a label. '
            'Inline https://example.test/manual and <https://example.test/reference> remain.\n'
        )
        expected = (
            'Use field guide and visible diagram. The link contact uses a label. '
            'Inline https://example.test/manual and <https://example.test/reference> remain.\n'
        )
        self.assertEqual(markdown_search_text(value), expected)

    def test_literal_links_in_quoted_or_code_text_survive(self):
        tick = chr(96)
        tick_fence = tick * 4
        inline = f"{2*tick}([literal](example))\nSource page: https://example.test/code\n{2*tick}"
        fence_block = (f"{tick_fence}text\n"
                       "Source: https://example.test/example\n"
                       "[literal example](https://example.test/link)\n"
                       f"{3*tick}\n<!-- end -->\n{tick_fence}\n")
        tilde_block = "~~~ text\nhttps://example.test/tilde\n~~~\n"
        source = (
            fence_block + tilde_block + inline + "\n"
            "    [indented](sample.md)\n"
            "> [quoted](sample.md)\n"
            "\\[escaped](sample.md)\n"
            "Use [visible](sample.md).\n"
        )
        self.assertEqual(markdown_search_text(source), source.replace("[visible](sample.md)", "visible"))

    def test_large_known_inventory_and_unknown_comments(self):
        source = (
            "Introduction.\n"
            "<!-- Source SHA-256 and URL inventory\n"
            + ("a" * 64) + " https://example.test/generated\n"
            "-->\n"
            "<!-- Keep this comment with an unknown signature.\n"
            "Source page: https://example.test/unknown\n"
            "-->\n"
            "Text <!-- literal [markup](inside.md) --> [visible](outside.md).\n"
        )
        expected = (
            "Introduction.\n\n\n\n"
            "<!-- Keep this comment with an unknown signature.\n"
            "Source page: https://example.test/unknown\n"
            "-->\n"
            "Text <!-- literal [markup](inside.md) --> visible.\n"
        )
        self.assertEqual(markdown_search_text(source), expected)

    def test_unclosed_markup_remains_literal(self):
        source = "[partial](https://example.test/omitted\n<!-- body\nSource: https://example.test/unfinished\n"
        self.assertEqual(markdown_search_text(source), source)


if __name__ == "__main__":
    unittest.main()
