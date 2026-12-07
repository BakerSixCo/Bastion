from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))   # python -I does not add the script's folder

import headings  # noqa: E402
import sections  # noqa: E402
import structure_census  # noqa: E402


def text(label, orig, page=1, box=(10, 700, 200, 680), children=()):
    return {"label": label, "orig": orig, "text": orig, "children": [{"$ref": ref} for ref in children],
            "prov": [{"page_no": page, "bbox": {"l": box[0], "t": box[1], "r": box[2], "b": box[3],
                                                 "coord_origin": "BOTTOMLEFT"}}]}


class FakeLayer:
    """Characters as (stream index, char, left, bottom, right, top, size); generated spaces have no box."""

    def __init__(self, line):
        self.chars = []
        x = 10.0
        for i, ch in enumerate(line):
            if ch in " \n":
                self.chars.append((i, ch, None, None, None, None, 0.0))
            else:
                self.chars.append((i, ch, x, 100.0, x + 5, 110.0, 10.0))
            x += 6


class SectionRecordTests(unittest.TestCase):
    def test_agreement_tolerates_line_end_hyphens_quotes_and_bullets_only(self):
        self.assertEqual(sections.agreement_key("repre-\nsented boat’s • value"),
                         sections.agreement_key("represented boat's value"))
        self.assertNotEqual(sections.agreement_key("dose 10 mg"), sections.agreement_key("dose 100 mg"))

    def test_top_left_boxes_become_bottom_left(self):
        self.assertEqual(sections.bottom_left({"l": 1, "t": 100, "r": 50, "b": 120, "coord_origin": "TOPLEFT"}, 792),
                         (1, 672, 50, 692))
        self.assertEqual(sections.bottom_left({"l": 1, "t": 700, "r": 50, "b": 680, "coord_origin": "BOTTOMLEFT"},
                                              792), (1, 680, 50, 700))

    def test_part_text_keeps_stream_order_spaces_and_line_breaks(self):
        layer = FakeLayer("ab cd\nef")
        chars = [c for c in layer.chars if c[2] is not None]
        self.assertEqual(sections.part_text(layer, list(reversed(chars))), "ab cd\nef")

    def test_signal_words_make_warnings_but_ordinary_sentences_do_not(self):
        for value in ("NOTE: When computing", "Caution: All home-canned", "REMEMBER... Always check"):
            with self.subTest(value=value):
                self.assertTrue(sections.SIGNAL.match(value))
        for value in ("Notes on the map", "Warnings are posted by the State."):
            with self.subTest(value=value):
                self.assertFalse(sections.SIGNAL.match(value))

    def test_body_walk_groups_lists_skips_furniture_and_keeps_picture_headings(self):
        document = {
            "pages": {"1": {"size": {"width": 612, "height": 792}}},
            "texts": [text("page_header", "Running head"), text("section_header", "Darns"),
                      text("list_item", "(1) First"), text("list_item", "(2) Second"),
                      text("section_header", "BASIC STITCHES"), text("text", "Catch stitch"),
                      text("caption", "Figure 1. Stitches")],
            "groups": [{"label": "list", "children": [{"$ref": "#/texts/2"}, {"$ref": "#/texts/3"}]}],
            "pictures": [{"label": "picture", "children": [{"$ref": "#/texts/4"}, {"$ref": "#/texts/5"},
                                                           {"$ref": "#/texts/6"}],
                          "captions": [{"$ref": "#/texts/6"}], "footnotes": [],
                          "prov": [{"page_no": 1, "bbox": {"l": 0, "t": 400, "r": 300, "b": 100,
                                                           "coord_origin": "BOTTOMLEFT"}}]}],
            "tables": [],
            "body": {"children": [{"$ref": "#/texts/0"}, {"$ref": "#/texts/1"}, {"$ref": "#/groups/0"},
                                  {"$ref": "#/pictures/0"}]},
        }
        blocks = list(sections.blocks_of(document))
        self.assertEqual([(b["kind"], b["role"], b["heading"]) for b in blocks],
                         [("prose", None, True), ("list", None, False), ("prose", None, True),
                          ("prose", "figure", False), ("prose", "caption", False)])
        self.assertEqual(blocks[1]["docling"], "(1) First\n(2) Second")
        self.assertEqual(blocks[3]["parts"], [(1, (0, 100, 300, 400))])     # the whole picture region

    def test_table_spans_repeat_text_and_box_and_empty_cells_have_no_box(self):
        cell = lambda r0, r1, c0, c1, t: {"bbox": {"l": c0 * 100, "t": 100 + r0 * 20, "r": c1 * 100,
                                                   "b": 100 + r1 * 20, "coord_origin": "TOPLEFT"},
                                          "start_row_offset_idx": r0, "end_row_offset_idx": r1,
                                          "start_col_offset_idx": c0, "end_col_offset_idx": c1, "text": t}
        item = {"label": "table", "prov": [{"page_no": 1, "bbox": {"l": 0, "t": 100, "r": 300, "b": 160,
                                                                     "coord_origin": "TOPLEFT"}}],
                "data": {"num_rows": 2, "num_cols": 3,
                         "table_cells": [cell(0, 1, 0, 2, "Wide"), cell(0, 1, 2, 3, "C"), cell(1, 2, 0, 1, "x")]}}
        block = sections.table_block(item, {1: 792}, "Table 1")
        self.assertEqual(block["grid"], [[0, 0, 1], [2, None, None]])
        texts = {0: ("Wide", [1, 0, 692, 200, 672]), 1: ("C", [1, 200, 692, 300, 672]), 2: ("x", [1, 0, 672, 100, 652])}
        done = sections.finish_table(block, texts, sections.Counter())
        self.assertEqual(done["cells"], [["Wide", "Wide", "C"], ["x", "", ""]])
        self.assertEqual(done["cell_boxes"][0][0], done["cell_boxes"][0][1])
        self.assertIsNone(done["cell_boxes"][1][1])
        self.assertEqual(done["boxes"], [[1, 0, 692, 300, 632]])
        self.assertTrue(done["agrees"])

    def test_printed_only_heading_needs_a_number_where_the_model_proposed_none(self):
        bold = headings.Mark(1, 500, 40, "of your own, keeping in mind that the main idea", None, (11, True, True))
        numbered = headings.Mark(1, 400, 40, "4-2. Geographic coordinates", 3, (10, True, False))
        kept = headings.combine([bold, numbered], [], [], 1, 792, model_pages=True)
        self.assertEqual([mark.text for mark in kept], ["4-2. Geographic coordinates"])
        legacy = headings.combine([bold, numbered], [], [], 1, 792)
        self.assertEqual(len(legacy), 2)

    def test_place_uses_the_block_that_prints_the_heading_else_the_next_block_below(self):
        blocks = [{"order": 7, "text": "a. Body core temperature.", "boxes": [[1, 40, 503, 300, 490]]},
                  {"order": 8, "text": "b. Heat conservation. The primary", "boxes": [[1, 40, 403, 300, 380]]},
                  {"order": 9, "text": "Body text", "boxes": [[1, 40, 303, 300, 280]]}]
        whole = headings.Mark(1, 495, 40, "a. Body core temperature.", 4, (10, True, False))
        run_in = headings.Mark(1, 395, 40, "b. Heat conservation.", 4, (10, True, False))
        outline_only = headings.Mark(1, 320, 0, "Section", None, None, ("Section",), top_aligned=True)
        self.assertEqual(headings.place(whole, blocks), 7)
        self.assertEqual(headings.place(run_in, blocks), 7.5)
        self.assertEqual(headings.place(outline_only, blocks), 8.5)


class StructureCensusTests(unittest.TestCase):
    def test_toc_entries_need_a_title_and_a_page_number(self):
        self.assertEqual(structure_census.entries_in("Save mending 3 Keep a mending basket handy 3 Darns ...... 6"),
                         [("Save mending", "3"), ("Keep a mending basket handy", "3"), ("Darns", "6")])
        self.assertEqual(structure_census.entries_in("Preface iv Chapter text without a page"), [("Preface", "iv")])
        self.assertEqual(structure_census.entries_in("12 34"), [])

    def test_contents_heading(self):
        for value in ("Contents", "TABLE OF CONTENTS", "Table of Contents:"):
            with self.subTest(value=value):
                self.assertTrue(structure_census.CONTENTS.match(value))
        self.assertFalse(structure_census.CONTENTS.match("Contents of a first-aid kit"))


if __name__ == "__main__":
    unittest.main()
