"""Tests for the source-card builder and its gates (task source-cards-1).

    tools\\.venv\\Scripts\\python -I tools/knowledge/test_source_cards.py

The pattern, key and register-rule tests need only the standard library. The tests that read PDFs need pypdfium2
(tools/requirements.txt) and are skipped, with that reason, without it.
"""
from __future__ import annotations

import ast
import copy
import importlib.util
import json
from pathlib import Path
import re
import sys
import tempfile
from types import SimpleNamespace
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import source_cards as sc  # noqa: E402
import source_cards_plants as plants  # noqa: E402

PDFIUM = importlib.util.find_spec("pypdfium2") is not None
PATTERN_DATA = json.loads(sc.PATTERNS.read_text(encoding="utf-8"))


def compiled(item):
    return re.compile(item["regex"], re.IGNORECASE if "i" in item.get("flags", "") else 0)


class PatternDataTests(unittest.TestCase):
    """Every pattern in source-card-patterns.json against its own examples and non-examples."""

    def test_schema(self):
        self.assertEqual(PATTERN_DATA["schemaVersion"], 1)
        ids = [item["id"] for item in PATTERN_DATA["crossReferences"] + PATTERN_DATA["inheritedContext"]]
        self.assertEqual(len(ids), len(set(ids)), "pattern ids are unique")
        for item in PATTERN_DATA["crossReferences"]:
            self.assertIn(item["resolve"], sc.RESOLVERS, item["id"])
        for item in (PATTERN_DATA["crossReferences"] + PATTERN_DATA["inheritedContext"] +
                     [PATTERN_DATA["footnoteStart"], PATTERN_DATA["footnoteMarker"]]):
            self.assertTrue(item["examples"] and item["nonExamples"], item.get("id"))
            self.assertLessEqual(set(item.get("flags", "")), {"i"})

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

    def test_clean_fixture_library_gives_a_card_per_unit(self):
        self.assertEqual(self.summary["rejected_units_by_gate"], {})
        self.assertEqual(len(self.summary["cards"]), self.summary["units"])
        self.assertEqual(json.loads(Path(self.lab.args.page_only).read_text(encoding="utf-8")), [])
        self.assertEqual(Path(self.lab.args.rejects).read_text(encoding="utf-8"), "")
        self.assertTrue(self.summary["parse_engine"].startswith("pypdfium2"))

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
        for row in result["classes"]:
            with self.subTest(defect=row["class"]):
                self.assertEqual(row["planted"], 4)
                self.assertEqual(row["caught"], row["planted"], row["misses"])
        self.assertEqual(result["controls"]["rejected"], 0, result["controls"]["details"])

    def gates(self, fixture, unit=None, **changes):
        doc = self.lab.context(fixture, **changes)
        try:
            built = sc.build_unit(doc, doc.runs[-1]) if unit is None else plants.rebuild(
                doc, unit["path"], [item["id"] for item in unit["rows"]])
            return sc.check_unit(built, doc)
        finally:
            doc.close()

    def test_audience_rules(self):
        medical = next(f for f in self.fixtures if f.entry["subjects"][0]["area"] == "first-aid")
        field = next(f for f in self.fixtures if f.entry["subjects"][0]["area"] != "first-aid")
        self.assertNotIn("Audience", self.gates(medical))
        for audience in ("trained", "official", "clinician", None):
            entry = dict(medical.entry, audience=audience)
            self.assertIn("Audience", self.gates(medical, entry=entry), audience)
        for audience, fails in (("trained", False), ("official", False), ("lay", False), ("clinician", True),
                                (None, True)):
            entry = dict(field.entry, audience=audience)
            self.assertEqual("Audience" in self.gates(field, entry=entry), fails, audience)
        self.assertIn("Audience", self.gates(field, entry=dict(field.entry, subjects=[])))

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
            self.assertEqual(summary["rejected_units_by_gate"], {"Input": 1})
            rejects = [json.loads(line) for line in Path(lab.args.rejects).read_text(encoding="utf-8").splitlines()]
            self.assertEqual(rejects[0]["gate"], "Input")
            self.assertIn("phone plan", rejects[0]["reasons"][0])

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


if __name__ == "__main__":
    unittest.main()
