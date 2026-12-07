"""Checks for the candidate-list measures (measure.py, task source-questions-1).

Run: python -I tools/knowledge/source-pilot/test_measure.py
"""
import json
from pathlib import Path
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measure as m  # noqa: E402

A = {"id": "a", "sha256": "1" * 64, "path": ["Heat illness", "Heat stroke"]}
B = {"id": "a", "sha256": "1" * 64, "path": ["Heat illness", "Heat stroke", "First aid"]}
C = {"id": "c", "sha256": "2" * 64, "path": ["Snake bites"]}
D = {"id": "d", "sha256": "3" * 64, "path": ["Heat and snakes"]}
TOPICS = {"a": ["Heat stroke"], "c": ["Snakebite"], "d": ["Heat stroke", "Snakebite"]}


def positive(qid, question, answer, alternatives=None, group=None, family="heading", topics=("Heat stroke",),
             heading=False):
    item = {"qid": qid, "kind": family, "family": family, "group": group or f"answer: {qid}", "question": question,
            "answer": answer, "topics": list(topics), "evidence": {"headingPath": ["x"]} if heading else {}}
    if alternatives:
        item["alternatives"] = alternatives
    return item


def negative(qid, question, family="topic-signs", group=None, kind="neg-topic"):
    return {"qid": qid, "kind": kind, "family": family, "group": group or f"{kind}: {qid}", "question": question}


def fixed(table):
    """A matcher from a table of question -> ranked labels."""
    return lambda question: [m.section_id(s) for s in table.get(question, [])]


PIN = {"file": "tools/knowledge/source-pilot/matcher.py", "factory": "factory", "sha256": "a" * 64,
       "parameters": {"limit": 5}, "cards": {"sha256": "b" * 64, "cards": 2}}


def score(item, ranked, k=5):
    return m.score_positive(item, m.ranked(fixed({item["question"]: ranked}), item["question"], k), TOPICS)


class Positives(unittest.TestCase):
    def test_recall_at_1_and_at_k(self):
        item = positive("1", "q", [A])
        self.assertEqual((score(item, [A, C])["hit1"], score(item, [A, C])["hitK"]), (True, True))
        self.assertEqual((score(item, [C, A])["hit1"], score(item, [C, A])["hitK"]), (False, True))
        self.assertFalse(score(item, [C, C, C, C, C, A])["hitK"])          # sixth is beyond the limit

    def test_a_spanning_answer_needs_every_section_for_recall_at_k(self):
        item = positive("1", "q", [A, B])
        self.assertFalse(score(item, [A, C])["hitK"])
        self.assertTrue(score(item, [B, C, A])["hitK"])
        self.assertTrue(score(item, [B, C, A])["hit1"])                     # a section of the answer is first

    def test_an_alternative_page_answer_counts(self):
        item = positive("1", "q", [A], alternatives=[[C]])
        self.assertTrue(score(item, [C])["hitK"])

    def test_candidates_from_json_lists_compare_equal(self):
        item = positive("1", "q", [A])
        listed = m.ranked(lambda q: [[A["id"], A["sha256"], list(A["path"])]], "q", 5)
        self.assertTrue(m.score_positive(item, listed, TOPICS)["hit1"])

    def test_inapplicable_is_a_page_whose_topics_miss_the_items_topics(self):
        item = positive("1", "q", [A], topics=["Heat stroke"])
        row = score(item, [D, C, A])
        self.assertEqual(row["inapplicable"], 1)                             # C (snakebite only); D shares a topic
        self.assertTrue(row["wrongAboveRight"])                             # C is above A
        self.assertFalse(score(item, [A, C])["wrongAboveRight"])            # C is below the right one
        self.assertTrue(score(item, [D, C])["wrongAboveRight"])             # no right one listed: any counts
        self.assertFalse(score(item, [])["wrongAboveRight"])


class Negatives(unittest.TestCase):
    def test_any_candidate_is_a_false_match(self):
        listed = m.ranked(fixed({"n1": [C]}), "n1", 5)
        self.assertTrue(m.score_negative(negative("1", "n1"), listed)["falseMatch"])
        self.assertFalse(m.score_negative(negative("2", "n2"), m.ranked(fixed({}), "n2", 5))["falseMatch"])

    def test_k_zero_lists_nothing(self):
        self.assertEqual(m.ranked(fixed({"n1": [C]}), "n1", 0), [])


