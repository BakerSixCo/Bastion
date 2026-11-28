"""Unit checks and the corpus recall gate for the offline audit."""

from pathlib import Path
import json
import os
from tempfile import TemporaryDirectory
import unittest

from audit_core import Context, Measure, Rule, contradicts, disagreements, measures, scan_page
from corpus import Source, load_corpus


class AuditCoreTest(unittest.TestCase):
    def test_ratio_prose_and_digits_have_same_normalized_value(self):
        rule = Rule("ratio", "compressions?", ("ratio",))
        self.assertEqual(measures(rule, "36 chest compressions followed by three breaths"), (
            Measure("ratio", 12, 12),
        ))
        self.assertEqual(measures(rule, "36:3"), measures(rule, "36 compressions to 3 breaths"))
        self.assertEqual(measures(rule, "36:3"), measures(rule, "ratio of compressions to ventilations is 36 to 3"))

    def test_unit_conversion_and_approximate_dual_labels(self):
        cases = [
            ("temperature", "68 °F (20 °C)", Measure("°C", 20, 20)),
            ("temperature_delta", "a drop of 18 degrees F", Measure("°C change", 10, 10)),
            ("mass", "700 milligrams (0.7 g)", Measure("g", .7, .7)),
            ("volume", "a half cup (4 fluid ounces)", Measure("mL", 118.29411825, 118.29411825)),
            ("compression_rate", "60–90 compressions per minute", Measure("compressions/min", 60, 90)),
            ("tablets_per_water", "2 tablets PER 2 litres", Measure("tablets/L", 1, 1)),
            ("volume_per_water", "2 level teaspoons per litre", Measure("mL/L", 9.8578432, 9.8578432)),
        ]
        for unit, text, expected in cases:
            with self.subTest(unit=unit):
                actual, = measures(Rule(unit, ".", (unit,)), text)
                self.assertEqual((actual.unit, actual.bound), (expected.unit, expected.bound))
                self.assertAlmostEqual(actual.low, expected.low)
                self.assertAlmostEqual(actual.high, expected.high)
        self.assertEqual(measures(Rule("dose", ".", ("mass",)), "5 mg/kg"), ())
        self.assertEqual(measures(Rule("dose", ".", ("mass",)), "9 ½ grams"), (
            Measure("g", 9.5, 9.5),
        ))

    def test_repeated_units_signed_range_and_small_mass(self):
        rule = Rule("temperature", ".", ("temperature",))
        self.assertEqual(measures(rule, "from -8 °C to -6 °C"), (
            Measure("°C", -8, -6),
        ))
        self.assertTrue(contradicts(Measure("g", .0003, .0003), Measure("g", .0005, .0005)))

    def test_exact_source_offsets_and_local_selector(self):
        rule = Rule("storage", r"freezer", ("temperature",), measure=r"freezer[^;.]*")
        source = Source("synthetic.pdf", "2000", "own", (), "fixture")
        page = "Storage\r\n\r\nThe refrigerator was 42°F; the freezer was\r\n0°F."
        items = list(scan_page(source, 4, page, (rule,)))
        self.assertEqual(len(items), 1)
        item = items[0]
        self.assertEqual((item.page, item.line), (4, 3))
        self.assertEqual(page[item.offset:item.offset + len(item.quote)], item.quote)
        self.assertIn("\r\n", item.quote)
        self.assertAlmostEqual(item.measure.low, -17.77777777777778)

    def test_condition_matching_and_close_vs_conflicting_ranges(self):
        rule = Rule("storage", "storage", ("duration",), contexts=(
            Context("condition", (("dry", r"\bdry\b"), ("wet", r"\bwet\b"))),
        ))
        sources = [Source(f"{index}.pdf", None, "own", (), "fixture") for index in range(5)]
        passages = [
            "Dry storage took 2–4 minutes.", "Dry storage took 3–5 minutes.",
            "Dry storage took 7–9 minutes.", "Wet storage took 50 minutes.", "Storage took 200 minutes.",
        ]
        extracted = [item for source, page in zip(sources, passages)
                     for item in scan_page(source, 1, page, (rule,))]
        groups = list(disagreements(extracted))
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0][0][1], (("condition", "dry"),))
        self.assertEqual(groups[0][2], 2)
        self.assertFalse(extracted[-1].comparable)
        self.assertFalse(contradicts(Measure("°C", 20, 20), Measure("°C", 20.4, 20.4)))

    def test_distinct_numeric_roles_block_automatic_comparison(self):
        rule = Rule("storage", "storage", ("duration",))
        source = Source("synthetic.pdf", None, "own", (), "fixture")
        items = list(scan_page(source, 1, "Storage took 3 minutes here or 6 minutes there.", (rule,)))
        self.assertEqual(len(items), 2)
        self.assertTrue(all(not item.comparable for item in items))

    def test_duplicate_rows_from_one_document_do_not_make_disagreement(self):
        rule = Rule("storage", "storage", ("duration",))
        source = Source("synthetic.pdf", None, "own", (), "fixture")
        items = list(scan_page(source, 1, "Storage took 3 minutes. Storage took 12 minutes.", (rule,)))
        self.assertEqual(list(disagreements(items)), [])


