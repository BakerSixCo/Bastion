"""Check paired delivery, conditional waits, burst accounting, and full output."""

import csv
import json
import tempfile
import unittest
from pathlib import Path

from analyze_load import (
    DIMENSIONS,
    check_burst,
    check_cost,
    check_wait,
    expected_points,
    read_rows,
    summarize,
    summarize_burst,
    summarize_cost,
    summarize_wait,
    write_outputs,
)


def cost_arm(chat, active):
    return {
        "chat_delays_s": chat,
        "busy_fraction": 0.5 if active else 0.3,
        "responder_duty": 0.01 if active else 0,
        "answer_origin_s": 1.8 if active else 0,
        "answer_mesh_s": 6.0 if active else 0,
        "answers_started": 2 if active else 0,
        "asks": 3,
        "queries_received": 2,
        "completed": 1 if active else 0,
    }


def wait_row(parts, count, query, last, complete):
    return {
        "parts": parts,
        "received_parts": count,
        "query_delivered": query,
        "last_seen_s": last,
        "complete_s": complete,
    }


def burst_row():
    return {
        "asks": 10,
        "queries_received": 9,
        "accepted": 7,
        "cooldown_rejected": 0,
        "queue_rejected": 2,
        "answers_started": 6,
        "completed": 4,
        "busy_fraction": 0.5,
        "responder_duty": 0.1,
        "answer_origin_s": 18.0,
        "answer_mesh_s": 36.0,
    }


def sample(study, point, seed):
    row = {"study": study, "seed": seed, **dict(zip(DIMENSIONS[study], point))}
    if study == "cost":
        row.update(off=cost_arm([1.0, None], False), on=cost_arm([1.1, None], True))
    elif study == "wait":
        row.update(wait_row(1, 1, True, 2.0, 2.0))
    else:
        row.update(burst_row())
    return row


class StudyTest(unittest.TestCase):
    def test_cost_distinguishes_marginal_and_paired_delivery(self):
        row = {"off": cost_arm([1, 2, None, None], False),
               "on": cost_arm([3, None, 5, None], True)}
        check_cost(row)
        result = summarize_cost([row])
        self.assertEqual(result["off_chat_offered"], 4)
        self.assertEqual(result["chat_p_delivery_delta"], 0)
        self.assertEqual(result["chat_delay_median_s_delta"], 2.5)
        self.assertEqual(result["paired_chat_delay_delta_median_s"], 2)
        for kind in ("both", "off_only", "on_only", "neither"):
            self.assertEqual(result[f"paired_chat_delivered_{kind}"], 1)
        self.assertAlmostEqual(result["on_mean_busy_fraction"], 0.5)
        self.assertAlmostEqual(result["on_answer_origin_s_per_start"], 0.9)
        self.assertAlmostEqual(result["on_answer_mesh_s_per_start"], 3.0)

    def test_cost_rejects_unequal_offered_schedule_lengths(self):
        with self.assertRaisesRegex(ValueError, "same paired offered chat"):
            check_cost({"off": cost_arm([1.0], False), "on": cost_arm([], True)})

    def test_wait_excludes_missing_replies_from_quantiles(self):
        rows = [
            wait_row(4, 0, False, None, None),
            wait_row(4, 0, True, None, None),
            wait_row(4, 1, True, 5.0, None),
            wait_row(4, 4, True, 15.0, 15.0),
        ]
        for row in rows:
            check_wait(row)
        result = summarize_wait(rows)
        self.assertEqual(result["p_complete"], 0.25)
        self.assertAlmostEqual(result["p_complete_given_query"], 1 / 3)
        self.assertEqual(result["last_seen_median_s"], 10)
        self.assertAlmostEqual(result["last_seen_p95_s"], 14.5)
        self.assertEqual(result["complete_p95_s"], 15)

    def test_wait_rejects_impossible_outcome(self):
        with self.assertRaisesRegex(ValueError, "inconsistent"):
            check_wait(wait_row(4, 3, True, 5.0, 5.0))

    def test_burst_reports_mean_and_peak_and_checks_flow(self):
        row = {"cooldown_s": 20, **burst_row()}
        alternative = {**row, "busy_fraction": 0.7, "accepted": 6, "cooldown_rejected": 1}
        for item in (row, alternative):
            check_burst(item)
        result = summarize_burst([row, alternative])
        self.assertAlmostEqual(result["mean_busy_fraction"], 0.6)
        self.assertAlmostEqual(result["max_busy_fraction"], 0.7)
        self.assertAlmostEqual(result["mean_cooldown_rejected"], 0.5)
        with self.assertRaisesRegex(ValueError, "accepted or rejected once"):
            check_burst({**row, "accepted": 5})


class GridTest(unittest.TestCase):
    def test_expected_grid_and_no_impossible_five_node_points(self):
        grid = expected_points()
        self.assertEqual({study: len(points) for study, points in grid.items()},
                         {"cost": 16, "wait": 264, "burst": 8})
        self.assertNotIn(("LongFast", 5, 5, 4, "light", "card"), grid["wait"])
        self.assertIn(("LongFast", 10, 6, 5, "busy", "nav"), grid["wait"])

    def test_seed_checks_and_csv_output(self):
        grid = expected_points()
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            path = root / "runs.jsonl"
            with path.open("w", encoding="utf-8") as stream:
                for study, points in grid.items():
                    for point in points:
                        stream.write(json.dumps(sample(study, point, 1)) + "\n")
            with self.assertRaisesRegex(ValueError, "288 points"):
                read_rows([path], min_runs=2)
            with self.assertRaisesRegex(ValueError, "repeated seed"):
                read_rows([path, path], min_runs=1)
            write_outputs(summarize(read_rows([path], min_runs=1)), root)
            for study, points in grid.items():
                with (root / f"{study}.csv").open(encoding="utf-8", newline="") as stream:
                    rows = list(csv.DictReader(stream))
                self.assertEqual(len(rows), len(points))
                self.assertTrue(all(row["evidence"] == "simulated radio" for row in rows))
            markdown = (root / "tables.md").read_text(encoding="utf-8")
            self.assertIn("| 6 | 5 | 100.0% · 2.00/2.00", markdown)


if __name__ == "__main__":
    unittest.main()