class Units(unittest.TestCase):
    def test_a_unit_fails_if_any_item_fails_and_hits_only_if_every_item_hits(self):
        rows = [{"group": "g1", "x": True}, {"group": "g1", "x": False}, {"group": "g2", "x": False}]
        failure = m.tally(rows, "x", success=False)
        self.assertEqual((failure["items"], failure["itemCount"], failure["units"], failure["unitCount"]),
                         (3, 1, 2, 1))
        self.assertAlmostEqual(failure["upper95"], m.upper_bound(1, 2))
        success = m.tally(rows, "x", success=True)
        self.assertEqual(success["unitCount"], 0)
        self.assertAlmostEqual(success["lower95"], m.lower_bound(0, 2))


class Bounds(unittest.TestCase):
    def test_zero_of_299_bounds_the_rate_at_one_percent(self):
        self.assertLess(m.upper_bound(0, 299), 0.01)
        self.assertGreater(m.upper_bound(0, 298), 0.00995)
        self.assertAlmostEqual(m.upper_bound(0, 299), 1 - 0.05 ** (1 / 299), places=9)

    def test_lower_bound_mirrors_the_upper(self):
        self.assertAlmostEqual(m.lower_bound(10, 10), 0.05 ** (1 / 10), places=9)
        self.assertEqual(m.upper_bound(5, 5), 1.0)
        self.assertLess(m.lower_bound(7, 10), 0.7)


class Baseline(unittest.TestCase):
    SECTIONS = [dict(A, title="Heat-related Illnesses"), dict(B, title="Heat-related Illnesses"),
                dict(C, title="Venomous Snakes")]

    def test_words_drop_stopwords_and_plural_s(self):
        self.assertEqual(m.words("What are the signs of snake bites?"), {"sign", "snake", "bite"})

    def test_overlap_ranks_by_shared_words_and_lists_nothing_without_one(self):
        matcher = m.OverlapMatcher(self.SECTIONS)
        self.assertEqual(matcher("first aid for heat stroke")[0], m.section_id(B))
        self.assertEqual(matcher("what about a toothache?"), [])
        self.assertEqual(m.OverlapMatcher(self.SECTIONS, min_overlap=3)("snake bite"), [])

    def test_masking_removes_the_question_heading_from_what_the_matcher_reads(self):
        sections = [dict(C, path=["Snake bites", "Is it venomous?"], title="Venomous Snakes")]
        hidden = m.masked(sections, "is it  VENOMOUS?")
        self.assertEqual(hidden[0]["indexPath"], ["Snake bites"])
        self.assertEqual(hidden[0]["path"], ["Snake bites", "Is it venomous?"])       # the identity is kept
        self.assertEqual(m.OverlapMatcher(hidden)("venomous?"), [m.section_id(hidden[0])])   # title still matches
        self.assertEqual(m.OverlapMatcher(hidden, 2)("is it venomous today?"), [])

    def test_evaluate_scores_positives_masked_headings_and_negatives_by_family(self):
        sections = [dict(A, title="Heat-related Illnesses"), dict(C, title="Venomous Snakes")]
        items = [positive("1", "Heat stroke?", [A], heading=True), negative("2", "toothache"),
                 negative("3", "snakes", family="topic-how-do-i", group="neg-topic: g"),
                 negative("4", "venomous snakes", family="topic-how-do-i", group="neg-topic: g")]
        result = m.evaluate(items, m.baseline(), sections, TOPICS, 5)
        self.assertEqual(result["positives"]["pooled"]["recall1"]["unitCount"], 1)
        self.assertEqual(result["masked"]["pooled"]["recallK"]["items"], 1)
        self.assertEqual(result["masked"]["pooled"]["recallK"]["unitCount"], 1)      # "heat" is in the title too
        false = result["negatives"]["byFamily"]["topic-how-do-i"]["falseMatch"]
        self.assertEqual((false["items"], false["itemCount"], false["units"], false["unitCount"]), (2, 2, 1, 1))
        self.assertEqual(result["negatives"]["pooled"]["falseMatch"]["unitCount"], 1)
        self.assertIn("recall@5", m.report(result, "test"))

    def test_carded_recall_counts_only_positives_whose_answer_is_wholly_cards(self):
        sections = [dict(A, title="Heat-related Illnesses"), dict(C, title="Venomous Snakes")]
        items = [positive("1", "Heat stroke?", [A]), positive("2", "Snake bites?", [C], topics=("Snakebite",)),
                 positive("3", "Heat and snakes?", [A, C])]
        result = m.evaluate(items, m.baseline(), sections, TOPICS, 5, listable={m.section_id(A)})
        share = result["positives"]["cardedShare"]
        self.assertEqual((share["units"], share["unitCount"]), (3, 1))
        self.assertEqual(result["positives"]["carded"]["recallK"]["units"], 1)
        everything = m.evaluate(items, m.baseline(), sections, TOPICS, 5)
        self.assertEqual(everything["positives"]["cardedShare"]["unitCount"], 3)   # no listable: every section


