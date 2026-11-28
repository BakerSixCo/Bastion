import logging
import os
from pathlib import Path
import unittest

import simulate
import simulate_sensor as study
from validate_sim import experiment


class ScheduleTests(unittest.TestCase):
    def test_grid_and_alert_counts(self):
        cases = set(study.cases())
        self.assertEqual(len(cases), 80)
        for rate, rounds in [(0, 0), (0.5, 1), (2.0, 4), (6.0, 12)]:
            offers = study.schedule_alerts(16, rate, 24000)
            self.assertEqual(len(offers), rounds * 16)
            self.assertEqual(sorted(offers), offers)
            self.assertTrue(all(10_000 <= t < 125_000 for t, _ in offers))
            self.assertEqual(offers, study.schedule_alerts(16, rate, 24000))


@unittest.skipUnless(os.environ.get("BASTION_MESHTASTICATOR"), "set BASTION_MESHTASTICATOR")
class SimulationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        logging.disable(logging.CRITICAL)
        simulate.load_simulator(Path(os.environ["BASTION_MESHTASTICATOR"]))

    def test_decoded_alert_extends_unqueued_answer_guard(self):
        from simpy import Environment

        env = Environment()
        last = [float("-inf")]
        times = []
        answer = study.Answer()

        def send():
            times.append(env.now)
            return len(times)

        def alerts():
            yield env.timeout(1000)
            last[0] = env.now
            yield env.timeout(4000)
            last[0] = env.now

        env.process(alerts())
        env.process(study.offer_answer(env, "paced", lambda: last[0], send, answer, 120_000))
        env.run()
        self.assertEqual(times, [0, 13_000, 17_000, 21_000])
        self.assertEqual(answer.held_ms, 9000)

    def test_controls_keep_query_and_offered_alerts_paired(self):
        with experiment("unit-fixes"):
            build = simulate.make_engine(builder=True, topology_factory=study.topology)
            rows = [study.run_trial(build, study.ScenarioPoint("MediumFast", 1, 0.5, mode), 24000)
                    for mode in study.OVERLAP_MODES]
            card = study.run_trial(build, study.ScenarioPoint("MediumFast", 1, 0, "card-only"), 24000)
        self.assertIsNotNone(rows[0]["query_ms"])
        self.assertEqual(len({row["query_ms"] for row in rows}), 1)
        self.assertTrue(all(len(row["alert_delays_ms"]) == 1 for row in rows))
        self.assertEqual(rows[0]["answer_arrivals_ms"], [None] * 4)
        self.assertEqual(rows[0]["answer_airtime_ms"], 0)
        self.assertEqual(card["alert_delays_ms"], [])
        self.assertGreater(rows[1]["answer_airtime_ms"], 0)


if __name__ == "__main__":
    unittest.main()
