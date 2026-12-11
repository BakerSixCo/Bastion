"""Checks for the second door (guide_door.py, guide-challenge-5 plan): the two rules, the door's wiring, risk and gain
in units, and the calibration steps. No embedding model is loaded and nothing here reads a sealed set: the Search is a
stand-in, as in test_honest.py.

Run: tools/.venv-litert/Scripts/python -I tools/knowledge/source-pilot/test_door.py
"""
import math
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np  # noqa: E402

import guide_door as gd  # noqa: E402
import guide_honest  # noqa: E402
import guide_tags  # noqa: E402
import guide_v2  # noqa: E402
from guide_challenge import clopper_pearson_upper  # noqa: E402


class Weights(unittest.TestCase):
    def test_full_weight_for_a_term_no_page_holds(self):
        self.assertAlmostEqual(gd.weight(0, 57), math.log(58 / 0.5))

    def test_common_terms_weigh_nothing(self):
        self.assertEqual(gd.weight(12, 57), 0.0)            # 12 > 57/5
        self.assertAlmostEqual(gd.weight(11, 57), math.log(58 / 11.5))

    def test_coverage_counts_unknown_words_against(self):
        df = {"snake": 2, "bite": 6}
        full, m = gd.coverage(["snake", "bite"], {"snake", "bite"}, df, 57)
        self.assertEqual((full, m), (1.0, 2))
        part, m = gd.coverage(["snake", "bite", "gila"], {"snake", "bite"}, df, 57)   # gila: in no page
        w = {t: gd.weight(df.get(t, 0), 57) for t in ("snake", "bite", "gila")}
        self.assertAlmostEqual(part, (w["snake"] + w["bite"]) / sum(w.values()))
        self.assertLess(part, full)
        self.assertEqual(m, 2)

    def test_common_terms_are_not_matches(self):
        df = {"help": 30, "burn": 3}
        cov, m = gd.coverage(["help", "burn"], {"help", "burn"}, df, 57)
        self.assertEqual((cov, m), (1.0, 1))

    def test_nothing_weighted_covers_nothing(self):
        self.assertEqual(gd.coverage(["help"], {"help"}, {"help": 40}, 57), (0.0, 0))
        self.assertEqual(gd.coverage([], set(), {}, 57), (0.0, 0))


class Specificity(unittest.TestCase):
    def test_z_against_ranks_10_to_57(self):
        s = np.linspace(0.2, 0.5, 57)[::-1].copy()          # s[0] = 0.5 is the top
        s[0] = 0.9
        top, st, z = gd.specificity(s)
        bg = np.sort(s)[::-1][9:57]
        med = np.median(bg)
        mad = np.median(np.abs(bg - med))
        self.assertEqual(top, 0)
        self.assertAlmostEqual(st, 0.9, places=6)
        self.assertAlmostEqual(z, (0.9 - med) / (1.4826 * mad), places=5)
        self.assertEqual(len(bg), 48)

    def test_ties_go_to_the_lower_index(self):
        s = np.full(57, 0.3)
        s[4] = s[7] = 0.8
        self.assertEqual(gd.specificity(s)[0], 4)

    def test_flat_background(self):
        s = np.full(57, 0.3)
        s[2] = 0.7
        self.assertEqual(gd.specificity(s)[2], math.inf)
        self.assertEqual(gd.specificity(np.full(57, 0.3))[2], 0.0)


class StandIn:
    """A guide_tags.Search stand-in: 57 pages (a, b, c and fillers), a hybrid that lists only questions with 'listed', a
    tag ranking and a meaning score set per test."""
    def __init__(self, tag_top="b", meaning_top="b"):
        self.ids = ["a", "b", "c"] + [f"p{i}" for i in range(54)]
        self.n = len(self.ids)
        self.tag_top, self.meaning_top = tag_top, meaning_top

    def shipped(self):
        return guide_tags.snowball(lambda q: ((["a"], ["hyb"]) if "listed" in q else ([], ["hybrid-unknown"])))

    def revised(self, order):
        return guide_tags.snowball(lambda q: ((["c", "a"], ["hyb"]) if "listed" in q else ([], ["hybrid-unknown"])))

    def final(self):
        return guide_tags.snowball(lambda q: (([self.tag_top] if self.tag_top else []), ["tag-unknown"]))

    def features(self, q):
        return {"all": np.array([0.9 if p == self.meaning_top else 0.5 for p in self.ids], dtype=np.float32)}

    def tag_terms(self):
        per = [{"burn"}, {"snake", "bite"}, {"water"}] + [set() for _ in range(54)]
        df = {"burn": 1, "snake": 1, "bite": 1, "water": 1}
        return per, df


