from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))   # python -I does not add the script's folder

import heading_audit  # noqa: E402
import headings  # noqa: E402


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
            # Both leaves numbered: the numbers must agree for 2b and 2c (lib-headings-4-fix item 1).
            (["CHAPTER 3 GRIDS"], [["CHAPTER 4 GRIDS"]], "2d heading"),
            (["4-1. Purpose"], [["4-2. Purpose"]], "2d heading"),
            (["A", "4-1. Purpose"], [["B", "4-1. Purpose"]], "2b ancestor"),
            (["A", "4-1. Purpose"], [["B", "4-2. Purpose"]], "2d heading"),
            (["Purpose"], [["4-2. Purpose"]], "2c spelling"),
            (["Section 4. Heading"], [["4. Heading"]], "2c spelling"),
            (["Section 4. Heading"], [["5. Heading"]], "2d heading"),
            (["Mild cases"], [["Civil cases"]], "2d heading"),
            (["A"], [["B"], ["A"]], "2d ambiguous paths"),
        ]
        for wanted, output, expected in cases:
            with self.subTest(wanted=wanted, output=output):
                self.assertEqual(heading_audit.classify(wanted, output), expected)

    def test_gold_corrections_apply_only_to_the_tuning_pages_they_name(self):
        import copy

        pages = [{"doc": "d", "page": 1, "passages": [{"path": ["Title", "A"], "anchor": "bad W text"}],
                  "tables": [], "warnings": []}]
        payload = {"partition": "tuning", "gold_sha256": "g", "corrections": [
            {"doc": "d", "page": 1, "target": "passages", "index": 0, "field": "path", "from": ["Title", "A"],
             "to": ["A"], "reason": "title"},
            {"doc": "d", "page": 1, "target": "passages", "index": 0, "field": "anchor", "from": "bad W text",
             "to": "bad text", "reason": "malformed"}]}
        fixed = heading_audit.apply_corrections(copy.deepcopy(pages), payload, "tuning", "g")
        self.assertEqual(fixed[0]["passages"][0], {"path": ["A"], "anchor": "bad text"})
        for partition, gold, data in (("holdout", "g", pages), ("tuning", "other", pages),
                                      ("tuning", "g", [dict(pages[0], page=2)])):
            with self.subTest(partition=partition, gold=gold):
                with self.assertRaises(ValueError):
                    heading_audit.apply_corrections(copy.deepcopy(data), payload, partition, gold)
        stale = copy.deepcopy(payload)
        stale["corrections"][1]["from"] = "something else"
        with self.assertRaises(ValueError):
            heading_audit.apply_corrections(copy.deepcopy(pages), stale, "tuning", "g")

    def test_recorded_corrections_name_tuning_pages_only(self):
        import json

        split = json.loads((heading_audit.SAMPLE / "heading-split.json").read_text(encoding="utf-8"))
        payload = json.loads((heading_audit.SAMPLE / "tuning-corrections.json").read_text(encoding="utf-8"))
        tuning = {(entry["doc"], page) for entry in split["tuning"] for page in entry["pages"]}
        self.assertEqual(payload["gold_sha256"], split["gold_sha256"])
        self.assertTrue(all((entry["doc"], entry["page"]) in tuning and entry["reason"]
                            for entry in payload["corrections"]))

    def test_leaf_numbers(self):
        self.assertEqual(heading_audit.leaf_number("4–1. Purpose"), "4-1")
        self.assertEqual(heading_audit.leaf_number("CHAPTER 4 GRIDS"), "4")
        self.assertEqual(heading_audit.leaf_number("IV. Scope"), "iv")
        self.assertIsNone(heading_audit.leaf_number("Mild hypothermia"))
        self.assertIsNone(heading_audit.leaf_number("Purpose"))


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


