"""Test outcome accounting and the simulated radio sweep dimensions."""

import csv
import json
import tempfile
import unittest
from pathlib import Path

from analyze import Point, Totals, expected_points, summarize, wilson_95, write_outputs


POINT = Point("LongFast", 10, 4, 3, 4, 4)


def sample(point, seed, query_time, arrivals):
    return {
        **point._asdict(),
        "seed": seed,
        "query_delivered": query_time is not None,
        "ask_to_responder_ms": query_time,
        "arrivals_ms": arrivals,
        "utilization": 0.125,
        "airtime_ms": 500.0,
        "answer_airtime_ms": 250.0,
        "answer_origin_airtime_ms": 100.0,
        "collisions": 2,
        "sensed": 7,
        "offered_chat": 5,
    }


class OutcomesTest(unittest.TestCase):
    def test_partial_is_distinct_from_zero_and_reordering_uses_received_parts(self):
        totals = Totals()
        totals.add(POINT, sample(POINT, 1, None, [None] * 4))
        totals.add(POINT, sample(POINT, 2, 5, [None] * 4))
        totals.add(POINT, sample(POINT, 3, 10, [30, 40, None, 35]))
        totals.add(POINT, sample(POINT, 4, 10, [20, 20, 50, 60]))
        totals.add(POINT, sample(POINT, 5, 10, [None, 10, None, None]))

        result = totals.summarize(POINT)
        self.assertEqual((result["none"], result["incomplete"], result["complete"]), (2, 2, 1))
        self.assertAlmostEqual(result["p_incomplete"], 2 / 5)
        self.assertAlmostEqual(result["p_any_missing"], 4 / 5)
        self.assertAlmostEqual(result["p_incomplete_given_query"], 2 / 4)
        self.assertAlmostEqual(result["p_incomplete_given_any"], 2 / 3)
        self.assertAlmostEqual(result["p_out_of_order"], 1 / 5)
        self.assertAlmostEqual(result["p_out_of_order_given_two_or_more"], 1 / 2)
        self.assertAlmostEqual(result["p_part_2"], 3 / 5)
        self.assertEqual(result["median_last_any_ms"], 40)
        self.assertEqual(result["median_complete_ms"], 60)
        self.assertEqual(result["mean_channel_utilization"], 0.125)
        self.assertEqual(result["mean_collision_rx_events"], 2)
        self.assertAlmostEqual(result["collision_fraction_of_sensed"], 2 / 7)

    def test_empty_report_has_undefined_conditional_outcomes_and_latencies(self):
        totals = Totals()
        point = POINT._replace(parts=1)
        totals.add(point, sample(point, 1, None, [None]))
        result = totals.summarize(point)
        self.assertEqual(result["p_none"], 1)
        self.assertEqual(result["p_incomplete"], 0)
        self.assertIsNone(result["p_incomplete_given_query"])
        self.assertIsNone(result["p_incomplete_given_any"])
        self.assertIsNone(result["p_out_of_order_given_two_or_more"])
        self.assertIsNone(result["median_last_any_ms"])
        self.assertIsNone(result["p95_complete_ms"])
        self.assertIsNone(result["p_part_2"])

    def test_wilson_bounds_at_0_and_100_percent(self):
        low, high = wilson_95(0, 200)
        self.assertAlmostEqual(low, 0.0)
        self.assertAlmostEqual(high, 0.0188453)
        low, high = wilson_95(200, 200)
        self.assertAlmostEqual(low, 0.9811547)
        self.assertAlmostEqual(high, 1.0)

    def test_rejects_duplicate_seed_and_early_arrival(self):
        totals = Totals()
        valid = sample(POINT, 1, 5, [6, None, None, None])
        totals.add(POINT, valid)
        with self.assertRaisesRegex(ValueError, "repeated seed"):
            totals.add(POINT, valid)
        with self.assertRaisesRegex(ValueError, "valid time"):
            totals.add(POINT, sample(POINT, 2, 5, [4, None, None, None]))


class SweepTest(unittest.TestCase):
    def test_default_and_extended_grid(self):
        points = expected_points()
        self.assertEqual(len(points), 672)
        self.assertEqual(sum(point.hop_limit == 3 for point in points), 528)
        self.assertIn(Point("MediumFast", 30, 6, 5, 8, 4), points)
        self.assertNotIn(Point("LongFast", 5, 5, 3, 2, 1), points)
        self.assertNotIn(Point("LongFast", 5, 6, 5, 2, 1), points)

    def test_summarize_rejects_missing_points(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.jsonl"
            path.write_text(json.dumps(sample(POINT, 1, None, [None] * 4)), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "671 points"):
                summarize(path, min_runs=1)

    def test_summarize_accepts_complete_grid(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.jsonl"
            second = Path(directory) / "second.jsonl"
            with path.open("w", encoding="utf-8") as first_stream, second.open("w", encoding="utf-8") as second_stream:
                streams = (first_stream, second_stream)
                for index, point in enumerate(sorted(expected_points())):
                    streams[index % len(streams)].write(
                        json.dumps(sample(point, 1, None, [None] * point.parts)) + "\n"
                    )
            summaries = summarize(path, 1, second)
            self.assertEqual(len(summaries), 672)
            self.assertEqual(summaries[POINT]["evidence"], "simulated radio")

            csv_path = path.with_suffix(".csv")
            markdown_path = path.with_suffix(".md")
            write_outputs(summaries, csv_path, markdown_path)
            with csv_path.open(encoding="utf-8", newline="") as stream:
                entries = list(csv.DictReader(stream))
            self.assertEqual(len(entries), 672)
            self.assertTrue(all(entry["evidence"] == "simulated radio" for entry in entries))
            markdown = markdown_path.read_text(encoding="utf-8")
            self.assertIn("| 5 | 4 | N/A | 0.0% / 0.0% / 100.0% |", markdown)
            self.assertIn("| MediumFast | 4 | 8 | 0.0% | 0.0% | 100.0% |", markdown)


if __name__ == "__main__":
    unittest.main()
