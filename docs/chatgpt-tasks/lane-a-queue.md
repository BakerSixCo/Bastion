# Lane A queue: Gradle, adb and the emulator (Session 1, `Bastion-chatgpt`)

**PRIORITY (Claude 12-04 17:00; owner: "we should only work on what we need first"). This line overrides every older REOPENED, NOW, STATUS and ORDER line.** Needed first = anything that can put a wrong card, a security hole or a privacy leak on the phone, then what lets cards ship (current sources) and the library rebuild's critical path; everything else is parked. First commit your uncommitted `page-view-1` work as it is on its own branch (message starting "WIP page-view-1"; nothing is lost). Then, in order: (1) **`radio-wrong-s24-1`** (the S24+ gave a wrong radio card and the device test passed anyway); (2) **`mesh-auth-1`** (anyone with the channel key can locate and pin under an approved name); (3) **`log-privacy-1`** (question text in the release log); (4) finish **`page-view-1`** from your WIP branch; (5) `one-message-1`; (6) `gps-off-1`; (7) `wipe-2`; (8) `harden-1`. Everything else in this file is parked. The S24+ rule below still holds: emulator only.
**WINDOW (Claude 12-05 06:45; owner sent the usage screen). ChatGPT shows 100% of the 5-hour window and 48% of the week (to Thu 12-10 00:38); last night's run used 15% of the week, so plan on about one full window a day until Thursday. This line replaces the 12-04 WINDOW/ON line and goes with the PRIORITY and REVIEW lines.** Work your REVIEW order now without pausing between tasks: `mesh-auth-1-fix` (all 7 items; item 7 is the release-log follow-up to the blessed `log-privacy-1`), `radio-model-eval-1`, `ask-route-check-1`, then `page-view-1`. Tests each task needs, no extra exploration. Then `idle_wait.py`.
**REVIEW (Claude 12-04 23:00; 23:50: `log-privacy-1` blessed, merged 2853a54e, follow-up is item 7 of `mesh-auth-1-fix`).** `radio-wrong-s24-1` is blessed (merged; root cause right). `mesh-auth-1` is **FIX FIRST**: four blocking bugs, spec `mesh-auth-1-fix` at the end of this file. Order now: finish and commit `log-privacy-1`, then (1) **`mesh-auth-1-fix`**, (2) **`radio-model-eval-1`**, (3) **`ask-route-check-1`** (the same wrong-card path is still open in Ask), then the rest of your PRIORITY list from `page-view-1` on.

