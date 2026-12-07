"""Tests for the source-card builder and its gates (task source-cards-1).

    tools\\.venv-docling\\Scripts\\python -I tools/knowledge/test_source_cards.py

The pattern, key and register-rule tests need only the standard library. The tests that read PDFs need pypdfium2
(tools/requirements.txt); the HTML tests need lxml for tools/library/html_tree.py and use html_tree's own publisher
fixtures (tools/library/html-fixtures/). Each group is skipped, with that reason, when its part is missing.
tools/.venv-docling has both libraries.
"""
from __future__ import annotations

import ast
import copy
import datetime
import importlib.util
import json
from pathlib import Path
import random
import re
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import source_cards as sc  # noqa: E402
import source_cards_plants as plants  # noqa: E402

PDFIUM = importlib.util.find_spec("pypdfium2") is not None
PATTERN_DATA = json.loads(sc.PATTERNS.read_text(encoding="utf-8"))
TERM_DATA = json.loads(sc.MEDICAL_TERMS.read_text(encoding="utf-8"))


def html_tree_missing():
    """Why the HTML tests cannot run, or None."""
    if importlib.util.find_spec("lxml") is None:
        return "lxml is not installed: run with tools/.venv-docling"
    try:
        sc.load_html_tree()
    except Exception as error:
        return f"html_tree is not available: {error}"
    return None


HTML_MISSING = html_tree_missing()


def compiled(item):
    return re.compile(item["regex"], re.IGNORECASE if "i" in item.get("flags", "") else 0)


class PatternDataTests(unittest.TestCase):
    """Every pattern in source-card-patterns.json against its own examples and non-examples."""

    def test_schema(self):
        self.assertEqual(PATTERN_DATA["schemaVersion"], 1)
        self.assertEqual(TERM_DATA["schemaVersion"], 1)
        ids = [item["id"] for item in PATTERN_DATA["crossReferences"] + PATTERN_DATA["inheritedContext"] +
               PATTERN_DATA["notCardedScope"]]
        self.assertEqual(len(ids), len(set(ids)), "pattern ids are unique")
        terms = [item["id"] for item in TERM_DATA["terms"]]
        self.assertEqual(len(terms), len(set(terms)), "medical term ids are unique")
        for item in PATTERN_DATA["crossReferences"]:
            self.assertIn(item["resolve"], sc.RESOLVERS, item["id"])
        for item in (PATTERN_DATA["crossReferences"] + PATTERN_DATA["inheritedContext"] +
                     PATTERN_DATA["notCardedScope"] + TERM_DATA["terms"] + PATTERN_DATA["stubSections"]["patterns"] +
                     [PATTERN_DATA["footnoteStart"], PATTERN_DATA["footnoteMarker"], PATTERN_DATA["leadIn"]]):
            self.assertTrue(item["examples"] and item["nonExamples"], item.get("id"))
            self.assertLessEqual(set(item.get("flags", "")), {"i"})
        for item in TERM_DATA["terms"]:
            self.assertEqual(item.get("flags"), "i", f"{item['id']}: terms match case-insensitively")

    def test_the_term_list_covers_the_reviewed_starting_list(self):
        # Owner-session review 12-07: the list must cover at least these words (one example each).
        start = ["first aid", "injury", "wound", "bleeding", "tourniquet", "fracture", "splint", "burn", "CPR",
                 "breathing", "airway", "choking", "shock", "hypothermia", "frostbite", "heat stroke", "dehydration",
                 "oral rehydration", "snakebite", "bite", "sting", "poison", "overdose", "dose", "mg", "medication",
                 "drug", "infection", "fever", "diarrhea", "casualty", "patient", "medic", "symptom", "treatment",
                 "pain", "unconscious", "pulse", "pregnancy", "childbirth", "malnutrition", "allergic",
                 "anaphylaxis"]
        # Trinity 12-07 (adopted from Gemini, stricter): the wider list.
        start += ["water disinfection", "purify", "purification", "boil water", "bleach", "sanitation", "latrine",
                  "foraging", "edible", "wild plants", "mushroom", "berries", "chemical exposure", "contaminated",
                  "radiation", "carbon monoxide", "lightning strike", "heat illness", "cold injury", "frostbite",
                  "immersion foot"]
        # The 30-unit audit (12-07, seed 20261207) found a cleared unit about these.
        start += ["altered mental status", "physical findings", "history findings", "diagnosis"]
        # Read in the units it cleared in two medical manuals, and in the audit's second draw.
        start += ["trauma", "Glasgow Coma Scale", "laceration", "lethargy", "blind finger sweep", "vesicants",
                  "nerve agent", "cyanogen", "combat stress"]
        patterns = sc.Patterns.load()
        for word in start:
            with self.subTest(word=word):
                self.assertTrue(patterns.medical_terms(f"About {word} here."))

    def test_medical_terms(self):
        self.check(TERM_DATA["terms"])

    def test_not_carded_scope_patterns(self):
        self.check(PATTERN_DATA["notCardedScope"])

    def test_scope_rule(self):
        patterns = sc.Patterns.load()
        self.assertIsNone(patterns.scope_problem(plants.SCOPE))
        self.assertEqual(plants.SCOPE, PATTERN_DATA["defaultScope"]["text"])
        # Any scope other than the default limits cards to a part the code does not check: not carded.
        for scope in ("Not carded: links only.", "Reference only.", "", "  ", None, 3,
                      "The health-topic summary only (the page's summary section).", plants.SCOPE + " Bears only."):
            self.assertIsNotNone(patterns.scope_problem(scope), scope)

    def test_pdfium_line_end_hyphen_is_a_hyphen(self):
        # PDFium reports a hyphen it found at a line end as code 2; shown as "-", it is a line-end hyphen to text_key.
        self.assertEqual(sc.pdfium_char(2), "-")
        self.assertEqual((sc.pdfium_char(0), sc.pdfium_char(0x41), sc.pdfium_char(0x110000)), ("", "A", ""))
        self.assertEqual(sc.text_key("hypo" + sc.pdfium_char(2) + "thermia"), sc.text_key("hypothermia"))

    def test_card_title_is_the_whole_heading_path(self):
        self.assertEqual(sc.card_title(["Snakebite", "What to do", "Don't:"]), "Snakebite > What to do > Don't:")
        self.assertEqual(sc.card_title(["  Heat   stroke "]), "Heat stroke")

    def test_phone_fields_from_the_register(self):
        entry = {"subjects": [{"area": "heat-illness", "class": 1}, {"area": "first-aid"}, {"area": "heat-illness"}],
                 "audienceStated": "For Everyone", "retrieved": "2026-12-07T14:48:22Z",
                 "lastReviewed": {"text": "Mar. 3, 2026", "date": "2026-03-03"}, "recheckBy": "2027-12-07"}
        self.assertEqual(sc.phone_fields(entry), {"subjects": ["heat-illness", "first-aid"],
                                                  "audienceStated": "For Everyone", "retrieved": "2026-12-07",
                                                  "lastReviewed": "2026-03-03", "recheckBy": "2027-12-07"})
        self.assertEqual(sc.phone_fields({"lastReviewed": None, "retrieved": "yesterday"}),
                         {"subjects": [], "audienceStated": None, "retrieved": None, "lastReviewed": None,
                          "recheckBy": None})

    def test_medical_terms_read_hyphen_broken_words(self):
        patterns = sc.Patterns.load()
        self.assertIn("hypothermia", patterns.medical_terms("signs of hypo-\nthermia"))
        self.assertIn("frostbite", patterns.medical_terms("frost-\nbite"))
        self.assertEqual(patterns.medical_terms("Build the shelter away from dead trees."), [])

    def test_procedures_the_term_list_missed(self):
        # Review round 3, finding 8.
        patterns = sc.Patterns.load()
        for text in ("Establish intravenous access.", "Start an IV line.", "Give an injection.", "Insert a catheter.",
                     "Use a nasal cannula.", "Give an intramuscular dose.", "Prepare for intubation.",
                     "Apply a chest seal.", "Give morphine.", "Fill the syringe.", "Hang normal saline.",
                     "Use the epinephrine auto-injector.", "Check the oxygen saturation.", "Suture the cut.",
                     "Call EMS."):
            with self.subTest(text=text):
                self.assertTrue(patterns.medical_terms(text))
        for text in ("Chapter IV covers knots.", "Clean the fuel injector.", "A fire needs oxygen."):
            with self.subTest(text=text):
                self.assertEqual(patterns.medical_terms(text), [])

    def test_thin_card_patterns(self):
        self.check(PATTERN_DATA["stubSections"]["patterns"])
        self.check([PATTERN_DATA["leadIn"]])
        self.assertEqual(sc.Patterns.load().thin_links_words, 8)

    def test_stubs_and_lead_ins_alone_are_not_carded(self):
        # Review round 3, thin cards: reject rather than merge.
        probe = SimpleNamespace(patterns=sc.Patterns.load(), row=lambda key: None)

        def thin(*rows):
            return bool(sc.thin_problems({"rows": [{"kind": kind, "text": text} for kind, text in rows]}, probe))

        listing = ("list", "• Drink water.\n• Rest in the shade.")
        self.assertTrue(thin(("prose", "Also called: Cat bites, Dog bites")))
        self.assertFalse(thin(("prose", "Also called: Cat bites"), ("prose", "Wash the bite with soap and water.")))
        self.assertTrue(thin(("prose", "To stay safe in the cold, take these steps.")))
        self.assertTrue(thin(("prose", "Heat stroke is an emergency."), ("prose", "Do the following:")))
        self.assertFalse(thin(("prose", "Follow these steps:"), listing))
        self.assertFalse(thin(("prose", "Call 911 now.")))
        self.assertFalse(thin(("prose", "In cold temperatures, your body loses heat faster than it can make it.")))

    def check(self, items):
        for item in items:
            regex = compiled(item)
            for text in item["examples"]:
                with self.subTest(pattern=item.get("id"), example=text):
                    self.assertIsNotNone(regex.search(text))
            for text in item["nonExamples"]:
                with self.subTest(pattern=item.get("id"), non_example=text):
                    self.assertIsNone(regex.search(text))

    def test_cross_reference_patterns(self):
        self.check(PATTERN_DATA["crossReferences"])

    def test_opening_reference_patterns(self):
        items = PATTERN_DATA["openingReferences"]
        self.assertEqual(len({item["id"] for item in items}), len(items))
        for item in items:
            self.assertIn(item["resolve"], sc.OPENING_RESOLVERS, item["id"])
            self.assertTrue(item["examples"] and item["nonExamples"], item["id"])
        self.check(items)
        nouns = PATTERN_DATA["openingNouns"]
        self.assertTrue(nouns["document"] and nouns["forward"] and nouns["about"])

    def test_opening_references_follow_the_documented_rule(self):
        probe = SimpleNamespace(patterns=sc.Patterns.load())

        def fails(first, *more):
            rows = [{"kind": kind, "text": text} for kind, text in ((("prose", first),) + more)]
            return bool(sc.opening_problems({"rows": rows}, probe))

        listing = ("list", "• Drink water.\n• Rest in the shade.")
        # Rule 1, self-reference: the card names its source and shows its heading path.
        self.assertFalse(fails("This page explains how to stay safe in the heat."))
        self.assertFalse(fails("This chapter covers common injuries."))
        self.assertFalse(fails("This section lists the supplies to keep."))
        # Rule 2, a colon-ended lead-in whose content follows in the card.
        self.assertFalse(fails("These tips can help you:", listing))
        self.assertFalse(fails("These symptoms include:", listing))
        self.assertFalse(fails("This is what to do:\n• Call 911."))
        self.assertTrue(fails("These tips can help you:"))
        # Rule 3, 'these' + a forward noun as the whole row, then a list.
        self.assertFalse(fails("These tips can help you stay cool.", listing))
        self.assertTrue(fails("These tips can help you stay cool.", ("prose", "Drink water.")))
        self.assertTrue(fails("These tips can help you stay cool. Drink water.", listing))
        self.assertTrue(fails("These symptoms need care at once.", listing))
        # Not references at all.
        for text in ("It is important to drink water.", "It is a good idea to rest.", "Those who work outdoors should "
                     "drink water.", "Above all, stay calm.", "As soon as you can, call 911.", "Heat stroke kills.",
                     "• Move to shade."):
            self.assertFalse(fails(text), text)
        # Fail closed: the code cannot tell what these point to.
        for text in ("This is a medical emergency.", "This step comes first.", "That is why speed matters.",
                     "They can bite.", "It is red and swollen.", "The above signs mean shock.",
                     "As described, keep the person warm.", "• These signs can return.", "1. This step comes first.",
                     "Those signs can return."):
            self.assertTrue(fails(text), text)
        # Only the first sentence of the first row counts.
        self.assertFalse(fails("Heat stroke kills. It is red and swollen."))
        self.assertFalse(fails("Move to shade.", ("prose", "They can bite.")))

    def test_inherited_context_patterns(self):
        self.check(PATTERN_DATA["inheritedContext"])

    def test_footnote_patterns(self):
        self.check([PATTERN_DATA["footnoteStart"], PATTERN_DATA["footnoteMarker"]])

    def test_numbered_references_capture_their_numbers(self):
        patterns = {name: regex for name, regex, _ in sc.Patterns.load().xrefs}
        found = patterns["paragraph-number"].search("see paragraphs 3-1 through 3-4")
        self.assertEqual(sc.numbers(found.group("n")), ["3-1", "3-4"])
        found = patterns["page-number"].search("on pages 4-5")
        self.assertEqual(sc.numbers(found.group("n"), ranges=True), ["4", "5"])
        self.assertEqual(sc.heading_number("4-21. Bleeding"), "4-21")
        self.assertEqual(sc.heading_number("Chapter 4 FIRST AID"), "4")
        self.assertEqual(sc.heading_number("Appendix B. Forms"), "b")

    def test_fixture_text_is_clean_by_construction(self):
        plants.check_fixture_text(sc.Patterns.load())


