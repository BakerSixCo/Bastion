import logging
import os
from pathlib import Path
import unittest

import simulate


@unittest.skipUnless(os.environ.get("BASTION_MESHTASTICATOR"), "set BASTION_MESHTASTICATOR")
class SimulatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        logging.disable(logging.CRITICAL)
        cls.run_trial = staticmethod(simulate.load_simulator(Path(os.environ["BASTION_MESHTASTICATOR"])))

    def test_default_limit_is_three_forwards(self):
        for preset in simulate.PRESETS:
            with self.subTest(preset=preset):
                at_limit = self.run_trial(simulate.Point(preset, 5, 4, 3, 4, 4), 24000, None)
                self.assertTrue(at_limit["query_delivered"])
                self.assertTrue(any(t is not None for t in at_limit["arrivals_ms"]))
                beyond = self.run_trial(simulate.Point(preset, 10, 5, 3, 4, 4), 24000, None)
                self.assertFalse(beyond["query_delivered"])
                self.assertEqual(beyond["arrivals_ms"], [None] * 4)
                self.assertEqual(beyond["answer_airtime_ms"], 0)
                raised = self.run_trial(simulate.Point(preset, 10, 5, 4, 4, 4), 24000, None)
                self.assertTrue(raised["query_delivered"])
                self.assertTrue(any(t is not None for t in raised["arrivals_ms"]))

    def test_sensed_only_delivery_matches_native_pipe(self):
        for preset in simulate.PRESETS:
            for nodes, links, limit, gap, parts in [(5, 1, 3, 2, 1), (10, 4, 3, 4, 3),
                                                   (20, 5, 3, 4, 4), (30, 6, 5, 8, 4)]:
                point = simulate.Point(preset, nodes, links, limit, gap, parts)
                for seed in (24000, 24004, 24017):
                    self.assertEqual(self.run_trial(point, seed),
                                     self.run_trial(point, seed, native_pipe=True))

    def test_seed_repeats_after_intervening_preset(self):
        first = simulate.Point("LongFast", 20, 3, 3, 4, 4)
        second = simulate.Point("MediumFast", 20, 3, 3, 4, 4)
        result = self.run_trial(first, 24007)
        self.run_trial(second, 24007)
        self.assertEqual(self.run_trial(first, 24007), result)
        self.assertGreater(self.run_trial(first, 24007, 30_000)["offered_chat"], 0)
        self.assertNotEqual(self.run_trial(first, 24008), result)

    def test_gap_cooldown_and_serial_queue(self):
        from simpy import Environment

        env = Environment()
        sends = []
        responder = simulate.Responder(env, 4, 8000,
                                       lambda sender, part: sends.append((env.now, sender, part)))
        self.assertTrue(responder.offer(0))
        env.run(until=19_999)
        self.assertFalse(responder.offer(0))
        env.run(until=20_000)
        self.assertTrue(responder.offer(0))
        env.run(until=49_000)
        self.assertEqual(sends, [(0, 0, 1), (8000, 0, 2), (16000, 0, 3), (24000, 0, 4),
                                 (24000, 0, 1), (32000, 0, 2), (40000, 0, 3), (48000, 0, 4)])

    def test_default_app_gap(self):
        from simpy import Environment

        env = Environment()
        sends = []
        responder = simulate.Responder(env, 4, 4000,
                                       lambda _sender, part: sends.append((env.now, part)))
        responder.offer(0)
        env.run(until=13_000)
        self.assertEqual(sends, [(0, 1), (4000, 2), (8000, 3), (12000, 4)])
        self.assertEqual(simulate.PART_BYTES, 200)


class UtilityTests(unittest.TestCase):
    def test_airtime_union(self):
        self.assertEqual(simulate.union_airtime([(10, 30), (5, 12), (6, 7), (32, 36)]), 29)

    def test_point_count(self):
        points = list(simulate.points())
        self.assertEqual(len(set(points)), 672)
        self.assertTrue(all(point.nodes > point.hops for point in points))

    def test_path_length_checks_for_shortcuts(self):
        adjacency = {0: {1}, 1: {0, 2}, 2: {1}}
        self.assertEqual(simulate.shortest_path(adjacency, 0, 2), 2)
        adjacency[0].add(2)
        self.assertEqual(simulate.shortest_path(adjacency, 0, 2), 1)


if __name__ == "__main__":
    unittest.main()
