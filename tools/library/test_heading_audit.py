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
            (["A"], [["B"], ["A"]], "2d ambiguous paths"),
        ]
        for wanted, output, expected in cases:
            with self.subTest(wanted=wanted, output=output):
                self.assertEqual(heading_audit.classify(wanted, output), expected)


if __name__ == "__main__":
    unittest.main()
