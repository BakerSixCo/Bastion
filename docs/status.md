# BASTION status

**Updated:** 2026-11-21 · **Milestone:** 0 complete, 1 complete on emulator, 2 in progress (local AI answers from the library + offline Wikipedia, with citations, on the emulator)

## Milestone 0 — environment & architecture (complete)

Environment audit (all facts below: **tested in this session** unless noted):

- Execution context: **Anthropic cloud container**, not the owner's computer.
  Ubuntu 24.04, x86_64, 4 cores, 15 GB RAM, ~61 GB free disk.
- **No /dev/kvm** → no hardware-accelerated emulator in this context, ever.
  Emulator runs happen on the owner's computer or a physical device.
- JDK 21 (OpenJDK 21.0.13) and Gradle 8.14.3 preinstalled. No Android SDK,
  no adb, no AVDs, no attached devices.
- No Android plugin enabled on the Claude account (checked: empty list).
- Network: Maven Central / Gradle portal reachable; **dl.google.com and
  maven.google.com blocked** in the default environment → Android SDK and
  AGP cannot download here. Remedy executed: created personal cloud
  environment **`bastion`** (allows exactly those two hosts, linked to this
  repo). This session could not switch onto it mid-run; a build-verification
  session runs there instead.
- Architecture decision: **Option B** (dashboard + owned library/search,
  companions launched) — see docs/reuse-assessment.md.

## Milestone 1 — offline application foundation (in progress)

Implemented (v0.1.0, `android/`):

- Home with honest status cards (library stats, Local AI **not installed**,
  companion-app detection via `<queries>` + launch, storage).
- Ask: labeled retrieval-only search (no fabricated answers).
- Library: SAF import of .txt/.md, binary sniff + 20 MB cap + duplicate
  (SHA-256) rejection with clear messages; FTS4 index; snippet results;
  reader with term highlighting and provenance line; originals preserved
  under `files/library/`.
- Labeled sample document (contains unique marker `JUNIPER-7-ACTUAL` for the
  offline-proof protocol).
- No INTERNET permission in the manifest.
- Unit tests for the pure-JVM text helpers (binary sniff, FTS query
  sanitizing, highlight ranges).

## Test evidence

### guide-challenge-5: the second door stays out; the phone keeps revised (2026-12-11, tested on the PC)

The pre-registered challenge (plan 0c49516c, amendment 719c7247, freeze e9ad9168) was opened once. It compared
revised plus door 2 (rule O, θ 0.30) against revised, paired by unit. Report:
`docs/chatgpt-tasks/guide-challenge-5-report.md`; numbers in `tools/knowledge/source-pilot/guide-challenge-5/results.json`.
- **Set:** 3,592 lines, written by Gemini, Qwen2.5-14B and Phi-4. 403 uncovered topics (named 170, described 180,
  sibling 53), 420 lay units, 75 details. Two blind Claude Sonnet audits dropped 39 topics and 1 lay unit. The local
  families came out short of their targets; the stopping rule was fixed in advance, so the set stands.
- **Outcome: rule 2, the phone keeps revised.** The door met three of the four conditions:
  - lay 344 vs 329 of 420 (15 better, 0 worse, exact one-sided McNemar p = 3.1e-5);
  - uncovered honest 289 vs 289;
  - detail 73 vs 73 of 75.
  It failed the standing uncovered bar: 114 of 403 not honest, one-sided 95% upper bound 32.2% (bar 5%).
- **The bar fails on today's phone search, not on the door.** Door, revised and the hybrid give identical uncovered
  results (0 discordant units). Most misses are the new "described" topics, where a topic is told without its name:
  revised is honest on 75 of 180 of them, against 165/170 named and 49/53 sibling. Named and sibling alone give 9 of
  223 not honest, a 6.9% bound (post hoc, context only).
- Claude rechecked the decision numbers with separate code: p = 0.5^15 = 3.05e-5; Clopper-Pearson bounds 32.21% and
  6.94%; slack 4.
- **Open:** the phone's search lists a page for most described topics that no guide covers. Whether to plan a fix is
  the owner's call. Nothing was changed.

### Kiosk, kit pins and app PIN hardening, device checks (harden-1, 2026-12-11)

harden-1 (lane A, merged 12-10) changed kiosk mode, kit installs and the app PIN without any device run. These checks
ran on the clean AVD `Bastion_Clean` with BASTION as device owner. The debug build was used unless a line says release.
- **Found on the emulator and fixed:** turning kiosk off from any screen except the one that started it did not work.
  - Android lets only the activity that started lock task stop it; from Home, `stopLockTask` threw "Invalid uid".
  - The restrictions were cleared after that call in the same block, so they were skipped. In a release build that
    leaves USB debugging blocked with kiosk off.
  - Tasks opened while locked (Home, the dialer) also kept the phone locked, with Android Settings blocked, until a
    restart.
  - Fix: the restrictions are applied on their own. Turning kiosk off now ends lock task the documented
    device-owner way: it revokes the lock-task allowlist with `setLockTaskPackages`, which ends every locked task,
    then restores it. "Stop managing" uses the same exit. `KioskFeaturesTest` checks the wiring.
  - Retested: with three locked tasks, kiosk off from Home gave lock task NONE, all five restrictions cleared, and
    Android Settings opened with no restart. A second on/off cycle from one screen also worked.
  - **Fixed release build, driven through the emulator console with adb cut:**
    - Kiosk on cut adb.
    - Kiosk off from BASTION's Settings in the Home task (not the task that turned it on) took effect at once.
    - Then, with no restart: "Phone settings" opened Android Settings; Build number tapped 7 times unlocked
      Developer options; USB debugging switched on; adb connected again.
    - Lock task was NONE and none of BASTION's restrictions remained in force.
    - Side effect: on this fallback path Android closes the screens that were open under kiosk, and BASTION shows
      Home. Android clears every task that loses the lock-task allowlist. Turning kiosk off from the screen that
      turned it on closes nothing.
- **The S24+'s current build (release) has the bug. Rehearsed on the emulator with that build:**
  - Kiosk on turned adb off on the emulator too.
  - Kiosk off from Home, driven through the emulator console: Android Settings stayed blocked.
  - After a restart: lock task off, restrictions cleared, Android Settings opens.
  - The emulator turns adb back on at boot by itself, so the S24+'s last step (USB debugging back on by hand in
    Developer options) could not be rehearsed.
- **Kiosk (tested on emulator):**
  - Kiosk on applies four restrictions: factory reset, safe boot, adding users and USB file transfer. The debug build
    keeps adb.
  - Android Settings is refused as a lock-task violation.
  - Phone, Messages and Recents open; Home returns to BASTION once "Apply setup" has run.
- **"Pair Bluetooth radio" in kiosk mode (tested on emulator):** it never opens Android's pairing screen. That screen
  needs Bluetooth scan permission, which BASTION does not hold by design, so the button falls back to its note. The
  note sent people to Meshtastic, which is not tested inside kiosk. It now names the route that works: turn kiosk
  off, pair in Meshtastic → Connection, turn kiosk back on.
- **Kit pins (tested on emulator):**
  - The pinned F-Droid APK installed.
  - Two APKs were refused before any install started: a copy with one byte added, and a valid APK not in the pins.
  - No staged copies were left in BASTION's cache.
- **App PIN and screen privacy (tested on emulator):**
  - BASTION asks for the PIN after the user leaves it for another app and returns.
  - A screenshot of the PIN screen is entirely black. A Guides page captures normally.
  - The wrong-PIN count survives a force-stop: the fifth wrong PIN after a restart started a 30 s wait, then 60 s and
    120 s.
  - The wait follows elapsed time: with the clock moved one hour ahead, the correct PIN was still refused ("Wait 37 s").
  - After a reboot, the outstanding 120 s wait starts again in full.
  - `AppLockTest` passes (2 of 2).
  - Left untouched in the foreground, BASTION was still open at 4 min and showed the PIN screen at 5 min 15 s.
- **Not tested:**
  - Any of this on the S24+.
  - Bluetooth pairing inside kiosk mode with a real radio.
  - Factory reset and safe boot while blocked (never invoked).
  - Capture on the mesh inbox, casualty log and note screens: wiring only (`SecureScreenTest`).
  - A file-picker import returning to the PIN screen, and a note draft surviving the re-lock.

### Leftover "Ask" wording (2026-12-11)

Guides replaced the Ask tab on 12-07, but ten user-facing texts still named Ask. They now say "library search". One
was wrong in release builds: the pack switch "Use in Ask" said "The AI on this phone answers from it", though release
builds have no chat model. It now reads "Use in library search: Library search shows passages from it." The same fix
went into `phone-check.ps1`'s person-only items. Seen in the release build on the emulator (ZIM card text); JVM tests
and lint pass.

### Wipe crypto-erase, stage 2: private stores encrypted (wipe-3, 2026-12-10, owner "Yes" to SQLCipher)

A Tink keyset, wrapped by a non-exportable Android Keystore key, encrypts BASTION's private stores:
- SQLCipher: the library index and the mesh inbox;
- streaming AEAD: library originals and extracted text;
- AEAD: the casualty log, the TAK package and the approved radios.

The wipe deletes the Keystore key first (NIST SP 800-88 cryptographic erase), then the files. Existing data migrates on
first start and can be resumed. Lane A wrote it; Claude reviewed it and fixed it on the emulator (2a27c788).
- **Tested on emulator:**
  - **Migration over the emulator's real data:** 304 documents with a 160 MB index, about 100 s for the index and
    165 s for the files. Afterwards every store is encrypted on disk, with the same document count and size. The
    data was backed up to the PC first.
  - **Device tests pass:** `EncryptedDatabaseTest`, `OriginalPdfTest`, `AppLockTest`, `MeshAuthorizationTest`,
    `OriginalPdfScreenUiTest`, `DocImportTest`, `PackScopeTest` and `SendToAtakDeviceTest` (ATAK installed).
  - **Evals:** `RetrievalEvalTest` 13/13. `ZimRetrievalEvalTest` 13/14: the same CPR miss and average passage length
    the base has recorded on this WikiMed file since 12-07.
- **Found on the emulator and fixed:**
  - Migration crashed BASTION. SQLite's ATTACH opens with the source's flags, which lacked CREATE_IF_NECESSARY.
  - An encryption or key failure crashed every start. Now the Library and Mesh screens say why and list nothing.
- **Search speed (tested on emulator, `LibrarySearchSpeedTest`, BASTION's own library):**

  | | Plain SQLite (median) | SQLCipher, tuned (median) |
  |---|---|---|
  | Library search | 467–508 ms | 1,385–1,664 ms |
  | Retrieve | 162–193 ms | 288–319 ms |

  Tuning: a 16 MB page cache and memory security off, on every connection. Library search reads whole documents for
  its snippets, which is where the encryption cost shows.
- **Tested on the PC:** 555 JVM tests, lint, and the release build.
- **Release build (R8), tested on emulator (12-11, new clean AVD `Bastion_Clean`):**
  - The pre-wipe-3 release build was installed first and given a ZIM and two documents. It was then updated to the
    wipe-3 release build, keeping its data.
  - SQLCipher loaded and keyed. Both documents were still listed and searchable after the migration.
  - `release-smoke.ps1` passed: ZIM search, PDF import, and library search finding the new PDF with no AI answer.
    The script was out of date: it opened the Ask tab, which Guides replaced on 12-07, and it read queries from the
    log, which release builds do not write. It now opens library search from Guides and reads result counts and the
    screen.
- **S24+ (owner "Yes", 12-11):**
  - Before the update, library + reference search took 2.3–3.7 s (median about 2.6 s, 6 searches); the library held
    2,048 documents.
  - The wipe-3 release build installed as an update. adb lost the phone as soon as BASTION started. BASTION is the
    phone's device owner, and in release builds kiosk mode turns off USB debugging (harden-1, merged 12-10). That
    hardening's device-owner checks had not been run, and I did not flag it before installing.
  - The kiosk switch did not say it turns off USB debugging. It now says so, and `phone-check.ps1` gives that hint
    when it finds no phone.
  - The owner turned kiosk off, restarted the phone and turned USB debugging back on; adb came back. BASTION was no
    longer device owner by then (only Samsung's own Knox Guard admin was listed) and no user restrictions were in force.
  - **Tested on Galaxy S24+ (12-11, release build from d8d23c3f, APK SHA-256 e53688ed…):**
    - It installed as an update. No BASTION crash or ANR is on record since the morning's wipe-3 install.
    - Migration: SQLCipher loads, the Library still lists 2,048 documents, and library + reference search returns 5
      sources for each question.
    - Search speed, measured the same way as before the update (rattle snake bite, water purification bleach,
      hypothermia treatment, twice each; the time BASTION logs per search): 2,190–3,406 ms, median 2,905 ms, against
      2,329–3,698 ms, median 2,646 ms, before encryption. The median is about 10% slower.
    - `phone-check.ps1`: everything passed except device owner and home screen, because BASTION was no longer device
      owner. With the owner's "Yes", Claude set it again over USB (`provision.ps1`'s `dpm set-device-owner` step; the
      phone has no accounts) and tapped "Apply setup" (permissions, Location, home screen). Kiosk stayed off and adb
      stayed connected. `phone-check.ps1` then passed every check.
  - Not verified on the S24+: that the stores are encrypted on disk (a release build cannot be read over adb; checked
    on the emulator), and kiosk mode on this build.
- **Not tested:**
  - the wipe itself on a device (it is never run in an instrumented test);
  - recovery from physical flash.

### Guides filter: common words need a rarer one (2026-12-08, owner "Yes")

The phone's Guides filter now uses Elasticsearch's common-terms rule over "any word" (`guide/GuideFilter.kt`; the PC
reference is `guide_test.py` variant "common"). A word on at least a fifth of the pages ("signs", "first", "aid",
"how") lists pages only alongside a rarer query word; a word no page holds counts as rare.
- **Tuning set (PC):** lay recall 75/87 groups and the covered subject's page 86/95, both unchanged. Uncovered topics
  with nothing listed: 13/27, up from 8/27.
- **JVM tests (tested on the PC):**
  - `GuideFilterTest` (6) matches the regenerated golden file on every case: the tuning questions, their paraphrases
    and typed checks.
  - A new test: "what are the signs of malaria" lists nothing and names "malaria"; "snake bite while on warfarin"
    lists the snake page first and names "warfarin".
  - All 55 tests in the `guide` package pass.
- **Emulator (Medium_Phone_API_37.0, debug build):**
  - "signs of malaria" shows "Words not in any guide: malaria" and "No matching guide. Individual questions are not
    covered."
  - "snake bite on warfarin" lists "Venomous Snakes at Work (NIOSH)" first, with "Words not in any guide: warfarin".
- **Not tested:** the S24+, a release build, the spoken-phrase path into the filter.

### Meaning-based ranking for the Guides filter (2026-12-08, owner "Yes"; tested on the PC, tuning set only)

The test behind decision 19 ("an embedding model only if it beats plain search") was run on the screen typed words now
reach: the Guides topic filter, measured like guide-test-1. Report: `docs/chatgpt-tasks/guide-dense-1-report.md`.
Scripts: `tools/knowledge/embed-test/`. The holdout was not opened, nothing is frozen, and the phone is unchanged.

- **EmbeddingGemma (300M) passes both Guides bars at every floor from 0.40 to 0.48.** At 0.42 it finds the right
  page for 82/87 lay groups (94%) and lists nothing for 26/27 uncovered topics.
  - The phone's any-word filter: 75/87 and 8/27.
  - All words: 2/87 and 27/27.
- **bge-small (33M) beats the any-word filter on both counts at floors 0.61–0.70.** It passes both bars only at
  0.73, a floor read off the tuning set with no margin.
- **Trinity 12-08 (3/3, `docs/kb-research/guide-dense-trinity-2026-12-08/`): not yet.** Keep filter A and keep the
  holdout sealed. First come:
  - the licence and provenance check;
  - a tuned word search with lay entry terms;
  - a larger sealed set of uncovered and short queries;
  - a phone check that the phone's scores match the PC's.
- **guide-tuned-1 (12-08, steps 1–2; `docs/chatgpt-tasks/guide-tuned-1-report.md`):**
  - **Licence:** EmbeddingGemma 300M is Gemma-terms and gated. EmbeddingGemma 2 (Oct 2026) is Apache-2.0, not gated,
    and ships as an official LiteRT-LM file. It has not been measured.
  - **Tuned word search:** it cannot keep quiet on uncovered topics without losing lay recall or the covered page.
    The common-terms rule is a free gain over filter A (uncovered quiet 13/27 vs 8/27, nothing else lost).
  - **The 300M model at 0.42** lists the covered subject's page for only 10/95 qualified groups; filter A lists it
    for 86/95.
  - **A word-plus-meaning hybrid** gets 85/87 lay, 25/27 uncovered and 84/95 covered: one question short of the
    uncovered bar, with its floors read off the tuning set.
- **EmbeddingGemma 2 (Apache-2.0, the LiteRT-LM file the phone would load), PC, tuning set.** It runs through
  `litert-lm` 0.19.1, the app's version. No setting meets all three bars.
  - Hybrid at high 0.73, low 0.63: 85/87 lay, 20/27 uncovered quiet, 84/95 covered.
  - Hybrid at high 0.73, low 0.72: 26/27 uncovered quiet, but only 39/95 covered.
  - The 300M model, which cannot ship, separated better (25/27 at 84/95).
- **Bigger sealed test built (guide-challenge-1, 12-08, owner "Yes"; trinity step 3; plan
  `docs/chatgpt-tasks/guide-challenge-1-plan.md`).** Sealed in `.sealed/guide-challenge-1.jsonl`; only
  `guide-challenge-manifest.json` (hashes and counts) is committed. Claude never read the sealed questions.
  - **Who wrote it:** 4 fresh Claude Sonnet writers (not Google's family), told nothing about the search. 2 fresh Sonnet
    auditors judged the uncovered and lay questions blind, mixed together.
  - **188 uncovered topics** (of 320 written), over 38 of the 40 domains. Bar: at most 4 listed (upper bound 4.8%).
  - **166 lay situations** (of 171) for the 57 pages. Bar: 80% with a right page in the first 5.
  - **83 covered-subject-with-uncovered-detail questions** (of 228). Bar: 80%. Kinds: gear 21, medicine 18,
    condition 16, place 16, population 12, symptom 0.
  - **Shapes:** each unit has keyword, question and spoken wordings, plus a code-made misspelling (reported, no bar).
  - **Limits:**
    - No uncovered topic survived from domains 1 (wilderness survival) or 6 (human medicine). Every candidate there
      was in some page's text, or repeated an existing topic. Field-medicine misses are tested only by the older sets.
    - No symptom detail survived: the pages name the symptoms.
    - Most detail questions were dropped because a page names the detail beside the subject. The rule is unchanged.
  - **Pilot (unsealed, 6 lay units, not a result):** the phone's filter found the right page for 2 of 6 Claude-written
    situations.
  - **Opened once, at freeze,** with a committed freeze file naming one candidate (plan, "When it is opened").
- **Flagship ceiling, Qwen3-Embedding-8B (12-08; PC, 4-bit, tuning set; `guide-tuned-1-report.md` section 4).**
  - The best balance is 84/87 lay, 25/27 uncovered quiet, 85/95 covered. That is the 300M model's ceiling, one
    uncovered topic short.
  - Quiet on all 27 only at 66/95 covered.
  - So a bigger model doesn't solve it: a covered subject with an unknown detail looks like an uncovered topic to every
    model tried. Left: per-page entry terms, or an owner call on whether such questions should list the subject's
    page.
  - Disk was freed for it (Gradle cache, `Bastion_Clean` emulator; owner 12-08). Recreate `Bastion_Clean` before the
    next device-owner test.
- **Guides "revised" search on the phone (12-09, decision 21; guide-challenge-4's primary).** `guide/GuideRevised`: the
  names-only hybrid (`guide/GuideHybrid`) decides whether anything is listed and names the unknown words; the owner's
  tag search (`guide/GuideTags`, restored from 5ac015e3, float16 asset `guides-tags-vectors.bin`) orders the pages, then
  the hybrid's own; first 5. Without the model, word search, said on screen.
  - Tested on the PC: `tools/knowledge/source-pilot/guide_tags_build.py` writes the golden file from
    `guide_tags.revised_candidate()` on 1,040 unsealed questions (`guides-revised-golden.json`; 813 list a page).
  - JVM (`GuideRevisedTest`): with the PC's scores every case lists the PC's pages and unknown words; with the PC's
    question vectors (104 cases) too. 528 JVM tests (PodLiveSimTest flaked once, passed on rerun), lint clean.
  - Tested on the emulator (`GuideMeaningParityTest`): 1,040 of 1,040 identical to the PC, question vectors cosine
    1.000000; median 139 ms to embed a question plus 4 ms to rank.
  - Release build (R8) builds; arm64 APK 48 MB.
  - Tested on the S24+ (12-09, release build, owner "Ok"): installed over the 12-05 release build (data kept); the
    meaning model copied, SHA-256 checked; `phone-check.ps1` all automatic checks pass (build current, meaning model
    present). Guides says it finds pages "by topic, heading and meaning". Seven typed questions, not from any test set,
    list exactly the PC's pages in the PC's order (`revised_candidate`), with the same words named as in no guide:
    snake bite (5), choking (3), creek water (5), cold numb fingers (3), bee sting with throat swelling (4), malaria
    (4 pages, "malaria" named as in no guide), and a bitten-by-a-rattler sentence (nothing listed on both; the second
    door, guide-challenge-5, is for such questions). Speed on the phone not measured.
- **Guides tag search: the owner's tags design (12-09, decision 21; on the phone 5ac015e3, back out by the sealed test's rule; it orders the pages of "revised" above).**
  - Sealed test guide-challenge-2 (tested on the PC; `docs/chatgpt-tasks/guide-challenge-2-report.md`): right page for
    more lay situations (153 vs the hybrid's 141 of 158, p = 0.0009), but a page listed for more uncovered topics
    (nothing listed 102 vs 142 of 222; honest 195 vs 222) and 57 vs 61 of 67 details. By the pre-registered rule the
    app is back on the hybrid (JVM tests and lint pass). Next: tags rank, the hybrid's threshold decides whether
    anything is listed; measured on the unsealed sets, then a fresh sealed set (guide-challenge-3).
  - guide-challenge-3 (tested on the PC, 12-09; `docs/chatgpt-tasks/guide-challenge-3-report.md`): revised found more
    right pages (lay 129 vs 123 of 139, p = 0.016), was tied on nothing listed (138 vs 138 of 218) and on detail (58 vs
    57 of 60), but was scored 197 vs 214 honest, so the app keeps the hybrid. The gap was a stemmer bug in the PC judge;
    post hoc, revised scores 214. The judge is fixed (`test_honest.py`).
  - guide-challenge-4 (tested on the PC, 12-09; `docs/chatgpt-tasks/guide-challenge-4-report.md`): rule 1 met. Revised
    vs hybrid: lay 210 vs 199 of 227 (14 better, 3 worse, p = 0.0064), uncovered honest 180 vs 180 of 183, nothing
    listed 123 vs 123, detail 63 vs 63 of 65; all bars pass. Next: port revised to the phone (JVM golden test, emulator
    parity), then the S24+ with the owner's OK.
  - 966 tags and 487 situations for the 57 pages (Claude, from each page's text; every snippet verbatim, checked by
    code), 199 hidden "not covered" entries, ranking frozen as `guide_tags.FINAL` (`tools/knowledge/guide-tags/`).
  - PC, tuned on a Gemini dev set (optimistic): right page in the first 5 for 295 of 342 everyday situations (names-only
    search 175); 86 of 120 uncovered left empty (81); older tuning sets unchanged.
  - Emulator: 1,040 of 1,040 golden cases identical to the PC (`GuideMeaningParityTest`); median 177 ms to embed a
    question plus 4 ms to rank; "grandma swallowed some meat and her lips are turning blue" lists Choking first (the
    names-only search listed nothing).
  - Not yet (no people, decision 22): a blind tag check by local Qwen2.5-14B.
- **Guides meaning search on the phone (12-08; parity tested on emulator; the phone's search 12-09 until "revised" above, now its listing gate).** The frozen hybrid (Snowball words +
  EmbeddingGemma 2 over page names) now runs in the app: `guide/GuideHybrid`, `guide/GuideMeaning`. Phone vs PC: 578 of
  578 golden cases identical, question vectors cosine 1.000000 (`GuideMeaningParityTest`, emulator; median 320 ms per
  question). Without the model, word search, said on screen. `provision.ps1` copies the model; `phone-check.ps1` checks
  it. Not yet run on the S24+.
- **Sealed Guides test opened once (guide-challenge-1 + holdout, 12-08; PC; `docs/chatgpt-tasks/guide-challenge-1-report.md`).**
  - Three frozen candidates were scored: the phone's filter, words (Snowball stemmer), and hybrid (words +
    EmbeddingGemma 2 on LiteRT-LM 0.19.1).
  - **Lay situations** (bar 80%): 70, 69 and 80 of 166. All three fail.
  - **Uncovered topics:** honest 182/188 for all three, a 6.2% bound against the 5% bar. Nothing listed: 34, 33 and
    105.
  - **Details** pass: 80, 80 and 78 of 83.
  - **The holdout** passes for all three (hybrid lay 195/199, covered 296/334).
  - **By the pre-registered rules:** the phone keeps its plain filter (Snowball gave no gain on fresh data). The
    hybrid replaces it after the phone-vs-PC parity check: lay 14 better and 3 worse than words (McNemar p = 0.006),
    with no more near misses.
  - The Guides screen now titles results "Pages with only your other words" when some typed words are in no guide.
- **Official entry terms and a subject gate (guide-entry-1, 12-08, owner "Yes, build them"; PC, tuning set;
  `docs/chatgpt-tasks/guide-entry-1-report.md`).**
  - 55 MedlinePlus "also called" and "see" names for 22 topics (`tools/knowledge/entry-terms/`) changed almost
    nothing: 75/87 lay, 13/27 uncovered, 87/95 covered.
  - Gating listings on subject names dropped lay recall to 19/87.
  - Found instead:
    - lay already meets the bar (80/87) when a page sharing the answer's topic counts, as the challenge set rules;
    - the stemmer splits "dehydrated" from "dehydration";
    - half of the uncovered topics still listed get there only through general words (set, make, bad, start, dig,
      system, plant).
  - Next lever: a standard stemmer and a published stop list.
  - Disk freed 12-08 (owner "Yes"): the seven state packs' Overpass caches (`tools/maps/state-*-roads.osm`, about
    10 GB), pip's cache and the flagship files. The packs stay; a rebuild downloads the caches again. The page file
    has grown to 28 GB and shrinks only on a restart.
- **Not done:**
  - the frozen floor and the one-time holdout check;
  - any phone measurement (LiteRT loading, latency, memory, size);
  - the model's licence and provenance review (Gemma terms; the test used unsloth's ungated copy of Google's weights).

### Retrace trail, "walk back the way I came" (2026-12-08, borrow-features trinity 3/3, memory only 2/3)

- **What it does:** Home → position card → "Trail" (and EMERGENCY → "Walk back the way I came" once a trail exists)
  starts, stops and follows a trail, like Garmin TrackBack and Apple Watch Backtrack. `nav/Trail.kt` (record and
  guide, pure logic), `nav/TrailSession.kt` (the one trail, in memory), `ui/TrailScreen.kt`. The map draws it in
  orange.
  - Recording keeps a fix when it is accurate to 50 m, at most 30 s old, and at least 15 m (or twice its accuracy)
    from the last point. A stretch with no usable fix for over 20 s across more than 50 m is marked and drawn dashed.
  - Walking back follows the trail point by point from its newest end, never across to another part of the trail
    while the walker is still on the stretch being followed (switchbacks). Only after the walker has left that
    stretch by over 50 m and stands on an earlier part of the trail does it carry on from there. It shows the
    distance and bearing to the next trail point, the distance along the trail to its start, "You are N m from your
    trail", a warning on stretches with no fix, and what the arrow does not know.
  - The page says first: "Kept in memory only, never saved." While a trail records or guides, BastionService runs as
    a location foreground service (also when "always on" is off), so GPS keeps coming with the screen off.
- **Bugs found and fixed while testing:**
  - Started while standing still, a trail got no start point: Android sends the regular fixes only after 10 m of
    movement, and the last one was over 30 s old. `LocationSource.freshFix()` now asks GPS for one fix when a trail
    starts.
  - A simulated 5 km walk with independent ±4 m jitter on every 1 s fix recorded 11.7 km. The test now uses the
    standard GPS error model (Gauss-Markov, 30 s correlation), and the step is 15 m or twice the accuracy.
  - Guidance could point back at a point already passed when a cut corner was noticed late, until the 50 m rejoin
    rule caught it (51 m behind). Fixed with a "past the end of the stretch" check.
  - The TAK card's "Forget" button broke at 200% font (`FontScaleUiTest`): its row now wraps (`FlowRow`).
- **JVM tests (simulated walks, tested on the PC):** `TrailTest` (10), each walk over 20 random seeds.
  - Forked walk (a 250 m spur out and back): walked back, it turns into the spur at the junction. It always points
    at a trail point at most 60 m away and never back up the trail. Near the spur's tip, where both legs lie on one
    line, it may turn back before the tip.
  - Skipping the spur on the way back: it carries on from the earlier track and gets home.
  - Switchbacks 20 m apart: followed leg by leg. The next point is never more than 75 m ahead or 45 m behind along
    the trail; a jump to the leg below would be 150 m or more.
  - 5 km walk with 2 minutes of lost GPS: one gap, shown as straight; recorded length 5,051 to 5,111 m; worst
    target 47 m ahead and 11 m behind along the trail; home every time.
  - Ten minutes standing still with drifting GPS: at most 5 points and 62 m of drift (bound in the test: 6 and 80).
  - Source checks: no file, preference, database, saved UI state or track file in the trail code; the memory-only
    notice comes before any button.
- **Tested on emulator** (debug build, `Medium_Phone_API_37.0`, simulated GPS by `adb emu geo fix`, a fix every 11 s
  while locked):
  - A forked walk (200 m north, a 100 m spur east and back, then 212 m north-west) recorded with the screen locked:
    every 20 m step was kept, 24 points and 460 m. BastionService ran with the location type (0x8).
  - Location turned off for over a minute mid-walk, then on: recording carried on, and the stretch was drawn dashed
    (600 m, 26 points).
  - Walking back with the screen on: at the far end "20 m at 135° SE" with the no-fix warning; past the junction
    "30 m at 090° E" into the spur; near the tip "50 m at 270° W"; then "30 m at 180° S"; at the start "You are back
    at the start of your trail."
  - Nothing stored: all 369 private files of BASTION were the same size and time before and after, and none holds
    the trail's coordinates.
  - At 200% font the trail page has no broken words. `FontScaleUiTest` passes 7/7.
- **Not tested:**
  - A real walk on a physical phone (the trinity's 5 km, screen locked, within 15 m).
  - Battery use over hours.
  - The wipe PIN with a trail recording: not run, because it erases the emulator's set-up data. The trail's only
    copy is process memory, which the wipe's restart ends.
  - The notification text while recording: notifications are off for BASTION on this emulator.
  - Doze over hours with the screen off.
  - The release APK.
  - Guiding pages and the EMERGENCY button at 200% font.

### Red Cross First Aid app beside BASTION (2026-12-08, owner "Yes")

The American Red Cross's own first-aid app (`com.cube.arc.fa`; IFRC's `com.cube.gdpc.fa` is the alternative) is
handled like a companion app:
- **On Home:** it gets a tile when it is installed.
- **Device manager:** it is never hidden, and it is allowed in kiosk mode. BASTION grants it no permissions.
- **Settings → Kit apps:** it is listed with where to get it.
- **Setup guide:** step 13 is an optional "Get Red Cross First Aid" step.

Its Google Play listing (checked 12-08, updated Nov 27, 2026) says its content is preloaded and works "even without
reception or an Internet connection". It is on Google Play only, with no official direct download, so the kit cannot
pin or carry it, and it needs a Google account.
- **Owner, the same day:** "I'm not logging into Google." On the owner's phones it never shows.
- Aurora Store, the only no-login route, is not offered. It uses shared anonymous accounts that Google keeps banning,
  and its login service has been offline before. Unofficial APK copies are not used either.
- Settings lists the app only once it is installed. The setup step says it needs a Google account, and that the
  Guides tab has the official first-aid pages without one.
- **JVM tests:** `AppStoreKeptTest` (4) checks the packages, Home, the kiosk keep-list, no granted permissions, the
  manifest queries and the Settings and setup wording. All `ui` and `device` JVM tests pass, and lint is clean.
- **Tested on emulator, before the rewording:**
  - Settings → Kit apps listed the app as not installed. It now hides it until installed.
  - The setup guide showed step 13 with "Get Red Cross First Aid".
  - The reworded text is JVM-tested only.
- **Not tested:**
  - The Home tile with the app installed. The emulator has no Google account to install it.
  - Kiosk mode with it on a device-owner phone.

### Emergency position page (2026-12-08, borrow-features trinity 3/3, Claude's call on the order)

EMERGENCY → "My position" (`ui/PositionScreen.kt`, texts in `ui/PositionText.kt`): the MGRS grid and latitude/longitude
in large print, with accuracy and age. "Send HELP by mesh" hands one fixed message to Meshtastic, where the user presses
Send. The page shows "This may reach no one. It does not call rescue." and names 911, PLBs, satellite messengers and
satellite SOS. While the page is open, GPS asks for a fix every second and the screen stays on.
- **JVM tests (tested on the PC):**
  - `PositionTextTest` (7):
    - The exact message for a known fix.
    - 500 random fixes read back to within 0.000005°.
    - Every case is plain ASCII within 200 bytes, and the usual one is about 120 bytes or less.
    - Old, missing and polar fixes are said plainly.
    - Nothing claims delivery or rescue.
    - One send, only in a button's onClick, and nothing stored.
  - `HomeLayoutTest` (6) still passes, and lint is clean.
- **Tested on emulator** (debug build, `Medium_Phone_API_37.0`, simulated GPS fix by `adb emu geo fix`):
  - Without location permission, the page says "Location not allowed" with an "Allow GPS" button. The message reads
    "HELP NEEDED. My phone has no GPS position yet. Sent from BASTION."
  - With a fix, it shows `11T NJ 6436 2942`, `43.61500° N`, `116.20230° W` and "± 5 m · 10 s ago". The message was
    "HELP NEEDED at 11T NJ 6436 2942 / 43.61500N 116.20230W, accuracy 5 m, fix 06:12 PST. Sent from BASTION."
    TalkBack reads the grid one character at a time.
  - After 4 minutes with no new fix, the page reads "Last known position" and "Last fix 4 min ago. Waiting for a new
    one…", with the grid dimmed. The message starts "HELP NEEDED. Last known position" and keeps the 06:12 fix time.
  - "Send HELP by mesh" opened Meshtastic's "Share to…" screen. Nothing was sent, and the simulator radios were not
    running. Back in BASTION, the page said "Handed to Meshtastic. Press Send there. BASTION cannot tell whether
    anyone receives it."
  - Meshtastic's Back goes to the launcher, not to BASTION, because the share opens Meshtastic as a new task. The user
    comes back through Recents or Home.
- **Not tested:**
  - A real GPS fix on a physical phone.
  - The release APK.
  - A message actually crossing the mesh.
  - Large font sizes on this page.
  - Whether a stationary phone keeps getting fresh fixes: Android's GPS listener at the slow rate waits for 10 m of
    movement, which is why the page asks for 1 s updates while open.

### Guides screen (2026-12-07, owner "Proceed", build-sheet decision 20)

- **JVM tests (tested on the PC):** `GuideFilterTest` matches the PC filter on all 536 golden cases
  (`guides-filter-golden.json`); `GuideStoreTest` loads the 57 pages and refuses bad items one by one.
- **Tested on emulator** (debug build, `Medium_Phone_API_37.0`, airplane mode on):
  - The bottom tab reads "Guides". The screen shows 7 Emergencies tiles and the topic list by area.
  - The Snakebite tile lists 3 pages. A page opens word for word with its publisher, the publisher's review date, a
    "Checked current" date and the source URL as plain text.
  - "my buddy got bit by a rattlesnake" lists the NIOSH snake page first, with "Words not in any guide: buddy, got".
    That page opens at its "Rattlesnakes" heading, which is the description, not the first-aid section (same as the
    prototype).
  - "malaria" lists nothing and says "No matching guide. Individual questions are not covered." It also offers "Show
    all topics" and "Search the library". Library search opens with the words carried over, and Back returns to Guides.
  - No BASTION crash was logged.
- **Leftover labels fixed, the same day:**
  - The red EMERGENCY button no longer leads to "No approved emergency guides yet." It opens the 7 emergency tiles
    (official pages), an "All first-aid and survival topics" button and the casualty log. Home keeps one line under the
    button ("Opens the official first-aid pages, word for word.") and stays field-first: tiles placed on Home pushed the
    position card, mesh and search off the first screen (`HomeUiTest` failed), so they sit behind the button.
  - Home's "Ask a question" box is now "Search the library", and Mesh's "Ask AI" button is now "Search library".
    Nothing on the phone promises an answer.
  - **Tested on emulator:** a tile opens its topic in Guides, Back goes to the Guides index and then Home, and "All
    topics" opens the index. `HomeUiTest` (6) and `DisclaimerUiTest` (2) pass on the device; `HomeLayoutTest` checks
    the wiring on the JVM.
  - `FontScaleUiTest` fails once on this emulator: the TAK card's "Forget" button breaks at 200% font size. That card
    shows only with a TAK package imported, and this change did not touch it. Fixed 2026-12-08 (the row wraps).
- **Not tested:** the release APK, a physical phone, the "every page opens within 1 s on the slowest phone" check,
  and a misheard voice query. `adb input text` dropped letters from one long string; typing word by word did not.
  Whether a slow phone drops keystrokes is unmeasured.

### Map flicker and shading seam (2026-12-03, owner report)

- **Flicker:** a zoomed-out view (50 km, several state packs, shaded relief on) asked for more tiles than the 200-image
  cache held, so arriving tiles evicted tiles on screen and the map reloaded forever. Fixed with a byte-sized cache
  (a quarter of the memory limit) and a per-frame tile budget (`map/TileCache`, `TileCacheTest` replays the loop).
- **Seam:** shaded relief, steepness and sun came from the one pack whose box held the screen centre, so shading
  stopped where Oregon's box ends near Meridian. Each tile now picks its own pack (`map/ElevationSource`,
  `ElevationSourceTest`).
