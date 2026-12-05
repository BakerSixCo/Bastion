# Task historic-fallback-1: dated sources become a fallback, not an exclusion (branch `chatgpt/historic-fallback-1`)

**Lane A (Session 1). Priority: before `kit-coverage-1`, and before `historic-enforce-1` is merged.** Build on your
`historic-enforce-1` branch:

```powershell
git fetch origin
git switch -c chatgpt/historic-fallback-1 chatgpt/historic-enforce-1
```

Rules: `AGENTS.md`, `CLAUDE.md` (`adb install -r` + `am instrument`, never `connectedAndroidTest`, never clear app
data). **Do not touch `ai/CheckedAnswer.kt` or `ai/QueryPlan.kt`.** Claude reviews this closely: it is source policy.

## Why (owner decision 2026-11-28: "We should not create coverage gaps")

`historic-enforce-1` drops historic documents from AI answers entirely. Lane B measured the cost at 3 kit hits and 1
questions-v2 hit. Lane D found 10 topics that only dated documents cover. The SOF Medical Handbook (2001) is the only
dental and veterinary source in the kit. Exclusion therefore creates coverage gaps, which the owner has ruled out.
**Fallback** keeps coverage and still stops a dated source from overriding a current one. Proven-wrong passages are
handled separately, by surgical trims.

## Do

1. In `SourceTier` (`ai/SourceTier.kt`): `HISTORIC` keeps its place after `REFERENCE` but becomes
   `usedForAnswers = true`, with the label `"historic — used only when no current source covers it"`. Add a property
   such as `val isFallback get() = this == REFERENCE || this == HISTORIC`.
2. In `SourcePolicy.preferTruth` (`ai/SourceTier.kt:79-90`), the rule that drops `REFERENCE` when an OWN/OFFICIAL
   passage strongly covers every subject term must drop **every fallback tier**:
   `!(truthCovers && items[it].first.isFallback)`. The ordering by `ordinal` then ranks historic last among usable
   tiers, and de-duplication keeps the most trusted copy.
3. Keep the filename-based historic list from `historic-enforce-1` (`assets/library/historic.json` and the
   `test_kit.py` drift check).
4. **Label it:** where the Ask screen lists an answer's sources, a historic source shows "historic: may be
   outdated" (tier label). This is UI only; `CheckedAnswer` is untouched.
5. **Tests:** in `SourcePolicyTest`/`SourceTierTest`, a historic passage is **dropped** when a current passage strongly
   covers all terms, **kept** when none does, and ranked after REFERENCE. All existing tests stay green.
6. **Device:** `RetrievalEvalTest` 13/13, `ZimRetrievalEvalTest` (report it as it stands; `zim-eval-14-1` is tracking
   the 13/14), and `KitRetrievalEvalTest`. Compare against **both** the pre-historic baseline and `historic-enforce-1`:
   the 3 lost kit hits should come back, and no case should get worse.

## Done when

`docs/chatgpt-tasks/historic-fallback-1-report.md` is committed with the diff, the tests, the three evals and the
comparison. Claude merges this branch (it includes `historic-enforce-1`) after review.