class Holdout(unittest.TestCase):
    def test_a_sealed_file_is_refused_unless_opened_on_purpose(self):
        with tempfile.TemporaryDirectory() as folder:
            sealed = Path(folder) / ".sealed" / "holdout.jsonl"
            sealed.parent.mkdir()
            sealed.write_text(json.dumps(negative("1", "n")) + "\n", encoding="utf-8")
            with self.assertRaises(PermissionError):
                m.load(sealed)
            self.assertEqual(len(m.load(sealed, open_holdout=True)), 1)
            self.assertEqual(m.main(["--set", str(sealed)]), 2)

    def test_stale_labels_are_found(self):
        items = [positive("1", "q", [A, C])]
        self.assertEqual(m.stale_labels(items, [A]), [m.section_id(C)])


class Protocol(unittest.TestCase):
    """measure.py opens the holdout only under the frozen protocol, and only while every pin holds."""

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        root = Path(self.folder.name)
        self.tuning, self.sealed = root / "tuning.jsonl", root / ".sealed" / "holdout.jsonl"
        self.manifest, self.seen, self.protocol = root / "manifest.json", root / "seen.json", root / "protocol.json"
        self.sealed.parent.mkdir()
        self.tuning.write_text(json.dumps(negative("1", "n")) + "\n", encoding="utf-8")
        self.sealed.write_text(json.dumps(negative("2", "m")) + "\n", encoding="utf-8")
        self.seen.write_text("{}\n", encoding="utf-8")
        family = {"topic-signs": {"kind": "neg-topic", "items": 1, "units": 1},
                  "heading": {"kind": "heading", "items": 1, "units": 1}}
        self.manifest.write_text(json.dumps({
            "tuning": {"sha256": m.questions.text_sha256(self.tuning), "items": 1, "units": 1},
            "holdout": {"sha256": m.file_sha256(self.sealed), "items": 2, "units": 2, "byKind": {"neg-topic": 1},
                        "byFamily": family}}), encoding="utf-8")
        self.write(self.frozen())

    def tearDown(self):
        self.folder.cleanup()

    def frozen(self):
        return m.freeze("2026-12-07", self.manifest, m.questions.REGISTER, self.tuning, self.sealed, self.seen,
                        matcher=PIN)

    def write(self, protocol):
        self.protocol.write_bytes(m.protocol_bytes(protocol))
        return m.questions.text_sha256(self.protocol)

    def check(self, given, k=5, matcher=PIN):
        return m.check_protocol(given, self.sealed, m.questions.REGISTER, k, self.protocol, matcher)

    def test_the_holdout_opens_only_with_the_frozen_protocols_hash(self):
        given = m.questions.text_sha256(self.protocol)
        self.assertEqual(self.check(given)["claimScope"], "the tested template families and pages, not all questions")
        for wrong in (None, "", "0" * 64):
            with self.assertRaises(m.ProtocolError):
                self.check(wrong)

    def test_a_protocol_edited_after_freezing_is_refused(self):
        given = m.questions.text_sha256(self.protocol)
        edited = self.frozen()
        edited["criteria"]["minCardedRecallAt5"]["bar"] = 0.5
        self.write(edited)
        with self.assertRaisesRegex(m.ProtocolError, "changed after it was frozen"):
            self.check(given)

    def test_every_pin_is_checked(self):
        for pin, change in (("corpus", lambda p: p["corpus"].update(sha256="0" * 64)),
                            ("questions.py", lambda p: p["build"].update({"questions.py": "0" * 64})),
                            ("scorer", lambda p: p["scorer"].update({"measure.py": "0" * 64})),
                            ("holdout", lambda p: p["sets"]["holdout"].update(sha256="0" * 64))):
            protocol = self.frozen()
            change(protocol)
            with self.assertRaises(m.ProtocolError, msg=pin):
                self.check(self.write(protocol))
        with self.assertRaisesRegex(m.ProtocolError, "candidate limit"):
            self.check(self.write(self.frozen()), k=10)

    def test_the_holdout_opens_only_with_the_pinned_matcher(self):
        given = self.write(self.frozen())
        self.assertEqual(self.check(given)["matcher"], PIN)
        with self.assertRaisesRegex(m.ProtocolError, "run it"):
            self.check(given, matcher=None)
        for part, value in (("sha256", "0" * 64), ("factory", "other"), ("parameters", {"limit": 6}),
                            ("cards", {"sha256": "0" * 64, "cards": 2})):
            with self.assertRaisesRegex(m.ProtocolError, part, msg=part):
                self.check(given, matcher=dict(PIN, **{part: value}))
        unpinned = self.frozen()
        del unpinned["matcher"]
        with self.assertRaisesRegex(m.ProtocolError, "pins no matcher"):
            self.check(self.write(unpinned))

    def test_freezing_needs_the_matchers_pin(self):
        with self.assertRaisesRegex(m.ProtocolError, "matcher"):
            m.freeze("2026-12-07", self.manifest, m.questions.REGISTER, self.tuning, self.sealed, self.seen)

    def test_freezing_without_the_sealed_file_is_explicit_and_gives_the_same_bytes(self):
        present = m.protocol_bytes(self.frozen())
        missing = Path(self.folder.name) / "elsewhere" / "holdout.jsonl"
        with self.assertRaisesRegex(m.ProtocolError, "sealed holdout"):
            m.freeze("2026-12-07", self.manifest, m.questions.REGISTER, self.tuning, missing, self.seen, matcher=PIN)
        absent = m.freeze("2026-12-07", self.manifest, m.questions.REGISTER, self.tuning, missing, self.seen,
                          matcher=PIN, without_holdout=True)
        self.assertEqual(m.protocol_bytes(absent), present)
        self.sealed.write_text(json.dumps(negative("9", "other")) + "\n", encoding="utf-8")
        with self.assertRaisesRegex(m.ProtocolError, "sealed holdout"):     # a present file is always checked
            m.freeze("2026-12-07", self.manifest, m.questions.REGISTER, self.tuning, self.sealed, self.seen,
                     matcher=PIN, without_holdout=True)

    def test_a_changed_holdout_file_is_refused(self):
        given = m.questions.text_sha256(self.protocol)
        self.sealed.write_text(json.dumps(negative("3", "other")) + "\n", encoding="utf-8")
        with self.assertRaisesRegex(m.ProtocolError, "not the holdout"):
            self.check(given)

    def test_main_refuses_the_holdout_without_the_right_hash(self):
        self.assertEqual(m.main(["--set", str(self.sealed), "--open-holdout", "--protocol", str(self.protocol)]), 2)
        self.assertEqual(m.main(["--set", str(self.sealed), "--open-holdout", "--protocol", str(self.protocol),
                                 "--protocol-sha256", "0" * 64]), 2)

    def test_a_copy_of_the_holdout_elsewhere_is_still_the_holdout(self):
        copy = Path(self.folder.name) / "copy.jsonl"
        copy.write_bytes(self.sealed.read_bytes())
        self.assertTrue(m.is_holdout(copy, self.manifest))
        with self.assertRaises(PermissionError):
            m.load(copy, manifest_path=self.manifest)
        self.assertFalse(m.is_holdout(self.tuning, self.manifest))

    def test_freezing_needs_the_manifests_own_files(self):
        self.tuning.write_text("changed\n", encoding="utf-8")
        with self.assertRaisesRegex(m.ProtocolError, "tuning set"):
            self.frozen()

    def paraphrase_manifest(self, sealed_text=None):
        """A paraphrase manifest pinning a tuning paraphrase file and (optionally) a sealed one beside the holdout."""
        root = Path(self.folder.name)
        tuning = root / "paraphrases-tuning.jsonl"
        tuning.write_text(json.dumps(positive("1-p1", "q?", [A])) + "\n", encoding="utf-8")
        data = {"model": "gemini", "promptSha256": "c" * 64,
                "tuning": {"file": tuning.name, "sha256": m.questions.text_sha256(tuning), "kept": 1, "units": 1}}
        if sealed_text is not None:
            sealed = self.sealed.parent / "paraphrases-holdout.jsonl"
            sealed.write_text(sealed_text, encoding="utf-8")
            data["holdout"] = {"file": sealed.name, "sha256": m.file_sha256(sealed)}
        manifest = root / "paraphrases-manifest.json"
        manifest.write_text(json.dumps(data), encoding="utf-8")
        return manifest, tuning

    def frozen_with(self, manifest):
        return m.freeze("2026-12-07", self.manifest, m.questions.REGISTER, self.tuning, self.sealed, self.seen,
                        matcher=PIN, paraphrases_path=manifest)

    def test_freezing_pins_the_paraphrase_sets_and_checks_the_files_present(self):
        manifest, tuning = self.paraphrase_manifest(json.dumps(positive("2-p1", "r?", [A])) + "\n")
        pins = self.frozen_with(manifest)["sets"]["paraphrases"]
        self.assertEqual(pins["tuning"]["sha256"], m.questions.text_sha256(tuning))
        self.assertEqual(pins["holdout"]["sha256"], m.file_sha256(self.sealed.parent / "paraphrases-holdout.jsonl"))
        self.assertIsNone(self.frozen_with(Path(self.folder.name) / "none.json")["sets"]["paraphrases"])
        (self.sealed.parent / "paraphrases-holdout.jsonl").write_text("changed\n", encoding="utf-8")
        with self.assertRaisesRegex(m.ProtocolError, "sealed holdout paraphrases"):
            self.frozen_with(manifest)
        manifest, tuning = self.paraphrase_manifest()
        tuning.write_text("changed\n", encoding="utf-8")
        with self.assertRaisesRegex(m.ProtocolError, "tuning paraphrases"):
            self.frozen_with(manifest)

    def test_the_sealed_paraphrases_open_only_under_the_protocol_with_wrong_above_right_gated(self):
        manifest, _ = self.paraphrase_manifest(json.dumps(positive("2-p1", "r?", [A])) + "\n")
        protocol = self.frozen_with(manifest)
        given = self.write(protocol)
        sealed = self.sealed.parent / "paraphrases-holdout.jsonl"
        self.assertTrue(m.is_holdout(sealed))
        with self.assertRaises(PermissionError):
            m.load(sealed)
        self.assertEqual(m.check_protocol(given, sealed, m.questions.REGISTER, 5, self.protocol, PIN), protocol)
        self.assertTrue(m.is_paraphrase_set(sealed, protocol))
        self.assertFalse(m.is_paraphrase_set(self.sealed, protocol))
        items = [positive("2-p1", "r?", [A])]
        hit = m.evaluate(items, lambda s: fixed({"r?": [A]}), [A], TOPICS)
        wrong = m.evaluate(items, lambda s: fixed({"r?": [C, A]}), [A, C], TOPICS)
        self.assertEqual([passed for *_, passed in m.verdict(hit, protocol, paraphrases=True)], [True, True])
        self.assertEqual([passed for *_, passed in m.verdict(wrong, protocol, paraphrases=True)], [True, False])
        self.assertIsNone(protocol["criteria"]["paraphraseRecallAt5"]["bar"])

    def test_the_matchers_asks_pin_is_checked(self):
        given = self.write(dict(self.frozen(), matcher=dict(PIN, asks={"sha256": "d" * 64, "asks": 3})))
        with self.assertRaisesRegex(m.ProtocolError, "asks"):
            self.check(given)
        with self.assertRaisesRegex(m.ProtocolError, "asks"):
            self.check(given, matcher=dict(PIN, asks={"sha256": "0" * 64, "asks": 3}))
        self.check(given, matcher=dict(PIN, asks={"sha256": "d" * 64, "asks": 3}))

    def test_the_protocol_states_its_criteria_and_trials(self):
        protocol = self.frozen()
        self.assertEqual(protocol["criteria"]["minCardedRecallAt5"]["bar"], 0.80)
        self.assertNotIn("minRecallAt5", protocol["criteria"])
        self.assertEqual(protocol["matcher"], PIN)
        self.assertEqual(protocol["candidateLimit"], 5)
        self.assertEqual(protocol["trials"]["pooled"], {"positive": 1, "negative": 1})
        self.assertIn("Clopper-Pearson", protocol["boundRule"])


