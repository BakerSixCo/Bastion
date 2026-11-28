import logging
import os
from pathlib import Path
import unittest

import simulate
import simulate_load as study


class WorkloadTests(unittest.TestCase):
    def test_feasible_grid(self):
        points = list(study.scenarios())
        self.assertEqual(len(set(points)), 288)
        self.assertEqual(sum(point.study == "cost" for point in points), 16)
        self.assertEqual(sum(point.study == "wait" for point in points), 264)
        self.assertEqual(sum(point.study == "burst" for point in points), 8)
        self.assertTrue(all(point.hops < point.nodes for point in points))

    def test_chat_repeats_and_uses_distinct_peers(self):
        p = study.Scenario("cost", "LongFast", 10, 3, "busy")
        events = study.schedule_chat(p, 27000, 200_000)
        self.assertTrue(events)
        self.assertEqual(events, study.schedule_chat(p, 27000, 200_000))
        self.assertNotEqual(events, study.schedule_chat(p, 27001, 200_000))
        for at, sender, recipient in events:
            self.assertTrue(0 < at < 200_000)
            self.assertNotIn(sender, (0, 3, recipient))
            self.assertNotIn(recipient, (0, 3))

    def test_staggered_burst_timing(self):
        a = study.Scenario("burst", "LongFast", 20, 2, "busy", askers=4)
        times, duration, drain = study.schedule_asks(a)
        self.assertEqual(len(times), 92)
        self.assertEqual(len({sender for _, sender in times}), 4)
        self.assertEqual((duration, drain), (120_000, 0))


@unittest.skipUnless(os.environ.get("BASTION_MESHTASTICATOR"), "set BASTION_MESHTASTICATOR")
class SimulatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        logging.disable(logging.CRITICAL)
        cls.build = staticmethod(simulate.load_simulator(
            Path(os.environ["BASTION_MESHTASTICATOR"]), builder=True))

    def test_queue_full_starts_separate_sender_cooldown(self):
        from simpy import Environment

        env = Environment()
        sent = []

        def send(sender, size):
            sent.append((env.now, sender, size))
            return len(sent)

        q = study.ResponderQueue(env, 20_000, study.FORMS["card"], send)
        q.offer(study.Answer(0, 0))
        env.run(until=1)
        for sender in range(1, 5):
            q.offer(study.Answer(sender, 1))
        self.assertEqual((q.accepted, q.queue_rejected), (4, 1))
        env.run(until=20_000)
        q.offer(study.Answer(4, env.now))
        self.assertEqual(q.cooldown_rejected, 1)
        env.run(until=20_001)
        q.offer(study.Answer(4, env.now))
        self.assertEqual(q.accepted, 5)
        self.assertEqual(sent[:5], [(0, 0, 200), (4000, 0, 200), (8000, 0, 200),
                                    (12000, 0, 200), (12000, 1, 200)])

    def test_cost_off_keeps_offered_questions_and_chat(self):
        p = study.Scenario("cost", "MediumFast", 5, 3, "busy")
        pair = study.evaluate(self.build, p, 27000)
        self.assertEqual(pair["off"]["asks"], pair["on"]["asks"])
        self.assertEqual(len(pair["off"]["chat_delays_s"]), len(pair["on"]["chat_delays_s"]))
        self.assertGreater(len(pair["on"]["chat_delays_s"]), 0)
        self.assertEqual(pair["off"]["answer_mesh_s"], 0)
        self.assertGreater(pair["on"]["answer_mesh_s"], 0)

    def test_single_menu_delivery_is_complete(self):
        p = study.Scenario("wait", "MediumFast", 5, 1, "light", form="menu")
        result = study.run_trial(self.build, p, 27000)
        self.assertTrue(result["query_delivered"])
        self.assertEqual(result["received_parts"], result["parts"])
        self.assertEqual(result["last_seen_s"], result["complete_s"])
        self.assertGreater(result["complete_s"], 0)


if __name__ == "__main__":
    unittest.main()
