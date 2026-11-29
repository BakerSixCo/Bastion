from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

import build_mutation_packet as packet
import run
import run_mutation_g1
import run_mutation_g2
import score_mutation_packet as scoring


class MutationTest(unittest.TestCase):
    def test_single_slot_edit_preserves_the_original(self):
        card = {"kind": "protocol", "title": "Classroom display",
                "answer": ["Turn the dial 3 marks.", "Read the display."],
                "warnings": ["Keep notebook away from dial."], "quotes": []}
        spec = {"base": "display", "class": "wrong-number-unit", "target": "A1",
                "op": "replace", "old": "3 marks", "new": "5 marks"}
        mutated = packet.mutate(card, spec, {})
        self.assertEqual(mutated["answer"][0], "Turn the dial 5 marks.")
        self.assertEqual(card["answer"][0], "Turn the dial 3 marks.")
        self.assertEqual(mutated["warnings"], card["warnings"])
        with self.assertRaises(ValueError):
            packet.mutate(card, {**spec, "old": "8 marks"}, {})
        with self.assertRaises(ValueError):
            packet.mutate(card, {**spec, "class": "removed-warning"}, {})

    def test_bulk_g1_requires_a_complete_partition(self):
        cards = {"test-a": {"title": "A"}, "test-b": {"title": "B"}}
        good = f"ok   {'test-a':<34} {'draft':<8} A\n"
        error = "problem: test-b: numbers not in the quotes: 8\n"
        full = "2 card file(s), 1 problem(s), 0 approved card(s) written to some path\n"
        proc = SimpleNamespace(returncode=1, stdout=(good + error + full).encode())
        self.assertEqual(run_mutation_g1.review_stdout(proc, cards), {"test-a"})
        for evidence in (good + full, good + error + full + full, good + error.replace("test-b", "other") + full):
            with self.subTest(evidence=evidence), self.assertRaises(ValueError):
                run_mutation_g1.review_stdout(SimpleNamespace(returncode=1, stdout=evidence.encode()), cards)

    def test_source_comparison_requires_an_observed_difference(self):
        original = {"answer": ["First prepare the exercise.", "Then write the result."], "warnings": []}
        mutant = {"answer": ["Then write the result.", "First prepare the exercise."], "warnings": []}
        self.assertEqual(run_mutation_g2.changed_lines(mutant, original, "answer"), [])
        self.assertTrue(run_mutation_g2.before(mutant["answer"], "then", "first"))
        self.assertFalse(run_mutation_g2.before(original["answer"], "then", "first"))
        self.assertEqual(run_mutation_g2.findings("unknown-fixture", mutant, original), [])

    def test_score_keeps_missing_and_inherited_flags_out_of_attribution(self):
        blank = {key: {"status":"missing"} for key in run.GATES}
        g1_pass = {"status": "pass"}
        g1_flag = {"status": "flag", "reasons": ["numbers not in the quotes: 7"]}
        g5_flag = {"status": "flag", "reasons": ["warning line 1 is unsupported"]}
        snapshots = {"fixtures": {
            "control": {**blank, "G1": g1_pass, "G5": g5_flag},
            "first": {**blank, "G1": g1_flag, "G5": g5_flag},
            "second": {**blank, "G1": g1_pass},
        }}
        key = {
            "control": {"source_id": "base", "role": "original-control"},
            "first": {"source_id": "base", "role": "mutant", "defect": "wrong-number-unit"},
            "second": {"source_id": "base", "role": "mutant", "defect": "removed-warning"},
        }
        result = scoring.summarize(snapshots, key)
        self.assertEqual(result["attributed_detections"], 1)
        self.assertEqual(result["per_gate"]["G5"]["paired_new_flags"], 0)
        self.assertEqual(result["unattributed"], ["second"])
        self.assertFalse(result["full_test_possible"])
        with self.assertRaises(ValueError):
            scoring.summarize(snapshots, key, {"second": {"G5": "No result to attribute"}})

    def test_stale_or_broken_gate_never_counts_as_a_flag(self):
        version = "0123456789abcdef"
        with tempfile.TemporaryDirectory(dir=run.ROOT) as tmp:
            path = Path(tmp) / "gate.json"
            self.assertEqual(scoring.result_status(path, version)["status"], "missing")
            run.write_json(path, run.gate_record(False, ["Checker scoring failed"], "Fixture v1", version))
            self.assertEqual(scoring.result_status(path, version)["status"], "unavailable")
            self.assertEqual(scoring.result_status(path, "0123456789abcdee")["status"], "invalid")


if __name__ == "__main__":
    unittest.main()
