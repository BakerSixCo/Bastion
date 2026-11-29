"""Tests for recognized Markdown table spans and bounded cut movement."""
import unittest

from md_table_rows import find_table_rows, keep_row_whole


def utf16_units(text):
    raw = text.encode("utf-16-le")
    return "".join(chr(int.from_bytes(raw[i:i + 2], "little")) for i in range(0, len(raw), 2))


def rows_of(text, limit=1000):
    units = utf16_units(text)
    return [units[start:end] for start, end in find_table_rows(units, limit)]


class MarkdownTableRowsTest(unittest.TestCase):
    def test_recognizes_outer_pipe_row_and_standard_table_with_optional_outer_pipes(self):
        text = (
            "Before a copied row.\r\n"
            "  | Item | Value |\r\n\r\n"
            "Name | Description\r\n"
            ":--- | ---:\r\n"
            "Alpha | A longer description\r\n"
            "Prose terminates the table.\r\n"
            "An isolated inline pipe | is prose.\r\n"
        )
        self.assertEqual(rows_of(text), [
            "| Item | Value |",
            "Name | Description",
            ":--- | ---:",
            "Alpha | A longer description",
        ])

    def test_recognizes_loose_converter_rows_with_consistent_delimiters(self):
        text = (
            "one | alpha | first\n\n"
            "two | beta | second\n"
            "three | gamma | third\n"
            "break\n"
            "single | inline | pipes\n"
            "different | number | of | cells\n"
        )
        self.assertEqual(rows_of(text), [
            "one | alpha | first",
            "two | beta | second",
            "three | gamma | third",
        ])

    def test_respects_escaped_pipes_in_header(self):
        text = "A\\|B | C\n--- | ---\nD\\|E | F\n"
        self.assertEqual(rows_of(text), ["A\\|B | C", "--- | ---", "D\\|E | F"])

    def test_recognizes_even_escaped_backslash_before_a_delimiter(self):
        text = "A\\\\| B\n--- | ---\nC | D\n"
        self.assertEqual(rows_of(text), ["A\\\\| B", "--- | ---", "C | D"])

    def test_ignores_code_blocks_and_excess_blank_lines(self):
        text = (
            "~~~text\n| not | a table |\n~~~\n"
            "    | indented | code |\n"
            "one | a | b\n\n\n"
            "two | c | d\n"
            "three | e | f\n"
        )
        self.assertEqual(rows_of(text), [])

    def test_hard_limit_counts_utf16_units_and_retains_subsequent_short_rows(self):
        first = "| " + "😀" * 4 + " |"
        second = "| " + "😀" * 5 + " |"
        text = first + "\n" + second + "\n| end |\n"
        units = utf16_units(text)
        self.assertEqual(find_table_rows(units, 12), ((0, 12), (28, 35)))

    def test_keeps_recovered_same_code_row_whole_by_moving_internal_cut(self):
        row = "| Special Weather Statement | SPS | Operational |"
        text = "Padded earlier body.\n" + row + "\nMore text."
        rows = find_table_rows(text, 100)
        row_start, row_end = rows[0]
        chosen = text.index(" | SPS ")
        self.assertEqual(keep_row_whole(rows, 0, chosen, 100), row_start)
        self.assertEqual(keep_row_whole(rows, row_start, chosen, row_start + 100), row_end)
        self.assertEqual(text[row_start:row_end], row)
        self.assertEqual(keep_row_whole(rows, 0, row_start, 100), row_start)
        self.assertEqual(keep_row_whole(rows, row_start, chosen, chosen + 1), chosen)


if __name__ == "__main__":
    unittest.main()
