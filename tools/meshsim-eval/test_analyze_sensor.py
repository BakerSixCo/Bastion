"""Exercise simulated radio pairing, separate planning gates, and coverage."""

import csv
import json
import tempfile
import unittest
from pathlib import Path

from analyze_sensor import (
    FIRST_SEED, Scenario, check_trial, grid, pair_alerts, pair_answers, planning_rows, read_cells,
    screen, summarize_cells, write_outputs,
)


def trial(scenario, seed):
    answering = scenario.mode != "alerts-only"
    return {
        **scenario._asdict(),
        "evidence": "simulated radio",
        "seed": seed,
        "query_ms": 500,
        "alert_delays_ms": [1000] * scenario.offered_alerts(),
        "answer_arrivals_ms": [2000, 6000, 10000, 14000] if answering else [None] * 4,
        "parts_offered": 4 if answering else 0,
        "airtime_ms": 7_000,
        "answer_airtime_ms": 1_500 if answering else 0,
        "alert_airtime_ms": 2_000 if scenario.rate_per_min else 0,
        "busy_fraction": 0.09,
        "held_ms": 2_000 if scenario.mode == "paced" else 0,
    }


class SensorTest(unittest.TestCase):
    def test_matches_gained_and_lost_alerts_with_median_and_p95(self):
        control = {1: {"alert_delays_ms": [500, 900, None, None, 600]}}
        active = {1: {"alert_delays_ms": [800, None, 1000, None, 200]}}
        result = pair_alerts(control, active)
        self.assertEqual(result["alert_delivery_delta"], 0)
        self.assertEqual(result["alert_delivered_control_only"], 1)
        self.assertEqual(result["alert_delivered_with_answer_only"], 1)
        self.assertEqual(result["alert_delivered_both"], 2)
        self.assertEqual(result["alert_delivered_neither"], 1)
        self.assertEqual(result["matched_alert_delay_delta_median_ms"], -50)
        self.assertAlmostEqual(result["matched_alert_delay_delta_p95_ms"], 265)

    def test_answer_pairs_are_seed_matched(self):
        control = {1: {"answer_arrivals_ms": [10] * 4}, 2: {"answer_arrivals_ms": [None] * 4}}
        active = {1: {"answer_arrivals_ms": [None] * 4}, 2: {"answer_arrivals_ms": [10] * 4}}
        result = pair_answers(control, active)
        self.assertEqual(result["complete_gain_vs_card_only"], 1)
        self.assertEqual(result["complete_loss_vs_card_only"], 1)
        self.assertEqual(result["complete_delta_vs_card_only"], 0)

    def test_planning_gates_are_independent_and_inclusive(self):
        self.assertTrue(screen(0.95, 10_000, -0.05)["meets_screen"])
        for args, field in (
            ((0.949, 10_000, -0.05), "gate_alert_delivery"),
            ((0.95, 10_001, -0.05), "gate_alert_p95"),
            ((0.95, 10_000, -0.051), "gate_answer_drop"),
            ((0.95, None, -0.05), "gate_alert_p95"),
        ):
            result = screen(*args)
            self.assertFalse(result[field])
            self.assertFalse(result["meets_screen"])
            self.assertEqual(sum(result.values()), 2)

    def test_invalid_controls_and_sensor_counts(self):
        scenario = Scenario("LongFast", 4, 0.5, "alerts-only")
        row = trial(scenario, FIRST_SEED)
        with self.assertRaisesRegex(ValueError, "4 positional alert entries"):
            check_trial(scenario, {**row, "alert_delays_ms": [None]})
        with self.assertRaisesRegex(ValueError, "Alerts-only control"):
            check_trial(scenario, {**row, "parts_offered": 1})

    def test_grid_exports_and_query_invariance(self):
        def write_grid(path, change=False):
            with path.open("w", encoding="utf-8") as stream:
                for scenario in grid():
                    row = trial(scenario, FIRST_SEED)
                    if change and scenario == Scenario("LongFast", 4, 2, "paced"):
                        row["query_ms"] += 1
                    stream.write(json.dumps(row) + "\n")

        self.assertEqual(len(grid()), 80)
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            path = directory / "trials.jsonl"
            write_grid(path)
            with self.assertRaisesRegex(ValueError, "80 points"):
                read_cells([path], repetitions=2)
            cells = read_cells([path], repetitions=1)
            screen_rows = planning_rows(summarize_cells(cells))
            self.assertEqual(len(screen_rows), 48)
            self.assertTrue(all(row["meets_screen"] for row in screen_rows))
            write_outputs(cells, directory)
            for name, count in (("points.csv", 80), ("planning.csv", 48)):
                with (directory / name).open(encoding="utf-8", newline="") as stream:
                    rows = list(csv.DictReader(stream))
                self.assertEqual(len(rows), count)
                self.assertTrue(all(row["evidence"] == "simulated radio" for row in rows))
            markdown = (directory / "tables.md").read_text(encoding="utf-8")
            self.assertIn("24 for ordinary overlap and 24 for paced replies", markdown)
            self.assertIn("192 alerts", markdown)
            write_grid(path, change=True)
            with self.assertRaisesRegex(ValueError, "Query timing or receipt changed"):
                read_cells([path], repetitions=1)


if __name__ == "__main__":
    unittest.main()