class Committed(unittest.TestCase):
    """The committed protocol.json pins the current corpus, build, scorer and sets."""

    def test_the_committed_protocol_is_current(self):
        if not m.PROTOCOL.is_file():
            self.skipTest("no protocol frozen yet")
        protocol = json.loads(m.PROTOCOL.read_text(encoding="utf-8"))
        manifest = json.loads(m.questions.MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(protocol["corpus"]["sha256"], m.corpus()["sha256"])
        self.assertEqual(protocol["build"]["questions.py"], m.questions.text_sha256(Path(m.questions.__file__)))
        self.assertEqual(protocol["build"]["seen"], m.questions.text_sha256(m.questions.SEEN))
        self.assertEqual(protocol["scorer"]["measure.py"], m.questions.text_sha256(Path(m.__file__)))
        self.assertEqual(protocol["sets"]["holdout"]["sha256"], manifest["holdout"]["sha256"])
        self.assertEqual(protocol["sets"]["tuning"]["sha256"], manifest["tuning"]["sha256"])
        self.assertEqual((protocol["candidateLimit"], protocol["criteria"]["minCardedRecallAt5"]["bar"]),
                         (m.CANDIDATE_LIMIT, m.MIN_CARDED_RECALL_AT_5))
        import matcher
        pinned = protocol["matcher"]
        self.assertEqual((pinned["file"], pinned["factory"]), ("tools/knowledge/source-pilot/matcher.py", "factory"))
        self.assertEqual(pinned["sha256"], m.questions.text_sha256(m.PRODUCT_MATCHER))
        self.assertEqual(pinned["parameters"], matcher.PARAMETERS)
        self.assertEqual(pinned["cards"]["builder"], m.questions.text_sha256(matcher.SOURCE_CARDS))
        self.assertEqual(pinned["cards"]["buildDate"], matcher.CARD_DATE)
        self.assertEqual(protocol["claimScope"], "the tested template families and pages, not all questions")

    def test_the_committed_protocol_pins_the_asks_and_paraphrase_files(self):
        if not m.PROTOCOL.is_file() or not m.PARAPHRASES.is_file():
            self.skipTest("no protocol or paraphrase manifest yet")
        import matcher
        protocol = json.loads(m.PROTOCOL.read_text(encoding="utf-8"))
        manifest = json.loads(m.PARAPHRASES.read_text(encoding="utf-8"))
        pins = protocol["sets"]["paraphrases"]
        self.assertEqual(pins["tuning"]["sha256"], manifest["tuning"]["sha256"])
        self.assertEqual(pins["tuning"]["sha256"], m.questions.text_sha256(HERE / manifest["tuning"]["file"]))
        self.assertEqual(pins.get("holdout"), {k: manifest["holdout"][k] for k in ("file", "sha256")}
                         if "holdout" in manifest else None)
        self.assertEqual(protocol["matcher"]["asks"], matcher.asks_pin())


if __name__ == "__main__":
    unittest.main(verbosity=2)
