"""Fixture tests for html_tree.py: publisher HTML into section rows, and the parse check that guards them.

Run with the library environment, which has lxml (the first extraction):
    tools/.venv-docling/Scripts/python -I -B tools/library/test_html_tree.py
"""
from contextlib import redirect_stdout
import copy
import dataclasses
import hashlib
import html
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))

import html_tree as ht  # noqa: E402
import pack  # noqa: E402

try:
    import lxml  # noqa: F401
except ImportError as error:                     # the parse check needs both parsers: never skip it quietly
    raise SystemExit("test_html_tree needs lxml: run it with tools/.venv-docling/Scripts/python -I") from error

FIXTURES = Path(__file__).resolve().parent / "html-fixtures"
SYNTHETIC = ht.site("Synthetic fixture", ["main#content"], drop=[".share", ".related-pages"],
                    drop_sections=["More Resources"])
REAL = {   # fixture -> the page it was cut from (fetched 2026-12-07)
    "cdc-heat-health-about.html": "https://www.cdc.gov/heat-health/about/index.html",
    "ready-heat.html": "https://www.ready.gov/heat",
    "nws-heat-illness.html": "https://www.weather.gov/safety/heat-illness",
    "medlineplus-heatillness.html": "https://medlineplus.gov/heatillness.html",
    "epa-emergency-disinfection.html":
        "https://www.epa.gov/ground-water-and-drinking-water/emergency-disinfection-drinking-water",
    "fda-power-outages-floods.html":
        "https://www.fda.gov/food/buy-store-serve-safe-food/food-and-water-safety-during-power-outages-and-floods",
}
LANTERN = "Camp Lantern Care"


def fixture(name):
    return (FIXTURES / name).read_bytes()


def page_path(name):
    """The URL path a real fixture was cut from (reviewed allowances name it); '/' for a synthetic fixture."""
    return urlsplit(REAL[name]).path or "/" if name in REAL else "/"


def both(data, rule):
    return (ht.assemble(ht.lxml_blocks(data, rule), rule), ht.assemble(ht.stream_blocks(data, rule), rule))


class SyntheticPageTests(unittest.TestCase):
    """Headings, nested lists, a table, a warning callout, images and a related-pages block, by hand."""

    @classmethod
    def setUpClass(cls):
        cls.rows, cls.notes, cls.differences, cls.refusal = ht.check(fixture("synthetic.html"), SYNTHETIC)

    def test_both_extractions_agree(self):
        self.assertIsNone(self.refusal)
        self.assertEqual(self.differences, [])

    def test_rows_follow_the_publisher_structure(self):
        self.assertEqual([(r["kind"], r["path"]) for r in self.rows], [
            ("prose", [LANTERN]),
            ("prose", [LANTERN, "Parts"]),                    # a figure caption is page text
            ("table", [LANTERN, "Parts"]),
            ("prose", [LANTERN, "Parts"]),
            ("list", [LANTERN, "Steps"]),
            ("warning", [LANTERN, "Steps"]),                  # the callout's own h4 is not a section heading
            ("prose", [LANTERN, "Steps", "Storage"]),         # h4 under h2: the skipped level is not invented
            ("prose", [LANTERN, "Cleaning"]),
            ("prose", [LANTERN, "Cleaning", "Globe care"]),   # a collapsed accordion panel is kept
        ])
        self.assertEqual(self.rows[-1]["text"], "Let the globe cool first.")

    def test_text_as_the_page_shows_it(self):
        self.assertEqual(self.rows[0]["text"],
                         "Test fixture text – not guidance.\nA lantern works best when it is clean and dry.")
        self.assertNotIn("screen-reader", json.dumps(self.rows))

    def test_nested_lists_keep_items_markers_and_order(self):
        rows = [r for r in self.rows if r["kind"] == "list"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["items"], [
            [0, "1.", "Check the tank."], [1, "•", "Look for cracks."], [1, "•", "Look for rust."],
            [0, "", "Then wipe it dry."], [0, "5.", "Fit the mantle."], [1, "a.", "Tie it on."],
            [1, "b.", "Burn it off."], [0, "6.", "Light it."]])
        self.assertEqual(rows[0]["text"], "1. Check the tank.\n  • Look for cracks.\n  • Look for rust.\n"
                                          "Then wipe it dry.\n5. Fit the mantle.\n  a. Tie it on.\n"
                                          "  b. Burn it off.\n6. Light it.")

    def test_table_cells_spans_and_caption(self):
        table = next(r for r in self.rows if r["kind"] == "table")
        self.assertEqual(table["caption"], "Table 1. Fuel use at 20 °C")
        self.assertEqual(table["cells"], [["Setting", "Hours per tank", "Hours per tank"],
                                          ["", "Summer", "Winter"],
                                          ["High", "4", "3"],
                                          ["High", "4.5*", "3.5"],
                                          ["Low", "9", ""]])

    def test_warning_callout_is_one_whole_row(self):
        warning = next(r for r in self.rows if r["kind"] == "warning")
        self.assertEqual(warning["text"], "Warning\nLet the lantern cool before you refill it.\n"
                                          "• Never refill indoors.")

    def test_images_are_skipped_with_a_note(self):
        images = [n for n in self.notes if n["note"] == "image skipped"]
        self.assertEqual(images, [
            {"note": "image skipped", "alt": "Diagram of a camp lantern", "path": [LANTERN, "Parts"]},
            {"note": "image skipped", "alt": "", "decorative": 'alt=""', "path": [LANTERN, "Parts"]},
            {"note": "image skipped", "alt": None, "path": [LANTERN, "Steps", "Storage"]}])
        self.assertNotIn("Diagram", json.dumps([r["text"] for r in self.rows]))

    def test_chrome_related_pages_and_hidden_text_left_out(self):
        text = json.dumps(self.rows)
        for absent in ("Skip to main content", "Home", "Share", "Print", "Stoves", "Related Pages", "Popular",
                       "Side content", "Footer text", "Hidden paragraph", "Hidden by style", "not content",
                       "More Resources", "Fuel\"", "Inside the left-out section"):
            self.assertNotIn(absent, text)
        self.assertIn({"note": "no words, left out", "kind": "prose", "text": " | ", "path": [LANTERN]},
                      self.notes)

    def test_every_left_out_region_is_listed(self):
        storage, globe = [LANTERN, "Steps", "Storage"], [LANTERN, "Cleaning", "Globe care"]
        listed = [(n["rule"], n.get("heading"), n["text"], n["path"], n.get("repeats"))
                  for n in self.notes if n["note"] == "left out"]
        self.assertEqual(listed, [
            ("outside content", None, "Skip to main content", [], None),      # text outside the content root
            ("outside content", None, "Home Gear", [], None),
            ("drop selector .share", None, "Share Print", [LANTERN], None),
            ("hidden class sr-only", None, "(for screen readers)", [LANTERN], None),
            ("in-page link list", None, "• Parts • Steps", [LANTERN], "kept headings"),
            ("hidden attribute", None, "Hidden paragraph.", storage, None),
            ("hidden style", None, "Hidden by style.", storage, None),
            ("drop section", "More Resources", "More Resources • Fuel Older Notes Inside the left-out section.",
             [LANTERN], None),
            ("drop selector .related-pages", None, "Related Pages Stoves", globe, None),
            ("chrome <aside>", None, "Popular Side content.", globe, None),
            ("outside content", None, "Footer text.", [], None)])
        for note in self.notes:
            if note["note"] == "left out":
                self.assertEqual(note["safety"], [])
                self.assertRegex(note["sha256"], "^[0-9a-f]{64}$")
        hidden = next(n for n in self.notes if n.get("rule") == "hidden attribute")
        self.assertEqual(hidden["sha256"], hashlib.sha256(b"Hidden paragraph.").hexdigest())


