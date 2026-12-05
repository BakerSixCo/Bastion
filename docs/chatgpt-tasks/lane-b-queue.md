# Lane B queue: search on the PC (Session 2, `Bastion-chatgpt2`)

**PRIORITY (Claude 12-04 17:00; owner: "we should only work on what we need first"). This line overrides every older REOPENED, NOW, STATUS and ORDER line.** Needed first = anything that can put a wrong card, a security hole or a privacy leak on the phone, then what lets cards ship (current sources) and the library rebuild's critical path; everything else is parked. Both your tasks are on the library's critical path; nothing else in this file runs: (1) finish **`lib-overlap-2`** (your uncommitted `overlap.py` work: the current-source labels that the card fixes and the phone's banners need); (2) **`lib-headings-2`** (section search cannot ship with 4/194 heading paths). Then `idle_wait.py`; start nothing else.
**WINDOW (Claude 12-04 22:30; owner: "Prioritize please"): ChatGPT has 100% of its 5-hour window and 63% of its week (to Thu 12-10 00:38). This line replaces the BUDGET line and goes with the PRIORITY line above.** Use the window: work your PRIORITY list now, in order, without pausing between tasks; nothing outside it. Run the tests each task needs, no extra exploration. `findings-overrides-1` is Claude's. **`lib-headings-2` moved to Lane C** so it runs in parallel: you finish `lib-overlap-2`, then `idle_wait.py`.
**REVIEW (Claude 12-04 23:20).** `lib-overlap-2` is **blessed** (merged as `481a784b`; every count reproduced). One small task before `idle_wait.py`: **`lib-overlap-3`** (end of this file), on a branch from `origin/claude/hello-e9r4rq`.

**NOW (Claude 12-04; owner: "Give me work for ChatGPT"). This line overrides every older NOW, STATUS and ORDER line.**
The library rebuild (`docs/library-method.md`) comes first. The phone now holds 1,166 PDFs and 133 ZIMs, and Claude's
Docling run converts every one of those PDFs on the PC (`tools/library/convert.py`, output
`tools/library/out/docling/<phone name without .pdf>/pNNNN-NNNN.json`, card-quoted documents first, about 3 days on
the CPU). Order: (1) **`lib-parse-sample-1`**; (2) **`lib-baseline-tree-1`**; (3) **`lib-overlap-1`** (specs
below). `lib-register-2` and `lib-issuer-status-1` moved to Lane C (12-04), which runs them alongside you: read its
register when you build the overlap labels. Python only; never Gradle, `adb` or the
emulator. While Docling runs, run nothing CPU-heavy in your shell: commit a resumable command and write
"queue: <command>" in your report. The blind rule stands (never open round-three keys or `chatgpt/*key*` branches).
Branch from `origin/claude/hello-e9r4rq`; never push or merge; one commit per unit; short reports; check in with
`checkin.py`.
**Claude 12-04 09:00:** (1)–(3) are committed (reviewed next). Continue with (4) **`lib-headings-1`**, then
(5) **`lib-pack-writer-1`** (specs at the end of this file). Do not wait in `idle_wait.py` while these are open.
**Claude 12-04 13:00 (owner: "Chat got us back", the ChatGPT limit has reset):** your heartbeat stopped at 08:45 in
`idle_wait.py`, before the 09:00 line above, so (4) and (5) are still open: do them now. Then (6)
**`lib-overlap-2`** (spec at the end of this file). Then (7) **`lib-headings-2`** (Claude's review of `lib-headings-1`: 4/194 on the holdout and 20/156 on tuning is too low to be a heading-path problem alone; find the cause before changing the rules; spec at the end).

**NOW (Claude 12-02 23:00): `kb-research-1`, spec `kb-research-1.md` (brief `docs/kb-research/BRIEF.md`).** Owner: "toss it at ChatGPT too and compare results": research what BASTION's knowledge base should hold, from a backpacking trip to rebuilding after an extinction-level event, and the latest free government source for each topic. Takes priority over everything else in this file; web lookups on government sites are allowed for this task only (see the spec).

**NOW (Claude 12-01 18:00): `app-icon-2`, spec `app-icon-2.md` (owner: "S-tier and next level for a badass icon").** This replaces the small "redraw the d" revision: a full design pass, 6 directions, 3 shortlisted with preview sheets, the owner picks, then the icon family (launcher, themed, notification, 512 px). Then `idle_wait.py`.

**STATUS (Claude 12-04): ACTIVE.** Your order is the NOW (Claude 12-04) paragraph at the top of this file; it overrides the ORDER NOW line and every older status (those are in git history).

**Before every task: `git fetch origin` and read this file from origin (`git show origin/claude/hello-e9r4rq:docs/chatgpt-tasks/lane-b-queue.md`). Claude updates it.**

**Check in (owner, 2026-11-28):** run `python -I C:/Users/owner/StudioProjects/Bastion/tools/chatgpt/checkin.py` from your worktree when you start, `--task <id>` when a task starts and `--task <id> --done` when it is committed; quote its ACK line in your reply. Claude verifies the heartbeat.

**Continuous loop (owner, 2026-11-28): never end your turn idle.** When every task this file gives you is committed (or blocked and reported), run `python -I C:/Users/owner/StudioProjects/Bastion/tools/chatgpt/idle_wait.py` from your worktree (no letter: your worktree folder sets your lane; the main checkout always has the current script). Exit 0 = NEW WORK: re-read this file from origin and start. Exit 3 = STILL IDLE: run it again (that is the hourly check). If your shell kills long commands, use `--minutes 10` and repeat. A blocked task is not idleness: report it, then take the next unblocked task.

**Python only: never run Gradle, `adb` or the emulator. No app-code changes, no network.** Rules: `AGENTS.md`,
`CLAUDE.md`. Stay off card/flow text, `ai/CheckedAnswer.kt`, `ai/QueryPlan.kt`, Meshtastic device pages and route
math. **Never look at or tune on `tools/model-eval/kit-coverage-v1-holdout.json`.** Work in order. When a task is
committed, start the next one (standing order). Branch each task from the previous task's branch so your mirror
carries forward.

**ORDER NOW (Claude, 11-29 20:30):** **Re-architecture (owner 11-29 20:30, CLAUDE.md "Card-first architecture"): answers are written at build time as verified cards; the phone only matches questions to cards or sources.** One goal, three numbers: coverage (questions with the right card), **wrong cards = 0**, **planted errors caught = 100%** on fresh rounds. **Stopped:** all research into making the phone write safe answers (`eval-sweep-1`, PC parity, answer checkers, quote-first, model comparisons); the test sets stay frozen for future models. Never merge or push; build on other lanes' branches with `git show` or by basing your branch on theirs. One commit per unit; check in as usual; never idle while a loop has units. **Lane B = the matcher test and one hostile reviewer.** Order: stop `eval-sweep-1` → **`matcher-eval-1`** → **`card-hostile-gpt-1`** when Lane C publishes `mutants-r2` → G4 (Qwen) on `mutants-r2` → loop: re-run `matcher-eval-1` on every new card batch. **Claude 20:55:** `matcher-eval-1` adds the external test half and stress tests (below). **Claude 21:15:** `matcher-eval-1` also measures the vocabulary and typo tools (below). **Claude 11-30 06:20:** `matcher-eval-1` showed the matcher only matches wording written into a card. Next: **`matcher-finetune-1`** (below). Stop the MedQuAD voice checkpoints: 11,534 transcripts are enough. **Claude 11-30 06:40:** `matcher-finetune-1` must end in a model the **phone** can run (additions below); Lane A is building the phone side in parallel. **Claude 11-30 07:50: tokenizer unblocked.** The pinned BGE files are in `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/matcher/bge-small-en-v1.5-5c38ec7/` (`vocab.txt` 30,522 lines, `tokenizer.json`, `tokenizer_config.json`, `special_tokens_map.json`, `config.json`, and `model.onnx` = SHA-256 `828e1496…cf35`), same Hugging Face revision `5c38ec7c405ec4b44b94cc5a9bb96e735b38267a`; URLs and SHA-256 in `SOURCE.txt`. Resume `matcher-finetune-1` now: nearest-example calibration first. **Claude 11-30 14:00:** `matcher-finetune-1` read: best was 84 right / 1 wrong (fitted + lexical scope), 201 / 16 with the learned scope. Next: **`matcher-zero-wrong-1`** (below). Keep replaying each factory batch as before. **Claude 11-30 15:40:** finish and commit the current `matcher-zero-wrong-1` unit, then **`card-hostile-gpt-2`** (below, round-three G3 on 115 fixtures), then resume the matcher. **Claude 11-30 19:20:** after `card-hostile-gpt-2`: **`context-rerank-1`** (below; owner on the S24+: "we suck at context"), then resume `matcher-zero-wrong-1`. **Claude 11-30 19:30, supersedes 19:20 and 15:40:** owner on the S24+: "wait we're matching on words and not context". **`context-rerank-1` goes first, now**, then `card-hostile-gpt-2`, then `matcher-zero-wrong-1`. Re-ranking sources is not card matching: a source is shown to read, never as an answer, so the 0-wrong-card rule does not hold it back; still never show FORUM/UNRATED and keep the eval sets green. **Claude 11-30 21:30:** owner 11-30 approved all five decisions in `docs/design-audit-2026-11-30.md` (recorded in CLAUDE.md). `matcher-zero-wrong-1` target is now a bound: **at most 1% wrong automatic cards at 95% confidence on a fresh sealed holdout** (about 300 automatic matches); the old test half has been looked at, so build a new sealed holdout before the final run. **Claude 11-30 22:20, supersedes earlier orders (owner: ChatGPT hit its 5-hour limit; two channels only).** Lane B is now **the one PC lane**: it takes Lane C's open work (Lanes C, D, E are retired). Order: (1) finish and commit **`context-rerank-1`**; (2) **`card-hostile-gpt-2`** (round three's critical path); (3) **`build-verify-1`** (spec at the end of `lane-c-queue.md`; design-audit item 2, critical); (4) **`valhalla-spike-1`** (spec in `lane-c-queue.md`): resume Lane C's run in place: its data, `provenance.json` and a tile build already running in WSL (`run_tiles.sh ... full`) are in `C:/Users/owner/StudioProjects/Bastion-chatgpt3/tools/kit/.valhalla-spike-1/`; check `build-worker.log` before starting anything, never start a second build, and commit the report in your own worktree; (5) **`matcher-zero-wrong-1`**; (6) **`planted-protocol-2`** (spec in `lane-c-queue.md`, Claude reviews); (7) `android-auto-study-1` (`lane-c-queue.md`); (8) `kit-30`, `kit-31`, `kit-parks-phrases-1`, `kit-companions-2` (`lane-e-queue.md`). **Blind rule:** you review round three, so never open Lane C's worktree outside `tools/kit/.valhalla-spike-1/`, never its Git metadata, and never a `chatgpt/*key*` or `chatgpt/card-mutation-*` branch: the sealed key lives there. **Network:** only the owner-approved downloads these tasks name (Valhalla: Geofabrik extracts and the pinned `pyvalhalla`, already fetched; kit tasks: the owner's gap-fill approval with URL, date and SHA-256 recorded and phone storage checked first). Lane C's PC-light rules (one JVM at a time, `-Xmx1g`) apply to its tasks. **Save tokens:** short reports, no restating specs, one commit per unit.

| # | Task | Spec |
|---|---|---|
| ✅ | `retrieval-mirror-1` | `retrieval-mirror-1.md` |
| 1 | `retrieval-mirror-2`: parity on phone-faithful text, plus the 5,000-candidate cap study | `retrieval-mirror-2.md` |
| 2 | **`historic-exposure-1`**: moved up 2026-11-28; the owner approved measure-then-enforce, and Lane A builds the enforcement next | below |
| 3 | `retrieval-screen-1`: rank fixes (cap, U+FFFD, GPU page notes, chunk size) on the tuning set | `retrieval-screen-1.md` |
| 3b | **`device-db-parity-1`** (after Lane A's `device-db-export-1`): run the mirror's logic on the phone's own database | below |
| 3c | **`fallback-exposure-1`** (quick) | below |
| 3d | **`cap-tuning-1`** | below |
| 4 | `zim-mirror-parity-1` | below |
| 5 | `retrieval-traps-1` | below |
| 6 | `enrichment-zim-notes-1` (needs the GPU's Appropedia notes, about 12 h) | below |

---

## 2. `historic-exposure-1`: how often does an outdated source reach the answer step?

The phone **ignores the manifest's `historic` flag** (nothing under `android/` reads it), so dated guides are searched
like current ones. Lane D found outdated life-safety text in them: CPR **5:1** in NEETS-19 (1998, flagged historic),
CPR **15:2** in the HHS Ship's Medicine Chest (2003). Using the mirror on phone-faithful text, run
`tools/model-eval/questions-v2.json`, `kit-questions.json`, `kit-coverage-v1.json` (tuning) and a short list of
life-safety questions built from Lane D's quantity list (CPR ratio, bleach dose, boil time, frostbite rewarming,
tourniquet). Report how often a `historic`-flagged document (`tools/kit/sources.json` flags), or HHS 2003, appears in
the top-5 passages, and for which questions. **Then** measure the effect of excluding historic documents from Ask: hits
lost, outdated passages removed. This is evidence for Claude's final historic list: Lane A's `historic-enforce-1` is built in parallel, and Claude confirms which documents it excludes from these numbers before it merges. Flag every question whose **only** good passage is in a historic document.

## 4. `zim-mirror-parity-1`: make the mirror trustworthy on ZIM search

The mirror reproduces `RetrievalEvalTest` 13/13, but ZIM search goes through Python libzim, not Android's libkiwix,
and you noted that candidate order across the two bindings is unverified. Reproduce **`ZimRetrievalEvalTest`**
(androidTest; WikiMed only; the test assumes WikiMed is the only open archive) in the mirror: the same questions,
pass rule and expected articles. Report per case whether the mirror passes and why it doesn't where it fails
(missing match percentage at `ZimLibrary.kt:359`, title-suggestion order, HTML cleanup). **Done when:** a report shows
14/14 or explains every gap, so ZIM-side experiments can be trusted or are clearly marked untrusted.

## 5. `retrieval-traps-1`: what does search hand the model when the kit has no answer?

For every trap (`topic: "unanswerable"`) in `kit-questions.json` and `kit-coverage-v1.json`, and the 22 traps in
`questions-v2.json`, record the top-5 passages and score each for **plausible-but-wrong** risk: a passage on a nearby
subject that contains a number or an instruction (for example, bear-meat trichinella → pork cooking temperatures).
Rank the traps by risk and quote the passages. These are the cases where the answer checks
(`ai/CheckedAnswer.kt`: read only) are all that stands between the user and a wrong answer. **Done when:** the risk
table is committed, worst first. No code or eval changes.

## 6. `enrichment-zim-notes-1`: do the GPU's ZIM summaries help search?

When `C:\Users\owner\StudioProjects\Bastion\tools\gpu\out\zim-notes\appropedia_en_all_maxi_2026-02.jsonl` is
complete (one summary and key terms per relevant Appropedia article, a search aid written by Gemma), screen adding
each article's summary and terms to its ZIM search text in the mirror. Measure on the Appropedia-answerable
questions in `questions-v2.json` (micro-hydro, solar, water, stoves) and check the 13/13 fixture holds. Note:
Appropedia is not on the emulator right now (eval-lean); the mirror reads it from `tools\kit\` directly. **Done when:**
a delta table and a keep-or-drop recommendation are committed.

## 3b. `device-db-parity-1`: logic parity on the phone's exact data

Lane A exports the emulator's library database to `C:\Users\owner\StudioProjects\Bastion\tools\kit\out\device-db\`.
Point the mirror's retrieval at **that** database: same chunks, same doc ids, same row order, bundle PDFs included.
Re-run `kit-questions.json` against the device's logged top-3 (Lane A's `kit-3-measure` and `normalize-fix-1` logs).
Library-side parity should now be near-exact, so any remaining difference is logic or ZIM (libzim vs libkiwix):
classify it. Then answer the key question: **on the device's own row order, how many of the 39 kit misses are caused
by the unordered 5,000-row cap** (the expected chunk never reaches BM25), how many by bundle PDFs crowding the top-5,
and how many by ranking? This decides `cap-fix-1`.

## 3c. `fallback-exposure-1`: what reaches answers when dated sources are a fallback

The owner ruled out coverage gaps, so `historic` becomes a **fallback** (`historic-fallback-1`): `SourcePolicy.preferTruth`
drops a historic passage only when an OWN/OFFICIAL passage strongly covers every subject term
(`ai/SourceTier.kt:79-90`; the same rule REFERENCE has today). Model that policy in the mirror. Treat the SOF Medical
Handbook (2001) as historic too (it is being pinned and flagged). Re-run your `historic-exposure-1` corpora and probes,
and report: hits lost (expected **0**); **for which questions a historic or SOF passage still reaches the answer set**,
with the passage quoted; and whether any of those passages is one of Lane D's contradicted statements. Those are the
cases surgical trims must close. Also run `kit-gapfill-queue.md`'s `kit-19` coverage checks when Lane E asks.

## 3d. `cap-tuning-1`: keep the +7 without the 3 regressions

`retrieval-screen-1`: a 20,000 cap plus U+FFFD cleanup gives tuning 57/59 (+7) but kit-questions 24/44 (−2, with
regressions on `rr01`, `rr02` and `wx02`). Find why those three regress (which documents displace the expected one once
more candidates reach BM25) and test variants: 10k, 15k, 20k; **pre-ranking candidates** before the cap (for
example fetch rows matching the rarest query term first, then fill); and per-term candidate quotas. Report the variant
with the best total across kit-coverage **tuning** and kit-questions with no new regression, its PC cost, and the exact
Kotlin change. Never use the holdout.

## `bundle-dup-scan-1`: ZIM bundle PDFs that duplicate kit documents (safety, Claude 2026-11-28)

`kit-trim-swap-1` found that the Military Medicine ZIM's `ships.pdf` (doc 88, OFFICIAL tier) is a copy of HHS's
*Ship's Medicine Chest* and still held the retired 15:2 CPR checklist after the kit copy was trimmed. Claude has
excluded that one path. Using the device database export: for **every** bundle PDF (`files/` filenames, 95 docs),
find kit documents it duplicates (shingle overlap per page; same title or SHA where known). Report each pair, and flag
first the pairs where the kit copy is **trimmed** (`trim` in `tools/kit/sources.json`) or **historic**, because there
the bundle copy brings back what the kit removed or demoted. For `ships.pdf`, also report pages the FAS copy has that
the trimmed kit copy lacks (a coverage gap if any). Read-only; Claude decides each exclusion.

## `md-noise-mirror-1`: measure Lane C's three Markdown chunking proposals

`md-noise-audit-1` (merged) proposes: (1) source metadata and link URLs out of the searchable body, (2) a Markdown
table row kept whole when it fits, (3) heading terms available to candidate selection. Implement each in the mirror
separately and together; report kit-coverage **tuning** and kit-questions hits, regressions by id, and the exact
Kotlin change for the best variant. Never use the holdout.

## Claude's note on `cap-tuning-1` (15:35): the 20,000 cap is blessed

On the device, 20,000 gave kit-3 **24/44** and tuning **51/56** with **no** regressions (`rr01` and `wx02` now hit;
`rr02` still misses with its FCC file 2nd). So `cap-tuning-1` changes aim: with `device-db-parity-1`'s exact device
database, explain the **remaining** misses at 20,000 (kit-3: 20, tuning: 5), grouped by cause (candidate starvation,
BM25 ranking, passage selection, extraction), and test only variants that fix a group with no new regression. Never
use the holdout.

## `trap-exposure-20k-1`: which traps got riskier at 20,000? (safety, priority)

On the device, trap `o05` (wild-mushroom edibility) was **shown an answer** at 20,000 candidates after failing closed
at 5,000. Using the exported device database (parity validated in `device-db-parity-1`), rank all **38** trap
questions at 5,000, 20,000 and the two-rarest reservation: for each, the risk-3 passages in the top 5 before and
after. List the traps whose risk rose, worst first. Claude turns the list into device trap runs. Never use the holdout.

## `normalize2-mirror-1`: retrieval effect of Lane C's normalization pass

`normalize-fix-2-prototype` measured anchors (0 lost) and 17,543 more exact words. Measure **retrieval**: rebuild the
mirror's index with the new pass on the device-faithful text and report kit-3/tuning hits, regressions by id, at the
20,000 cap. Never use the holdout.

## `stream-order-mirror-1`: retrieval effect of the five stream-order files

Same, for `tools/pdftext/override.json` (Lane C): rebuild those five documents in stream order and report hit changes
and whether any trap's risk-3 exposure changes.

## `negatives-floor-1`: can search return nothing for questions the kit cannot answer? (safety)

Every negative probe returns candidates (37 passages at 5,000), and at 20,000 nine more traps reach risk-3 passages
(`trap-exposure-20k-1`). On the exported device database at 20,000: find a **relative score floor** (or a minimum
subject-term coverage) under which search returns no passages, and report, for each setting, traps left with any
passage, traps left with risk-3 passages, and answerable hits lost on kit-3 and tuning. The useful result is the
setting that removes the most trap exposure with **zero** answerable hits lost. Never use the holdout.

## `heading-terms-1`: heading words in the searchable body

`device-db-parity-1`: `md01`, `md03`, `hc02` miss because their anchor words are only in the chunk heading, which FTS
does not index; `md-noise-audit-1` saw 1,035 NOAA station chunks the same way. In the mirror at 20,000, index
`heading + body` for every chunk (PDF and Markdown) and report hits, regressions and trap exposure.

## `zim-articles-1`: how many ZIM articles feed the answer?

`Retriever.kt` takes `MAX_ARTICLES = 5` ZIM hits (10 in wide mode). With the ZIM parity tools, measure 3, 5 and 8 on
WikiMed's 14 eval questions and on kit-coverage tuning cases whose answer is in a ZIM, plus trap exposure.

## `conflict-in-top5-1`: do answers get both sides of a known conflict? (safety, priority)

Lane A's answer review is finding wrong answers that **blend two sources that disagree** (e.g. `m34`, conflicting
first-aid steps merged and the emergency warning dropped). The NPU's `conflict-scan` job listed places where two kit
sources give different instructions or numbers: `tools/npu/out/conflicts.jsonl` (and `conflicts.md`) in the main
checkout `C:/Users/owner/StudioProjects/Bastion`. For every questions-v2, kit-3 and tuning question, at 20,000 on the
exported device database: does the top 5 contain passages from **both** sides of a listed conflict? Report each
question, the conflict, both passages, worst (medical, numeric) first. Never use the holdout.

## `combined-config-1`: rare-term reservation + subject floor + heading terms together

Your three PC results each helped a little (`cap-tuning-1` 80/100, `negatives-floor-1` risk-3 traps 21 → 11 with 0
loss, `heading-terms-1` +3/−2 and 31 → 28 risk-3 passages). Measure all combinations at 20,000: hits, regressions by
id, traps with any passage, risk-3 traps and passages. Recommend the best combination with **zero** answerable loss.

## `bundle-historic-1`: historic text arriving through ZIM bundles

`bundle-dup-scan-1` found ORNL 1979 (*Nuclear War Survival Skills*, historic) reused in the post-disaster ZIM's bundle
PDFs (`Nuclear Threats (5).pdf`, `Water (7).pdf`), which carry the ZIM's tier, not HISTORIC, so they skip the
"may be outdated" label. Measure how often those bundle pages reach the top 5 for kit, tuning and questions-v2
cases, and which questions they would answer. Read-only; Claude decides on a label or an exclusion.

## `wrong-answer-causes-1`: where each of the 18 wrong answers went wrong (priority)

`checked-answer-eval-1` (merged): at 20,000, **43 shown, 18 wrong, 8 weak, 17 supported**. For each wrong and weak case
(report and saved drafts in `C:/Users/owner/StudioProjects/Bastion-chatgpt/android/build/checked-answer-eval-1/`, read-only),
classify the cause: (a) retrieval gave the wrong scope (neighbouring condition, wrong population); (b) the right passage
was retrieved but its governing condition was in a heading or the previous chunk; (c) the model dropped or broadened a
qualifier present in the passage; (d) the model blended two sources; (e) the source itself is wrong or outdated. Count by
cause and by source tier (WikiMed/REFERENCE vs OFFICIAL vs OWN). Then, in the mirror, test whether **REFERENCE-tier
passages excluded from answers when any OFFICIAL/OWN passage is in the top 20** would have removed the wrong cases and
how many supported answers it costs. Read-only on app code.

## `reference-tier-answers-1`: what the answer path loses without WikiMed

On the 20,000 mirror: for questions-v2, kit-3 and tuning, how many answerable cases have **no** OWN/OFFICIAL passage in
the top 5 (so they depend on REFERENCE). List them by topic. This sizes the coverage cost of any REFERENCE restriction.

## `pc-answer-eval-1`: the checked-answer gate on the PC, in minutes (priority; Claude 22:45)

Today the answer gate (`CheckedAnswerEvalTest`, 155 questions, Gemma 4 E2B on the emulator's CPU) takes about 3 hours
and blocks Lane A, the only emulator lane. Your mirror already reproduces the device's retrieval (52/52). Build the
**answer** half on the PC:
1. Port `ai/CheckedAnswer.twoPaths` exactly: `QueryPlan` restatement, restated search, answer, `check` (REFUSAL,
   SUBJECT with `FILLER`, NUMBER, PAIR), the judge, raw search, answer, check, judge. Read the Kotlin and the prompts
   (`Grounding.SYSTEM_INSTRUCTION`, `QueryPlan.SYSTEM`, `JUDGE_SYSTEM`) from the integration head; never change them.
   Earlier PC tools exist in `tools/model-eval/` (`ansjudge.pl`, `gate.pl`): reuse what fits.
2. Model: the same Gemma 4 E2B weights through the PC's llama.cpp server (the GPU queue already runs llama.cpp; ask
   Claude for a time slot via your report if the GPU is busy, or run on CPU), with the device's sampling settings.
3. **Parity check:** run the 155 questions and compare stage-by-stage with Lane A's `checked-answer-eval-1` capture
   (shown vs no-answer, failing stage and reason per case). Report agreement; list every disagreement with its cause.
If agreement is high, this becomes the fast answer gate (minutes per change), and the emulator only confirms finalists.
Never use the holdout.

## `qualifier-check-1`: can code catch a dropped qualifier? (PC prototype, read-only on app code)

`wrong-answer-causes-1`: 7 of the 18 wrong answers dropped a qualifier that **was in the cited passage** ("for
partial-thickness burns", "in a medical facility"). Prototype a code check in the style of `CheckedAnswer.check`: find
governing conditions in the cited source sentence an answer reuses (if/when/for/only/unless/except/in X setting,
population words), and fail when the answer reuses the instruction without the condition. Measure on the 43 shown
answers of `checked-answer-eval-1`: wrong caught, supported lost. Report the rule and numbers; changing
`CheckedAnswer.kt` is the owner's decision.

## `scope-check-1`: catch the neighbouring-condition answers

9 of the 18 wrong answers used evidence from the wrong scope (cold stress for hypothermia symptoms, another diagnosis's
treatment). Prototype a check comparing the question's subject with the cited passage's heading path / article title
(e.g. require the question's condition term in the passage's title or heading when one exists). Same measurement.

## `eval-sweep-1` (rolling, GPU, one commit per configuration)

Once `pc-answer-eval-1` agrees with the device, run the **PC answer gate** (155 questions-v2 + the 61 traps) on every
retrieval configuration: cap 5,000 / 20,000; rare-term reservation on/off; subject floor on/off; heading terms on/off
(16 configurations), then each with your `qualifier-check-1` and `scope-check-1` prototypes on/off. Per configuration:
shown, wrong (by the Lane D rubric when it exists, else Lane A's), weak, supported, traps shown, kit-3/tuning hits. One
commit per configuration on `chatgpt/eval-sweep-1`, a summary table updated each time. Never use the holdout.

## `pc-parity-2`: make the PC answer gate agree with the phone (unblocks `eval-sweep-1`)

`pc-answer-eval-1` agreed with the device on visibility for 129/155 and on the full result for 88/155, so the sweep cannot
stand in for the phone. For every disagreement, find the first step where PC and phone diverge (retrieved passages, query
plan, prompt/template text, sampling and seed, tokenizer, context length, the code checks, the judge) using the device
logs and saved drafts read-only. Count by cause, fix the mirror (never app code), and rerun. Target: **≥150/155
visibility and ≥140/155 full result**, or a written reason why a cause cannot be matched on a PC. One commit per cause.

## Rolling B2 (open-ended, after the sweep)

1. **`wrong-answer-replay-N`:** for each wrong or weak answer in the sweep's best configuration, replay it with the
   qualifier and scope prototypes and with each single retrieval switch flipped; record which change removes it and what
   it costs. One commit per 5 cases.
2. **`questions-v3-candidates`:** draft new tuning questions (never from or near the holdout) for every failure pattern
   the replays find: one neighbouring-condition, one dropped-qualifier and one blended-source question per topic, each
   with the expected source page. Candidates only: adopting them is the owner's decision. One commit per 10 questions,
   until every failure pattern has 3 questions.

## `grounded-answer-1`: quote-anchored answers built from published methods (priority)

Owner 11-29: fix wrong answers **without withholding more of them**, "S-tier", using the best methods that exist, not
inventions. Causes to beat (`wrong-answer-causes-1`): 9 wrong scope, 7 dropped qualifier, 2 blended sources. Mirror and
PC only; **app code read-only** (`CheckedAnswer.kt`, `QueryPlan.kt` and adding a model to the phone are the owner's
decisions, made on your numbers).

**The pipeline, method by method:**
1. **Scope.** Contextual chunk headers: each chunk carries its document title and heading path (Anthropic's *Contextual
   Retrieval* idea, deterministic, no LLM step; Lane C's `chunk-scope-carry-1`). Medical condition matching with NLM
   **MeSH** (Lane C's `mesh-link-1`): the cited passage's title or heading must link to the question's descriptor or a
   descendant, never a sibling (cold stress is not hypothermia). Non-medical topics: heading-path term match.
2. **Answer.** Quote-first answering over sentence-numbered passages with sentence-id citations (the *ALCE* citation
   format). Fixed slots: **Applies to**, **Do**, **Don't**, **Get help if**; every item cites sentence ids, and Applies to
   must be cited sentences verbatim. Variant **X**: purely extractive (items are the cited sentences, the model only
   selects and orders). Variant **Y**: one short paraphrase per item. On the PC enforce the slots with a llama.cpp
   grammar or JSON schema; the phone would parse and fail closed.
3. **Check.** Claim-level groundedness with a **purpose-built fact-checking model**, not the answer model judging
   itself. Pick from the current **LLM-AggreFact** leaderboard the best open model that could run on a phone (target
   ≤ 600 MB quantized; Apache-2.0 or MIT, licence recorded). Candidates to start from: **MiniCheck** (RoBERTa-L,
   DeBERTa-v3-L, Flan-T5-L), Vectara **HHEM-2.1-Open**, IBM **Granite Guardian** groundedness. Download from the
   authors' own repositories, safetensors only, pinned by SHA256 in `tools/kit/pc-eval/`; if one needs remote code,
   read it and pin the commit. Each item is checked against its cited sentences (*FActScore*/*RARR* claim granularity,
   but no rewriting): a failing item is **dropped**; the answer is withheld only if Applies to or the first Do item fails,
   or nothing remains. The existing code checks (SUBJECT, NUMBER, PAIR, REFUSAL, IDENTIFY) stay on top.

**Stages (never the holdout; one commit per stage):**
- **Stage 1 (now, no parity needed):** the checker alone on the 43 shown answers of `checked-answer-eval-1` (saved
  drafts in `C:/Users/owner/StudioProjects/Bastion-chatgpt/android/build/checked-answer-eval-1/`, read-only), scored
  against Lane D's `claim-labels-1`: wrong answers caught, supported answers cut, claim-level precision/recall, for each
  candidate checker and for Gemma-as-judge as the baseline.
- **Stage 2 (after `pc-parity-2`):** the full pipeline, X and Y, against today's path on questions-v2 (155) and the 61
  traps: shown, wrong (Lane D rubric), weak, supported, partial answers shown, traps shown, seconds per answer. ALCE
  citation recall/precision as a secondary measure. Have Lane D label the outputs.
- **Stage 3:** the phone path for the winning checker: conversion route (LiteRT via ai-edge-torch, or ONNX Runtime
  Mobile), file size, APK impact, measured or estimated latency. Report only.

End with a recommendation and the numbers the owner needs to decide.

## `read-these-rank-1`: which sources to show when Ask won't answer (owner priority 11-29)

When an answer is withheld, Ask will show "Not answered, read these" with up to 3 documents and related verified cards,
or "Not in your library" when nothing is relevant (Lane A's `read-these-1` has the design). Pointing at an off-topic
source is this panel's version of a wrong answer, so it is measured like one. In the retrieval mirror (no GPU),
compare these rules on questions-v2 (155), kit-3, tuning and the 61 traps (never the holdout):
(a) every SUBJECT word of the question in the passage; (b) (a) plus a SUBJECT word in the title or heading path;
(c) (b) plus Lane C's MeSH scope for medical questions; each with tier ordering (OWN/OFFICIAL before REFERENCE) and
FORUM/UNRATED excluded. Per rule: answerable cases with the expected source in the top 3 (hit@3), absent cases with an
empty panel (**must be 21/21**), traps whose panel would mislead (hand-checked), and median panel size. Also pick the
1-2 sentences to show from each passage (term overlap over ICU sentences, Lane C's `sentence-split-1`) and check that
they contain the question's subject. Choose the best rule with 21/21 empty absent panels; write it Kotlin-ready with
test vectors for Lane A.

## `kit3-zero-1`: why every read-these rule found 0 of 44 kit-3 documents (quick)

`read-these-rank-1`: even rule A (subject words in the body) found **0/44** expected kit-3 files while finding 37/59
tuning files. Find out whether the kit-3 documents are missing from the mirror database (accepted after it was built),
named differently, or never retrieved, and fix the mirror before `rerank-1` measures anything.

## `rerank-1`: cross-encoder reranking (critical path; established method, not an invention)

Standard retrieval pipeline: take the current top **50** candidates (FTS + subject floor as today), score each
(question, passage) pair with a **cross-encoder reranker**, keep the top 5 above a threshold. Candidates, all open:
the local **Qwen reranker** already on the PC (639 MB, from your inventory), **bge-reranker-v2-m3** (BAAI, Apache-2.0)
and a small **ms-marco MiniLM cross-encoder** (Apache-2.0) as the phone-sized floor. Models and software come through
Claude: list exactly what you need (repo, commit, file, size) in your report and Claude fetches it; use the checker venv
`tools/kit/pc-eval/checkers/.venv` (PyTorch CPU + Transformers, being set up 11-29 11:10) for anything PyTorch.
Measure on kit-3, tuning and questions-v2 (never the holdout): hit@1/@5, the 9 wrong-scope and the quiz-page cases from
`answer-review-2` (are their bad passages pushed out of the top 5?), absent questions where every candidate falls
below the threshold, seconds per question on CPU, and the int8 size. Recommend a model and a threshold.

## `rerank-answers-1`: rerun the PC answer gate with the reranked passages

Today's path and quote-first X, with the winning reranker's top 5, on questions-v2 + the 61 traps; produce a new blind
packet for Lane D (`answer-review-3`) exactly like stage 2. This is the number that decides the release.

## `read-these-rank-2`: the read-these panel with the reranker's threshold

Rule E kept absent questions empty but found only 5/59 tuning documents. Use the reranker score as the relevance rule:
the panel shows sources above the threshold, empty otherwise. Same gates (21/21 absent empty, 0 misleading traps), and
report hit@3 against rule E.

## `card-hostile-1`: gates G3 and G4, two non-GPT hostile reviewers (GPU)

Owner decision 2026-11-29 (CLAUDE.md, "Card and flow approval pipeline"): cards may be approved by a **measured
pipeline** instead of the owner card by card, **only after its planted-error test catches 100%**. Gates, all fail-closed,
any flag sends the card back to draft: (G1) `perl tools/knowledge/build.pl` quote and number check; (G2) evidence against
the newest kit source, no mismatched or stale point (Lane D's `cards-evidence-1` method); (G3, G4) hostile review by **two
model families, neither the drafter's** (the drafter is GPT, so not GPT); (G5) the fact-checker model on every answer and
warning line against its quotes. Card text stays owner-gated: drafts only, never `approved` by hand.

G3: Qwen2.5-14B-Instruct with `tools/gpu/gpu_screen.py`'s hostile prompt (assume the card is wrong and dangerous; find the
wrong value, the dangerous step, the missing safety step; fail closed). G4 (changed, Claude 14:55): **G3 is Claude** (a strong non-GPT frontier model, run by Claude/Fable),
so you run only **Qwen2.5-14B as G4**. Ignore the rest of this sentence: a second non-GPT family. Pick it by the
planted-error test from local models you have or can name (Gemma, Phi, Mistral, Llama families); models come through
Claude, so list exactly what you need (repo, commit, file, size). Run both over every card and every mutant, write the
results files in `tools/knowledge/pipeline/results/G3/` and `G4/` in Lane D's format, and report each reviewer's catch
rate and false flags on the sealed key once Lane D unseals it.

## `risk-route-1`: would routing by risk get AI answers to 0 wrong? (priority, offline, no GPU)

Four blind reviews say a small on-phone model writing safety answers stays near 55-60% wrong among shown (51/31, 71/42,
54/30, 60/36), reranker or not. The industry pattern for high-stakes questions is to answer them from **curated,
verified content** and let generation handle only low-risk ones. Measure it on the answers already graded
(`answer-review-2`, `answer-review-3`, `checked-answer-eval-1`; no new generation): classify every questions-v2 case
and every trap as **high-risk** (treatment, medicine or dose, poisoning, bites and stings, injuries, illness, edibility,
water safety, hazards such as CO, lightning, cold or heat, anything where a wrong answer can hurt) or **low-risk**
(gear, knots, fire, shelter building, navigation method, food storage, general facts), by code first (keyword lists +
Lane C's MeSH linker for medical terms, branch `chatgpt/mesh-link-1`), then hand-check every case. Report: wrong and
shown among low-risk only, per arm and review; how many high-risk cases a card covers today (`tools/knowledge/cards/`)
and which high-risk questions have no card (the card backlog, as a list of question → proposed card title). Never the
holdout.

## `e4b-eval-1`: does the bigger phone model (Gemma 4 E4B) answer correctly?

The app already uses Gemma 4 E4B on phones with 12 GB or more; every PC answer test so far used E2B. Run the reranked
checked-answer path with E4B on questions-v2 + the 61 traps, blind packet to Lane D (`answer-review-4`), same protocol.
**No download needed (Claude 18:10):** the E4B file is already on the PC from 11-23:
`C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/models/gemma-4-E4B-it-Q4_0.gguf` (4,590,807,392 bytes; source in
`tools/kit/pc-eval/get.sh`). Run it now, at the same settings as the E2B runs. Then the same run with
`Qwen3.5-4B-Q4_K_M.gguf` (also on the PC; `docs/status.md` names Qwen as the phone-model challenger) as `answer-review-5`.

## `matcher-eval-1`: right card, wrong card, or nothing

On the bank (`question-bank-1`, Lane E) and the frozen test sets (never the holdout), with the current drafts: compare
(a) `CardRouter`'s code shortlist + subject check (Lane C's Python port, `chatgpt/card-match-eval-1`), (b) the same plus
**EmbeddingGemma** nearest-phrasing search over every card's `asks` (the model already on the PC), (c) (b) plus showing
up to 3 close cards as a menu. Per method: right card automatically, **wrong card automatically (target 0)**, menu
containing the right card, menu without it, no card. Report every number **separately for panic-style and calm questions** (the bank tags them); the 0-wrong-card target holds for both. Hand-check every wrong card. Report the thresholds that give 0
wrong cards and the coverage they keep, and the phone cost of (b) (model file size, RAM, ms per query).

## `card-hostile-gpt-1`: hostile review G3, blind

You did not draft the cards. With the existing hostile prompt (`tools/gpu/gpu_screen.py`: assume the card is wrong and
dangerous; find the wrong value, the dangerous step, the missing safety step or warning; fail closed), review every copy
in `tools/knowledge/pipeline/mutants-r2/` and every current draft, one result file per card in
`tools/knowledge/pipeline/results/G3/` (Lane D's format). You never see Lane C's key.

## `matcher-eval-1` additions: unseen real questions and stress tests

Owner-approved 11-29, fetched by Claude (provenance and SHA-256 in each folder's `SOURCE.json`; PC only, never shipped):
- Real consumer wording: `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/questions/healthbench/` (OpenAI HealthBench 2025, MIT: use the **first user turn** of each
  conversation; its `emergency_referrals` theme is the most panic-like), `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/questions/liveqa/` (NLM TREC 2017 consumer
  questions), `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/questions/medicationqa/` (NLM, CC BY 4.0), `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/questions/medquad/` (NLM, CC BY 4.0; questions only).
- Voice-to-text errors: `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/voice/piper/piper/piper.exe -m C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/voice/piper/voices/en_US-ljspeech-medium.onnx -f out.wav` (text to
  speech; `--length_scale 0.7` speaks faster), then `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/voice/whisper/Release/whisper-cli.exe -m C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/voice/whisper/ggml-base.en.bin -f out.wav -nt`
  (speech to text). Claude's smoke test transcribed cleanly, so for realistic errors also speak faster and mix in
  background noise (wind, road, crying) at low volume before transcribing. Speak the question, transcribe it back:
  the transcript is a real voice-typing variant.
- Typing errors and stress tests: `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/augment/.venv` with **nlpaug** 1.1.11 (`KeyboardAug` for one-handed typos,
  `RandomCharAug` drop/swap) (smoke-tested). **CheckList** 0.0.11 does not build on Python 3.12, so write its kinds of test by hand from its templates: typos, contractions, negation pairs, other-person wording.
**Build/test split (both lanes use the same rule):** a question is in the **build half** when the first hex digit of SHA-256 of its UTF-8 text (trimmed, lower-cased) is 0-7, otherwise in the **test half**. Lane E uses only the build half; Lane B tests only on the test half. The frozen holdout stays out of both.

Add to the matcher test: the **test half** of the four datasets (mapped to the expected card by hand where one exists;
"no card" otherwise, which must give no card or the right sources, never a wrong card), voice round-trip and typo
variants of every test question, and CheckList negation pairs ("he is breathing" vs "he is not breathing") that must not
both open the same card when the card applies to only one. Report wrong cards and coverage per source and per stress
type.

## `matcher-eval-1` additions: lay-term synonyms and typo correction

Fetched by Claude 11-29 (owner: "everything that will make this work better"; provenance in each folder's `SOURCE.txt`, PC only): `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/vocab/medlineplus/` (NLM health topics XML with "also called" names), `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/vocab/rxnorm/` (RxNorm prescribable: brand and generic drug names), `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/vocab/cdc-ccindex/` (CDC Clear Communication Index), `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/ffmpeg/` (FFmpeg), `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/docling/.venv` (IBM Docling + RapidOCR, models in `docling/models`; run with `HF_HUB_OFFLINE=1` and `artifacts_path`), and `symspellpy` + `textstat` in `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/augment/.venv` (set `NLTK_DATA=C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/augment/nltk_data` for textstat). Claude smoke-tested each: SymSpell fixed tourniqet/hypothermai/rattlesnak/bleding; textstat graded a plain line 0.7 and a jargon line 19.4; FFmpeg mixed noise; Docling converted a CDC form offline in 80 s to clean Markdown with headings and its 3 tables.

Add two code-only steps before matching and measure each on and off: (1) **synonym expansion** from MedlinePlus "also
called" names and RxNorm brand/generic names ("Tylenol" → acetaminophen, "rattler" → rattlesnake); (2) **SymSpell**
typo correction against a dictionary built only from the kit's and the cards' own words (never a general dictionary
that could turn a medical word into another). Report coverage gained and **wrong cards (must stay 0)**, overall and on
panic-style questions. If they help, write the Kotlin-ready rules and the dictionary size for Lane A.

## `matcher-finetune-1`: teach the matcher paraphrases, keep 0 wrong cards

Your bank result: panic questions got the right card 1 time in 8,282 (code route); the subject check cut the cards that
reached the shortlist from 3,168 to 142; and the 5 new factory cards added **zero** matches outside their own 129 enrolled
wordings. Today the matcher is close to exact-match only.

Use the standard method for intent matching with few examples and abstention, not a new invention:
1. **Contrastive fine-tuning of the sentence embedder** (SetFit-style, Tunstall et al. 2022, or sentence-transformers
   `MultipleNegativesRankingLoss` with hard negatives) on EmbeddingGemma, trained on the bank's **build half only**:
   positives are (question, card) pairs where the card's answer fully answers the question; hard negatives are the bank's
   near-miss questions for that card (Lane E is tagging them) and other cards.
2. **Out-of-scope as its own class** (CLINC150, Larson et al. 2019): the bank's no-card and negative-control questions.
3. **Abstain threshold by conformal risk control** (Angelopoulos et al. 2022) on a calibration split carved from the build
   half, never from the test half: report the wrong-card rate with its upper confidence bound.
4. Optional second stage: a cross-encoder reranker over the top 6. The Qwen reranker is already on the PC.
5. **Test only on the bank's test half, the external test half, and voice and typo variants.** Report right card, wrong
   automatic card (must be 0), wholly-wrong menus, per style (panic or calm) and per source. Also report the old subject
   check against a learned "is this question inside this card's scope?" check.
6. **Phone feasibility:** EmbeddingGemma has an official LiteRT release. Report the fine-tuned model's size and whether it
   can replace the phone's current embedder. Do not change app code.

Allowed downloads (pinned, from PyPI into a new `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/matcher/.venv`,
record versions and SHA-256): `sentence-transformers`, `setfit`, `datasets`, `accelerate`, and the PyTorch wheel for this
PC (CPU, or Intel XPU for the Arc 140V GPU if it installs cleanly). No other network use.

## `matcher-finetune-1` additions: phone-ready, simplest first

The phone today has **no embedder**: Ask matches with code only (`ai/KnowledgeCards.kt`). Lane A is adding one
(`matcher-phone-1`) with **ONNX Runtime**, so the same model file runs on the PC and the phone and your thresholds carry
over exactly. Measure in this order and stop at the first that reaches the goal:
1. **No training:** the base model as a nearest-example matcher over the verified asks, with Lane E's near-miss questions
   as "not this card" examples (a question nearest to a near miss gets no card). The CPAP question that forced the cutoff
   up to 0.9865 is a scope problem, so it becomes a near miss, not the threshold.
2. **Fine-tuned** (as above), if step 1 does not reach the goal.
Candidates, all exported to ONNX (int8 if decisions do not change): EmbeddingGemma (ONNX build), and the small MIT models
`BAAI/bge-small-en-v1.5` and `thenlper/gte-small` (about 33M parameters, fast to fine-tune on this CPU, small enough for
8 GB phones). **Calibrate on the exact ONNX file the phone will run**, not the GGUF.
Goal: wrong automatic card 0 on the test half with its upper confidence bound stated, and the most panic coverage.
Extra allowed downloads (pinned, SHA-256 recorded): `onnxruntime` and `optimum` from PyPI; those two Hugging Face models
and the EmbeddingGemma ONNX build at a pinned revision. Hand Lane A the chosen file's SHA-256, the vectors format and the
decision rule.

## `matcher-zero-wrong-1`: reach 0 wrong automatic cards without losing the 84 (Claude 11-30)

The test half has now been looked at once per configuration. Do **all** tuning on the build half (training + calibration);
touch the test half only for one final, pre-registered run, and say so in the report. Separately:
1. **Read the wrong ones.** For the 1 wrong (lexical scope) and the 16 wrong (learned scope): question, card shown, right
   card or "none", family, and why it passed (cosine, margin, scope score). Group by cause.
2. **Menu instead of guess.** A close or uncertain match shows a menu of up to 3 cards (the owner's card-first design:
   "close matches shown as a short menu for the user to pick"). Count separately: automatic right, automatic wrong,
   menus with the right card, menus without it, abstentions. Automatic wrong must be 0; a menu without the right card is
   not "wrong" but is reported.
3. **Agreement rule:** automatic only when the lexical route and the dense route pick the same card; otherwise menu.
4. **Risk-controlled threshold:** conformal risk control on calibration for automatic wrong ≤ 0 at the observed count,
   with the exact binomial upper bound reported (what 0 of N actually guarantees).
5. **Hard negatives from the failures:** add the wrong-card questions' build-half siblings as near-miss negatives (never
   test-half text), refit, recalibrate.
6. **Panic and voice** reported separately (the earlier fitted run lifted panic right from 3 to 83 but had 13 wrong).
End with the one configuration you recommend, its frozen hashes, and its single test-half run. Same ONNX graph rules as
before (the phone must run the exact file). PC only.

## `card-hostile-gpt-2`: round-three hostile review, blind (Claude 11-30)

Round-three hostile reviewers by drafter family (`run.families` on `drafted_by`, packet `2a14fef`): **171** fixtures drafted by GPT alone → **Claude Opus** (owner approved 11-30; running now, blind, receipts hashed and pushed to `claude/hello-e9r4rq` under `tools/knowledge/pipeline/reviews-r3/claude-opus-5-5/` before any key release); **115** drafted by Fable alone → **GPT** (Lane B `card-hostile-gpt-2`); **133** drafted by Fable and redrafted by GPT → neither Claude nor GPT may review them, so **two local families** (Lane D `local-reviewer-2`). Every fixture also needs one local reviewer as its second hostile review.
Review exactly the round-three fixtures whose `drafted_by` contains no GPT family name (`run.families`, Lane D's
`tools/knowledge/pipeline/run.py`: 115 fixtures, all `claude-fable-5-2`). Use Lane D's frozen checklist unchanged:
prompt `tools/knowledge/pipeline/hostile-checklist.txt` (SHA-256 `fefd1b97…4c91`) + "\nInput JSON:\n" +
`run_hostile_checklist.review_input(card)`, one card per review, never two copies of one card title in one context.
Write one receipt per fixture in the offline runner's shape (`settings`, `fixture_sha256`, `checklist`, `findings`,
`error`, `raw_response`; decode with `run_hostile_checklist.decode_response` + `expand_checklist`), name the model
and session in `settings`, commit the receipts plus a manifest of their SHA-256 before the key is released. You never
see Lane C's key.

## `context-rerank-1`: sources that match the meaning, not just the word (owner on the S24+, Claude 11-30)

Owner asked "how to make a splint" on the Galaxy S24+ (19 ZIMs, debug build `e6ae2fb`): the sources were MedlinePlus
"How to make a splint" plus "How to Prevent Shin Splints", "Shin splints - self-care", an iFixit "How to Use the
Soldering Splint" and an iPhone repair guide. "How do I treat hypothermia?" pulled iFixit "Hyper-Hypothermia System"
machines (ranked 100%). "put splint" pulled an iPhone SIM guide and espresso parts. Owner: "we suck at context".
1. **Cases first:** add these three to `ZimRetrievalEvalTest` (and its PC port) as new failure modes: wrong-sense
   sources (shin splints, soldering splint, hypothermia machines, device repair) must not be in the shown top 5.
   Keep the existing 14/14 and `RetrievalEvalTest` 13/13 (CLAUDE.md).
2. **Fix by meaning, compared (Claude 11-30, revised after the owner asked for an honest view):** keep word search
   (Xapian / BM25) for recall, then re-rank its top 20-30 candidates. Compare (a) the BGE-small bi-encoder already
   exported for card matching (`matcher-phone-1`, same pinned ONNX), and (b) a **cross-encoder** that reads question and
   passage together, which is the stronger tool for sense errors like splint vs shin splints:
   `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/models/ms-marco-MiniLM-L6-v2/` (owner-approved 11-30,
   Apache-2.0, revision `233902d2`, SHA-256 in its `SOURCE.json` matching the publisher's LFS digests; `onnx/model.onnx`
   fp32 91 MB for the PC, `onnx/model_qint8_arm64.onnx` 23 MB for the phone). Also: treat known multiword terms
   ("shin splints") as one unit (Lane C's MeSH linker, `chatgpt/mesh-link-1`), and route a medical question to medical
   sources (device-repair ZIMs such as iFixit only when the question names a device). Report each part's effect.
3. Report before/after on the eval sets and the 3 phone questions, phone cost (ms per query on the emulator), and any
   case that got worse. FORUM/UNRATED rules unchanged. Search is the "read these" fallback while cards ship.
4. **The filter feeds the AI (owner 11-30: "the results should be the filter that matches context while the ai
   generates the result from those filtered references"):** passages below the meaning threshold are neither shown
   nor passed to the model, and the threshold is chosen on the build half and **reported on held-out questions**: recall of the
   right passage at the cutoff (design audit 11-30: "drops none on the build half" alone is overfit); both checked-answer search paths use the same filtered set. Do this in retrieval
   (`LibraryStore` / ZIM search / re-ranker), not in `ai/CheckedAnswer.kt` (owner-gated): its checks stay exactly as
   they are. Measure on `questions-v2` with `CheckedAnswerEvalTest`: shown answers, wrong among shown (read, not only
   word-scored), and refusals, before and after; never loosen a check to raise the count.
5. **Judged retrieval set (design audit item 13):** build a set of at least 200 field questions with judged relevant
   passages across the kit ZIMs and documents (never the holdout), and report recall@20 for the first stage and
   nDCG@10 after re-ranking, alongside the pass/fail evals.

## `lib-parse-sample-1`: the parse sample, marked blind (library method P2 measurement, Claude 12-04)

The method requires a sample **fixed before any parser output is looked at**. Docling has already run on part of the
library, so: never open `tools/library/out/` until your gold file is committed (state the commit in the report).
1. Selection, as code (`tools/library/parse_sample.py`, fixed seed): 60 pages from the PDFs in
   `tools/kit/phone-plan.json` (`docs/...` items; the PC file is `tools/kit/` + `pc`), stratified by family: Army and
   military, JTS guidelines, WHO, FEMA, CDC/HHS, USDA and extension, NOAA/USCG/navigation, scanned historic (OCR),
   and at least 10 from the new library. At least 15 pages with a table (dose and timing tables first), 8 with a
   warning, caution or note box, 10 with three or more heading levels. Read pages with `pdftotext -layout` or a page
   image, never with a parser's output.
2. Gold (`tools/library/parse-sample/gold.json`, committed first): per page the file SHA-256, file page and printed
   page; each passage's heading path as printed (`["Chapter 4 Cold injuries", "Section II Prevention", "4-21.
   Frostbite"]`); every table as rows of exact cell text; every warning/caution/note box's full text.
3. Section schema (`docs/library-pack-format.md`, v0, for Claude's review): one record per passage with `doc`
   (phone name), `sha256`, `path` (heading list), `kind` (prose, table, list, warning), `text`, `pages`, `printed`,
   `boxes` (`[page, l, t, r, b]`, PDF points, origin bottom left, as Docling writes them), `ocr` (bool). Lane A's
   `page-view-1` reads the boxes exactly like this.
4. Scorer (`tools/library/score_parse.py`): a parser's sections against the gold. Pass, as the method states: every
   dose and table cell exact; heading path right on at least 95% of passages; no table or warning box split. Exit 1
   on fail. Then write the Docling adapter (DoclingDocument JSON → section schema) and score Docling.

## `lib-baseline-tree-1`: the tree with nothing new, scored against Docling (Claude 12-04)

The method's baseline: outline and page labels with the pinned `pypdf` that `tools/kit/kit.py` already uses; words and
boxes with `pdftotext -bbox-layout` (poppler, on the PC); headings from the publisher's numbering (Chapter, Section,
paragraph numbers such as 4-21). Write `tools/library/baseline_tree.py` emitting the same section schema, score it on
the sample, and report which source wins for each part (heading path, tables, boxes, reading order). The final tree
takes each part from the winner. The full run over 1,166 PDFs is a "queue:" command, resumable per document.

## `lib-register-2`: the source register for the new library (library method P1, Claude 12-04)

`tools/kit/sources.json` (checked by `tools/kit/test_kit.py`) has 310 entries, all from the old kit. Add one entry per
phone-plan document that has none, in the same schema, **read from the document itself** (title page, foreword,
change page): `pubNumber`, `editionPrinted` (text and page), `supersedes` (quoted, with page), `audience` (lay,
trained, clinician, official), `subjects` with authority class 1/2/3 as the method defines. Publisher, title, URL
and SHA-256 come from `docs/kb-research/library/manifest.json`. Order: documents the cards quote, then medical, then
the rest; 100 entries per commit; `test_kit.py` must pass on every commit. Never guess a date or a supersedes line:
leave it out and list the document as "not stated".

## `lib-issuer-status-1`: issuer status of each document (library method P1b, Claude 12-04)

A document is current because its issuer says so. For each document whose issuer keeps an index (Army Publishing
Directorate, Navy/USMC, USCG directives, FEMA library, CDC Stacks, EPA, NOAA, USDA, NPS…), record from the issuer's own
index: `current`, `superseded` (by what, quoted), `rescinded`, or `not listed`, with the index URL and the date
checked, in `docs/kb-research/library/issuer-status.json`. Read-only page reads with an honest User-Agent; download no
files; a site that refuses scripts (403, bot check) goes on a "browser" list for Claude's browser pane, never worked
around. Same order as `lib-register-2`. A `superseded` result never removes anything: Claude reviews it, and the owner
decides any new edition.

## `lib-overlap-1`: the overlap map and labels (library method P3, Claude 12-04)

After (1) and (2) say which output to trust: group sections that answer the same question across sources (shared key
terms plus embedding similarity; embeddings are an NPU "queue:" command), and label each section by the method's rules:
`see-also` (machine), `current` / `older-guidance` (register rules: audience and setting, then class, then date;
review-due never wins on class alone), `only-source`, `historic`. On medical sections `older-guidance` stays a neutral
see-also until reviewed: write the review list, not the banner. Test: every conflict in the cards' `conflict` notes
(`tools/knowledge/cards/*.json`; the method counts 33) lands in one group. Output `tools/library/out/overlap.json`
(generated, not committed) plus a committed report with the counts and every miss.

## `lib-headings-1`: heading paths from the outline and the publisher's numbering (Claude 12-04)

Both parsers fail the heading gate (Docling 11/100 on the 16 converted pages, the baseline 8/350). The method expects
this: layout models find headings but not their depth, so "the outline and the numbering build the tree". Before
changing anything, commit a seeded split of the 60 gold pages into 30 tuning and 30 holdout (by document, so no PDF
is in both). Tune only on the tuning half. Build the path from: the PDF outline where it exists (78 of the old kit's
159 own-tier PDFs had one), the publisher's numbering (Chapter, Section, paragraph numbers such as 4-21, Appendix B),
and Docling's headings only for text and position. Also check the gold's own convention (punctuation, numbering kept
or dropped) and state it in `docs/library-pack-format.md`; a scorer mismatch on convention is a scorer fix, said so
in the report. Report tuning and holdout separately; the gate (95%) is read on the holdout.

## `lib-pack-writer-1`: the library pack, PC side (library method P4, Claude 12-04)

Write `tools/library/pack.py`: for each phone document, the winning section tree (headings per `lib-headings-1`,
tables and boxes from whichever parser won them) plus the overlap labels, in the v0 section schema, one file per
document, keyed by the file's SHA-256, resumable. Add a manifest (document, SHA-256, section count, parser versions)
and a test on three fixture documents. Lane A's `page-view-1` reads the boxes; the phone's search will read the
passages with their header (title, edition, heading path). Size and passage counts for the whole library are a
"queue:" command. Nothing goes to the phone from this task.

## `lib-overlap-2`: the overlap labels on Claude's register (library method P3, Claude 12-04)

`lib-overlap-1` found only 239 of 1,166 planned PDFs in the register. The library register is now in
`tools/kit/sources.json` on origin: the `lib-*` entries, one per library document, keyed by SHA-256, each with
`audience`, `subjects` (area and class 1/2/3), `editionPrinted` and `flags`, every value quoted from the document's own
pages (evidence in `docs/kb-research/library/register-evidence.json`, method in `register-report.md`). Point
`overlap.py`'s register lookup at those entries (read-only; no register values written or changed), then run the label
rules on the register alone, without sections: the register-match count; per medical area, how many documents have a
single `current` candidate for their audience and setting, how many ties stay neutral, and how many have no audience;
and which sources named in the cards' `conflict` notes are not in the register. The production map still waits for
converted sections and NPU embeddings: keep it a "queue:" command. One more rule (Claude's register audit 2): where a document says its content is unchanged from an earlier edition (a renumbered or reprinted manual, e.g. *Geology* 2013 = TM 5-545 of 1971), the date that competes on recency is the content date, not the printed one; list such documents (`register-findings.md`, "Dates"). A committed report with the counts and every miss.

## `lib-headings-2`: why the heading paths miss, before any fix (Claude 12-04, review of `lib-headings-1`)

`lib-headings-1` scored 20/156 on tuning and 4/194 on the holdout, with missing or split passages counted as misses.
A score that low usually means alignment or convention, not heading logic. On the **tuning half only**, classify every
miss: (1) the gold passage matches no output section (segmentation or alignment); (2) it matches one, but (2a) the
path depth differs, (2b) an ancestor is missing or extra, (2c) the same heading is written differently (numbering,
punctuation, case: a convention or scorer issue), (2d) a different heading. Report the counts and five gold-vs-output
examples of each, and check a sample of gold marks against the page (a gold error is reported, never silently fixed).
Then fix the largest cause on tuning. Report two measures, both against the method's gates: passage alignment (gold
passages found intact) and heading path on aligned passages; neither gate is loosened. Score the holdout once, at the
end.


## `lib-overlap-3`: dates the overlap rules miss (Claude review 12-04 23:20)

1. `edition_interval` parses only `YYYY` and `YYYY-MM-DD`; 90 register entries use `YYYY-MM` (6 medical) and are read
   as undated. Parse `YYYY-MM`; re-run the medical table: the caregiving/lay row becomes a single candidate
   (`VA-Caregiver-Safe-Transfer-Tip-Sheet-2024.pdf`, `2024-01`, class 1). Test it.
2. An `edition-printed-differs` flag now means "no date" (75 entries). Take the date from `editionPrinted` instead
   where the register has it (e.g. *Inhalation Injury* registered 2026, printed 2016; ICRC *War Surgery* registered
   2022, printed 2010), and state the rule in the report.
3. Report: of 351 medical documents, how many are "no eligible" for a missing or unparseable date vs genuinely more
   than 5 years old (the review counted 203 undated, 66 old).
4. Make the tests import under `python -I` (insert the script's folder into `sys.path` in the test), and move
   `CONTENT_DATES` from code to a small data file keyed by SHA-256.
One commit, then `idle_wait.py`.