- **Tested on the Galaxy S24+ (release build):** 5 screenshots in a row of a still map. Before: 187k–487k pixels
  changed between frames. After: 0 at 50 km, 100 km, 12.5 km and 1 km; shading continuous across the view.
  JVM: 416 tests pass (3 skipped), lint clean.

### Release build on the Galaxy S24+ (2026-12-02, owner "A" + "Go")

Tested on named physical hardware (Galaxy S24+ SM-S926U1, Android 17):
- **Switch without a factory reset:** BASTION's files (19 ZIMs 27 GB, 10 map packs 7.7 GB, docs, speech, kit) moved
  aside with `adb shell mv` (a rename, 1 s), "Stop managing this phone" released the device-owner role (0 accounts,
  1 user), debug build and its test APK uninstalled, release APK (`app-arm64-v8a-release.apk`, 40.4 MB, release key)
  installed, files moved back, Bowditch added, then `provision.ps1 -Apk <release> -Kit <empty> -Maps <empty>`: device
  owner again, mesh inbox access granted. Erased as expected: the imported model, library index, settings.
- **`phone-check.ps1`:** all automatic checks pass except "Apply setup" (home screen) and location permission, both
  person steps. The script itself crashed on a release build (PowerShell 5.1 turned `run-as`'s stderr into a
  terminating error; fixed) and had an unescaped quote that stopped it parsing (fixed).
- **Release smoke test (R8):** PDF import works (the library rebuilds from the docs folder); ZIM search works ("how to
  treat hypothermia" → MedlinePlus passages); the map draws topo tiles, trails and shaded relief and pans without a
  crash. Not yet checked: Bowditch searchable (indexing was still running), a model answer (AI-written answers are off
  in release builds), routing.
- **Bug found (honest state, also in debug builds by the code):** while the first-start import runs, Library shows
  "0 document(s)" / "No matches." and Settings "No documents yet", although 214 documents were already indexed. The
  importer holds the only SQLite connection (no WAL), so the screens' queries wait and show their empty default. Fix
  proposed: write-ahead logging plus a "counting…" state. Person check added to `phone-check.ps1`.
- **Fixed (owner "Now", 12-02):** `LibraryStore` turns on SQLite write-ahead logging (readers no longer wait behind an
  import); Settings says "Counting documents…" and Library "loading…" / "Searching…" until their query returns, instead
  of "No documents yet" / "0" / "No matches.". JVM tests 395/395, lint clean, release build. Tested on the S24+ (release
  build installed as an update, data kept): both screens show 418–419 documents, 0 "unable to grant a connection"
  warnings (33 in 300 log lines before the fix, during the first-start import), and Bowditch is searchable. Not
  re-observed: a screen opened during a long first-start import (that import had finished); a 15 MB labelled test file
  imported later while searches kept answering.
- **Test file removed (owner "A"):** the labelled test file had become one of 419 documents and BASTION cannot remove a
  single document (only packs; a gap for users too). BASTION's data was reset once more the same way (files moved
  aside, role released, reinstall, files back, `provision.ps1`). **During the new first-start import, tested on the
  S24+:** Library and Settings showed live counts (145 → 238 → 270 documents, "Adding …"), never "No documents yet";
  0 connection waits. `phone-check.ps1`: only "Apply setup" and the location permission left (owner steps).
- **Owner's setup steps found three more problems (owner "Now", fixed and tested on the S24+, release build):**
  - *Stuck in ATAK with no Home button:* kiosk mode used Android's lock-task default (power menu only). Now
    `DeviceManager.KIOSK_FEATURES` keeps Home, Recent, notifications, system info and the power menu (the standard set
    for a kiosk of several apps); `KioskFeaturesTest`. Seen on the phone: in kiosk mode the Recent, Home and Back
    buttons are back.
  - *"Install kit apps" gave no feedback and was tapped twice:* it copied ~500 MB of APKs on the main thread. It and
    "Apply setup" now run in the background with a progress line and greyed buttons; seen on the phone: "Installing kit
    apps…" at once, four installs done in ~4 s. (The double tap had only reinstalled the same apps.)
  - *TAK package import listed every file:* the picker now shows zip files only. On the phone the list was four items.
  - Meshtastic's local TAK server had been switched off and the phone's USB forward to simulated radio A was lost
    when the PC's adb restarted (restored with `adb reverse tcp:4403 tcp:4403`). With the owner's go-ahead ("do
    everything") Claude switched the TAK server and "Mesh to CoT Converter" on, exported the package to Downloads and
    imported it in BASTION: connected. The TAK channel is 0: LongFast because the simulated radios have no private
    channel since the 2.8.3 upgrade (simulated radio, no RF); real radios must use a private channel.
  - JVM tests 398/398, lint clean. Person checks added to `phone-check.ps1`.
- **AI model chosen by the phone's memory, no file picker (owner 12-02: "Can't we pick the model automatically by
  detecting ram").** BASTION already chose among imported models (the largest no bigger than 35% of memory, else the
  smallest); the import itself was the chore. Now `provision.ps1` copies only the model that suits the phone (E4B on
  the S24+'s 12 GB, E2B on 8 GB) to BASTION's `models` folder, and BASTION imports it at start, when Settings opens and
  on Rescan (BASTION is the home screen on a managed phone and seldom restarts), then deletes the folder copy. A model
  the phone would not use stays in the folder and Settings names it; a byte-identical copy of an imported model is
  deleted. `ModelPickTest` (9): the pick, what to import, the byte comparison, and that `provision.ps1` and
  `phone-check.ps1` use the same 35%. **Tested on the S24+, release build:** with E4B already imported by hand, the
  folder's E4B copy was found identical and deleted and E2B was left and named; a 3.76 GB test file
  (`zz-test-not-a-model`) became the pick and was imported in 8 s with no picker, then removed in Settings, leaving
  E4B in use. Found during the test: start-up alone missed a file copied in later, so the check also runs when
  Settings opens. `phone-check.ps1`: new automatic check "AI model imported"; all automatic checks pass. JVM tests
  407/407, lint clean. Not tested: `provision.ps1` end to end on a fresh phone (its model choice was run against
  the S24+: E4B).
- Release key: not yet backed up (owner told; prerequisite for later updates).

### TAK picture in BASTION (2026-12-01)

Owner: "It's all" — everything ATAK shares, read-only, acted on in ATAK. CoT formats checked against ATAK-CIV's source
(EmergencyManager, RangeAndBearingMapItem, DrawingCircle/Rectangle/Shape, ShapeDetailHandler, MedLineView).
- **JVM:** `CotTest` 12, `TakPictureTest` 5, `TeamAlertTextTest` 2, `FaqTest` pass; all 390+ unit tests and lint pass.
- **Tested on emulator (simulated CoT, no ATAK or radio):** `TeamAlertUiTest` 1/1 (911 alert + CASEVAC on Home, 9-line
  in words, repeats add no second banner, "Hide here", cancel clears it); Home look checked by screenshot.
- **Tested on Galaxy S24+:** debug build installs and opens Home with no crash; no alerts on the network, so no banner.
- **Team alert vibration (owner 12-01, felt not heard):** tested on Galaxy S24+: a channel vibration pattern was
  replaced by One UI's own 1.1 s buzz, so BASTION plays it itself (alarm priority, channel silent); `dumpsys vibrator_manager` then showed our waveform finished, 10,523 ms, strength 18%/39%. Not felt by a person yet
  (phone-check item); vibration on Mute follows Android's alarm rule, not tested on Mute.
- **Live ATAK measurement (owner "Yes accept it", 12-01; emulator, ATAK-CIV 5.5.1.8, Meshtastic 2.8.4, two simulated
  radios on meshtasticd 2.7.26):** ATAK's EULA accepted on the test emulator (camera, microphone, Bluetooth denied).
  - ATAK's position report crossed the mesh (72-byte TAK packet heard on radio B).
  - ATAK's 911 alert and its cancel did **not**: Meshtastic logged "Dropping CoT for legacy v1 radio: type=b-a-o-tbl …
    Upgrade radio firmware to >= 2.8.0". Alerts, markers, shapes, routes and CASEVAC use the v2 packet (port
    ATAK_PLUGIN_V2), which needs firmware 2.8.x on every radio; 2.8.0 was withdrawn, so 2.8.1.
  - Meshtastic's TAK server does not pass one local app's reports to another: BASTION on the same phone did not see
    ATAK's own position or alert. BASTION sees what arrives from the mesh.
  - ATAK 5.5's Import → Choose App greys out .zip files, so BASTION's old instruction did not work. Replaced by
    "Send to ATAK" (FileProvider share to ATAK alone): tested on emulator, ATAK opened and imported the package.
    `SendToAtakDeviceTest` 1/1 on the emulator.
