import argparse
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import approve
import run
from test_pipeline import fixture_hostile_receipt, fixture_qualification


REVISION = "1" * 40
VERSION = "0123456789abcdef"
QUOTE = "The demonstration label says the dial has 7 marked positions for classroom use."


class ApprovalTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(prefix=".approval-test-", dir=run.ROOT)
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.cards = self.root / "cards"
        self.results = self.root / "results"
        self.kit_docs = self.root / "kit" / "docs"
        self.kit_docs.mkdir(parents=True)
        self.digest = self.root / "card-digest.md"
        self.veto = self.root / "veto.txt"
        self.lock = self.root / "lock"
        self.manifest = self.kit_docs.parent / "sources.json"
        self.veto.write_text("# owner veto\n", encoding="utf-8")
        (self.kit_docs / "fixture.md").write_text(QUOTE, encoding="utf-8")
        run.write_json(self.manifest, {"entries": [
            {"file": "fixture.md", "sha256": run.tracked_digest((self.kit_docs / "fixture.md").read_bytes())},
        ]})
        self.versions = {
            "G1": run.checked_build_version(run.BUILD),
            "G2": "Lane D evidence v1",
            "G3": "Claude-Fable-5",
            "G4": "Qwen2.5-14B-Instruct",
            "G5": "Line classifier v1",
            "G6": "Readability v1",
        }
        self.card = {
            "id": "fixture",
            "kind": "fact",
            "status": "draft",
            "title": "Demonstration dial",
            "drafted_by": "GPT-6",
            "asks": ["Dial count?", "How many positions?", "Count the dial marks."],
            "answer": ["The dial has 7 marked positions."],
            "quotes": [{"doc": "fixture.md", "text": QUOTE}],
        }
        self.paths = [self.cards / f"{i}.json" for i in ("fixture", "second-card")]
        for path in self.paths:
            run.write_json(path, {**self.card, "id": path.stem})
        self.key = b'{"unit_test_key":true}\n'
        self.key_hash = run.tracked_digest(self.key)
        self.packet = {
            "schema": 1, "round": "card-mutation-round3", "fixture_count": 3, "planted_defects": 2, "original_controls": 1,
            "class_counts": {"number": 1, "order": 1}, "key_sha256": self.key_hash,
            "files": {f"f-{i}.json": "a" * 64 for i in range(3)},
        }
        self.packet_raw = json.dumps(self.packet).encode("utf-8")
        self.proof = {
            "schema": 1, "pipeline": run.PIPELINE_NAME, "packet_revision": REVISION,
            "packet_index_sha256": run.tracked_digest(self.packet_raw), "key_sha256": self.key_hash,
            "gate_versions": self.versions,
            "combined": {"caught": 2, "total": 2},
            "per_class": {"number": {"caught": 1, "total": 1}, "order": {"caught": 1, "total": 1}},
        }
        self._release_files()
        self._receipt_files(VERSION)
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(mock.patch.object(run, "CARDS", self.cards))
        stack.enter_context(mock.patch.object(approve, "VETO", self.veto))
        stack.enter_context(mock.patch.object(approve, "DIGEST", self.digest))
        stack.enter_context(mock.patch.object(approve, "LOCK", self.lock))
        self.stamp = stack.enter_context(mock.patch.object(approve, "release_is_authorized", return_value=True))
        self.packet_reader = stack.enter_context(mock.patch.object(
            approve, "latest_packet", return_value=(REVISION, self.packet_raw)
        ))

    def _release_files(self, **changes):
        run.write_json(self.results / approve.PROOF_NAME, {**self.proof, **changes})
        (self.results / approve.KEY_NAME).write_bytes(self.key)

    def _receipt_files(self, version):
        for gate in run.GATES[1:]:
            for path in self.paths:
                record = run.gate_record(True, [], self.versions[gate], version)
                record["card_sha256"] = run.tracked_digest(path.read_bytes())
                record["gate_version"] = self.versions[gate]
                if gate in run.HOSTILE_GATES:
                    family = "claude" if gate == "G3" else "qwen"
                    qualified = self.results / "qualification" / f"{gate}.json"
                    eligibility = fixture_qualification(
                        gate, self.versions[gate], family, gate, self.packet, self.packet_raw, REVISION
                    )
                    run.write_json(qualified, eligibility)
                    raw = path.read_bytes()
                    record = fixture_hostile_receipt(
                        record, eligibility, run.tracked_digest(qualified.read_bytes()), run.json_object(raw), raw
                    )
                if gate == "G2":
                    record["kit_manifest_sha256"] = run.manifest_digest(self.manifest)
                run.write_json(self.results / gate / path.name, record)

    def _args(self, *ids, verify=True):
        return argparse.Namespace(ids=list(ids or ["fixture"]), verify=verify,
                                  results=self.results, kit_docs=self.kit_docs)

    def _assert_refuses(self, reason, *ids, verify=True):
        before = {path: path.read_bytes() for path in self.paths}
        with self.assertRaisesRegex((OSError, ValueError), reason):
            approve.execute(self._args(*ids, verify=verify))
        self.assertEqual({path: path.read_bytes() for path in self.paths}, before)
        self.assertFalse(self.digest.exists())

    def _ready(self, paths, results, kit_docs):
        verdicts = {}
        for path in paths:
            raw = path.read_bytes()
            receipts = {"G1": run.gate_record(True, [], self.versions["G1"], VERSION)}
            receipts.update({
                gate: run.read_gate(results / gate / path.name, VERSION,
                                    kit_digest=run.manifest_digest(self.manifest),
                                    card_digest=run.tracked_digest(raw) if gate == "G6" else None)
                for gate in run.GATES[1:]
            })
            verdicts[path.stem] = {
                "id": path.stem, "pipeline": run.PIPELINE_NAME, "card_sha256": run.tracked_digest(raw),
                "card_version": VERSION, "status": "ready" if all(r["pass"] for r in receipts.values()) else "needs-fix",
                "gates": receipts,
            }
        return verdicts

    def test_requires_owner_release_stamp(self):
        self.stamp.return_value = False
        self._assert_refuses("no standalone release stamp")

    def test_refuses_missing_or_invalid_release_files(self):
        proof = self.results / approve.PROOF_NAME
        proof.unlink()
        self._assert_refuses(approve.PROOF_NAME)
        proof.write_text('{"schema":1,"schema":2}', encoding="utf-8")
        self._assert_refuses("duplicate JSON key")
        self._release_files()
        (self.results / approve.KEY_NAME).unlink()
        self._assert_refuses(approve.KEY_NAME)
        (self.results / approve.KEY_NAME).write_bytes(b'{"different":true}\n')
        self._assert_refuses("public seal")

    def test_refuses_stale_packet_and_key(self):
        for field, value in (("packet_revision", "2" * 40), ("packet_index_sha256", "b" * 64),
                             ("key_sha256", "c" * 64), ("pipeline", "card pipeline v999")):
            with self.subTest(field=field):
                self._release_files(**{field: value})
                self._assert_refuses("latest published mutation round")

    def test_requires_full_attributable_score_in_each_class(self):
        for value in ({"caught": 1, "total": 2}, {"caught": True, "total": 2},
                      {"caught": 2, "total": 3}, {"caught": 0, "total": 0}):
            with self.subTest(value=value):
                self._release_files(combined=value)
                self._assert_refuses("100% attributable coverage")
        self._release_files(per_class={"number": {"caught": 1, "total": 1}})
        self._assert_refuses("all published planted classes")
        self._release_files(per_class={"number": {"caught": 1, "total": 1}, "order": {"caught": 0, "total": 1}})
        self._assert_refuses("coverage for order")

    def test_requires_all_versions_and_rejects_invalid_public_index(self):
        self._release_files(gate_versions={"G1": self.versions["G1"]})
        self._assert_refuses("exact version for every gate")
        self._release_files(gate_versions={**self.versions, "G4": " "})
        self._assert_refuses("exact version for every gate")
        self.packet_reader.return_value = (REVISION, b'{"schema":1,"class_counts":{}}')
        self._assert_refuses("public mutation index")

    def test_veto_applies_to_the_complete_batch(self):
        self.veto.write_text("# do not ship\nsecond-card  # pending\n", encoding="utf-8")
        self._assert_refuses("Owner veto applies to second-card", "fixture", "second-card", verify=False)
        self.veto.write_text("../elsewhere\n", encoding="utf-8")
        self._assert_refuses("invalid card identifier")
        self.veto.unlink()
        self._assert_refuses("veto.txt")

    def test_rejects_duplicate_invalid_and_unknown_ids(self):
        self._assert_refuses("unique original card IDs", "fixture", "fixture")
        self._assert_refuses("unique original card IDs", "../fixture")
        self._assert_refuses("Expected a card JSON file", "absent")

    def test_refuses_missing_stale_failed_or_wrong_version_evidence(self):
        path = self.results / "G4" / "fixture.json"
        raw = run.json_object(path.read_bytes())
        path.unlink()
        self._assert_refuses(r"G4.*fixture.json")
        for changes, reason in (
            ({"gate_version": "Qwen setting v2"}, "version differs"),
            ({"card_sha256": "b" * 64}, "exact current card"),
            ({"card_version": "0" * 16}, "not ready.*G4"),
            ({"pass": False, "reasons": ["Flag on current card."]}, "not ready.*G4"),
            ({"pass": True, "reasons": ["Pass has a finding."]}, "not ready.*G4"),
        ):
            with self.subTest(changes=changes), mock.patch.object(run, "evaluate", side_effect=self._ready):
                run.write_json(path, {**raw, **changes})
                self._assert_refuses(reason)
        run.write_json(path, raw)
        run.write_json(self.manifest, {"entries": [{"id": "changed"}]})
        self._assert_refuses("different kit manifest")

    def test_rejects_g1_version_difference(self):
        self._release_files(gate_versions={**self.versions, "G1": "different build"})
        with mock.patch.object(run, "evaluate", side_effect=self._ready):
            self._assert_refuses("G1 version differs")

    def test_refuses_stale_questions_and_release_changed_during_a_run(self):
        raw = run.json_object(self.paths[0].read_bytes())
        raw["asks"].append("An unreviewed question")
        run.write_json(self.paths[0], raw)
        self._assert_refuses("exact current card")
        self._receipt_files(VERSION)
        self.stamp.side_effect = [True, False]
        with mock.patch.object(run, "evaluate", side_effect=self._ready):
            self._assert_refuses("inputs changed", verify=False)

    def test_refuses_if_a_receipt_changes_during_evaluation(self):
        def change_receipt(*args):
            computed = self._ready(*args)
            path = self.results / "G2" / "fixture.json"
            path.write_bytes(path.read_bytes() + b"\n")
            return computed
        with mock.patch.object(run, "evaluate", side_effect=change_receipt):
            self._assert_refuses("inputs changed", verify=False)

    def test_lock_and_rollback_after_write_failure(self):
        self.lock.mkdir()
        self._assert_refuses("holds the lock", verify=False)
        self.lock.rmdir()
        atomic = approve.atomic_bytes
        def fail_digest(path, data):
            if path == self.digest:
                raise OSError("fixture digest write error")
            return atomic(path, data)
        with mock.patch.object(run, "evaluate", side_effect=self._ready), \
             mock.patch.object(approve, "atomic_bytes", side_effect=fail_digest):
            self._assert_refuses("fixture digest write error", "fixture", "second-card", verify=False)
        self.assertFalse(self.lock.exists())

    @unittest.skipUnless(run.find_tool("perl"), "Perl is required for the isolated approval gate run")
    def test_real_gates_verify_then_approve_only_isolated_copies(self):
        versions, error = run.find_versions(run.find_tool("perl"), self.cards, {p.stem for p in self.paths})
        self.assertIsNone(error)
        self.assertEqual(len(set(versions.values())), 1)
        self._receipt_files(versions["fixture"])
        original = self.paths[0].read_bytes()
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(approve.main([
                "--verify", "--results", str(self.results), "--kit-docs", str(self.kit_docs), "fixture"
            ]), 0)
        self.assertEqual(self.paths[0].read_bytes(), original)
        self.assertFalse(self.digest.exists())
        self.assertFalse((self.results / "verdict").exists())
        edited = run.json_object(original)
        edited["asks"].append("A different proposed question")
        run.write_json(self.paths[0], edited)
        changed, error = run.find_versions(run.find_tool("perl"), self.cards, {p.stem for p in self.paths})
        self.assertIsNone(error)
        self.assertEqual(changed, versions)
        self._assert_refuses("exact current card")
        self.paths[0].write_bytes(original)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(approve.main([
                "--results", str(self.results), "--kit-docs", str(self.kit_docs), "fixture"
            ]), 0)
        value = run.json_object(self.paths[0].read_bytes())
        self.assertEqual(value["status"], "approved")
        self.assertEqual(value["approved_by"], approve.APPROVER)
        self.assertEqual(value["answer"], self.card["answer"])
        self.assertEqual(value["asks"], self.card["asks"])
        self.assertEqual(value["approval_release"]["key_sha256"], self.key_hash)
        self.assertEqual(value["approval_verdict"]["card_sha256"], run.tracked_digest(original))
        self.assertEqual(run.json_object(self.paths[1].read_bytes())["status"], "draft")
        rebuilt = run.evaluate([self.paths[0]], self.root / "after-approval", self.kit_docs)
        self.assertTrue(rebuilt["fixture"]["gates"]["G1"]["pass"])
        log = self.digest.read_text(encoding="utf-8")
        self.assertIn(self.key_hash, log)
        self.assertIn(versions["fixture"], log)
        for gate, version in self.versions.items():
            self.assertIn(f"- {gate} `{version}`", log)


class LatestPacketTest(unittest.TestCase):
    def test_uses_newest_published_round_by_number(self):
        refs = b"refs/heads/chatgpt/card-mutation-round2 " + b"2" * 40 + b"\n"
        refs += b"refs/heads/chatgpt/card-mutation-round10 " + b"a" * 40 + b"\n"
        refs += b"refs/heads/chatgpt/card-mutation-round12 " + b"c" * 40 + b"\n"
        with mock.patch.object(approve, "git_output", side_effect=[refs, b"", b"the index path\n", b"a" * 40 + b"\n", b"index"]) as git:
            self.assertEqual(approve.latest_packet(), ("a" * 40, b"index"))
        self.assertIn("mutants-r10/packet-index.txt", git.call_args.args[-1])

    def test_refuses_when_no_round_is_published(self):
        with mock.patch.object(approve, "git_output", return_value=b""):
            with self.assertRaisesRegex(ValueError, "No published fresh mutation round"):
                approve.latest_packet()