class KeyAndRegisterTests(unittest.TestCase):
    def test_key_tolerates_only_extraction_differences(self):
        self.assertEqual(sc.text_key("• Apply pres-\nsure ﬁrst – 10 °F­"),
                         sc.text_key("Apply pressure first - 10 °F"))
        self.assertEqual(sc.text_key("“Don’t”"), sc.text_key("\"Don't\""))
        self.assertEqual(sc.text_key("bleeding¹"), sc.text_key("bleeding1"))
        self.assertNotEqual(sc.text_key("10 minutes"), sc.text_key("15 minutes"))
        self.assertNotEqual(sc.text_key("-20 °F"), sc.text_key("20 °F"))
        self.assertNotEqual(sc.text_key("Do not cut"), sc.text_key("Do cut"))
        self.assertNotEqual(sc.text_key("4-21"), sc.text_key("421"))

    def test_medical_areas_are_the_registers_own(self):
        source = (sc.ROOT / "tools" / "kit" / "test_kit.py").read_text(encoding="utf-8")
        literal = next(node.value for node in ast.parse(source).body if isinstance(node, ast.Assign)
                       and any(getattr(t, "id", None) == "MEDICAL" for t in node.targets))
        self.assertEqual(sc.MEDICAL, frozenset(ast.literal_eval(literal)))
        self.assertTrue({"first-aid", "pediatrics", "poisoning", "cold-injury"} <= sc.MEDICAL)
        self.assertNotIn("nutrition", sc.MEDICAL)


