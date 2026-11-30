# G6 readability review for the 107-card deck

G6 is required for readiness in pipeline v2. The local run scored 107 titles and 800 answer or warning lines. It found readability issues on **100 of 107 cards**. Seven cards cleared the available checks. G6 issued **zero passes** because the AHRQ PEMAT guide was unavailable in the checked offline staging folders.

## Gate and scoring

- The review covers the visible title, answer and warnings. The CDC short-form criteria cover one main message, early placement, clear actions, plain language and usable numbers. The provisional PEMAT crosswalk also checks purpose, logical order, action steps and arithmetic. Publication requires the reference files to match the recorded digests and every applicable checklist item to pass.
- Flesch–Kincaid grade checks use offline textstat 0.7.13. A displayed answer or warning line fails above grade 8 or 35 words. The word limit is a local readability threshold for one displayed chunk. The title receives a measured grade and a separate plain-language review. These are screening thresholds for a reader under time pressure.
- Every receipt records the raw card SHA-256, official fingerprint, gate version, per-line grades and checklist reasons. G6 fails on an absent receipt or an exact-byte mismatch. The release verifier now requires the six-gate suite.

| Result | Count |
| --- | ---: |
| Answer or warning lines above grade 8 | 461 |
| Answer or warning lines above 35 words | 135 |
| Cards with a grade or length issue | 95 |
| Cards with a checklist issue | 54 |
| Cards with at least one local issue | 100 |
| Cards with no local issue | 7 |

Examples for Lane E include anaphylaxis A1, where a long recognition list precedes the emergency instruction, water-bleach A5, where the reader has to calculate the changed amount, and the emergency sanitation title, where the displayed hand-hygiene step covers a narrower purpose. The individual receipts in `tools/knowledge/pipeline/results/G6/` contain the complete positional findings.

## Verification

- **Compile.** The Python gate and verifier modules loaded successfully.
- **Run tested.** The G6 CLI scored the 107-card deck pinned by overlays `24408e8`, `04e1c6f`, `bce2824`, `dbecb5d` and `6b49470`. All 34 pipeline tests passed. The safety-audit suite passed 81 and skipped four. Three exact cards ran through the six-gate pipeline with G6 present and flagged. The production approval verification stopped at the missing v2 release stamp.
- **Correctness checked.** Reproduced 107 official fingerprints and checked every G6 receipt through the gate reader against the matching raw hash. CDC's staged modified score sheet matched SHA-256 `b0b7c1c7d7141c79d625be5e7cd938c0d5be342c3f44bbd44fd6d560978c0971`. The validated checklist input is `tools/knowledge/pipeline/.mutation-private/g6-1/review.json` in the Lane D worktree, SHA-256 `18e846cf0492663ea801a7c45a11e3a640e0421c18ed1f11932da45455b0614f`.
- **Pending.** The provisional PEMAT crosswalk needs validation against the offline AHRQ guide. The Python runner carries the line-specific findings. The existing review-page exporter displays a general needs-fix note for a G6-only failure. Reader testing was outside scope.