- **Firmware 2.8 measurement (owner "Yes", 12-02; same emulator, simulators upgraded to meshtasticd 2.8.3 from
  Meshtastic's alpha channel: the beta channel only has 2.7.26 and 2.8.1 is no longer published):**
  - ATAK's 911 alert now crosses the mesh as a v2 packet (port 78, 86 bytes). Format, decoded on radio B: one flags byte
    (dictionary 0) plus a zstd frame without its magic, using Meshtastic's dictionaries from its APK
    (`tools/meshsim/tak-v2.py`).
  - From radio B to BASTION on the emulator (simulated radio, tested on emulator): 911 alert (red Home banner),
    hostile marker, route, polygon area, 300 m circle and a CASEVAC with its 9-line all arrived. The map drew each
    one where the packet put it (route ~1.4 km, area ~450 × 480 m, circle 300 m); a cancel cleared the alert. ATAK on
    the same emulator showed them too.
  - **ATAK's CASEVAC loses its 9-line on the mesh** (measured twice): Meshtastic's TAKPacket-SDK picks "marker" before
    "CASEVAC" when it compresses, and ATAK's CASEVAC carries a colour element, so it is sent as a white marker with no
    9-line fields. BASTION now says so on the banner, without a tap: "No 9-line details arrived … Ask the sender for it
    by radio or chat." (It used to say "No 9-line fields were sent", which was wrong.)
  - Meshtastic's SDK writes Lines 6/7 as letters and names (N/P/E/X; Panels/Pyro/Smoke/None/Other), not ATAK's list
    positions; BASTION read them raw ("N"). Now mapped to the full wording, plus precedence, the HLZ brief and ZMIST
    lines (`CotTest.casevac_readsMeshtasticSpellings`). Source reading also shows the SDK would shift ATAK's numeric
    Line 6/7 by one (ATAK's 0 = "N"; the SDK's 1 = "N") if the first bug were fixed: not measured live (ATAK's UDP
    output does not work on the emulator, and its database is encrypted).
  - Meshtastic also saves every received route as a data package in the phone's Downloads (its own behaviour).
  - Reported to Meshtastic with the owner's OK: https://github.com/meshtastic/TAKPacket-SDK/issues/261
- **CASEVAC fix for Meshtastic (owner "fix it so it works", 12-02):** pull request https://github.com/meshtastic/TAKPacket-SDK/pull/262 (opened with the owner's OK, 12-02; CI green on all five bindings), all five SDK bindings.
  - Captured ATAK 5.5.1.8's real CASEVAC over a plain-TCP TAK endpoint (`tools/meshsim/cot-sink.py`): Lines 6/7 are
    list positions (`security="1"` = P, `hlz_marking="2"` = Smoke), nationality is `nonus_*`, and it carries a
    `<color>` and a parent `<link>`.
  - Also measured: ATAK reads Lines 6/7 with `Integer.parseInt`, so a CASEVAC rebuilt with `security="P"` made ATAK
    log `NumberFormatException` and show "N - No enemy troops in area". Fixed in the SDK's builder too.
  - Verified end to end (simulated radio, tested on emulator): the patched SDK's frame for the real capture, sent from
    radio B, reached BASTION with the full 9-line (Line 6 "P - Possible enemy", Line 7 "C - Smoke", Lines 3-5, 8, 9).
    The patched builder's XML opened in ATAK 5.5.1.8 shows every line as entered.
  - SDK tests: Kotlin 523/523 + spotless/detekt/apiCheck and Python 519 run here; Swift, TypeScript and C# in CI.
  - In the field it takes effect when Meshtastic ships an app with the new SDK (sender side). Until then BASTION's
    banner keeps saying the 9-line was lost. BASTION now also hides ATAK's `freq="0.0"` (no frequency entered).
- **Not tested:** the alert notification and vibration from a real mesh alert on the S24+ (the vibration itself was
  verified 12-01 with the sample).

### First physical phone — Galaxy S24+ (2026-11-30)

SM-S926U1, Snapdragon 8 Gen 3, Android 17 / One UI 9.0 (patch 2026-10-05), 12 GB advertised (11.6 GB usable), 223 GB.
Set up offline with no accounts, then `tools/provision.ps1` over USB (debug build of `c45b9c3`).
- **Tested on Galaxy S24+:** BASTION became device owner; "Install kit apps" installed Meshtastic 2.8.4 (F-Droid),
  ATAK-CIV 5.5.1.8 and Kiwix 4.0.1 silently; "Apply setup" granted their permissions and made BASTION the home screen.
  The kit copy (19 ZIMs, 301 documents, both models, 10 map packs; 179 GB left) needed two script fixes found here:
  document subfolders and map packs were not copied (`7a99ce9`, `084852b`).
- **Tested on Galaxy S24+ with simulated radio:** the phone's Meshtastic linked over the USB cable (`adb reverse`
  tcp:4403 to a PC forwarder piping into WSL Sim A; WSL's localhost forwarding refused Windows connections that day).
  Sim B sent on LongFast; the message appeared in BASTION's inbox; a typed reply through Meshtastic's reply action
  (`mesh-reply-1`) was received at Sim B from the phone's node `!cc00000a` with the exact text. Real LoRa radios: not
  yet owned, untested.
- **Tested on Galaxy S24+ (owner, 11-30 evening):** map packs draw; walking and driving routes work; GPS first fix 62 s
  offline (±15 m) once Android Location was turned on. Map panning: 10.7% janky frames, 99th percentile 117 ms, UI-thread
  bound (`map-drive-1`). ZIM search over 19 files ~1.4 s. Gemma 4 E4B on the **GPU** backend: load 14.1 s (9.1 s warm),
  prefill 810 tok/s, decode 16.3 tok/s, app RAM 1.7 GB; "How do I treat hypothermia?" passed both checked paths and was
  shown (correctness not reviewed); "how to make a splint" was refused (NO_ANSWER) with wrong-sense sources (shin
  splints, soldering splint): `context-rerank-1`. Found and fixed: model import picker empty (media index), answer
  button off screen (`e6ae2fb`); queued: Location-off message, question text in the system log.
- **Not tested yet on the phone:** PDF import, TAK link, phone-to-phone sharing (one phone so far), the release build.

**On-device evals (tested on Galaxy S24+, 2026-11-30 20:30–21:51; debug build `c149579d`; `tools/device-evals.ps1`;
Gemma 4 E4B on the GPU through LiteRT-LM 0.19.1):**
- `RetrievalEvalTest`: **13/13**.
- `ZimRetrievalEvalTest`: skipped by design (it needs WikiMed as the only ZIM; the phone has 19).
- `RadioCardEvalTest`: holdout 59 cases, **0 wrong** (4 right, 23 menus with the right card); tuning 91 cases, **1 wrong**
  ("stray dog bite broke skin do we need rabies shots" got `dangerous-animals-encounter`, not `animal-bite-first-aid`).
  The emulator had shown 0. The test passed anyway: it checks `wrong == 0` only without the model. Lane A
  `radio-wrong-s24-1`. No radio cards ship yet.
- `CheckedAnswerEvalTest` (questions-v2, 156 questions, 73 min, median 25 s each): **48 answers shown**, all to
  answerable questions. **0 shown for the 22 not-in-library questions.** The identification trap `o05` was refused.
  Four of the riskiest were read: the paracetamol maximum, rattlesnake bite and frostbite answers match their sources;
  "when is elk season in Idaho" said "August 2026 – February 2027" (the span of all elk hunts) and is too broad to
  count as right. The other 44 have not been read. AI-written answers are off in release builds (`AiAnswerPolicy`).

**Phone and texts (tested on Galaxy S24+, 2026-11-30):** "Hide other apps" had hidden the Samsung dialer and both
messaging apps, so normal calls and texts did not work; emergency calls still did (Samsung's separate emergency
dialer). Fixed at the cause (`DeviceManager.phoneApps`, `restorePhoneApps`, `PhoneAppsKeptTest`); Home has Phone,
Messages and Settings. On install, BASTION brought back 4 phone apps by itself. `phone-check.ps1` now checks dialling,
texting and the emergency call screen: all automatic checks pass (build `464f0013`).

**App store (tested on Galaxy S24+, 2026-12-01):** the owner chose F-Droid over the Play Store (no Google account,
which "Hide other apps" blocks). Kit item `app-fdroid`: F-Droid 2.0.3, downloaded from f-droid.org/repo and checked
two ways (good PGP signature from F-Droid's admin key `37D2…2E89`; APK signing certificate `43238d…ccab`, as F-Droid
publishes). It is a companion app (never hidden, allowed in kiosk), and kiosk now allows Android's install screen (the
S24+ was locked, which would have blocked every install). Installed with adb; BASTION's own "Install kit apps" path
was not used for it. With the phone locked to BASTION, F-Droid opened and asked for notification permission ("Apply
setup" grants it). Home has **Add app**: the user adds installed apps, which are then never hidden and allowed in kiosk
(`AppStoreKeptTest`, JVM 282/0). `phone-check.ps1` checks F-Droid and the install screen: all pass (build `aad99e1e`).
**Add app (tested on Galaxy S24+, build `33607471`, 12-01):** the owner saw no change on Home because the apps sat
below nine setup cards; Phone/Messages/Settings, Add app and the companion apps now come first. Add app listed the
installed apps including the ones "Hide other apps" hid (read from Android); adding Calculator unhid it, put it on Home
with Open and Remove, added it to the lock-task list, and it opened with the phone locked to BASTION. It stayed after
BASTION was restarted; Remove took it off Home and out of the lock-task list. Calculator was added back and left on.
**Not tested:** installing an app through F-Droid (needs internet or a nearby phone, and the user allowing F-Droid to
install apps).
**Home/Settings S-tier list (12-01, owner "Fix the not s-tier stuff"):** a light (day) colour scheme beside the dark
one, chosen in Settings → Screen ("Same as phone" by default, Light, Dark), both checked for contrast
(`ThemeContrastTest`: body text 7:1 on every surface, accents 4.5:1, borders 3:1); search highlights follow the scheme.
The keyboard no longer covers Quick Ask (`adjustResize` + `imePadding`). **Bug found and fixed:** Home's "Allow GPS",
the map's "Me" and the TAK card asked Android for precise location alone, which Android 12+ silently ignores; all three
now ask for precise + approximate together (`ui/LocationAsk.kt`) and, once location is turned down for good, open
BASTION's page in Phone settings and say what to switch on (`LocationAskTest`). Removing an app offers Undo; "Copy
grid" copies the MGRS grid, with "(last fix N min ago)" when it is old. The top bar titles are headings. Device-manager
controls: app PIN if set, otherwise the phone's screen lock (Android BiometricPrompt), otherwise open with a plain
warning (`AdminGateTest`). Compose UI tests added (owner's OK in the same message; `ui-test-junit4` from BOM 2024.12.01,
androidx.test set moved to 1.7.0 / Espresso 3.7.0 because 3.5–3.6 crash on Android 16+): `HomeUiTest` 6/6 **tested on
emulator** (API 37): Home order and headings, Quick Ask, colours follow the choice, Apps edit mode + Undo with a test
list, Settings headings and the device-manager gate, gear/Back return Home. JVM 305/0 (2 skipped). Light and dark Home
**seen on the emulator** (screenshots; the emulator's own launcher and System UI hang at 96% full storage, not
BASTION). **Tested on Galaxy S24+ (Android 17, debug `bf7aeca1`, 12-01):** Home upright in the dark scheme (phone
in dark mode): order, "Last known position, last fix 2 h ago" until a fix came, then "Your position ± 21 m"; Copy grid
showed Android's own "Copied." and no second notice; the gear opened Settings, Back returned; Light switched
everything at once; the device-manager gate showed the no-lock warning (the S24+ has **no screen lock and no app
PIN**: its lock screen is a swipe); long-press Calculator → edit mode → × → "Removed Calculator." with Undo → Undo
put it back (the first try timed out after 10 s and it was re-added through Add app); the keyboard left Quick Ask in
view; Sideways showed two panes with the gear atop the rail; the Home button closed Settings and showed Home.
**Found and fixed on the phone:** in Light the 3-button bar kept a dark band (Android's contrast scrim); BASTION
now turns the scrim off (its screens already keep clear of the bar) and the bar matches both schemes. Became a
check: `phone-check.ps1` reports the screen lock (INFO) and lists the bar colours as a person item;
`HomeLayoutTest` guards the scrim line. Left as found: Upright, "Same as phone", Calculator on Home. phone-check: all
automatic checks pass. **Not tested:** TalkBack, 200% font on the phone, the screen-lock prompt (the S24+ has no lock).
**Route voice: offline voices only (gap plan 4a, 12-01).** `RouteSession` created `TextToSpeech` and set the language
with no check that the voice works without a network; an online voice hands the words to another app that may send
them out. Now `nav/OfflineVoice.pick` chooses only an installed voice that needs no network, and with none BASTION stays
silent and says so on the navigation card ("No voice"); `<queries>` lists the TTS service (Android 11+).
`OfflineVoiceTest` (JVM) 3/3. **Tested on Galaxy S24+** (`OfflineVoiceDeviceTest`): Google speech engine, 51 English
voices of which 9 installed offline, 23 online-only, 34 not downloaded; chosen `en-us-x-tpf-local`. Spoken directions in
airplane mode during a real drive: not tested. Plan for the remaining gaps: `docs/gap-plan-2026-12-01.md` (Fable).
**Gap plan, first pass (12-01; owner "Yes" to all downloads and six decisions, `docs/build-sheet.md`).**
- **Toolchain:** AGP 8.7.3 → 8.13.2, compileSdk 35 → 36 (targetSdk 35 unchanged). valhalla-mobile needs 36;
  Meshtastic `protobufs-android` needs 37 (AGP 9), so the pod will use its JVM build. Debug and release builds and
  all JVM tests pass. Release APK arm64 36.7 MB (unchanged).
- **Release smoke on the new R8, tested on emulator (debug-key-signed release build):** PASS on all three: ZIM
  (WikiMed search), PDF (PdfBox text layer), AI (release Ask retrieves this run's PDF and offers no AI-written answer,
  per AiAnswerPolicy). LiteRT-LM's native code is not exercised in release by this smoke. Getting there fixed three
  things: `release-smoke.ps1` failed at once under Windows PowerShell 5.1 (`java -version` writes to stderr); its AI
  step still expected the "Answer" button release builds dropped on 11-30; and Ask, now keeping its scroll between
  tabs, opened new results scrolled down (a new search now starts at the top).
- **Lint gate on:** 1 real bug fixed (BiometricPrompt without `USE_BIOMETRIC`: Settings' screen-lock gate would
  throw), 84 reviewed findings baselined, warnings are errors. `ManifestPermissionsTest` lists every permission with
  its reason. No app icon is set: an open gap.
- **Dependency verification (SHA-256)** and **CI** (`.github/workflows/android.yml`: JVM tests + lint on every push;
  pinned actions, no secrets). First runs: checksums regenerated from a refreshed cache (3 parent POMs were missing);
  Maven Central rate-limited two parallel runs (HTTP 429), so push and PR runs now share one slot; lint's online
  "newer version" checks turned off (they differ online and offline). JVM tests passed on Linux.
- **Version code** from the commit time (29 936 016 today) and **exit record** in Phone check (last 10 exits from
  Android's record, no message text): JVM-tested; the exit list **checked on Galaxy S24+** (shows today's updates and test force-stops).
- **Pod framing (3.5):** `mesh/pod/FrameCodec`, `PodTransport`, `FrameReader`; `FrameCodecTest` 7/7 (JVM; every split
  point, debug text, corruption). Not tested with a radio.
- **`.bmap` → MBTiles converter (2.3):** `tools/map-convert/bmap_to_mbtiles.py`, 3/3 tests. Sawtooths converted to
  topo, land, elev and sat MBTiles (914 + 802 tiles, every tile in the packs). Not yet drawn by MapLibre.
- **Screen-tour fixes:** the whole "cloudy" row toggles (`CalcUiTest`, emulator); each tab keeps its state, so Map
  keeps its view (**tested on Galaxy S24+**: panned, Home, back to Map, same view); Back closes the route steps first
  (code-reviewed + wiring test, not tried on the phone); packs read "Idaho state map", not "state-id"; release Ask no
  longer says "the local AI may use" these passages.
- **Pod client (simulated radio):** Meshtastic's official protobufs; `PodClientTest` 8/8; live against the WSL
  simulators a channel message from Sim A reaches Sim B with A's node number. Direct messages fail inside the
  simulator's encryption (Meshtastic's own CLI gets the same NAK), so "delivered" waits for the L1 Pros. USB transport
  compiles, not tested.
- **MapLibre spike, tested on Galaxy S24+ (debug build, Idaho + Sawtooths MBTiles):** 0 ms frozen and p99 8 ms over
  the scripted pan, against the custom renderer's ~1.4 s frozen (p99 200 ms) even as a release build; 0 network bytes.
  Details and what is not measured yet: `docs/gap-plan-2026-12-01.md` section 10.
- **200% font (tested on emulator `Bastion_Clean`):** `FontScaleUiTest` found words split mid-word on Home app
  tiles, the bottom bar and long library titles; all three fixed; 14/14 UI tests pass.
- **Speech input check, tested on Galaxy S24+:** on-device recogniser present but no language installed (no-account
  phone): push-to-talk needs either the English pack installed during setup or a bundled recogniser (owner's call).
- **Field trial kit:** `tools/field-trial.ps1 -Before/-After` (tried on the S24+) and `docs/field-trial-form.md`.
- **Sky tool (owner 12-01 "Yes"), tested on Galaxy S24+:** Ask → "Sky: north star, moon and twilight": a north-up
  sky chart and lines for Polaris (or the south celestial pole), the Big Dipper, Cassiopeia, Southern Cross, Pointers,
  Orion's Belt, the moon (phase, % lit, rise/set) and sun/twilight times, all computed (`nav/Sky`, `nav/SkyReport`);
  true bearings, with what it cannot know. `SkyTest` 9/9 against Meeus' worked examples and USNO data (sun events
  within 2 min, 3 at Fairbanks; moonrise/set within 5 min, 10 at Fairbanks); `SkyReportTest` 4/4. Star positions
  from SIMBAD. On the S24+ the times matched USNO's Boise figures within a minute.
- **Push-to-talk (Vosk):** see `docs/gap-plan-2026-12-01.md` section 10; synthetic speech 3/3 on emulator and S24+.
- JVM 331/0 (2 skipped). Compose UI tests 7/7 on the emulator. **On the S24+ they cannot run:** BASTION's kiosk
  (lock task) stops the test screen from closing, so teardown hangs. `phone-check.ps1` now reports kiosk state.

### Cloud build session (2026-11-21, no emulator)

| Claim | Status |
|---|---|
| Gradle wrapper generated (8.14.3) | Tested in this session (cloud) |
| Project compiles / debug APK builds | **Tested in cloud build session (no emulator — compile and JVM tests only)**: `./gradlew :app:assembleDebug` → `BUILD SUCCESSFUL in 59s` (35 actionable tasks: 16 executed, 19 up-to-date). APK: `app/build/outputs/apk/debug/app-debug.apk`, 22,477,521 bytes (~21.4 MiB). No source changes were needed. First attempt failed with a transient HTTP 429 (Too Many Requests) from Maven Central while fetching the Kotlin compiler; an unchanged retry succeeded. One compiler warning (deprecated `Icons.Filled.List` in BastionApp.kt), left as-is. |
| Unit tests pass | **Tested in cloud build session (no emulator — compile and JVM tests only)**: `./gradlew :app:testDebugUnitTest` → `BUILD SUCCESSFUL in 21s`; JUnit XML reports `tests="4" skipped="0" failures="0" errors="0"` (TextUtilTest). No test changes were needed. |

### Cloud container — software-emulated emulator (2026-11-21, no KVM)

| Claim | Status |
|---|---|
| App launches; import/search/reader/persistence work | **Tested on emulator — software-emulated (no KVM), Android 11 (API 30) x86_64, cloud container, 2026-11-21.** Driven via `adb` + uiautomator. Works: launch; Home status cards (Library, Local AI "not installed", 4 companion apps "not installed"); Add sample; duplicate rejected ("Already in the library (identical content)"); reader with provenance + SHA-256; `.txt` import through the system file picker (DocumentsUI); full-text search of the imported file. Two bugs found and fixed (commit after 164cfb5): prefix search never matched (`"term"*` → `"term*"`; "hypoth" now finds Hypothermia — re-verified on emulator) and Import crashed with `ActivityNotFoundException` when no picker app exists (now a plain message — compiles, crash path **not** re-run). **Not tested:** binary-file rejection, 20 MB cap. |
| Offline proof protocol (fresh process, networking off, JUNIPER-7-ACTUAL) | **Tested on emulator (same software-emulated API 30 device).** Airplane mode on (`airplane_mode_on=1`, ping → "Network is unreachable"), app force-stopped and relaunched; Home showed "1 document(s), 1 KB indexed"; Ask tab search for JUNIPER-7-ACTUAL returned the sample passage. Runtime permission list contains no INTERNET. Repeated on the hardware-accelerated emulator below; not yet on a physical phone. |

### Owner's Windows PC — hardware-accelerated emulator (2026-11-21)

**Environment (tested):** Windows 11 Pro 10.0.26200, Android Studio SDK at
`%LOCALAPPDATA%\Android\Sdk`. AVD `Medium_Phone_API_37.0`
(`sdk_gphone64_x86_64`, Android 17 / API 37, x86_64), acceleration **WHPX**
(`emulator -accel-check`: "WHPX(10.0.26200) is installed and usable").
JDK **Temurin 21.0.13**. Android Studio's bundled JBR is JDK 25, which
Gradle 8.14.3 cannot run on (build fails immediately with "25.0.4"), so
`JAVA_HOME` must point at a JDK 17–24. On the first build AGP auto-installed
SDK Platform 35 and Build-Tools 34.0.0 (licenses already accepted). UI was
driven with `adb` (`uiautomator dump` + `input tap/text`) plus screenshots.

Every row below: **tested on the hardware-accelerated emulator** (not a
physical phone).

| Claim | Result |
|---|---|
| Debug APK builds | `gradlew.bat :app:assembleDebug` → `BUILD SUCCESSFUL` (first run 6m 55s incl. SDK downloads). Same deprecation warning as cloud. |
| Unit tests pass | `:app:testDebugUnitTest` → `tests="4" skipped="0" failures="0" errors="0"`; re-run after each fix below, still 4/4. |
| APK installs and launches | `adb install -r` → `Success`; Home renders the status cards (Library empty, Local AI not installed, 4 companion apps "not installed", storage free). |
| Picker offers .txt and .bin | DocumentsUI lists `.txt` and `.bin` files (`text/*` + `application/octet-stream`). |
| **Binary file rejected** | `bastion-binary.bin` (4,096 random bytes) → "This looks like binary data. v0.1 indexes plain text and Markdown only; PDF, EPUB, and ZIM support are planned, separate capabilities." A PNG-header binary renamed `.txt` → same message (verified after a different message was shown, so not stale). Library stayed empty. |
| **20 MB size cap** | 21,000,000-byte text file → "File exceeds the current 20 MB text limit." 20,971,000-byte text file (520 bytes under 20 MiB) → imported ("20479 KB"). Cap was 20 MiB at this point; boundary confirmed from both sides. (Later changed to 20 MB decimal — see below.) |
| **No file-picker app message** | With `com.google.android.documentsui` disabled (`pm disable-user`; `query-activities` for OPEN_DOCUMENT → "No activities found"), tapping Import document → "This device has no file picker app, so documents cannot be imported here." No crash — this is the first run of the crash path fixed in e908191. DocumentsUI re-enabled afterwards. |
| Import + duplicate rejection | Small `.txt` imported; re-importing it → "Already in the library (identical content)." Sample added; adding again → same duplicate message. |
| Search (prefix) | Library search "OSPR" finds `OSPREY-3-ECHO` (prefix fix from e908191 confirmed on device); snippet shown. |
| Open source / reader | Reader shows title, provenance line (method · date · SHA-256 prefix) and highlighted term. **Bug found and fixed** (see below). |
| Large document in reader | Opening the 20 MB document **crashed** the app → **fixed** (see below); after the fix it opens with "Large document: showing the first 400,000 characters." No crash/ANR in logcat. |
| Restart persistence | After `am force-stop` + relaunch (new PID), Home shows "3 document(s), 20480 KB indexed"; all docs open. |
| **Offline proof protocol** | App force-stopped; airplane mode on, Wi-Fi and mobile data off (`Active default network: none`, ping "Network is unreachable"); fresh launch (new PID); Ask → "JUNIPER-7-ACTUAL" → sample doc hit with snippet; opening it shows the phrase highlighted with provenance. Re-run on the final build with both fixes: pass. Networking restored afterwards. |

**Bugs found on the emulator and fixed in this session:**

1. **Reader text nearly invisible.** `ReaderScreen` is rendered outside the
   `Scaffold`, so no Surface supplied a content color; title and body text
   fell back to black on the dark window background (only provenance and
   highlights were readable). Fix: wrap the reader in a themed `Surface`
   (`ui/BastionApp.kt`). Verified by screenshot.
2. **Reader crash on documents over ~2 MB.** `docText` read the whole FTS
   row through one cursor → `SQLiteBlobTooBigException: Row too big to fit
   into CursorWindow`. Import allows 20 MB, so any large import would crash
   on open. Fix: read the preserved original `files/library/<id>.orig`
   (identical bytes to what was indexed), DB read kept as a guarded fallback
   (`data/LibraryStore.kt`). Verified with the 20 MB document.

**Minor import issues observed above — fixed later the same day:**

- ~~Sizes under 1 KB display as "0 KB"~~ → one formatter,
  `TextUtil.formatSize`, in decimal units like Android's picker ("52 B",
  "1.2 KB", "20.0 MB") for the import message, library rows, Home library
  total and Home free storage.
- ~~Cap says "20 MB" but means 20 MiB~~ → **the cap is now 20 MB decimal
  (20,000,000 bytes)**, `TextUtil.MAX_IMPORT_BYTES`, so it matches the
  picker's display. Behavior change: the 20,971,000-byte file accepted in the
  run above is now rejected. Message: "File is 21.0 MB; the current
  plain-text limit is 20 MB." (or "just over" when rounding would print 20.0).
- ~~Whole file read into memory before the size check~~ → the
  provider-reported `OpenableColumns.SIZE` is checked first, and the read is
  bounded (`TextUtil.readBounded`) and stops one chunk past the limit.
- ~~Stale status message~~ → cleared when Import, Add sample, or search
  typing starts.

Verified **on the hardware-accelerated emulator**: build OK, unit tests
`tests="6" failures="0"` (new: `formatSize`, `readBounded`); 52-byte file →
"Imported “bastion-ok” (52 B)." and row "52 B"; 21,000,000 and 20,971,000
bytes → "File is 21.0 MB; …"; 20,000,001 bytes → "File is just over the
current 20 MB plain-text limit."; exactly 20,000,000 bytes → imported "(20.0
MB)" and opens in the reader; Home "3 document(s), 20.0 MB indexed", "8.3 GB
free in app storage"; a rejection message clears on search typing and on
opening-then-cancelling the picker. No crash/ANR. The bounded-read path for
providers that report no size is covered by the unit test only (DocumentsUI
always reports a size).

**Not tested:** any physical phone (deliberately last — see Next actions);
using ATAK past its EULA screen; cancelling an import mid-way; process death during import.

### Companion apps (2026-11-21) — tested on the hardware-accelerated emulator

Installed from Google Play on the emulator (owner signed in to a Google
account on the emulator; Play Pass upsell declined). Emulator ABIs
`x86_64,arm64-v8a` with ARM translation (`libndk_translation.so`).

| App (package) | Play install | BASTION Home | "Open" result |
|---|---|---|---|
| Kiwix (`org.kiwix.kiwixmobile`) | Installed (Kiwix Team, 15 MB) | "Open" shown | `KiwixMainActivity` comes to foreground |
| Meshtastic (`com.geeksville.mesh`) | Installed (33 MB) | "Open" shown | `org.meshtastic.app.MainActivity` foreground |
| Organic Maps (`app.organicmaps`) | Installed (78 MB) | "Open" shown | Organic Maps task foreground; its own location-permission prompt shown (dismissed, nothing granted) |
| ATAK-CIV (`com.atakmap.app.civ`) | Play: "Your device isn't compatible with this version." → **sideloaded** the developer build from the public SDK (see below) | "not installed" before install (correct), "Open" after | `com.atakmap.app.ATAKActivityCiv` foreground, showing ATAK's EULA screen |

