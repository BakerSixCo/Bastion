import unittest
from unittest.mock import patch

from cap_study import CAPS, cap_name, measure_case, summarize


class CapStudyTest(unittest.TestCase):
    def test_counts_cut_rows_by_import_cohort_and_compares_filename_sets(self):
        def result(rows, newest_rows, top3):
            return {"rows": rows, "newest_rows": newest_rows, "top3": top3,
                    "library_ms": 1, "retrieval_ms": 2}

        cases = [
            {"zim_ms": 0, "caps": {
                "5000": result(5000, 0, ["a", "b"]),
                "10000": result(10000, 2000, ["b", "a"]),
                "20000": result(12000, 4000, ["b", "c"]),
                "unlimited": result(12000, 4000, ["b", "c"]),
            }},
            {"zim_ms": 0, "caps": {cap_name(cap): result(20, 5, ["d"]) for cap in CAPS}},
        ]
        summary = summarize(cases)
        self.assertEqual(summary["over_5000"], 1)
        self.assertEqual(summary["caps"]["5000"]["newest_quartile_matched"], 4000)
        self.assertEqual(summary["caps"]["5000"]["newest_quartile_cut"], 4000)
        self.assertEqual(summary["caps"]["5000"]["earlier_quartiles_cut"], 3000)
        self.assertEqual(summary["caps"]["10000"]["changed_top3_ordered"], 1)
        self.assertEqual(summary["caps"]["10000"]["changed_top3_set"], 0)
        self.assertEqual(summary["caps"]["unlimited"]["changed_top3_set"], 1)
        self.assertEqual(summary["caps"]["unlimited"]["rows"]["sum"], 12020)

    @patch("cap_study.QueryZims")
    @patch("cap_study.TimedRetriever")
    @patch("cap_study.matching_docs")
    def test_run_caps_rotate_and_deduplicate_top_three(self, docs, retriever_type, zims):
        docs.return_value = [1] * 5000 + [2] * 20

        class Passage:
            def __init__(self, file):
                self.file = file

        retriever = retriever_type.return_value
        retriever.retrieve.return_value = [Passage(file) for file in ("a", "a", "b", "c", "d")]
        result = measure_case(object(), object(), {"id": "test", "question": "over target"}, {2}, 1)
        self.assertEqual([call.kwargs["candidate_cap"] for call in retriever_type.call_args_list],
                         [10000, 20000, None, 5000])
        self.assertEqual(result["caps"]["5000"]["newest_rows"], 0)
        self.assertEqual(result["caps"]["10000"]["newest_rows"], 20)
        self.assertEqual(result["caps"]["10000"]["top3"], ["a", "b", "c"])
        zims.assert_called_once()
