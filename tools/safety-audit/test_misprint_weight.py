"""Source-span and scope fixtures for kilogram medication review leads."""

from types import SimpleNamespace
import unittest

from dosing import drug_pattern
from misprint_weight import weight_unit_leads


ALIASES = {"testamine": "testamine", "testbrand": "testamine", "testazole": "testazole"}
NAMES = drug_pattern(ALIASES)


def candidates(text, document="Fixture.pdf"):
    return list(weight_unit_leads(SimpleNamespace(document=document), 3, text, ALIASES, NAMES))


class MisprintWeightTest(unittest.TestCase):
    def test_parenthetical_rate_preserves_original_wrapping(self):
        text = "Introduction.\n\nGive low dose Testbrand (2.5\nkg/minute) by infusion."
        row, = candidates(text)
        self.assertEqual(row["drug"], "testamine")
        self.assertEqual(row["page"], 3)
        self.assertEqual(row["line"], 3)
        offset = row["offset"]
        self.assertEqual(text[offset:offset + len(row["quote"])], row["quote"])
        self.assertEqual(row["printed_amount"], "2.5\nkg/minute")
        amount = row["amount_offset"]
        self.assertEqual(text[amount:amount + len(row["printed_amount"])], row["printed_amount"])
        self.assertEqual(row["interpretation"], "kilogram numerator in a medication rate")

    def test_mass_range_and_amount_before_name(self):
        for text, expected in (
            ("Testamine dose: 1–2 kilograms IV.", "1–2 kilograms"),
            ("Give 0.25 kg of Testbrand.", "0.25 kg"),
            ("Give 0.25 kg Testbrand orally.", "0.25 kg"),
        ):
            with self.subTest(text=text):
                row, = candidates(text)
                self.assertEqual(row["printed_amount"], expected)
                self.assertEqual(row["drug"], "testamine")
                self.assertEqual(row["interpretation"], "kilogram medication amount")

    def test_weight_and_stock_contexts_are_excluded(self):
        for text in (
            "Give Testamine 5 mg/kg/min.",
            "Give Testamine 5 mg per 70 kg body weight.",
            "Give 5 mg of Testamine to a patient weighing 70 kg.",
            "Testamine: children between 15 and 30 kg, give 1 mL.",
            "Use Testamine for a 90 kg patient.",
            "Testamine 2 kg per liter of solution.",
            "Testamine 1 kg stockpile.",
            "Dose: (increased blood\nTestamine)\n30 kg: 0.3 mg IM.",
            "For a horse, administer 2 kg of Testamine orally.",
            "Give Testamine and Testazole 2 kg IV.",
        ):
            with self.subTest(text=text):
                self.assertEqual(candidates(text), [])

    def test_distinct_drug_amounts_and_spelled_rate(self):
        text = "Give Testamine 10 mg and infuse Testazole at a rate of 2 kg per hour."
        row, = candidates(text)
        self.assertEqual(row["drug"], "testazole")
        self.assertEqual(row["printed_amount"], "2 kg per hour")

    def test_veterinary_source_is_outside_human_dose_screen(self):
        self.assertEqual(candidates("Give 2 kg of Testamine orally.", "Veterinary Guide.pdf"), [])


if __name__ == "__main__":
    unittest.main()
