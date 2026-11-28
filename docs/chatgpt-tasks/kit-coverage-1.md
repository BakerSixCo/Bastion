# Task kit-coverage-1: run the new kit retrieval-coverage eval on the emulator (branch `chatgpt/kit-coverage-1`)

**Queue:** after `kit-3-measure` (same emulator setup: the whole kit imported, Home → Rescan done). Emulator only;
one emulator task at a time. Start from Claude's branch:

```powershell
git fetch origin
git switch -c chatgpt/kit-coverage-1 origin/claude/hello-e9r4rq
```

Rules: `AGENTS.md`, `CLAUDE.md` ("Running instrumented tests": `adb install -r` + `am instrument`, **never**
`connectedAndroidTest`). No network. **Do not change retrieval code, source policy or the eval sets.** Do not
touch the owner/Claude-only zones (card/flow text, `ai/CheckedAnswer.kt`, `ai/QueryPlan.kt`, Meshtastic device
pages, route math).

## Why

`tools/model-eval/kit-coverage-v1.json` (tuning: 59 answerable + 8 unanswerable) and
`kit-coverage-v1-holdout.json` (frozen holdout: 38 + 6) were curated by Claude on 2026-11-28 from the GPU's
candidate questions. See the "Kit retrieval-coverage eval" section of `tools/model-eval/README.md`. Every
`expected_phrase` is verified word for word against the PC text cache, but **on-device extraction has never been
checked against these anchors**, and nobody has measured search on this material.

## Do

1. **Let the test take a question file.** In `KitRetrievalEvalTest`, read an optional instrumentation argument
   `questions` (`InstrumentationRegistry.getArguments().getString("questions")`), defaulting to
   `kit-questions.json`, so the sets can be run without overwriting kit-3's file. That is the only code change.
   Running with no argument must behave exactly as before.
2. Push both sets to `/sdcard/Android/media/com.bastion.terminal/` under their own names. Install the debug app
   and the test APK with `adb install -r`, then run:
   `am instrument -w -e class com.bastion.terminal.ai.KitRetrievalEvalTest -e questions kit-coverage-v1.json ...`.
   Then run the holdout the same way. Also run `RetrievalEvalTest` and `ZimRetrievalEvalTest` (they must stay
   13/13 and 14/14).
3. **Classify every MISS** from the logcat `top3` line:
   - **(a) anchor/extraction:** the expected file IS in the top 3 but the phrase did not match. Pull that passage's
     `plainText` (from the test's log, or by temporarily printing the retrieved passages) and report the
     difference, e.g. a hyphen or ligature character, or a line break inside a word.
   - **(b) search miss:** the expected file is NOT in the top 3. Report the three files returned.
4. For the unanswerable cases, report what came back (these are the wrong-answer risk cases).

## Files you may change

`android/app/src/androidTest/.../KitRetrievalEvalTest.kt` (the optional argument only) and your report. **Not** the
eval sets: if an anchor is wrong, report it and Claude fixes it through `curate_kit_coverage.py`.

## Done when

`docs/chatgpt-tasks/kit-coverage-1-report.md` is committed with: per-topic HIT/MISS for tuning and holdout,
every MISS classified (a) or (b) with evidence, the unanswerable results, and the 13/13 and 14/14 baselines.
Report holdout numbers separately and never tune on them.