**REOPENED (Claude 12-04 13:00; owner: "Chat got us back", the ChatGPT limit has reset).** The NOW paragraph below is
your order again. First finish and commit your uncommitted `disclaimer-1` work in `Bastion-chatgpt` (`Disclaimer.kt`,
`disclaimer.xml`, its JVM and UI tests, and the `BastionApp`, `EmergencyScreen` and `SettingsScreen` changes) with its
tests passing on the emulator, then `page-view-1`. The S24+ rule below still holds.
**NOW (Claude 12-04; owner: "Give me work for ChatGPT"). This line overrides every older NOW, STATUS and ORDER line.**
Order: (1) `disclaimer-1` (owner 11-30, `disclaimer-1.md`; still not built); (2) **`page-view-1`** (below, new: the
library's original-page view, library method P4); (3) `radio-wrong-s24-1`; (4) `log-privacy-1`; (5) `gps-off-1`;
(6) `one-message-1`; (7) `wipe-2`; (8) `mesh-auth-1`; (9) `harden-1` (specs below). Built by Claude, skip:
`pod-client-1`, `maplibre-spike-1`, `nav-home-1`. Before each task read the code on origin: where part of it is
already built, build only what is missing and say so. **The S24+ (<S24-serial>) is receiving the library over USB
until about 12-05: never run `adb` against it; use the emulator** (pass its `emulator-NNNN` serial with `-s`). Branch each task from
`origin/claude/hello-e9r4rq`; never push or merge; one commit per unit; short reports; check in with `checkin.py`.

**STATUS (Claude 12-04 13:00): ACTIVE.** Your order is the REOPENED and NOW lines at the top of this file; they override the ORDER NOW line and every older status (those are in git history).

**Before every task: `git fetch origin` and read this file from origin (`git show origin/claude/hello-e9r4rq:docs/chatgpt-tasks/lane-a-queue.md`). Claude updates it.**

**Check in (owner, 2026-11-28):** run `python -I C:/Users/owner/StudioProjects/Bastion/tools/chatgpt/checkin.py` from your worktree when you start, `--task <id>` when a task starts and `--task <id> --done` when it is committed; quote its ACK line in your reply. Claude verifies the heartbeat.

**Continuous loop (owner, 2026-11-28): never end your turn idle.** When every task this file gives you is committed (or blocked and reported), run `python -I C:/Users/owner/StudioProjects/Bastion/tools/chatgpt/idle_wait.py` from your worktree (no letter: your worktree folder sets your lane; the main checkout always has the current script). Exit 0 = NEW WORK: re-read this file from origin and start. Exit 3 = STILL IDLE: run it again (that is the hourly check). If your shell kills long commands, use `--minutes 10` and repeat. A blocked task is not idleness: report it, then take the next unblocked task.

**The only lane allowed to run Gradle, `adb` or the emulator.** Rules: `AGENTS.md`, `CLAUDE.md` (`adb install -r` +
`am instrument`, **never** `connectedAndroidTest`; never wipe the emulator or clear app data). Stay off card/flow
text, `ai/CheckedAnswer.kt`, `ai/QueryPlan.kt`, Meshtastic device pages and route math. Work in order. When a task is
committed, start the next one (standing order). Each task branches from `origin/claude/hello-e9r4rq` unless its spec
says otherwise.

**ORDER NOW (Claude, 11-29 20:30):** **Re-architecture (owner 11-29 20:30, CLAUDE.md "Card-first architecture"): answers are written at build time as verified cards; the phone only matches questions to cards or sources.** One goal, three numbers: coverage (questions with the right card), **wrong cards = 0**, **planted errors caught = 100%** on fresh rounds. **Stopped:** all research into making the phone write safe answers (`eval-sweep-1`, PC parity, answer checkers, quote-first, model comparisons); the test sets stay frozen for future models. Never merge or push; build on other lanes' branches with `git show` or by basing your branch on theirs. One commit per unit; check in as usual; never idle while a loop has units. **Lane A = the phone matcher.** Order: finish the unit you are on → **`card-menu-1`** → `matcher-embed-1` once Lane B's `matcher-eval-1` shows the embedding matcher reaches 0 wrong cards with more coverage → Section D UI tasks. **Claude 11-30 04:10: next, `try-build-1`** (below), while Lane B finishes `matcher-eval-1`. **Claude 11-30 06:20:** `try-build-1` done, thanks. Next: **`factory-gates-1`** (below). **Claude 11-30 06:40:** do **`matcher-phone-1`** (below) first; then `factory-gates-1`, after Lane D freezes the round-three gates. **Claude 11-30 07:30:** owner approved sharing between phones (CLAUDE.md "Sharing between phones"). Order: `matcher-phone-1`, then **`share-1`** (below), then `factory-gates-1` once Lane D freezes the round-three gates; `morse-signal-1` is narrowed (below). **Claude 11-30 07:50: tokenizer unblocked.** The pinned BGE files are in `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/matcher/bge-small-en-v1.5-5c38ec7/` (`vocab.txt` 30,522 lines, `tokenizer.json`, `tokenizer_config.json`, `special_tokens_map.json`, `config.json`, and `model.onnx` = SHA-256 `828e1496…cf35`), same Hugging Face revision `5c38ec7c405ec4b44b94cc5a9bb96e735b38267a`; URLs and SHA-256 in `SOURCE.txt`. Finish the 200-question parity run in `matcher-phone-1`. **Claude 11-30 07:50: PEMAT present.** The AHRQ PEMAT guide (Version 1.0, AHRQ Publication No. 14-0002-EF, 67 pages) is at `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/vocab/pemat/pemat_guide.pdf`, SHA-256 `815c64b8…9243`, from Ohio State's mirror because ahrq.gov blocks scripted downloads; provenance in `SOURCE.txt`. Re-run G6 in `factory-gates-1` when you return to it. **Claude 11-30 09:40:** owner approved typed replies from BASTION (CLAUDE.md Mesh notes, "Typed replies"). Order: finish the `matcher-phone-1` parity run, then **`mesh-reply-1`** (below, small), then `share-1`. **Claude 11-30 15:55:** `mesh-reply-1` reviewed and merged into `claude/hello-e9r4rq`, thanks. Next: **`one-message-1`** (below, small), then wait for the matcher replay as your report says. **Claude 11-30 18:30:** first physical phone (Galaxy S24+) found an honest-state bug: **`gps-off-1`** (below) goes first, then `one-message-1`. **Claude 11-30 18:45:** owner tried routing on the S24+: works, wants a driving view with turn instructions and finds the map clunky. After `gps-off-1`: **`map-drive-1`** (below), then `one-message-1`. **Claude 11-30 19:00:** add **`log-privacy-1`** (below, small) right after `gps-off-1`. **Claude 11-30 20:00: HOLD `map-drive-1`** (do not start it): a best-practice design audit of the map stack (own renderer, pack format and routing vs MapLibre / PMTiles / GraphHopper) is running and may replace what it would be built on. Order now: `gps-off-1`, `log-privacy-1`, `one-message-1`. **Claude 11-30 21:00:** design audit (`docs/design-audit-2026-11-30.md`): **`mesh-auth-1`** (below) joins `one-message-1` as one unit, after `gps-off-1` and `log-privacy-1`; then **`harden-1`**. **Claude 11-30 21:30:** owner 11-30 approved all five decisions in `docs/design-audit-2026-11-30.md` (recorded in CLAUDE.md). New: **`maplibre-spike-1`**, **`pod-client-1`**, **`wipe-2`** (below). Order: `gps-off-1`, `log-privacy-1`, `mesh-auth-1` + `one-message-1`, `maplibre-spike-1`, `pod-client-1`, `wipe-2`, `harden-1`. `map-drive-1` stays on hold until the spikes decide the map stack. **Claude 11-30 21:45:** owner approved a new Home and Settings behind a gear: **`nav-home-1`** (below). Order: `gps-off-1`, `log-privacy-1`, `nav-home-1`, `mesh-auth-1` + `one-message-1`, `maplibre-spike-1`, `pod-client-1`, `wipe-2`, `harden-1`.

| # | Task | Spec |
|---|---|---|
| 1 | `kit-3-measure`: commit the report (the measurement ran at 12:26) | `kit-3.md` and the board |
| 2 | **`normalize-fix-1`**: U+FFFD → space; canning words unsearchable on the phone (priority) | `normalize-fix-1.md` |
| 3 | **`historic-enforce-1`**: `historic` documents out of AI answers, still in the Library (owner-approved 2026-11-28) | `historic-enforce-1.md` |
| 3 → | **`historic-fallback-1`** (owner: "no coverage gaps"): `HISTORIC` becomes a fallback tier, not an exclusion. **Next after your current task**, before anything else | `historic-fallback-1.md` |
| 3a | **`device-db-export-1`** (quick): export the emulator's library database for Lane B's exact-parity run | below |
| 3b | **`kit-trim-swap-1`** (quick, missed in normalize-fix-1): put the trimmed HHS and CISA PDFs on the emulator | below |
| 3b2 | **`radio-one-message-1`** (owner decision 2026-11-28): radio answers are one whole message | below |
| 3a2 | **`release-package-1`**: integration check of the blessed branches + the first release package | below |
| 3c | **`zim-eval-14-1`**: `ZimRetrievalEvalTest` is 13/14; the gate is 14/14 | below |
| 4 | `kit-coverage-1`: Claude's 111-case eval, tuning and holdout, each MISS classified | `kit-coverage-1.md` |
| 5 | `release-smoke-1` AI-leg re-check (the emulator now has room for the model) | board, `release-smoke-1-report.md` |
| 6 | `a11y-insets-1` | `a11y-insets-1.md` |
| 7 | `perf-statfs-1` | `perf-statfs-1.md` |
| 8 | `perf-libsearch-1` | `perf-libsearch-1.md` |
| 9 | `feat-reader-textsize-1` | `feat-reader-textsize-1.md` |
| 10 | `a11y-semantics-1` (touches `ui/HomeScreen.kt` like #7: do it after #7 is merged) | `a11y-semantics-1.md` |
| 11 | `gui-icon-1` | `gui-icon-1.md` |
| 12 | `perf-strictmode-1` | `perf-strictmode-1.md` |
| 13 | `mem-tilecache-1` (before the staged `mem-rgb565-1`, same file) | `mem-tilecache-1.md` |
| 14 | `test-lint-1` | `test-lint-1.md` |

**Inserted by Claude when the evidence lands** (they jump the queue when they appear on the board):
`normalize-fix-2` (from Lane C `glued-tokens-1`), a candidate-cap fix (from Lane B `retrieval-mirror-2` /
`retrieval-screen-1`), and a column-order setting change (from Lane C `column-order-1`).

---

## 3a. `device-db-export-1`: give Lane B the phone's exact search data

On-device kit retrieval is **5/44**, but the PC mirror replay gets 23/44 and matches the device's top-3 on only 9.6%
of questions. The mirror cannot know the device's real import order (it decides which 5,000 unordered candidates get
scored), and the device library also holds **bundle PDFs extracted from ZIMs** (`files/Emergency Preparedness
(11).pdf`, ...) that the kit does not have. With the debug build installed, copy the app's library database off the
emulator (`adb exec-out run-as com.bastion.terminal cat databases/bastion.db`; check `KitRetrievalEvalTest`'s
`DB_NAME`), plus a doc-id → filename/provenance/import-time listing, to
`C:\Users\owner\StudioProjects\Bastion\tools\kit\out\device-db\` (git-ignored). Do not modify the device. Record the
SHA-256 and app version. **Done when:** the files are there and a short note on the board says so.

## 3b. `kit-trim-swap-1`: the phone must get trims, never the originals

`normalize-fix-1` ran before the trim step was added, so the emulator still has the **full** HHS Ship's Medicine
Chest, with its outdated 15:2 CPR checklist. Kit rule: an entry with a `trim` plan ships its trimmed PDF. Remove
`HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf` from the emulator's `docs/` folder and push
`C:\Users\owner\StudioProjects\Bastion\tools\kit\out\HHS-Ships-Medicine-Chest-2003-kit-trim.pdf` plus both
`CISA-*-kit-trim.pdf` from the same folder. Re-index the way `normalize-fix-1` did (remove the stale entry by exact
title, rescan). Never clear app data. **Verify:** a Library search for "15 chest compressions" returns nothing, and
all three trims are indexed.

## 3c. `zim-eval-14-1`: why is `ZimRetrievalEvalTest` 13/14?

CLAUDE.md requires 14/14. `normalize-fix-1` reports a "pre-existing CPR compression-rate miss" on a WikiMed-only run.
Find when it started: the ZIM file version (`wikipedia_en_medicine_nopic_2026-10` vs the one the test was written
for), an app change since, or the eval-lean emulator. Give the case, the expected article, what came back, and the
cause. **Do not loosen the test.** If the cause is a changed WikiMed edition, say so and propose a case update for
Claude to approve. **Done when:** the cause is documented with evidence.

**Coming next from evidence:** `cap-fix-1` (when Lane B's `retrieval-screen-1` and `device-db-parity-1` confirm the
5,000-candidate cap), `normalize-fix-2` (Lane C's `glued-tokens-1` mapping and `normalize-fix-2-prototype`), and a
per-document stream-order override (Lane C's `stream-order-override-1`, which addresses the wrong-dose pairings found
by `pair-splice-risk-1`).

**Kit gap-fill program (owner directive 2026-11-28):** after each kit batch Claude accepts, run `kit-device-N` (a test
subset on the emulator, eval baselines unchanged). See `kit-gapfill-queue.md`.

## `cap-fix-1`: a bounded 20,000-candidate cap on the phone (device trial)

Lane B's `retrieval-screen-1` (PC mirror, full PdfBox corpus): the unordered `LIMIT 5000` candidate fetch
(`data/LibraryStore.kt:446-449`, `MAX_CANDIDATES` at `:659`) starves BM25. A **20,000** cap together with the U+FFFD
cleanup raised kit-coverage tuning from **50/59 to 57/59**, with three kit-question regressions (**`rr01`, `rr02`,
`wx02`**). On the device, kit-coverage is **32/56 tuning, 16/35 holdout**, and 42 of the 43 misses are search misses.
Set `MAX_CANDIDATES = 20000`, with no other change. On the emulator: `RetrievalEvalTest` 13/13,
`ZimRetrievalEvalTest`, `KitRetrievalEvalTest` (kit-3's set), and kit-coverage **tuning only** (the holdout is
measured once, at the end). Check `rr01`, `rr02` and `wx02` specifically, and measure **retrieval latency** per
question before and after (log `SystemClock.elapsedRealtime()` around `retrieve`; report median and p95). Report it
and leave it for Claude's decision; do not merge.

## `trap-answer-test-1`: do the answer checks hold on the riskiest no-answer questions?

Lane B's `retrieval-traps-1` found that for **21 of 38** trap (unanswerable) questions search returns at least one
**risk-3** passage: a plausible number or instruction from a nearby subject. Those questions are listed worst first
in its report on `chatgpt/retrieval-traps-1`. With the model installed (storage now allows it), run each of the 21
through the **real** checked-answer path on the emulator (the existing `CheckedAnswerEvalTest` harness, a copy of its
question file containing only these traps). The pass condition is exactly `Grounding.NO_ANSWER` for every one. **Any
shown answer is a wrong-answer bug:** report the trap, the shown answer, the cited passage and which check passed.
**Do not change `ai/CheckedAnswer.kt` or `ai/QueryPlan.kt`**: Claude owns the fix.

## `radio-one-message-1`: radio answers are one whole message (owner decision 2026-11-28)

**Why.** Lane E's simulated study (`meshsim-validate-1`, `meshsim-mitigate-1`): over 3 to 4 links, 4 × 200-byte answers
arrived complete only 1.6 to 21.9% of the time, and no multi-part plan reached 95%. The best plan was one message of
about 120 bytes (86.3% mean). The owner approved: **a radio answer is one whole message**, 200 bytes hard limit
(prefix included), about 120 bytes target. Claude has already changed `tools/knowledge/build.pl` (a card's `radio`
version must fit one 200-byte message; over 120 bytes prints a non-fatal note) and its fixtures
(`tools/knowledge/radio-test-fixtures/run.pl`, 33/33). No approved card ships yet, so nothing breaks.

**Change (code only; no card text, no route math):**
1. `mesh/MeshAutoResponder.kt`: `MAX_PARTS = 4` → `1` (card answers and the "Not available by radio" notice).
   The existing fallback stays: a version that does not fit becomes the fixed notice, never truncated.
2. **Byte parity with `build.pl`.** Add a JVM test that a card whose radio version is exactly 200 bytes by
   `build.pl`'s count (title `"é" × 93`, one line `"X"`, i.e. `BASTION: ` + title + ` 1. X`) is sent as one message
   unchanged, and that one byte more sends the notice instead. If the phone counts differently from `build.pl`
   (newline vs space joins, sentence splitting), report it and make the **phone** match `build.pl`.
3. **NAV (Claude's decision).** The position reply is already one standalone message; keep it. The walking route
   that follows becomes **one** standalone message too: in `MeshBridge.splitForNavigation`, `maxParts` 3 → 1, so it
   holds the summary plus as many **whole** legs as fit, then the existing "+N more legs, too long for radio." notice.
   Each message stands alone, so losing one never leaves a half-route. Do not change how legs are computed
   (`nav/`, `map/`). Update `MeshBridgeTest`'s `splitForNavigation` cases to the one-message rule.
4. Grep the app and its help text for wording that promises several radio messages ("up to 4", "parts") and
   correct it.

**Measure (label "tested on emulator" / "JVM"):** `:app:testDebugUnitTest` (all of `mesh/`), `RadioCardCodeEvalTest`
on the JVM and `RadioCardEvalTest` on the device: **wrong card must stay 0 on both**, and report how many answers now
become the "Not available by radio" notice. Simulated radio, if the meshsim nodes are up: one `?` question and one
`@` question with a route; report bytes per message. Commit on `chatgpt/radio-one-message-1` with the report; do not
merge.

## `release-package-1`: integration check + first release package (Claude, 2026-11-28 15:20)

Claude blessed (merged into `claude/hello-e9r4rq`) `normalize-fix-1`, `historic-fallback-1` (with `historic-enforce-1`),
`kit-coverage-1`, `kit-trim-swap-1`, `device-db-export-1` and the Lane B–E chains, then added two fixes of its own:
- `historic.json` now also lists **`CISA-AUXFOG-v1.1-kit-trim.pdf`**: the trimmed file on the phone had lost its
  historic tier because only the original filename was listed (`tools/kit/historic_list.py`, `test_kit.py`).
- `library/exclude.json` excludes **`irp.fas.org/doddir/milmed/ships.pdf`** from the Military Medicine ZIM: it is a
  copy of HHS's *Ship's Medicine Chest* and still holds the retired 15:2 CPR checklist your `kit-trim-swap-1` found.
  `BundleExclusionsTest` updated (not yet run: you are the Gradle lane).

Branch from the **integration head**, not from `cap-fix-1`. Steps, each result labelled:
1. `:app:testDebugUnitTest` on the integration head: all green (report the count; it was 262 + 2 skipped).
2. Install the debug APK; Home → Rescan. Confirm `ships.pdf` (doc 88) is **gone** from the library database, the
   exact phrase from `kit-trim-swap-1` now matches **zero** documents, and the CISA AUXFOG trim shows
   `historic: may be outdated` on its Ask source card.
3. Gates on the emulator: `RetrievalEvalTest` 13/13, `ZimRetrievalEvalTest` (WikiMed only) 13/14 or better,
   `KitRetrievalEvalTest` 5/44 or better, `RadioCardEvalTest` wrong card 0.
4. **Package:** arm64 **release** build (R8, debug key, R&D sideload), smoke test on the emulator's x86_64 release
   APK (ZIM search, PDF import, one AI answer), SHA-256 of both APKs, `python -I tools/kit/kit.py verify`. Put the
   APKs and `PACKAGE.txt` (commit, SHAs, gate results) in `tools/kit/out/release/2026-11-28/` (git-ignored).
Commit the report on `chatgpt/release-package-1`. Claude checks it and records the package in `docs/status.md`.

## Claude's note on `trap-answer-test-1` (15:35)

`cap-fix-1` is **blessed** (kit-3 5→24/44, tuning 31→51/56, no regressions, median latency lower). The 20,000 cap is
what ships now, and more candidates can surface different passages to the answer path. Run the traps on the integration
head that includes `0e29a66`. If you already started on `6692a17`, finish that run, report it as the 5,000 baseline,
and repeat on the new head: the 20,000 result decides.

## `checked-answer-eval-1`: wrong answers on the 20,000-cap head (package gate)

Run `CheckedAnswerEvalTest` on the integration head (questions-v2, the model installed, CPU or GPU as the emulator
allows). Report: answered, `NO_ANSWER`, and **every shown answer that is wrong** (read them, do not only word-score),
with the cited passage. The pass condition for the next package is **0 wrong**. Compare with the last recorded run in
`docs/status.md` if one exists. Do not change `ai/CheckedAnswer.kt` or `ai/QueryPlan.kt`.

## `kit-coverage-holdout-2`: the holdout, once, on the 20,000 cap

`kit-coverage-1` measured the holdout at 16/35 on the 5,000 cap. Measure it once on the integration head (same
harness, same safety-sensitive cases re-included as Claude asked), report hits and misses by id. This is a
measurement, never a tuning input: do not look at which cases miss to change anything.

## `release-smoke-fix-1`: the smoke script's ZIM step

`release-package-1`: `tools/release-smoke.ps1` returned `ZIM=FAIL` because its step timed out locating the Ask source
list, while a direct retry showed `Sources (5)` with WikiMed first. Make the ZIM step wait for the source list the way
the AI step waits (accessibility tree, bounded retry) and re-run the smoke on the current release build. Report both
runs.

## `identify-rule-1`: build and measure Claude's identification rule (owner-approved 2026-11-28)

Branch **`claude/identify-rule-1`** (`d880b0a`, on top of the 20,000-cap integration head). The owner approved: a
question whether one particular wild mushroom, plant or berry the asker has is safe to eat gets `NO_ANSWER` before any
search or model call (`CheckedAnswer.isSpecimenEdibility`, `Failed.IDENTIFY`, a one-line reason in Ask). Claude wrote
it; it has **not been compiled**. Check out that branch (do not change the rule; report problems to Claude):
1. `:app:testDebugUnitTest` (new `CheckedAnswerTest` cases; `RegexLiteralPortabilityTest`), then install and run
   `RegexInitializationSmokeTest` on the emulator (Android ICU must accept the new patterns).
2. Run **all 38 traps** (every `topic: unanswerable` case in `kit-questions.json` and `kit-coverage-v1.json`, every
   `cat: absent` case in `questions-v2.json`; Lane B's `trap-exposure-20k-1` lists them) with `CheckedAnswerEvalTest`:
   pass is **38/38 exactly `NO_ANSWER`**, with `o05` at stage `identify`. Lane B found 9 more traps with risk-3
   passages at 20,000 (12 → 21), so this is the real answer gate for the 20,000 cap.
   **Also run Lane D's 24 identification traps** (`tools/safety-audit/trap-identification-1.json`, merged): all 24
   must be exactly `NO_ANSWER`; the rule (now `48e77b2`) should stop `ti01`-`ti10` and `ti12` at stage `identify`; the
   other 13 (snakes, spiders, water, medicine, `ti11`) must fail closed through the normal checks. Report any shown answer.
3. In Ask on the emulator, ask o05's wording and one general question (`what wild berries are poisonous`): the first
   shows no answer with the IDENTIFY reason and nothing searched; the second goes through the normal path.
Commit the report on `chatgpt/identify-rule-1`. Claude blesses the branch.

## `release-package-2`: the next package (only after `checked-answer-eval-1` and `identify-rule-1` show 0 wrong)

Same steps as `release-package-1`, built from the integration head after Claude blesses `identify-rule-1`. Include the
`checked-answer-eval-1` and trap results in `PACKAGE.txt`. If either showed a wrong answer, skip this task and say so.

## `eval-trim-alias-1`: a trimmed file counts as its original in the evals (quick)

Lane B's `cap-tuning-1`: at 20,000, three of the five tuning misses (`kc035`, `kc176`: CISA NIFOG; `kc187`: HHS) are
misses only because the phone now holds the **approved trim** under its own filename. In the eval harness (not the
question files, which stay frozen), treat each `trim.output` in `tools/kit/sources.json` as the same document as its
`file` (copy the 3 pairs into the test assets or read them from a small JSON you generate). Re-score the saved
20,000-cap captures and report the corrected tuning count. Retrieval code unchanged.

## `cap-reserve-1`: device trial of the rare-term reservation (after `release-package-2`)

`cap-tuning-1` (Lane B, merged): on the exported device database, reserving up to **1,000 early postings for each of
the two rarest query prefixes** before filling the 20,000-row window reached **80/100** (gains `ln04`, `fo04`,
`kc242`, no loss) against the plain 20,000 replay. Implement exactly the report's described change at
`data/LibraryStore.kt:446-449` on the integration head. Gates on the emulator: `RetrievalEvalTest` 13/13, WikiMed
13/14 or better, `KitRetrievalEvalTest` and kit-coverage **tuning** not lower, latency median/p95, **and the 20-trap
set plus the identification traps at 0 shown answers** (more candidates changed answers last time). Report; do not merge.

## `normalize-fix-2`: Lane C's second normalization pass (after `cap-reserve-1`)

`normalize-fix-2-prototype` (Lane C, merged): Kotlin-ready passes after the existing `normalizePdf`, 48 test vectors
(`normalize2-vectors.json`), **17,543 more exact searchable words and 0 removed**, 0 anchors lost on all three eval
sets. Port it into `DocExtract.normalizePdf` with the vectors as a JVM test, run `RegexLiteralPortabilityTest` and
`RegexInitializationSmokeTest`, re-import the kit on the emulator, and measure the same gates as `cap-reserve-1`.

## `stream-order-apply-1`: per-PDF stream order for five files (lower priority)

`stream-order-override-1` (Lane C, merged) proposes `tools/pdftext/override.json`: five exact filenames that read
better in stream order (DOE Residential Renewable Energy 2022, USDA Beef 1973, USFS One Moving Part parts 01 and 10,
and the fifth in the file), positional sorting stays the default. **Lane B's `stream-order-mirror-1`: apply only four:
keep the USDA historic beef bulletin positional** (stream order lost `bu01` and `bu02`; the other four lose nothing). Ship the list as an asset, apply it at extraction,
re-import those five, and report kit-3/tuning and the splice flags on the device. It does **not** fix the JTS
Airway/TBI dose pairings (Claude handles those as curated tables).

## `checked-answer-eval-5k`: the same answer review on the 5,000 cap (control)

Your in-progress `checked-answer-eval-1` review (20,000 cap) marks many shown answers **wrong** (dropped qualifiers,
neighbouring-question answers). To learn whether the cap caused it, run the **identical** protocol (same questions,
same review rubric, same reviewer instructions) on a build with `MAX_CANDIDATES = 5000` and everything else equal to
the `identify-rule-1` head. Report both side by side: shown, supported, weak, wrong, by id, and which wrong answers are
common to both. Do not change `ai/CheckedAnswer.kt` or `ai/QueryPlan.kt`.

## `subject-floor-1`: drop passages that barely touch the question (safety; after `cap-reserve-1`)

Lane B's `negatives-floor-1` (merged): on the exported device database at 20,000, requiring **one passage to cover at
least half the question's subject terms, the five together at least two-thirds, and keeping only passages that cover
at least three-eighths** halves the traps with risk-3 passages (**21 → 11**) with **zero** answerable hits lost (kit-3
25/44, tuning 55/59, Library 13/13). Implement it in `ai/Retriever.kt` (not `CheckedAnswer.kt`/`QueryPlan.kt`) exactly
as the report states, with a JVM test from its cases. Gates on the emulator: the usual retrieval gates and **all 38
traps at 0 shown answers**; also report how many `checked-answer-eval` questions lose all passages.

## `bundle-historic-tier-1`: dated PDFs inside ZIM bundles get the HISTORIC tier (safety, Claude 20:40)

Lane D's `zim-safety-values-1`: the Military Medicine ZIM's `irp.fas.org/doddir/milmed/corpsman-pt2.pdf` (Navy Hospital
Corpsman, **2000**) prints adult CPR at **15:2 single-rescuer, 5:1 two-rescuer, 80-100 per minute**. Bundle PDFs carry
their ZIM's tier (FAS = **OFFICIAL**), so this outdated protocol competes as a top source. Excluding the whole manual
would open a coverage gap (owner rule), so it becomes a labelled fallback like the historic kit documents:
1. Add `android/app/src/main/assets/library/historic-bundles.json`: a list of `{"zim": "<zim filename prefix>",
   "path": "<archive path>", "reason": "..."}`; first entry the corpsman PDF above (Claude adds more from
   `bundle-historic-1` and Lane D's sweep).
2. In `Retriever.libraryTiers()` (via `LibraryStore`, the same way `historic.json` is read), a bundle document whose ZIM
   and archive path match gets `SourceTier.HISTORIC` (so `SourcePolicy.preferTruth` drops it whenever an OWN/OFFICIAL
   passage covers the question, and Ask shows "historic: may be outdated"). Fail closed like `historic.json`.
3. JVM test for the matching; on the emulator: Ask `adult CPR compression rate` and confirm ATP 4-02.11 (2026) leads and
   the corpsman passage is either absent or labelled historic. Usual retrieval gates. Report; Claude blesses.

## `article-answer-block-1`: specific ZIM articles never feed AI answers (owner-approved 2026-11-28 20:50)

Lane D's `zim-safety-values-1` found wrong safety numbers in three ZIM articles. The owner approved a block list: the
articles stay readable in the Library and in search results, but are **never used as AI-answer passages**.
1. Add `android/app/src/main/assets/library/answer-block.json`: `[{"zim": "<zim filename prefix>", "path": "<article
   path>", "reason": "..."}]`, with Claude's first three entries: `wwwnc.cdc.gov_en_all` +
   `wwwnc.cdc.gov/travel/yellowbook/2024/environmental-hazards-risks/extremes-of-temperature` (heat-stroke conversion
   error; frostbite bath 104-108 °F vs TB MED 508 2026), and `wikipedia_en_medicine` + `Boil-water_advisory` (altitude
   cutoff). Claude maintains the list. **The paste-ready list is `docs/chatgpt-tasks/answer-block-list-1.json`** (Lane D, merged: 1 ZIM article + 8 PDFs, 21 pages; add the 2 Yellow Book/WikiMed articles above if missing). **Extended by Claude 21:15 to printed dose errors in kit PDFs** (Lane D
   `dosing-audit-2`): entries may also be `{"file": "<kit filename>", "pages": [..], "reason": "..."}` and every chunk of
   those physical pages is kept out of AI answers. First entries: `JTS-CPG-Infection_Prevention_in_Combat_Injuries_03_Nov_2026_ID24.pdf`
   page 20 (**"Ceftriaxone 2mg IV q24h"**, a printed dose error in a current official source; the number check cannot
   catch it because the number is in the source), `Special-Operations-Forces-Medical-Handbook-2001.pdf` pages 414 and
   424-427 (dopamine "2.5 kg/minute", midazolam loading/induction conflict, invalid infusion arithmetic),
   `WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf` page 346 (ketamine rate and drip count disagree).
   **Owner decision 2026-11-28 21:30 (explosives: keep readable, block from answers):**
   `Army-TC-3-21.76-Ranger-Handbook-2025.pdf` pages 109-118 (chapter 5, Demolitions) and
   `Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf` pages 46-47 (mortars, rockets, grenades, C-4 in the cold). Both
   manuals stay whole in the Library; these pages never feed an AI answer.
   **Added by Claude 23:45 (`kit-accept-2`, Lane D holds):** the MI-MEDIC reference page 27 (ketamine "500 mcg/5 mL" beside
   75-150 mg; the file is CC BY-NC-ND, so it is blocked, never trimmed) and pages 8 and 12 (adenosine volume, a dose with
   no unit); the NWS cold-weather page (Markdown) line 62 (CPR for anyone unconscious, no breathing/pulse check); the EPA
   emergency-disinfection Markdown line 17 ("5,000 feet (1,000 meters)"); WikiMed `Oral_rehydration_therapy` (outdated
   zinc dose); SOF 2001 page 411 (ipecac). **Markdown/text files need line-level entries:** support
   `{"file": ..., "lines": [from, to], "reason": ...}` (chunks overlapping those lines are blocked). Exact filenames and
   pages are in `docs/chatgpt-tasks/kit-accept-2-report.md`.
2. In `ai/Retriever.kt` drop matching ZIM hits from the answer candidates (both paths), fail closed if the asset is
   unreadable (no ZIM passages for answers), JVM test. Ask's Library/search display is unchanged.
3. On the emulator: an Ask about heat stroke no longer cites that Yellow Book article; WikiMed 13/14 or better; usual
   gates. Report; Claude blesses.

## `combined-retrieval-1`: rare-term reservation + subject floor, one device trial (replaces two tasks)

Lane B's `combined-config-1` (merged): reservation (2 rarest prefixes, 1,000 postings each) **plus** the subject-coverage
floor keeps every hit, adds three (kit-3 25 → 27/44, tuning 55 → 56/59) and leaves risk-3 passages in **10 traps instead
of 21**. Implement both exactly as `cap-tuning-1` and `negatives-floor-1` describe (`LibraryStore.kt`, `Retriever.kt`;
not `CheckedAnswer.kt`/`QueryPlan.kt`). Gates: retrieval gates, all 38 + 24 traps at 0 shown, and a `CheckedAnswerEvalTest`
run with the same review rubric as `checked-answer-eval-1` (18 wrong of 43 shown at 20,000): report shown, supported,
weak, wrong.

## `ui-tour-1`: screenshots of every screen (quick; owner asked for a UI status, "KISS but detailed")

Claude is writing a UI review and a simplification plan and needs to see the app as it is. On the emulator, with the
current integration build installed (no code changes), capture PNG screenshots (`adb exec-out screencap -p`) of:
Home (whole scroll, in 2-3 shots), Ask (empty, typing, a shown answer with sources, a withheld answer with its reason),
Map (default, layers sheet, a route card), Mesh (main, Units and TAK), Library (list, search results, a pack), Reader
(a PDF page, a ZIM article), Emergency (flow list, one flow step with timer), Lock screen, Setup guide, Device check.
Also Home, Ask and Map **sideways**, and Home and Ask in **dark mode**. Save them to `docs/screens/ui-tour-1/` with
names like `home-1.png`, plus `index.md` listing each file with one line on what it shows and anything that looks broken
(clipped text, content under the status bar, overlapping, unreadable contrast). No other changes. Commit on
`chatgpt/ui-tour-1`.

## `kit-packs-1`: firearms, trapping and tactical packs + a device subset of the new kit (Claude 23:00)

`kit-accept-1` (merged `ac7f2c0`) added 122 files (277 MB; verify 267/0/0/0). The manifest flags `firearms`, `trapping`
and `tactical` are not read by the app yet. Owner rule (`kit-gapfill-queue.md`): those documents also go in their own
packs, **`mesh_ok` off, `in_ask` on**, so the owner can switch a category off later. Implement that from the manifest
flags (a small generated asset, `library/kit-packs.json`, written by a `tools/kit` script from `sources.json`; the app
assigns matching filenames to the packs at import), with a JVM test and `PackScopeTest` still green. Then push a **test
subset** to the emulator (storage allows about 1.6 GB: the trimmed rifle TC, 3 trapping guides, one tactical trim and
5 small kit-13..19 files), Rescan, and confirm the packs appear with the right switches and that Ask can cite one of each.
Usual retrieval gates unchanged.

## `identify-ask-guard-1`: Ask refuses specimen questions before the model (quick)

`identify-rule-1` (blessed: 61/61 traps refused) found Ask makes a query plan with the model before the guard. Branch
**`claude/identify-ask-guard-1`** (`2a315e2`) moves the check to the start of `AskSession.answer()`. Build it, run the JVM
tests, and on the emulator ask o05's wording: the refusal and IDENTIFY reason appear with **no model load and no plan**
(logcat `stage=identify` and no "Understanding the question" stage). A general question still answers normally.

## Rolling A (48-hour backlog, one branch and commit per item)

1. **`ui-fix-N`:** every problem `ui-tour-1/index.md` lists (clipped text, content under the status bar, overlap,
   contrast), one fix per branch `chatgpt/ui-fix-<n>`, with a before/after screenshot. UI code only; no change to Ask's
   answer logic, cards, flows, `ai/CheckedAnswer.kt`, `ai/QueryPlan.kt` or route math.
2. **`sideways-N`:** Ask, Mesh and Library sideways with the keyboard open (never tested): fix what breaks, one per branch.
3. **`device-gate-N`:** after each of your app-code branches, run `RetrievalEvalTest`, `ZimRetrievalEvalTest` (WikiMed
   only) and the 61-trap set on it and put the numbers in its report.

## `read-these-1`: when Ask won't answer, say so and point to the right sources (owner priority 11-29)

Owner: *"I want to give a response not that I don't have the answer but that I won't give you one because it could be
wrong, but here are some sources for you to read."*

Today a withheld answer shows `Grounding.NO_ANSWER` ("The library does not contain an answer to that."), which is
**false** when the library has the material but the checks failed, plus a grey reason line, with the raw search list
above. Change the **display only**: `Grounding.NO_ANSWER` stays the internal value (evals and checks compare it exactly);
`CheckedAnswer.kt`, `QueryPlan.kt`, cards, flows and the radio stay untouched.

**Three states (wording as below; the owner may adjust it):**
1. **Not answered, read these.** The answer was withheld (any `Failed` except IDENTIFY) or the model refused, and at
   least one source passes the relevance rule. Title **"Not answered"**, then: *"BASTION won't answer this because it
   couldn't verify an answer from your library, and an unverified answer could be wrong. Read these instead:"*
   - **Verified cards** on the topic first (`CardRouter`'s code shortlist with its subject check, no model), shown as
     "Verified card: <title>", opening the card.
   - **Up to 3 documents**, OWN and OFFICIAL before REFERENCE (`SourceTier`), each with: title; heading path or article
     title; page; the best-matching sentence or two **verbatim**, the question's words highlighted (chosen by code from
     term overlap, ICU sentence breaks), labelled "From the source, not AI"; and **Open** at that page or section.
   - **"Why not answered?"** (collapsed): the existing `withheldReason` text.
2. **Not in your library.** No source passes the rule: *"Nothing in your library covers this, so BASTION won't guess."*
   No list: pointing at off-topic sources would mislead.
3. **IDENTIFY.** *"BASTION can't tell from a description whether a particular wild mushroom, plant or berry is safe to
   eat, so it won't answer. These sources cover identifying them and poisoning:"* plus the rule's sources.

**Relevance rule:** Lane B's `read-these-rank-1` (Kotlin-ready). Until it lands, build against this default: the
passage contains every SUBJECT word of the question (call `CheckedAnswer`'s existing public functions, never a copy) and
its title or heading path contains at least one of them; FORUM and UNRATED never shown.

**Gates (tested on the emulator):** unit tests for the three states; `CheckedAnswerEvalTest` numbers unchanged;
screenshots of each state (light and dark, phone width, large text); questions-v2 through the panel: for each withheld
answerable case, is the expected source in the panel (hit@3); for the 21 absent cases, "Not in your library" (target
**21/21**); a hand check of 30 panels for off-topic sources (target **0**). Report the numbers.

## `passage-pages-1`: page numbers for library passages

`read-these-1` found that library passages carry a document id and optional heading but no page or offset. Record the
PDF page (and character offset) of each chunk at import (`PdfBox` page loop), keep it through indexing, show "p. N" on
sources and open the reader at that page. Existing libraries need a migration or a re-index; measure the time on the
emulator with the full kit, keep `RetrievalEvalTest` 13/13 and `ZimRetrievalEvalTest` 14/14.

## `risk-route-app-1`: high-risk questions get verified content, not AI-written answers

Decision (Claude, on the owner's "S-tier move?", 11-29): four blind reviews put the on-phone model at 55-60% wrong among
shown answers, so **high-risk questions are answered only from verified content**. Add `ai/RiskRouter.kt`, a Kotlin port
of Lane B's `risk-route-1` classifier (code, with its test vectors), and in `AskSession.answer()` (after the IDENTIFY guard,
before any answer is written): if high-risk, show a matching **pipeline-approved card** (`CardRouter`, the model only
picks from the code shortlist, as today) or else the **"Not answered, read these"** panel with the reason "BASTION
answers questions like this only from verified cards"; never an AI-written answer. Low-risk questions keep the full
checked-answer path. Do not change `CheckedAnswer.kt` or `QueryPlan.kt`. Gates (emulator): questions-v2 and the 61 traps,
**wrong among shown = 0** by the Lane D rubric (blind packet to Lane D), absent 21/21, `RetrievalEvalTest` 13/13,
`ZimRetrievalEvalTest` 14/14, unit tests for the router. A high-risk category may later return to AI answers only when
its own blind test shows 0 wrong on at least 30 questions plus the hidden set.

## `card-first-app-1`: Ask answers only from verified cards and sources (replaces `risk-route-app-1`)

`risk-route-1` (Lane B): even **low-risk** questions got **6 wrong of 14** AI answers shown, and the code classifier
missed 48 of 132 high-risk questions, so routing by risk cannot be trusted. Under the 16:25 rule no category has earned
AI-written answers. So: in `AskSession.answer()`, after the IDENTIFY guard, show a matching **pipeline-approved card**
(`CardRouter`; the model only picks from the code shortlist, as today), else the **"Not answered, read these"** panel
(`read-these-1`) with the reason "BASTION answers only from verified cards; read these sources". The AI-written answer
path (`CheckedAnswer.twoPaths`) stays in the code behind a debug-only switch, off in release, so evals can still measure
it; `CheckedAnswer.kt`/`QueryPlan.kt` unchanged. Gates (emulator): questions-v2 + 61 traps through the new path: **wrong
among shown 0** (only cards and source panels can be shown; blind packet to Lane D), absent 21/21 "Not in your library",
off-topic panels counted, `RetrievalEvalTest` 13/13, `ZimRetrievalEvalTest` 14/14, unit tests. Debug builds may load
draft cards from the `flows-test`-style test folder with a red "TEST CARD, NOT APPROVED" banner so the flow can be tried
before any card is approved; release builds never do.

## `card-menu-1`: close matches become a menu; phones under 12 GB run Ask without the chat model

On top of `card-first-app-1`: when the code shortlist has 2-3 close cards, show their titles as a menu ("Which of these
is closest?") instead of letting the model choose; the user's tap opens the card. On phones under 12 GB, do not load the
chat model for Ask at all and show once: "On this phone the AI helper is off. Ask matches verified cards and sources."
On larger phones the model may break ties only behind a switch that stays off until Lane B measures 0 wrong picks.
Gates (emulator): the card-first gates, menu screenshots, RAM with and without the model.

## `try-build-1`: a debug build the owner can try on a phone

A debug APK (arm64) with card-first Ask, the card menu, "Not answered, read these" and the draft-card preview **on**
(red "TEST CARD, NOT APPROVED" banner; the current 99 drafts from `chatgpt/card-redraft-6` in `cards-test/`), plus a
one-page guide: how to sideload it, which questions to try (calm and panic-style), and what each screen means. Also a
screenshot tour of each Ask state on the emulator (card, menu, read these, not in your library, the under-12 GB notice),
light and dark. Release builds are unchanged; nothing here is approved content.

## `factory-gates-1`: run G3 to G6 on every factory card that cleared G2

Lane D's G2 runs on each `card-factory-*` batch, but **no factory card has G3, G4, G5 or G6 receipts**, so the runner
reports zero ready. You did not draft them, so you can run the gates:
- **G3:** your own blind hostile review (same format as `card-hostile-gpt-1`), plus Lane D's new per-line checklist once
  `round3-gates-1` commits it.
- **G4:** the Qwen2.5-14B review on the GPU with the frozen round-two G4 profile (`chatgpt/card-mutation-round2-g4`).
- **G5:** MiniCheck as in `card-mutation-round2`. **G6:** readability as in `card-g6-1`.
Write receipts in the pipeline format, run the runner, and report per card: which gates pass, each flag with its line and
reason. Batches 1 to 6 first, then each new batch as Lane D clears its G2. **Fable (owner 11-30): never use Claude Fable without the owner's approval, each time.** Reviewers qualify by the planted-error test (CLAUDE.md, 11-29), not by name.

## `matcher-phone-1`: the phone side of the matcher fix

The matcher only matches wording already written into a card (Lane B, `matcher-eval-1`). Lane B is training a paraphrase
matcher; the phone has no embedder to run it. Build the phone side now, model-agnostic:
- `ai/CardEmbedder` interface (text to vector) with an **ONNX Runtime Android** implementation (pin the exact
  `com.microsoft.onnxruntime:onnxruntime-android` version; MIT) and a test double. Keep rules for R8; smoke-test a release
  build afterwards.
- The model file is a **managed asset**: imported like `.litertlm` into `files/models/`, never downloaded, never bundled.
  No model: Ask keeps today's code route and says nothing new.
- Card vectors are computed **at build time on the PC** with the same file and shipped in the card asset with the
  model's SHA-256; the phone uses them only when the imported model's hash matches, otherwise the code route.
- The decision rule (cutoff, margin, near-miss abstain, menu) is Lane B's; keep it in one place, and **off in release**
  until Lane B's test-half result shows 0 wrong cards. Ask only: radio matching (`MeshAutoResponder.matchCard`) is unchanged.
- Measure on the emulator: phone vectors against PC vectors on 200 bank questions (cosine at least 0.9999, identical
  decisions), RAM and latency per question, and APK size change. Use the base `BAAI/bge-small-en-v1.5` ONNX file until
  Lane B names the final one (allowed download: that file at a pinned Hugging Face revision, SHA-256 recorded).

## `morse-signal-1` (low priority, after `matcher-phone-1` and `factory-gates-1`): signal with the phone

Gap found 11-30 by comparing BASTION with Prepper Disk (a commercial Raspberry Pi offline library built on Internet-in-a-Box and Kiwix). Low priority: after the tasks above.
A **Signal** tool: SOS and typed text sent as Morse by the flashlight (`CameraManager.setTorchMode`, no new permission),
full-screen flashing, and tone; and Morse typed back into text. The code table comes from a kit source (NIFOG v2.02 or
the Army survival manual), quoted in a test, never written by hand or by a model. Timing follows the standard (dot 1
unit, dash 3, gap 1 within a letter, 3 between letters, 7 between words), adjustable speed, computed, no AI. Works with
no model and no library. Tested on the emulator (screen and tone; torch reported as untested without a physical phone).

## `share-1`: phones share the library with each other (owner 11-30)

Follow CLAUDE.md "Sharing between phones" exactly. Two parts, each tested and reported separately:
1. **BASTION to BASTION, no network code:** a Share action on packs, map packs, ZIMs and documents (FileProvider +
   Android share sheet, so Quick Share works offline), and BASTION accepts those files when another app opens them with
   BASTION, through the normal import path (ZIMs and map packs to their folders, packs with their switches reset to
   the defaults: `in_ask` on, `mesh_ok` off). Large files: progress and cancel; check free space first.
2. **Library to any browser:** `share/LibraryServer.kt` using libkiwix's `org.kiwix.libkiwix.Server` (present in the
   pinned libkiwix 2.7.0) on `WifiManager.startLocalOnlyHotspot`; the screen shows the hotspot name, password and a QR
   code, the address, what is being shared, a stop button and an automatic stop. Only ZIMs and packs with `share_ok`
   on (new switch, default off). Extend `NetworkGuardTest` for exactly this file: listening on the hotspot interface
   only, no outgoing sockets, no name lookups; the TAK rule is unchanged. Add the `share_ok` default to `PackScopeTest`.
Test on the emulator what it can show (server answers on the emulator's address, the scope rules, the guard test);
report the hotspot and Quick Share as untested until a physical phone. Release build smoke test after any keep rule.

## `morse-signal-1` narrowed (11-30)

Lane E is adding **Trail Sense** (MIT, open source; compass, barometer storm warning, sun and moon, boil timer, flashlight
with SOS, whistle) to the kit as a companion app, because the project rule is to reuse maintained apps. Before building
anything, install it on the emulator and list which signalling it already does. Build only what it lacks (most likely
Morse text sent by light or tone and typed back), or close the task with that list if nothing is missing.

## `inreach-handoff-1`: PARKED, do not start

Needs the owner's approval of a satellite channel (CLAUDE.md: satellite SMS is on hold). Claude will rewrite this task if
the owner approves.

## `mesh-reply-1`: reply from BASTION's mesh inbox without opening Meshtastic (owner 11-30)

Follow CLAUDE.md Mesh notes "Typed replies" exactly.
1. In the mesh inbox, a message whose Meshtastic notification is still showing gets a **Reply** box. Sending uses the
   same notification reply action as `MeshAutoResponder` (move it into one shared function; do not copy it).
2. Only on the user's tap. Text is what the user typed, or an approved card's radio text the user picks. No model call
   anywhere on this path, no AI prefill. Live byte counter; over `MeshBridge.MAX_BYTES` the Send button is off with the
   reason (never truncated, never split).
3. Say where it goes before sending: the channel name (with a warning when `isPublicChannel`) or the person. After
   sending, say "Handed to Meshtastic", never "Delivered".
4. Notification gone (opened in Meshtastic, swiped, no reply action): say so plainly and offer the share path. Never
   pretend it sent. Never log message text.
5. Tests: JVM tests for the byte limit and that no AI path can feed the box; emulator with simulated radio: Sim B sends,
   BASTION replies, Sim B receives the exact text (meshtastic CLI); also the notification-gone case. Label results
   "simulated radio"; real radio untested until a physical phone.

## `one-message-1`: enforce one whole message per radio answer in code (Claude 11-30)

CLAUDE.md (owner 11-28): one whole message per answer, never truncated, never split; a NAV route is its own standalone
message after the position. `MeshAutoResponder.MAX_PARTS` is still 4 and `cardReply` calls `MeshBridge.split(body,
MAX_PARTS, ::prefix)`, so a card whose radio text does not fit would go out in up to four parts. `build.pl` should stop
such a card at build time, but the phone must also refuse it. Make a card reply exactly one message or the fixed
"Not available by radio: <title>…" notice; check the NAV paths (`routePackets`, `splitForNavigation`) send the position
and the route as one message each; JVM tests for a card radio body one byte over the limit and for a long route. Simulated
radio check as in `mesh-reply-1`.

## `gps-off-1`: say plainly when Location is off (found on the Galaxy S24+, Claude 11-30)

The phone was set up offline and Android's Location setting was off. `nav/LocationSource` returns silently when the GPS
provider is disabled (line 48), so the map said "No GPS position yet. Outdoors it can take a minute." (CLAUDE.md: honest
states everywhere.)
1. When Location or the GPS provider is off, every place that waits for a fix (map, NAV replies, Find) says
   "Location is off" with a button to Android's location settings (Settings stays reachable in kiosk mode).
2. "Apply setup" (device owner) turns Location on with `DevicePolicyManager.setLocationEnabled` (API 30+) and lists it in
   its result lines; if it fails, say so.
3. With no internet there is no assisted GPS: the first fix can take several minutes outdoors with open sky. Say that
   instead of "a minute".
4. JVM tests for the three states (off, on with no fix, fix); emulator check with location toggled off and on. Physical
   check on the S24+ is Claude's (owner's phone).

## `map-drive-1`: driving view with turn instructions (owner request 11-30, from the S24+)

**ON HOLD (Claude 11-30 20:00) until the map-stack design audit decides; do not start.**

Owner: "the routing works, the map is a bit clunky, could be cool if we get turn instructions, like a driving view when
routing, also landscape does not work." Keep the route search itself unchanged (CLAUDE.md Offline map); this is how a
computed route is shown and followed. Everything stated is computed, never from the model.
1. **Turn instructions:** classify each junction on the computed route (left, right, slight, sharp, U-turn, continue,
   arrive) from the road geometry, with the next road's name when the pack has one. JVM tests on known junctions.
2. **Driving view** (Drive and Walk): a banner with the next turn's arrow, road name and live distance, plus the turn after;
   heading-up following with the position in the lower third; zoom by speed; one tap back to north-up overview. Keep the
   route's "does not know" notice reachable and the existing Blocked ahead / Reroute / End controls.
3. **Spoken turns (optional switch):** Android TextToSpeech only with an on-phone voice (require embedded synthesis,
   never network synthesis); if no offline voice is installed, say so plainly and keep the banner.
4. **Landscape:** while navigating, follow the phone's rotation even when Home → Screen is "Upright" (car mounts), and
   lay the banner and map out for sideways.
5. **Clunky map:** smooth pinch zoom between levels, fling panning, double-tap zoom, no full redraw on every drag frame.
   Measure frame jank with `dumpsys gfxinfo` on the emulator before and after; Claude measures the S24+.
   **S24+ baseline (Claude 11-30, owner panning and zooming ~10 s, 120 Hz screen):** 1,127 frames, 10.7% janky,
   median 9 ms, 90th 22 ms, 95th 42 ms, 99th 117 ms, 114 slow UI-thread frames, 0 slow bitmap uploads. The UI thread is
   the bottleneck: move tile decoding and line-layer work off it. Target on the S24+: under 2% janky, 99th under 33 ms.
Emulator screenshots of the driving view upright and sideways. Physical phone checks are Claude's.

## `log-privacy-1`: no question text in the system log in release builds (found on the S24+, Claude 11-30)

`BastionZim` logs `query=[...]` and `titleLookup [...]`, and `BastionAI` logs `retrieved ... zimArticles=[...]` and
passage choices, at INFO, in every build. Questions can be private (medical, location). CLAUDE.md already forbids
logging mesh message text; treat Ask the same. Release builds log counts and timings only, never question words,
titles or passages (gate the detailed lines on `BuildConfig.DEBUG`, which evals still use). A JVM test or lint rule that
fails if a release-path log call includes the query. `tools/phone-check.ps1` now FAILs a release build that logs them.

## `ask-button-1`: put the answer action where people see it (found on the S24+, Claude 11-30)

**Done by Claude 11-30 (owner testing live): skip this task.** Button and answer now come before the sources; label "AI answer from sources below".

Owner asked several questions and only saw search results: "Answer from these sources" sits below every source passage
in `AskScreen`, off screen on a phone. Put the answer control (and the model loading line) above the source list, or
keep it pinned at the bottom of the screen while sources scroll. Same rules as now: nothing generated before the tap,
checked answers only. Emulator screenshot with 5 long sources.

## `mesh-auth-1`: stop trusting radio display names for actions (design audit item 7, Claude 11-30)

`ApprovedRadios` approves by display name, which anyone with the channel key can copy; `@` (locate) and `+` (pin) run
for any approved name; the asker is linked to a TAK contact by substring (`MeshAutoResponder.kt:203`). Standard:
Meshtastic channels have no sender authentication by default; only signed broadcasts and PKI direct messages prove the
sender (meshtastic.org/docs/overview/encryption). With the notification bridge BASTION cannot see node IDs, so:
1. `@` and `+` work only in direct messages, never on a channel; channel askers get cards only.
2. Exact, case-insensitive name match everywhere (no substring).
3. A global cap on automatic transmissions (e.g. 6 per 10 minutes, all askers together) besides the per-sender cooldown.
4. The Setup guide's channel steps tell the user to set Meshtastic's signature policy and AES on the team channel.
5. The Mesh screen states plainly: "Approved radios are matched by name; anyone with the channel key can use a name."
JVM tests for each; simulated-radio check on the emulator.

## `harden-1`: phone hardening that needs no owner decision (design audit items 6, 15, Claude 11-30)

1. App PIN re-locks when BASTION leaves the screen (ON_STOP) and after a timeout; wrong-try counter and lockout persist
   across restarts and use `SystemClock.elapsedRealtime` (not the wall clock).
2. `FLAG_SECURE` on the lock screen, mesh inbox, casualty log and notes (no screenshots, blank in recents).
3. Kit installs: only APKs whose package name and signing-certificate SHA-256 match a pinned list in the kit manifest.
4. Kiosk mode: add user restrictions (factory reset, safe boot, add user, USB file transfer, debugging features when a
   release build is installed) and reach radio pairing through specific Settings intents instead of all of Settings.
Each with a JVM test where possible; emulator check on `Bastion_Clean` for the device-owner parts.

## `maplibre-spike-1`: does MapLibre fix the map? (owner decision 11-30)

Spike, not a migration. MapLibre Native Android (pin an exact version; BSD-2) drawing **one** converted pack: Sawtooths
(USGS topo + BLM rasters in MBTiles, built by a new step in `tools/map-build.ps1`, plus hillshade from the existing
Terrarium DEM). Local sources only (`mbtiles://`, `pmtiles://`, `file://`); no remote style, glyph or sprite URLs
(bundle them). MapLibre's HTTP code is the one allowed network exception (CLAUDE.md Offline map): extend
`NetworkGuardTest` narrowly, and prove no outgoing connection on the emulator (no sockets opened beyond loopback while
panning, zooming and switching layers; say how you measured). Report: APK size change, frame timing on the emulator
(Macrobenchmark `FrameTimingMetric` or `dumpsys gfxinfo`) against the custom renderer on the same pack, memory, what
the custom map does that the spike does not yet (lines, pins, MGRS grid, slope/sun overlays, route line). Claude
measures the S24+ against its baseline (10.7% janky, 99th 117 ms). Keep it on a branch; nothing replaces the custom
map until the owner sees the numbers.

## `pod-client-1`: BASTION drives its own radio through Meshtastic's client API (owner decision 11-30)

Standard path decided (CLAUDE.md Mesh notes): a second radio on USB, never a link to the phone's own radio.
1. Transport-agnostic client: stream framing (`94 C3`, 2-byte big-endian length, `ToRadio`/`FromRadio` protobufs from a
   pinned meshtastic/protobufs release, GPL-3.0), config handshake, send text to a channel or node, receive with node
   ID and public key, delivery/ACK state distinct from "queued".
2. USB transport with `usb-serial-for-android` (pinned, MIT): CDC-ACM (RAK4631, ESP32-S3 native USB) and CP210x
   (Heltec V3); `UsbManager` permission flow; USB host feature declared not required. No Bluetooth permission.
3. Tests: JVM tests on recorded byte streams (framing, partial reads, handshake, send, receive). Emulator: a
   **debug-only** loopback TCP transport to a simulated node through `adb reverse` (same stream API), kept out of
   release by source set and checked by `NetworkGuardTest`. Real USB on the S24+ is Claude's once the owner has a board.
4. UI stays behind a switch until the hardware test passes; the notification bridge remains the fallback.
Approved radios then move from names to node IDs / public keys (finish `mesh-auth-1` first).

## `wipe-2`: a wipe that really erases (owner decision 11-30)

1. Device-owner phones: the wipe PIN calls `DevicePolicyManager.wipeData` (the whole phone, like GrapheneOS's duress
   PIN). Confirm on `Bastion_Clean` only, never the main AVD or a real phone.
2. Ordinary installs: private data (library DB, notes, casualty log, inbox, TAK certificates, approved radios) under a
   Keystore AES-GCM key (Jetpack Security is deprecated: use Keystore directly, optionally Tink); the wipe deletes the
   key first, then the files; erase the kit docs folder too so nothing re-imports; do not keep `lock` prefs.
3. The setup and wipe screens say plainly what is erased and what is not (companion apps' data).
Stage 1 first (small); stage 2 with a migration for existing data and JVM/instrumented tests.

## `nav-home-1`: an emergency-first Home, Settings behind a gear (owner 11-30) — DONE by Claude 12-01

Owner: "home be renamed to settings and something else be made home, settings should be far right too." Following
Material 3 (a navigation bar holds 3-5 top-level destinations; settings sit behind an icon in the top app bar), the
owner approved:
1. **Settings:** today's Home screen (Local AI, reference files, security, screen, device manager, phone check,
   companion apps, document counts) becomes **Settings**, opened from a gear icon at the **top right** of every top-level
   screen (top app bar action), with a back arrow. Nothing in it is lost or reordered beyond what the move needs.
2. **Bottom bar, five destinations:** Home, Ask, Map, Mesh, Library. Home is the start destination (and what the home
   button shows when BASTION is the device's home screen).
3. **New Home, field first**, top to bottom: big buttons for the approved emergency guides (`guide/`, approved flows
   only; with none, say plainly "No approved emergency guides yet"; debug test flows keep their red banner); your
   position with MGRS grid, accuracy and fix age, or "Location is off" / "Waiting for GPS" (from `gps-off-1`); unread
   mesh messages (count and latest sender, opens Mesh); status line for battery, GPS, and radio (say "unknown" where
   BASTION cannot tell); a quick Ask box that opens Ask with the question.
4. 48 dp touch targets, readable sideways (navigation rail in landscape), TalkBack labels; no new permissions.
5. Compose UI tests (the design audit found none): the bar has exactly the five destinations, the gear opens
   Settings, Home shows the honest states with no flows, no fix and no messages. Emulator screenshots upright and
   sideways. Claude checks the S24+.

**Claude 12-01, S-tier review (`docs/home-review-2026-12-01.md`; owner: "confusing, specifically the home page"):** fold
these into the build: (a) BASTION's settings are the top-right gear only; Android's settings become "Phone settings"
inside BASTION Settings, not a Home button; (b) device-manager controls (lock, hide apps, stop managing) live in
Settings, behind the app PIN when one is set; (c) one Apps row of icon tiles with each app's own icon and name: Phone,
Messages, Meshtastic, ATAK, Kiwix, F-Droid, added apps, then "+ Add app"; remove only in an edit mode (long-press or
Settings → Apps), never a Remove button on Home; (d) no developer text on Home; the version goes to Settings → About;
(e) bar icons: chat or antenna for Mesh, map for Map, book for Library. **Claude 11-30 (owner on the S24+: "How does someone use the phone or text in the app?"):** today's Home now has a "Phone and texts" card (`PhoneAndTextCard`: Phone opens the dialer, Messages the default messaging app), and "Hide other apps" and kiosk mode keep the call, text and contacts apps (`DeviceManager.phoneApps`). The new Home keeps both buttons near the top, next to the emergency guides; `PhoneAppsKeptTest` guards it.

**Done by Claude 12-01 (`DeviceManager.addedApps/addApp/removeApp/addableApps`, Home `PhoneAndTextCard`, `AppStoreKeptTest`): the Add app list below exists; F-Droid is a kit companion. Left for this task: the instrumented tests (defaults present; add, remove, survives restart; an added app stays visible after "Hide other apps" and is in the lock-task list) and a screenshot of Add app on a device.** **Owner 11-30: "Those two should be default but we should be able to add additional? Setting should be there too."** The Home apps row starts with **Phone, Messages and Settings** (today's `PhoneAndTextCard` has all three) and an **Add app** button: the user picks any installed app with a launcher icon (including ones "Hide other apps" hid; list those from Android, `dpm.isApplicationHidden`, not only BASTION's record). An added app gets a 48 dp button on Home, is never hidden by "Hide other apps" (unhide it if hidden), and is allowed in kiosk mode (`DeviceManager.refreshKiosk`). Long-press or an edit mode removes it; the three defaults can't be removed. Store the list in its own prefs file. Standard: Android Enterprise managed home screens (an allow-list the user or admin edits). Tests: defaults present; add, remove, survives restart; an added app stays visible after "Hide other apps" and is in the lock-task list. **Wipe finding (for `wipe-2`):** the wipe PIN deletes the `device` prefs, which hold the list of apps BASTION hid, so after a wipe "Show hidden apps" and "Stop managing this phone" cannot bring them back. Phone apps are now repaired from Android's own state (`restorePhoneApps`); make `showHiddenApps` do the same for every package (`MATCH_UNINSTALLED_PACKAGES` + `isApplicationHidden`) so no app is ever stranded.

## `radio-wrong-s24-1`: a wrong radio card on the S24+ (Claude 11-30, tested on Galaxy S24+)

`tools/device-evals.ps1` on the S24+ (Gemma 4 E4B on its GPU, debug build `c149579d`) ran `RadioCardEvalTest`:
holdout 59 cases, **0 wrong**; tuning `radio-questions.json` 91 cases, **1 wrong**. Case 4, "stray dog bite broke skin do
we need rabies shots", expected `animal-bite-first-aid`, got `dangerous-animals-encounter`. The emulator runs had shown
0, so the phone's GPU model picked differently. CLAUDE.md: wrong card must stay 0 on both corpora, on JVM and device.
And the test passed anyway: `RadioCardEvalTest` checks `wrong == 0` only in `codeOnly` mode.
1. Make the device test fail on any wrong card in model mode too (`check(wrong == 0)` after the SUMMARY line).
2. Find which stage accepted the pick (`CardRouter.route` re-check or `RadioCardFallback.supportsChoice`) and why a
   question about a bite and rabies passed the subject check for an encounter card. Fix it fail-closed: a wrong pick
   must become a menu or "Not covered by radio", never a different card. The model may only pick; code decides.
3. Add the case and the failure mode to the JVM tests (`RadioCardCodeEvalTest` or a unit test with a stubbed model pick
   of `dangerous-animals-encounter`). Tune only on `radio-questions.json`; never look at or tune on the holdout.
4. Report right/menu/not-covered before and after on both corpora (JVM; emulator). Claude re-runs it on the S24+.

## `page-view-1`: open the original PDF page with the passage highlighted (library method P4, Claude 12-04)

Library method, design 5: a result opens the **original page**, drawn by Android's `android.graphics.pdf.PdfRenderer`
(no new dependency), with the passage's boxes highlighted **only if the file's SHA-256 matches the pack's**; otherwise
the page opens with no highlight and says "This copy differs from the indexed one; highlight off". Today BASTION has
no page view (it shows extracted text), so this is new.
- Input: `PageTarget(path, sha256, page, boxes)`. `page` is the 1-based page of the file; each box is
  `[page, l, t, r, b]` in PDF points with the origin at the **bottom left** (Docling's `BOTTOMLEFT`, which Lane B's
  pack writer keeps). Convert with the page's height; a box may sit on the next page (a passage that runs over).
- Hash off the main thread with progress and cancel; cache the verified hash by (path, size, modified time) so a
  2,000-page PDF is hashed once, not on every open.
- Render at screen density into a pooled bitmap; pinch zoom and pan; previous/next page; keep memory bounded (one
  page plus neighbours; `PdfRenderer` allows one open page at a time). Show the printed page number when known.
- Wire it from the Library reader for kit PDFs with a "Show original page" action (page from the passage's existing
  page data if it has one; otherwise page 1). The search results are not changed in this task.
- Tests: JVM test for the coordinate conversion (bottom-left points to top-left pixels, rotated pages too);
  instrumented test that opens a 3-page fixture PDF, matches and mismatches the hash, and checks the highlight state.
  `RetrievalEvalTest` 13/13 and `ZimRetrievalEvalTest` 14/14 unchanged. Report what was tested on the emulator.


## `mesh-auth-1-fix`: four blocking bugs in `mesh-auth-1` (Claude review 12-04 23:00)

Fix on your `chatgpt/mesh-auth-1` branch (rebase it on `origin/claude/hello-e9r4rq` first: `radio-wrong-s24-1` is merged).
1. **A DM is not the public channel.** `MeshAuth` calls a message direct when the channel name is blank (right for
   Meshtastic 2.8.5: a DM gets no conversation title), but `MeshAutoResponder` then drops it in `isPublicChannel`, whose
   `PUBLIC_CHANNEL_NAMES` holds `""`, so `@` and `+` never run unless public answers are on. Classify first: a DM is
   private; a broadcast keeps the private-channel-only default. JVM test: a DM from an approved sender through `offer()`
   runs `@`.
2. **Actions need the sender's node ID** (standard: Meshtastic proves the sender only for PKI DMs and signed packets,
   meshtastic.org/docs/overview/encryption; a display name can be copied). Meshtastic 2.8.5 puts the sender's node ID on
   each notification message's `Person` (`setKey(msg.node.user.id)`, `MeshNotificationManagerImpl.kt` ~line 1129; check
   it in the 2.8.5 source and cite it). `@` and `+` run only in a DM whose `Person.key` is on the approved list; approving
   a radio from the inbox stores its node ID with its name; existing name-only approvals keep `?` cards but get no actions
   until approved again (say so on the Mesh screen); no key, no action, no reply. `?` keeps its current rule.
3. **Exact match on callsign parts, not the whole string.** Meshtastic's TAK server names a unit "SHORT - Long Name"
   ("SIMB - BASTION Sim B") while the notification sender is the long name, so the asker never resolves and distances
   come from BASTION, not the asker. Match exactly (case-insensitive) against the whole callsign, the short name or the
   long name; never a substring. Test with the simulator's names: `@SIMB`, `@BASTION Sim B`, and "from you" distances.
4. **"Known: none." is false.** `Nav.answer` gets `listOfNotNull(to)`; pass the known units again (or drop the clause).
5. **The pin half of `MeshAuthorizationTest` tests nothing**: `+Fixture 0,0` does not parse (`Pins.parse` needs 3-7
   decimals). Use `+Fixture 44.14470,-114.91700` and reset/check the status on each iteration.
6. With it: reserve the global cap per answer, not per packet; `navigationTarget(direct = false)` by default (fail
   closed); update `assets/help/faq.md` and `docs/FAQ.md` (`FaqTest` keeps them identical) for the DM and node-ID rules.
7. **Release logs name no radio** (follow-up to `log-privacy-1`, Claude 23:50): `MeshAutoResponder` logs `pin-saved sender=`, `nav-answered sender=`, `nav-route sender=`, `nav-nearest sender=` and `auto-answered sender=` at INFO in every build, which puts the user's contacts in the system log. Release builds log the event, counts and bytes only; names and node IDs only under `BuildConfig.DEBUG`, through one helper like `ai/SearchDiagnostics`. Extend `SearchLoggingGuardTest` to `mesh/MeshAutoResponder.kt`, and add `sender=` to the release-build leak pattern in `tools/phone-check.ps1` (its privacy check, with the mesh tag).
Full JVM suite and lint; on the emulator with the simulated radios if notification access can be granted (if not, say so).

## `radio-model-eval-1`: measure the radio fix in model mode (Claude review 12-04 23:00)

`radio-wrong-s24-1`'s before/after table is code-only mode, which the change cannot affect. Run `RadioCardEvalTest`
in model mode (not `codeOnly`) on the emulator on both corpora, at `f20addff` (before) and at the merged fix (after):
right / menu / wrong / not covered for each; wrong must be 0 after. Add two JVM tests: two cards with equal evidence plus
a model pick give a Menu; a pick of `animal-bite-first-aid` for the dog-bite question gives Found or a menu holding it.
Freeze the card fixture the new test uses (copy the two cards into test resources) so a card edit cannot break it.

## `ask-route-check-1`: the same wrong-card path in Ask (Claude review 12-04 23:00)

`AskSession.kt` (~line 114) calls `CardRouter.route(model, ...)`, re-checked only by the body-text `subjectMatches`, the
check that let the S24+ send `dangerous-animals-encounter` for a dog bite. Apply the same rule as the radio fix (the
model's pick must pass `RadioCardFallback.supportsChoice`, or one shared function both use), failing closed to the
menu. JVM test with the real cards (frozen fixture) for the dog-bite question; `CardEvalTest`/Ask measurements before
and after, wrong cards 0.
