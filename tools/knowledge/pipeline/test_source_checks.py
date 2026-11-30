import hashlib
from pathlib import Path
import tempfile
import unittest

import evidence_gate
import run
import source_checks as checks


class SourceCheckTest(unittest.TestCase):
    def setUp(self):
        self.document = "Wipe the example surface. Dry the example surface before closing the sample tray."
        self.warning = "Never stack the open sample trays."
        self.card = {
            "answer": ["Wipe the example surface.", "Dry the example surface before closing the sample tray."],
            "warnings": [self.warning],
            "quotes": [{"doc": "demo.md", "text": self.document + " " + self.warning}],
        }
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        raw = (self.document + " " + self.warning).encode("utf-8")
        self.demo = self.root / "demo.md"
        self.demo.write_bytes(raw)
        self.kit = {"demo.md": hashlib.sha256(raw).hexdigest()}

    def check(self, card):
        source = checks.SourceText(self.root, None, self.kit)
        bindings = {f"A{i}": ["Q1"] for i in range(1, len(card["answer"]) + 1)}
        return checks.inspect_card(card, source.locate, bindings)

    def test_same_quote_two_sentences_reversal_and_exact_clearance(self):
        self.assertEqual(self.check(self.card), [])
        reversed_card = {**self.card, "answer": self.card["answer"][::-1]}
        findings = self.check(reversed_card)
        self.assertEqual([(f.kind, f.positions) for f in findings], [("order", ("A1", "A2", "Q1", "Q1"))])
        self.assertEqual(checks.apply_decisions(findings, {findings[0].key: "fixture rationale"}), [])
        with self.assertRaisesRegex(ValueError, "written reason"):
            checks.apply_decisions(findings, {findings[0].key: " "})
        with self.assertRaisesRegex(ValueError, "does not match"):
            checks.apply_decisions(findings, {"order:A1:A3:Q1:Q1": "different pair"})

    def test_missing_qualifier_amount_and_warning(self):
        card = {**self.card, "answer": [self.card["answer"][0], "Dry the example surface."], "warnings": []}
        by_kind = {finding.kind: finding for finding in self.check(card)}
        self.assertIn("before closing the sample tray", by_kind["qualifier"].reason)
        self.assertIn("Never stack", by_kind["warning"].reason)
        with self.assertRaisesRegex(ValueError, "does not match"):
            checks.apply_decisions(list(by_kind.values()), {by_kind["qualifier"].key: "no waiver"})
        self.assertIn(("5", "%"), checks.amounts("The sample equals 5%."))
        self.assertIn(("10", "minute"), checks.amounts("Wait 10 minutes."))

    def test_missing_or_changed_verified_source_does_not_clear(self):
        self.demo.write_text("Different sample.", encoding="utf-8")
        self.assertTrue(any(f.kind == "source" for f in self.check(self.card)))

    def test_missing_binding_and_substituted_condition_are_findings(self):
        card = {**self.card, "answer": ["Unmapped words."], "warnings": []}
        sources = checks.SourceText(self.root, None, self.kit)
        self.assertIn("source:A1:unbound", [row.key for row in checks.inspect_card(card, sources.locate)])
        self.assertEqual(checks.linked_conditions("If closed, clean the sample tray.",
                                                  "If open, clean the sample tray."), ["If open"])
        self.assertEqual(checks.amounts("Age 12 or older."), {("12", "year"): "Age 12"})

    def test_review_import_and_exact_bytes(self):
        key = "order:A1:A2:Q1:Q1"
        record = {"line_quotes": {"A1": ["Q1"], "A2": ["Q1"]}, "decisions": {key: "independence evidence"}}
        section = "<!-- source-check review -->\n```json\n" + run.json.dumps(record) + "\n```\n"
        self.assertEqual(evidence_gate.source_review(section, self.card), record)
        with self.assertRaisesRegex(ValueError, "repeated"):
            evidence_gate.source_review(section * 2, self.card)
        card = {**self.card, "answer": self.card["answer"][::-1]}
        digest = "a" * 64
        version = "b" * 16
        kit = "c" * 64
        path = self.root / "receipt.json"
        run.write_json(path, {**run.gate_record(True, [], "fixture ledger", version),
                              "kit_manifest_sha256": kit, "card_sha256": digest, "source_checks": record})
        sources = checks.SourceText(self.root, None, self.kit)
        original = run.gate_record(True, [], "fixture", version)
        run.check_source_rules(original, card, digest, version, kit, sources, path, "fixture")
        self.assertTrue(original["pass"])
        changed = run.gate_record(True, [], "fixture", version)
        run.check_source_rules(changed, card, "d" * 64, version, kit, sources, path, "fixture")
        self.assertFalse(changed["pass"])
        self.assertIn("different card", changed["reasons"][0])


if __name__ == "__main__":
    unittest.main()
