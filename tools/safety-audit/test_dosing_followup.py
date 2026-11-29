"""Pediatric cohort, source attribution and bound regressions."""

import unittest

from corpus import Source
from dose_readings import parse_doses
from dosing import drug_pattern, scan_medications
from dosing_followup import dose_offset
from dosing_pediatric import ceiling_for, pediatric_reading, table_pediatric


SOURCE = Source("reference.pdf", "2024", "official", (), "fixture")
ALIASES = {"testamine": "testamine", "testazol": "testazol"}
NAMES = drug_pattern(ALIASES)


def children(text):
    return [entry for row in scan_medications(SOURCE, 1, text, ALIASES, NAMES)
            if (entry := pediatric_reading(row, ALIASES, NAMES))]


class PediatricReviewTest(unittest.TestCase):
    def test_course_duration_does_not_define_age(self):
        text = "Give Testamine 4 mg by mouth for 7–10 days."
        self.assertEqual(children(text), [])

    def test_weight_band_and_exact_age_are_distinct(self):
        text = "For children aged 2 to 4 years who weigh under 20 kg, give Testamine 4 mg IM."
        entry, = children(text)
        self.assertEqual(entry.age.key, ("month:range", 24, 48))
        self.assertEqual(entry.weight.key, ("kg:lt", 20, 20))
        self.assertEqual(entry.basis, "weight band")

    def test_pediatric_heading_and_distinct_adult_and_child_maxima(self):
        text = ("Testamine Solution: 1 mg/mL\nAdults:\nGive 2 mg IV.\nMaximum IV dose: 6 mg\n\n"
                "Children:\nGive 2 mg/kg IV.\nMaximum IV dose: 4 mg\n"
                "Give 1 mg/kg rectally.\n"
                "Testazol Tablet: 1 mg\nAdults:\nGive 1 mg orally.")
        rows = list(table_pediatric(SOURCE, 1, text, ALIASES, NAMES))
        self.assertEqual([item.row.drug for item in rows], ["testamine"] * 3)
        iv, _, rectal = rows
        self.assertEqual(ceiling_for(iv, rows).low, 4)
        self.assertIsNone(ceiling_for(rectal, rows))
        for item in rows:
            row = item.row
            self.assertEqual(text[row.offset:row.offset + len(row.quote)], row.quote)

    def test_table_cap_excludes_neighboring_indication(self):
        text = ("Testamine Solution: 1 mg/mL\nChildren:\n"
                "Anaphylaxis: Give 1 mg IM.\n"
                "Severe asthma: Give 1 mg/kg IM up to 4 mg.\n"
                "Unlisted Tablet: 4 mg\nGive 5 mg IM.")
        rows = list(table_pediatric(SOURCE, 1, text, ALIASES, NAMES))
        self.assertEqual(len(rows), 3)
        self.assertIsNone(ceiling_for(rows[0], rows))
        self.assertEqual(ceiling_for(rows[1], rows).low, 4)

    def test_older_band_in_parenthesis_applies_to_inner_amount_only(self):
        text = "Give 1 mg/kg IV Testamine (2 mg/kg for children <5 years old)."
        entry, = children(text)
        self.assertEqual(entry.row.measurement.low, 2)
        self.assertEqual(entry.age.key, ("month:lt", 60, 60))

    def test_inline_ceiling_stays_with_pediatric_regimen(self):
        text = "In pediatric patients, give Testamine 2 mg/kg IM every 6 hours (max 4 mg per dose)."
        entries = children(text)
        self.assertEqual(ceiling_for(entries[0], entries).unit, "mg/dose")
        self.assertEqual(ceiling_for(entries[0], entries).low, 4)

    def test_drug_base_and_drop_rates_keep_separate_units(self):
        values = parse_doses("Use 0.2 mg base/kg, 20 drops per minute, with 15 gtt/mL.")
        self.assertEqual([dose.unit for dose in values], ["mg base/kg", "drop/min", "drop/mL"])

    def test_normalized_dose_offset_locates_original_text(self):
        text = "For children give Testamine\r\n  4 mg IM."
        entry, = children(text)
        self.assertEqual(dose_offset(entry.row), text.index("4"))


if __name__ == "__main__":
    unittest.main()