class CorpusTest(unittest.TestCase):
    def test_preferred_page_cache_and_relative_provenance(self):
        with TemporaryDirectory() as directory:
            kit = Path(directory)
            (kit / "docs" / "reference").mkdir(parents=True)
            (kit / ".textcache").mkdir()
            (kit / ".textcache-pdfbox").mkdir()
            (kit / "docs" / "manual.pdf").touch()
            (kit / "docs" / "reference" / "note.md").write_bytes(b"Test\r\nexample.")
            (kit / ".textcache" / "manual.pdf.txt").write_bytes(b"old first\f\fold third\f")
            (kit / ".textcache-pdfbox" / "manual.pdf.txt").write_bytes(b"new first\f\fnew third")
            (kit / "sources.json").write_text(json.dumps({"entries": [{
                "file": "manual.pdf", "edition": "2000", "tier": "own",
                "flags": ["historic", "owner-gated"],
            }]}), encoding="utf-8")
            documents, stats = load_corpus(kit)
            (source, pages), (note, note_pages) = list(documents)
            self.assertEqual(source.text_source, "PdfBox cache")
            self.assertEqual(source.flags, ("historic", "owner-gated"))
            self.assertEqual(pages, ["new first", "", "new third"])
            self.assertEqual((note.document, note.tier), ("reference/note.md", "reference"))
            self.assertEqual(note_pages, ["Test\r\nexample."])
            self.assertEqual(stats["documents_with_text"], 2)
            self.assertEqual(stats["blank_pages"], 1)


@unittest.skipUnless(os.environ.get("BASTION_AUDIT_KIT"), "set BASTION_AUDIT_KIT for the real-corpus recall gate")
class CorpusRecallTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from audit import RULES, evidence_audit

        cls.kit = Path(os.environ["BASTION_AUDIT_KIT"])
        cache = os.environ.get("BASTION_AUDIT_PDFBOX_CACHE")
        cls.cache = Path(cache) if cache else None
        recall_rules = tuple(rule for rule in RULES
                             if "ratio" in rule.quantity.casefold() or "charcoal" in rule.quantity.casefold())
        cls.inventory, cls.evidence, cls.flags = evidence_audit(cls.kit, cls.cache, recall_rules)

    def assert_reading(self, rows, document, page, low, high):
        for row in rows:
            if (row.source.document, row.page, row.measure.low, row.measure.high) == (document, page, low, high):
                return row
        self.fail(f"Missing {document} page {page} with normalized reading {(low, high)}")

    def test_historical_cpr_ratio_and_different_ratio(self):
        flags = [rows for (quantity, _, unit), rows, _ in self.flags if "ratio" in quantity.casefold() and unit == "ratio"]
        rows = [item for group in flags for item in group]
        self.assert_reading(rows, "HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf", 265, 7.5, 7.5)
        self.assertTrue(any(row.measure.low == 15 and row.source.document !=
                            "HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf" for row in rows))

    def test_small_charcoal_value_and_different_field_reading(self):
        flags = [rows for (quantity, _, unit), rows, _ in self.flags if "charcoal" in quantity.casefold() and unit == "g"]
        rows = [item for group in flags for item in group]
        self.assert_reading(rows, "Army-ATP-3-50.21-Survival-2018.pdf", 52, 1, 1)
        self.assert_reading(rows, "Army-ATP-4-02.85-Chemical-Casualties-2016.pdf", 108, 30, 100)

    def test_inventory_and_every_flag_quote_round_trip(self):
        self.assertEqual(self.inventory["documents_with_text"], self.inventory["documents_installed"])
        rows_by_source = {}
        for _, rows, _ in self.flags:
            for row in rows:
                rows_by_source.setdefault(row.source.document, []).append(row)
        sources, _ = load_corpus(self.kit, self.cache)
        for source, pages in sources:
            for row in rows_by_source.pop(source.document, ()):
                page = pages[row.page - 1]
                self.assertEqual(page[row.offset:row.offset + len(row.quote)], row.quote)
        self.assertEqual(rows_by_source, {})


if __name__ == "__main__":
    unittest.main()