def planted_word(blocks):
    for i, block in enumerate(blocks):
        if block[0] == "prose" and " " in block[1]:
            words = block[1].split(" ")
            k = len(words) // 2
            words[k] = words[k][::-1] + "x"
            blocks[i] = ("prose", " ".join(words))
            return i
    raise AssertionError("no prose block to plant in")


def planted_cell(blocks):
    for i, block in enumerate(blocks):
        if block[0] == "table" and len(block[2]) > 1 and len(block[2][-1]) > 1:
            grid = copy.deepcopy(block[2])
            grid[-1] = [""] + grid[-1][:-1]           # the last row's cells shifted one column right
            blocks[i] = ("table", block[1], grid)
            return i
    raise AssertionError("no table block to plant in")


def planted_item(blocks):
    for i, block in enumerate(blocks):
        if block[0] == "list" and not block[2] and len(block[1]) > 1:
            lines = copy.deepcopy(block[1])
            del lines[1]                              # one list item dropped
            blocks[i] = ("list", lines) + tuple(block[2:])
            return i
    raise AssertionError("no list block to plant in")


class PlantedDifferenceTests(unittest.TestCase):
    """One planted difference per class, made in one extraction only, must fail the page."""

    CASES = (("synthetic.html", SYNTHETIC), ("epa-emergency-disinfection.html", None),
             ("fda-power-outages-floods.html", None), ("cdc-heat-health-about.html", None))

    def corrupt(self, plant, side):
        real = {"first": ht.lxml_blocks, "second": ht.stream_blocks}[side]

        def extract(data, rule, charset=None):
            blocks = real(data, rule, charset)
            plant(blocks)
            return blocks
        return mock.patch.object(ht, {"first": "lxml_blocks", "second": "stream_blocks"}[side], extract)

    def caught(self, name, rule, plant, side, field):
        rule = rule or ht.site_for(REAL[name])
        with self.corrupt(plant, side):
            rows, _, differences, refusal = ht.check(fixture(name), rule, path=page_path(name))
        self.assertIsNone(refusal)
        self.assertTrue(differences, f"{plant.__name__} in {name} ({side}) was not caught")
        self.assertIn(field, {d["field"] for d in differences})
        return differences

    def test_changed_word_is_caught(self):
        for name, rule in self.CASES:
            for side in ("first", "second"):
                with self.subTest(name=name, side=side):
                    found = self.caught(name, rule, planted_word, side, "text")
                    self.assertNotEqual(found[0]["first"], found[0]["second"])

    def test_shifted_cell_is_caught(self):
        for name, rule in (("synthetic.html", SYNTHETIC), ("epa-emergency-disinfection.html", None)):
            for side in ("first", "second"):
                with self.subTest(name=name, side=side):
                    found = [d for d in self.caught(name, rule, planted_cell, side, "cells") if d["field"] == "cells"]
                    self.assertEqual(found[0]["cell"][1], 0)          # the first shifted slot is reported

    def test_dropped_list_item_is_caught(self):
        for name, rule in self.CASES:
            for side in ("first", "second"):
                with self.subTest(name=name, side=side):
                    found = [d for d in self.caught(name, rule, planted_item, side, "items") if d["field"] == "items"]
                    self.assertEqual(found[0]["item"], 1)
                    self.assertNotEqual(found[0]["counts"][0], found[0]["counts"][1])

    def test_planted_page_writes_no_rows(self):
        with tempfile.TemporaryDirectory() as folder:
            register = Register(Path(folder))
            register.add("epa-emergency-disinfection.html")
            with self.corrupt(planted_cell, "first"):
                report = register.build()
            self.assertEqual(report["failed"], 1)
            self.assertEqual(report["pages"][0]["reason"], "parse check: the extractions differ")
            self.assertFalse(list((Path(folder) / "out").glob("*.jsonl")))


class RealPageTests(unittest.TestCase):
    """Six real US-government pages, stripped of scripts and styles only (see each fixture's first comment)."""

    @classmethod
    def setUpClass(cls):
        cls.result = {name: ht.check(fixture(name), ht.site_for(url), path=page_path(name))
                      for name, url in REAL.items()}

    def rows(self, name):
        return self.result[name][0]

    def notes(self, name):
        return self.result[name][1]

    def test_every_page_passes_the_parse_check(self):
        for name, (rows, _, differences, refusal) in self.result.items():
            with self.subTest(page=name):
                self.assertIsNone(refusal)
                self.assertEqual(differences, [])
                self.assertTrue(rows)

    def test_fixture_comment_names_a_government_source(self):
        for name, url in REAL.items():
            with self.subTest(page=name):
                self.assertIn(f"Source: {url} (US government work)", fixture(name)[:800].decode("utf-8"))
                self.assertLess(len(fixture(name)), 100_000)

    def test_cdc_syndicated_content_only(self):
        rows = self.rows("cdc-heat-health-about.html")
        self.assertEqual(rows[0]["path"], ["About Heat and Your Health", "Key points"])
        text = json.dumps(rows)
        for absent in ("On This Page", "Content Source", "For Everyone", "Facebook", "Espa"):
            self.assertNotIn(absent, text)
        symptoms = next(r for r in rows if r["kind"] == "list" and "Muscle cramping" in r["text"])
        self.assertEqual([i[2] for i in symptoms["items"]], ["Muscle cramping", "Unusually heavy sweating",
                                                             "Shortness of breath", "Dizziness", "Headaches",
                                                             "Weakness", "Nausea"])

    def test_ready_warning_callout_and_related_section(self):
        rows = self.rows("ready-heat.html")
        # FEMA marks this notice only with a bare "alert" class (fema-callout fcf6f6 alert), no info modifier, so it
        # stays a warning row: a callout of no stated kind is treated as the serious one.
        self.assertEqual(rows[0]["kind"], "warning")
        self.assertTrue(rows[0]["text"].startswith("If you are a disaster survivor"))
        self.assertEqual([r["kind"] for r in rows].count("warning"), 1)
        signs = next(r for r in rows if r["kind"] == "list" and r["text"].startswith("• Signs:\n"))
        self.assertEqual(signs["items"][:2], [[0, "•", "Signs:"],
                                              [1, "•", "Extremely high body temperature (above 103 degrees F)"]])
        section = next(n for n in self.notes("ready-heat.html") if n.get("rule") == "drop section")
        self.assertEqual((section["heading"], section["path"], section["safety"], section.get("allowed")),
                         ("Additional Resources", ["Extreme Heat"], ["children", "warning"], True))   # reviewed
        self.assertNotIn("Before Extreme Heat", [r["text"] for r in rows])          # the jump links
        text = json.dumps(rows)
        for absent in ("Avalanche", "Partner Toolkit", "feature_mini"):              # side nav, resources, alt text
            self.assertNotIn(absent, text)

    def test_nws_line_breaks_inside_list_items(self):
        rows = self.rows("nws-heat-illness.html")
        self.assertEqual(rows[0]["path"], ["Heat Cramps, Exhaustion, Stroke"])
        cramps = next(r for r in rows if r["path"][-1] == "Heat Cramps" and r["kind"] == "list")
        self.assertTrue(cramps["items"][1][2].endswith(
            "then stop giving water. \nSeek immediate medical attention if cramps last longer than 1 hour."))
        self.assertNotIn("Heat Safety Resources", json.dumps(rows))

    def test_medlineplus_summary_only(self):
        rows = self.rows("medlineplus-heatillness.html")
        self.assertEqual({tuple(r["path"]) for r in rows}, {("Heat Illness",), ("Heat Illness", "Summary")})
        self.assertEqual(rows[0]["text"], "Also called: Heat exhaustion, Heat stroke, Sunstroke")
        self.assertEqual(len(next(r for r in rows if r["kind"] == "list")["items"]), 4)

    def test_epa_bleach_table_every_cell(self):
        table = next(r for r in self.rows("epa-emergency-disinfection.html") if r["kind"] == "table")
        self.assertEqual(table["cells"], [
            ["Volume of Water", "Amount of 6% Bleach to Add*", "Amount of 8.25% Bleach to Add*"],
            ["1 quart/liter", "2 drops", "2 drops"],
            ["1 gallon", "8 drops", "6 drops"],
            ["2 gallons", "16 drops (1/4 tsp)", "12 drops (1/8 teaspoon)"],
            ["4 gallons", "1/3 teaspoon", "1/4 teaspoon"],
            ["8 gallons", "2/3 teaspoon", "1/2 teaspoon"]])
        self.assertNotIn("relacionada", json.dumps(self.rows("epa-emergency-disinfection.html")))

    def test_fda_jump_links_buttons_and_related_resources(self):
        rows, notes = self.rows("fda-power-outages-floods.html"), self.notes("fda-power-outages-floods.html")
        title = "Food and Water Safety During Power Outages and Floods"
        jump = next(n for n in notes if n.get("rule") == "in-page link list")
        # "Prepare Yourself Before Power Emergencies" holds a safety word. Its links (#power, #if, ...) match no id on
        # the page, so it is not a proven repeat of kept headings: it passes only by a reviewed allowance.
        self.assertEqual((jump["items"], jump["path"], jump["safety"], jump.get("repeats"), jump.get("allowed")),
                         (6, [title], ["emergencies"], None, True))
        section = next(n for n in notes if n.get("rule") == "drop section")
        self.assertEqual((section["heading"], section["path"], section["safety"]), ("Related Resources", [title], []))
        self.assertEqual([n["text"] for n in notes if n.get("rule") == "drop selector a.btn"],
                         ["Print & Share (PDF)", "Español (Spanish)", "Français (French)"])
        text = json.dumps(rows)
        for absent in ("Print & Share", "Fran", "Content current as of", "Tips on Drugs Damaged"):
            self.assertNotIn(absent, text)
        steps = next(r for r in rows if r["path"][-1] == "How to Boil or Disinfect Water To Make It Safe"
                     and r["kind"] == "list")
        self.assertEqual(steps["text"], "1. Boil the water for 1 minute.\n"
                                        "2. Let it cool, and store it in clean containers with covers.")


