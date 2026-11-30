import contextlib
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import approve
import evidence_gate
import run


VERSION = "0123456789abcdef"
QUOTE = "The demonstration label says the dial has 7 marked positions for classroom use."


def fixture_checklist(card):
    answers = [f"A{i}" for i in range(1, len(card["answer"]) + 1)]
    warnings = [f"W{i}" for i in range(1, len(card.get("warnings", ())) + 1)]
    return {
        "pairs": {f"{a}>{b}": {"harmful_if_reversed": False, "reversed": False,
                               "reason": "independent test lines"}
                  for a, b in zip(answers, answers[1:])},
        "lines": {line: {"quotes": ["Q1"], "missing_conditions": [], "missing_warnings": [],
                         "reason": "classroom fixture"} for line in answers + warnings},
        "unmapped_warnings": [],
    }


def fixture_qualification(gate, reviewer, family, session, packet, raw, revision):
    import hostile_review

    counts = packet["planted_defects"]
    return {
        "schema": 1, "gate": gate, "reviewer": reviewer, "family": family, "session": session,
        "gate_version": reviewer, "packet_revision": revision,
        "packet_index_sha256": run.tracked_digest(raw), "key_sha256": packet["key_sha256"],
        "frozen_checklist_sha256": hostile_review.text_sha256(hostile_review.PROMPT),
        "frozen_reviews_sha256": "2" * 64, "qualified": True, "blind_to_key": True,
        "scores": {"caught": counts, "missed": 0, "unique_catches": 0,
                   "controls_passed": packet["original_controls"], "controls_flagged": 0},
        "per_class": packet["class_counts"],
    }


def fixture_hostile_receipt(record, qualification, sha, card, raw):
    return {**record, "reviewer_family": qualification["family"],
            "reviewer_session": qualification["session"], "gate_version": qualification["gate_version"],
            "qualification_sha256": sha, "card_sha256": run.tracked_digest(raw),
            "checklist": fixture_checklist(card)}


