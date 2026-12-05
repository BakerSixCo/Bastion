"""Compatibility and boundary tests for the optional normalization pass."""

import json
from pathlib import Path
import unittest

from extract import normalize_pdf
from normalize2 import apply_normalize2, fix1_from_legacy_page


class Normalize2Tests(unittest.TestCase):
    def test_kotlin_vectors_cover_pipeline_with_fix1(self):
        vectors = json.loads(Path(__file__).with_name("normalize2-vectors.json").read_text(encoding="utf-8"))
        for vector in vectors:
            with self.subTest(vector=vector["name"]):
                baseline = normalize_pdf(vector["input"].replace("\ufffd", " "))
                self.assertEqual(apply_normalize2(baseline), vector["expected"])

    def test_fix1_projection_preserves_legacy_single_pass(self):
        first = " \ufffd a-\nb-\nc\ufffd \tlabel\ufffd"
        raw = normalize_pdf(first.replace("\ufffd", " "))
        self.assertEqual(fix1_from_legacy_page(normalize_pdf(first)), raw)
        self.assertEqual(apply_normalize2(raw), "ab-\nc label")

    def test_record_is_exact_and_noop_has_no_evidence_row(self):
        observed = []
        self.assertEqual(apply_normalize2("well\u2010known", lambda *entry: observed.append(entry)), "well-known")
        self.assertEqual(observed, [("short dash", "\u2010", "well\u2010known", "well-known")])
        observed.clear()
        self.assertEqual(apply_normalize2("Grades II\u2013IV", lambda *entry: observed.append(entry)), "Grades II\u2013IV")
        self.assertEqual(observed, [])


if __name__ == "__main__":
    unittest.main()