class ParserDisagreementTests(unittest.TestCase):
    """Real differences between the two parsers (not planted) fail the page."""

    RULE = ht.site("test", ["main"])

    def test_undeclared_charset_cannot_pass_silently(self):
        data = "<main><p>café crème</p></main>".encode("utf-8")
        rows, _, differences, refusal = ht.check(data, self.RULE)
        if rows and not differences:
            self.assertEqual(rows[0]["text"], "café crème")   # both decoded it the same way
        else:
            self.assertTrue(differences or refusal)
        rows, _, differences, _ = ht.check(data, self.RULE, charset="utf-8")   # the HTTP charset settles it
        self.assertEqual((rows[0]["text"], differences), ("café crème", []))

    def test_tokenizer_difference_fails_the_page(self):
        data = b'<meta charset="utf-8"><main><p>A &#128; B</p></main>'
        first, second = both(data, self.RULE)
        if first == second:
            self.skipTest("the installed libxml2 decodes &#128; as html.unescape does")
        self.assertEqual(second[0][0]["text"], "A " + html.unescape("&#128;") + " B")
        self.assertTrue(ht.compare(first, second))

    def test_html5_void_elements_libxml2_nests_content_in(self):
        # libxml2 2.11 does not know <embed>, <source> or <wbr> as void and nests what follows them inside them.
        # The first extraction reads that content as following the element, as HTML does.
        for markup, text, notes in (
                (b'<p>Text <embed src="x.pdf"> after the embed.</p>', "Text after the embed.",
                 [{"note": "embedded embed skipped", "path": []}]),
                (b'<figure><picture><source srcset="a.webp"><img alt="A river"></picture>'
                 b'<figcaption>Caption.</figcaption></figure>', "Caption.",
                 [{"note": "image skipped", "alt": "A river", "path": []}]),
                (b"<p>Super<wbr>long word.</p>", "Superlong word.", [])):
            with self.subTest(markup=markup):
                first, second = both(b'<meta charset="utf-8"><main>' + markup + b"</main>", self.RULE)
                self.assertEqual(ht.compare(first, second), [])
                self.assertEqual(first[0][0]["text"], text)
                self.assertEqual([n for n in first[1] if n["note"] != "left out"], notes)

    def test_refusals(self):
        for markup, reason in (
                ("<table role=presentation><tr><td>x</td></tr></table>", "layout table"),
                ("<ul><li><table><tr><td>x</td></tr></table></li></ul>", "table inside a list"),
                ("<table><tr><td>x</td></tr>stray</table>", "text outside table cells"),
                ("<ol reversed><li>x</li></ol>", "reversed ordered list")):
            with self.subTest(markup=markup):
                _, _, _, refusal = ht.check(f'<meta charset="utf-8"><main>{markup}</main>'.encode(), self.RULE)
                self.assertIn(reason, refusal)
        _, _, _, refusal = ht.check(b"<p>no main here</p>", self.RULE)
        self.assertIn("content selector matched nothing: main", refusal)


class CalloutTests(unittest.TestCase):
    """A callout is a warning row only when its classes say so, or when it is an alert of no stated kind."""

    RULE = ht.site("Callouts", ["main#content"])
    EXPECTED = {
        "uswds-warning": "warning", "uswds-error": "warning", "uswds-emergency": "warning",
        "bootstrap-danger": "warning", "caution-class": "warning",
        "bare-alert-class": "warning", "bare-alert-role": "warning",       # no stated kind: the serious one
        "uswds-info": "prose", "uswds-success": "prose", "bootstrap-info": "prose", "notice-variant": "prose",
        "info-with-alert-role": "prose",                                    # the modifier says info
        "info-and-warning": "warning",                                      # any warning word wins
    }

    def test_each_callout_class(self):
        rows, _, differences, refusal = ht.check(fixture("callouts.html"), self.RULE)
        self.assertIsNone(refusal)
        self.assertEqual(differences, [])
        kinds = {r["text"][len("Case "):-1]: r["kind"] for r in rows}
        self.assertEqual(kinds, self.EXPECTED)
        self.assertTrue(all(r["path"] == ["Callout Fixture"] for r in rows))

    def test_classes(self):
        for tag, attrs, warning in (
                ("div", {"class": "usa-alert usa-alert--warning"}, True),
                ("div", {"class": "usa-alert__body"}, False),         # a part of a callout, not a callout
                ("p", {"class": "usa-alert__text"}, False),
                ("div", {"class": "alerts-list"}, False),             # whole words only
                ("div", {"class": "fema-callout fcf6f6 alert"}, True),
                ("h4", {"class": "usa-alert--warning"}, False),       # callouts are blocks, not headings
                ("div", {"class": "lcds-alert lcds-alert--info"}, False),
                ("section", {"class": "usa-site-alert usa-site-alert--emergency"}, True),
                ("div", {"role": " Alert "}, True)):
            with self.subTest(tag=tag, attrs=attrs):
                self.assertEqual(ht.is_warning(tag, attrs), warning)


