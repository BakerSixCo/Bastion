"""Dose extraction, matching, and attribution regressions."""

from pathlib import Path
import os
import unittest

from corpus import Source, load_corpus
from dose_readings import parse_doses
from dosing import comparison_key, drug_pattern, groups, scan_medications
from drug_lexicon import build_lexicon


ALIASES = {"testamine": "testamine", "testazol": "testazol"}


def scan(text, name="fixture.pdf"):
    source = Source(name, "2000", "own", (), "fixture")
    return list(scan_medications(source, 1, text, ALIASES, drug_pattern(ALIASES)))


class DoseTest(unittest.TestCase):
    def test_equivalent_microgram_reading_units_are_identical(self):
        matches = parse_doses("Dose: 250 mcg, alternatively 0.25 mg.")
        self.assertEqual([(row.unit, row.low) for row in matches],
                         [("mg", .25), ("mg", .25)])
        source = "Dose: 250 mcg, alternatively 0.25 mg."
        for row in matches:
            self.assertEqual(source[row.start:row.end], row.original)

    def test_concentration_and_weight_basis(self):
        matches = parse_doses("Give 0.2 mg/kg of the solution labeled 10 mg/mL.")
        self.assertIn(("mg/kg", .2), [(row.unit, row.low) for row in matches])
        self.assertIn(("mg/mL", "concentration"), [(row.unit, row.role) for row in matches])

    def test_exact_quote_and_separate_pediatric_band(self):
        text = "Note\r\n\r\nFor anaphylaxis, give an initial\r\nadult dose of 0.6 mg IM Testamine (0.2 mg/kg IM in children)."
        records = scan(text)
        self.assertEqual(len(records), 2)
        self.assertEqual({dict(row.profile)["population"] for row in records}, {"adult", "child"})
        for row in records:
            self.assertEqual(row.quote, text[row.offset:row.offset + len(row.quote)])
            self.assertEqual(row.line, 3)
            self.assertNotIn("pediatric fixed dose with no stated weight basis", row.review)

    def test_distinct_routes_and_care_setting_block_matching(self):
        im = "For anaphylaxis, administer an initial adult dose of 0.6 mg IM Testamine."
        iv = im.replace("IM Testamine", "IV Testamine").replace("0.6 mg", "2 mg")
        self.assertIsNotNone(comparison_key(scan(im)[0]))
        self.assertEqual(list(groups(scan(im, "one.pdf") + scan(iv, "two.pdf"))), [])
        dog = "Military working dogs\r\n\r\n" + im
        self.assertIsNone(comparison_key(scan(dog)[0]))

    def test_thousandfold_different_units_in_same_regimen(self):
        first = "For anaphylaxis, administer an initial adult dose of 25 mcg IM Testamine."
        second = first.replace("mcg", "mg")
        matched, = groups(scan(first, "one.pdf") + scan(second, "two.pdf"))
        self.assertTrue(matched["possible_thousandfold_unit_scale"])

    def test_volume_without_concentration_is_a_review_lead(self):
        volume = "For anaphylaxis, administer an initial adult dose of 0.7 mL IM Testamine."
        row, = scan(volume)
        self.assertIn("volume dose without a concentration in this excerpt", row.review)
        stated = volume.rstrip(".") + " solution (2 mg/mL)."
        self.assertFalse(any("without a concentration" in tag
                             for row in scan(stated) for tag in row.review))

    def test_ambiguous_between_two_medications(self):
        text = "For anaphylaxis, administer Testamine and 7 mg Testazol to the adult."
        rows = scan(text)
        self.assertFalse(any(comparison_key(row) for row in rows))


@unittest.skipUnless(os.environ.get("BASTION_AUDIT_KIT"), "set BASTION_AUDIT_KIT for local source integration")
class DosingCorpusTest(unittest.TestCase):
    def test_essential_index_and_named_source_slice(self):
        kit = Path(os.environ["BASTION_AUDIT_KIT"])
        sources, _ = load_corpus(kit)
        documents = {
            source.document: (source, pages) for source, pages in sources
            if "essential-medicines" in source.document.lower() or
            source.document.startswith(("Army-ATP-4-02.11-Casualty-Response",
                                        "JTS-CPG-Spider_and_Scorpion"))
        }
        essential, = (pages for name, (_, pages) in documents.items()
                      if "essential-medicines" in name.lower())
        lexicon = build_lexicon(essential)
        self.assertGreater(len(lexicon), 250)
        self.assertIn("naloxone", lexicon)
        self.assertIn("epinephrine", lexicon)
        source, pages = next(item for name, item in documents.items()
                             if name.startswith("Army-ATP-4-02.11-Casualty-Response"))
        rows = list(scan_medications(source, 102, pages[101], lexicon, drug_pattern(lexicon)))
        self.assertTrue(any(row.drug == lexicon["epinephrine"] and row.measurement.unit == "mg"
                            for row in rows))
        for row in rows:
            self.assertEqual(pages[101][row.offset:row.offset + len(row.quote)], row.quote)

        spider, spider_pages = next(item for name,item in documents.items()
                                    if name.startswith("JTS-CPG-Spider_and_Scorpion"))
        nested = list(scan_medications(spider, 9, spider_pages[8], lexicon, drug_pattern(lexicon)))
        adult, = [row for row in nested if row.drug == lexicon["epinephrine"]
                  and row.measurement.unit == "mg" and row.measurement.low == .3]
        self.assertEqual(dict(adult.profile)["population"], "adult")
        self.assertEqual(dict(adult.profile)["route"], "IM")
        self.assertEqual(dict(adult.profile)["indication"], "antivenom-associated anaphylaxis")


if __name__ == "__main__":
    unittest.main()
