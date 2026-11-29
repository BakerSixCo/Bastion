"""Synthetic notation and evidence-scoping fixtures for the dosing unit audit."""
from types import SimpleNamespace
import unittest

from dose_readings import Dose, parse_doses
from dosing_units import (
    DROP_EQUIVALENCE,
    DROP_FACTOR_NOTATION,
    DROP_NO_EQUIVALENCE,
    MICROGRAM_NOTATION,
    MIXED_MASS_NOTATION,
    RATIO_BASIS_UNSTATED,
    RATIO_NOTATION,
    VOLUME_CONCENTRATION_MISSING,
    linked_concentration,
    mass_notation,
    ratio_notations,
    unit_leads,
)


def reading(quote, unit, *, amount=None, label=""):
    text = " ".join(quote.split())
    if amount is None:
        amount = next(dose for dose in parse_doses(text) if dose.unit == unit)
    else:
        start = text.index(amount)
        amount = Dose(unit, 0, 0, "dose", amount, start, start + len(amount))
    return SimpleNamespace(
        quote=quote, measurement=amount, drug="testamine", drug_spelling="Testamine",
        attribution="adjacent heading" if label else "same excerpt", label_quote=label,
    )


class DosingUnitsTest(unittest.TestCase):
    def test_printed_mass_scales_survive_normalization(self):
        for text in ("250\u00b5g", "250 \u03bcg/kg", "250 ug", "250 mcg", "250 micrograms"):
            with self.subTest(text=text):
                self.assertEqual(mass_notation(text), {"mcg"})
        self.assertEqual(mass_notation("2 milligrams/kg"), {"mg"})
        self.assertEqual(mass_notation("2g"), set())
        row = reading("Give Testamine 0.25 mg to 500 mcg.", "mg")
        self.assertEqual(unit_leads(row), (MICROGRAM_NOTATION, MIXED_MASS_NOTATION))

    def test_all_administered_volume_denominators(self):
        for notation, canonical in (
            ("5 mL", "mL"), ("5 mL/kg", "mL/kg"), ("5 mL/min", "mL/min"),
            ("5 mL/kg/day", "mL/kg/day"),
        ):
            with self.subTest(notation=notation):
                row = reading(f"Give {notation} of Testamine.", canonical)
                self.assertIn(VOLUME_CONCENTRATION_MISSING, unit_leads(row))

    def test_explicit_own_strength_can_be_linked(self):
        row = reading("Give 5 mL of Testamine\n (2 mg/mL).", "mL")
        self.assertEqual(linked_concentration(row).original, "2 mg/mL")
        self.assertNotIn(VOLUME_CONCENTRATION_MISSING, unit_leads(row))

    def test_do_not_borrow_strength_from_different_product(self):
        for text in (
            "Give 5 mL of Testamine; use Testazol solution (2 mg/mL).",
            "Give 5 mL of Testamine and Testazol solution (2 mg/mL).",
            "Give 5 mL of Testamine (2 mg/mL Testazol).",
            "Give 5 mL of Testamine (children: 2 mg/mL).",
        ):
            with self.subTest(text=text):
                row = reading(text, "mL")
                self.assertIsNone(linked_concentration(row))
                self.assertIn(VOLUME_CONCENTRATION_MISSING, unit_leads(row))

    def test_adjacent_heading_must_uniquely_bind_to_the_product(self):
        own = reading("Give 5 mL slowly.", "mL", label="Testamine solution (2 mg/mL)")
        self.assertEqual(linked_concentration(own).original, "2 mg/mL")
        another = reading(
            "Give 5 mL slowly.", "mL",
            label="Testamine and Testazol solution (2 mg/mL)",
        )
        self.assertIsNone(linked_concentration(another))

    def test_ratio_basis_is_not_inferred(self):
        plain = reading("Testamine solution 1:1000 for injection.", "ratio")
        self.assertEqual(unit_leads(plain), (RATIO_NOTATION, RATIO_BASIS_UNSTATED))
        explicit = reading("Testamine solution 1:1000 w/v.", "mg/mL")
        self.assertEqual(unit_leads(explicit), (RATIO_NOTATION,))
        paired = reading("Testamine solution 1:1000 (1 mg/mL).", "ratio")
        self.assertEqual(ratio_notations(paired)[0].basis, "paired concentration stated")
        alternative = reading("Testamine solution 1:1000 or 1 mg/mL.", "ratio")
        self.assertIn(RATIO_BASIS_UNSTATED, unit_leads(alternative))
        other_product = reading("Testamine solution 1:1000 (1 mg/mL Testazol).", "ratio")
        self.assertIn(RATIO_BASIS_UNSTATED, unit_leads(other_product))

    def test_space_grouped_ratio_is_preserved_on_linked_volume(self):
        row = reading("Give 5 mL of Testamine solution 1:10 000.", "mL")
        self.assertEqual(ratio_notations(row)[0].original, "1:10 000")
        self.assertIn(RATIO_BASIS_UNSTATED, unit_leads(row))
        self.assertIn(VOLUME_CONCENTRATION_MISSING, unit_leads(row))

    def test_drop_equivalence_requires_an_explicit_pair(self):
        unpaired = reading("Give five drops of Testamine.", "drop")
        self.assertIn(DROP_NO_EQUIVALENCE, unit_leads(unpaired))
        paired = reading("Give five drops of Testamine (0.5 mL).", "drop")
        self.assertIn(DROP_EQUIVALENCE, unit_leads(paired))
        other_product = reading("Give five drops of Testamine or 0.5 mL Testazol.", "drop")
        self.assertIn(DROP_NO_EQUIVALENCE, unit_leads(other_product))

    def test_drop_rates_and_equipment_factors_are_distinct(self):
        rate = reading("Give 5 drops/min of Testamine.", "drop/min", amount="5 drops/min")
        self.assertIn(DROP_NO_EQUIVALENCE, unit_leads(rate))
        factor = reading("Drop factor 20 drops/mL.", "drop/mL", amount="20 drops/mL")
        self.assertEqual(unit_leads(factor), (DROP_FACTOR_NOTATION,))


if __name__ == "__main__":
    unittest.main()