class MediaTests(unittest.TestCase):
    """Every skipped iframe, video, audio, object, embed or canvas in the main content leaves a note."""

    RULE = ht.site("Media", ["main#content"], drop_sections=["Related Videos"])

    def test_every_embed_is_noted_by_both_parsers(self):
        rows, notes, differences, refusal = ht.check(fixture("media.html"), self.RULE)
        self.assertIsNone(refusal)
        self.assertEqual(differences, [])          # notes are part of the parse check
        top, audio = ["Media Fixture"], ["Media Fixture", "Audio"]
        self.assertEqual([n for n in notes if n["note"].startswith("embedded ")], [
            {"note": "embedded iframe skipped", "title": "How to purify water", "host": "www.example.org",
             "path": top},
            {"note": "embedded audio skipped", "label": "Radio alert sample", "host": "media.example.org",
             "path": audio},
            {"note": "embedded video skipped", "path": audio},                      # a relative source has no host
            {"note": "embedded video skipped", "host": "video.example.org", "path": audio},   # its first <source>
            {"note": "embedded object skipped", "host": "www.example.org", "path": audio},
            {"note": "embedded embed skipped", "title": "Bleach chart", "host": "files.example.org", "path": audio},
            {"note": "embedded canvas skipped", "path": audio},
            {"note": "embedded iframe skipped", "title": "Hidden clip", "host": "player.example.org",
             "path": audio},                                                         # inside a hidden region
            {"note": "embedded iframe skipped", "host": "www.example.org", "path": top},   # in a dropped section
        ])
        self.assertEqual([r["text"] for r in rows], ["Watch the video below."])
        self.assertNotIn("Outside the main content", json.dumps(notes))   # media outside the content has no text

    def test_fda_video_is_noted(self):
        name = "fda-power-outages-floods.html"
        _, notes, _, _ = ht.check(fixture(name), ht.site_for(REAL[name]))
        self.assertIn({"note": "embedded iframe skipped", "host": "www.youtube.com",
                       "path": ["Food and Water Safety During Power Outages and Floods"]}, notes)

    def test_a_missing_media_note_fails_the_page(self):
        real = ht.stream_blocks

        def without_media_notes(data, rule, charset=None):
            return [b for b in real(data, rule, charset)
                    if not (b[0] == "note" and b[1]["note"].startswith("embedded"))]
        with mock.patch.object(ht, "stream_blocks", without_media_notes):
            _, _, differences, _ = ht.check(fixture("media.html"), self.RULE)
        self.assertIn("notes", {d["field"] for d in differences})


