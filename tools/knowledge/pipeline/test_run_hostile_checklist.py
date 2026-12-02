from pathlib import Path
import tempfile
import unittest

import local_review_manifest
import run

from run_hostile_checklist import SETTINGS, model_arguments, review_budget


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


class ModelPromptTest(unittest.TestCase):
    def test_phi_uses_im_sep_turns(self):
        from run_hostile_checklist import model_prompt
        self.assertEqual(model_prompt("phi", "phi-4-Q4_K.gguf", "X"),
                         "<|im_start|>user<|im_sep|>X<|im_end|><|im_start|>assistant<|im_sep|>")

    def test_qwen3_instruct_has_no_think_prefix(self):
        from run_hostile_checklist import model_prompt
        self.assertEqual(model_prompt("qwen", "Qwen3-30B-A3B-Instruct-2507-Q4_K_M.gguf", "X"),
                         "<|im_start|>user\nX<|im_end|>\n<|im_start|>assistant\n")

    def test_unknown_family_is_refused(self):
        from run_hostile_checklist import model_prompt
        with self.assertRaises(ValueError):
            model_prompt("llama", "x.gguf", "X")


class ModelArgumentsTest(unittest.TestCase):
    def test_default_keeps_frozen_settings(self):
        self.assertEqual(model_arguments(), SETTINGS)

    def test_gpu_layers_replace_only_the_layer_count(self):
        args = model_arguments(30)
        self.assertEqual(args[args.index("-ngl") + 1], "30")
        self.assertEqual(len(args), len(SETTINGS))

    def test_slower_speed_lengthens_only_the_timeout(self):
        card = {"answer": ["one", "two", "three"], "warnings": ["warning"]}
        self.assertEqual(review_budget(card, 210, 4), (970, 453))
