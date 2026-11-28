from contextlib import closing
import unittest

from build_index import add_document, connect
from historic_study import BASELINE, FLAGS, FLAGS_HHS, HHS_2003, measure_case, summarize
from retrieve import Retriever
from zim_search import ZimLibrary


class HistoricStudyTest(unittest.TestCase):
    def test_replay_matches_ask_and_reports_sole_flagged_support_removed(self):
        with closing(connect()) as db:
            names = ["old.pdf", HHS_2003, "current-1.md", "current-2.md", "current-3.md", "current-4.md"]
            for index, name in enumerate(names):
                add_document(db, name, "Orchid orchid orchid " + chr(97 + index) * 80)
            case = {"id": "case-1", "question": "orchid", "topic": "synthetic",
                    "expected_file": "old.pdf", "expected_phrase": "orchid"}
            base = Retriever(db)
            result = measure_case(base, ZimLibrary(), case, {"old.pdf"}, ())
            self.assertEqual(result["shortlist"], names[:5])

            for variant, excluded in ((BASELINE, set()), (FLAGS, {"old.pdf"}),
                                      (FLAGS_HHS, {"old.pdf", HHS_2003})):
                with self.subTest(variant=variant):
                    ordinary = Retriever(db, excluded_filenames=excluded).retrieve(case["question"])
                    selected = result["variants"][variant]["passages"]
                    self.assertEqual([row["file"] for row in selected], [item.file for item in ordinary])
                    self.assertNotIn("current-4.md", [row["file"] for row in selected])

        metrics = summarize([result])
        self.assertEqual(metrics["only_flagged_support_ids"], ["case-1"])
        self.assertEqual(metrics["variants"][FLAGS]["lost_hit_ids"], ["case-1"])
        self.assertEqual(metrics["variants"][BASELINE]["hhs_exposure"]["questions"], 1)
        self.assertEqual(metrics["variants"][FLAGS_HHS]["hhs_exposure"]["questions"], 0)
