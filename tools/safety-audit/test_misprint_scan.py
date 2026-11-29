"""Medication scale, context and table-attribution tests."""

import unittest

from corpus import Source
from dosing import drug_pattern, scan_medications
from misprint_scan import conversion_leads, direct_table_candidates, outlier_candidates, printed_scales


ALIASES = {"testamine": "testamine", "otherazole": "otherazole"}
NAMES = drug_pattern(ALIASES)


def readings(amount, route="IM", setting="anaphylaxis", frequency="initial"):
    source = Source(f"{amount}-{route}-{setting}.pdf", "2025", "official", (), "fixture")
    text = f"For {setting}, give the {frequency} adult dose of {amount} {route} testamine."
    return list(scan_medications(source, 1, text, ALIASES, NAMES))


class MisprintScanTest(unittest.TestCase):
    def test_identical_normalized_values_do_not_flag_across_scales(self):
        rows = readings("25 mcg") + readings("0.025 mg")
        self.assertEqual(outlier_candidates(rows)[0], [])
        self.assertEqual(printed_scales("5 µg to 15 micrograms"), {"mcg"})

    def test_thousandfold_readings_match_only_the_same_regimen(self):
        rows = readings("25 mcg") + readings("25 mg")
        pair, = outlier_candidates(rows)[0]
        self.assertEqual(pair["near_power_of_ten"], 1000)
        self.assertEqual(pair["confidence"], "matched encoded regimen")
        self.assertEqual(outlier_candidates(readings("25 mcg") + readings("25 mg", route="IV"))[0], [])
        self.assertEqual(outlier_candidates(readings("25 mcg") + readings("25 mg", setting="cardiac arrest"))[0], [])

    def test_no_mass_scale_pair_from_overlapping_ranges(self):
        self.assertEqual(outlier_candidates(readings("50 to 250 mcg") + readings("0.1 to 0.2 mg"))[0], [])

    def test_printed_mass_conversion_is_checked_in_medication_context(self):
        source = Source("table.pdf", "2025", "official", (), "fixture")
        text = "Dose comparison: 1 mg = 1000 mcg. Another dose: 1 mg = 100 mcg."
        issue, = conversion_leads(source, 3, text, NAMES)
        self.assertEqual(issue["normalized_mg"], [1, .1])
        self.assertEqual(text[issue["offset"]:issue["offset"] + len(issue["quote"])], issue["quote"])
        self.assertEqual(list(conversion_leads(source, 3, "Sample rock 1 mg = 100 mcg.", NAMES)), [])

    def test_direct_table_dose_remains_distinct_from_adjacent_medicine(self):
        source = Source("clinical-table.pdf", "2025", "official", (), "fixture")
        text = "Heading\n  Condition A Testamine 2mg IV q24h. Consider otherazole as indicated."
        dose, = direct_table_candidates(source, 4, text, ALIASES, NAMES)
        self.assertEqual(dose.drug, "testamine")
        self.assertEqual(dose.measurement.role, "dose")
        self.assertEqual(dose.page, 4)
        self.assertEqual(text[dose.offset:dose.offset + len(dose.quote)], dose.quote)

    def test_direct_table_scan_preserves_maximum_and_concentration_roles(self):
        source = Source("table.pdf", "2025", "official", (), "fixture")
        text = "Testamine 2 mg/mL IV q24h\nTestamine maximum 90 mg IV daily"
        self.assertEqual(list(direct_table_candidates(source, 1, text, ALIASES, NAMES)), [])


if __name__ == "__main__":
    unittest.main()