class PublisherTreeTests(unittest.TestCase):
    def test_outline_requires_evidence_and_excludes_run_in_labels(self):
        mark = headings.Mark
        model = [mark(1, 700, 20, "Listed", None, None),
                 mark(1, 600, 20, "Bold callout sentence.", None, None),
                 mark(1, 550, 20, "1. Run-in:", 1, None),
                 mark(1, 500, 20, "2. Numbered", 1, None)]
        candidates = headings.combine(model, [], model, 1, 800,
                                      outline_titles={"Listed", "1. Run-in:"})
        self.assertEqual([(m.text, m.unlisted) for m in candidates],
                         [("Listed", False), ("Bold callout sentence.", True), ("2. Numbered", False)])

    def test_a_long_sentence_is_a_callout_not_a_heading(self):
        callout = "The goal of an evacuation is to move as few people as needed the shortest distance to safety."
        self.assertFalse(headings.admissible_heading(callout))
        for heading in ("THE PROCESS OF CHURNING.", "a. Body core temperature.", "Child Life Jacket Requirements",
                        "SUCTION, OXYGEN, AIRWAY, PHARMACY, MONITORS/MACHINE, END-TIDAL CARBON DIOXIDE (ETCO2) & "
                        "OTHER EQUIPMENT"):
            with self.subTest(heading=heading):
                self.assertTrue(headings.admissible_heading(heading))

    def test_unlisted_heading_only_below_an_outline_leaf(self):
        # lib-headings-4-fix item 4: the outline decides only the depths it covers.
        mark = headings.Mark
        outline = {1: [(("Equipment",), 700), (("Equipment", "Life Jackets"), 600)], 2: [(("Tips",), 700)]}
        running = {"parents": headings.outline_parents(outline)}
        self.assertEqual(running["parents"], {("Equipment",)})
        stack = []

        def step(text, path=None, unlisted=False):
            item = mark(1, 0, 0, text, None, None, path, raw=path, unlisted=unlisted)
            used = headings.sweep(stack, item, running, 12, [])
            return used, [title for _, title, _ in stack]

        self.assertEqual(step("Front callout", unlisted=True), (False, []))
        self.assertEqual(step("Equipment", ("Equipment",)), (True, ["Equipment"]))
        self.assertEqual(step("Bold callout", unlisted=True), (False, ["Equipment"]))
        self.assertEqual(step("Life Jackets", ("Equipment", "Life Jackets")), (True, ["Equipment", "Life Jackets"]))
        self.assertEqual(step("Accessibility", unlisted=True), (True, ["Equipment", "Life Jackets", "Accessibility"]))
        self.assertEqual(step("Child Requirements", unlisted=True),
                         (True, ["Equipment", "Life Jackets", "Child Requirements"]))
        self.assertEqual(step("Tips", ("Tips",)), (True, ["Tips"]))
        self.assertEqual(step("Safe Loading", unlisted=True), (True, ["Tips", "Safe Loading"]))

    def test_outline_entry_ending_in_a_colon_is_still_a_heading(self):
        # lib-headings-4-fix item 3: the colon rule is for proposed headings only.
        mark = headings.Mark
        model = [mark(1, 650, 20, "Before you start:", None, None)]
        outline = [(("Before you start:",), 650)]
        listed = headings.combine([], outline, model, 1, 800, outline_titles={"Before you start:"})
        self.assertEqual([(m.text, m.outline) for m in listed], [("Before you start:", ("Before you start:",))])
        destination_only = headings.combine([], outline, [], 1, 800, outline_titles={"Before you start:"})
        self.assertEqual([m.outline for m in destination_only], [("Before you start:",)])
        proposed = headings.combine([], [], model, 1, 800, outline_titles={"Something else"})
        self.assertEqual(proposed, [])

    def test_metadata_cover_wrapper_is_not_a_section_ancestor(self):
        mark = headings.Mark
        outline = [(("Manual Title", "Introduction"), 640)]
        model = [mark(1, 700, 20, "Manual Title", None, None),
                 mark(1, 640, 20, "Introduction", None, None)]
        actual = headings.combine([], outline, model, 1, 800, publication={"manual title"})
        self.assertEqual([(m.text, m.outline) for m in actual],
                         [("Introduction", ("Introduction",))])

    def test_cover_typography_and_repeated_title_fragment(self):
        from types import SimpleNamespace

        reader = SimpleNamespace(metadata=None)
        cover = [(640, 20, "Manual Title", (26, True, False)),
                 (560, 20, "Acknowledgments", (12, True, False))]
        titles = headings.publication_titles(reader, cover)
        self.assertEqual(titles, {"manual title"})
        self.assertTrue(headings.is_cover_title("MANUAL TITLE", titles))
        self.assertFalse(headings.is_cover_title("Acknowledgments", titles))

    def test_title_on_scanned_and_two_line_covers(self):
        # lib-headings-4-fix item 5.
        from types import SimpleNamespace

        reader = SimpleNamespace(metadata=None)
        two_lines = [(720, 214, "Complete Guide to", (30, False, False)), (687, 220, "Home Canning", (51, True, False)),
                     (600, 74, "Agriculture Information Bulletin No. 539", (12, True, False))]
        self.assertEqual(headings.publication_titles(reader, two_lines),
                         {"complete guide to home canning", "complete guide to", "home canning"})
        chapter = [(700, 72, "CHAPTER 1", (24, True, False)), (650, 72, "INTRODUCTION", (24, True, False))]
        self.assertEqual(headings.publication_titles(reader, chapter), set())
        archive = [(502, 139, "Historic, archived document", (24.5, True, False)),
                   (470, 139, "Do not assume content reflects current", (24.5, False, False))]
        self.assertEqual(headings.publication_titles(reader, archive,
                                                     first_headings=["Historic, archived document", "Contents",
                                                                     "ABCS OF MENDING", "Save Mending"]),
                         {"abcs of mending"})
        self.assertEqual(headings.publication_titles(reader, archive), set())
        wrapped = {2: [(("Toolkit Title",), 700)], 5: [(("Toolkit Title", "Introduction"), 700)]}
        self.assertEqual(headings.publication_titles(reader, [], outline=wrapped), {"toolkit title"})
        flat = {2: [(("Purpose",), 700)], 5: [(("Appendix A",), 700)]}
        self.assertEqual(headings.publication_titles(reader, [], outline=flat), set())

    def test_cover_title_is_an_exact_match_only(self):
        # lib-headings-4-fix item 2: the old suffix match dropped these real headings.
        for heading, title in (("How to use this Participant Workbook", "participant workbook"),
                               ("LAND NAVIGATION", "map reading and land navigation"),
                               ("Complete Guide to Home Canning", "home canning")):
            with self.subTest(heading=heading):
                self.assertFalse(headings.is_cover_title(heading, {title}))
                candidates = headings.combine([], [], [headings.Mark(1, 600, 20, heading, None, None)], 1, 800,
                                              publication={title})
                self.assertEqual([mark.text for mark in candidates], [heading])

    def test_outlined_title_in_a_multi_root_outline_stays_eligible(self):
        self.assertEqual(headings.outline_exempt({"field manual"}, {"Field Manual"}), {"field manual"})
        self.assertEqual(headings.outline_exempt({"field manual"}, {"Field Manual", "Appendix A"}), set())
        self.assertEqual(headings.outline_exempt({"field manual"}, {"Preface", "Appendix A"}), {"field manual"})
        self.assertEqual(headings.outline_exempt({"field manual"}, set()), {"field manual"})

    def test_two_line_chapter_collapses_outline_ancestry(self):
        chapter = headings.Mark(2, 710, 30, "Chapter 4 GRIDS", 1, (10, True, False))
        aliases = {}
        headings.combine([chapter], [(("Chapter 4", "GRIDS"), 708)], [], 2, 800,
                         aliases=aliases)
        self.assertEqual(headings.outline_path(("Chapter 4", "GRIDS", "Geography"), aliases),
                         ("Chapter 4 GRIDS", "Geography"))

    def test_numbered_paragraphs_remain_siblings_without_a_section_heading(self):
        mark = headings.Mark
        stack = []
        for text, depth in (("Chapter 4 GRIDS", 1), ("4-1. Reference system", 3),
                            ("4-2. Geographic coordinates", 3)):
            headings.advance(stack, mark(1, 700, 20, text, depth, None), 12, [])
        self.assertEqual([text for _, text, _ in stack], ["Chapter 4 GRIDS", "4-2. Geographic coordinates"])

    def test_unoutlined_parent_survives_style_and_missing_style(self):
        mark = headings.Mark
        parent = mark(1, 700, 20, "Parent", None, (12, True, False))
        child = mark(1, 640, 20, "First child", None, (10, True, False))
        sibling = mark(1, 590, 20, "Second child", None, (11.5, True, False))
        stack = []
        for item in (parent, child, sibling):
            headings.advance(stack, item, 12, [], local_styles=True)
        self.assertEqual([title for _, title, _ in stack], ["Parent", "Second child"])
        stack = []
        for item in (parent, mark(2, 500, 20, "Model-only child", None, None)):
            headings.advance(stack, item, 12, [], local_styles=True)
        self.assertEqual([title for _, title, _ in stack], ["Parent", "Model-only child"])

    def test_frozen_pdf_fallback_uses_name_and_checksum(self):
        import hashlib
        from pathlib import Path
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as directory:
            kit = Path(directory)
            wrong = kit / "library/files/A/sample.pdf"
            source = kit / "library/files/B/sample.pdf"
            for path, content in ((wrong, b"wrong"), (source, b"frozen")):
                path.parent.mkdir(parents=True)
                path.write_bytes(content)
            sha = hashlib.sha256(b"frozen").hexdigest()
            self.assertEqual(heading_audit.source_pdf(kit, {}, "docs/sample.pdf", sha), source)


if __name__ == "__main__":
    unittest.main()