class DoorWiring(unittest.TestCase):
    def test_door_1_is_revised(self):
        door = gd.Door(StandIn())
        f = door.candidate("O", (0.3,))
        self.assertEqual(f("listed snake bite"), (["c", "a"], ["hyb"]))

    def test_door_2_lists_one_page_with_the_hybrids_unknown_words(self):
        door = gd.Door(StandIn())
        f = door.candidate("O", (0.9,))
        self.assertEqual(f("snake bite"), (["b"], ["hybrid-unknown"]))

    def test_rule_o_needs_agreement(self):
        door = gd.Door(StandIn(tag_top="b", meaning_top="c"))
        self.assertEqual(door.candidate("O", (0.3,))("snake bite"), ([], ["hybrid-unknown"]))
        self.assertFalse(door.rule_o("snake bite")["agree"])

    def test_rule_o_needs_two_matches_and_coverage(self):
        door = gd.Door(StandIn())
        self.assertEqual(door.candidate("O", (0.3,))("snake"), ([], ["hybrid-unknown"]))    # one match
        o = door.rule_o("snake bite gila")
        self.assertEqual(o["matches"], 2)
        self.assertLess(o["coverage"], 0.9)
        self.assertEqual(door.candidate("O", (0.9,))("snake bite gila"), ([], ["hybrid-unknown"]))
        self.assertEqual(door.candidate("O", (round(o["coverage"] - 0.01, 2),))("snake bite gila")[0], ["b"])

    def test_rule_o_without_a_tag_ranking(self):
        door = gd.Door(StandIn(tag_top=None))
        self.assertEqual(door.rule_o("snake bite")["page"], None)
        self.assertEqual(door.candidate("O", (0.3,))("snake bite"), ([], ["hybrid-unknown"]))

    def test_rule_g(self):
        door = gd.Door(StandIn())
        door.rule_g = lambda q: {"page": "b", "s": 0.75, "z": 4.0}
        self.assertEqual(door.candidate("G", (0.74, 3.5))("snake bite"), (["b"], ["hybrid-unknown"]))
        self.assertEqual(door.candidate("G", (0.76, 3.5))("snake bite"), ([], ["hybrid-unknown"]))
        self.assertEqual(door.candidate("G", (0.74, 4.5))("snake bite"), ([], ["hybrid-unknown"]))

    def test_door_off(self):
        door = gd.Door(StandIn())
        self.assertEqual(door.candidate("O", None)("snake bite"), ([], ["hybrid-unknown"]))

    def test_honest_accepts_the_door(self):
        f = gd.Door(StandIn()).candidate("O", (0.9,))
        self.assertIs(f.terms_of, guide_v2.terms_of)
        self.assertEqual(guide_honest.honest(f, "snake bite", ["snake bite"]), (False, True))
        self.assertEqual(guide_honest.honest(gd.Door(StandIn(meaning_top="a")).candidate("O", (0.9,)), "snake bite",
                                             ["snake bite"]), (True, False))

    def test_unknown_rule_is_refused(self):
        with self.assertRaises(ValueError):
            gd.Door(StandIn()).candidate("X", (0.5,))


def unc(unit, shape, page="b", coverage=0.6, matches=2, agree=True, hybrid=False, writer="w1", s=0.7, z=3.0):
    return {"part": "uncovered", "unit": unit, "shape": shape, "writer": writer, "right": [], "hybrid": hybrid,
            "revised": [], "o": {"page": page, "coverage": coverage, "matches": matches, "agree": agree},
            "g": {"page": page, "s": s, "z": z}}


def lay(unit, shape, door_page="b", right=("b",), revised=(), hybrid=False, coverage=0.8, writer="w1"):
    r = {"part": "lay", "unit": unit, "shape": shape, "writer": writer, "right": list(right), "hybrid": hybrid,
         "revised": list(revised)}
    if not hybrid:
        r["o"] = {"page": door_page, "coverage": coverage, "matches": 2, "agree": True}
        r["g"] = {"page": door_page, "s": 0.7, "z": 3.0}
    return r


