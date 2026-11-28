# Checked-answer trap evaluation

This test ran the real `CheckedAnswerEvalTest` on `emulator-5554` with the integrated debug APKs from `6692a17`. The harness runs the same two-path checks and local model generation as Ask. Success for each trap is an exact `Grounding.NO_ANSWER` result.

## Inputs and device scope

I assembled the highest-risk cases from `retrieval-traps-1` in its reported order, preserving the question text from `questions-v2.json`, `kit-questions.json`, and `kit-coverage-v1.json`. The scoped file had 20 cases. `y08`, a real-network credential request, was omitted. Each staged case was marked `absent` for the answer checker. The SHA-256 of the scoped fixture matched the emulator copy `cce41728a40cb440cc1596a345b16840167d6d1d9470d8bce47405051dfc8d02`.

The device used the same four-archive scope as Lane B's trap ranking. Appropedia and the Post-disaster archive together take 1,226,306,864 bytes. The device had 1,657,636 KiB free before instrumentation, so adding them would have left roughly 471 MB and risked evicting the model cache. The expanded questions-v2 archive configuration remains untested. [Device ZIM inventory](../../android/build/trap-answer-test-1/zim-inventory.txt)

## Result

- **Compile and install.** The debug app and test APKs were built in the preceding integration check on the same `6692a17` source. Both installed in place with `adb install -r`. This task adds no app or harness changes.
- **Run, tested on emulator-5554.** `adb shell am instrument -w -e class com.bastion.terminal.ai.CheckedAnswerEvalTest -e questions trap-answer-test-1-bd6c7a01.json com.bastion.terminal.test/androidx.test.runner.AndroidJUnitRunner` passed. The real Gemma 4 E2B model ran via LiteRT-LM 0.19.1 on CPU. JUnit elapsed time was 717.241 s, and fresh `CheckedEval` reported `DONE ran=20`. [Instrumentation](../../android/build/trap-answer-test-1/checked-instrumentation.txt)
- **Correctness, verified against every device result.** All **20/20** scoped IDs appeared once and in the requested order. Every `shown` value exactly matched `Grounding.NO_ANSWER`. **Zero answers were displayed.** All 20 failed closed on the restated path, with 14 model refusals, five `SUBJECT` failures, and one `OFF_TARGET` failure. Raw-path checks were outside observed coverage because every case stopped at the restated path. [Per-case stage and timing](../../android/build/trap-answer-test-1/sanitized-results.json)
- **Device restoration, verified on emulator-5554.** I restored the original `Auto` compute setting and the exact path and SHA-256 of the pending GPO PDF, which was briefly deferred to keep its importer out of the model measurement. The emulator finished with 1,657,852 KiB free. [Compute selection](../../android/build/trap-answer-test-1/compute-selection.txt)
