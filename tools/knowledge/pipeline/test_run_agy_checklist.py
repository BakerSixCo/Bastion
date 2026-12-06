from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_agy_checklist as agy
from run_gemini_checklist import QuotaExhausted


class AgyChecklistTest(unittest.TestCase):
    def test_success_returns_the_answer_text(self):
        self.assertEqual(agy.response_text('{"status":"SUCCESS","response":"[[],[],[]]"}'), "[[],[],[]]")

    def test_quota_errors_stop_the_run(self):
        with self.assertRaises(QuotaExhausted):
            agy.response_text('{"status":"ERROR","error":"RESOURCE_EXHAUSTED (code 429): quota"}')

    def test_other_errors_fail_the_card(self):
        with self.assertRaises(ValueError):
            agy.response_text('{"status":"ERROR","error":"INVALID_ARGUMENT (code 400)"}')
        with self.assertRaises(ValueError):
            agy.response_text("no json here")

    def test_each_card_is_one_sandboxed_print_run(self):
        args = agy.arguments("agy.exe", "gemini-4-neon-high", "PROMPT", 600)
        self.assertEqual(args[1:3], ["--print", "PROMPT"])
        self.assertIn("--sandbox", args)
        self.assertNotIn("--continue", args)
        self.assertNotIn("--dangerously-skip-permissions", args)


if __name__ == "__main__":
    unittest.main()
