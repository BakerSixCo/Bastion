# Verify and record five-gate card approval

`python -I tools/knowledge/pipeline/approve.py --verify <card-id> [<card-id> ...]` checks a batch without changing its cards, approval digest or input receipts. Running the command without `--verify` applies a verified batch to the original card files and appends `docs/chatgpt-tasks/card-digest.md`. The batch records the approver, review fingerprint, reviewed card SHA-256, mutation packet, released key SHA-256 and five gate versions.

## Release evidence

The verifier keeps the existing standalone owner release stamp. It selects the newest numbered Lane C round with a published packet index. It pins the commit that last changed that index, so a later report on the same branch leaves the packet identity intact.

The combined-score handoff uses two files in the gate results directory.

| File | Required content |
| --- | --- |
| `release-proof.json` | Schema `1`, pipeline name, `packet_revision`, `packet_index_sha256`, `key_sha256`, and `gate_versions` for G1–G5. `combined` and each entry in `per_class` give integer `caught` and `total` counts. The published index supplies the expected denominator and classes. |
| `released-key.json` | Exact released bytes whose SHA-256 equals the public index's key seal. |

G1 reruns the measured builder. G2–G5 inputs must carry the exact current `card_sha256` and match the measured version through `gate_version` or an exact `by` label. G2 also binds to the installed manifest. The raw-card digest covers question edits that can keep the review fingerprint unchanged. The normal pipeline still checks gate receipts and reviewer eligibility.

The owner veto list at `tools/knowledge/pipeline/veto.txt` accepts one card ID per line. One veto or invalid result refuses the batch before any card write. The writer serializes approval runs and restores prior files on a reported write error. Verification uses isolated temporary receipt copies. The current implementation treats the completed combined-score handoff and standalone stamp as the release authority.

## Verification

- **Compile.** The approval and test modules compiled successfully.
- **Run tested.** The 27 pipeline tests passed. An isolated synthetic release ran the real five-gate verifier, verified an unchanged fingerprint with changed question text was rejected, approved one fixture through the CLI and rebuilt it with G1. The tests cover incomplete or stale proof, mismatched key, stale or wrong-version receipts, changed inputs, owner veto, invalid IDs, the write lock and rollback on a digest write failure. The safety-audit suite passed 81 tests and skipped four.
- **Live correctness checked.** Resolved the 363-fixture public round-two index from `15b7ee9`. The production `--verify` call returned exit 2 at the missing standalone release stamp. Real cards and the production digest were unchanged. A live successful approval depends on the released key and a qualifying combined score.
