# Task historic-enforce-1: keep `historic` documents out of AI answers (branch `chatgpt/historic-enforce-1`)

**Lane A (Session 1), right after `normalize-fix-1`.** The owner approved measure-then-enforce on 2026-11-28. Build the
mechanism now. **Claude confirms the final document list on the board, using Lane B's `historic-exposure-1`, before
this merges.** Gradle, `adb` and the emulator are yours.

```powershell
git fetch origin
git switch -c chatgpt/historic-enforce-1 origin/claude/hello-e9r4rq
```

Rules: `AGENTS.md`, `CLAUDE.md` (`adb install -r` + `am instrument`, never `connectedAndroidTest`, never clear app
data). **Do not touch `ai/CheckedAnswer.kt` or `ai/QueryPlan.kt`**: this change works upstream of them. Claude reviews
this branch closely: it is source policy.

## Why

The manifest flags 13 dated guides `historic` (`tools/kit/sources.json`; the owner's meaning is "not used for safety
steps"), but **nothing under `android/` reads that flag**. They are searched and cited like current manuals. Lane D
found the result: CPR **5:1** in NEETS-19 (1998, flagged historic) could reach an AI answer. Historic documents stay
in the kit and the Library because they are useful to read. They must not be the basis of an AI answer.

## Do (reuse the existing tier mechanism; no new path)

1. **Tier:** add `HISTORIC("historic — not used for AI answers", usedForAnswers = false)` to `SourceTier`
   (`ai/SourceTier.kt:14-19`), placed after `REFERENCE`. Fix every exhaustive `when` and any `ordinal` comparison the
   compiler or a search turns up, and say what you changed.
2. **List:** ship `android/app/src/main/assets/library/historic.json`, a sorted array of kit filenames flagged
   `historic` in `tools/kit/sources.json`. It goes in the same folder as kit-2's `exclude.json`. Generate it with a small
   PC script (for example `tools/kit/historic_list.py`, or a `kit.py historic` subcommand). Add a check to
   `tools/kit/test_kit.py` that the asset equals the list derived from the manifest, so they cannot drift.
3. **Lookup:** where `Retriever` builds library tiers (`ai/Retriever.kt:190`, currently
   `SourceTier.forProvenance(it.provenance)`), return `HISTORIC` when the document's filename is in the list, and
   the existing provenance result otherwise. Load the list once. The existing filter at `ai/Retriever.kt:93` then drops
   those passages from AI answers. Library listing, Library search and the Reader must be unchanged: a historic
   document still opens and is still found by Library search.
4. **Tests:** in `SourceTierTest`, cover `HISTORIC` not being used for answers, a listed filename mapping to `HISTORIC`,
   and an unlisted one unchanged. Add a test showing a historic document's passage is not returned by `Retriever`
   for Ask but **is** returned by `LibraryStore.search`. If the Library shows tier labels, show "historic".
5. **Device (emulator):** `RetrievalEvalTest` 13/13, `ZimRetrievalEvalTest` 14/14, `KitRetrievalEvalTest` on
   kit-3's set. **List every case that changes**: a MISS is expected where the only source is historic (for example
   land navigation from FM 3-25.26). Report them; do not hide them.

## Done when

`docs/chatgpt-tasks/historic-enforce-1-report.md` is committed with the diff summary, the tests, the generated list,
the three eval results and every changed case. Leave it for Claude's review and the list confirmation.
