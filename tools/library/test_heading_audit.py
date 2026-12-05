import unittest

import heading_audit
import headings


class HeadingAuditTests(unittest.TestCase):
    def test_paragraph_number_accepts_publisher_dashes(self):
        for dash in "-\u2013\u2014":
            with self.subTest(dash=dash):
                self.assertEqual(headings.numbering(f"4{dash}5. Prevention strategies", True), 3)

    def test_spans_split_only_at_whole_heading_lines_or_blank_lines(self):
        raw = "\r\nLead\r\n\r\n1. Heading\r\nBody with 1. Heading inline\r\n2. Heading\r\nTail"
        actual = [raw[start:end].strip() for start, end in
                  headings.block_spans(raw, {"1 heading", "2 heading"})]
        self.assertEqual(actual, ["Lead", "1. Heading\r\nBody with 1. Heading inline", "2. Heading\r\nTail"])

    def test_empty_stream_and_consecutive_heading_lines(self):
        self.assertEqual(list(headings.block_spans("\n \r\n", set())), [])
        raw = "A\nB\n"
        self.assertEqual(list(headings.block_spans(raw, {"a", "b"})), [(0, 2), (2, 4)])

    def test_miss_categories(self):
        cases = [
            (["A", "B"], [["A"]], "2a depth"),
            (["A"], [["A", "B"]], "2a depth"),
            (["A", "B"], [["C"]], "2d heading"),
            (["A", "B"], [["B"]], "2b ancestor"),
            (["CHAPTER 4 GRIDS"], [["Chapter 4", "GRIDS"]], "2c spelling"),
            (["Section 4. Heading"], [["Heading"]], "2c spelling"),
            (["CHAPTER 3 GRIDS"], [["CHAPTER 4 GRIDS"]], "2b ancestor"),
            (["4-1. Purpose"], [["4-2. Purpose"]], "2b ancestor"),
            (["A"], [["B"], ["A"]], "2d ambiguous paths"),
        ]
        for wanted, output, expected in cases:
            with self.subTest(wanted=wanted, output=output):
                self.assertEqual(heading_audit.classify(wanted, output), expected)


class HeadingSelectionTests(unittest.TestCase):
    def test_cached_body_walk_ignores_caption_and_furniture(self):
        document = {
            "body": {"children": [{"$ref": "#/groups/0"}, {"$ref": "#/texts/1"}]},
            "groups": [{"label": "section", "children": [{"$ref": "#/texts/0"}]}],
            "texts": [{"label": "section_header", "text": "Body", "level": 2},
                      {"label": "caption", "text": "Caption"},
                      {"label": "section_header", "text": "Furniture"}],
        }
        self.assertEqual(list(headings.docling_headings(document)), [document["texts"][0]])

    def test_model_position_wins_and_numbering_fills_gaps(self):
        mark = headings.Mark
        model = [mark(1, 600, 25, "Chapter 4 Grids", 1, None, top_aligned=True)]
        printed = [mark(1, 590, 20, "CHAPTER 4 GRIDS", 1, (12, True, False)),
                   mark(1, 520, 20, "Unconfirmed bold line", None, (12, True, False)),
                   mark(1, 500, 20, "4-1. Reference system", 3, (12, True, False))]
        actual = headings.combine(printed, [], model, 1, 800)
        self.assertEqual([(m.text, m.y, m.top_aligned) for m in actual],
                         [("CHAPTER 4 GRIDS", 600, True), ("4-1. Reference system", 500, False)])

    def test_outline_checks_ancestry_and_excludes_list_entries(self):
        mark = headings.Mark
        model = [mark(1, 650, 20, "Contents entry .......... 42", None, None),
                 mark(1, 580, 20, "A real heading", None, None)]
        outline = [(("Actual parent", "A real heading"), 580),
                   (("Figure 1 Example",), 490)]
        actual = headings.combine([], outline, model, 1, 800)
        self.assertEqual([(m.text, m.outline) for m in actual],
                         [("A real heading", ("Actual parent", "A real heading"))])

    def test_printed_baseline_and_model_top(self):
        printed = headings.Mark(1, 500, 20, "Printed heading", None, (12, True, False))
        top = headings.Mark(1, 500, 20, "Model heading", None, (12, True, False), top_aligned=True)
        self.assertAlmostEqual(headings.heading_top(printed), 509.6)
        self.assertEqual(headings.heading_top(top), 503)
        previous = ["Previous"]
        for mark, expected in ((printed, ["Printed heading"]), (top, previous)):
            mark_paths = [(headings.heading_top(mark), [mark.text])]
            self.assertEqual(headings.block_heading(mark_paths, 509.5, previous), expected)

    def test_printed_fallback_and_block_start(self):
        printed = headings.Mark(1, 520, 20, "Local printed heading", None, (12, True, False))
        self.assertEqual(headings.combine([printed], [], [], 1, 800), [printed])
        marks = [(650, ["Upper"]), (500, ["Next"])]
        self.assertEqual(headings.block_heading(marks, 660, ["Previous"]), ["Previous"])
        self.assertEqual(headings.block_heading(marks, 650, ["Previous"]), ["Upper"])
        self.assertEqual(headings.block_heading(marks, 480, ["Previous"]), ["Next"])


if __name__ == "__main__":
    unittest.main()
