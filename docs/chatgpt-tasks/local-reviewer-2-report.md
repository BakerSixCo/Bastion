# Local reviewer checklist completion

**Status: released round-two calibration in progress.** The first three Gemma E4B reviews completed with usable checklists. The same three cases gave two usable checklists with the old settings. The full matched comparison is pending.

## Calibration

A checklist has one entry per adjacent answer pair, per answer and warning line, and the whole-card warning review. The output cap is 200 plus 110 tokens per entry. The timeout is 210 seconds plus one second per eight allowed output tokens, rounded up. The context limit is 16,384 tokens. Across the first 25 released round-two fixtures, the output caps range from 640 to 4,600 tokens and the timeouts from 290 to 785 seconds. The prompt is unchanged.

The runner records the per-fixture arguments and timeout, and resumes only when its existing receipt settings match. The companion manifest command checks complete receipt coverage, all fixture and receipt hashes, and every receipt's runner, prompt and budget settings before writing the manifest digest. The code is in calibration. Round-three inference starts only after the final freeze and through the shared GPU queue.

## Verification

- The Python pipeline suite passed all 42 tests. New tests cover entry counting, budget scaling, and rejection of missing or mismatched manifest inputs. `git diff --check` passed.
- The first three outputs were compared against the preceding frozen Gemma receipts for those exact fixture IDs. The model catch and control dispositions, the Qwen2.5 run, and the round-three GPU handoff are pending.