@unittest.skipUnless(PDFIUM, "pypdfium2 is not installed: run with tools/.venv (tools/requirements.txt)")
class FixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        cls.lab = plants.Lab(Path(cls.temporary.name) / "lab", plants.SEED, 1, 6)
        cls.summary = cls.lab.build()
        cls.fixtures = list(cls.lab.fixtures.values())

    @classmethod
    def tearDownClass(cls):
        cls.lab.close()
        cls.temporary.cleanup()

    def units(self, fixture, doc=None):
        doc = doc or self.lab.clean(fixture)
        return [sc.build_unit(doc, run) for run in doc.runs]

    def find(self, test, fixtures=None):
        for fixture in fixtures or self.fixtures:
            for unit in self.units(fixture):
                if test(fixture, unit):
                    return fixture, unit
        self.fail("no fixture unit fits this test")

    def test_clean_fixture_library_gives_a_card_per_unit_without_a_table(self):
        # Every clean unit is carded, except those that show a table: the PDF table rule alone rejects them.
        tables = [(f, u) for f in self.fixtures for u in self.units(f) if plants.has_table(u)]
        self.assertTrue(tables)
        self.assertEqual(self.summary["rejected_units_by_gate"], {"Parse check": len(tables)})
        self.assertEqual(len(self.summary["cards"]), self.summary["units"] - len(tables))
        self.assertEqual(json.loads(Path(self.lab.args.page_only).read_text(encoding="utf-8")), [])
        for line in Path(self.lab.args.rejects).read_text(encoding="utf-8").splitlines():
            self.assertTrue(plants.table_rule_only({"Parse check": json.loads(line)["reasons"]}), line)
        self.assertTrue(self.summary["parse_engine"].startswith("pypdfium2"))

    def test_pdf_tables_wait_for_phase_two(self):
        # Review round 3, finding 7: a column moved down one row together with its cell boxes still agrees with
        # PDFium's text layer cell by cell, so only the table rule can reject it.
        fixture, unit = self.find(lambda f, u: plants.has_table(u))
        failed = sc.check_unit(unit, self.lab.clean(fixture))
        self.assertTrue(plants.table_rule_only(failed), failed)
        tried = 0
        for fixture, unit in ((f, u) for f in self.fixtures for u in self.units(f) if plants.has_table(u)):
            made = plants.plant_shifted_cells(random.Random(tried), self.lab, fixture, unit)
            if made is None:
                continue
            planted, doc, variant = made
            try:
                self.assertIn("with its cell boxes", variant)
                self.assertIn(sc.PDF_TABLE, " ".join(sc.check_unit(planted, doc).get("Parse check", [])))
            finally:
                doc.close()
            tried += 1
        self.assertGreaterEqual(tried, 3)

    def test_third_party_material_on_an_inherited_page_or_section_fails_rights(self):
        # Review round 3, finding 10: Rights read only the unit's own pages and heading path.
        fixture, unit = self.find(lambda f, u: not plants.has_table(u) and any(
            set(i["pages"]) - set(u["pages"]) for i in u["inherited"]))
        page = min(p for item in unit["inherited"] for p in item["pages"] if p not in unit["pages"])
        rights = dict(fixture.entry["rights"], thirdParty=[{"kind": "text", "pages": [page]}])
        self.assertIn("Rights", self.gates(fixture, unit, entry=dict(fixture.entry, rights=rights)))
        # A footnote the unit inherits from another section: third-party material located by that section's path.
        fixture, unit = self.find(lambda f, u: not plants.has_table(u) and any(
            i["text"][:1] in "*†" for i in u["inherited"]))
        note = next(item for item in unit["inherited"] if item["text"][:1] in "*†")
        rows = copy.deepcopy(fixture.rows)
        index = fixture.ids().index(note["id"])
        rows[index]["path"] = ["Partner box"]
        entry = dict(fixture.entry, rights=dict(fixture.entry["rights"],
                                                thirdParty=[{"kind": "text", "path": ["Partner box"]}]))
        doc = self.lab.context(fixture, rows=rows, entry=entry)
        try:
            built = plants.rebuild(doc, unit["path"], [item["id"] for item in unit["rows"]])
            self.assertIn(["Partner box"], [item["path"] for item in built["inherited"]])
            self.assertIn("Rights", sc.check_unit(built, doc))
        finally:
            doc.close()

    def test_a_medical_unit_makes_its_chapter_medical_in_a_source_that_is_not_lay(self):
        # Review round 3, finding 8: in a trained source with a medical area, a chapter that holds a medical unit is
        # medical throughout; a lay source keeps the per-unit decision.
        _, field = self.kinds()
        rows = copy.deepcopy(field.rows)
        index = next(k for k, row in enumerate(rows) if len(row["path"]) >= 2 and row["kind"] == "prose")
        chapter = rows[index]["path"][0]
        rows[index]["text"] += " Apply a tourniquet."
        for audience, spread in (("trained", True), ("lay", False)):
            entry = dict(plants.medical_subject_entry(field), audience=audience)
            doc = self.lab.context(field, rows=rows, entry=entry)
            try:
                units = [sc.build_unit(doc, run) for run in doc.runs]
                same = [u for u in units if u["path"][0] == chapter]
                self.assertGreater(len(same), 1)
                self.assertEqual(all(u["medical"] for u in same), spread, audience)
                self.assertTrue(any(u["medical"] for u in same))
                self.assertFalse(any(u["medical"] for u in units if u["path"][0] != chapter), audience)
            finally:
                doc.close()

    def test_cards_are_the_tree_rows_word_for_word(self):
        out = Path(self.lab.args.out)
        tree = {}
        for fixture in self.fixtures:
            for key, row in zip(fixture.ids(), fixture.rows):
                tree[key] = row
        for card_id in self.summary["cards"]:
            card = json.loads((out / f"{card_id}.json").read_text(encoding="utf-8"))
            self.assertEqual(card["asks"], [])
            for item in card["rows"] + card["inherited"]:
                self.assertEqual(item["text"], tree[item["id"]]["text"])
                if item["kind"] == "table":
                    self.assertEqual(item["cells"], tree[item["id"]]["cells"])
            for field in ("id", "doc", "sha256", "edition", "audience", "rights", "path", "pages", "printed",
                          "boxes", "words", "inherited", "rows", "label", "see_also", "asks"):
                self.assertIn(field, card)

    def test_inherited_context_carries_parent_warnings_and_footnotes(self):
        def footnote(item):
            return item["text"][:1] in "*†"

        fixture, unit = self.find(lambda f, u: len(u["path"]) == 3 and any(
            i["kind"] == "warning" and len(i["path"]) < 3 for i in u["inherited"]))
        for item in unit["inherited"]:
            if not footnote(item):
                self.assertEqual(item["path"], unit["path"][:len(item["path"])])
                self.assertLess(len(item["path"]), len(unit["path"]))
        fixture, unit = self.find(lambda f, u: any(footnote(i) for i in u["inherited"]))
        marks = {item["text"][0] for item in unit["inherited"] if footnote(item)}
        shown = [item["text"] for item in unit["rows"] + unit["inherited"] if not footnote(item)]
        self.assertTrue(all(any(mark in text for text in shown) for mark in marks))

    def test_planted_defects_small_run(self):
        result = plants.run(per_class=4, docs=6, control_docs=2, controls=12, log=lambda *_: None)
        for row in result["classes"] + result["html"].get("classes", []):
            with self.subTest(defect=row["class"]):
                self.assertEqual(row["planted"], 4)
                self.assertEqual(row["caught"], row["planted"], row["misses"])
                self.assertEqual(row["twin_failures"], 0)
        self.assertEqual(result["controls"]["rejected"], 0, result["controls"]["details"])
        self.assertEqual(result["controls"]["table_units_not_by_the_rule_alone"], 0, result["controls"])
        self.assertEqual((result["twin_failures"], result["html"]["twin_failures"]), ([], []))

    def test_a_failed_twin_or_control_anywhere_fails_the_run(self):
        # Review round 3, finding 12 (c): later plants filling the quota must not hide a failed twin.
        row = {"planted": 4, "caught": 4, "twin_failures": 0}
        result = {"classes": [dict(row)], "twin_failures": [], "html": {"classes": [dict(row)], "twin_failures": []},
                  "controls": {"units": 12, "rejected": 0, "table_units_not_by_the_rule_alone": 0}}
        self.assertTrue(plants.passed(result, 4, 12))
        for change in (lambda r: r["html"]["twin_failures"].append({"class": "media"}),
                       lambda r: r["twin_failures"].append({"class": "medical"}),
                       lambda r: r["html"]["classes"][0].update(twin_failures=1),
                       lambda r: r["classes"][0].update(twin_failures=1),
                       lambda r: r["controls"].update(rejected=1),
                       lambda r: r["controls"].update(table_units_not_by_the_rule_alone=1),
                       lambda r: r["controls"].update(units=11),
                       lambda r: r["classes"][0].update(caught=3),
                       lambda r: r["html"].update(skipped="no lxml")):
            broken = copy.deepcopy(result)
            change(broken)
            self.assertFalse(plants.passed(broken, 4, 12), broken)

    def gates(self, fixture, unit=None, **changes):
        doc = self.lab.context(fixture, **changes)
        try:
            built = sc.build_unit(doc, doc.runs[-1]) if unit is None else plants.rebuild(
                doc, unit["path"], [item["id"] for item in unit["rows"]])
            return sc.check_unit(built, doc)
        finally:
            doc.close()

    def kinds(self):
        medical = next(f for f in self.fixtures if f.entry["subjects"][0]["area"] == "first-aid")
        field = next(f for f in self.fixtures if f.entry["subjects"][0]["area"] != "first-aid")
        return medical, field

    def test_audience_rules(self):
        medical, field = self.kinds()
        _, medical_unit = self.find(lambda f, u: f is medical and u["medical"])
        _, field_unit = self.find(lambda f, u: f is field)
        self.assertFalse(field_unit["medical"])
        self.assertNotIn("Audience", self.gates(medical, medical_unit))
        for audience in ("trained", "official", "clinician", None):
            entry = dict(medical.entry, audience=audience)
            self.assertIn("Audience", self.gates(medical, medical_unit, entry=entry), audience)
        for audience, fails in (("trained", False), ("official", False), ("lay", False), ("clinician", True),
                                (None, True)):
            entry = dict(field.entry, audience=audience)
            self.assertEqual("Audience" in self.gates(field, field_unit, entry=entry), fails, audience)
        # Fail-safe: a document that lists no subject area counts as medical.
        self.assertIn("Audience", self.gates(field, field_unit, entry=dict(field.entry, subjects=[],
                                                                           audience="trained")))
        self.assertNotIn("Audience", self.gates(field, field_unit, entry=dict(field.entry, subjects=[],
                                                                              audience="lay")))

    def test_medical_is_decided_per_unit(self):
        medical, field = self.kinds()
        # A trained source that lists first aid among its areas: its units without a medical term pass.
        doc = self.lab.context(field, entry=plants.medical_subject_entry(field))
        try:
            for run in doc.runs:
                unit = sc.build_unit(doc, run)
                self.assertEqual((unit["medical"], unit["medical_terms"]), (False, []))
                self.assertNotIn("Audience", sc.check_unit(unit, doc))
        finally:
            doc.close()
        # The first-aid fixture as a trained source that also lists a non-medical area: exactly the units with a
        # term (path, rows, inherited) fail.
        mixed = medical.entry["subjects"] + [{"area": "land-navigation", "class": 2}]
        doc = self.lab.context(medical, entry=dict(medical.entry, audience="trained", subjects=mixed))
        seen = set()
        try:
            for run in doc.runs:
                unit = sc.build_unit(doc, run)
                text = "\n".join(unit["path"] + [sc.row_text(item) for item in unit["rows"] + unit["inherited"]])
                expected = bool(doc.patterns.medical_terms(text))
                seen.add(expected)
                self.assertEqual(unit["medical"], expected)
                self.assertEqual("Audience" in sc.check_unit(unit, doc), expected)
        finally:
            doc.close()
        self.assertIn(True, seen)

    def test_every_area_medical_makes_every_unit_medical(self):
        # Fail-safe (12-07 audit): in a document whose register areas are all medical, a unit without any term is
        # still medical, so a trained medical manual gives no cards and a lay one labels every card medical.
        medical, _ = self.kinds()
        self.assertTrue(sc.subject_areas(medical.entry) <= sc.MEDICAL)
        for audience in ("trained", "lay"):
            doc = self.lab.context(medical, entry=dict(medical.entry, audience=audience))
            try:
                for run in doc.runs:
                    unit = sc.build_unit(doc, run)
                    self.assertEqual(unit["medical"], True)
                    self.assertEqual(sc.medical_unit(dict(unit, rows=[], inherited=[], path=["Contents"]), doc),
                                     (True, ["(every subject area of the document is medical)"]))
                    self.assertEqual("Audience" in sc.check_unit(unit, doc), audience == "trained")
            finally:
                doc.close()

    def test_unreadable_path_counts_as_medical(self):
        _, field = self.kinds()
        doc = self.lab.context(field, entry=plants.medical_subject_entry(field))
        try:
            unit = sc.build_unit(doc, doc.runs[0])
            self.assertFalse(unit["medical"])
            for path in ([], None, "Heading", [""], ["  "], [3], ["Heading", None]):
                self.assertEqual(sc.medical_unit(dict(unit, path=path), doc), (True, ["(no readable heading path)"]),
                                 path)
            # Only-non-medical areas: never medical, whatever the path.
            plain = self.lab.context(field, entry=dict(field.entry, audience="trained"))
            try:
                self.assertEqual(sc.medical_unit(dict(unit, path=[]), plain), (False, []))
            finally:
                plain.close()
        finally:
            doc.close()

    def test_a_card_cannot_claim_to_be_non_medical(self):
        medical, _ = self.kinds()
        doc = self.lab.context(medical, entry=dict(medical.entry, audience="trained"))
        try:
            unit = next(u for u in (sc.build_unit(doc, run) for run in doc.runs) if u["medical"])
            forged = dict(unit, medical=False, medical_terms=[])
            reasons = sc.check_unit(forged, doc)["Audience"]
            self.assertTrue(any("differ from the medical-term check" in reason for reason in reasons))
            self.assertTrue(any("medical unit" in reason for reason in reasons))
        finally:
            doc.close()

    def test_flags_and_scope_keep_an_entry_off_the_card_list(self):
        fixture = self.fixtures[1]
        self.assertEqual(sc.ALLOWED_FLAGS, frozenset())
        self.assertEqual(self.gates(fixture), {})
        for flags in [[flag] for flag in plants.FLAGS] + [["historic"], "historic"]:
            failed = self.gates(fixture, entry=dict(fixture.entry, flags=flags))
            self.assertIn("Current", failed, flags)
            self.assertIn("Rights", failed, flags)
        for scope in plants.SCOPES[:-1]:
            failed = self.gates(fixture, entry=dict(fixture.entry, scope=scope))
            self.assertIn("Current", failed, scope)
            self.assertIn("Rights", failed, scope)
        self.assertEqual(self.gates(fixture, entry=dict(fixture.entry, scope=plants.SCOPE)), {})

    def test_rights_rules(self):
        fixture = self.fixtures[0]
        rights = fixture.entry["rights"]
        self.assertNotIn("Rights", self.gates(fixture))
        image = dict(rights, thirdParty=[{"kind": "image", "pages": [1], "credit": "Partner photo"}])
        self.assertNotIn("Rights", self.gates(fixture, entry=dict(fixture.entry, rights=image)))
        elsewhere = dict(rights, thirdParty=[{"kind": "text", "pages": [999], "credit": "Partner"}])
        self.assertNotIn("Rights", self.gates(fixture, entry=dict(fixture.entry, rights=elsewhere)))
        for broken in ({}, dict(rights, basis=""), dict(rights, attribution=None),
                       {k: v for k, v in rights.items() if k != "thirdParty"}, dict(rights, thirdParty=["credit"]),
                       dict(rights, thirdParty=[{"kind": "text"}])):
            self.assertIn("Rights", self.gates(fixture, entry=dict(fixture.entry, rights=broken)), broken)
        self.assertIn("Rights", self.gates(fixture, entry=dict(fixture.entry, flags=["third-party-sections"])))

    def test_third_party_locators_must_be_usable(self):
        fixture = self.fixtures[0]
        rights = fixture.entry["rights"]
        unit = self.units(fixture)[-1]

        def failed(*items):
            entry = dict(fixture.entry, rights=dict(rights, thirdParty=list(items)))
            return "Rights" in self.gates(fixture, unit, entry=entry)

        # Non-text kinds never reach a card, whatever their locator says (the lay register's shape).
        for kind in ("image", "video", "link", "audio", "embed"):
            self.assertFalse(failed({"kind": kind, "path": "Photo of a first aid kit in the page header"}), kind)
        # Text elsewhere, located by pages, a heading path or a quoted passage: passes.
        self.assertFalse(failed({"kind": "text", "path": ["Some other chapter"]}))
        self.assertFalse(failed({"kind": "text", "text": "A passage that is not on this card."}))
        # Text located on this unit: fails.
        self.assertTrue(failed({"kind": "text", "path": unit["path"][:1]}))
        self.assertTrue(failed({"kind": "text", "pages": unit["pages"]}))
        self.assertTrue(failed({"kind": "text", "text": unit["rows"][0]["text"]}))
        # Text that cannot be located: fails closed.
        for item in ({"kind": "text", "path": "Partner content in the sidebar (Mayo Clinic excerpt)"},
                     {"kind": "text", "path": []}, {"kind": "text", "pages": "3-4"}, {"kind": "text", "pages": [0]},
                     {"kind": "text", "text": "  "}, {"kind": "quote"}, {"kind": " ", "pages": [999]}):
            self.assertTrue(failed(item), item)

    def test_current_rules(self):
        fixture = self.fixtures[1]
        for label, fails in (("current", False), ("only-source", False), ("see-also", True),
                             ("older-guidance", True), ("historic", True)):
            self.assertEqual("Current" in self.gates(fixture, labels=[label] * len(fixture.rows)), fails, label)
        rows = copy.deepcopy(fixture.rows)
        rows[-1]["ocr"] = True
        self.assertIn("Current", self.gates(fixture, rows=rows))
        # An inherited caution labelled older guidance keeps the unit off the card list.
        _, unit = self.find(lambda f, u: f is fixture and u["inherited"])
        ids = fixture.ids()
        labels = ["older-guidance" if key == unit["inherited"][0]["id"] else "current" for key in ids]
        self.assertIn("Current", self.gates(fixture, unit, labels=labels))

    def test_scope_is_optional_for_pdf_entries_and_must_not_say_not_carded(self):
        fixture = self.fixtures[1]
        self.assertNotIn("scope", fixture.entry)
        self.assertEqual(self.gates(fixture), {})
        failed = self.gates(fixture, entry=dict(fixture.entry, scope="Not carded: index page."))
        self.assertEqual(set(failed), {"Current", "Rights"})

    def test_parse_check_fails_closed_without_a_text_layer(self):
        fixture = self.fixtures[0]
        doc = self.lab.context(fixture)
        doc._layer_error = "pypdfium2 is not installed"
        unit = sc.build_unit(doc, doc.runs[0])
        self.assertIn("Parse check", sc.check_unit(unit, doc))
        missing = self.lab.context(fixture, pdf=Path(self.temporary.name) / "absent.pdf")
        try:
            failed = sc.check_unit(sc.build_unit(missing, missing.runs[0]), missing)
            self.assertIn("Parse check", failed)
            self.assertIn("Verbatim", failed)
        finally:
            missing.close()

    def test_rows_without_page_boxes_fail_the_parse_check(self):
        # Publisher HTML rows have no page boxes; this gate cannot check them, so it rejects them.
        fixture = self.fixtures[2]
        rows = copy.deepcopy(fixture.rows)
        for row in rows:
            row["boxes"] = []
        self.assertIn("Parse check", self.gates(fixture, rows=rows))

    def test_a_section_split_in_reading_order_is_not_whole(self):
        def later_section(fixture, unit):
            ids = fixture.ids()
            last = ids.index(unit["rows"][-1]["id"])
            return next((i for i, row in enumerate(fixture.rows) if i > last and row["path"] != unit["path"]), None)

        fixture, unit = self.find(lambda f, u: len(u["rows"]) >= 3 and later_section(f, u) is not None)
        rows = copy.deepcopy(fixture.rows)
        first = fixture.ids().index(unit["rows"][0]["id"])
        moved = rows[first]
        rows.insert(later_section(fixture, unit) + 1, moved)
        del rows[first]
        doc = self.lab.context(fixture, rows=rows)
        try:
            for run in doc.runs_by_path[tuple(unit["path"])]:
                self.assertIn("Whole", sc.check_unit(sc.build_unit(doc, run), doc))
        finally:
            doc.close()

    def test_rows_before_any_heading_are_not_a_card(self):
        fixture = self.fixtures[0]
        rows = copy.deepcopy(fixture.rows)
        rows[0]["path"] = []
        doc = self.lab.context(fixture, rows=rows)
        try:
            unit = sc.build_unit(doc, doc.runs[0])
            self.assertEqual(unit["path"], [])
            self.assertIn("Whole", sc.check_unit(unit, doc))
        finally:
            doc.close()

    def test_resolvable_cross_references_pass(self):
        # 'Use Table N' with the caption in the unit, and 'the steps below' before the list, are in the fixtures.
        fixture, unit = self.find(lambda f, u: any(i["text"].startswith("Use Table") for i in u["rows"]))
        self.assertEqual(sc.gate_stands_alone(unit, self.lab.clean(fixture)), [])
        fixture, unit = self.find(lambda f, u: any(i["text"] == "Follow the steps below:" for i in u["rows"]))
        self.assertEqual(sc.gate_stands_alone(unit, self.lab.clean(fixture)), [])
        doc = self.lab.clean(fixture)
        own = copy.deepcopy(unit)
        own["path"] = own["path"][:-1] + ["4-21. Bleeding"]
        own["printed"] = ["12"]
        own["rows"][0]["text"] = "See paragraph 4-21 and page 12."
        self.assertEqual(sc.gate_stands_alone(own, doc), [])

    def test_every_planted_cross_reference_is_dangling(self):
        doc = self.lab.clean(self.fixtures[0])
        unit = sc.build_unit(doc, doc.runs[1])
        for sentence in plants.XREFS:
            planted = copy.deepcopy(unit)
            planted["rows"].append({"id": "x", "kind": "prose", "text": sentence})
            with self.subTest(sentence=sentence):
                self.assertTrue(sc.gate_stands_alone(planted, doc))

    def test_lead_ins_need_what_they_introduce_in_the_card(self):
        doc = self.lab.clean(self.fixtures[0])
        unit = sc.build_unit(doc, doc.runs[1])
        self.assertEqual(sc.gate_stands_alone(unit, doc), [])
        for lead in ("Do the following:", "Pay attention to the following signs.", "HOW TO STAY SAFE OUTSIDE"):
            with self.subTest(lead=lead):
                # Last row of the unit: what it introduces is elsewhere.
                last = copy.deepcopy(unit)
                last["rows"].append({"id": "x", "kind": "prose", "text": lead})
                self.assertTrue(sc.gate_stands_alone(last, doc))
                # A list nested in the same row: it stands alone.
                nested = copy.deepcopy(unit)
                nested["rows"].append({"id": "x", "kind": "list", "text": f"{lead}\n  • Move to shade."})
                self.assertEqual(sc.gate_stands_alone(nested, doc), [])
                # An inherited lead-in without its list: what it introduced was left with the parent.
                inherited = copy.deepcopy(unit)
                inherited["inherited"].append({"id": "y", "kind": "prose", "text": lead, "path": unit["path"][:1]})
                self.assertTrue(sc.gate_stands_alone(inherited, doc))
        # Followed by a later row of the unit's own text: resolved.
        early = copy.deepcopy(unit)
        early["rows"].insert(0, {"id": "x", "kind": "prose", "text": "Do the following:"})
        self.assertEqual(sc.gate_stands_alone(early, doc), [])

    def test_builder_reuses_the_pack_input_checks(self):
        args = self.lab.args
        overlap = json.loads(Path(args.overlap).read_text(encoding="utf-8"))
        tree = json.loads(Path(args.tree).read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            preview = root / "overlap.json"
            preview.write_text(json.dumps(dict(overlap, preview=True)), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "full overlap"):
                sc.Inputs(args.kit, args.tree, preview, args.register)
            draft = args.tree.parent / "draft.json"
            draft.write_text(json.dumps(dict(tree, accepted=False)), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "accepted v0"):
                sc.Inputs(args.kit, draft, args.overlap, args.register)
            draft.unlink()

    def test_build_logs_input_failures_and_removes_stale_cards(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            lab = plants.Lab(root / "lab", plants.SEED, 50, 2)
            stale = Path(lab.args.out) / ("0" * 24 + ".json")
            stale.parent.mkdir(parents=True, exist_ok=True)
            stale.write_text("{}", encoding="utf-8")
            plan = json.loads((lab.args.kit / "phone-plan.json").read_text(encoding="utf-8"))
            plan["items"] = plan["items"][:1]
            (lab.args.kit / "phone-plan.json").write_text(json.dumps(plan), encoding="utf-8")
            summary = lab.build()
            lab.close()
            self.assertFalse(stale.exists())
            rejects = [json.loads(line) for line in Path(lab.args.rejects).read_text(encoding="utf-8").splitlines()]
            inputs = [line for line in rejects if line["gate"] == "Input"]
            self.assertEqual(len(inputs), 1)
            self.assertIn("phone plan", inputs[0]["reasons"][0])
            # Every other rejection is the PDF table rule's.
            self.assertTrue(all(line["gate"] == "Parse check"
                                and plants.table_rule_only({"Parse check": line["reasons"]})
                                for line in rejects if line["gate"] != "Input"))

    def test_subject_and_audience_filters(self):
        args = SimpleNamespace(**vars(self.lab.args))
        with tempfile.TemporaryDirectory() as temporary:
            args.out = Path(temporary) / "out"
            args.rejects = Path(temporary) / "rejects.jsonl"
            args.page_only = Path(temporary) / "page-only.json"
            args.subject, args.audience = ["first-aid"], ["lay"]
            summary = sc.build(args, log=lambda *_: None)
            medical = [f for f in self.fixtures if f.entry["subjects"][0]["area"] == "first-aid"]
            docs = {json.loads((args.out / f"{key}.json").read_text(encoding="utf-8"))["doc"]
                    for key in summary["cards"]}
            self.assertEqual(docs, {f.phone for f in medical})


@unittest.skipIf(HTML_MISSING, HTML_MISSING or "")
class HtmlTests(unittest.TestCase):
    """html_tree's real fixture pages as a lay-source register, built through the HTML path."""

    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        cls.lab = plants.HtmlLab(Path(cls.temporary.name) / "html")
        cls.summary = cls.lab.build()
        cls.fixtures = list(cls.lab.fixtures.values())

    @classmethod
    def tearDownClass(cls):
        cls.lab.close()
        cls.temporary.cleanup()

    def stored_rows(self, fixture):
        path = self.lab.rows / f"{fixture.sha256}.jsonl"
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

    def gates(self, fixture, entry=None, inputs=None):
        doc = (inputs or self.lab.inputs).open(entry or fixture.entry)
        try:
            return sc.check_unit(sc.build_unit(doc, doc.runs[0]), doc)
        finally:
            doc.close()

    def test_every_fixture_page_passed_html_trees_two_parser_check(self):
        self.assertEqual({page["status"] for page in self.lab.report["pages"]}, {"passed"})
        self.assertEqual(len(self.lab.report["pages"]), len(self.fixtures))

    def test_cards_are_html_trees_rows_word_for_word(self):
        out = Path(self.lab.args.out)
        rows, register = {}, {f.phone: f for f in self.fixtures}
        for fixture in self.fixtures:
            for row in self.stored_rows(fixture):
                rows[pack_id(row)] = row
        self.assertTrue(self.summary["cards"])
        for card_id in self.summary["cards"]:
            card = json.loads((out / f"{card_id}.json").read_text(encoding="utf-8"))
            fixture = register[card["doc"]]
            self.assertEqual((card["format"], card["url"], card["sha256"]), ("html", fixture.url, fixture.sha256))
            self.assertEqual(card["label"], "current")
            for item in card["rows"] + card["inherited"]:
                self.assertEqual(item["text"], rows[item["id"]]["text"])

    def test_only_the_known_stands_alone_failures_are_rejected(self):
        # Round 1: two dangling references. Round 3: MedlinePlus's "Also called" title block; NWS's lead text with
        # "listed below", now inherited by its three subsections (it holds safety words); and an in-page link on
        # Ready.gov that points to another section.
        self.assertEqual(self.summary["rejected_units_by_gate"], {"Stands alone": 7})
        rejects = [json.loads(line) for line in Path(self.lab.args.rejects).read_text(encoding="utf-8").splitlines()]
        found = sorted((line["doc"], line["path"][-1], reason.split(":")[0].split("(")[0].strip())
                       for line in rejects for reason in line["reasons"][:1])
        self.assertEqual(found, [
            ("fda-power-outages-floods.html", "Keep Food Safe", "row 2"),
            ("medlineplus-heatillness.html", "Heat Illness", "the section is only a stub"),
            ("nws-heat-illness.html", "Heat Cramps", "inherited row 1"),
            ("nws-heat-illness.html", "Heat Cramps, Exhaustion, Stroke", "row 1"),
            ("nws-heat-illness.html", "Heat Exhaustion", "inherited row 1"),
            ("nws-heat-illness.html", "Heat Stroke", "inherited row 1"),
            ("ready-heat.html", "Before Extreme Heat", "in-page link 'recognize the signs of heat illnesses' in this "
                                                      "section points to 'Extreme Heat > Heat-Related Illnesses', "
                                                      "which is not in the card"),
        ])

    def test_two_publishers_on_the_same_topic_both_pass(self):
        out = Path(self.lab.args.out)
        docs = {json.loads((out / f"{key}.json").read_text(encoding="utf-8"))["doc"] for key in self.summary["cards"]}
        heat = {f.phone for f in self.fixtures if any(s["area"] == "heat-illness" for s in f.entry["subjects"])}
        self.assertGreaterEqual(len(heat & docs), 2)
        self.assertGreaterEqual(len({self.lab.fixtures[name].entry["publisher"] for name in heat & docs}), 2)

    def test_recheck_by_must_be_later_than_the_build_date(self):
        fixture = self.lab.fixtures["cdc-heat-health-about.html"]
        self.assertEqual(self.gates(fixture), {})
        # Review round 3, finding 9: and at most 12 months after the page was retrieved (2026-12-07).
        for value, fails in (("2026-12-08", False), ("2027-12-07", False), ("2027-12-08", True), ("2031-01-01", True),
                             (plants.DATE, True), ("2026-12-06", True), ("2013-05-01", True), (None, True),
                             ("next spring", True)):
            entry = dict(fixture.entry, recheckBy=value)
            if value is None:
                del entry["recheckBy"]
            self.assertEqual(set(self.gates(fixture, entry)) == {"Current"}, fails, value)
            self.assertEqual(bool(self.gates(fixture, entry)), fails, value)
        for retrieved in (None, "yesterday"):
            entry = dict(fixture.entry, retrieved=retrieved)
            self.assertIn("Current", self.gates(fixture, entry), retrieved)
        self.assertIsNone(sc.recheck_problem({"retrieved": "2028-02-29T10:00:00Z", "recheckBy": "2029-02-28"},
                                             datetime.date(2028, 3, 1)))

    def test_html_entries_must_state_a_carded_scope(self):
        fixture = self.fixtures[0]
        for scope in (None, "", "Not carded: mostly links.", "Page only: show the saved page."):
            entry = dict(fixture.entry, scope=scope)
            if scope is None:
                del entry["scope"]
            self.assertEqual(set(self.gates(fixture, entry)), {"Current", "Rights"}, scope)

    def passing(self):
        """(fixture, unit) for every fixture unit that passes every gate."""
        found = []
        for fixture in self.fixtures:
            doc = self.lab.clean(fixture)
            found += [(fixture, unit) for unit in (sc.build_unit(doc, run) for run in doc.runs)
                      if not sc.check_unit(unit, doc)]
        return found

    def test_cards_carry_the_whole_heading_path_and_the_phone_fields(self):
        fixture, unit = next((f, u) for f, u in self.passing() if len(u["path"]) > 1)
        self.assertEqual(unit["title"], " > ".join(unit["path"]))
        self.assertEqual(unit["document"], fixture.entry["title"])
        for field in ("publisher", "subjects", "audienceStated", "retrieved", "lastReviewed", "recheckBy", "path"):
            self.assertIn(field, unit)
        self.assertEqual(unit["retrieved"], fixture.entry["retrieved"][:10])
        planted, doc, _ = plants.plant_bare_title(None, self.lab, fixture, unit)
        self.assertIn("title is not the section's whole heading path", sc.check_unit(planted, doc)["Verbatim"])

    def test_only_an_empty_alt_makes_an_image_decorative(self):
        # WCAG H67. Review round 3, finding 2: role presentation or none, and aria-hidden, hide an image from
        # assistive technology only; with alt text it is still content on screen, and the unit is not whole.
        fixture, unit = next((f, u) for f, u in self.passing() if u["format"] == "html")
        for markup, whole in (('<img src="/p.jpg" alt="">', False),
                              ('<img src="/p.jpg" alt="" role="presentation">', False),
                              ('<img src="/p.jpg" alt="" aria-hidden="true">', False),
                              ('<img src="/p.jpg" alt="Trail" role="presentation">', True),
                              ('<img src="/p.jpg" alt="Trail" role="none">', True),
                              ('<img src="/p.jpg" alt="Trail" aria-hidden="true">', True),
                              ('<img src="/p.jpg" aria-hidden="true">', True),
                              ('<img src="/p.jpg" alt="Trail">', True), ('<img src="/p.jpg">', True),
                              ('<img src="/p.jpg" alt="Trail" role="img">', True)):
            with self.subTest(markup=markup):
                doc = self.lab.page_context(fixture, plants.after_heading(fixture.data, unit["path"][-1], markup))
                try:
                    built = plants.rebuild(doc, unit["path"], [])
                    failed = sc.check_unit(built, doc)
                    self.assertEqual("Whole" in failed, whole, failed)
                    self.assertEqual(built["decorativeImages"], 0 if whole else 1)
                finally:
                    doc.close()

    def test_a_section_of_only_link_titles_fails_stands_alone(self):
        tried = 0
        for fixture, unit in self.passing():
            for variant in plants.LINKS_ONLY:
                made = plants.plant_links_only(random.Random(1), self.lab, fixture, unit, variant)
                if made is None:
                    continue
                planted, doc, _ = made
                try:
                    reasons = sc.check_unit(planted, doc).get("Stands alone", [])
                finally:
                    doc.close()
                self.assertTrue(any("only the titles of" in r or "other word(s), fewer than 8" in r for r in reasons),
                                (variant, reasons))
                tried += 1
            if tried >= 4:
                break
        self.assertGreaterEqual(tried, 4)
        self.assertEqual(self.lab.twin_failures, [])

    def subsection(self, body, title="Planted section", heading=""):
        """(doc, path) for the first passing unit's page with a new subsection right after the unit's own rows: a
        heading `title` (with `heading` attributes) and `body`, where {h} and {h+1} are the subsection's heading
        level and the one below it."""
        for fixture, unit in self.passing():
            made = plants.before_next_heading(fixture.data, unit["path"][-1], "")
            if made is None or made[1] >= 5 or title.encode() in fixture.data:
                continue
            level = made[1] + 1
            html = (f"<h{level}{heading}>{title}</h{level}>" +
                    body.replace("{h+1}", f"h{level + 1}").replace("{h}", f"h{level}"))
            doc = self.lab.page_context(fixture, plants.before_next_heading(fixture.data, unit["path"][-1], html)[0])
            if doc is None:
                continue
            return doc, list(unit["path"]) + [title]
        self.fail("no passing fixture unit takes a subsection")

    def built(self, body, *more, **heading):
        doc, path = self.subsection(body, **heading)
        self.addCleanup(doc.close)
        unit = plants.rebuild(doc, path + list(more), [])
        self.assertIsNotNone(unit)
        return unit, sc.check_unit(unit, doc), doc

    def test_in_page_links_must_point_into_the_card(self):
        # Review round 3, finding 3: a fragment link whose target is outside the card fails; inside, it passes.
        text = '<p>Match the valve to <a href="#{}">its pressure rating</a> before you open it on a cold morning.</p>'
        other = '<{h} id="planted-other">Planted ratings</{h}><p>Ten bar is the rating for this valve type.</p>'
        unit, failed, _ = self.built(text.format("planted-own"), heading=' id="planted-own"')
        self.assertEqual(failed, {})
        for body in (text.format("planted-other") + other, text.format("nowhere")):
            unit, failed, _ = self.built(body)
            self.assertIn("in-page link 'its pressure rating'", " ".join(failed.get("Stands alone", [])), body)
        unit, failed, _ = self.built(text.replace("#{}", "/{}").format("other-page"))
        self.assertEqual(failed, {})
        # An empty fragment (an accordion heading's toggle) names no id and no part of the page.
        unit, failed, _ = self.built(text.replace("#{}", "#"), heading=' id="planted-own"')
        self.assertEqual(failed, {})

    def test_two_sections_with_one_heading_path_are_not_whole(self):
        # Review round 3, finding 4: never merge two publisher sections; reject the units there and below.
        body = ('<p>Open the valve slowly with both hands and wait.</p><{h}>Planted section</{h}><{h+1}>Later</{h+1}>'
                '<p>Close the valve before you leave the site for the night.</p>')
        unit, failed, _ = self.built(body)
        self.assertIn("another publisher section has this section's heading path", " ".join(failed.get("Whole", [])))
        unit, failed, _ = self.built(body, "Later")
        self.assertIn("another publisher section has the parent section", " ".join(failed.get("Whole", [])))
        unit, failed, _ = self.built('<p>Open the valve slowly with both hands and wait.</p>')
        self.assertEqual(failed, {})

    def test_a_parents_lead_qualifier_is_inherited(self):
        # Review round 3, finding 5: the text between a heading and its first subsection is inherited verbatim
        # when it holds html_tree's safety or qualifier vocabulary.
        body = '<p>LEAD</p><{h+1}>Planted child</{h+1}><p>Drink a cup of water every fifteen minutes while working.</p>'
        unit, failed, doc = self.built(body.replace("LEAD", "For adults only."), "Planted child")
        self.assertEqual([item["text"] for item in unit["inherited"]][-1:], ["For adults only."])
        self.assertEqual(failed, {})
        dropped = copy.deepcopy(unit)
        dropped["inherited"].pop()
        self.assertIn("inherited context left out", " ".join(sc.check_unit(dropped, doc).get("Whole", [])))
        unit, failed, _ = self.built(body.replace("LEAD", "Water helps the body cool down."), "Planted child")
        self.assertNotIn("Water helps the body cool down.", [item["text"] for item in unit["inherited"]])
        self.assertEqual(failed, {})
        with mock.patch.object(sc, "safety_regex", side_effect=ImportError("planted: no html_tree")):
            unit, failed, _ = self.built(body.replace("LEAD", "Water helps the body cool down."), "Planted child")
            self.assertIn("cannot tell which of the parent sections' lead rows", " ".join(failed.get("Whole", [])))

    def test_thin_html_sections_are_not_carded(self):
        # Review round 3, thin cards.
        for body in ("<p>Also called: Planted name, Other planted name</p>",
                     "<p>To stay safe in the cold, take these steps.</p><{h+1}>Planted step</{h+1}>"
                     "<p>Put on a warm hat and dry gloves before you go out.</p>",
                     '<p>Read more: <a href="/planted/a.html">Cold stress fact sheet</a></p>'):
            unit, failed, _ = self.built(body)
            self.assertIn("Stands alone", failed, body)
        # A real short warning with a link still passes: it holds safety vocabulary.
        unit, failed, _ = self.built('<p><a href="tel:911">Call 911</a> now.</p>')
        self.assertEqual(failed, {})

    def test_an_exponent_is_not_a_footnote_mark(self):
        # Review round 3, finding 11 (b): a bare <sup> with no footnote label on the page is plain superscript.
        tried = 0
        for fixture, unit in self.passing():
            words = sorted({w for item in unit["rows"] for w in re.findall(r"\b[A-Za-z]{5,}\b", item["text"])
                            if fixture.data.count(w.encode("ascii")) == 1})
            if not words:
                continue
            page = fixture.data.replace(words[0].encode("ascii"), words[0].encode("ascii") + b"<sup>3</sup>", 1)
            labelled = plants.other_section_with(page, unit["path"], "<ul><li>3 A planted note.</li></ul>")
            doc = self.lab.page_context(fixture, page)
            if doc is None or labelled is None or plants.mark_notes(doc, unit["path"]) != ["superscript"]:
                if doc is not None:
                    doc.close()
                continue
            try:
                self.assertNotIn("Stands alone", sc.check_unit(plants.rebuild(doc, unit["path"], []), doc))
            finally:
                doc.close()
            doc = self.lab.page_context(fixture, labelled)
            try:
                reasons = sc.check_unit(plants.rebuild(doc, unit["path"], []), doc).get("Stands alone", [])
                self.assertTrue(any("has no footnote text in the card" in r for r in reasons), reasons)
            finally:
                doc.close()
            tried += 1
            if tried >= 2:
                break
        self.assertGreaterEqual(tried, 2)

    def test_edited_stored_list_items_or_cells_fail_the_parse_check(self):
        # Review round 3, finding 6: the row id hashes the text, not the cells or items the card shows.
        tried = 0
        for fixture in self.fixtures:
            stored = self.stored_rows(fixture)
            k = next((k for k, row in enumerate(stored) if row.get("items") or row.get("cells")), None)
            if k is None:
                continue
            if stored[k].get("cells"):
                stored[k]["cells"][-1][-1] += " planted"
            else:
                stored[k]["items"][-1][2] += " planted"
            self.assertEqual(pack_id(stored[k]), pack_id(self.stored_rows(fixture)[k]))
            with tempfile.TemporaryDirectory() as temporary:
                rows = self.copied_rows(temporary)
                (rows / f"{fixture.sha256}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in stored),
                                                              encoding="utf-8")
                failed = self.gates(fixture, inputs=self.inputs(rows))
                self.assertTrue(any("differs from a fresh extraction" in r for r in failed.get("Parse check", [])),
                                failed)
            tried += 1
        self.assertGreaterEqual(tried, 2)

    def test_a_footnote_mark_needs_its_footnote_and_is_shown_apart(self):
        tried = 0
        for fixture, unit in self.passing():
            for variant in plants.FOOTNOTE_MARKS:
                made = plants.plant_footnote_mark(random.Random(2), self.lab, fixture, unit, variant)
                if made is None:
                    continue
                planted, doc, _ = made
                try:
                    reasons = sc.check_unit(planted, doc).get("Stands alone", [])
                finally:
                    doc.close()
                self.assertTrue(any("has no footnote text in the card" in r for r in reasons), (variant, reasons))
                text = "\n".join(item["text"] for item in planted["rows"])
                self.assertIsNone(re.search(r"[A-Za-z][0-9]", text) if variant != "superscript symbol" else None)
                tried += 1
            if tried >= 4:
                break
        self.assertGreaterEqual(tried, 4)
        self.assertEqual(self.lab.twin_failures, [])

    def test_a_medical_unit_from_a_trained_web_source_fails(self):
        fixture = self.lab.fixtures["medlineplus-heatillness.html"]
        doc = self.lab.inputs.open(dict(fixture.entry, audience="trained"))
        try:
            units = [sc.build_unit(doc, run) for run in doc.runs]
            self.assertTrue(all(unit["medical"] for unit in units))
            self.assertTrue(all("Audience" in sc.check_unit(unit, doc) for unit in units))
        finally:
            doc.close()

    def copied_rows(self, root):
        rows = Path(root) / "rows"
        rows.mkdir()
        for file in self.lab.rows.iterdir():
            (rows / file.name).write_bytes(file.read_bytes())
        return rows

    def inputs(self, rows, html_tree=None):
        return sc.HtmlInputs(self.lab.register, rows, self.lab.args.html_files, html_tree,
                             date=sc.build_date(plants.DATE))

    def test_edited_stored_rows_fail_the_parse_check(self):
        fixture = self.lab.fixtures["cdc-heat-health-about.html"]
        with tempfile.TemporaryDirectory() as temporary:
            rows = self.copied_rows(temporary)
            stored = self.stored_rows(fixture)
            stored[0]["text"] = stored[0]["text"].replace("heat", "cold", 1)
            self.assertNotEqual(stored, self.stored_rows(fixture))
            (rows / f"{fixture.sha256}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in stored),
                                                          encoding="utf-8")
            failed = self.gates(fixture, inputs=self.inputs(rows))
            self.assertIn("Parse check", failed)
            self.assertTrue(any("differ from a fresh extraction" in r for r in failed["Parse check"]))

    def test_a_report_that_did_not_pass_fails_the_parse_check(self):
        fixture = self.lab.fixtures["cdc-heat-health-about.html"]
        for change in ({"status": "failed", "reason": "the two parsers differ"},
                       {"differences": [{"row": 1}]}, None):
            with tempfile.TemporaryDirectory() as temporary:
                rows = self.copied_rows(temporary)
                report = json.loads((rows / "report.json").read_text(encoding="utf-8"))
                pages = [p for p in report["pages"] if p["sha256"] != fixture.sha256]
                if change is not None:
                    pages.append(dict(next(p for p in report["pages"] if p["sha256"] == fixture.sha256), **change))
                (rows / "report.json").write_text(json.dumps(dict(report, pages=pages)), encoding="utf-8")
                self.assertIn("Parse check", self.gates(fixture, inputs=self.inputs(rows)), change)

    def test_without_html_tree_every_page_fails_the_parse_check(self):
        fixture = self.fixtures[0]
        with tempfile.TemporaryDirectory() as temporary:
            inputs = self.inputs(self.lab.rows, Path(temporary) / "absent" / "html_tree.py")
            self.assertIsNotNone(inputs.tree_error)
            failed = self.gates(fixture, inputs=inputs)
            self.assertIn("Parse check", failed)
            self.assertIn("Verbatim", failed)

    def test_a_section_with_a_graphic_or_media_is_not_whole(self):
        fixture = self.lab.fixtures["cdc-heat-health-about.html"]
        doc = self.lab.clean(fixture)
        unit = sc.build_unit(doc, doc.runs[1])
        self.assertEqual(sc.check_unit(unit, doc), {})
        for snippet, fails in ((plants.MEDIA["image with alt text"], True), (plants.MEDIA["image without alt"], True),
                               (plants.MEDIA["embedded video (iframe)"], True), (plants.MEDIA["canvas"], True),
                               *((markup, False) for markup in plants.DECORATIVE.values())):
            page = plants.after_heading(fixture.data, unit["path"][-1], snippet)
            changed = self.lab.page_context(fixture, page)
            try:
                failed = sc.check_unit(plants.rebuild(changed, unit["path"], []), changed)
                self.assertEqual(set(failed), {"Whole"} if fails else set(), snippet)
                if fails:
                    self.assertIn("relies on a graphic or media", failed["Whole"][0])
            finally:
                changed.close()

    def test_the_publishers_own_pages_keep_their_graphics_off_the_card_list(self):
        # The lab's copies have their images removed; the pages as saved have an infographic in this section.
        fixture = self.lab.fixtures["cdc-heat-health-about.html"]
        doc = self.lab.page_context(fixture, fixture.original)
        try:
            failed = [sc.check_unit(sc.build_unit(doc, run), doc).get("Whole", []) for run in doc.runs]
            self.assertTrue(any("Heat Action Plan Infographic" in reason for reasons in failed for reason in reasons))
        finally:
            doc.close()

    def test_the_media_check_fails_closed_without_html_tree(self):
        fixture = self.fixtures[0]
        with tempfile.TemporaryDirectory() as temporary:
            inputs = self.inputs(self.lab.rows, Path(temporary) / "absent" / "html_tree.py")
            failed = self.gates(fixture, inputs=inputs)
            self.assertTrue(any("cannot tell whether the section relies on a graphic" in reason
                                for reason in failed["Whole"]))

    def test_entries_without_rows_or_not_html_are_input_failures(self):
        fixture = self.fixtures[0]
        with self.assertRaisesRegex(ValueError, "no rows"):
            self.lab.inputs.open(dict(fixture.entry, sha256="0" * 64))
        pdf = dict(fixture.entry, file="guide.pdf", format="pdf", contentType="application/pdf")
        with self.assertRaisesRegex(ValueError, "not an HTML snapshot"):
            self.lab.inputs.open(pdf)
        with self.assertRaisesRegex(ValueError, "no file name"):
            self.lab.inputs.open(dict(fixture.entry, sha256="not-a-digest"))


def pack_id(row):
    return sc.pack.section_id(row)


class DoclingSampleTests(unittest.TestCase):
    """The medical-term audit reads Docling's converted JSON; its approximate units on a tiny synthetic file."""

    def test_docling_units(self):
        texts = [("section_header", "Chapter 3 Water"), ("text", "Warning: carry extra water."),
                 ("section_header", "3-1. Finding water"), ("text", "Dig at the outside bend of a dry stream."),
                 ("page_header", "FM 3-05.70"), ("section_header", "3-2. Bleeding"),
                 ("list_item", "Apply direct pressure.")]
        data = {"texts": [{"label": label, "text": text, "prov": [{"page_no": 7 + n // 4}]}
                          for n, (label, text) in enumerate(texts)],
                "tables": [{"data": {"table_cells": [{"text": "Source"}, {"text": "Litres"}]},
                            "prov": [{"page_no": 9}]}],
                "body": {"children": [{"$ref": f"#/texts/{n}"} for n in range(len(texts))] +
                         [{"$ref": "#/tables/0"}]}}
        patterns = sc.Patterns.load()
        with tempfile.TemporaryDirectory() as temporary:
            (Path(temporary) / "p0001.json").write_text(json.dumps(data), encoding="utf-8")
            units = list(sc.docling_units(temporary, patterns))
        self.assertEqual([unit["path"] for unit in units],
                         [["Chapter 3 Water"], ["Chapter 3 Water", "3-1. Finding water"],
                          ["Chapter 3 Water", "3-2. Bleeding"]])
        self.assertEqual([row["text"] for row in units[1]["rows"]], ["Dig at the outside bend of a dry stream."])
        self.assertEqual([row["text"] for row in units[1]["inherited"]], ["Warning: carry extra water."])
        self.assertEqual([row["text"] for row in units[2]["rows"]], ["Apply direct pressure.", "Source | Litres"])
        self.assertEqual([row["page"] for row in units[2]["rows"]], [8, 9])
        cleared = [unit for unit in units if not patterns.medical_terms(
            "\n".join(unit["path"] + [row["text"] for row in unit["rows"] + unit["inherited"]]))]
        self.assertEqual([unit["path"][-1] for unit in cleared], ["Chapter 3 Water", "3-1. Finding water"])


if __name__ == "__main__":
    unittest.main()
