"""Regression coverage for unit-bearing printed arithmetic evidence."""

from types import SimpleNamespace
import unittest

from misprint_math import arithmetic_leads


SOURCE = SimpleNamespace(document="formula-fixture.pdf")


class ArithmeticLeadTests(unittest.TestCase):

    def leads(self, text):
        return list(arithmetic_leads(SOURCE, 7, text))

    def test_adjacent_equations_preserve_independent_locators(self):
        text = (
            "Patient infusion calculations:\n"
            "  840 mg/hr divided by 5 mg/mL (concentration) = 168 mg/hr\n"
            "  168 mg/hr divided by .5 (first 30 minutes) = 84 mL.\n"
        )
        first, second = self.leads(text)
        self.assertEqual(first["kind"], "arithmetic unit mismatch")
        self.assertEqual(first["evidence"]["computed_value"], "168")
        self.assertEqual(first["evidence"]["computed_unit"], "mL/h")
        self.assertEqual(second["kind"], "arithmetic value and unit mismatch")
        self.assertEqual(second["evidence"]["computed_value"], "336")
        self.assertEqual(second["evidence"]["computed_unit"], "mg/h")
        self.assertIsNone(second["evidence"]["right"]["unit"])
        for line, entry in enumerate((first, second), 2):
            self.assertEqual((entry["document"], entry["page"], entry["line"]), (SOURCE.document, 7, line))
            self.assertEqual(text[entry["offset"]:entry["offset"] + len(entry["quote"])], entry["quote"])

    def test_converts_mass_and_time_before_comparing(self):
        self.assertEqual(self.leads("Dose: 0.5 g plus 500 mg = 1 g."), [])
        self.assertEqual(self.leads("Dose: 60 mg / 1 hour = 1 mg per minute."), [])
        self.assertEqual(self.leads("Dose: 500 \u00b5g + 500 \u03bcg = 1 mg."), [])
        lead, = self.leads("Dose: 1 g divided by 2 hours = 0.5 mg/hour.")
        self.assertEqual(lead["evidence"]["value_in_printed_units"], "500")

    def test_operator_symbols_and_page_wrap(self):
        multiply, divide = self.leads(
            "Dosing equation:\n5 mg/kg/hr \u00d7 70 kg\n"
            " = 300 mg/hr.\n24 mL \u00f7 2 = 3 mL."
        )
        self.assertEqual(multiply["evidence"]["computed_value"], "350")
        self.assertIn("\n", multiply["quote"])
        self.assertEqual(divide["evidence"]["computed_value"], "12")

    def test_numeric_errors_are_distinct_from_dimensional_errors(self):
        numeric, = self.leads("Dose: 5 mL + 10 mL = 12 mL.")
        self.assertEqual(numeric["kind"], "arithmetic value mismatch")
        self.assertTrue(numeric["evidence"]["unit_matches"])
        unit, = self.leads("Dose: 5 mg x 10 = 50 mL.")
        self.assertEqual(unit["kind"], "arithmetic unit mismatch")
        self.assertFalse(unit["evidence"]["unit_matches"])

    def test_does_not_flag_off_context_or_qualified_estimates(self):
        controls = (
            "Nutrition: 50 g + 2 g = 54 g.",
            "Estimated dose: 50 mg x 2 = 90 mg.",
            "Dose: 40 mg divided by 3 = 13.3 mg.",
            "Dose: 20 mg x 2 = 45 mg (rounded).",
            "Dose: 20 mg x 2 = approximately 45 mg.",
            "Dose: 20 mg x 2 \u2248 45 mg.",
        )
        for text in controls:
            with self.subTest(text=text):
                self.assertEqual(self.leads(text), [])

    def test_unsupported_or_partial_equations_remain_unjudged(self):
        controls = (
            "Dose: 2 mg + 3 mg + 4 mg = 9 mg.",
            "Dose: 2 mg x 3 = 6 mg + 4 mg.",
            "Dose: 40 mg / 0 = 1 mg.",
            "Dose: 40 mg + 10 mL = 50 mg.",
            "Dose: 20% + 30% = 50 mg.",
            "Dose: 40 / 2 = 10 mg.",
        )
        for text in controls:
            with self.subTest(text=text):
                self.assertEqual(self.leads(text), [])

    def test_near_zero_is_not_dismissed_as_rounding(self):
        lead, = self.leads("Dose: 0.4 mg x 1 = 0 mg.")
        self.assertEqual(lead["kind"], "arithmetic value mismatch")


if __name__ == "__main__":
    unittest.main()
