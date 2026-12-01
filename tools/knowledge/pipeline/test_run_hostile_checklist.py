from pathlib import Path
import tempfile
import unittest

import local_review_manifest
import run

from run_hostile_checklist import SETTINGS, review_budget


class ReviewBudgetTest(unittest.TestCase):
    def test_counts_every_checklist_entry(self):
        card = {"answer": ["one", "two", "three"], "warnings": ["warning"]}
        self.assertEqual(review_budget(card, 210), (970, 332))

    def test_more_entries_increase_token_and_timeout_budgets(self):
        short = {"answer": ["one"]}
        long = {"answer": ["one", "two"], "warnings": ["warning"]}
        self.assertEqual(review_budget(short, 210), (420, 263))
        self.assertEqual(review_budget(long, 210), (750, 304))

    def test_manifest_requires_complete_matching_receipts(self):
        with tempfile.TemporaryDirectory() as temp:
            packet = Path(temp) / "packet"
            receipts = Path(temp) / "receipts"
            fixture = packet / "sample.json"
            run.write_json(fixture, {"answer": ["one"]})
            fixture_hash = run.tracked_digest(fixture.read_bytes())
            index = packet / "packet-index.txt"
            run.write_json(index, {"files": {fixture.name: fixture_hash}})
            packet_hash = run.tracked_digest(index.read_bytes())
            args = (packet, receipts, "runner", "prompt", "model", "gemma", 210)
            with self.assertRaisesRegex(ValueError, "exact packet"):
                local_review_manifest.manifest(*args)
            receipt = receipts / fixture.name
            settings = {
                "packet_sha256": packet_hash, "runner_sha256": "runner",
                "prompt_sha256": "prompt", "model": "model", "family": "gemma",
                "arguments": [*SETTINGS, "-n", "420"], "timeout_seconds": 263,
            }
            value = {"settings": settings, "fixture_sha256": fixture_hash, "error": "timeout"}
            run.write_json(receipt, value)
            result = local_review_manifest.manifest(*args)
            self.assertEqual(result["structurally_valid"], 0)
            self.assertEqual(result["files"], {fixture.name: run.tracked_digest(receipt.read_bytes())})
            settings["timeout_seconds"] = 264
            run.write_json(receipt, value)
            with self.assertRaisesRegex(ValueError, "frozen inputs"):
                local_review_manifest.manifest(*args)
