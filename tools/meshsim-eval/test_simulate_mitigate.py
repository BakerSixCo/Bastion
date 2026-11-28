import logging
import os
from pathlib import Path
import unittest

import simulate
import simulate_mitigate as study
from validate_sim import experiment


class CandidateTests(unittest.TestCase):
    def test_grid_and_frame_sizes(self):
        self.assertEqual(len(study.CANDIDATES), 16)
        self.assertEqual(len({c.name for c in study.CANDIDATES}), 16)
        self.assertEqual({c.gap_s for c in study.CANDIDATES if c.gap_s}, {4, 8, 16, 30, 60})
        self.assertTrue(all(size <= 200 for candidate in study.CANDIDATES for size in candidate.frame_sizes))


@unittest.skipUnless(os.environ.get("BASTION_MESHTASTICATOR"), "set BASTION_MESHTASTICATOR")
class PacingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        logging.disable(logging.CRITICAL)
        simulate.load_simulator(Path(os.environ["BASTION_MESHTASTICATOR"]))

    def test_fixed_gap_and_partial_echo_timeout(self):
        from simpy import Environment

        env = Environment()
        sent = []
        echoes = {}
        offers = study.Offers()

        def send(size):
            sent.append((env.now, size))
            return len(sent)

        candidate = study.Candidate("fixed", (200,) * 4, 60)
        env.process(study.send_parts(env, candidate, send, echoes, offers))
        env.run()
        self.assertEqual(sent, [(0, 200), (60_000, 200), (120_000, 200), (180_000, 200)])
        self.assertEqual(offers.echo_timeouts, 0)

        env = Environment()
        sent.clear()
        offers = study.Offers()
        candidate = study.Candidate("echo", (200,) * 4, echo=True)

        def first_echo():
            yield env.timeout(9100)
            echoes[1].succeed()

        env.process(study.send_parts(env, candidate, send, echoes, offers))
        env.process(first_echo())
        env.run()
        self.assertEqual(sent, [(0, 200), (9100, 200)])
        self.assertEqual(offers.echo_timeouts, 1)

    def test_same_first_query_before_different_replies(self):
        with experiment("unit-fixes"):
            build = simulate.make_engine(builder=True)
            baseline = study.Candidate("base", (200,) * 4, 4)
            one = study.Candidate("small", (80,))
            a = study.run_trial(build, simulate.Point("LongFast", 5, 3, 3, 4, 4), baseline, 24000)
            b = study.run_trial(build, simulate.Point("LongFast", 5, 3, 3, 0, 1), one, 24000)
        self.assertTrue(a["query_delivered"])
        self.assertEqual(a["ask_to_responder_ms"], b["ask_to_responder_ms"])
        self.assertEqual(a["parts_offered"], 4)
        self.assertEqual(b["parts_offered"], 1)
        self.assertGreater(a["answer_airtime_ms"], b["answer_airtime_ms"])


if __name__ == "__main__":
    unittest.main()