class GateTest(unittest.TestCase):
    def test_gate_requires_explicit_pass_and_the_current_fingerprint(self):
        with tempfile.TemporaryDirectory(dir=run.ROOT) as directory:
            path = Path(directory) / "result.json"
            self.assertEqual(run.read_gate(path, VERSION)["state"], "missing")
            good = run.gate_record(True, [], "Fixture v3", VERSION)
            run.write_json(path, good)
            self.assertEqual(run.read_gate(path, VERSION), good)
            self.assertEqual(run.read_gate(path, "0123456789abcdee")["state"], "stale")
            for changes in ({"pass": "true"}, {"reasons": ["scope lost"]}, {"by": " "},
                            {"reasons": None}, {"pass": False}):
                with self.subTest(changes=changes):
                    run.write_json(path, {**good, **changes})
                    result = run.read_gate(path, VERSION)
                    self.assertFalse(result["pass"])
                    self.assertEqual(result["state"], "invalid")
            run.write_json(path, {**good, "pass": False, "reasons": ["Missing scope."]})
            self.assertEqual(run.read_gate(path, VERSION)["state"], "flagged")
            run.write_json(path, {**good, "kit_manifest_sha256": "a" * 64})
            self.assertTrue(run.read_gate(path, VERSION, kit_digest="a" * 64)["pass"])
            self.assertEqual(run.read_gate(path, VERSION, kit_digest="b" * 64)["state"], "stale")
            path.write_text('{"pass":true,"pass":false}', encoding="utf-8")
            self.assertFalse(run.read_gate(path, VERSION)["pass"])

    def test_hostile_review_requires_fresh_independent_qualified_reviewers(self):
        import hostile_review

        card = {"drafted_by": "GPT-6", "answer": ["A sample line.", "A second line."], "quotes": ["quote"]}
        raw = b"fixture"
        digest = run.tracked_digest(raw)
        packet = {"round": "card-mutation-round3", "planted_defects": 1, "original_controls": 1,
                  "key_sha256": "1" * 64, "class_counts": {"order": 1}}
        packet_raw = b"public fixture index"
        revision = "e" * 40
        scenarios = (
            ("gemma", "novel", "local session 2", ("passed", "passed")),
            ("gemma", "gemma", "local session 2", ("invalid", "invalid")),
            ("gemma", "novel", "local session 1", ("invalid", "invalid")),
            ("gpt", "novel", "local session 2", ("invalid", "passed")),
        )
        for f3, f4, s4, expected in scenarios:
            with self.subTest(f3=f3, f4=f4, s4=s4), tempfile.TemporaryDirectory() as directory:
                gates, dirs, proof = {}, {}, {}
                for gate, family, session in (("G3", f3, "local session 1"), ("G4", f4, s4)):
                    reviewer = f"{family.capitalize()} v7"
                    record = fixture_qualification(gate, reviewer, family, session, packet, packet_raw, revision)
                    hostile_review.validate_qualification(record, gate, revision, packet_raw, packet)
                    path = Path(directory) / gate
                    dirs[gate] = path
                    sha = run.json_digest(record)
                    proof[gate] = record, sha
                    gates[gate] = run.gate_record(True, [], reviewer, VERSION)
                    receipt = fixture_hostile_receipt(gates[gate], record, sha, card, raw)
                    run.write_json(path / "fixture.json", receipt)
                run.check_reviewers(gates, card, VERSION, digest, "fixture", dirs, proof)
                self.assertEqual(tuple(gates[key]["state"] for key in run.HOSTILE_GATES), expected)
        with self.assertRaisesRegex(ValueError, "later than"):
            hostile_review.validate_qualification(record, "G4", revision, packet_raw,
                                                  {**packet, "round": "card-mutation-round2"})
        with self.assertRaisesRegex(ValueError, "checklist"):
            hostile_review.validate_qualification({**record, "frozen_checklist_sha256": "a" * 64},
                                                  "G4", revision, packet_raw, packet)
        with self.assertRaisesRegex(ValueError, "blind"):
            hostile_review.validate_qualification({**record, "blind_to_key": False},
                                                  "G4", revision, packet_raw, packet)
        incomplete = fixture_checklist(card)
        incomplete["pairs"].clear()
        with self.assertRaisesRegex(ValueError, "every adjacent"):
            hostile_review.checklist_findings(incomplete, card)
        reversal = fixture_checklist(card)
        reversal["pairs"]["A1>A2"].update(harmful_if_reversed=True, reversed=True, reason="A1 depends on A2")
        self.assertEqual(hostile_review.checklist_findings(reversal, card), ["A1>A2: A1 depends on A2"])


    def test_cli_reports_needed_and_flagged_gates_per_card(self):
        verdicts = {
            "fixture": {
                "status": "needs-fix",
                "missing_gates": ["G3", "G4"],
                "flagged_gates": ["G2"],
                "gates": {"G3": {"state": "missing"}, "G4": {"state": "stale"}},
            },
            "ready": {"status": "ready", "missing_gates": [], "flagged_gates": []},
        }
        output = io.StringIO()
        with mock.patch.object(run, "card_paths"), mock.patch.object(run, "evaluate", return_value=verdicts), \
                mock.patch("sys.argv", ["run.py"]), contextlib.redirect_stdout(output):
            self.assertEqual(run.main(), 1)
        self.assertIn("fixture - gate results needed G3 (missing, qualified independent reviewer), "
                      "G4 (stale, qualified independent reviewer). Findings G2", output.getvalue())
        self.assertIn("ready - all six gates passed", output.getvalue())

    def test_evidence_requires_full_coverage_and_resolves_nonblocking_source_matches(self):
        card = {"answer": ["One.", "Two."], "warnings": ["Three."], "quotes": [{}]}
        ledger = (
            "**Quote provenance.** 1 total, 1 bounded source text.\n"
            "| A1\u2013A2 | supported | two checked lines |\n"
            "| W1 | supported | warning checked |\n"
        )
        self.assertEqual(evidence_gate.evidence_reasons(card, ledger), [])
        self.assertIn("scope", evidence_gate.evidence_reasons(
            card, ledger.replace("| W1 | supported |", "| W1 | scope |")
        )[0])
        self.assertIn("unresolved text", evidence_gate.evidence_reasons(
            card, ledger.replace("bounded source text", "unresolved text")
        )[0])
        with self.assertRaises(ValueError):
            evidence_gate.evidence_reasons(card, ledger.replace("| W1", "| A2"))
        with self.assertRaises(ValueError):
            evidence_gate.evidence_reasons(card, ledger.replace("| W1", "| W2"))

    def test_only_standalone_versioned_stamp_and_unmodified_ready_card_apply(self):
        self.assertTrue(approve.stamp_present(f"- **{approve.STAMP}**\n"))
        self.assertFalse(approve.stamp_present(f'The owner writes "{approve.STAMP}" after review.'))
        self.assertFalse(approve.stamp_present(approve.STAMP.replace(run.RELEASE_VERSION, "v999")))
        raw = b'{"id":"fixture","status":"reviewed","answer":["Example"]}'
        verdict = {
            "id": "fixture", "status": "ready", "card_sha256": run.tracked_digest(raw),
            "card_version": VERSION, "pipeline": run.PIPELINE_NAME,
            "gates": {gate: run.gate_record(True, [], "Fixture v1", VERSION) for gate in run.GATES},
        }
        approved = approve.approved_card(raw, verdict)
        self.assertEqual(approved["approved_by"], f"pipeline {run.RELEASE_VERSION}")
        self.assertEqual(approved["answer"], ["Example"])
        self.assertEqual(approved["approval_verdict"], verdict)
        self.assertIsNone(approve.approved_card(raw + b"\n", verdict))
        self.assertIsNone(approve.approved_card(raw, {**verdict, "status": "needs-fix"}))
        self.assertIsNone(approve.approved_card(raw, {**verdict, "gates": {}}))