class DroppedTextTests(unittest.TestCase):
    """Left-out text is listed, and a safety word in it fails the page unless that exact text was reviewed."""

    STOVE = ht.site("Stove", ["main#content"])
    HEATER_TEXT = "Related Pages • Carbon Monoxide Poisoning • Space Heaters"
    HEATER_DIGEST = "1fe962b6f1be7edbdef63531c999f25c1301258f2acdfebb95ba002562c89abb"
    ALLOW = ("/", "drop section: Related Pages", HEATER_DIGEST)       # page path, rule, digest

    def heater(self, allow=()):
        return ht.site("Heater", ["main#content"], drop_sections=["Related Pages"], allow=allow)

    def test_safety_word_in_hidden_text_fails_the_page(self):
        rows, notes, differences, refusal = ht.check(fixture("dropped-safety.html"), self.STOVE)
        self.assertIsNone(rows)
        self.assertEqual(differences, [])                     # the parsers agree; the configuration is the risk
        self.assertIn("left-out text holds a safety word: hidden class visually-hidden (never)", refusal)
        hidden = next(n for n in notes if n["note"] == "left out")
        self.assertEqual(hidden["text"], "Never run a stove inside a tent.")   # the script inside is not text
        self.assertNotIn("allowed", hidden)

    def test_reviewed_allowance_passes_the_page(self):
        self.assertEqual(hashlib.sha256(self.HEATER_TEXT.encode("utf-8")).hexdigest(), self.HEATER_DIGEST)
        _, notes, _, refusal = ht.check(fixture("dropped-allowed.html"), self.heater())
        self.assertIn("drop section 'Related Pages' (poisoning)", refusal)      # without the allowance: fails
        rows, notes, differences, refusal = ht.check(fixture("dropped-allowed.html"), self.heater(allow=[self.ALLOW]))
        self.assertIsNone(refusal)
        self.assertEqual(differences, [])
        self.assertEqual([r["text"] for r in rows], ["Test fixture text: keep the heater on a hard floor."])
        section = next(n for n in notes if n["note"] == "left out")
        self.assertEqual((section["text"], section["sha256"], section["safety"], section["allowed"]),
                         (self.HEATER_TEXT, self.HEATER_DIGEST, ["poisoning"], True))

    def test_an_allowance_covers_only_its_exact_text(self):
        data = fixture("dropped-allowed.html").replace(b"Space Heaters", b"Space Heater")
        _, _, _, refusal = ht.check(data, self.heater(allow=[self.ALLOW]))
        self.assertIn("safety word", refusal)
        for path, rule in (("/other-page", self.ALLOW[1]), ("/", "drop section: Other")):   # page and rule are key
            with self.subTest(path=path, rule=rule):
                _, _, _, refusal = ht.check(fixture("dropped-allowed.html"),
                                            self.heater(allow=[(path, rule, self.HEATER_DIGEST)]))
                self.assertIn("safety word", refusal)
        for bad in (["not a digest"], [self.HEATER_DIGEST], [("no-slash", "rule", self.HEATER_DIGEST)]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                ht.site("Bad", ["main"], allow=bad)

    def test_register_run_lists_left_out_text_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as folder:
            register = Register(Path(folder))
            register.add("dropped-safety.html", url="https://www.epa.gov/stove")
            with mock.patch.dict(ht.SITES, {"epa.gov": self.STOVE}):
                report = register.build()
            page = report["pages"][0]
            self.assertEqual(page["status"], "failed")
            self.assertIn("safety word", page["reason"])
            self.assertEqual([(n["rule"], n["safety"]) for n in page["leftOut"]],
                             [("hidden class visually-hidden", ["never"])])
            self.assertFalse(list((Path(folder) / "out").glob("*.jsonl")))

    def test_left_out_text_is_part_of_the_parse_check(self):
        real = ht.stream_blocks

        def changed(data, rule, charset=None):
            return [("dropped", b[1], b[2].replace("tent", "tarp")) + tuple(b[3:]) if b[0] == "dropped" else b
                    for b in real(data, rule, charset)]
        with mock.patch.object(ht, "stream_blocks", changed):
            _, _, differences, _ = ht.check(fixture("dropped-safety.html"), self.STOVE)
        self.assertIn("notes", {d["field"] for d in differences})

    def test_safety_words(self):
        for text, words in (("Don’t do it", ["don't"]), ("DO  NOT enter", ["do not"]), ("Call 911 now", ["call 911"]),
                            ("Seek medical care", ["seek medical"]), ("Carbon monoxide poisoning", ["poisoning"]),
                            ("Warnings and cautions", ["cautions", "warnings"]), ("Nevertheless, safe", []),
                            ("Endangered species", []), ("forewarning", []), ("Emergency kit", ["emergency"])):
            with self.subTest(text=text):
                self.assertEqual(ht.left_note("test", text, [])["safety"], words)

    def test_decorative_images_are_noted_with_the_reason(self):
        # WCAG H67: only an empty alt marks an image decorative. Role presentation or none and aria-hidden hide it
        # from assistive technology only; it stays visible, so with alt text it is content (review round 3).
        for markup, decorative in ((b'<img src="a.png" alt="">', 'alt=""'), (b'<img src="a.png" alt="  ">', 'alt=""'),
                                   (b'<img src="a.png" alt="" role="presentation">', 'alt=""'),
                                   (b'<img src="a.png" alt="" aria-hidden="true">', 'alt=""'),
                                   (b'<img src="a.png" alt="Flag" role="presentation">', None),
                                   (b'<img src="a.png" alt="Flag" role="none img">', None),
                                   (b'<img src="a.png" alt="Valve settings" aria-hidden=" TRUE ">', None),
                                   (b'<img src="a.png" alt="Flag" role="img presentation">', None),
                                   (b'<img src="a.png" alt="Flag" aria-hidden="false">', None),
                                   (b'<img src="a.png">', None), (b'<img src="a.png" alt="A burn">', None)):
            with self.subTest(markup=markup):
                rows, notes, differences, refusal = ht.check(b'<meta charset="utf-8"><main><p>Text.</p>' + markup +
                                                             b"</main>", ht.site("t", ["main"]))
                self.assertEqual((differences, refusal), ([], None))
                images = [n for n in notes if n["note"] == "image skipped"]
                self.assertEqual(len(images), 1)
                self.assertEqual(images[0].get("decorative"), decorative)

    def test_links_are_noted_with_their_text(self):
        data = (b'<meta charset="utf-8"><main><h2>More information</h2><ul><li><a href="/a">Heat  stress</a></li>'
                b'<li><a href="https://x.gov/b">Cold <b>stress</b></a> (PDF)</li></ul><p>Read <a>no href</a>.</p>'
                b'</main>')
        rows, notes, differences, refusal = ht.check(data, ht.site("t", ["main"]))
        self.assertEqual((differences, refusal), ([], None))
        self.assertEqual([n for n in notes if n["note"] == "link"],
                         [{"note": "link", "text": "Heat stress", "path": ["More information"]},
                          {"note": "link", "text": "Cold stress", "path": ["More information"]}])

    def test_footnote_marks_are_superscript_and_noted(self):
        for markup, text, mark, target in (
                (b"symptoms:<sup>12</sup> rest", "symptoms:¹² rest", "12", None),
                (b'symptoms:<a href="#fn3">3</a> rest', "symptoms:³ rest", "3", "fn3"),
                (b'symptoms<sup><a href="#r1">1,2</a></sup> rest', "symptoms¹,² rest", "1,2", "r1"),
                (b"symptoms<sup>[4]</sup> rest", "symptoms[4] rest", "[4]", None),
                (b"symptoms<sup>*</sup> rest", "symptoms* rest", "*", None)):
            with self.subTest(markup=markup):
                # a footnote label on the page ("12 ...", "[4] ...", "* ...") makes a <sup> a mark
                rows, notes, differences, refusal = ht.check(
                    b'<meta charset="utf-8"><main><p>' + markup + b"</p><p>12 Note.</p><p>1 Note.</p><p>2 Note.</p>"
                    b"<p>[4] Note.</p><p>* Note.</p></main>",
                    ht.site("t", ["main"]))
                self.assertEqual((differences, refusal), ([], None))
                self.assertEqual(rows[0]["text"], text)
                marks = [n for n in notes if n["note"] == "footnote mark"]
                self.assertEqual(marks, [{"note": "footnote mark", "mark": mark, "target": target, "path": []}])
        for markup in (b"the 1<sup>st</sup> step", b"E = mc<sup>&#178;</sup>", b'see <a href="#top">top</a>'):
            with self.subTest(markup=markup):
                rows, notes, _, _ = ht.check(b'<meta charset="utf-8"><main><p>' + markup + b"</p></main>",
                                             ht.site("t", ["main"]))
                self.assertEqual([n for n in notes if n["note"] == "footnote mark"], [])

    def test_an_exponent_is_plain_superscript(self):
        # A <sup> with no link and no footnote label on the page is not a footnote mark (review round 3, (b)).
        rows, notes, differences, refusal = ht.check(
            b'<meta charset="utf-8"><main><h2>Floor area</h2><p>Floor area is 2 m<sup>2</sup>.</p></main>',
            ht.site("t", ["main"]))
        self.assertEqual((differences, refusal), ([], None))
        self.assertEqual(rows[0]["text"], "Floor area is 2 m\u00b2.")
        self.assertEqual([n for n in notes if n["note"] in ("footnote mark", "superscript")],
                         [{"note": "superscript", "mark": "2", "target": None, "path": ["Floor area"]}])

    def test_a_mark_in_a_heading_belongs_to_that_heading(self):
        rows, notes, differences, refusal = ht.check(
            b'<meta charset="utf-8"><main><h1>Equipment</h1><h2>Use<sup><a href="#n7">7</a></sup></h2>'
            b'<p>Turn the handle slowly.</p><h2>Exceptions</h2><p id="n7">For adults only.</p></main>',
            ht.site("t", ["main"]))
        self.assertEqual((differences, refusal), ([], None))
        marks = [n for n in notes if n["note"] == "footnote mark"]
        self.assertEqual([m["path"] for m in marks], [["Equipment", "Use\u2077"]])
        self.assertEqual([n["path"] for n in notes if n["note"] == "link"], [["Equipment", "Use\u2077"]])

    def test_in_page_links_name_their_target_path(self):
        rows, notes, differences, refusal = ht.check(
            b'<meta charset="utf-8"><main><h2 id="use">Use</h2><p>Match the valve to <a href="#rating">its rating</a>'
            b' and see <a href="#use">use</a> and <a href="/x">x</a>.</p><h2 id="rating">Ratings</h2><p>10 bar.</p>'
            b'</main>', ht.site("t", ["main"]))
        self.assertEqual((differences, refusal), ([], None))
        self.assertEqual([(n["text"], n.get("target"), n.get("targetPath")) for n in notes if n["note"] == "link"],
                         [("its rating", "rating", ["Ratings"]), ("use", "use", ["Use"]), ("x", None, None)])

    def test_a_repeated_heading_path_is_noted(self):
        rows, notes, differences, refusal = ht.check(
            b'<meta charset="utf-8"><main><h1>Equipment</h1><section><h2 id="a">Operation</h2><p>Open the valve.</p>'
            b'</section><section><h2 id="b">Operation</h2><p>Close the valve.</p></section></main>',
            ht.site("t", ["main"]))
        self.assertEqual((differences, refusal), ([], None))
        self.assertEqual([n for n in notes if n["note"] == "repeated heading path"],
                         [{"note": "repeated heading path", "path": ["Equipment", "Operation"]}])

    def test_in_page_link_lists_leave_no_link_notes_and_items_no_empty_lines(self):
        rows, notes, differences, refusal = ht.check(
            b'<meta charset="utf-8"><main><ul><li><a href="#a">Steps</a></li></ul><h2 id="a">Steps</h2>'
            b'<ul><li>Stack the wood.<br><br>Light it.</li></ul></main>', ht.site("t", ["main"]))
        self.assertEqual((differences, refusal), ([], None))
        self.assertEqual([n for n in notes if n["note"] == "link"], [])
        self.assertNotIn("\n\n", rows[0]["text"])
        self.assertEqual(" ".join(rows[0]["text"].split()), "\u2022 Stack the wood. Light it.")

    def test_repeated_headings_need_no_allowance(self):
        data = (b'<meta charset="utf-8"><main><ul><li><a href="#a">Never Use a Grill Indoors</a></li>'
                b'<li><a href="#b">Storage</a></li></ul><h2 id="a">Never use a grill indoors</h2><p>x</p>'
                b'<h2 id="b">Storage</h2><p>y</p></main>')
        rows, notes, _, refusal = ht.check(data, ht.site("t", ["main"]))
        self.assertIsNone(refusal)
        self.assertEqual([n for n in notes if n["note"] == "left out"][0]["repeats"], "kept headings")
        _, _, _, refusal = ht.check(data.replace(b"Storage</h2>", b"Packing</h2>"), ht.site("t", ["main"]))
        self.assertIn("in-page link list (never)", refusal)       # one link with no kept heading: not a repeat

    def test_on_this_page_aside_needs_no_allowance(self):
        # CDC's "On This Page" aside: a label, then links whose text is each a heading kept below.
        page = (b'<meta charset="utf-8"><main><aside><p>On This Page</p><a href="#a">Don&#8217;t wait&#8212; take '
                b'action</a> <a href="#b">Resources</a>%s</aside><h2 id="a">Don&#8217;t wait&#8212; take action</h2>'
                b'<p>x</p><h2 id="b">Resources</h2><p>y</p></main>')
        rows, notes, differences, refusal = ht.check(page % b"", ht.site("t", ["main"]))
        self.assertIsNone(refusal)
        self.assertEqual(differences, [])
        self.assertEqual((notes[0]["rule"], notes[0]["safety"], notes[0]["repeats"]),
                         ("chrome <aside>", ["don't"], "kept headings"))
        for extra in (b" <a href='#c'>Call 911</a>", b" <p>Don&#8217;t wait</p>"):   # not a whole kept heading
            with self.subTest(extra=extra):
                _, _, _, refusal = ht.check(page % extra, ht.site("t", ["main"]))
                self.assertIn("left-out text holds a safety word: chrome <aside>", refusal)


class SiteRuleTests(unittest.TestCase):
    """Per-site rules for collapsed panels the reader opens (reveal) and CMS page-layout tables (layout)."""

    TOGGLE = (b'<meta charset="utf-8"><main><h1>Lightning</h1><div class="toggle"><h3>Plan Ahead</h3>'
              b'<div class="toggle-body" style="display:none"><p>Never shelter under a tall tree.</p></div></div>'
              b'</main>')
    LAYOUT = (b'<meta charset="utf-8"><main><h1>Altitude</h1><table class="CS_Layout_Table"><tr><td>'
              b'<h2>Signs</h2><p>Headache and nausea.</p></td><td><ul><li>Rest</li><li>Go down</li></ul></td></tr>'
              b'</table></main>')

    def test_reveal_keeps_a_collapsed_panel(self):
        _, notes, _, refusal = ht.check(self.TOGGLE, ht.site("t", ["main"]))
        self.assertIn("left-out text holds a safety word: hidden style (never)", refusal)
        rows, notes, differences, refusal = ht.check(self.TOGGLE, ht.site("t", ["main"], reveal=["div.toggle-body"]))
        self.assertIsNone(refusal)
        self.assertEqual(differences, [])
        self.assertEqual([(r["path"], r["text"]) for r in rows],
                         [(["Lightning", "Plan Ahead"], "Never shelter under a tall tree.")])
        self.assertEqual([n for n in notes if n["note"] == "left out"], [])

    def test_layout_table_is_read_as_blocks(self):
        rows, _, differences, refusal = ht.check(self.LAYOUT, ht.site("t", ["main"]))
        self.assertIsNone(refusal)
        self.assertEqual([r["kind"] for r in rows], ["table"])            # without the rule: one table row
        rows, _, differences, refusal = ht.check(self.LAYOUT, ht.site("t", ["main"], layout=["table.CS_Layout_Table"]))
        self.assertIsNone(refusal)
        self.assertEqual(differences, [])
        self.assertEqual([(r["kind"], r["path"], r["text"]) for r in rows],
                         [("prose", ["Altitude", "Signs"], "Headache and nausea."),
                          ("list", ["Altitude", "Signs"], "• Rest\n• Go down")])

    def test_new_sites_are_recorded(self):
        for url, name in (("https://www.nps.gov/articles/campfires.htm", "NPS"),
                          ("https://www.fs.usda.gov/visit/know-before-you-go/if-you-get-lost", "USDA Forest Service"),
                          ("https://www.noaa.gov/jetstream/ocean/rip-currents/rip-current-safety", "NOAA"),
                          ("https://wwwnc.cdc.gov/travel/page/travel-to-high-altitudes", "CDC Travelers' Health")):
            with self.subTest(url=url):
                self.assertEqual(ht.site_for(url).name, name)


class TableGridTests(unittest.TestCase):
    def test_spans_agree_in_both_models(self):
        rows = [[("A", 1, 3), ("B", 2, 1)], [("C", 1, 1)], [("D", 1, 1), ("E", 1, 1)], [("F", 3, 1)]]
        expected = [["A", "B", "B"], ["A", "C", ""], ["A", "D", "E"], ["F", "F", "F"]]
        self.assertEqual(ht.tree_grid([rows]), expected)          # one row group
        self.assertEqual(ht.stream_grid([rows]), expected)

    def test_rowspan_zero_reaches_the_last_row(self):
        rows = [[("A", 1, 0), ("B", 1, 1)], [("C", 1, 1)], [("D", 1, 1)]]
        self.assertEqual(ht.tree_grid([rows]), [["A", "B"], ["A", "C"], ["A", "D"]])
        self.assertEqual(ht.stream_grid([rows]), ht.tree_grid([rows]))


class ConfigurationTests(unittest.TestCase):
    def test_selectors(self):
        rule = ht.selector("div.cms-content[role=main]")
        self.assertTrue(rule.matches("div", {"class": "x cms-content", "role": "main"}))
        self.assertFalse(rule.matches("div", {"class": "cms-content"}))
        self.assertTrue(ht.selector("[data-journey-next]").matches("div", {"data-journey-next": ""}))
        self.assertTrue(ht.selector("#topsum_section").matches("section", {"id": "topsum_section"}))
        for bad in ("div > p", "main p", "a:hover", ""):
            with self.assertRaises(ValueError):
                ht.selector(bad)

    def test_text_the_page_hides(self):
        rule = ht.site("test", ["main"], drop=[".share"])
        for attrs, why in (({"class": "sr-only"}, "hidden class sr-only"),
                           ({"class": "d-none"}, "hidden class d-none"), ({"class": "d-none d-md-block"}, None),
                           ({"class": "d-none d-md-none"}, "hidden class d-none"),
                           ({"style": "color:red; DISPLAY : none"}, "hidden style"),
                           ({"hidden": ""}, "hidden attribute"),
                           ({"class": "collapse"}, None), ({"aria-hidden": "true"}, None),
                           ({"class": "usa-accordion__content", "hidden": ""}, "hidden attribute"),   # no control
                           ({"role": "tabpanel", "hidden": ""}, "hidden attribute"),
                           ({"class": "x share"}, "drop selector .share")):
            with self.subTest(attrs=attrs):
                self.assertEqual(ht.left_out("div", attrs, rule), why)
        for attrs in ({"class": "usa-accordion__content", "hidden": "", "id": "p1"},
                      {"role": "tabpanel", "hidden": "", "id": "p1"}):     # a control on the page opens it
            with self.subTest(attrs=attrs, control=True):
                self.assertIsNone(ht.left_out("div", attrs, rule, frozenset({"p1"})))
                self.assertEqual(ht.left_out("div", attrs, rule, frozenset({"p2"})), "hidden attribute")
        self.assertEqual(ht.left_out("nav", {}, rule), "chrome <nav>")
        self.assertEqual(ht.left_out("form", {}, rule), "skipped <form>")

    def test_markers(self):
        self.assertEqual([ht.ol_marker(n, s) for n, s in ((3, "1"), (28, "a"), (2, "A"), (14, "i"), (9, "I"),
                                                           (0, "a"))], ["3.", "ab.", "B.", "xiv.", "IX.", "0."])

    def test_sites_fail_closed(self):
        for url, reason in (("https://www.usgs.gov/x", "no content selector recorded"),
                            ("http://www.cdc.gov/x.html", "no content selector recorded"),
                            ("https://medlineplus.gov/ency/article/000056.htm", "outside the pages")):
            with self.subTest(url=url):
                with self.assertRaisesRegex(ht.Refused, reason):
                    ht.site_for(url)
        self.assertEqual(ht.site_for("https://www.cdc.gov/heat-health/about/index.html").name, "CDC")
        self.assertEqual(ht.site_for("https://weather.gov/safety/heat").name, "NWS")


def page_check(url, markup, **rule_changes):
    """One review input, as the site's own rule reads it at that URL's path."""
    rule = ht.site_for(url)
    if rule_changes:
        rule = dataclasses.replace(rule, **rule_changes)
    return ht.check(b'<meta charset="utf-8">' + markup.encode(), rule, path=urlsplit(url).path)


def left_out(notes):
    return [(n["rule"], n["text"], n["safety"]) for n in notes if n["note"] == "left out"]


class ReviewRoundTwoTests(unittest.TestCase):
    """The hostile review's twelve inputs (html-tree-1 review round 2): each passed a wrong page or refused a right
    one before this round. Every one of them now gets the safe result."""

    CDC, EPA = "https://www.cdc.gov/x.html", "https://www.epa.gov/x"

    def test_01_shared_drop_rule_cannot_reverse_an_instruction(self):
        rows, notes, _, refusal = page_check(self.CDC, '<div class="syndicate"><h1>Guide</h1><p><span class="noindex">'
                                                       'Do </span><span class="noindex">not </span>use setting B.</p></div>')
        self.assertIsNone(rows)
        self.assertIn("joined left-out text", refusal)              # "Do" + "not" read together
        self.assertIn("(do not)", refusal)
        self.assertIn("cut from inside kept text: drop selector .noindex", refusal)   # a mid-sentence deletion
        self.assertEqual([n.get("inline") for n in notes if n.get("rule") == "drop selector .noindex"], [True, True])

    def test_01_mid_sentence_drop_fails_without_a_safety_word(self):
        _, _, _, refusal = page_check(self.CDC, '<div class="syndicate"><h1>Guide</h1><p>Use <span class="noindex">'
                                                'the small</span> setting.</p></div>')
        self.assertIn("cut from inside kept text: drop selector .noindex", refusal)
        rows, notes, _, refusal = page_check(self.CDC, '<div class="syndicate"><h1>Guide</h1><p>Use the small setting.'
                                                       '</p><div class="noindex"><p>Share</p></div></div>')
        self.assertIsNone(refusal)                                  # a whole block left out is not a cut
        self.assertNotIn("inline", next(n for n in notes if n.get("rule") == "drop selector .noindex"))

    def test_02_text_beside_the_selected_region_is_listed_and_checked(self):
        rows, notes, _, refusal = page_check(self.CDC, '<main><div class="syndicate"><h1>Guide</h1><p>Check the label.'
                                                       '</p></div><div class="usa-alert--warning">Never use setting B.'
                                                       '</div></main>')
        self.assertIsNone(rows)
        self.assertIn("outside content (never)", refusal)
        self.assertIn(("outside content", "Never use setting B.", ["never"]), left_out(notes))

    def test_03_rowspan_zero_ends_at_its_row_group(self):
        rows, _, differences, refusal = page_check(
            self.EPA, '<article class="article"><h1>Guide</h1><table><tbody><tr><th rowspan="0" scope="rowgroup">'
                      'Group A</th><td>2</td></tr></tbody><tbody><tr><th scope="row">Group B</th><td>8</td></tr>'
                      '</tbody></table></article>')
        self.assertEqual((refusal, differences), (None, []))
        self.assertEqual(rows[0]["cells"], [["Group A", "2"], ["Group B", "8"]])

    def test_04_repeat_exemption_needs_a_displayed_heading_at_the_link_target(self):
        rows, notes, _, refusal = page_check(
            self.EPA, '<article class="article"><h1>Guide</h1><ul><li><a href="#criteria">Never enter.</a></li></ul>'
                      '<h2 id="criteria">Entry criteria</h2><p>Check the barrier.</p><h2>Never enter.</h2></article>')
        self.assertIsNone(rows)
        self.assertIn("in-page link list (never)", refusal)
        self.assertIn("heading without rows (never)", refusal)      # a heading no row shows is left-out text
        self.assertNotIn("repeats", next(n for n in notes if n.get("rule") == "in-page link list"))

    def test_05_inline_svg_text_is_skipped_media_and_checked(self):
        rows, notes, _, refusal = page_check(
            self.EPA, '<article class="article"><h1>Guide</h1><p>Check the label.</p><svg width="300" height="30">'
                      '<text x="5" y="20">Never use setting B.</text></svg></article>')
        self.assertIsNone(rows)
        self.assertIn("skipped <svg> (never)", refusal)
        self.assertIn({"note": "embedded svg skipped", "path": ["Guide"]}, notes)
        rows, notes, _, refusal = page_check(self.EPA, '<article class="article"><h1>Guide</h1><p>Check the label. '
                                                       '<svg><title>Info</title><path d="M0"/></svg></p></article>')
        self.assertIsNone(refusal)                                  # an icon with no text is not listed
        self.assertEqual(([r["text"] for r in rows], [n for n in notes if "svg" in json.dumps(n)]),
                         (["Check the label."], []))

    def test_06_dropped_section_ends_at_its_container(self):
        rows, notes, differences, refusal = page_check(
            "https://wwwnc.cdc.gov/travel/x", '<div id="mainclass"><h1>Guide</h1><p>Check the label.</p><section>'
                                             '<h2>More Information</h2><p>References.</p></section><p>Adults only.</p>'
                                             '</div>')
        self.assertEqual((refusal, differences), (None, []))
        self.assertEqual([(r["path"], r["text"]) for r in rows], [(["Guide"], "Check the label."),
                                                                  (["Guide"], "Adults only.")])
        self.assertEqual(next(n["text"] for n in notes if n.get("rule") == "drop section"),
                         "More Information References.")

    def test_07_safety_words_match_911_written_any_way(self):
        _, _, _, refusal = page_check(
            "https://www.weather.gov/x", '<h1 class="location-pagetitle">Guide</h1><div class="cms-content"><p>Check '
                                         'the label.</p><div class="one-third-last"><p>Call 9-1-1 immediately.</p></div>'
                                         '</div>')
        self.assertIn("drop selector .one-third-last (call 9-1-1)", refusal)
        for text, words in (("Call 9 1 1", ["call 9 1 1"]), ("Dial 9-1-1 now", ["9-1-1"]), ("or 911.", ["911"]),
                            ("Call 9–1–1", ["call 9–1–1"]), ("Route 9116", [])):
            with self.subTest(text=text):
                self.assertEqual(ht.left_note("test", text, [])["safety"], words)

    def test_08_hidden_accordion_copy_needs_a_control_that_opens_it(self):
        markup = ('<article class="article"><h1>Guide</h1>%s<div class="old-accordion-copy" id="b" hidden><p>Use setting '
                  'B.</p></div><p>Use setting A.</p></article>')
        rows, notes, _, refusal = page_check(self.EPA, markup % "")
        self.assertIsNone(refusal)
        self.assertEqual([r["text"] for r in rows], ["Use setting A."])
        self.assertIn(("hidden attribute", "Use setting B.", []), left_out(notes))
        for control in ('<button aria-controls="b">Setting B</button>', '<a href="#b">Setting B</a>'):
            with self.subTest(control=control):
                rows, _, _, refusal = page_check(self.EPA, markup % control)
                self.assertIsNone(refusal)
                self.assertIn("Use setting B.", [r["text"] for r in rows])

    def test_09_warning_inside_a_list_is_never_folded_into_list_text(self):
        for markup in ('<ol><li><p>Check the label.</p><div class="usa-alert--warning">Never use setting B.</div></li>'
                       '</ol>', '<table><tr><td><div role="alert">Never use setting B.</div></td></tr></table>'):
            with self.subTest(markup=markup):
                rows, _, _, refusal = page_check(self.EPA, f'<article class="article"><h1>Guide</h1>{markup}</article>')
                self.assertIsNone(rows)
                self.assertIn("warning callout inside a list, table or caption", refusal)

    def test_10_an_allowance_names_its_page_and_rule(self):
        page = ('<div id="block-uswds-ready-page-title"><h1>Guide</h1></div><div id="block-uswds-ready-ready2017-system-'
                'main"><p>Check the label.</p>%s</div>')
        alert = '<aside class="usa-alert--warning" role="alert">Emergency Supply List</aside>'
        _, _, _, refusal = page_check("https://www.ready.gov/example", page % alert)
        self.assertIn("chrome <aside> (emergency)", refusal)        # reviewed as a PDF link on /kit, not this
        link = '<p><a class="fema-link" href="/x.pdf">Emergency Supply List</a></p>'
        _, notes, _, refusal = page_check("https://www.ready.gov/kit", page % link)
        self.assertIsNone(refusal)                                  # the reviewed allowance still applies
        self.assertTrue(next(n for n in notes if n.get("rule") == "drop selector .fema-link")["allowed"])
        for url, markup in (("https://www.ready.gov/heat", page % link), ("https://www.ready.gov/kit", page % alert)):
            with self.subTest(url=url, markup=markup):
                self.assertIn("(emergency)", page_check(url, markup)[3])

    def test_11_the_last_display_declaration_wins(self):
        rows, _, _, refusal = page_check(self.EPA, '<article class="article"><h1>Guide</h1><p style="display:none; '
                                                   'display:block">Never use setting B.</p></article>')
        self.assertIsNone(refusal)
        self.assertEqual([r["text"] for r in rows], ["Never use setting B."])
        for style, hidden in (("display:none; display:block", False), ("display:block;display:none", True),
                              ("display:none !important; display:block", True), ("DISPLAY: None", True),
                              ("display:none; display:nonsense", True), ("visibility:hidden;visibility:visible", False),
                              ("color:red", False), ("display:/* x */none", True)):
            with self.subTest(style=style):
                self.assertEqual(ht.style_hidden(style), hidden)

    def test_12_qualifier_in_a_shared_drop_fails_the_page(self):
        rows, _, differences, refusal = page_check(
            self.EPA, '<article class="article"><h1>Guide</h1><p>Use setting A.</p><div class="box--related-info"><p>For '
                      'adults only.</p></div></article>')
        self.assertIsNone(rows)
        self.assertEqual(differences, [])                           # all three parsers agree: the gate must catch it
        self.assertIn("drop selector .box--related-info (adults, only)", refusal)
        for text, words in (("Children under 6", ["children"]), ("if you are pregnant", ["pregnant"]),
                            ("Infants", ["infants"]), ("65 years old", ["years old"]), ("any age", ["age"]),
                            ("except", ["except"]), ("unless told", ["unless"]), ("Homepage", []), ("Agency", [])):
            with self.subTest(text=text):
                self.assertEqual(ht.left_note("test", text, [])["safety"], words)


class ThirdParserTests(unittest.TestCase):
    """html5lib (the WHATWG parsing algorithm) builds a third tree for the first extraction's walk."""

    def test_report_names_three_parsers(self):
        self.assertIn("html5lib 1.1", ht.parsers()["third"])

    def test_planted_difference_in_the_third_tree_is_caught(self):
        real = ht.html5lib_blocks

        def changed(data, rule, charset=None):
            blocks = real(data, rule, charset)
            planted_word(blocks)
            return blocks
        with mock.patch.object(ht, "html5lib_blocks", changed):
            _, _, differences, _ = ht.check(fixture("synthetic.html"), SYNTHETIC)
        self.assertIn(("text", "first, third"), {(d["field"], d["between"]) for d in differences})

    def test_html5lib_tree_matches_on_real_pages(self):
        for name, url in REAL.items():
            with self.subTest(page=name):
                rule = ht.site_for(url)
                third = ht.assemble(ht.html5lib_blocks(fixture(name), rule), rule)
                self.assertEqual(ht.compare(ht.assemble(ht.lxml_blocks(fixture(name), rule), rule), third), [])


class Register:
    """A temporary source register with fixture snapshots named by SHA-256, as lay-sources-1 stores them."""

    def __init__(self, root):
        self.root = root
        (root / "files").mkdir()
        self.entries = []

    def add(self, name, url=None, **fields):
        data = fixture(name)
        digest = hashlib.sha256(data).hexdigest()
        (self.root / "files" / f"{digest}.html").write_bytes(data)
        entry = {"id": name.rsplit(".", 1)[0], "file": f"files/{digest}.html", "title": name, "sha256": digest,
                 "url": url or REAL[name], "publisher": "fixture", "audience": "lay"}
        entry.update(fields)
        self.entries.append(entry)
        return entry

    def build(self):
        path = self.root / "register.json"
        path.write_text(json.dumps({"schemaVersion": 1, "entries": self.entries}), encoding="utf-8")
        with redirect_stdout(io.StringIO()):
            return ht.build(path, self.root / "out")


class BuildTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.register = Register(self.root)

    def test_register_run_writes_validated_rows_and_a_report(self):
        for name in REAL:
            self.register.add(name, charset="utf-8" if name.startswith("nws") else None)
        report = self.register.build()
        self.assertEqual((report["passed"], report["failed"]), (6, 0))
        self.assertIn("libxml2", report["parsers"]["first"])
        for page in report["pages"]:
            rows = [json.loads(line) for line in (self.root / "out" / page["file"]).read_text().splitlines()]
            self.assertEqual(len(rows), page["rows"])
            entry = next(e for e in self.register.entries if e["sha256"] == page["sha256"])
            for row in rows:
                self.assertEqual((row["doc"], row["sha256"], row["url"], row["format"], row["pages"],
                                  row["printed"], row["boxes"], row["ocr"]),
                                 (entry["file"], entry["sha256"], entry["url"], "html", [1], [None], [], False))
            ht.validate(rows, entry)             # pack.py's own checks, again, on what was written
            self.assertEqual(page["selector"]["main"], [s.text for s in ht.site_for(entry["url"]).main])
        saved = json.loads((self.root / "out" / "report.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["passed"], 6)

    def test_failures_are_reported_and_write_nothing(self):
        self.register.add("epa-emergency-disinfection.html", file="files/missing.html", sha256="0" * 64)
        self.register.add("cdc-heat-health-about.html", url="https://www.usgs.gov/heat")
        self.register.add("medlineplus-heatillness.html", url="https://medlineplus.gov/ency/article/000056.htm")
        self.register.add("ready-heat.html", url="https://www.epa.gov/heat")   # the EPA selector finds nothing
        report = self.register.build()
        self.assertEqual(report["passed"], 0)
        reasons = [p["reason"] for p in report["pages"]]
        self.assertEqual(reasons[0], "snapshot file not found")
        self.assertIn("no content selector recorded for 'usgs.gov'", reasons[1])
        self.assertIn("outside the pages", reasons[2])
        self.assertIn("content selector matched nothing: article.article", reasons[3])
        self.assertFalse(list((self.root / "out").glob("*.jsonl")))

    def test_changed_snapshot_fails_its_digest(self):
        entry = self.register.add("synthetic.html", url="https://www.cdc.gov/x.html")
        (self.root / entry["file"]).write_bytes(fixture("synthetic.html") + b" ")
        report = self.register.build()
        self.assertEqual(report["pages"][0]["reason"], "snapshot SHA-256 differs from the register")

    def test_pack_validation_rejects_a_bad_row(self):
        entry = {"file": "files/x.html", "sha256": "a" * 64, "title": "t"}
        good = ht.page_rows([{"kind": "table", "path": ["A"], "text": "x", "cells": [["1", "2"], ["3"]]}],
                            entry, "https://www.cdc.gov/x")
        with self.assertRaisesRegex(ValueError, "rectangular"):
            ht.validate(good, entry)


if __name__ == "__main__":
    unittest.main()