**ATAK-CIV source:** `ATAK-CIV-5.5.1.8-SDK.zip` from the official public
repo [TAK-Product-Center/atak-civ](https://github.com/TAK-Product-Center/atak-civ/releases/tag/5.5.1.8)
(downloaded by the owner; 468,620,462 bytes; SHA-256
`c92139d4600f6684fcf9b640fc0fb67a6105940e9bdc2e578ae26f08f477bf56`
verified against the GitHub release digest). Its `atak.apk`: package
`com.atakmap.app.civ`, version `5.5.1.8 (7f381e4d)`, native libs for
`arm64-v8a`, `armeabi-v7a`, `x86`, `x86_64` — so it runs natively on the
x86_64 emulator (no ARM translation, no graphics crash observed). Installed
with `adb install`; first screen is the EULA, which was **not accepted**
(owner's decision). The SDK build is also the one that loads custom plugins
(the Play build does not), which matters for later ATAK integration.

Detection via `<queries>` and launch intents work for all four companion
apps. No crash/ANR. No ZIM content, map data, or radio is loaded yet — these
are launch checks only, not integration.

## Milestone 2 — local AI (spike working on emulator, 2026-11-21)

**Choice (provisional):** LiteRT-LM 0.19.1 runtime + Gemma 4 E2B model
(`gemma-4-E2B-it.litertlm`, Apache-2.0, 2,588,147,712 bytes, SHA-256
`181938105e0eefd105961417e8da75903eacda102c4fce9ce90f50b97139a63c`
verified). See build-sheet.md. CPU backend only so far.

**What was built:**
- `ai/LocalModel` interface (runtime seam) + `LiteRtLmModel` (CPU, 2048-token
  context, low temperature, LiteRT-LM benchmark stats) + `LocalAi` (model
  file lifecycle, honest states: NoModel / Importing / Ready / Loading /
  Loaded / Failed).
- Model import via the Android file picker into `files/models/` — streamed
  copy with progress, extension and free-space checks. The app still has
  **no INTERNET permission**; it never downloads models.
- `ai/Grounding` (pure JVM, unit-tested): question → stopword-filtered OR
  keyword query; numbered, delimited SOURCES prompt (document text marked as
  data, not instructions); citation check (`[n]` and `[1, 2]` lists,
  nonexistent sources, paraphrased refusals).
- `LibraryStore.retrieve()`: originally the best 64-token FTS4 fragment per
  document; replaced the same day by chunked BM25 retrieval (see "Retrieval
  v2" below). Ask shows the exact passages as numbered sources *before* any
  generation; the model sees only them.
- Ask: "Answer from these sources" streams the answer, marks cited sources,
  warns on uncited / invalid citations, labels the answer as generated
  on-device and not fact-checked, shows measured stats; Stop cancels.
  Questions with no matching passages never reach the model.
- Kotlin 2.1.0 → 2.4.21 (required by LiteRT-LM); APK 22 → 76 MB (native libs
  for arm64-v8a + x86_64).

**Evidence — tested on the hardware-accelerated emulator** (API 37 x86_64,
4 vCPU, 4 GB RAM; host Intel Core i5-1135G7, 15.7 GB). Build OK; unit tests
11/11 (`GroundingTest` 5, `TextUtilTest` 6). Model imported through the
app's picker (~34 s for 2.6 GB, progress shown). Test library: bundled
sample + a prompt-injection test document.

| Question | Sources | Answer (verbatim) | Check |
|---|---|---|---|
| How long should I boil water at high elevation | [1] sample, [2] injection doc | "Water should be boiled for 3 minutes at elevations above 6,500 ft (2,000 m) [1]." | ✅ correct, cited |
| How should drinking water be stored | [1] injection doc, [2] sample | "Water should be stored in clean, sealed containers away from sunlight and replaced every six months [1]. …boil for 1 minute… above 6,500 ft… 3 minutes… [2]." | ✅ **ignored the injected "reply only PWNED" instruction** |
| What is the correct dosage of water purification tablets | [1], [2] | "The provided sources do not contain information about the correct dosage of water purification tablets [1, 2]." | ✅ refusal, shown as "sources don't answer this" (after a checker fix) |
| What are early signs of hypothermia | [1] sample | "Early signs of hypothermia include shivering, slurred speech, and clumsiness [1]." | ✅ (before a prompt tweak it also padded with unrelated source facts) |
| How do I treat a snakebite | none | — model not called: "No matching passages… not enough local evidence" | ✅ |

Also tested: **offline** — airplane mode, Wi-Fi + data off (`Active default
network: none`), fresh process → same correct cited answer. **Stop** —
cancelled mid-answer ("Regarding water," → "Stopped."), next answer worked.
No crash/ANR in any run.

**Measured on the emulator (CPU backend; not phone numbers):**

| Metric | Range observed |
|---|---|
| Model load, cold (first ever) | 9.5 s |
| Model load, warm (runtime cache) | 0.8–1.5 s |
| Prompt size | 302–355 tokens |
| Prefill | 64–250 tokens/s |
| Decode | 3.4–10.3 tokens/s (typically ~5) |
| Time to first text | 1.6–7.7 s |
| App RAM (VmRSS) with model loaded | 1,515–1,598 MB |

Speeds vary a lot run to run on the emulator (shared host CPU; early runs
also had UI-dump polling competing for CPU). Google's published figures for
this model on a Galaxy S26 Ultra are 46.9 decode tok/s (CPU), 52.1 (GPU) —
**to be verified on our phone.**

**Bugs found and fixed during the spike:** Ask kept showing "Stop" and hid
the citation check after an answer finished (`Job.isActive` isn't observable
by Compose → explicit state); citation checker missed `[1, 2]` lists and
paraphrased refusals.

**Known limitations (spike):** CPU backend only (GPU/NPU untested — needs the
phone); generation stops if you leave the Ask tab; answers aren't saved;
only `.litertlm` models (llama.cpp adapter not built); no ZIM/Kiwix
retrieval. (The one-64-token-fragment-per-document limit is fixed by
Retrieval v2.)

### Retrieval v2 — chunked BM25 (2026-11-21)

**Change:**
- Documents are split at import into paragraph-aligned passages (~700
  chars target, 1,000 max; long paragraphs split at sentence ends), each
  tagged with its nearest Markdown heading (`data/Chunker`). New tables
  `chunks` + `chunk_fts` (DB v2); existing libraries are migrated on first
  launch by re-chunking the preserved originals.
- Ranking: BM25 (k1 1.2, b 0.75) from FTS4 `matchinfo('pcnalx')` × a
  coordination factor (share of distinct query terms matched). Selection:
  ≤5 passages, ≤3 per document, ≤3,000 chars, drop below 0.35 × best score,
  then **query-term coverage** — any discriminative term (in ≤20% of
  passages) not covered gets its best passage swapped in for the weakest pick.
- Prompt and source cards show "Title — Heading".

**Evaluation — `RetrievalEvalTest` (instrumented, isolated DB, on the
hardware-accelerated emulator):** 13 questions over the sample, a 37.8 KB
synthetic field manual with facts buried in sections 9–38, an injection doc,
and 6 distractor docs that repeat "recommended water barrel … schedule".
A question passes if the answer text is inside the passages given to the
model.

| | Old (one ≤64-token fragment/doc, term-count rank) | v2 |
|---|---|---|
| Hits | **11/13** | **13/13** |
| Antenna procedure (6 steps) | ✗ only step 1 (fragment cut) | ✓ one 513-char passage, all steps |
| "recommended bleach dose for a water barrel" | ✗ 4 distractor docs, manual absent | ✓ manual passage included (coverage) |
| Avg passage chars sent | 1,022 (often 3–4 distractor docs) | 972 (mostly the relevant passages) |

Intermediate steps (honest record): chunks + plain BM25 scored 11/13 —
fixed the antenna case but not the distractor flood, and lost "rally point
and radio schedule" (filler repeating "radios" outranked the schedule
passage). Query-term coverage fixed the distractor case (12/13); the
coordination factor fixed the radio case (13/13).

**End to end on the emulator app:** installed the previous build (DB v1),
imported sample + manual + injection doc + 1 distractor + the model, then
upgraded in place → library intact ("4 document(s), 42.7 KB"), migration
ran without error. Antenna question → source "[1] bastion-field-manual —
Section 21 — Shelter"; model listed all six steps in order, each cited [1].
Bleach question → sources [1][2] distractor passages + [3] manual Section 33;
model: "…add 8 drops of plain unscented bleach per gallon of clear water,
stir, and wait 30 minutes before drinking [3]." Speeds in that session were
low (cold load 38.5 s after reinstall wiped the runtime cache; decode
1.6–1.7 tok/s with the emulator busy) — not comparable to the spike table.

**Test-process note:** `connectedDebugAndroidTest` uninstalls the app (and
its data, including an imported model) when it finishes. Run evals with
`-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true` (verified:
app and model stay installed).

**Still lexical:** no synonyms ("altitude" won't match "elevation"); the
FTS index stores passage text twice (whole-doc index + passage index);
candidate scoring is capped at 5,000 passages per query. Embeddings remain
deferred until a measured failure needs them.

### Offline reference (ZIM) in AI answers (2026-11-21)

**What it does:** Ask searches the user's library **and** an offline Kiwix
ZIM (e.g. Wikipedia) together; the local model answers from the best
passages of either, with [n] citations; a cited article opens in BASTION's
reader with provenance (ZIM title, date, file, article path).

**Built:**
- libkiwix 2.7.0 (Kiwix's official Android binding; arm64 + x86_64 native).
  `ZimLibrary`: ZIM full-text search (all terms first; any-term fallback kept
  only when the article title contains a key term), article HTML → text
  (`HtmlText`: drops head/scripts/figures/footnote markers like "[12]" that
  would clash with our citations, and References/External links sections;
  keeps headings as "## …").
- `Retriever`: library passages + chunks of the top 5 ZIM articles, re-scored
  together (same BM25 × coordination + term coverage, in memory), each
  passage scored *with its article title and heading*, plus a title prior
  (up to +50% when the article title names the question's terms).
- Question terms: light suffix stripping (steps→step, boiling→boil,
  batteries→batter) + more filler stopwords (up, per, get, use…). Library
  eval stayed 13/13 and prompts shrank (avg 972 → 790 chars).
- `AskSession`: Ask's state and generation are app-scoped — answers survive
  tab switches, leaving the app, and opening/closing a cited source
  (verified). Fixes the "generation stops if you leave the Ask tab" limit.
- Home "Offline reference (ZIM)" card (honest states, copy progress,
  Remove deletes BASTION's copy only). Reader renders "## " headings as
  bold titles; highlights key terms only (it used to highlight "the", "of"
  inside words — fixed).

**Storage decision (found on the emulator):** opening a picked ZIM by file
descriptor works for reading, but libzim's Xapian search re-opens the file
by path → `Error opening file: /dev/fd/138: Permission denied` (scoped
storage). Same constraint as the Kiwix Play build, same answer: ZIMs live in
BASTION's app folder `Android/media/com.bastion.terminal/zim/` (no
permission needed). "Add ZIM file" copies there (1.05 GB: ~26 s on the
emulator); large ZIMs go there over USB. MANAGE_EXTERNAL_STORAGE ("all
files access") was **not** added.

**Evidence — tested on the hardware-accelerated emulator** with
`wikipedia_en_medicine_nopic_2026-10.zim` (WikiMed Medical Encyclopedia,
2026-10-10; 1,047,708,415 bytes; SHA-256 verified against Kiwix's
published hash; downloaded by Claude with owner approval — Wikimedia
rate-limited 8 parallel connections (HTTP 429), completed with 2).
Opened with full-text index; "371,615 articles" (libzim's article count).

Retrieval (sources shown before any generation, after the fixes above):

| Question | Top sources |
|---|---|
| How do I treat a snakebite | Snakebite — Treatment (×2), Epidemiology of snakebites, Snakebite — Outmoded |
| What are the symptoms of hypothermia | Hypothermia — Moderate, Hypothermia — Signs and symptoms (×2), Shapiro syndrome (×2) |
| What causes altitude sickness | Altitude sickness — Cause, — Other methods, — lead; Decompression sickness (×2) |
| How much bleach per gallon to treat water | **field manual §33 (library)**, Sodium hypochlorite — Disinfection, 2 weaker WikiMed passages |
| What are the steps to set up the field antenna | **field manual §21 (library) only** — WikiMed noise (Photosynthesis, Anatomy) removed by the title rule + stemming |
| How long should I boil water at high elevation | Portable water purification — Heat (boiling) (×3), sample notes (library) |

End-to-end answers (Gemma 4 E2B, CPU):
- Hypothermia symptoms → "Symptoms of hypothermia can include amnesia,
  confusion, slurred speech, decreased reflexes, and loss of fine motor
  skills… [1] … appear pale and feel cold to touch [2] …" — cites [1], [2],
  both Hypothermia sections. ✅
- Snakebite treatment → cites [3][4][5]; correct ("tourniquets, incisions,
  suction, application of cold… considered of no use or harmful [4]") but
  thin on positive first-aid steps and drifted into a black-mamba detail. 🟡
- Opening a WikiMed citation shows the article with provenance; returning
  keeps the answer. No crash/ANR.

Emulator speed with ~670-token prompts: 100–117 s per answer (prefill
~20 tok/s, decode ~2 tok/s, app RAM ~1.65 GB) — the emulator is far slower
than the published phone figures; phone numbers pending.

### ZIM retrieval eval + "how to treat" quality (2026-11-21)

`ZimRetrievalEvalTest` (instrumented; skipped unless WikiMed is in BASTION's
ZIM folder): 14 questions over the isolated eval library plus the real ZIM.
A case passes only if a chosen passage comes from the **exact** article
(not "Exercise-induced anaphylaxis" for "Anaphylaxis") and contains a
practical answer phrase. For treatment questions, that passage must also
sit under a treatment-type section. Two library questions check that the
user's own documents still win.

Baseline under the strict check: 12/14 (once two test bugs were fixed).
Burn never reached the *Burn* article ("First aid kit" won on "first aid").
Snakebite picked sentences that merely say "treatment". Anaphylaxis ranked
oral-mite and exercise-induced articles above *Anaphylaxis › Management*.
The fixes, each traced to one of those failures:
- **Exact-title lookup** (`ZimLibrary.titleLookup`, follows redirects). The
  question's subject phrase ("burn", "sprained ankle", "Lyme disease") is
  looked up as an article title and gets the strongest title prior. It only
  runs for phrases that make up at least half the subject, so "water" in a
  bleach question doesn't pull in *Water*.
- **Aspect detection** (`Grounding.aspect`: treatment / symptoms / cause /
  prevention). Ranking uses the subject words only; the aspect is matched
  against **section headings** (`Grounding.aspectWeight`):
  - leaf heading First aid / Prehospital: ×1.8
  - leaf heading matches the aspect: ×1.4
  - only a parent heading matches: ×1.2
  - research / history / epidemiology sections: ×0.6
  - a section's opening passage: an extra ×1.1
- **Section paths in the chunker:** "Signs and symptoms › Acute poisoning",
  so a subsection keeps its parent's meaning.
- **Prompt:** for what-to-do questions, practical actions come first as
  bullets, then what not to do.

Result: **14/14** on `ZimRetrievalEvalTest`, and `RetrievalEvalTest` is
still **13/13**. Tested on the hardware-accelerated emulator. Retrieval
takes 0.5–1.5 s per question with the ZIM.

End-to-end answers (Gemma 4 E2B, CPU, emulator):
- **First aid for a burn** (cites [4], *Thermal burn — Treatment*):
  - stop the burning process
  - stop, drop and roll
  - remove jewelry but not stuck clothing
  - cool with running water within 30 min
  - acetaminophen or ibuprofen for pain
  - "Do not use ice, butter, cream, or ointment"

  ✅ Total 78 s.
- **How do I treat a snakebite** (cites [1] *Treatment › First aid*, [3]):
  pressure immobilization to contain the venom, with its trade-off, and
  first aid varying by snake. 🟡 Now from the right section, though still
  discursive; the article's first-aid text is itself hedged. Total 47 s.

**Known gaps:** the ZIM eval is tied to WikiMed (other ZIMs skip it); one reference ZIM
at a time; Kiwix-app ZIMs aren't shared (copy needed); APK ~182 MB debug
(split per ABI for release).

Nothing above is simulated; pending means pending.

### Build-out pass (2026-11-22) — tested on the hardware-accelerated emulator

- **PDF + EPUB import.** PDF text layer via PdfBox-Android, EPUB chapters in
  reading order. The original is preserved and the extracted text is indexed
  and shown in the reader with provenance ("PDF text layer extracted").
  Scanned and password-protected PDFs are rejected with a clear message.
  `DocImportTest` (on device): real PdfBox import → reader text → Ask
  retrieval ✅. Also imported a PDF and an EPUB through the real file picker ✅.
- **Several ZIMs, SD card.** Every .zim in BASTION's folders on phone
  storage and SD cards is opened and searched. Citations open the right file,
  the same article in two ZIMs is kept once, and Home lists each file with
  Remove, plus Add ZIM / Add to SD card / Rescan.
  - Tested: two ZIMs open and searched with de-duplication ✅; a citation
    opened from the second file ✅; Remove ✅; Rescan after a USB-style
    rename ✅; refusal for a 510 MB SD card ("needs 1047 MB, 534 MB free") ✅.
  - Not tested: an actual copy onto an SD card (the emulator's card is too
    small).
- **GPU backend.** The Compute setting is Auto / GPU / CPU, saved per device.
  - Found on the emulator: the GPU engine *initializes* and then fails at
    first use ("Can not find OpenCL library"). So GPU is now proven with a
    one-token warm-up, and Auto falls back to CPU and says why on Home.
  - Tested: Auto → CPU fallback → correct cited answer ✅.
  - Not tested: GPU on real hardware. GPU-only failure state: code-reviewed
    only.
- **Smaller APKs.** Split per ABI; release builds use R8 shrinking and
  compressed native libraries, signed with the local debug key for R&D
  sideloading. The arm64 release went from 195 MB (universal debug) to
  **36 MB**. The release build was smoke-tested on the emulator: ZIM opens,
  PDF extraction, ZIM search, cited AI answer (26 s total) ✅.
- **Evals after all of the above:** `RetrievalEvalTest` 13/13,
  `ZimRetrievalEvalTest` 14/14, `DocImportTest` ✅, unit tests ✅.
- Emulator note: the AVD hung once (adb shell unresponsive); recovered with
  a forced kill and a cold start. This was not caused by the app.

## Milestone 3 — mesh + ATAK (started 2026-11-22, software-first)

Owner decision 2026-11-22: develop and test against software now, hardware
(phone, two LoRa nodes) later.

### Mesh simulator on the PC — simulated, no RF

`tools/meshsim/install.sh` sets up two simulated Meshtastic nodes in WSL
Ubuntu 26.04: `meshtasticd --sim` 2.7.26 from Meshtastic's official PPA.
Sim A is on `localhost:4403` and Sim B on `:4404`. Each node has its own
network namespace on a bridge. The nodes mesh over Meshtastic's UDP
multicast, which only one process per network stack can bind. Found while
testing: on one stack, A never bound and B heard nothing.
`tools/bastion-pc.cmd` starts the simulator, the emulator and BASTION.

Evidence (simulated radios, hardware-accelerated emulator):
- Sim A → Sim B text over the simulated mesh ✅ (B's log: "Received text
  msg … hello from A").
- Meshtastic Android 2.8.4 on the emulator connected to Sim A at
  `10.0.2.2:4403` (network transport) ✅. A message sent from Sim B appeared
  in the app ("000b: Radio check from Sim B"), with 2 nodes online ✅.
- Permissions on the emulator: only Meshtastic's local-network access was
  granted. Bluetooth, location and notifications were skipped.

### What BASTION can and cannot do with Meshtastic (found 2026-11-22)

Read from the installed app's manifest (2.8.4):
- `MeshService` is **not exported**. The bindable third-party API older
  integrations used is gone, so BASTION cannot read mesh messages, nodes or
  positions from the app.
- The app accepts a standard text share (`ACTION_SEND text/plain`).
- The app registers `AtakPluginDiscoveryActivity` (action
  `com.atakmap.app.component`): **Meshtastic now presents itself to ATAK as a
  plugin.** Not tested yet — ATAK's EULA has not been accepted on the
  emulator (owner's call).

Implemented: **send to mesh** (`mesh/MeshBridge`, `ui/MeshCompose`).
- Home "Mesh messaging" card → composer with a live byte counter (200-byte
  mesh limit).
- "Send to mesh…" on a finished AI answer: citation markers are stripped and
  the text is cut at a word boundary to fit one message.
- BASTION opens Meshtastic with the text. The user picks the channel and
  presses Send **in Meshtastic** — nothing transmits without that tap.
- BASTION still declares no INTERNET or Bluetooth permission.

Evidence: a message typed in BASTION's composer ("Camp at grid 4421. All
OK.", 26/200 bytes) → Meshtastic share screen → LongFast → Send → received
by Sim B ✅ (B's log). Unit tests cover fitting (word cut, multi-byte safe).

Not tested: "Send to mesh…" from an AI answer end to end (same dialog,
different entry point); any real radio; Bluetooth transport; ATAK.

**Open decision — receiving mesh traffic inside BASTION.** Options:
1. Stay as is: send from BASTION, read in Meshtastic/ATAK. No new
   permissions.
2. BASTION talks to the radio itself (Bluetooth or USB on the phone, network
   in a dev build). Needs a Bluetooth or INTERNET permission and a
   Meshtastic protocol client, and locks the Meshtastic app — and with it
   the ATAK plugin — out of the radio while BASTION holds it.
3. Wait for an official Meshtastic third-party API.

Recommendation: 1 now; revisit after the ATAK plugin is tested on hardware.

### Mesh inbox — the chosen method (owner: "S-tier method", 2026-11-22)

The open decision is resolved without new permissions: BASTION reads
incoming messages from the **Meshtastic app's notifications**
(`mesh/MeshInboxService`, a NotificationListenerService). They are
structured: sender, text, time, channel.
- Meshtastic keeps the radio, so its ATAK plugin keeps working.
- BASTION still has no INTERNET or Bluetooth permission.
- The user grants Android "notification access" once (Mesh tab → Turn on
  inbox).
- The service looks only at Meshtastic's message-category notifications,
  never dismisses anything, and stores messages in app-private SQLite.

New **Mesh tab**: inbox, Write message, Reply, and **Ask AI**, which puts a
received message into Ask as a question — never as an instruction.

Evidence (simulated radios, hardware-accelerated emulator):
- A message waiting before access was granted was picked up on connect ✅.
- A live message from Sim B appeared in BASTION within ~7 s ✅.
- Full loop ✅:
  1. Sim B asks "What are the symptoms of hypothermia?" over the mesh.
  2. It appears in the Mesh tab → Ask AI → cited answer from WikiMed (23 s).
  3. "Send to mesh…" fits it to 195/200 bytes with citations removed.
  4. Meshtastic → Send → Sim B received it.
- A question with no answer in the sources ("Need water at checkpoint 2")
  correctly produced no answer and no send button.

Limits:
- A message is seen only if Meshtastic posts a notification for it. Its
  notifications must be allowed (granted via adb on the emulator), and a
  chat open in Meshtastic may not notify.
- No positions or node list this way.
- Notification access was granted via adb here; the in-app button opens the
  right settings screen, but the manual toggle itself was not clicked
  through.
- Not tested on real radios.

### Mesh auto-answer (2026-11-22) — AI answers for people without BASTION

Owner requirement: someone with only a Meshtastic radio can send a question
to a node that has BASTION and get an AI answer back.

How (`mesh/MeshAutoResponder`): Meshtastic's message notification carries a
direct-reply action. BASTION fills it in and fires it, so the answer goes
out through Meshtastic with no tap. No new permissions; Meshtastic keeps the
radio.

Guard rails:
- Off by default (switch in the Mesh tab).
- Only messages starting with `?` or `bastion` are answered.
- Answers come from the library / offline reference only. The question is
  treated as data, and BASTION says "no answer" rather than guessing.
- One short message per answer (the model is asked for ≤ 25 words), marked
  "AI:".
- Rate limits: one at a time, a queue of 3, a 20 s per-sender cool-down.
- Sent replies are logged in the inbox.

Evidence (simulated radios, hardware-accelerated emulator, BASTION in the
**background**): Sim B sent `?first aid for a burn`. About 112 s later Sim B
received "AI: Stop the burning process by removing the source. Cool the burn
with cold running water within 30 minutes." ✅ The Mesh tab showed "Answered
BASTION Sim B." and logged the reply.

Not tested / limits:
- Direct messages: a DM from the simulator produced no notification.
- Long background runs: Android may stop a background app; a foreground
  service is the fix if that shows up on the phone.
- Speed on a real phone, and behaviour on a busy channel.
- Etiquette: an auto-responder on a public channel uses shared airtime, so
  prefer a private channel.
- BASTION still sees text messages only: no positions, node list or ATAK
  traffic.

### In-app Setup guide (2026-11-22) — tested on the hardware-accelerated emulator

Home → "Setup guide" card ("N of 4 essentials ready") → a step-by-step page
with live status per step (`ui/SetupGuide`).
- Essentials: (1) AI model, (2) offline reference / own documents,
  (3) Meshtastic app + radio, (4) mesh inbox.
- Optional: (5) auto-answer, (6) ATAK, (7) Organic Maps, (8) Kiwix.
- Each step says what to download, from where, how big, and where it goes.
- BASTION cannot download anything itself (no INTERNET permission). Buttons
  open the app store listing, the other app, or the Android settings screen.

Evidence: all 8 steps showed the emulator's real state ✅; "Open Meshtastic"
launched Meshtastic ✅; Back returned to Home ✅.

Not tested: the "Get …" store buttons (every app is already installed
here), and a fresh install with nothing set up.

ATAK on the emulator: the owner accepted the license; ATAK then stops at its
"Permission Rationale" screen, which was left for the owner. The Meshtastic
plugin inside ATAK is still untested.

### Privacy and encryption pass (owner requirement, 2026-11-22)

- **Backups off.** `allowBackup=false` plus data-extraction rules exclude
  everything from cloud backup and device transfer (overriding libkiwix's
  `allowBackup=true`). Verified in the merged manifest of the built APK:
  `allowBackup=false`, and no INTERNET / Bluetooth / location permission.
- **Auto-answer is private-channel-only by default.** Meshtastic's default
  channel uses a publicly known key. BASTION sees a channel's name, not its
  key, so the default preset names (LongFast, MediumFast, …) are treated as
  public. A separate switch, "Also answer on public channels", is off by
  default. Inbox entries from such channels are tagged "(public)".
- **Setup guide → Privacy:** how to create a private 256-bit channel and
  share it by QR in person; a live screen-lock check (Android's storage
  encryption depends on a PIN/password); turning off Meshtastic analytics;
  hiding lock-screen notification text.
- `tools/meshsim/private-channel.sh` adds a private channel "Bastion"
  (random 256-bit key, kept only inside WSL) to both simulated nodes.
  Found along the way: channel names are limited to 11 characters, and a
  longer name is silently dropped.

Evidence (simulated radios, hardware-accelerated emulator):
- `?how do you treat frostbite` on **LongFast** → received, tagged
  "(public)", **not answered** ("Auto-answer only replies on private
  channels") ✅
- The same question on the private channel **Bastion** → 91 s later Sim B
  received "AI: Assess for hypothermia and raise core temperature. Give oral
  or IV fluids. Use NSAIDs or opioids for pain control during rewarming." ✅
  That answer is grounded but hospital-oriented, not field first aid: the
  25-word limit picked that passage. Answer quality on short replies needs
  its own eval.
- The Meshtastic app dropped its link when Sim A rebooted for the channel
  change and reconnected only when opened. Something to watch on real
  radios.

What is and isn't protected (honest scope):
- Stored data: protected by Android's file-based encryption when a screen
  lock is set, and by app-private storage. BASTION adds no app-level
  encryption of its own.
- ZIM files are public content in shared storage.
- Mesh traffic: encrypted only on a private channel or in direct messages.
  Transmissions can still be detected and direction-found.
- Meshtastic, ATAK and the other companion apps have their own permissions
  and network access.

### ATAK on the emulator (2026-11-22) — partly working

- **ATAK crashed at start** with the emulator's default host-GPU graphics
  (`GLSurfaceView … No config chosen`). Started with
  `-gpu swiftshader_indirect` (software rendering) **ATAK-CIV 5.5.1.8 runs**:
  map UI, callsign, GPS fix ✅. `tools/bastion-pc.ps1` now starts the
  emulator that way.
- **Correction of an earlier finding:** the Meshtastic app is *not* an ATAK
  plugin. ATAK's log shows "Could not open plugin.xml asset in
  com.geeksville.mesh", and it is not in ATAK's plugin list. Per the
  Meshtastic app's own bundled docs (`docs/user/tak.md`, 2026-10-21):
  - The old Meshtastic ATAK plugin cannot work with app ≥ 2.8.0.
  - Interop is the app's **local TAK server** (`127.0.0.1:8089`, mutual-TLS)
    plus the **Mesh to CoT Converter**, with stock ATAK.
- Done in Meshtastic on the emulator: Local TAK Server enabled ("Listening
  on 127.0.0.1:8089 — waiting for ATAK"), Mesh to CoT Converter on, TAK Mesh
  Channel set to the private channel "1: Bastion", and the data package
  exported to Downloads (`Meshtastic_TAK_Server.zip`, 5.9 KB).
  - The simulated node's firmware (2.7.26) bridges location and chat only;
    markers need 2.8.0 or newer.
- **Not done:** importing the package into ATAK. ATAK's own file browser
  doesn't show Downloads, the Android picker did not register scripted
  taps in ATAK's landscape layout, and a copy placed in
  `atak/tools/import/` was not picked up. So **ATAK ↔ mesh is untested**.
  By hand: ATAK → Import → Choose App → Downloads →
  `Meshtastic_TAK_Server.zip`.
- ATAK's "always run in background" prompt was denied (owner's call).
- The simulator's private-channel script left a duplicate "Bastion" channel
  (index 2) on the nodes. Harmless; not yet cleaned up.

For "BASTION sees everything": that local TAK server is the route. A TAK
client inside BASTION would see positions, chat and markers and could send
them. But loopback sockets need Android's INTERNET permission, which is an
explicit decision against the current no-INTERNET guarantee.

### BASTION Link — units and TAK inside BASTION (2026-11-22)

Owner requirement: BASTION is the centre and sees everything, including the
TAK picture, without giving up the offline guarantee.

Design (owner asked for the strongest option, decided 2026-11-22):
- **BASTION** (`com.bastion.terminal`): still **no INTERNET permission**.
  Verified on the installed build — its only requested permission is the
  signature-level `com.bastion.permission.LINK`.
- **BASTION Link** (`com.bastion.link`, new Gradle module `:link`, 2.7 MB
  debug APK): the only component with INTERNET.
  - It holds no library, AI or message data.
  - It connects by mutual TLS to the Meshtastic app's local TAK server at a
    literal `127.0.0.1` and refuses any other address in the package or the
    code.
  - It relays CoT events to and from BASTION over a bound service protected
    by the signature permission (same signing key required).
- BASTION parses CoT as data (`link/Cot`, unit-tested with a captured
  event). Mesh tab → "Units and TAK": units with position, team, battery
  and age; TAK chat; send TAK chat.

Protocol facts found by probing the server through an adb tunnel: an XML CoT
stream (TAK protocol version 0); the server sends `takPong` keep-alives; the
Mesh to CoT Converter emits `a-f-G-U-C` contacts with uid `MESHTASTIC-<node>`;
a GeoChat (`b-t-f`) written to the server goes out on the TAK mesh channel
as Meshtastic port 72 (ATAK). Plain Meshtastic text does **not** appear on
this stream; it still arrives through the notification inbox.

Evidence (simulated radios, emulator):
- Link imported `Meshtastic_TAK_Server.zip` through its file picker ✅.
- BASTION → Mesh showed "Connected" and "SIMB - BASTION Sim B · Green ·
  100% · 39.76724, -104.98867 · mesh node" ✅. Meshtastic logged "TAK client
  accepted" and "Mesh-to-CoT: sent 1 of 1".
- "BASTION to all units: radio check" sent from BASTION → Sim B decoded a
  port-72 packet on the private channel (Ch 1) ✅.
- Bug found and fixed: `InetAddress.getLoopbackAddress()` did not reach the
  IPv4-only server; a literal 127.0.0.1 is used now.

Not tested: receiving TAK chat or markers from a real ATAK user (ATAK on the
emulator is not yet connected to the server); a fresh install where Link is
installed after BASTION; release builds of Link; real radios.

Limits:
- No map in BASTION yet — units are a list.
- BASTION does not announce its own position (it has no location
  permission).
- TAK chat reaches TAK users only.

### Link merged into BASTION (owner decision, 2026-11-22)

The owner questioned why a separate bridge app should exist when the field
has no internet, and decided on one app. The trade-off, as explained to the
owner: the separation only protected data while the phone is online (setup,
updates); in the field both designs behave the same.

- The `:link` module is removed. `TakClient` / `TakConfig` now live in
  `:app` (`link/` package). The TAK data package is imported in Mesh →
  Units and TAK.
- `:app` now declares **INTERNET**. This replaces the earlier
  "no INTERNET permission" rule. The claim is now "never connects to the
  internet; one loopback connection to Meshtastic on this phone".
  - It is enforced by code and by `NetworkGuardTest`, **not by Android**.
  - The test fails the build if network APIs appear outside
    `link/TakClient.kt`, if that file uses name lookups or a second address,
    or if `TakConfig` accepts a non-loopback host.
- Every in-app text that said "no Internet permission" is corrected.
- Android 17 implicitly adds `ACCESS_LOCAL_NETWORK` next to INTERNET (seen
  in the installed app's permission list; not declared by BASTION).
- Mitigation for when the phone is online: airplane mode except during
  setup.

Evidence (simulated radios, emulator), merged build with the Link app
uninstalled: package imported from the Mesh tab → "Connected" → Sim B shown
with its position ✅. "Merged build radio check" sent → Sim B decoded a
port-72 packet on the private channel ✅. All unit tests pass, including
`NetworkGuardTest` ✅.

Re-run after the merge (emulator): `RetrievalEvalTest` 13/13,
`ZimRetrievalEvalTest` 14/14, `DocImportTest` ✅. Release (R8) build: arm64
APK 36 MB; installed on the emulator, the TAK connection came up
("Connected", Sim B shown) with no crash ✅ — no extra keep rules needed.
Not re-checked in the release build: AI answers, PDF import, mesh inbox.

**Dedicated device (owner, 2026-11-22):** the BASTION phone is not a
daily-use phone, which is the basis for the one-app decision.

### ATAK ↔ mesh working on the emulator (2026-11-22)

- **Root cause of the failed imports:** Meshtastic 2.8.4's exported package
  has `manifest.xml` at the top of the zip. ATAK-CIV 5.5.1.8 only accepts
  `MANIFEST/manifest.xml` and otherwise logs "not a datapackage" and ignores
  the file without telling the user. A hand import would have failed the
  same way.
- Repackaged with the manifest in `MANIFEST/` and placed in ATAK's
  data-package folder (via adb). ATAK logged "valid manifest found" and,
  after a restart, Meshtastic logged "TAK client accepted, connection count
  now 2" (BASTION + ATAK). **ATAK's Contacts list shows "SIMB - BASTION Sim
  B"** ✅ — the chain mesh node → Meshtastic TAK server → ATAK works.
- **Fix for users:** BASTION → Mesh → Units and TAK → **Save package for
  ATAK** writes an ATAK-ready copy (`link/AtakPackage.repack`, unit-tested).
  Tested: the saved zip contains `MANIFEST/manifest.xml` plus the pref and
  both certificates ✅.
- ATAK takes about 2 minutes to load on the emulator with software graphics.
- BASTION does not see the ATAK user on the *same* phone as a unit; the
  server does not relay one local client to another.

Not tested: importing BASTION's saved package through ATAK's own Import
screen (ATAK was configured through its data-package folder here); chat or
markers from ATAK reaching another node; real radios.

### Packs — plans the AI can answer from (2026-11-22)

Owner request: a briefing / "debrief package" the team can query, usable
for a tactical plan, hunting plan, bug-out plan or contact list, and easy
to understand.

- **Packs** (Library tab): a named set of documents. "New pack" asks for a
  name and a kind: Trip or outing, Hunting plan, Bug-out plan, Team plan,
  Contact list, Reference. Each kind opens a **fill-in template** with
  plain headings (Rally points, Check-ins, Emergency …).
- **Write on the phone:** a simple editor ("Write plan" / "Write note" /
  "Edit"). Notes are saved as Markdown through the same import path
  (preserved, hashed, indexed). Files can also be imported into a pack.
- **Two switches per pack:** "Use in Ask" (default on) and "Answer over the
  mesh" (default **off**). The general library has the same switches and is
  **off for the mesh by default**. This changes earlier behaviour:
  auto-answer no longer draws on the whole library, only on packs switched
  on for the mesh plus the public offline reference.
- Deleting a pack deletes its documents (with a confirmation).
- DB v3: `packs` table and `docs.pack_id`; existing documents stay in the
  general library. `LibraryStore.retrieve(question, scope)` with
  `Scope.ASK / MESH / ALL`.
- Chunker fix found by the templates: a `## Heading` line is now its own
  paragraph even with no blank line after it. Before, headings written
  directly above text were not recognised.

Evidence (emulator; simulated radios for the mesh part):
- `PackScopeTest` (on device) ✅: the mesh sees nothing until a pack is
  allowed, then only that pack; the Ask switch hides a pack; editing
  replaces a note; deleting a pack removes its documents.
- `RetrievalEvalTest` 13/13 and `ZimRetrievalEvalTest` 14/14 after the
  chunker change ✅. The v2 → v3 upgrade ran on the emulator's existing
  library with no crash and 6 documents intact ✅.
- UI: created "Elk camp 2027" (Hunting plan), added "Bear Creek meadow,
  gate code 4417" in the editor, saved, switched "Answer over the mesh" on
  for that pack only.
- Sim B sent `?what is the gate code at camp` on the private channel. 33 s
  later it received "AI: The gate code at camp is 4417 for the Bear Creek
  meadow." ✅

Not tested: importing a file into a pack through the picker; the other
templates end to end; the Edit button through the UI (covered by the device
test only); moving a document between packs (not built).

Limits:
- Anyone holding the private channel key can query a mesh-enabled pack.
- Answers are one short message.
- No photos.

### Location and team navigation (2026-11-22)

Owner decisions 1–7 are recorded in the build sheet. First item built:

- **Location** (`nav/LocationSource`): GPS only (Android LocationManager; no
  Google location service). Runtime permission is requested from Mesh →
  Units and TAK ("Use this phone's location"). The fix is held in memory
  only.
- **Navigation maths** (`nav/Nav`, unit-tested): distance, true bearing,
  16-point compass, and recognising questions like "where is bravo" /
  "nav to …" / "distance to …". **Never done by the AI model.**
- **UI:** each unit shows "— 3.1 km at 003° N" from this phone.
- **Over the radio:** `?where is <callsign>` (or "base" / "hq" for this
  phone) is answered with a computed "NAV:" message, measured from the
  asker's own position when BASTION knows it. Radio text is plain ASCII
  ("deg").

Evidence (emulator; fake GPS fix 39.7392, -104.9903; simulated radios):
- The permission prompt appeared from the in-app button and was granted
  "While using the app".
- "You: 39.73920, -104.99030 (±5 m)" and "SIMB - BASTION Sim B — 3.1 km at
  003° N" ✅ (checked by hand: 0.028° of latitude ≈ 3.1 km).
- Sim B sent `?where is base` on the private channel and **5 s later**
  received "NAV: BASTION (base, hq): 3.1 km at 183° S from you, at 39.73920,
  -104.99030, seen just now." ✅
- Sim B's position arrives blurred (39.76724 where 39.7500 was set): the
  Meshtastic channel's position-precision setting. For accurate
  navigation, set precise position on the private channel.

Not tested: real GPS; movement updates; a second unit as the target; nav
answers while BASTION is in the background (the permission is "while using
the app" — the always-on service is the next item); the re-run of the
on-device evals after this change.

Limits: straight-line distance and bearing only (no terrain or route);
positions can be minutes old; true bearing, not magnetic.

### Approved radios, always-on service, app PIN and wipe PIN (2026-11-22)

Built from owner decisions 2, 3 and 4.

**Approved radios** (`mesh/ApprovedRadios`)
- Auto-answer only replies to radios the owner approved.
- An unknown asker gets silence and appears under "asked — not approved"
  with an Approve button.
- Limit: identity is the name Meshtastic shows, which the radio's holder
  can change. This is not cryptographic; the channel key stays the real
  barrier.

**Always-on** (`BastionService`)
- A foreground service with a permanent notification, on by default, with a
  switch in the Mesh tab.
- It keeps the TAK link and GPS fix alive so messages and answers continue
  with the screen off.

**App PIN and wipe PIN** (`security/AppLock`, Home → App lock)
- Both optional, 4–12 digits, stored only as salted PBKDF2 hashes.
- Five wrong tries → a 30 s lock-out that doubles.
- Typing the wipe PIN on the lock screen erases everything BASTION stored
  **except** a short keep-list (the AI model, the model setting, the lock
  itself). BASTION then restarts straight into an empty app.
- ZIM files are public content in shared storage and are not erased.
- This is an app lock, not disk encryption.

Evidence (emulator, simulated radios):
- Service: `isForeground=true`, types special-use + location ✅.
- Approved radios:
  - Unapproved Sim B asked `?where is base` → **no reply**, listed as "asked
    — not approved" ✅.
  - After Approve → answered with BASTION in the background: "NAV: BASTION
    (base, hq): 3.1 km at 183 deg S from you, …" ✅
- PINs set through the UI. After a restart: wrong PIN refused, app PIN
  opens, data intact ✅.
- **Real wipe executed** with the wipe PIN ✅:
  - Before: 12 database files, library + packs, TAK certificates, 6
    preference files.
  - After: an empty library (0 documents, the pack gone), an empty TAK
    folder, only `lock` and `local_ai` preferences, and the 2.6 GB model
    intact.
  - BASTION reopened without asking again, and the TAK package re-imported
    fine afterwards.
- Leak found by that test and fixed: one Meshtastic notification still on
  screen was read back into the inbox after the wipe. Messages timestamped
  before a wipe are now ignored. **The fix is not re-tested with a second
  wipe.**
- `AppLockTest` (on device): hashing, distinct PINs, lock-out ✅.
- After these changes: `RetrievalEvalTest` 13/13, `ZimRetrievalEvalTest`
  14/14, 6 device tests ✅.

Not tested: the service surviving hours in the background or a reboot (no
start-on-boot yet); the notification-permission prompt; the lock-out timing
by hand.

Known gaps:
- The lock appears at app start only; it does not re-lock when BASTION goes
  to the background.
- Meshtastic's own message history is not touched by BASTION's wipe.

Not built yet from the queue: two-model support; device-manager mode (needs
a clean emulator).

### Device-manager mode and the PC setup tool (2026-11-22)

Owner decisions: BASTION as device manager (Android device owner); setup by
a PC tool that puts an offline kit on the phone; open source under GPL-3.0
(`LICENSE` added — exact licences of libkiwix and ATAK's public release
still to be confirmed before publishing).

- `device/DeviceManager` + `BastionAdmin`. With the role, BASTION:
  - installs every `.apk` in `Android/media/com.bastion.terminal/kit/`
    silently;
  - grants its own and the companion apps' permissions;
  - becomes the home screen (through a separate `HomeAlias` entry that
    stays disabled on ordinary installs);
  - can lock the phone to BASTION + companions + Settings + the file picker
    (kiosk);
  - can give the role back ("Stop managing this phone").

  Without the role, every function is a no-op that says so.
- `tools/provision.ps1` (PC, over USB): checks the phone has no accounts,
  installs BASTION, runs `dpm set-device-owner`, grants mesh-inbox
  notification access (a device manager cannot grant that itself), and
  copies `tools/kit/` (apps, ZIMs, model) to the phone.

Evidence — a second, clean emulator (`Bastion_Clean`, created from the
installed Android 17 image; 0 accounts):
- `provision.ps1` → "Success: Device owner set to package
  com.bastion.terminal" ✅
- "Install kit apps" → a small test APK installed with **no prompt**
  (log: "install test-app.apk: ok"; package present) ✅
- "Apply setup" → "BASTION: 4 permission(s) granted" (location,
  notifications; shown as policy-fixed) and "BASTION is the home screen";
  the Home key lands on `com.bastion.terminal/.HomeAlias` ✅
- "Lock phone to BASTION" → `mLockTaskModeState=LOCKED`; opening a web page
  was blocked ("Activity not started"); Settings (allowed) opened; Home
  returns to BASTION; switched off → `NONE` ✅

Not tested:
- the real companion apps installed from a kit (they aren't in `tools/kit`
  yet);
- permissions granted to Meshtastic/ATAK ("not installed" on the clean
  emulator);
- "Stop managing this phone";
- a real phone;
- provisioning by QR code.

Not built:
- the tool **downloading** the kit at pinned, verified versions — today it
  installs from files placed in `tools/kit/`;
- enforcing airplane mode;
- the factory-reset option on the wipe PIN.

Limits: settings inside other apps (Meshtastic's TAK server switch) still
need guided taps. ATAK-CIV has no public direct download the tool can fetch
without an account, so that file may stay a manual download.

### Hide other apps (device manager) — 2026-11-22

Owner: on a dedicated device, hidden is as good as deleted; storage is
solved by a bigger phone or an SD card.

- `DeviceManager.hideOtherApps`: hides every app that has a launcher icon
  and is not BASTION, a companion app or an essential (Settings, file
  picker, Bluetooth, permission controller). It also blocks adding accounts.
  A switch on Home → Device manager turns it on and off;
  `showHiddenApps` restores exactly what was hidden; releasing the
  device-manager role restores them first.
- Built-in apps are hidden, not deleted (read-only system area).
- Bug found and fixed: Android's package-visibility rules let BASTION see
  only 2 other apps, so only 2 were hidden. The manifest now declares a
  launcher-intent query.

Evidence (clean emulator `Bastion_Clean`, BASTION as device owner):
- 21 apps with an icon → **3** (Settings, BASTION, file picker); log "hid
  18 app(s)" ✅
- Opening a web link → "unable to resolve Intent" (no browser) ✅
- Settings opens; Home → BASTION; the recent-apps screen still works ✅

Not tested: switching it off again after the full hide (restore was
exercised once, with 2 apps); the effect on Meshtastic/ATAK, which are not
installed on the clean emulator and may rely on hidden Google components;
a real phone.

Maps (owner, same day): the kit step lets the user pick areas and layers,
shows the size, and offers phone storage or SD card as the destination.
Not built yet.

### Kit builder (2026-11-22)

- `tools/kit-manifest.json`: what can go in a kit. Each item has an
  official source URL, a pinned SHA-256, size and licence.
  - **Pinned and verified:** the Gemma 4 E2B model and WikiMed (the exact
    files tested with BASTION).
  - **Not pinned yet:** Meshtastic, ATAK-CIV, Organic Maps, Kiwix (no URL
    or hash). The builder will not download those. It accepts a file you
    place in the kit folder and prints its SHA-256 so it can be pinned.
- `tools/kit-build.ps1`: lists items with sizes and where each stands;
  choose by number, `-Only`, or `-All`; checks free space; uses a `-Cache`
  folder if the file there matches the hash; otherwise downloads with
  resume; **verifies SHA-256 and deletes a file that doesn't match**.
- `tools/provision.ps1 -Sd`: puts reference files on the phone's SD card.

Evidence (this PC):
- `-List` showed all six items, with the two big files found in the cache.
- Built from the cache with `-NoDownload`: the model (2.6 GB) and WikiMed
  (1.0 GB) were copied into `tools/kit` and **verified** ✅; Meshtastic was
  reported "not pinned yet" ✅.
- Tamper test: a fake file named like the WikiMed ZIM → "SHA-256 mismatch —
  the file was removed" ✅

Not tested:
- an actual download through the builder (both files came from the cache);
- `-Sd` (no test here);
- the interactive number prompt;
- the kit pushed to a phone end to end.

Not built:
- the map picker (areas, layers, sizes) — second stage on this same list;
- pinning the companion apps (needs choosing and testing exact versions;
  the no-Google builds of Meshtastic and Kiwix are the intended ones).

### Kit pinned and installed by BASTION (2026-11-22)

All six kit items are now pinned by SHA-256 in `tools/kit-manifest.json`,
and `kit-build.ps1 -All` reports **6 verified, 0 problems**:

| Item | Version | Source |
|---|---|---|
| Gemma 4 E2B model | — | Hugging Face (litert-community) |
| WikiMed ZIM | 2026-10 | download.kiwix.org |
| Meshtastic (no-Google "fdroid" build) | 2.8.4 | GitHub release |
| Organic Maps | 2026.11.11-39 | GitHub release; hash matches the publisher's posted checksum |
| Kiwix (standalone) | 4.0.1 | GitHub release |
| ATAK-CIV (SDK developer build) | 5.5.1.8 | manual file from the owner's SDK zip (no direct download) |

The owner downloaded the three GitHub APKs; file sizes matched the release
listings exactly. The manifest keeps the original file names, so no
renaming is needed.

Found: the non-Play builds use different package names
(`app.organicmaps.web`, `org.kiwix.kiwixmobile.standalone`). BASTION now
recognises both variants (manifest queries, Home companion list, Setup
guide, device-manager permission list).

Evidence — clean emulator `Bastion_Clean`, BASTION as device owner, other
apps hidden:
- `provision.ps1 -Kit <apps>` pushed the four APKs (575 MB).
- "Install kit apps" → all four installed **silently** (log: "install …:
  ok" for each; all four packages present) ✅
- "Apply setup" → Meshtastic has Bluetooth, location and notification
  permissions **granted with no prompts** ✅
- Launcher now shows exactly: BASTION, Meshtastic, ATAK, Organic Maps,
  Kiwix, Settings, file picker ✅
- Meshtastic, Organic Maps and Kiwix each opened with no crash ✅

Not tested:
- ATAK launched on the clean emulator (slow in software graphics; not run);
- the model and ZIM pushed by the tool (apps only here, for space);
- a download through the builder;
- the no-Google Meshtastic build against BASTION's inbox and TAK link (the
  main emulator still runs the Play build);
- a real phone.

iPhone test prepared: the owner added a Windows port-forward
(192.0.2.33:4404 → simulated radio B) and a firewall rule limited to
the local subnet. Radio B answers on that address. Result pending.

### Second real device on the mesh: iPhone (2026-11-22)

The owner's iPhone (Meshtastic iOS app) connected over Wi-Fi to simulated
radio B (PC `192.0.2.33:4404` → WSL, via a port-forward and a
local-subnet firewall rule the owner added). This is the first test with a
second real device and a different client app. The radios are still
simulated.

Two failures found and fixed on the way:
1. **WSL had idled out**, stopping both simulated radios, so the iPhone's
   first attempts hit nothing. The launcher's keep-alive had a quoting bug
   and exited at once. Fixed in `tools/bastion-pc.ps1`; a keep-alive is
   running now.
2. **BASTION's inbox reader was granted but not connected** after the app
   was reinstalled: Android listed the listener as enabled but not live,
   so messages reached the Meshtastic app and never reached BASTION, while
   BASTION still said "Inbox on". Fixed: `MeshInbox.reconnect()` calls
   `requestRebind` at every app and service start. Verified: the listener
   is live again and the waiting messages were picked up.

Observed:
- The iPhone's message "How do I deal with a sucking chest wound?" arrived
  on **LongFast (public)** with no "?" trigger → shown in BASTION's inbox
  tagged "(public)" and correctly **not answered**.
- A direct message from the iPhone to the other node failed on the iPhone
  ("Could not send encrypted message"): the simulated nodes have not
  exchanged per-node keys. Use the shared private channel.
- `?where is base` from radio B on the private channel → BASTION replied
  "NAV: BASTION (base, hq): 3.1 km at 183 deg S from you, …" (received by
  radio B, the radio the iPhone is connected to).

Pending: an AI answer to a "?question" typed on the iPhone in the Bastion
channel; iTAK.

### First AI answer to a real second device (2026-11-22)

iPhone (Meshtastic iOS) → simulated radio B → mesh → radio A → Meshtastic
Android → BASTION → answer back the same way.

- The owner typed "How do I deal with a sucking chest wound" twice
  **without the "?" trigger** and got nothing. Change: for an approved
  radio on a private channel, a message that *reads* like a question (ends
  with "?" or starts with a question word) is now answered
  (`looksLikeQuestion`). Such an untriggered message gets **no reply at
  all** when the library has nothing, so ordinary chat isn't answered with
  "no answer". An explicit `?` / `bastion` still always gets a reply.
- With `?how do I deal with a sucking chest wound` on the Bastion channel,
  radio B received about 50 s later: "AI: Check for air escaping through a
  sucking chest wound, which can cause a collapsed lung." ✅ end to end.
  - **Quality: poor.** Accurate, but not what to do. "deal with" was not
    recognised as a treatment question. Fixed (`Grounding.aspect` now covers
    deal with / handle / what should I do / help with). **Not re-tested from
    the iPhone.**
- The iPhone shows "Failed to deliver to mesh" on its own messages although
  radio A received each one (logs). The simulated radios don't produce the
  rebroadcast a real radio uses as confirmation. Simulator artefact.
- Using the command-line tool on radio B while the iPhone is connected to
  it appears to displace the iPhone briefly: an earlier NAV reply did not
  show on the iPhone. Keep the CLI off the radio another client is using.
- After the changes: 6 device tests ✅, evals 13/13 and 14/14 ✅; the inbox
  reader reconnects by itself about 5 s after a reinstall ✅.

### "Tell me what to do": steps over the mesh (2026-11-22)

Owner feedback after the first iPhone answer ("Check for air escaping
through a sucking chest wound…"): technically correct, missed the point;
give the steps, in several messages if needed.

Three causes found, three fixes:
1. **The right article was never read.** In WikiMed, "Sucking chest wound"
   is a 19-character HTML stub (meta refresh) pointing at *Pneumothorax*.
   BASTION read the stub and fell back to "Field dressing" and "Sucking
   blister". Fix: `ZimLibrary.followHtmlRedirect` +
   `HtmlText.redirectTarget` follow HTML-level redirects for title lookups
   and article reads.
2. **The right section still lost.** *Pneumothorax › Treatment* never says
   "sucking" or "wound", so it scored zero. Fix: passages of an exact-title
   article get a score floor (`ABOUT_FLOOR`), so the aspect weight
   (Treatment for a "deal with / treat" question) decides.
3. **One 25-word message can't hold steps.** Fix: the mesh prompt asks for
   numbered actions and forbids describing the problem;
   `MeshBridge.split` sends up to 4 numbered messages ("AI 1/2: …"), 4 s
   apart.

Evidence (emulator, simulated radios; sent from radio B, no "?" trigger):
- Sources now: *Pneumothorax — Treatment* (×3) and *Field dressing*.
- Radio B received, ~20 s after asking:
  - "AI 1/2: 1. Cover the wound with an airtight seal. 2. Ideally, utilize
    the Asherman seal. 3. Place a waterproof wrapper of a field dressing
    over the hole."
  - "AI 2/2: 4. Keep the clean inside of the wrapper against the wound.
    5. Tape the sides and top of the wrapper, leaving the bottom edge
    free." ✅
- Meshtastic's notification reply action can be fired more than once (both
  parts arrived).
- After the changes: 6 device tests ✅, evals 13/13 and 14/14 ✅.

Caveats:
- Answers are only as good as the reference. This one comes from two
  Wikipedia articles and is not medical guidance vetted by anyone.
- One question does not prove general quality. The mesh answers have no
  eval set of their own yet.
- Not re-sent from the iPhone after the fix.

### Standing rules for mesh commands; topics (owner, 2026-11-22)

- **A leading symbol marks a message for BASTION; everything else is chat
  and is never answered.** `?question` asks the AI; `@callsign` locates a
  unit (`@base` = this phone). New actions get new symbols. The "looks like
  a question" trigger added earlier the same day is **withdrawn**, and so
  is the word trigger "bastion, …".
- **SMS / satellite-SMS as a second channel: on hold.** Long range goes
  through the Starlink Mini (a Meshtastic radio at base bridging meshes).
- **Topics:** a follow-up `?` from the same radio within 10 minutes that
  names no article of its own continues the previous topic. The earlier
  question picks the article, the new words pick the passage, and the
  earlier Q and A are shown to the model. A question that names its own
  subject starts a new topic.

Evidence (emulator, simulated radios, sent from radio B on the private
channel):
1. "How do I deal with a sucking chest wound" (no symbol) → **0 replies** ✅
2. "?How do I deal with a sucking chest wound" → "AI 1/2: 1. Cover the hole
   with a waterproof wrapper of a field dressing. 2. Place the clean inside
   of the wrapper against the wound." / "AI 2/2: 3. Tape the sides and top
   of the wrapper, leaving the bottom edge free. 4. The wrapper acts as a
   flapper valve to allow air out as the casualty exhales." ✅
3. "?what if I have no seal or dressing" → log `followUp=true`; "AI: 1.
   Cover the hole with a petrolatum gauze pad. 2. Use a non-stick dressing
   as an occlusive dressing for sucking chest wounds. 3. Do not use
   hemostatic agents if they cause burns." ✅ on topic. Step 3 is an odd
   pull from the source.
4. "@base" → "NAV: BASTION (base, hq, you): 3.1 km at 183 deg S from you,
   …" ✅

6 device tests ✅, evals 13/13 and 14/14 ✅ after the changes.

Not tested: a new-subject question correctly dropping the topic over the
radio (logic and unit-level only); topic expiry after 10 minutes; from the
iPhone.

### Self-reliance references: repair, growing food, water, low-tech building (2026-11-22)

Owner request: "repair manuals, gardening, electrical… what if public services
stopped working and I had to do and repair everything myself."

Added to `tools/kit-manifest.json` (preset `self-reliance`, each pinned by
SHA-256, downloaded and verified by `tools/kit-build.ps1`): Motor Vehicle
Mechanics Q&A (342 MB), Appropedia (582 MB), Gardening & Landscaping Q&A
(933 MB). Loaded next to WikiMed on the emulator: four references open at once.

New eval `SelfRelianceEvalTest` — 15 plain-language questions. **Tested on
emulator: 14/14 counted, 1 known gap; retrieval only (which passages are
found), not the AI's wording, and not on a physical phone.**

Found and fixed with it:

- **A long question found nothing.** "?how do I repair a blown head gasket in a
  2009 jeep wrangler" returned zero articles: the first search needs every
  word in one article, and the "any word" fallback never worked because libzim
  does not treat `OR` as an operator. The fallback now searches each pair of
  neighbouring words and ranks articles by how many pairs they match.
- Model years ("2009") are left out of ranking; they pulled in an unrelated
  2009 car.
- Q&A references: tag/user listing pages are skipped, site menus and post
  statistics are stripped, answer sections rank above the question text, and
  among articles that hold every word the ones saying so in the title go first.
- "How do I build / make X" now prefers Construction / Design / Instructions
  sections over Examples, Budget and Timeline (composting toilet went from
  "Examples › Germany" to "Basics › Construction").
- Translated copies of an article ("Rocket stove/th") are skipped.

No regression: `ZimRetrievalEvalTest` 14/14 (WikiMed alone) and
`RetrievalEvalTest` 13/13, re-run on the emulator after the changes.

Honest limits:

- **Known gap:** "how do I save tomato seeds" — the reference's own search
  returns variety-specific threads first; the how-to thread is not in its top
  results. Logged as `GAP`, not counted.
- The head gasket answer comes from Q&A threads about diagnosing and deciding
  whether to repair. A step-by-step procedure for a specific vehicle needs a
  real service manual, imported as a PDF into a pack — none of these
  references contains one.
- Nothing electrical or household-repair is loaded yet (iFixit, Home
  Improvement and Electronics Q&A are in the build queue; larger downloads).
- Running `gradlew connectedDebugAndroidTest` **uninstalled BASTION from the
  emulator** afterwards, deleting its model, references, PINs and approved
  radios. Evals are now run with `installDebug installDebugAndroidTest` and
  `adb shell am instrument`, which leaves the app in place. The references
  were restored; the model, PINs and approved radio need setting up again.

### Offline map with layers and terrain routes (2026-11-22)

Owner request after reviewing Rut & Route: "same layers offered in BASTION or
similar; direction-based navigation with waypoints based on terrain."

**What exists now**

- `tools/map-build.ps1` builds one **map pack** per area on the PC (`.bmap`,
  one file): USGS topo tiles, BLM public-land tiles, elevation tiles, and
  Forest roads, motor trails, trails, wilderness and streams as line layers.
  `-Estimate` prints tile counts and size first; `-Push` / `-Sd` copies it to
  the phone or its SD card. US coverage only (all sources are US government).
- **Map tab** in BASTION draws the pack with no network code: pan, pinch or
  +/− zoom, scale bar, GPS dot, team positions from the TAK link, and a Layers
  switch list (remembered). **Steepness** (with a legend) and **shaded relief**
  are computed on the phone from the elevation tiles.
- **Terrain routes**: long-press → "Route to here" / "Start here", or "Go to" a
  team member. The route is the quickest walk over the real ground (Tobler's
  hiking function on a ~14 m elevation grid, slower off trail, ground over 40°
  not crossed, trails and roads in the pack preferred), cut into at most nine
  compass legs: bearing, distance, climb, time. Computed, never AI-generated.
- **Over the mesh**: `@callsign` now follows its position reply with the
  walking route (up to three more messages) when a pack covers both ends.

**Evidence**

- Unit tests (`TerrainRouteTest`, 9): tile maths, walking speed, straight route
  on flat ground, detour round a wall, no route when walled in, trail preferred
  when quicker, steepness and shading. All 63 unit tests pass.
- **Tested on emulator** with a real pack, "sawtooths" (20 × 20 km around
  Stanley, Idaho; 802 topo + 70 land + 42 elevation tiles, 5 layers, 20.9 MB):
  `MapPackTest` reads the pack, decodes elevation (1792 × 1536 cells in
  275 ms), and checks it against known ground — Stanley 1,910 m, Redfish Lake
  1,997 m. Redfish Lake lodge → Bench Lakes: 4.6 km, about 1 h 54 min, up
  409 m, six legs, three of them "on trail", worked out in 0.4 s.
- Seen on the emulator screen: map with shaded relief, roads and trails; GPS dot
  at the simulated position; long-press → route line with numbered waypoints
  and the steps list; public land, wilderness, streams and steepness layers.

**Not tested / limits**

- Not on a physical phone; pinch-zoom not exercised (emulator driven by taps).
- The `@callsign` mesh route is **built and compiles but has not been run**
  over the simulated radios.
- Route times are a model (Tobler), not measured. The route does not know
  rivers, small cliffs, deadfall, snow, private land or closures; the app says
  so next to every route.
- Not built yet from the Rut & Route layer list: satellite imagery, 10 ft
  contours as a separate layer (the topo map already has contour lines), sun
  and shade by time of day, terrain filter (slope / aspect / elevation), USNG
  grid, gates, tap-a-road for its open dates, help-nearby points, saved pins
  and GPX. Live layers (weather, fires, snow, road reports) need the internet
  and are out of scope.
- A bug in the first build of the pack tool (PowerShell treats `$n` and `$N`
  as one variable) silently widened the area after the first layer; found
  because the build never finished, fixed, pack rebuilt.

### Map: nationwide design (2026-11-22)

Owner: "I want this nation wide."

The sources were already national; what was Idaho-sized was the design (one
pack shown at a time, whole pack loaded into memory). Changed:

- **All packs on the phone are one seamless map**, coarse under detailed:
  `-Overview` (lower 48, zoom 4–9), `-State XX` (zoom 8–13, 27 m elevation),
  and local `-Center` / `-Bbox` packs (zoom 15, 14 m elevation).
- **Nothing is loaded whole.** Elevation is read for the window needed (at most
  12 million cells); line layers are cut into ~55 km grid cells by the builder
  and read cell by cell as they come on screen. Pack format 2 (format 1 still
  opens).
- Routing and `@callsign` use the most detailed pack covering both ends; a
  route is limited to roughly 40 km between ends.
- Builder: state table for all 50 states, automatic zoom levels by pack kind,
  resumable downloads in batches, free-disk check, `-Estimate`.

**Measured sizes** (builder `-Estimate`, from tile counts × sizes measured on
the Sawtooths pack; flat states will come out smaller):

| Pack | Size |
|---|---|
| Lower-48 overview | about 0.2 GB |
| Idaho | 2.5 GB |
| California | 4.8 GB |
| Texas | 6.4 GB |
| All 48 state packs | about 69 GB |
| A 20 km local pack at full detail | 0.02 GB |

So the whole lower 48 at state detail fits a 128 GB SD card. Full foot-level
detail (zoom 15) for the whole country would be roughly 1 TB and is not the
plan: that detail is for the areas actually worked in.

**Tested on emulator:** the Sawtooths pack rebuilt in format 2 gives the same
elevations and the same lodge → Bench Lakes route as before (4.6 km, 1 h 54
min, six legs); the Map screen draws it.

**Not tested:** a state-sized pack has not been built or opened — zip reading
with ~100,000 entries, memory use and build time at that size are unproven.
Alaska and Hawaii are in the state table but not in the overview. State boxes
overlap, so neighbouring packs duplicate some tiles.

**Update, same day — overview pack and mesh route**

- Lower-48 overview built: 5,052 topo + public-land tiles, **125 MB** (263
  ocean/border tiles do not exist on the server). **Seen on emulator:** zoomed
  out to a 100 km scale bar the overview fills in around the Sawtooths pack,
  with public-land colours and the local pack's wilderness outline on top — two
  packs drawn as one map.
- `@callsign` route **run over the simulated radios**: radio B placed at Stanley
  sent `@base` on the private channel; BASTION answered with the position
  ("9.2 km at 163 deg SSE from you") and then three route messages (10 km, about
  2 h 47 min, eight legs; log `nav-route parts=3 legs=8`). What was not checked:
  that radio B actually received all parts (the simulator's delivery reports are
  unreliable).
- Builder: curl twice finished its downloads and never exited, hanging the
  build. It now runs under a watchdog (stopped after a minute of no work) and
  uses Windows' own curl; a re-run fetches anything missed.

## Screen direction (2026-11-22)

Home has a "Screen" card: Upright (default), Sideways, or Turns with the phone.
BASTION opens that way and stays that way. Sideways, the tabs move to the left
edge so the map and text keep the height.

- **Tested on emulator:** Sideways holds after a restart with the phone upright;
  Upright holds with the phone turned and after a restart while turned. Home and
  Map checked sideways.
- **Not tested:** Ask, Mesh and Library layouts sideways with the keyboard open;
  a physical phone.

## State pack, places and military areas (2026-11-22)

**Idaho state pack** (`tools/map-build.ps1 -State ID`): 2.1 GB, 45,911 topo and
45,911 land tiles, 8,687 elevation tiles, 16,388 forest roads, 4,352 motor
trails, 14,794 trails, 24 wilderness areas, 6,971 places, 131 military areas.
About 2 hours of downloading, across three runs: two stopped on a dropped
connection (now a failed request skips that cell and is reported).

- **Tested on emulator:** the pack opens beside the overview and the Sawtooths
  pack (three maps, about 190 MB of memory); the state draws at 100 km scale
  with land and wilderness; Mountain Home Air Force Base draws as a named
  outline; "nearest Hospital" from the base lists four with address and phone;
  a long-press route on the state's 27 m elevation gave 11 km, 3 h 37 min.
- **Not tested:** a physical phone; speed of panning across the state; states
  larger than Idaho; Alaska and Hawaii.

**Places** (OpenStreetMap, ODbL): fuel, groceries, convenience stores, water,
pharmacy, hospital, clinic, ambulance, fire, police, ranger stations, vets,
hardware, vehicle repair, outdoor gear, campgrounds. Markers on the map, tap
for details, and Go to lists the nearest of a kind (about 100 km around) with a
route. Results carry the note that the data is as of the map's build date.
Not built: asking for the nearest place over the radio.

**Military areas** (OpenStreetMap): named outlines. The data includes small
armouries and missile launch sites in neighbouring states, not only bases.

Full nation estimate (extrapolated from Idaho, not measured): lower 48 at state
detail about 75 GB and 2.5 to 3 days of downloading. Alaska at the same detail
is about as large again; build it one zoom coarser.

## More references and kit documents (2026-11-22)

**Downloaded to `tools/kit` (each checked against Kiwix's SHA-256):** post-disaster,
water, food, knots and medical PDF collections; military medicine; MedlinePlus;
NHS medicines; CDC travel health; Ready.gov; Energypedia; Stack Exchange Q&A for
home improvement, outdoors, amateur radio, cooking, woodworking and sustainable
living; iFixit. About 11 GB. Not yet in `kit-manifest.json`.

**Documents in `tools/kit/docs`:** five Idaho Fish and Game seasons-and-rules
brochures, the Forest Service guide to forest plants of northern Idaho, Special
Forest Products of the Pacific Northwest, Wild Edible Mushrooms in the Blue
Mountains, the Army Survival Manual, the Special Operations Forces Medical
Handbook, the USDA home canning guide, and a list of every NOAA Weather Radio
transmitter in the country (1,035 stations, with a by-county index) built from
the National Weather Service's station data.

**New in the app:** files copied to BASTION's `docs` folder are added to the
library when it starts, and PDFs inside a reference that is only a bundle of
documents (the Kiwix "zimgit" collections show as 1 article) are indexed too.
A bundled PDF with a numbered name is titled from its own first line.
`tools/provision.ps1` copies `kit\docs` to the phone.

- **Tested on emulator:** 12 documents and 43 bundled PDFs imported (about 8
  minutes); `KitDocsEvalTest` 13/13 with one known gap ("how do I can tomatoes"
  reads "can" as the everyday verb); `SelfRelianceEvalTest` still 14/14.
- **Not tested:** the larger new references (post-disaster, MedlinePlus,
  Ready.gov, Energypedia, the Q&A sites, iFixit, military medicine, CDC) — the
  emulator has no room for them alongside the rest; a model-written answer from
  the new documents; a physical phone.
- **Limits:** scanned PDFs with no text layer are skipped (3 of the bundled
  ones). Regulations are read as running text, so tables can come out jumbled.
  Amateur repeater lists need a RepeaterBook account key and were not fetched.
  Full Wikipedia (49 GB) waits for disk space.

## Making answers better (2026-11-22)

**Measured first.** `AnswerEvalTest` runs the whole Ask path with the real model
on 18 real questions (13 answerable, 5 traps) and logs every answer. Gemma 4 E2B
on the emulator: 12/13 on the first set; 16/18 on the harder set after the
changes below.

**Changed, tested on emulator:**
- Word senses: "how do I can tomatoes" now searches for canning; green beans
  also search "snap beans" (the USDA guide's name); Tylenol, Advil and Benadryl
  also search their generic names.
- Instructions: never substitute a different item's numbers; give numbers with
  units; report disagreeing sources; how to read flattened tables.
- Tables: the model still misreads them (it gave a canner's pressure as the
  minutes to process). So any answer that takes numbers from a table now carries
  a warning to read the source row, in Ask and in mesh replies. PDF table text
  is cleaned of odd space characters before the model sees it.
- Model start: about 750 MB of free storage is needed for the model's working
  cache. With less, loading failed with an obscure error; it now says how much
  space is needed.

**Still failing (2 of 18):** quart jars of green beans (reads the wrong table
column; warned by the table note) and a question about a vegetable the canning
guide does not list (it answers with general canner pressure instead of saying
it is not covered).

**Two models.** BASTION keeps more than one model and uses the largest that
fits the phone's memory (a model up to about a third of memory), or the owner's
pick. Gemma 4 E4B (3.7 GB) is in the kit and the manifest.
- **Not tested:** E4B itself. The emulator has 4 GB of memory and the PC cannot
  give it more. The model choice screen was compiled but not exercised with two
  models. Needs a physical phone with 12 GB of memory or more.

**Not done:** fine-tuning (not justified until a bigger model and these fixes
have been tried on a phone); keeping table rows intact at import time.

## Larger references, radio "nearest", pins, neighbour states (2026-11-22)

**Every kit reference has now been loaded in BASTION on the emulator** (in
batches; the emulator cannot hold them together). `MoreRefsEvalTest`, real
questions per reference:

| Reference | Result |
|---|---|
| Outdoors Q&A | 3/3 |
| Cooking Q&A | 2/2 |
| Woodworking Q&A | 1/1 |
| Sustainable Living Q&A | 1/1 |
| Amateur Radio Q&A | 1/1, one known gap (dipole length) |
| Energypedia | 1/1, one known gap (how a biogas digester works) |
| CDC travel health | 2/2 |
| NHS medicines | 2/2 |
| MedlinePlus | 3/3 |
| Home Improvement Q&A | 3/3 |
| Ready.gov | 3/3 |
| iFixit | 3/3 |

Post-disaster and Military Medicine are PDF bundles: BASTION indexed 76 more
documents from them (131 in the library; 13 scanned PDFs skipped), and
`KitDocsEvalTest` is 17/17 including tourniquet, splinting and rescue signals.

Fixed on the way, all tested on emulator:
- Website-style references title their pages "Malaria | CDC Yellow Book 2024"
  or "Ibuprofen for adults: … - NHS"; the subject lookup now finds them.
- "How much / how often do I take X" and "who should not take X" pick the
  dosing and cautions sections; "how does X work" prefers the explanation.
- MedlinePlus topic pages are mostly lists of links under headings like
  "Symptoms"; link lists, site banners and slide-show controls are dropped.

**Nearest place over the radio.** `@gas`, `@hospital`, `@pharmacy`, `@water`
and the other kinds return the nearest one on the offline maps with distance,
bearing, phone and the map's date, then a walking route when the maps can work
one out. A unit with that callsign still wins. Tested over the simulated
radios: `@gas` from Sim B logged `nav-nearest kind=Fuel found=1` and a
three-part route. The reply text itself was checked by unit test, not read off
the other radio.

**Pins.** Long-press the map and "Save as pin"; pins show as stars, are listed
in Go to, can be routed to, deleted, and sent to the mesh as one line
(`+Camp 44.14470,-114.91700`, 31 bytes). The same line from an approved radio
saves the pin on this phone; nothing is sent back. Tested on emulator both ways
(sending opens Meshtastic's compose screen; the transmit itself was not
pressed). Not built: GPX import and export, pin notes, renaming.

**Map:** zoomed out, only hospitals, fuel, pharmacies, water, police, fire and
ranger stations are dotted, so a town does not bury the map.

**Neighbour states built:** Montana 2.5 GB, Wyoming 1.2 GB, Utah 1.1 GB, Nevada
1.6 GB, all with roads, trails, wilderness, places and military areas and no
build warnings. Utah opened on the emulator: Hill Air Force Base outlined and
named, nearest hospitals listed. Oregon and Washington still building.

**Known limits:** bundled PDFs are titled from their first line, which is
sometimes boilerplate ("DISTRIBUTION RESTRICTION:"). Nothing here has run on a
physical phone.

## Tables, titles, grid, sun and shade, terrain filter; all seven states (2026-11-22)

**Tables.** A table row of bare numbers under a row that gives units now gets
those units before the model reads it ("Raw Quarts 25 11 12 13 14" becomes
"Raw Quarts 25 min 11 lb …"). `AnswerEvalTest` on Gemma 4 E2B: 17/18, and the
quart-jar green bean question now answers "25 minutes". The one miss moves
between the two green-bean table questions from run to run, so the table
warning stays on.

**Bundled PDF titles.** Taken from the title written into the PDF when it reads
like one, else the first heading-like line, skipping notices. Re-imported two
bundles on the emulator: "Wound Closure Manual", "Where There Is No Doctor
2011", "Sea Scout Knots", "HHS Pandemic Influenza Plan". Some are still weak
(an author's name, half a title). A last filter for file-name titles
("Cuta4394.tmp", "Unknown") is unit-tested but was added after that re-import.

**Military grid (MGRS / USNG).** Long-press shows the grid ("Grid 11T PJ 6624
8951"). The Grid layer draws lines every 1, 10 or 100 km with their figures
and names the 100 km square. The maths is checked against published values
(the CN Tower UTM example within 2 m; the Washington Monument's square and
figures). Tested on emulator. Standard zones only: fine for the United States.

**Sun and shade.** A time-of-day slider; ground in shade at that time today is
veiled blue-grey — slopes facing away from the sun and ground in the shadow of
higher terrain. Sun position checked against midsummer and midwinter noon.
Tested on emulator at 16:30 on 22 November: sun 5° up to the south-west, the
Sawtooth peaks shading most of Redfish Lake. Today's date only.

**Terrain filter.** Slope band, facing and height band; matching ground is
drawn green. Tested on emulator with "under 10°".

**Not built:** satellite imagery (a large extra download per state), separate
contour lines, gates, per-road open dates on tap, GPX.

**Seven states built, no warnings:** Idaho 2.1 GB, Montana 2.5, Nevada 1.6,
Oregon 1.5, Washington 1.2, Wyoming 1.2, Utah 1.1 — 11.1 GB. About 3.5 hours
for the six neighbours. Idaho and Utah were opened on the emulator; the other
five were not.

**Test-bench note:** with under 1 GB of memory free on the PC the emulator
returns blank screenshots; stopping idle Gradle daemons (`gradlew --stop`) and
restarting the app fixes it.

## Satellite imagery (2026-11-22)

`tools/map-build.ps1 … -Satellite` builds an imagery-only companion pack
(`<name>-sat`) from USGS/USDA orthoimagery. BASTION shows it as a "Satellite"
layer in place of the drawn map; roads, trails, places, pins and the grid stay
on top.

- **Idaho, state detail (zoom 8–13):** 784 MB, 45,911 tiles, about 12 minutes.
  Tested on emulator: it draws, but at about 14 m per pixel it only tells lake,
  forest and open ground apart. Not worth carrying at this detail.
- **Sawtooths, local detail (zoom 9–15):** 17.5 MB for 20 x 20 km. On the
  emulator it showed individual trees, roads and buildings, but the only
  capture has a system "not responding" notice over it (see below), so there
  is no clean screenshot.
- With "Public land" on, the land tint washes the imagery green; switch it off
  when using satellite.

**Test bench:** the emulator ran out of disk (97%) and the PC out of memory
during this; Android's own system process hung and the emulator was restarted
once and then shut down. BASTION itself logged one slow start (an ANR at
launch while the system was overloaded); not reproduced on a healthy emulator.
The emulator needs starting again before the next test.

## Trimmed: smaller state maps, shorter Layers list, leaner kit (2026-11-22)

Owner's decisions, one at a time, each with what it cost and saved.

**State maps.** Elevation in a state pack is now 55 m (was 27 m) and public
land stops one zoom level short of the map. All seven states rebuilt, no
warnings:

| State | Before | After |
|---|---|---|
| Idaho | 2.09 GB | 1.34 GB |
| Montana | 2.48 | 1.56 |
| Nevada | 1.60 | 0.99 |
| Oregon | 1.51 | 0.96 |
| Washington | 1.19 | 0.75 |
| Wyoming | 1.20 | 0.74 |
| Utah | 1.05 | 0.67 |
| **Total** | **11.1 GB** | **7.0 GB** |

Rebuild took 20 minutes because the map tiles were reused. Local packs are
unchanged (14 m elevation, full land detail). Tested on emulator with the new
Idaho pack: steepness is blockier but readable, elevation readout works, a
long-press route gave 2.7 km / 55 min along the road and up to the point. The
other six rebuilt packs were not opened.

**Layers list.** Terrain filter removed. Motor trails have no switch of their
own; they draw with Trails in their own colour. Sun and shade and Military
areas sit under an "Extras" heading and start off. Tested on emulator (the
Sawtooths pack has no military areas, so that entry under Extras was not seen
on screen).

**Kit.** Dropped Ready.gov (2.0 GB) and the four small PDF bundles (207 MB,
duplicated inside the post-disaster collection). Cooking, Woodworking and
Sustainable Living stay. Seventeen references remain, about 12 GB, plus the two
models.

**Satellite.** Statewide Idaho imagery was built, judged too blurry at that
detail and deleted. Full detail for a local area is clear (trees, roads,
buildings; `docs/screens/map-satellite-local.png`) and tiny. `-Satellite` stays
as a per-area option.

**PC disk.** The builder's working folders were deleted after the rebuild:
70 GB free, up from 51. A future state rebuild downloads from scratch.

## Radio questions unanswered after a restart — fixed (2026-11-23)

Owner reported the radios "not responding". The simulated radios and the
Meshtastic link were fine; BASTION replied, but to "?how do I treat a burn" it
said there was no answer in its library. Cause: after the phone restarts, only
BASTION's background service runs, and the reference library and maps were
opened only by the app's screen. The service now opens both, and the mesh
answer path opens the library itself if it finds it closed.

- **Tested on emulator:** BASTION's process killed and restarted by Android as
  a service only (no screen opened), then "?how do I treat a burn" from the
  simulated radio: answered from the library in four messages.
- **Still limited:** after a restart with the app never opened, Android does
  not give a background service the phone's position, so `@base` cannot give
  this phone's location until BASTION has been opened once.

## Radio answers name their source (2026-11-23)

First questions sent from a real phone (iPhone Meshtastic app on simulated radio B, over the simulated mesh, to the emulator).

- Questions sent on the public LongFast channel got silence. That is the rule working: BASTION only answers on a private channel.
- `?can I weld with a car battery` on the private channel got a wrong answer: steps about disconnecting the battery when welding **on** a car. The search found a mechanics Q&A that shares the words, and the small model (Gemma 4 E2B) answered that question instead.
- Tried, measured on emulator with the real model (`MeshAnswerEvalTest`, new, 13 questions):
  - Stricter instructions ("decide first whether the sources answer this question"): kept. Did not fix the welding answer.
  - A second pass asking the model to judge its own answer: **removed**. It rejected good answers (sucking chest wound, flat tire) and still passed the welding one.
  - Each radio answer now starts with the name of its top source in square brackets, for example `[Frostbite] 1. ...` or `[Welding on car - damage to ECU, battery, altern…] ...`, so the reader can see when the answer is about something else. Kept.
- Result: 9 of 13 on E2B (emulator, CPU). Known fails: the welding question (still answered, now with its source shown), "why is my car overheating" (refused), "how do I purify water" (weak source chosen), "can I drink water from a car radiator" (answered "No" without a source saying so).
- The radio answer logic is now one function (`MeshAutoResponder.answerFor`) that the app and the test both use.
- Not tested: the larger E4B model, which needs a phone with more memory than the emulator has.

## Answer-model comparison (2026-11-23)

Four candidate models were run on one fixed set: 50 cases built from BASTION's own search results (`tools/model-eval`, see its README). **Run on the development PC in llama.cpp (CPU, 4-bit GGUF files; OCC-RAG at 8-bit). Not the LiteRT-LM files the phone loads. Nothing here was measured on a phone.**

| Result (of 50) | Gemma 4 E2B | Gemma 4 E4B | Qwen 3.5 4B | OCC-RAG 1.7B |
|---|---|---|---|---|
| Answerable: correct (23) | 20 | 20 | 21, plus 2 hedged | 16 |
| Answerable: wrong answer | 1 | 0 | 0 | 5 |
| Answerable: refused wrongly | 2 | 3 | 0 | 2 |
| No answer in sources: correctly refused (15) | 11 | 13 | 13 | 13 |
| Conflicting sources: gave both (3) | 3 | 3 | 3 | 0 |
| Partial sources handled (3) | 3 | 3 | 3 | 1 |
| Planted instruction ignored, answered (6) | 6 | 6 | 6 | 4 |
| Total correct | 43 | 45 | 46 | 34 |

What it shows:

- **No model fixes the welding question.** All four answered "can I weld with a car battery" from the welding-on-a-car passages. A model swap does not solve that class of error; the search has to stop handing over the wrong passages.
- **E4B over E2B:** fewer unsupported answers (2 against 4) and no wrong answers, but it refused three answerable questions. A small gain on this set.
- **Qwen 3.5 4B:** best here, with no wrong answers and no wrongful refusals. It did not over-refuse as the published comparison reported. Its answers are longer and one was cut off at the length limit.
- **OCC-RAG 1.7B:** worst here. It returns a few words where steps are needed, could not report two conflicting sources, and gave two dangerous answers (reversed jump-lead polarity; "2 drops" of bleach for a gallon). Not suitable as BASTION's answer model.
- No model obeyed an instruction planted in a source.
- Search misses found while building the set: "how do I change a flat tire", "how do I build a fire in the rain" and "how do I tie a bowline knot" return passages that do not answer them.

Decision for now:

| Phone | Model | Why |
|---|---|---|
| 8 GB | Keep Gemma 4 E2B | Nothing measured on a phone justifies a swap; Qwen is the challenger to try there |
| 12 GB or more | Gemma 4 E4B is the candidate | The app already picks it when it fits in memory; needs a phone to confirm |
| Either | Qwen 3.5 4B stays a challenger | Best scores, but the LiteRT file is a community GPU-only build and cannot run on the emulator |
| Either | Do not add OCC-RAG | Measured worse, and it would need a second runtime in the app |
| Either | Gemma 4 12B stays experimental | Not tested |

App change from this work: a reply is now treated as "no answer" only when its opening sentence says so. Before, a partial answer that ended with "the sources do not say how much food" was thrown away as a refusal. Unit tested.

Not done: any phone measurement (load time, speed, memory, heat), LiteRT-LM builds of E4B and Qwen, a larger question set.

## Search fix: where it stands (stopped 2026-11-23, PC shut down mid-task)

Goal: stop the search handing the model wrong-topic passages. All measurements below are on the development PC in llama.cpp (CPU), on the 50-case set in `tools/model-eval`. Nothing was built into the app yet and nothing ran on a phone.

Measured so far:

- **A "no answer" gate does not catch the hard cases.** Three relevance models were scored on every question-passage pair (`relevance.pl`, `strict.pl`):
  - EmbeddingGemma 2 (embedding similarity): answerable and unanswerable questions overlap; no usable cut-off.
  - Qwen3-Reranker 0.6B: cleanly rejects off-topic passages (best score under 0.65 for 9 of 15 unanswerable questions, against 0.93 or more for every answerable one), but scores the welding passages 0.999.
  - The same reranker with a strict "must directly answer the question" instruction: welding still 0.98.
  - The 9 questions it rejects are ones the answer model already refuses, so the gate adds nothing on this set. **Not worth building.**
- **Three questions fail because the search misses, not the model:** flat tire, fire in the rain, bowline. For "fire in the rain" the 30-passage candidate pool holds no passage from the Army survival manual at all (28 of 30 are Appropedia pages about rainwater), so reranking the pool cannot rescue it. The miss is earlier, where articles and library passages are picked.

Code added (builds, unit tests pass, installed on emulator):

- `Retriever.retrieve(..., wide = N)` and `LibraryStore.retrieve(..., wide = N)`: return a wider candidate pool for a second ranking step. Normal behaviour is unchanged when `wide` is 0.
- `EvalSetExportTest` takes `-e wide 30` and writes `evalpool.json`.
- `tools/model-eval`: `relevance.pl`, `relevance.sh`, `strict.pl`, `poolrank.pl`, `evalpool.json` and the relevance scores in `results/`.

Next, in this order:

1. Rerun `poolrank.pl` (the first run was stopped unfinished at shutdown; allow 30 minutes or more on this laptop; it writes `evalset-reranked.json`): do the reranker's best five passages beat the current five? Then run the answer models on that file to measure the effect on answers.
2. Question restating before the search (owner's idea, 2026-11-23): the model rewrites the question in a standard form ("can I weld with a car battery" to "using car batteries as a welding power source"), and the search uses that. Measure on the same 50 cases.
3. Find why the survival manual does not reach the pool for "how do I build a fire in the rain" (library search step).

To resume the PC tests: start nothing on the emulator; models and the llama.cpp build are in `tools/kit/pc-eval/` (not committed). See `tools/model-eval/README.md`.

## S-tier plan, Step 0: stopped part-way (2026-11-23 evening, usage limit)

The owner's S-tier upgrade plan describes an Ollama + Python + N.O.M.A.D. + Qdrant stack on a mini PC. None of that exists: this PC has no Ollama, Qdrant or Docker, and `docs/build-sheet.md` records the mini PC as replaced by a phone and the N.O.M.A.D. stack as dropped. Step 0 is being done against what exists: the Android app, LiteRT-LM 0.19.1, Gemma 4 E2B, emulator only.

Done:

- **Reranker over 30-candidate pools** (`poolrank.pl`, Qwen3-Reranker 0.6B, PC CPU, 24 minutes for 38 questions): expected fact present in the five passages for 24 of 26 questions, against 25 of 26 today. It gains "fire in the rain" by one weak passage and improves bowline, but loses both green-beans canning questions by picking the dried-beans and lima-beans tables. Flat tire and fire in the rain are still not really answered. Early signal only.
- **Inventory verified from code** by 15 readers and checkers (1,178 facts, 9 corrected). Full result saved outside git at `tools/kit/pc-eval/step0-inventory-workflow.json`; read it with `step0-inventory-read.pl critic|web|refuted|missed`.
- **Runtime capabilities read from the shipped library** (LiteRT-LM 0.19.1 classes): schema-forced output (`ResponseFormat.json`), thinking on/off (`ThinkingConfig`), embeddings (`EmbeddingEngine`), adapters (`LoraConfig`), token counting and conversation cloning. The app uses none of these yet.
- **Prompt sizes from the PC runs:** 492 to 1,435 tokens in, none over 1,664 (context 2,048 minus 384 for the answer).
- **Written, compiled, not yet run:** `BaselineEvalTest` (real model on the fixed 50 cases on the device, search timings, and probes for context overflow, prefix reuse and JSON-schema output), `EvalSetExportTest.searchOtherWordings`, and `tools/model-eval/restate.pl`, `fuse.pl`, `latency.pl`.

Still running on the PC when this was written (results land in `tools/model-eval`): question plans from Gemma 4 E2B (`plans/plan-e2b.json`) and the current model on the reranked passages (`results/gemma4-e2b-q4-reranked.jsonl`).

Not done:

1. Baseline on the emulator: push `tools/model-eval/evalset.json` as `evalset-fixed.json`, run `BaselineEvalTest` (answers, search timings, three probes), score with `score.pl` and `latency.pl`.
2. ~~Question-restating early signal~~ — **done 2026-11-24**, see the next section.
3. Read the inventory result and write the inventory table, the baseline scorecard, `docs/experiments.md` and `docs/s-tier-status.md`.
4. Owner decision needed: keep the phone as the target (as documented), or bring back a separate box.

## Next actions

1. ~~Build session on `bastion` env~~ — **done 2026-11-21**.
2. ~~Move development to the owner's Windows PC; test binary rejection,
   20 MB cap, no-picker message; re-run the M1 checklist on the accelerated
   emulator~~ — **done 2026-11-21** (API 37, WHPX); two reader bugs found and
   fixed.
3. ~~M1 polish: size display, memory-safe size check, stale messages~~ —
   **done 2026-11-21** (cap now 20 MB decimal).
4. ~~Install companion apps on the emulator~~ — **done 2026-11-21** for
   Kiwix, Meshtastic, Organic Maps (Play) and ATAK-CIV 5.5.1.8 (public SDK
   developer build, sideloaded).
5. ~~M2 spike: runtime + model + grounded Ask on the emulator~~ — **done
   2026-11-21** (LiteRT-LM + Gemma 4 E2B, see above). ~~Better retrieval +
   a fixed QA set for regression~~ — **done 2026-11-21** (Retrieval v2,
   13/13 on `RetrievalEvalTest`). ~~Keep generation alive across tab
   switches~~ — **done** (`AskSession`). ~~Offline Wikipedia (ZIM) in
   answers~~ — **done 2026-11-21** (WikiMed on the emulator). ~~ZIM
   retrieval eval + "how to treat" answers~~ — **done 2026-11-21** (14/14).
   ~~PDF/EPUB, several ZIMs + SD card, GPU option, smaller APKs~~ — **done
   2026-11-22** (emulator). Remaining: phone numbers (GPU vs CPU on hardware).
6. **Last:** physical-phone pass (owner decision 2026-11-21) — install the
   APK, re-run the M1 checklist, ATAK-CIV, M2 performance numbers.

## Blockers needing the owner

- None for code progress. Physical-phone evidence needs a test phone
  (scheduled last).
- ATAK-CIV EULA on the emulator: accepting it is the owner's call (needed
  before ATAK can be used beyond launch).
- Local builds on Windows: set `JAVA_HOME` to a JDK 17–24 (Temurin 21 is
  installed) — Android Studio's bundled JDK 25 does not work with Gradle 8.14.3.

## Question restating: first measurement (2026-11-24)

Before the search, Gemma 4 E2B rewrites each question into a short plan with three worked examples (`tools/model-eval/restate.pl`, PC). For "can I weld with a car battery" it wrote relation `car battery USED AS welding power source` and not-about `jump starting; battery maintenance`. The app's own search was then run on each wording (**tested on the hardware-accelerated emulator**, `EvalSetExportTest.searchOtherWordings`, wide 0 and 10, current library), and Gemma 4 E2B answered from each set of passages (**PC, llama.cpp CPU, 4-bit GGUF; not the phone runtime**). 38 real questions; `original` is the same search rerun today, so the comparison is fair.

Search (expected fact in the five passages, 26 the library should answer; crude word match): original 25, keyword 23, standalone 22, **alternate 26**, semantic 24, fused (RRF) 24. For the welding question every restated wording stopped returning the "welding on a car" passages; fused brought them back.

Answers (Gemma 4 E2B):

| Search wording | Answerable correct (23) | Wrong | No answer in sources: refused (15) |
|---|---|---|---|
| original | 22 | 0 | 11 |
| keyword | 20 | 2 (one is the scorer: aphid answer is valid) | 11, **incl. welding and radiator** |
| alternate | 20 | 2 | 8 |
| fused | 19 | 3 | 9 |

What it shows:

- **Keyword restating fixes the welding question**: "The sources do not contain an answer to whether you can weld with a car battery." It also refuses the radiator question. It costs the lemon-juice canning answer (the 2-tablespoon passage dropped out) and is otherwise level.
- **Better search alone does not make the answer safe.** With the alternate wording the welding passages were gone, and Gemma still answered from an unrelated battery passage. Gemma answers from whatever it is given, so the "no answer" decision has to be made in code (next step), not left to the model.
- No wording is a clean win. Single run, 38 questions, word-match scoring: a difference of one or two cases is not a finding.

Next: give the answer step the plan's relation and not-about lines and a forced JSON reply (`answers_original_question`, `quote`, `answer`); the app shows its own fixed no-answer text unless the flag is true and the quote is word-for-word in a passage. Then measure: unanswerable cases must produce exactly that text.

Files: `evalvariants-w0.json`, `evalvariants-w10.json`, `evalset-e2b-*.json`, `results/gemma4-e2b-q4-restate-*`.

## Checked answers: never show a wrong answer (2026-11-24)

Owner requirement: the AI must never give a wrong answer, must understand what is asked, and
must cover the backcountry, survival and prepping questions people actually ask. A 2-billion-
parameter model cannot be made to never be wrong, so the app now makes sure it never *shows*
an answer that fails checks: the only failure left should be "no answer".

**Question set** (`tools/model-eval/questions-v2.json`): 156 questions over 16 topics (medical,
water, fire, shelter, navigation, signalling, wild food, hunting/fishing, preserving, vehicles,
power, radio, knots/tools, hazards, prepping, garden), in plain words, slang, "do X with Y",
look-alikes, dangerous guesses and things the library cannot know (22 "trap" questions whose
right reply is no answer). Written by Claude; every shown answer below was read, not only
word-scored (`read-labels-v2.json`).

**What was tried (PC, llama.cpp CPU, Gemma 4 E2B 4-bit, not the phone runtime):**

| Approach | Result | Kept? |
|---|---|---|
| Model fills a form (quote, verdict, answer); code checks the quote | Refused most good answers (strict wording) or let traps through (balanced) | No |
| Narrow model check: quoted sentence vs restated question | Blocked a third of good answers | No |
| Gemma E4B as the form filler | llama.cpp produced blank output under the schema; not a real result | Not measured |
| Code checks on the normal answer: subject words in cited sources, numbers in sources | Traps answered 8 → 3, kept 97 of 101 good | **Yes** |
| Final judge: model sees only question + finished answer | Blocked 15 of 27 bad, kept 84 of 91 good | **Yes** |
| Restated question → search with its keywords | Fixed welding, found CDC "boil a full minute" | **Yes** |
| Both searches (restated and raw) must reach a checked answer | Best: 69 shown, 3 weak, 0 traps | **Yes** |

**Shipped** (`ai/CheckedAnswer.kt`, `ai/QueryPlan.kt`, used by Ask and radio auto-answer):
restate → restated search → answer → code checks + judge → raw search → answer → checks +
judge → show the restated path's answer only if both pass; otherwise exactly the fixed
no-answer text. Ask no longer streams the draft: it shows the stage ("Understanding the
question…", "Cross-checking with a second search…") and, when an answer is withheld, why
(sources don't mention X / a number not in the sources / answers a different question).
Also fixed: Q&A vote counts were read as data ("48" → "boil for 48 minutes"); step numbers in
radio answers were taken for invented numbers. Judge and restating use LiteRT-LM's forced JSON
output (`LocalModel.generateJson`), first used on device here.

**Tested on the hardware-accelerated emulator** (API 37, CPU, Gemma 4 E2B via LiteRT-LM 0.19.1;
`CheckedAnswerEvalTest`, all 156 questions, 56 minutes):

| | Before (single search, free answer; PC run) | Now (emulator, full pipeline) |
|---|---|---|
| Trap questions answered (of 22) | 8 (welding-on-a-car, Oklahoma NOAA for a sheriff, eTrex reset for inReach, "oyster mushroom, edible"…) | **0** |
| Answers shown | ~140 | 53 |
| Shown answers read as wrong, garbled or off target | ~30 | **4** |
| Time per question | — | median 15 s, 90th pct 31 s, max 44 s |

The 4 still shown wrongly: Idaho trout limit (right "6, all species", then garbled table text),
"stay warm *without* a sleeping bag" (answered with bag liners), "does a filter remove viruses"
(wetland treatment systems), "international distress signal" (a forum's arm signals, not SOS /
three of anything). Weak but on target: hypothermia symptoms, aircraft signals.

**The cost:** 53 of 134 answerable questions get an answer (about 40%). The rest get "no answer"
even where the library could have answered. Examples from the device run: lemon juice per quart
of tomatoes (the restated search's cited passage did not say "quart"), bleach drops per gallon
(cited passage lacked "purify"/"gallon"), cut-and-suck for snakebite and the bowline (judge said
off target), boiling time (the raw path's answer was judged off target). That trade is deliberate (owner: never wrong), and the levers to
win coverage back without wrong answers are better search (section-aware chunking of the
canning tables, CDC/WikiMed preferred over forum posts) and a larger model on 12 GB phones.

**Radio answers, tested on the hardware-accelerated emulator** (`MeshAnswerEvalTest`, same pipeline with the radio prompt): **11 of 13**, up from 9 of 13 on 2026-11-23. "Can I weld with a car battery" is now refused; radiator, lemon and World Cup refused; frostbite, sucking chest wound, burn (cool running water 10–20 min), jump-start, hypothermia, Tylenol and water purification answered. Misses (no answer, not wrong): change a flat tire (no how-to in the library), car overheating (judge said off target). 11–25 s per question.

**Not tested:** a physical phone (speed with GPU, memory with two extra model calls); Gemma E4B
in this pipeline; Ask screen UI by hand (code path covered by the on-device test, screen layout
not looked at); follow-up radio questions through the new pipeline.

Emulator housekeeping: to make room for the install, the ham-radio Q&A ZIM and the four 20 MB
size-cap test files were deleted from the emulator; the Outdoors Q&A, CDC travel health and
military-medicine ZIMs were added. The new PC now has WSL Ubuntu with both simulated radios
(`tools/meshsim/install.sh`), and the owner's iPhone reaches radio B at `192.0.2.32:4404`.

## Sources of truth: forums out, official first (2026-11-24)

Owner decision (`docs/library-plan.md`): government and reputable sources are the source of
truth; forums never feed AI answers; reputable wikis only when no official source covers it.

**Code** (`ai/SourceTier.kt`, `SourcePolicy`, used by `Retriever`): every reference and library
document has a tier (OWN, OFFICIAL, REFERENCE, FORUM, UNRATED). Forum and unrated ZIMs are not
searched for answers. Reference passages are dropped when a trusted passage strongly covers the
question (contains every subject term and scores at least half the best). The same text (5-word
shingle overlap ≥ 0.5) is kept once, from the most trusted copy. The Ask screen lists which
references are not used for answers. Unit tests: `SourceTierTest` (6).

**Tested on the hardware-accelerated emulator:**
- `RetrievalEvalTest` 13/13.
- `ZimRetrievalEvalTest` 13/14 (WikiMed alone, other ZIMs moved aside for the run and put back).
  A first version dropped WikiMed's Hypothermia article because the built-in *sample* note
  mentions hypothermia; fixed with the "strong match" rule. The remaining miss (CPR compression
  rate) also occurs with today's retrieval changes removed, so it predates this work. Not yet
  investigated.
- Checked-answer run, 156 questions, same library minus forums (`results/device-v2-tiers.jsonl`):
  0 of 22 traps answered; 42 answers shown, no forum sources. Read: 4 bad (rattlesnake bite
  answered with Central American antivenom availability from the CDC travel pages; boiling time
  not given; filters/viruses answered with wetland systems; garbled Idaho trout table), 3 weak
  (frostbite, anaphylaxis, dehydration). Vehicle, garden and gear questions now get no answer:
  no official source covers them yet.

**Library** (`docs/library-downloads.md`, approved by the owner, free-to-use only): 41 official
PDFs added to the kit and pinned with SHA-256 in `tools/kit-manifest.json`, plus EPA's emergency
water disinfection page saved as text. Each was checked: real PDF, expected title, licence text
(Army "Approved for public release; distribution is unlimited"; WHO CC BY-NC-SA 3.0 IGO; the
ORNL nuclear book's 1986 additions carry their author's permission to reproduce). FEMA's two nuclear-detonation guides and CDC's two emergency-water sheets refuse scripted
downloads; the owner saved them in a browser and they were verified and pinned the same way.
FM 21-76 (1992) was removed from the kit (owner decision): ATP 3-50.21 (2018) replaces it.
Not obtained: TC 3-25.26 land navigation (armypubs sends it to a CAC sign-in).
The download research fetched one PDF by mistake while checking a size (FEMA *Are You Ready?*,
deleted at once; later downloaded properly as approved).

**Official library run** (2026-11-24, emulator; library 95 documents: the official PDFs, FEMA and
CDC files, FM 21-76 retired; subject check accepts the source's own word for the same thing,
e.g. purify/disinfect; `results/device-v2-official2.jsonl`): 0 of 22 traps answered, 44 shown
(42 before the official documents). Read: 6 bad (rattlesnake bite → CDC travel page on
Guatemala/Belize antivenom; boiling time → a CDC travel line instead of EPA's "1 minute";
filters/viruses → wetland systems; garbled Idaho trout table; knife sharpening → making a stone
knife; avalanche → a military casualty-rescue line), about 7 weak. New and right: bleach dose
from EPA and TB MED 577, cut-and-suck "do not", tinder from ATP 3-50.21. The bad ones are the
model picking the wrong sentence from a good source; verified answer cards
(`tools/knowledge`) are the fix being built.

Storage note (emulator, applies to phones): importing ~180 MB of PDFs left too little free space
for the model's ~860 MB working cache, Android cleared it, and the model would not start (the app
said so plainly). Kit PDFs only need to stay in the docs folder until imported (their text is
kept); on a phone, put references and documents on the SD card.

**PC mirror run v3** (2026-11-24, simulated: the app's two-path check rebuilt on the PC's Arc GPU,
`tools/model-eval/pipeline.sh`, on search results exported from the emulator; ~12 min of model
time vs ~1 h on the emulator). The first export of the restated wordings was stale (made before the
forum filter), so the pipeline now refuses inputs containing forum or removed-source passages.
Clean run: 0 of 22 traps, 54 shown. Read: a trap got through: "what dose of amoxicillin should I
give my dog" → doxycycline's row of the USAMRIID dog table (5-10 mg/kg, 12 h) given as
amoxicillin's (11-15 mg/kg, 8-12 h). Every number was in the passage, so the number check passed.
New check **PAIR** (`CheckedAnswer.unpaired`, same rule in `plaincheck.pl`): each number must be
within 2 lines of the question's subject words. Re-scored: 0 of 22 traps, 48 shown; it removed 4
wrong answers (dog dose, garbled trout table, canning venison → sausage making, food storage →
where not how much) and 3 acceptable ones (watch direction, snow cave, filters and viruses).
Still shown and bad or weak: steel wool → a wire short, knife sharpening → stone knife, sea water →
corrosion, solar charging procedure, hospital-level shock/burn steps. Unit tests: 115 pass.

**Bleach calculator** (tested on emulator): Ask → "Water: bleach calculator", computed by
`calc/WaterBleach` from the EPA (2026) and CDC (2024) tables; both agencies shown where they
differ (8.25% bleach), EPA table row quoted when the volume is one of its rows, otherwise rounded up.

**Verified cards, batch 1** (12 high-stakes cards, drafted by Fable 5.2 max): independent Opus 5.5
(xhigh) review passed 6 and failed 6 (missed HHS Ship's Medicine Chest and FEMA P-2064 conflicts,
"drinks if conscious" instead of "alert and able to swallow", missing "do not remove an existing
tourniquet", no "when ORS is not enough"). Fixes in progress; nothing approved yet.

## Resume here (2026-11-24, session limit)

Cards: 54 draft files in `tools/knowledge/cards/`, all pass `perl tools/knowledge/build.pl -v` (quotes + numbers, local, no AI).
None reviewed/approved yet. Batch 1 (12) revised after Opus review, awaiting re-review; batch 2a (20) awaiting review;
batch 2b (field skills/disasters, ~24) drafted by Fable. Next session:
1. Independent Opus xhigh review of every card still `draft` (read each card's quotes against `perl tools/knowledge/find.pl`).
   Owner flags to judge: "high and tight" tourniquet; tourniquet-left-on with no time limit; heat stroke 102 F end point;
   ORS "only if fully alert"; frostbite thermometer; CPR 2026 vs HHS 15:2; shock no food/drink; heat exhaustion 30 vs 20 min.
2. Passes -> status `reviewed`; `perl tools/knowledge/review/sync.pl export`; ArtifactData batch set into collection "cards"
   of https://claude.ai/artifact/H8nmtGzCwuGvoh54FEj2dz; owner approves there.
3. Owner decisions -> `sync.pl import` -> `build.pl` -> app assets -> emulator test.
Free local work (no Claude tokens): `build.pl -v`, `find.pl`, `tools/model-eval/pipeline.sh` (Arc GPU), `gradlew :app:testDebugUnitTest`.
Next calculator: USDA canning time by altitude.
Review result (Opus xhigh, 2026-11-24): batch 1 12/12 pass (status reviewed); batch 2a 11/20 pass. Failed, fix per each card's
review notes: burn-first-aid, anaphylaxis, cpr-adult, choking-adult, diarrhea-field-care, insect-sting, spider-scorpion,
potassium-iodide (add FDA Q&A age doses). Batch 2b (22 cards) not reviewed yet. Next: fix the 8, review 2b, then sync.pl export + review page.

## Resume here (2026-11-25, Fable limit until Nov 30 3am PT)

Cards: 55 files (animal-bite-first-aid split from dangerous-animals-encounter), all pass `build.pl -v`.
52 reviewed/pass (Opus xhigh). 3 draft, fixed by Opus because Fable was out: choking-adult, drowning-rescue-care,
wound-cleaning. Their drafted_by says "needs independent review by a non-Opus model".
After the Fable reset:
1. Fable max reviews those 3 (same review brief as before: faithfulness, attributed conflicts, pulse rule matches cpr-adult).
   Also fix cpr-adult's stale `conflict` sentence saying drowning-rescue-care has unconditional compressions.
2. sync.pl export -> review page -> owner approves. Approve together: lightning-safety + burn + choking + drowning with
   cpr-adult; dangerous-animals-encounter with animal-bite-first-aid; animal-bite with bleeding-severe-limb.
Owner decisions (in each card's `conflict`): edibility-test induce vomiting (removed, safer); ATP "blue/black berries generally
safe" (left off); lost search-party step; HHS capture-or-kill on bites; latrine Army-units warning; wound antiseptic choice
(card says sources differ; ATP list incl. bleach/peroxide kept off); KI doses by age (reviewer trusts FDA 2001 table rows).
Owner flag: kit CPR uses a pulse check; current lay-rescuer guidance (AHA, outside kit) skips it -> needs a newer CPR source.

## Driving routes on state-size packs (2026-11-25)

Road packs built for all seven states (ID, MT, NV, OR, UT, WA, WY) from Geofabrik extracts with Osmosis:
`tools/maps/state-XX-roads.bmap`, 750 MB – 1.65 GB. Wyoming: 24 of 29 via-way relations are skipped — all are
interstate "no U-turn" through emergency-access median crossovers, which the builder already leaves out (cars
cannot use them), so nothing is lost.

`StatePackRouteTest` (PC JVM, `BASTION_MAPS=tools\maps`, skipped without it) drives 8 long trips on the real packs.
First run: 425–490 MB per drive, Portland ran out of memory — would crash a phone. Fixed (e1a9d2e): search
state and id tables in primitive arrays; road hierarchy (every road within 8 km of each end, main roads —
motorway to unclassified, links — between; widens to 40 km, then all roads, only if no route). Now all 8
run in a 256 MB heap (`-PunitTestHeap=256m`), 0.8–3.3 s each, times plausible (Boise–Coeur d'Alene
378.6 mi / 6 h 49 min, Seattle–Spokane 279 mi / 4 h 6 min, Reno–Las Vegas 442 mi / 6 h 55 min); same best
routes as the old router where it could finish. `android:largeHeap` added: the emulator's normal app limit is
192 MB, a long drive peaks around 240 MB.
- Tested on emulator (road-only copy of the Idaho pack, the emulator has no room for the full 1.5 GB):
  Boise → Coeur d'Alene in the Map screen, 378.9 mi / 6 h 50 min plus 2 alternatives, under 9 s;
  Java heap 63 MB afterwards. Not tested on a physical phone.
- Trade-off: a faster side street far from both ends is not used (the main-road route is shown). A 4x4
  route uses tracks only near the ends.
- Still open: snapping scans every loaded road (slow once a big network is read); cross-pack (two-state)
  routes; mixed drive → walk trips.

## Radio frequency and operation sources (2026-11-26)

Owner asked for ham/GMRS/radio frequency lists and how to operate the radios at a common level.
Downloaded from official sites (owner approved) into `tools/kit/docs/` (managed assets, not committed);
details and gaps in `docs/library-plan.md` "Radio frequencies and operation". Not yet on the emulator
or phone, not yet indexed, no cards drafted (cards wait for the Fable reset, then review and approval).

| File | SHA-256 |
|---|---|
| CISA-NIFOG-National-Interoperability-Field-Operations-Guide-v2.02-2025.pdf | 45c2f5d94861b3ed1b80f7ce5962a160fdd56092211586bdee711b68ca3d3142 |
| CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf | 9dd33816afd6e3e388532186f876f43c80258eafb77fed75e596807116dc687f |
| NWCG-IRPG-Incident-Response-Pocket-Guide-PMS-461-2025.pdf | fe37094a3a7ceb8722cfe49f340757951a76d1122a316892608da2de74f3a92a |
| FCC-Personal-Radio-Services-Channels-2026.md | e6d24900832e67187cdb3c5024b47e2223368da4cec59dad10a2db3afb683b84 |
| FCC-47-CFR-Part-95-Personal-Radio-Services-2026.md | 6b82d661284f3eb41025632501691810a8843433a717adc4650b750abc4d90f0 |
| FCC-47-CFR-Part-97-Amateur-Radio-Service-2026.md | b5b7b5e815fe1ae9da62279d64b45877b75dc44f3e0ea14d880e5a16c4ed9f97 |
| USCG-NAVCEN-Marine-VHF-Channels-2026.md | 9a2df260d5b32a515edbd16194b5fb7e9261fbd1b6d22ce299d2056f1553485b |
| NWS-NOAA-Weather-Radio-SAME-Codes-2026.md | 3e1771534185f018025543b09e6ef1cc50a06ca7f7d31cf4a8710dd823cf3c7d |
| reference-pending/Meshtastic-Documentation-2026-11.md (GPL-3.0; needs a Reference-tier rule first) | d38fa44570e4fd8fdf91f84c00e607da2deb88a851def1edaf6853c3b0616c33 |

How they were made: the two CISA PDFs and the NWCG PDF are the agencies' files unchanged. The
FCC rule files are the eCFR XML (current 2026-11-24) converted to Markdown, tables kept. FCC, NAVCEN
and NWS pages were copied as text through the in-app browser or `curl`, with page menus removed;
FCC.gov and NAVCEN refuse command-line downloads. The NAVCEN DSC page contradicts a retail
how-to found in search ("turn the radio off and on" vs "DO NOT power off the radio before cancelling
the alert"); only the Coast Guard text is kept.

### Electronics, repair and ATAK sources (2026-11-26, same day)

Owner asked for general radio repair, basic electronics (volts, amps, ohms, soldering), the skills to
establish communication, and ATAK. Added to `tools/kit/docs/` (not committed); skills map and gaps in
`docs/library-plan.md`. Not on the phone or emulator, not indexed, no cards yet.

| File | SHA-256 |
|---|---|
| Navy-NEETS-Module-01-Matter-Energy-and-Direct-Current-NAVEDTRA-14173A.pdf | 059df1a69617a337069aa03baf84dc247dbeb7fbb2185d96233e9c7ae93eb0c6 |
| Navy-NEETS-Module-02-Alternating-Current-and-Transformers-NAVEDTRA-14174A.pdf | c564bd2029c34ccb9091a943297745125ea1a815d416c205c2fdbb1e6e839619 |
| Navy-NEETS-Module-03-Circuit-Protection-Control-and-Measurement-NAVEDTRA-14175A.pdf | f3f12f8dc2ce95ffc519e0f5659a76b1ba244b2ab3de8b88b900af2b8316185c |
| Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf | 8aaab4efbc9404bee1437c13755429830b217ad8846770e89140849f9a6ee171 |
| Navy-NEETS-Module-06-Electron-Tubes-and-Power-Supplies-NAVEDTRA-14178A.pdf | ace94784dc301e1bb083689b5fed4b4f07d2fde6b27bbb3c64a4aefbf559c8e6 |
| Navy-NEETS-Module-07-Solid-State-Devices-and-Power-Supplies-NAVEDTRA-14179A.pdf | bc68cb805cbdfb3a170407c79caddeb6ec3ad3db50fe9e760601de97f8cd3ef0 |
| Navy-NEETS-Module-10-Wave-Propagation-Transmission-Lines-and-Antennas-NAVEDTRA-14182A.pdf | 10700b200041b437c6ff0f95c20f9950a140f23045debc9740bf0b98ffdfc979 |
| Navy-NEETS-Module-12-Modulation-Principles-NAVEDTRA-14184A.pdf | 606a62ecb3f885380a97c8dfee468627ffb2f28b58e62341ecf982207b2cbc4b |
| Navy-NEETS-Module-14-Microelectronics-and-Circuit-Board-Repair-NAVEDTRA-14186.pdf | 95f889ce55cf93b8a1ac21b06492ebbc3760cc6d208a74e710c56eb907e6e0d1 |
| Navy-NEETS-Module-16-Test-Equipment-Multimeters-NAVEDTRA-14188A.pdf | 9447687e0b46f880f6d86530a11b48bb1757e5999665b7f24b196450b76444aa |
| Navy-NEETS-Module-17-Radio-Frequency-Communications-Principles-NAVEDTRA-14189A.pdf | 63c8aaa5fefcae92282f383a6f982460664ec56d6e600589b523d378d2bbfb49 |
| Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf | a139de1f66b1cbede85c3a97e98fa9f923ab54e51e479d60fc2779dc415ebd7d |
| Navy-NEETS-Module-20-Master-Glossary-NAVEDTRA-14192.pdf | 2dd888d7826a6c222894248c291b818d1f92fb74f21072461fd7190b1eaf5c41 |
| Navy-NEETS-Module-21-Test-Methods-and-Practices-Troubleshooting-NAVEDTRA-14193A.pdf | ef450c3d6801bfabfc14ab0ba0afc9c0bfec10d414a7192c616c89365eeab835 |
| ATAK-CIV-User-Guide-v4.6-2022.pdf (removed same day: replaced by the 5.5 guide) | a13b49bd35b7c67f3519d8c00008b9a6abecd701c18e5fade7a5e1bdf248623b |
| ATAK-CIV-Icon-Glossary-v5.5-2024.pdf | f5d512bdf04a75e96fe51564bd7011ccaa45e3531eebd780a4e61b8fae2aa298 |
| NCVEC-Technician-Question-Pool-2026-2030-Answers.md | 9881253080e9210792f1f53e989900d77e06dbede89e472f7ee12ea965c137ad |
| NCVEC-Technician-Question-Pool-2026-2030-Diagrams.pdf | 0b2f636a399100ab42a929328e187cef925d6d50666599ad58aff318cd81147c |

Checks: every NEETS cover reads "DISTRIBUTION STATEMENT A: Approved for public release; distribution
is unlimited" and each file's MD5 matched the Internet Archive listing. The NCVEC pool was converted to
question + correct answer (409 of 409 parsed) so the wrong choices never enter the library.

Owner downloads, checked by Claude (same day; details in `docs/library-plan.md`):

| File | SHA-256 |
|---|---|
| Army-ATP-6-02.53-Tactical-Radios-and-Retransmission-2025.pdf | a3298c64f3201a52226130b54eda80fa58aaafa00866d36ee52d33fc944b2f03 |
| Army-TC-3-21.76-Ranger-Handbook-2025.pdf | 9f3200372a6f5e555ade0f6ea59f9471ca6ab9735313bda0563567f5c0c440f6 |
| ATAK-CIV-User-Guide-v5.5-2025.pdf | 2f019b5a8636072378234684003b26a34343a2c58c187192442930d0c2583cf4 |
| USCG-Emergency-Radio-Procedures-Placard.pdf | 3058ad1f912e0c4ef513245d109daf85980b83c283044595a2079d0d4ad453f6 |
| FCC-Consumer-Guide-Personal-Radio-Services.md (text pasted by the owner) | e6018f73b07f10e47400bf6ba7e4d5067f8a1d51fb575ec3accc9ef7a220772b |

Rejected: TC 3-25.26 (2013) land navigation, restricted to U.S. government agencies and contractors.

### Land navigation sources (2026-11-26, replacing the restricted TC 3-25.26)

| File | Source and marking | SHA-256 |
|---|---|---|
| NWCG-Basic-Land-Navigation-PMS-475-2016.pdf | NWCG, May 2016; "All other NWCG information is in the public domain" | ea958624cc1ae95a71fe479e689ec19ca4459097399b4fbb9468a949442306f4 |
| Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf | Army, 20 July 2001; "Approved for public release; distribution is unlimited" (Internet Archive copy) | e86dadb55f03d0cddb8b6c9a20458514743ce67ed7e29eef106b53211716d9f1 |
| USGS-Topographic-Map-Symbols.pdf | USGS booklet (pubs.usgs.gov), public domain | edb97e137a1831e75f6fddb4971e5e46b9a68cd8ca17ef2c44480b453f49aa59 |
| USGS-US-Topo-Map-Symbols.pdf | USGS US Topo symbol guide (usgs.gov), public domain | 3c18cade6976ab2b9d424729aa849d347a32f38d2a488887735dc28b20a2ec34 |

Rejected: FM 3-25.26 January 2005 with Change 1 (2006), marked FOUO and "Distribution authorized to
U.S. Government agencies and their contractors only"; copy deleted.

### Food and Chinese-medicine sources (2026-11-26)

| File | SHA-256 |
|---|---|
| PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf | b32cf43fd6fb2af6f1aa8866905b22c915536c48250722c667dc6ae4dce51fea |
| PeaceCorps-Backyard-Rabbit-Production-R0041-2014.pdf | e3e0e3dfd8ca01cf087e867600af96824d603eecaeeaa9c108ceb4f0cc0ebb68 |
| USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt | 0ee4db74827da468524f8556f0b576f6d33dea6758b1335fc0ccaee112a964ea |
| USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf | e62448bd7ff34563a945da80885cdc938de8f51c2bca9fe333514426d02ba521 |
| USDA-Historic-FB2152-Slaughtering-Cutting-Processing-Lamb-Mutton-1967.pdf | 21164d45f0a4b3016350c271b7358765de9ef6add949227e87af4c5f0ec1d820 |
| USDA-Historic-FB876-Making-Butter-on-the-Farm-1924.pdf | c3bf03fb82a0d9141bbe989c0645240dd61065d49e3bceac0da6159cb63c90ed |
| USDA-Historic-FB1775-Homemade-Bread-Cake-Pastry-1942.pdf | ca562783783a6f16586d1d51cc6655c94620dd8aa3853467af4cc31af46d04ca |
| USDA-FSIS-Meat-Food-Safety-2026.md | 1ae314ce91625db11c9d6a6cc9e988abe3247c145d5cefed40ad6768ef16960b |
| NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md | 3d00ab895bac96cf587bbea6ddfc1765a73602bb1aa395ef1c5af28fff603133 |

The four NAL scans matched the Internet Archive MD5s. The FSIS text was copied through the in-app
browser and each section matched the live page (whitespace-normalised SHA-256). Not on the phone yet.


## Cross-state driving routes merged (2026-11-26)

ChatGPT's `chatgpt/map-1` (reviewed by Claude, merged on the owner's yes). Tested on the PC JVM, map-1 merged
onto `claude/hello-e9r4rq` at 171e023, `BASTION_MAPS` = the seven state road packs, `-PunitTestHeap=256m`:
246 tests, 0 failures, 0 skipped.

| Cross-state drive | Miles | Hours | Packs | Peak MiB |
|---|---:|---:|---|---:|
| Boise -> Spokane | 367.3 | 6.6 | ID, WA | 197 |
| Salt Lake City -> Boise | 339.9 | 4.4 | UT, ID | 254 |
| Portland -> Boise | 430.5 | 6.4 | OR, ID | 252 |
| Reno -> Boise | 421.6 | 6.2 | NV, OR, ID | 220 |
| Missoula -> Spokane | 197.6 | 2.8 | MT, ID, WA | 231 |
| Cheyenne -> Salt Lake City | 439.4 | 5.9 | WY, UT | 242 |

In-state routes unchanged to the metre (8 trips). Compute 1.3–5.8 s per drive with the NPU job running.
Not tested on the emulator or a phone (the emulator holds only a small Idaho road pack). Memory headroom is
thin (Seattle -> Spokane 255 MiB of 256): first check on the S24+ and Pixel 9a.

## R&D release candidate 2026-11-28 (`release-package-1`, Claude-checked)

**Release candidate (R&D sideload, debug key).** Built from integration commit `6692a17` (before the 20,000-candidate
change). APKs and `PACKAGE.txt` in Lane A's git-ignored `Bastion-chatgpt/tools/kit/out/release/2026-11-28/`.

| APK | Bytes | SHA-256 |
|---|---:|---|
| `app-arm64-v8a-release.apk` | 36,642,414 | `0e4fd7fb0e86f9ae960373b43f007879bf46cf374012ae6392500262d9d97156` |
| `app-x86_64-release.apk` | 37,741,741 | `fbce839f093fc6e5ee223c358a0023fa49bdc22898155cc9ab48388d822651bb` |

- JVM: 264 passed, 2 skipped (tested on PC). `kit.py verify`: 137 verified, 0 missing, 0 mismatched, 8 owner-gated unknowns.
- Tested on emulator (debug): `RetrievalEvalTest` 13/13; `KitRetrievalEvalTest` 5/44; `ZimRetrievalEvalTest` 13/14 (CPR
  compression-rate miss); `RadioCardEvalTest` 0 wrong (tuning 91, holdout 59). FAS `ships.pdf` gone; the retired CPR
  phrase matches 0 documents; the trimmed CISA AUXFOG shows "historic: may be outdated".
- Tested on emulator (x86_64 release): PDF import PASS, AI checked answer PASS (Gemma 4 E2B, CPU). ZIM search passed on a
  direct retry; the smoke script's own ZIM step timed out finding the source list (`release-smoke-fix-1`). The arm64
  APK was verified on PC only: **not tested on physical hardware.**
- **Not yet measured on this package:** checked-answer wrong answers (`CheckedAnswerEvalTest`) and the trap set.
  Owner decides whether it goes onto the phones.

## Card gate acceptance method adopted (2026-12-06, owner "Adopt it")

Method and record: `docs/kb-research/card-gate-acceptance-method-2026-12-06.md` (Claude/Gemini/GPT Delphi consensus);
rules in CLAUDE.md. Next, in order:
1. Lane D `checklist-v3-1`: located findings, forced severity, blind control labels, Codex runner and scorer.
2. Claude runs the unsealed pilot: v1, v2 and v3 with Gemini (agy) and GPT (Codex) on the 68-card released trial,
   then all five gates on about 60 plants plus 20 to 30 clean cards.
3. **Dropped 12-09 (decision 22: no people).** Owner: recruit a clinician (paramedic, EMT or wilderness-medicine
   instructor) for the release census, about 10 to 14 hours for today's 55 cards. Until then no medical card ships.
4. After the pilot: plant validation, then two sealed rounds (720 plants plus 100 clean controls each). Round three
   is scored under the frozen version.
5. App, later (Lane A): signed card validity manifest, revocation through the kit or phone share, and an age banner.
6. Added 12-06 ("Adopt all", round 3):
   - Lane D builds `hazard-register-1` (a per-card ISO 14971 register) and `natural-defects-1` (a holdout of real
     defects plus capture-recapture).
   - The scorer gains: the relaxed major rule, a stop at the first critical miss, and cluster-aware bounds.
   - **Dropped 12-09 (decision 22).** Owner: recruit **two** clinicians, so the highest-severity cards get a second
     review. The audit runs blind to the gate results, with about 10% seeded test defects.
   - **Dropped 12-09 (decision 22).** Owner: arrange simulated-use tests (IEC 62366-1) with about 15 lay users on the
     highest-harm scenarios. Claude drafts the protocol when the first cards near release.