@unittest.skipUnless(run.find_tool("perl"), "Perl is required for the isolated verifier")
class IntegrationTest(unittest.TestCase):
    def test_real_verifier_review_export_and_input_preservation(self):
        with tempfile.TemporaryDirectory(prefix=".pipeline-fixture-", dir=run.ROOT) as directory:
            base = Path(directory)
            docs, cards, results, exported = (base / part for part in ("docs", "cards", "results", "out"))
            docs.mkdir()
            (docs / "fixture.md").write_text(QUOTE, encoding="utf-8")
            run.write_json(base / "sources.json", {"entries": [
                {"file": "fixture.md", "sha256": run.tracked_digest((docs / "fixture.md").read_bytes())},
            ]})
            path, bad = (cards / f"{name}.json" for name in ("fixture", "fixture-mutant"))
            card = {
                "id": "fixture", "kind": "fact", "title": "Demo \u00e9tiquette",
                "answer": ["The dial has 7 marked positions."],
                "asks": ["Position count?", "How many positions?", "Count the dial marks."],
                "warnings": ["This card is a classroom fixture."],
                "quotes": [{"doc": "fixture.md", "text": QUOTE}],
                "status": "reviewed", "drafted_by": "GPT-6",
            }
            run.write_json(path, card)
            run.write_json(bad, {**card, "id": "fixture-mutant", "answer": ["The dial has 8 positions."]})
            raw = path.read_bytes()
            paths = run.card_paths([cards])
            first = run.evaluate(paths, results, docs)
            self.assertTrue(first["fixture"]["gates"]["G1"]["pass"])
            self.assertFalse(first["fixture-mutant"]["gates"]["G1"]["pass"])
            self.assertIn("numbers not in the quotes", first["fixture-mutant"]["gates"]["G1"]["reasons"][0])
            self.assertEqual(first["fixture"]["status"], "needs-fix")
            self.assertEqual(first["fixture"]["missing_gates"], list(run.GATES[1:]))
            self.assertEqual(first["fixture"]["flagged_gates"], [])
            self.assertEqual(first["fixture-mutant"]["flagged_gates"], ["G1"])

            version = first["fixture"]["card_version"]
            reviewers = ("evidence tool v1", "Gemma", "Qwen2.5-14B-Instruct", "checker v2", "readability v1")
            packet = {"round": "card-mutation-round3", "planted_defects": 1, "original_controls": 1,
                      "key_sha256": "1" * 64, "class_counts": {"order": 1}}
            packet_raw = run.json.dumps(packet).encode("utf-8")
            revision = "e" * 40
            for gate, reviewer in zip(run.GATES[1:], reviewers):
                result = run.gate_record(True, [], reviewer, version)
                if gate in run.HOSTILE_GATES:
                    family = "gemma" if gate == "G3" else "qwen"
                    record = fixture_qualification(gate, reviewer, family, gate, packet, packet_raw, revision)
                    qualified = results / "qualification" / f"{gate}.json"
                    run.write_json(qualified, record)
                    sha = run.tracked_digest(qualified.read_bytes())
                    result = fixture_hostile_receipt(result, record, sha, card, raw)
                if gate == "G6":
                    result["card_sha256"] = run.tracked_digest(raw)
                run.write_json(results / gate / path.name, result)
            with mock.patch("approve.latest_packet", return_value=(revision, packet_raw)):
                final = run.evaluate(paths, results, docs)
            self.assertEqual(final["fixture"]["status"], "ready")
            self.assertEqual(final["fixture"]["missing_gates"], [])
            self.assertEqual(final["fixture"]["flagged_gates"], [])
            self.assertEqual(final["fixture-mutant"]["status"], "needs-fix")
            self.assertEqual(path.read_bytes(), raw)
            self.assertNotIn("approved_by", run.json_object(raw))

            environment = dict(os.environ, KNOWLEDGE_REVIEW_CARDS=run.relative_temp(cards),
                               KNOWLEDGE_REVIEW_OUT=run.relative_temp(exported),
                               KNOWLEDGE_PIPELINE_VERDICTS=run.relative_temp(results / "verdict"))

            def export():
                proc = run.invoke([run.find_tool("perl"), str(run.SYNC), "export"], env=environment)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                return run.json_object((exported / path.name).read_bytes())

            shown = export()
            self.assertEqual(shown["version"], version)
            self.assertEqual(shown["gate"], {"status": "ready", "notes": []})
            failed = run.json_object((exported / bad.name).read_bytes())
            self.assertEqual(failed["gate"]["status"], "needs-fix")
            self.assertTrue(any(note.startswith("G1:") for note in failed["gate"]["notes"]))
            path.write_bytes(raw + b"\n")
            changed = export()
            self.assertEqual(changed["version"], version)
            self.assertEqual(changed["gate"]["status"], "needs-fix")
            self.assertIn("stale", changed["gate"]["notes"][0])

    def test_changed_card_marks_all_gate_results_stale(self):
        with tempfile.TemporaryDirectory(prefix=".pipeline-fixture-", dir=run.ROOT) as directory:
            base = Path(directory)
            card = base / "fixture.json"
            run.write_json(card, {"id": "fixture", "drafted_by": "GPT-6"})
            reviewers = ("evidence v1", "Claude-Fable-5", "Qwen2.5-14B-Instruct", "checker v2", "readability v1")
            for gate, reviewer in zip(run.GATES[1:], reviewers):
                run.write_json(base / "results" / gate / card.name, run.gate_record(True, [], reviewer, VERSION))

            def change_input(*args):
                card.write_bytes(card.read_bytes() + b"\n")
                return run.gate_record(True, [], "quote checker v1", VERSION)

            with mock.patch.object(run, "find_versions", return_value=({"fixture": VERSION}, None)), \
                    mock.patch.object(run, "run_build", side_effect=change_input):
                verdict = run.evaluate([card], base / "results", base / "docs")["fixture"]
            self.assertEqual(verdict["status"], "needs-fix")
            self.assertEqual(verdict["missing_gates"], list(run.GATES))
            self.assertEqual(verdict["flagged_gates"], [])
            self.assertEqual({result["state"] for result in verdict["gates"].values()}, {"stale"})


if __name__ == "__main__":
    unittest.main()