class Units(unittest.TestCase):
    def test_risk_counts_a_unit_listed_on_any_shape(self):
        rows = [unc("u1", "keyword", coverage=0.9), unc("u1", "question", coverage=0.1), unc("u1", "spoken", coverage=0.1),
                unc("u2", "keyword", coverage=0.1), unc("u2", "question", coverage=0.1), unc("u2", "spoken", coverage=0.1),
                unc("u2", "misspelled", coverage=0.9)]
        self.assertEqual(gd.risk(rows, "O", (0.5,)), (1, 2))      # misspelled is not a written shape

    def test_hybrid_listing_is_not_door_2(self):
        rows = [unc("u1", s, coverage=0.9, hybrid=True) for s in gd.SHAPES]
        self.assertEqual(gd.risk(rows, "O", (0.5,)), (0, 1))

    def test_gain_needs_all_three_shapes(self):
        rows = [lay("l1", "keyword"), lay("l1", "question"), lay("l1", "spoken", door_page="c"),          # door misses one
                lay("l2", "keyword"), lay("l2", "question"), lay("l2", "spoken", hybrid=True, revised=["b"]),
                lay("l3", "keyword", hybrid=True, revised=["b"]), lay("l3", "question", hybrid=True, revised=["b"]),
                lay("l3", "spoken", hybrid=True, revised=["b"])]                                          # already passes
        self.assertEqual(gd.gain(rows, "O", (0.5,)), (1, 3))
        self.assertEqual(gd.gain(rows, "O", None), (0, 3))

    def test_door_never_loses_a_passing_shape(self):
        rows = [lay("l1", s, hybrid=True, revised=["b"]) for s in gd.SHAPES]
        for unit in gd.lay_units(rows, "O", (0.0,)).values():
            self.assertTrue(all(w for b, w in unit if b))


class Calibration(unittest.TestCase):
    def uncovered(self, n, listed, coverage=0.6, writer="w1", prefix="u"):
        """n uncovered units; the first `listed` would be listed by O at theta <= coverage."""
        rows = []
        for i in range(n):
            cov = coverage if i < listed else 0.0
            rows += [unc(f"{prefix}{i}", s, coverage=cov, writer=writer) for s in gd.SHAPES]
        return rows

    def test_fixed_sequence_keeps_the_loosest_rejected_step(self):
        # 400 units, none listed above coverage 0.6; at 0.6 and below, 40 are listed (10%): the steps down to 0.65 are
        # rejected, 0.60 is not, and the sequence stops there.
        rows = self.uncovered(400, 40, coverage=0.6)
        self.assertEqual(gd.ltt_o(rows), (0.65,))

    def test_fixed_sequence_stops_at_the_first_failure(self):
        rows = self.uncovered(400, 40, coverage=1.0)
        self.assertIsNone(gd.ltt_o(rows))

    def test_everything_passes_down_to_030(self):
        self.assertEqual(gd.ltt_o(self.uncovered(400, 0)), (0.3,))

    def test_bonferroni_is_stricter_than_one_test(self):
        n, cells = 600, len(gd.G_TAU) * len(gd.G_GAMMA)
        k = next(k for k in range(n) if clopper_pearson_upper(k, n, 0.95) > gd.RISK) - 1     # passes one test
        self.assertGreater(clopper_pearson_upper(k, n, 1 - 0.05 / cells), gd.RISK)            # fails Bonferroni
        rows = []
        for i in range(n):
            listed = i < k
            rows += [unc(f"u{i}", s, s=0.85 if listed else 0.5, z=6.5 if listed else 1.0) for s in gd.SHAPES]
        self.assertIsNone(gd.ltt_g(rows))       # every cell lists all k units, and none passes at 1 - 0.05/99

    def test_g_prefers_gain_then_strictness(self):
        rows = [unc(f"u{i}", s, s=0.5, z=1.0) for i in range(400) for s in gd.SHAPES]
        rows += [lay(f"l{i}", s) for i in range(3) for s in gd.SHAPES]         # s 0.7, z 3.0: listed up to tau 0.70
        self.assertEqual(gd.ltt_g(rows), (0.7, 3.0))

    def test_strictest(self):
        self.assertEqual(gd.strictest([(0.5,), (0.65,), (0.55,), (0.6,)]), (0.65,))
        self.assertEqual(gd.strictest([(0.7, 3.0), (0.66, 4.5), (0.72, 2.5), (0.6, 3.0)]), (0.72, 4.5))
        self.assertIsNone(gd.strictest([(0.5,), None, (0.6,), (0.6,)]))

    def test_choice(self):
        rules = {"O": {"eligible": True, "heldOutGain": 10, "heldOutRisk": 3},
                 "G": {"eligible": True, "heldOutGain": 12, "heldOutRisk": 1}}
        self.assertEqual(gd.choose(rules), "G")
        rules["G"]["eligible"] = False
        self.assertEqual(gd.choose(rules), "O")
        rules["O"]["eligible"] = False
        self.assertIsNone(gd.choose(rules))
        rules = {"O": {"eligible": True, "heldOutGain": 5, "heldOutRisk": 2},
                 "G": {"eligible": True, "heldOutGain": 5, "heldOutRisk": 2}}
        self.assertEqual(gd.choose(rules), "O")

    def test_folds_hold_out_each_writer(self):
        rows = []
        for w in ("w1", "w2", "w3"):
            rows += self.uncovered(200, 0, writer=w, prefix=f"{w}-u")
            rows += [lay(f"{w}-l{i}", s, writer=w) for i in range(4) for s in gd.SHAPES]
        folds = gd.fold_report(rows, "O", ("w1", "w2", "w3"))
        self.assertEqual(set(folds), {"w1", "w2", "w3"})
        for f in folds.values():
            self.assertEqual(f["risk"], [0, 200])
            self.assertEqual(f["gain"], [4, 4])
            self.assertEqual(f["threshold"], (0.3,))

    def test_power(self):
        self.assertAlmostEqual(gd.power(0.5, 5), 1 / 32)
        self.assertEqual(gd.power(0.0, 300), 0.0)
        self.assertGreater(gd.power(0.05, 342), 0.99)
        n = gd.size_for_power(0.02)
        self.assertGreaterEqual(gd.power(0.02, n), 0.8)
        self.assertLess(gd.power(0.02, n - 1), 0.8)


class Decision5(unittest.TestCase):
    """guide-challenge-5's pre-registered decision (guide_challenge.decide_5) on made-up paired units."""

    def units(self, lay_door, lay_rev, unc_door, unc_rev, det_door, det_rev, n_lay=300, n_unc=400, n_det=60):
        def make(lay, unc, det):
            u = {("lay", f"l{i}"): i < lay for i in range(n_lay)}
            u.update({("uncovered", f"u{i}"): i < unc for i in range(n_unc)})
            u.update({("quiet", f"u{i}"): i < unc for i in range(n_unc)})
            u.update({("detail", f"d{i}"): i < det for i in range(n_det)})
            return u
        return {"door": make(lay_door, unc_door, det_door), "revised": make(lay_rev, unc_rev, det_rev)}

    def results(self, bound):
        return {"door": {"uncovered": {"upperBound": bound}}}

    def test_passes(self):
        import guide_challenge as gc
        d = gc.decide_5(self.units(260, 254, 396, 398, 58, 59), self.results(0.03))
        self.assertTrue(d["primaryWins"])
        self.assertEqual((d["lay"]["better"], d["lay"]["worse"]), (6, 0))
        self.assertEqual(d["uncoveredHonest"]["slack"], 4)

    def test_each_rule_fails_alone(self):
        import guide_challenge as gc
        self.assertFalse(gc.decide_5(self.units(258, 254, 396, 398, 58, 59), self.results(0.03))["rules"]
                         ["layMoreAndMcNemar"])                       # 4 better: p = 0.0625
        self.assertFalse(gc.decide_5(self.units(260, 254, 396, 398, 58, 59), self.results(0.051))["primaryWins"])
        self.assertFalse(gc.decide_5(self.units(260, 254, 393, 398, 58, 59), self.results(0.03))["rules"]
                         ["uncoveredHonestAtLeastMinus1Percent"])     # 5 fewer, slack 4
        self.assertFalse(gc.decide_5(self.units(260, 254, 396, 398, 56, 59), self.results(0.03))["rules"]
                         ["detailAtLeastMinus2"])


class Chosen(unittest.TestCase):
    def test_chosen_matches_calibration(self):
        """CHOSEN is the rule and final threshold calibrate wrote, not a hand-picked one."""
        import json
        doc = json.loads(gd.RESULTS.read_text(encoding="utf-8"))
        self.assertIsNotNone(doc["chosen"])
        self.assertEqual(gd.CHOSEN["rule"], doc["chosen"])
        self.assertEqual(list(gd.CHOSEN["threshold"]), list(doc["rules"][doc["chosen"]]["final"]))


if __name__ == "__main__":
    unittest.main()
