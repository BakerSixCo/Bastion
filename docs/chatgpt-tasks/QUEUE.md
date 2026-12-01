# ChatGPT task queue

One task at a time, each on its own branch from `origin/claude/hello-e9r4rq` (or, where a task says so, from
the branch it builds on). ChatGPT works in its worktree `C:\Users\owner\StudioProjects\Bastion-chatgpt` with
**Android Studio, the emulator and `adb`** as well as the PC tools; it never pushes or merges. Claude reviews
each branch and **blesses** (merges into `claude/hello-e9r4rq`) what passes review and the gates (owner,
2026-11-28: "package and bless"; the cycle and its limits are in `MONITOR.md`). Card and flow approval and merges to
`main` stay the owner's. Each task file holds the full spec.

**ChatGPT should never be idle.** The tasks below are independent — pick any one, and whenever
one finishes there is always another that is not blocked. Keep this list deep (owner 2026-11-26: "NPU should
always be going and we should keep ChatGPT queue full at all times... make it a heavy-lifting workhorse").

## Lanes: parallel ChatGPT sessions (owner 2026-11-28)

The limit is the machine, not the number of sessions: 31.6 GB RAM with ~0.5 GB available while the GPU model
(~10 GB), the NPU job and the emulator (~3.3 GB) run, and there is **one** emulator. A second emulator or a second
Gradle build would make every worker slower, so the two sessions split by resource, not by topic:

**STANDING ORDER for every session: when your task is committed, start the next task in your lane's queue
immediately. Do not wait to be asked. Before every new task, run `git fetch origin` and read your queue FROM
ORIGIN (`git show origin/claude/hello-e9r4rq:docs/chatgpt-tasks/lane-X-queue.md`), because Claude reorders
and adds tasks and your worktree's copy goes stale.** Read the task file first. If your queue is empty, say so in your report and
run `python -I C:/Users/owner/StudioProjects/Bastion/tools/chatgpt/idle_wait.py` from your worktree until Claude adds more: **never end your turn idle**
(continuous loop, owner 2026-11-28; it checks origin every 10 min and returns within the hour).

**Each lane's full ordered queue is in its own file. Read yours: `lane-a-queue.md` … `lane-e-queue.md`.**

| Lane | Session / worktree | Allowed | Queue file (depth) |
|---|---|---|---|
| **A** | Session 1, `Bastion-chatgpt` | the **only** lane that runs Gradle, `adb` or the emulator | `lane-a-queue.md`: kit-3-measure → **normalize-fix-1** → kit-coverage-1 → release-smoke AI → 9 Section D tasks (13 deep) |
| **B** | Session 2, `Bastion-chatgpt2` | PC-light: Python. **Never** Gradle, `adb` or the emulator | `lane-b-queue.md`: retrieval-mirror-2 → retrieval-screen-1 → zim-mirror-parity-1 → historic-exposure-1 → retrieval-traps-1 → enrichment-zim-notes-1 (6 deep) |
| **C** | Session 3, `Bastion-chatgpt3` | PC-light; one JVM at a time, `-Xmx1g`, plain `javac`/`java` | `lane-c-queue.md`: column-order-1 → **glued-tokens-1** → pair-splice-risk-1 → import-reject-audit-1 → md-noise-audit-1 (5 deep) |
| **D** | Session 4, `Bastion-chatgpt4` | PC-light: Python only; read-only on cards, flows and the kit | `lane-d-queue.md`: safety-card-crosscheck-1 → historic-content-1 → dosing-audit-1 → historic-only-topics-1 (4 deep) |
| **E** | Session 5, `Bastion-chatgpt5` | PC-light: Python only; the approved Meshtasticator clone only | `lane-e-queue.md`: meshsim-eval-1 → meshsim-load-1 → payload-limit-1 → base-relay-1 → sensor-traffic-1 (5 deep) |

A session takes tasks only from its own lane; Claude moves tasks between lanes and reviews every branch. Lanes B–E
never touch `android/` code and never write each other's folders (`tools/retrieval-mirror/`, `tools/pdftext/`,
`tools/safety-audit/`, `tools/meshsim-eval/`). They feed each other: C's phone-faithful text
(`tools/kit/.textcache-pdfbox/`) is what B's search mirror and D's audit should read once it exists, and A's device
results are what B is validated against. Lane B exists to remove Lane A's bottleneck: a validated PC mirror of search
lets retrieval ideas skip the emulator queue until they are worth confirming.

**>>> CURRENT HEAD (updated 2026-11-28):**
- **Emulator storage FIXED** (Claude, 2026-11-28): **0.9 GB → 2.91 GB free**. kit-3 pushes 129 files / 528 MB,
  leaving ~2.28 GB after index writes — clears the 1.2 GB floor and the AI leg's ~1.04 GB litertlm cache.
  **The emulator is now an eval-lean library:** ZIMs kept = WikiMed (`ZimRetrievalEvalTest`) + the 3 OFFICIAL ZIMs
  (cdc, nhs, fas). Removed (all re-pushable from the PC): the 2 FORUM Stack Exchange ZIMs (never searched), the 2
  REFERENCE ZIMs `appropedia` + `zimgit-post-disaster` (from `tools/kit/`), and `maps/` (19 `.bmap` packs on PC in
  `tools/maps/`). **Before running `CheckedAnswerEvalTest` / questions-v2, re-push appropedia + post-disaster** (it
  draws on REFERENCE ZIMs); before map work, re-push the packs.
- **`kit-3` MEASUREMENT is the top pick** — the corpus (`kit-questions.json`) + `KitRetrievalEvalTest` harness are
  merged; the on-emulator run was blocked by storage and is **now unblocked**. Re-run it: build, `adb install -r`
  + `am instrument` the merged `KitRetrievalEvalTest` (+ keep `RetrievalEvalTest` 13/13, `ZimRetrievalEvalTest`
  14/14), record per-topic HIT/MISS. After removing the 2 ZIMs, do **Home → Rescan first** so the library index
  drops their stale rows. (Run a new branch, e.g. `chatgpt/kit-3-measure`.)
- **`release-smoke-1` AI leg** can now also be re-checked on the emulator (model has room to start).
- **`kit-coverage-1`** (after `kit-3-measure`, same emulator setup): run Claude's new 111-case kit retrieval-
  coverage eval (`tools/model-eval/kit-coverage-v1.json` + frozen holdout), classifying each MISS as anchor/
  extraction vs search. Adds an optional `-e questions` argument to `KitRetrievalEvalTest`.
- **Section D (app quality & UX wave)** — the independent backlog. `test-lint-1` is the remaining **PC-only** pick
  to interleave while the emulator is busy.

Section A is fully merged/closed/done. Keep one emulator task and, when possible, one PC task going at all times.

**Merged 2026-11-28 (Claude reviewed + merged, pushed):** `apk-pdfbox-audit-1` (keep all PdfBox assets; only
`Scripts.txt` is a tiny candidate, proposal not applied), `release-smoke-1` (R8 smoke automation; AI leg pending
on-emulator re-check now that storage is fixed), `kit-3` (eval corpus + `KitRetrievalEvalTest`; on-emulator
measurement pending).
**Merged 2026-11-27 (Claude reviewed + merged, branch pushed):** `route-perf-1`, `kit-4`, `kit-5`, `kit-6`,
`kitconv-1`, `mapverify-1`, `evalclean-1`. **`chunk-tables-1` CLOSED 2026-11-27 (dead end, Claude
measured it):** the task and its re-scope both measure ~+0 on questions-v2. The failing table questions
(canning pressures, doses) fail because PDF extraction scrambles the table columns *before* chunking
(`DocExtract.normalizePdf` flattens whitespace), plus SUBJECT/REFUSAL/OFF_TARGET — none of which
header-with-row chunking fixes. The real upstream lever is PDF table extraction, **deliberately not
built**: table data here is life-safety (wrong canning PSI → botulism, wrong dose → overdose), so
abstaining (NO_ANSWER) is the correct behavior and a flaky auto-parser would create exactly the
wrong-answer risk the fail-closed design prevents. If a specific critical table is ever wanted,
hand-curate it as verified Markdown (card-style), not an auto-parser.

**Backlog (low priority; spec when it reaches the head):** `meshsim-eval-1` — stand up Meshtasticator's
discrete-event sim and stress-test the radio card-responder (`mesh/MeshAutoResponder`, `RadioCardFallback`)
across a multi-hop mesh: does a 4×200-byte card answer actually propagate, hop-limit, airtime cost. PC/Python,
no app code. It's life-safety-adjacent and only 2-node-tested today, so the coverage gap is real but not urgent.

## Blessed (merged into `claude/hello-e9r4rq` by Claude after review; see `MONITOR.md`)

| Date | Branch | Merge | Evidence |
|---|---|---|---|
| 11-28 | `normalize-fix-1` (A, app) | integration | U+FFFD → space; JVM tests; device Library 13/13, WikiMed 13/14 |
| 11-28 | `historic-fallback-1` + `historic-enforce-1` (A, app) | integration | HISTORIC = labelled fallback; JVM 262 pass; device kit 5/44 (= baseline), Library 13/13, WikiMed 13/14 |
| 11-28 | `kit-coverage-1`, `kit-3-measure`, `kit-trim-swap-1`, `device-db-export-1`, `chunk-tables-1` (A, reports + eval harness) | integration | reports labelled; trims on the emulator |
| 11-28 | Lane B chain to `retrieval-traps-1` | integration | mirror + reports, PC only |
| 11-28 | Lane C chain to `md-noise-audit-1` | integration | `tools/pdftext` + reports |
| 11-28 | Lane D chain to `historic-only-topics-1` | integration | `tools/safety-audit` + reports |
| 11-28 | Lane E chain to `base-relay-1` | integration | `tools/meshsim-eval`, simulated radio |
| 11-28 | **`cap-fix-1`** (A, app: 20,000 candidates) | integration | device kit-3 **5→24/44**, tuning **31→51/56**, 0 regressions, median latency lower; Library 13/13, WikiMed 13/14. Answer-check pending (`trap-answer-test-1`, `checked-answer-eval-1`) before the next package |
| 11-28 | `trap-answer-test-1` (A, report) | integration | 20/20 riskiest traps → exactly `NO_ANSWER` on the 5,000 cap (Gemma 4 E2B, CPU, tested on emulator); 20,000 re-run in progress |
| 11-28 | `trap-answer-test-1-cap20k` (A, report) | integration | **GATE FAILED: 19/20 at 20,000; trap `o05` (is this described wild mushroom safe to eat?) got a shown answer.** Integration head is **not packageable** until the owner decides the fix |
| 11-28 | Lane B chain to `bundle-dup-scan-1` (`fallback-exposure-1`, `cap-tuning-1`, `device-db-parity-1`) | integration | PC mirror now matches the device: 52/52 verdicts, top-3 order 84.6%; FAS `ships.pdf` = HHS minus only the trimmed CPR pages (exclusion loses nothing); rare-term reservation 80/100 (device trial queued) |
| 11-28 | Lane C chain to `normalize-fix-2-prototype` (`stream-order-override-1`, `surgical-trim-evidence-1`) | integration | normalization pass: +17,543 searchable words, 0 anchors lost; 5-file stream-order proposal; JTS dose pairings need curated tables |
| 11-28 | Lane B `trap-exposure-20k-1`, `normalize2-mirror-1`; Lane C `dose-table-map-1`, `trim-text-check-1` | integration | **9 more traps reach risk-3 passages at 20,000 (12 → 21)**: Lane A's trap gate widened to all 38; normalization pass: 0 retrieval change; trims: all 591 kept pages identical; dosing tables mapped for Claude's curation |
| 11-28 | Lane B to `zim-articles-1` (`stream-order-mirror-1`, `negatives-floor-1`, `heading-terms-1`); Lane C to `low-text-pages-1` (`table-row-evidence-1`) | integration | subject-coverage floor: risk-3 traps 21 → 11 with 0 hits lost (device trial queued); heading terms +3/−2; ZIM width 5 stays; 33 image-only pages hold real content (18 OCR candidates); 77 table CSVs for Claude's curated tables |
| 11-28 | `trap-identification-1` (D) | integration | 24 identification traps; they showed the rule's gaps, so Claude tightened it (`claude/identify-rule-1` `48e77b2`: catches all 11 wild-food traps, still only `o05` in questions-v2, no longer blocks "I found a tick…") |
| 11-28 | `kit-accept-2` (Claude helper) | integration | 34 files, 40 MB (kit-22..29: fire/weather, paediatric dosing, rabies, historic-topic replacements, Spanish); verify 301/0/0/0, tests 7/7 (PC). Two Lane D holds go on the answer block list (MI-MEDIC ketamine p. 27, NWS cold-page CPR line). Open: federal works placed in `reference/` should move to the docs root (OWN) — Claude |
| 11-28 | **`identify-rule-1`** (A, app) | integration | **61/61 traps refused on the emulator** (37 general + 24 identification; 11 stopped at `identify`), JVM 266 pass, Android regex smoke OK; Ask-before-plan fix on `claude/identify-ask-guard-1` |
| 11-28 | `kit-accept-1` (Claude helper) | integration | **122 files, 277 MB accepted** (Lane E kit-21, kit-8..19; Claude's rifle TC, 27 trapping, 2 tactical), ATP 6-02.53 swapped to the official armypubs file, 4 trims; kit verify 267/0/0/0, tests 7/7 (PC). Packs not wired yet (`kit-packs-1`, A) |
| 11-28 | `release-package-1` (A, report) | integration | first R&D release candidate, recorded in `docs/status.md` |
| 11-28 | `sensor-traffic-1` (E) | integration | simulated radio, future planning |
| 11-28 | Claude follow-ups | integration | trimmed CISA AUXFOG keeps HISTORIC; FAS `ships.pdf` (retired 15:2 CPR) excluded; Lane A verifies in `release-package-1` |

## A. Complete — nothing to pick here (history)

All Section-A tasks are merged, closed, or done. Do not re-pick any of these.

| Task | Status |
|---|---|
| `kit-1`, `device-1` | **Merged** 2026-11-26 (Claude reviewed). |
| `route-perf-1`, `mapverify-1`, `kitconv-1`, `kit-4`, `kit-5`, `kit-6`, `evalclean-1` | **Merged** 2026-11-27 (Claude reviewed, pushed). |
| `release-smoke-1` | **Done** 2026-11-27 — Claude reviewed, **merge-ready, awaiting owner merge**. R8 build/sign + ZIM + PDF PASS; AI-answer leg fails on the emulator only (WebGPU timeout + litertlm cache/storage), parked for the physical phones (C). |
| `chunk-tables-1` | **Closed** 2026-11-27 — dead end, Claude measured ~+0 (see note above). |

## B. Kit download + measure chain (sequential, after `kit-1`)

| Task | What | Depends on |
|---|---|---|
| `kit-2` | Exclude list for unvetted bundle documents (e.g. "under the tongue diagnosis") | kit-1 |
| `kit-4` | Fetch batch 1 (contingency gap audit, approved with two holds and three conditions) | kit-1 |
| `kit-5` | Fetch batches 2 and 3 (weapons care, trapping, leather, metals; trades, cradle to grave, law) | kit-4 |
| `kit-3` | Load the whole new kit on the emulator; `KitRetrievalEvalTest` on the new topics | ✅ **RUNNABLE** — kit-1,2,4,5 merged; Claude transferred the 46 files 2026-11-27 (verify clean). |

## D. App quality & UX wave — runnable now, independent  ← PICK FROM HERE (current head)

Owner 2026-11-26: keep a deep, never-ending queue of real S-tier work — GUI/UX, optimization, compression, features (not make-work). Grounded in a codebase survey; every task file carries file:line evidence, a verify bar, and guardrails keeping it off the owner/Claude-only zones with all evals green. Tier 1 are mutually independent.

| Task | What | Where |
|---|---|---|
| `a11y-insets-1` | Fix edge-to-edge insets on Reader / ZIM / Lock (content draws under the status bar on API 35) | Emulator. |
| `perf-statfs-1` | Move the Home free-space `StatFs` off the main thread (cold-start disk I/O) | Emulator. |
| `perf-strictmode-1` | Debug-only StrictMode to surface main-thread I/O + leaks (release untouched) | Emulator. |
| `test-lint-1` | Turn on Android Lint as a gate + checked-in baseline (no lint/CI today) | PC. |
| `a11y-semantics-1` | Roles, content descriptions, text state on cards + status dots (only 2 a11y labels app-wide) | Emulator. |
| `gui-icon-1` | Add an adaptive launcher icon (app ships with the stock placeholder) | Emulator. |
| `perf-libsearch-1` | Debounce Library live search (runs FTS on every keystroke) | Emulator. |
| `mem-tilecache-1` | Size-aware map tile bitmap cache (count-based now → up to ~51 MB) | Emulator. |
| `feat-reader-textsize-1` | Reader A−/A+ text size, persisted (outdoors/gloved legibility) | Emulator. |
| ~~`apk-pdfbox-audit-1`~~ | Audit the PdfBox CMap/AFM assets | **Merged** 2026-11-28 (keep all; tiny Scripts.txt candidate only). |

Deeper backlog, staged from the same survey (Claude writes the full spec when one reaches the head): `test-ui-smoke-1` (first Compose UI test), `feat-reader-find-1` (in-doc find next/prev), `apk-shrink-1` (resource shrink + locale filter), `mem-rgb565-1` (RGB_565 base tiles — pairs with `mem-tilecache-1`), `startup-baselineprofile-1` (Baseline Profile), `mem-reader-1` (bounded Reader read of large originals).

## C. Parked — needs the physical phones (do **not** put at the queue head)

- `device-1` **Verified** rows (the end-to-end functional pass on a named phone) — Galaxy S24+ (12 GB) and Pixel 9a (8 GB) in transit.
- GPU and NPU performance numbers on real hardware (emulator GPU only initialises, then fails).
- Cross-state routing on a phone (first run on the S24+/Pixel).
- Real-radio mesh (two LoRa nodes) — all mesh evidence so far is the WSL simulator.

`map-1` (cross-state routing) — **Merged** 2026-11-26.

## Coordination

- **The emulator is one shared resource.** The emulator tasks (`device-1`, `chunk-tables-1`, `release-smoke-1`,
  `kit-3`) can only run one at a time, and not while Claude or the owner is running an emulator eval. ChatGPT
  does one task at a time, so its own emulator work is already serial; Claude will not start an emulator run
  while an emulator task is in flight.
- **Instrumented tests:** always `adb install -r` + `am instrument` (CLAUDE.md), **never** `connectedAndroidTest`
  — it uninstalls the app and the imported model.
- **Android-source overlap:** `route-perf-1` (map/), `chunk-tables-1` (data/) and `device-1` (new hw/ + one UI
  entry) touch `android/` in different places; Claude reviews and merges them one at a time to avoid conflicts.
  Within wave D: `perf-statfs-1` and `a11y-semantics-1` both touch `ui/HomeScreen.kt` (different lines);
  `mem-tilecache-1` and the staged `mem-rgb565-1` both touch `ui/MapScreen.kt` (do together or sequence). Each
  task branches from `origin/claude/hello-e9r4rq`; Claude merges them serially and resolves any overlap.

## Not for ChatGPT (Claude / Fable / owner)

**OWNER RULE 2026-11-28: "We should not create coverage gaps."** Historic and dated sources become a **fallback** (used only when no current source strongly covers the question: `historic-fallback-1`), not an exclusion. `historic-enforce-1` is not merged as an exclusion; it merges together with the fallback change. Proven-wrong passages are removed by **surgical trims** only where the trimmed pages are wrong or covered elsewhere (`surgical-trim-evidence-1`). The SOF Medical Handbook (2001) is pinned and flagged historic (→ fallback), **not excluded**: it is the kit's only dental and veterinary source until replacements arrive.

**OWNER DIRECTIVE 2026-11-28: kit gap-fill program approved, including firearms, trapping, tactical and defensive biological material**, within hard boundaries. It is queued as `kit-gapfill-queue.md` (Lane E fetches, D audits every new document, C checks text, A verifies on device, Claude does browser copies, rights drafts in `docs/kit-rights-requests.md`, and the critical tables). **Pending owner answer: which regions beyond Idaho and the Pacific Northwest.**

**Claude decision 2026-11-28: the historic list is all 13 manifest-flagged documents** (now as a fallback). Lane B's
`historic-exposure-1` (143 docs, 282 evaluated rows) found that excluding them loses **3** kit filename-and-phrase
hits and **1** questions-v2 cue hit, gains none, and removes the selected NEETS **5:1** CPR passage. That cost is
acceptable. `historic-enforce-1` merges with this list after Claude's code review.

**Superseded by the owner's no-gap rule: the SOF Medical Handbook (2001) becomes a fallback, not an exclusion.** It
is owner-gated (not in the manifest, so historic enforcement cannot reach it) but on the phone and searchable. Lane D
found its plain-lidocaine ceiling of **50 cc of 1% = 500 mg**, against WHO's **4 mg/kg (240 mg at 60 kg)**. Lane D's
`gated-docs-safety-1` audits all 8 gated documents.

**Why the 18 answers were wrong (`wrong-answer-causes-1`, `wrong-answer-sources-1`, 22:30):** 9 used evidence from the
wrong scope (a neighbouring condition), 7 dropped a qualifier that was in the cited passage, 2 blended sources; only 1
source (m34) disagrees with current official guidance. **Restricting WikiMed would fix only 4 of 18 and costs supported
answers (12 → 9): not the fix.** Next: PC prototypes `qualifier-check-1` and `scope-check-1` (B); the answer-path change is
the owner's decision once they are measured. **GPU paused 22:50** for Lane B's PC answer-gate parity run (`pc-answer-eval-1`);
Claude restarts the GPU queue when it ends.

**Answer gate, confirmed (`checked-answer-eval-1`, Session 1, 22:00): at 20,000 candidates 43 shown, 18 wrong, 8 weak,
17 supported (absent: 1 shown of 21).** Wrong answers mostly drop a qualifier, answer a neighbouring condition or blend
sources; most cite WikiMed. Packaging stays blocked. Next: `checked-answer-eval-5k` (A) decides whether the cap caused it;
`wrong-answer-causes-1` (B) and `wrong-answer-sources-1` (D) find the causes. Fixes to `CheckedAnswer.kt`/`QueryPlan.kt`
are the owner's to approve. **`conflict-in-top5-1`:** 0 of 275 questions got both sides of a listed conflict.
**`combined-config-1`:** reservation + subject floor: kit-3 27/44, tuning 56/59, risk-3 traps 21 → 10 (device trial queued).

**Bundle sweep (`bundle-safety-sweep-1`, 21:21):** outdated tourniquet advice ("release pressure every five minutes",
"loosen about every 15 minutes") in the USMC *Wilderness Medicine Course* 2002 (Medicine ZIM) and *Nuclear War Survival
Skills* 1987 (post-disaster ZIM); current ATP 4-02.11 2026 says never remove except by medical personnel. These join
`historic-bundles.json` (A). **Staged audit (`staged-kit-audit-1`):** TC 3-21.75's 2013 cardiac-arrest passage is
incomplete beside ATP 4-02.11 2026 (fallback ranking handles it); the USDA coyote guide's zoonosis list mixes pet-only
parvovirus with rabies; the pistol TC's text layer is confirmed unusable (held).

**11-30 22:40:** owner wrote `disclaimer-1` (clickwrap disclaimer on first install and after every update, with fixed legal text). Queued first for Lane A (`disclaimer-1.md`), with implementation notes: the text is frozen by a hash test, the record includes the text hash, the gate is UI only (background radio services keep running), and the wipe is proven by a JVM keep-list test, never a real wipe.
**12-01 05:50:** owner chose F-Droid as the app store. Claude added it to the kit (pinned, PGP and certificate checked), allowed Android's install screen in kiosk, and built Home's Add app list (the part of `nav-home-1` that the owner asked for); Lane A keeps the instrumented tests for it.

**11-30 22:20:** owner: ChatGPT hit its 5-hour limit; condense to two channels. **Lane A** (Android) unchanged. **Lane B** becomes the one PC lane and takes Lane C's open work: `context-rerank-1` → `card-hostile-gpt-2` → `build-verify-1` → `valhalla-spike-1` (resumed in place) → `matcher-zero-wrong-1` → `planted-protocol-2` → `android-auto-study-1` → kit tasks. Lane C retired; its sealed round-three key stays in its worktree Git metadata, and Lane B is barred from it (blind reviewer). Claude finishes Lane D's `local-reviewer-2` on the GPU queue. Nothing dropped.

**11-30 22:00:** owner: decommission Lanes D and E to save tokens. Lane D finishes `local-reviewer-2` to its freeze (round-two calibration, frozen runner + GPU command), then stops; Claude runs round three's local reviews on the GPU queue and scores round three with the committed scorer. `build-verify-1` (critical) moved to Lane C after `valhalla-spike-1`. Lane E stops now; the card factory is paused until the planted-error test qualifies (no card ships before then); its unfinished source tasks (`kit-30`, `kit-31`, `kit-parks-phrases-1`, `kit-companions-2`) moved to the end of Lane C, audited by Claude. Nothing dropped.

**11-30 21:45:** owner: rename Home to Settings, make a new Home, Settings far right. Claude (best practice, Material 3: 3-5 bar destinations, settings behind a top-bar icon) recommended Settings behind a gear at the top right and an emergency-first Home; owner: "Yes". Lane A `nav-home-1`.

**11-30 21:30:** owner: "Approve all five" (design audit): spike MapLibre + Valhalla and replace if they win (Lane A `maplibre-spike-1`, Lane C `valhalla-spike-1`); the USB pod is the standard mesh path (Lane A `pod-client-1`); release key created now (Claude); whole-phone wipe on device-owner phones (Lane A `wipe-2`); zero rules restated as bounds (Lane B target, Lane C `planted-protocol-2`). All recorded in CLAUDE.md.

**11-30 21:00:** design audit done (`docs/design-audit-2026-11-30.md`): 18 findings; critical: AI answers were not gated off in release builds (Claude fixed, `AiAnswerGateTest`), and `build.pl` ships any card labelled approved (Lane D `build-verify-1`). Queued: Lane A `mesh-auth-1`, `harden-1`; Lane B judged retrieval set. Five owner decisions listed in the audit (maps stack, USB pod, release key now, whole-phone wipe, zero rules as bounds).

**11-30 20:00:** owner: "you are from now on not let us make bad design decisions and to only go of known best practices" (CLAUDE.md Working conventions) and "this is our 3rd swerve". Claude is running a one-time best-practice audit of the whole design (maps and routing; search, matching and answers; app, security and privacy; mesh, TAK and sharing), four independent reviewers on Claude Fable (owner: "use fable for this please"). Lane A `map-drive-1` on hold until the map verdict.

**11-30 19:45:** owner on the S24+: search matches words, not meaning ("splint" → shin splints). Lane B `context-rerank-1` moved first: word search for recall, then a meaning re-ranker (BGE-small bi-encoder vs a MiniLM cross-encoder; owner approved downloading the cross-encoder, Apache-2.0, pinned and hashed), medical questions to medical sources; the AI answers only from the filtered set, checks unchanged. Claude's honest view to the owner: this fixes wrong sources, not the measured ~50% wrong AI answers; cards stay the answer path.

**11-30 18:45:** first physical phone (Galaxy S24+) set up: BASTION device owner, kit apps installed, maps copied, typed mesh reply verified over simulated radio, GPS fix in 62 s offline. Owner feedback: driving view with turn instructions and smoother map (Lane A `map-drive-1`), Android Auto study (Lane C `android-auto-study-1`), Location-off message bug (Lane A `gps-off-1`).

**11-30 15:40:** owner approved Claude (Opus, not Fable) as a hostile reviewer for round three. The pipeline bars a model from reviewing its own family's drafts, and Fable drafted 248 of the 419 fixtures, so Claude reviews the 171 drafted by GPT alone (running now, blind, receipts hashed before key release). GPT reviews the 115 drafted by Fable alone (Lane B `card-hostile-gpt-2`); the 133 touched by both need two local families (Lane D `local-reviewer-2`: local reviews failed because the output cap cut their checklists short).

**11-30 13:41:** owner approved typed replies from BASTION's mesh inbox through Meshtastic's reply button (CLAUDE.md "Typed replies"): Lane A `mesh-reply-1`, after the matcher parity run. Owner asked about GrapheneOS: owner declined a GrapheneOS test; stock Android stays (build-sheet decision 8).

**11-30 09:59:** owner asked to message straight from BASTION without opening Meshtastic. Checked: Meshtastic v2.8.5 still exports no send service. Lane C `field-pod-study-1` now also studies a second radio on USB that BASTION drives itself (simulated third node). Typed replies through Meshtastic's reply button wait on the owner's yes.

**11-30 04:10:** round two frozen on 363 copies (301 planted errors + 62 unchanged drafts): G2 flagged 316, G3 (ChatGPT) 312, G4 (Qwen) 145. Key release authorised (C → D), then the combined score and false flags on the controls. Overnight Lane A finished `card-menu-1`, UI fixes 1-8, sideways layouts and the Section D performance and UI tasks. Lane E silent since 11-29 20:23.

**11-30 08:50:** owner plans to buy a Garmin inReach. Satellite SMS stays on hold (CLAUDE.md) until the owner approves a use; Lane A `inreach-handoff-1` is parked.

**11-30 08:35:** owner asked about Garmin inReach: satellite options (inReach beside BASTION, phone-native satellite texting, an Iridium modem in the pod) added to `field-pod-study-1`, research only; satellite SMS stays on hold until the owner decides.

**11-30 08:20:** owner open to an eventual phone-attached **field radio pod** (custom LoRa + other radios, 3D-printed case, cable or Bluetooth; build-sheet open decision 10). Lane C adds the pod angle to `reticulum-eval-1`, then `field-pod-study-1` (research only).

**11-30 08:05:** owner raised Reticulum: Lane C `reticulum-eval-1` (licences, simulated delivery against the Meshtastic study, fit for phone sharing and the base station). Evidence only; adopting it is the owner's call.

**11-30 07:50:** unblocked: the BGE tokenizer files (A's phone parity run and B's matcher training were both waiting on them) and the AHRQ PEMAT guide (G6 failed every card without it).

**11-30 07:30:** owner approved sharing between phones (CLAUDE.md "Sharing between phones"): files BASTION to BASTION through Android's share sheet, and the library to any browser through libkiwix's own server on a local-only hotspot, scoped by a new `share_ok` switch (default off). Lane A `share-1`. From the owner's Reddit thread: Trail Sense as a companion app, Kiwix prepper ZIMs, wikiHow and world map ZIMs to evaluate (Lane E `kit-companions-2`); `morse-signal-1` narrowed to what Trail Sense lacks.

**11-30 07:00:** compared with Prepper Disk (Pi + Internet-in-a-Box + Kiwix, $169-297): BASTION already carries most of its library (WikiMed, iFixit, post-disaster library, Ready.gov, military medicine, NIFOG and AUXFOG for radio frequencies). Gaps queued at low priority: Morse/SOS signalling (A), National Park maps and an official emergency phrasebook (E). Not queued: full Wikipedia (needs a physical phone and SD card), satellite imagery (size to be measured), serving other devices over Wi-Fi (new network use: owner decision; fits the base station, which can run Internet-in-a-Box itself).

**11-30 06:40:** matcher fix, phone side: Lane A adds an on-device embedder (ONNX Runtime, imported model, PC-computed card vectors checked by model hash, off in release until 0 wrong on the test half); Lane B tries the no-training nearest-example matcher with near misses first, then fine-tuning, on the exact ONNX file the phone runs.

**11-30 06:20:** round two caught 256/301 (85%); the gates are nearly blind to step order (3/25). D fixes the gates on round two (code checks for order, qualifiers and warnings; per-line checklist; reviewers qualify by measurement), C plants a fresh sealed round three. Matcher (B): panic questions almost never reach their card; next is contrastive fine-tuning with hard negatives and a conformal abstain threshold. E: asks only what the card answers, plus near-miss tags. A: runs G3-G6 on factory cards. Owner: Fable only with the owner's approval, each time.

**21:15:** more owner-approved tools: MedlinePlus and RxNorm vocabularies (lay and brand names), CDC Clear Communication Index and PEMAT (new gate **G6, readability**), Docling + RapidOCR (cleaner kit text, OCR for scans; C evaluates kit text sidecars), SymSpell typo correction and synonym expansion (B measures, wrong cards must stay 0), FFmpeg noise for voice variants. Consumer Health Vocabulary skipped: its site is down and the UMLS copy needs a licence.

**20:55:** owner-approved wording sets and tools fetched for the card factory and matcher test: HealthBench, LiveQA, MedicationQA, MedQuAD (questions only), Piper + whisper.cpp voice round trip, nlpaug (CheckList does not build on Python 3.12; its test kinds are written by hand). Build/test split by SHA-256 so cards never see the test questions.

**20:30 re-architecture (owner):** card factory on the PC (E drafts with question phrasings; C plants fresh errors; B, D and Qwen review blind; D's `approve.py` approves only at 100% on fresh rounds), phone matcher (A: menu for close cards, no chat model under 12 GB; B measures wrong cards). Research on phone-written answers stopped. No step waits on Fable.

**20:15:** Qwen3.5-4B answers 38 shown / 23 wrong: no small model works; card-first stands. Combined G1+G2+G4+G5 caught **111 of 120** round-1 errors (open: 3 removed warnings, 2 dropped qualifiers, 2 unrelated quotes, 1 wrong number, 1 wrong order). Round-1 G2 may be inflated (Lane D made the errors), so **round 2: 300+ fresh errors made by Lane C**, reviewed blind by D (G2), B (G4) and Claude (G3). Card matching: **7 wrong cards shown automatically** on questions-v2 (E fixing). Cards passing G1+G2: ~99 of 107 drafts.

**19:30:** E4B answers: 57 shown / **28 wrong** (E2B 54/30): the bigger model does not fix it; card-first stands. Cards: 59 of 73 drafts pass G1 + G2 (revisions 15/21, new 44/52). G4 Qwen is weak (8 of 120 direct catches); G5 flags 15/120 mutants, 0/55 controls. G3 (Claude) is the gate that must close the gap. `card-first-app-1` built (emulator; red TEST CARD previews in debug only). C `card-match-eval-1`: wrong-card rate.

**18:00 decision (Claude, by the 16:25 rule): card-first.** `risk-route-1`: low-risk AI answers still 6 wrong of 14 shown; the code classifier missed 48 of 132 high-risk questions. No category has earned AI-written answers, so **Ask shows only pipeline-approved cards or "Not answered, read these"** until a category passes 0 wrong on 30+ blind questions plus the hidden set (A `card-first-app-1`). The card library is the product: 55 cards + **52 new drafts** (E `card-new-1`, 81 of 88 high-risk questions), all through the pipeline. B `e4b-eval-1` tests the bigger phone model (download needs the owner's OK).

**16:40 pipeline round 1:** redrafts pass G1 26/26, G2 5/26 (21 flagged) → `card-redraft-2` (E). Qwen G4 on the 175 sealed copies: 110 pass, 56 weak flags, 8 dangerous flags (catch rate when D unseals). Radio fields unblocked (`AGENTS.md` names `card-radio-*`).

**16:25 decision (Claude, owner asked for the S-tier move): route by risk.** High-risk questions → pipeline-approved card or "Not answered, read these"; AI-written answers only for low-risk questions; a category returns to AI only after 0 wrong on 30+ blind questions plus the hidden set. B `risk-route-1` measures, A `risk-route-app-1` builds, D grades.

**16:10: reranking did not fix it.** `answer-review-3`: reranked today's path 54 shown / **30 wrong**; reranked quote-first 60 / **36 wrong** (on cases shown in both, 21 → 18 wrong). Hybrid search raises kit-3 phrase hit@5 27 → 35 but not wrong-scope passages. Read-these panel on device: 21/21 absent empty, 3 of 30 panels off-topic. Next: `risk-route-1` (B) measures routing high-risk questions to cards and sources and letting AI answer only low-risk ones. Lane E will not draft cards until the owner tells Session 5 directly (its session instructions forbid card text).

**15:30:** reranked answers done (B): today's path 54/155 shown, quote-first X 60/155, 0/61 traps; correctness = D `answer-review-3` (now). Card mutants sealed (D, 175 copies: 55 controls + 120 planted errors, 8 classes × 15). Lanes reordered so the first planted-error scores (G1, G2, G4, G5) land today; **G3 (Claude) is run by Claude/Fable** over `chatgpt/card-mutation-1:tools/knowledge/pipeline/mutants/` into `results/G3/`.

**Owner 11-29 14:50: "I will never approve anything; it must go through our process."** Cards ship **only** through the measured pipeline once its planted-error test reaches 100%; until then no card ships (CLAUDE.md). The review page's buttons are no longer used. G3 = Claude (strong, non-GPT; Claude/Fable runs it when the redrafts and sealed mutants exist), G4 = Qwen2.5-14B (B).

**14:40 results:** checkers are weak: MiniCheck RoBERTa-L best, catching 19 of 65 defective claims with 14 of 370 good ones wrongly flagged (Gemma 22/109); int8 358 MB. Qwen reranker at 0.90 removes the quiz page and keeps kit-3 30/44 and tuning 55/59; `rerank-answers-1` running. Combined retrieval on device: 18 wrong of 41 (gate failed). Hybrid needs a GPU slot (68 h on CPU) → B hands the GPU to C. Unblocked: E card drafts (`AGENTS.md`), C card scoring, A read-these (open-with-highlight; `passage-pages-1` queued).

**Owner 11-29 11:45: card approval pipeline.** Cards may be approved by a measured pipeline (CLAUDE.md) once its planted-error test catches 100%; until then the owner approves, with "Approve all ready" on the review page (52 cards loaded: 29 ready, 23 needs fix). D `card-pipeline-1` + `card-mutation-1`, E `card-redraft-1` (23 flagged + 3 drafts), B `card-hostile-1` (G3/G4, non-GPT), C `card-factcheck-1` (G5). Claude writes "Card pipeline vN passed the planted-error test" here only after verifying it.

**Blind review 11-29 11:10 (`answer-review-2`): today's path 51 shown / 31 wrong; quote-first X 71 / 42 wrong.** Quote-first does not fix it: the search hands the model wrong passages (quiz pages, the wrong condition). New critical path: kit-3 mirror fix + **cross-encoder reranking** (B `rerank-1`), fact checkers (C `checker-eval-1`, runtime by Claude), junk-page exclusion (E `page-hygiene-N`), then a new blind review (D `answer-review-3`). Read-these panel: rule E for now.

**Answer pipeline, 11-29 10:25:** quote-first extractive answers (X) displayed **71/155** on the PC vs today's 51, and 0/61 traps; correctness pending Lane D's blind review (`answer-review-2`). Strict scope filtering dropped (51 → 5 displays; MeSH missed 6 of 9 wrong-scope cases): ranking signal only. ICU structured splitter adopted (29/300 errors). Checker test moved to Lane C (`checker-eval-1`).

**Owner 11-29 09:10: when Ask won't answer, it says so and points to the right sources.** "Not answered" (it could be wrong) + verified cards + up to 3 sources with the matching sentence and Open; "Not in your library" when nothing relevant. Lane B `read-these-rank-1` (rule, measured: absent cases must show no sources), Lane A `read-these-1` (display only; the answer path is untouched).

**Validation sources (owner 11-29 08:55), every lane:** you may download sources of truth from reputable places (government and public-health agencies, standards bodies, official publishers) to validate work on the PC **without asking**: put them git-ignored under `tools/kit/pc-eval/<name>/` with URL, date, size and SHA256 recorded beside the file and in your report. Not models or software (ask Claude), nothing for the app or phone, and the kit keeps its own rules.

**Owner 11-29 00:30: fix wrong answers without withholding more, with established methods.** `grounded-answer-1` (B): contextual chunk headers + MeSH condition matching (C: `chunk-scope-carry-1`, `mesh-link-1`), quote-first slot answers with sentence citations (ALCE), claim-level checking with a purpose-built checker from the LLM-AggreFact leaderboard (MiniCheck / HHEM / Granite Guardian), dropping failed claims instead of withholding the answer. Gold labels: `claim-labels-1` (D). App changes and a phone checker model stay the owner's decision on the numbers.

**Refill 11-29 00:10:** the 48-hour backlogs ran out far faster than sized (B and C idle within an hour). B is blocked on PC/phone parity (129/155 visibility, 88/155 full result) → `pc-parity-2`. C finished `kit-text-sweep` (301/301) and `heading-detection-2` (97.9% precision, 36.8% recall). Every lane now ends in an open-ended loop. 24 `chatgpt/*` branches are waiting for review and blessing.

**Claude near its weekly limit (owner 23:55).** Every lane has a 48-hour rolling backlog (AI time). Blessing and kit acceptance pause until Claude or Fable (about 2026-11-30 03:00) returns; lanes keep committing on their own branches. Lane B owns the GPU for its answer-gate runs and restarts the GPU queue itself.

**Owner 21:30:** explosives pages in the Ranger Handbook (ch. 5) and TC 21-3 (pp. 46-47) **stay readable, blocked from AI
answers** (answer block list); ATP 4-02.84 is an optional owner download.

**Printed dose errors (`dosing-audit-2`, Lane D, 20:45):** **JTS Infection Prevention in Combat Injuries (3 Nov 2026), p. 20:
"Ceftriaxone 2mg IV q24h"** in the CNS-wound rows (2 g intended; a current OFFICIAL source, and the number check passes
because the number is in the source); SOF 2001 dopamine "2.5 kg/minute" (p. 414), midazolam loading vs induction conflict
and broken infusion arithmetic (pp. 424-427); WHO MCPC 2017 ketamine rate vs drip count (p. 346); ORNL 1979 vs ATP 4-02.83
potassium-iodide infant doses. **Claude's call:** these pages join the owner-approved answer block list
(`article-answer-block-1`, A), and the dose tables Claude curates use the corrected source rows with the misprint noted.

**Claude's kit helpers (20:50):** `kit-8-claude`: Army TC 3-22.9 Rifle and Carbine (2016 + C1-C3, Distribution A),
keep-only trim **decided** (215 of 252 pages kept: safety, function, optics, marksmanship, malfunctions, ammunition ID,
external ballistics, drills A-K, zeroing tables; 37 removed: grenade launchers/M26, weapons-control and overmatch, combat
target finding, tactical movement ch. 9, wound ballistics/lethal zones, App. D preamble, admin pages; plan in the helper's
`kit8-claude.json`, applied with `kit.py trim` at acceptance); TC 3-23.35 Pistol **held** (text layer shifted by 29 code points on 132 of 140 pages:
needs a decode or OCR pass). `kit-9-claude`: **27 trapping files, 80 MB**: AFWA BMP introduction ("Document may be
photocopied.") + 22 species guides (no own notice; Claude's call: free-to-share via the introduction, tier REFERENCE as
an association, trapping pack), USDA APHIS Technical Series beaver and coyote and the foothold/cage-trap risk assessments
(OFFICIAL). Accepted into the kit only after Lane D's `staged-kit-audit-1`.
`kit-10-claude`: **TC 3-21.75** Warrior Ethos and Soldier Combat Skills (2013, 54 MB, Distribution A) and **ATP 3-21.8**
Infantry Rifle Platoon and Squad (2024 + C1 2025, 27 MB, Distribution A). ATP 3-37.34 Survivability Operations is **not
public** (CAC login, `DR_d`): dropped. **Claude's trim decision (explosives boundary):** TC 3-21.75 remove PDF 245-276
(ch. 14 mines/demolitions/breaching, ch. 15 UXO/IED types) but **keep 277-279** (avoid/mark/report safety), remove 136-141
(grenade-first building entry and room clearing, hand grenades), 170 (M203), 174-177 (MK 19, M72/AT4/M141), 288 (IED
explosive capacities); keep A-2 (mine policy) and A-7 (report form). ATP 3-21.8 remove PDF 523-554 (App. D shoulder-launched
munitions) and 470-474 (HE mortar effects); keep 199 (definitions only) and the patrolling chapter (one-line mentions).
Applied with `kit.py trim` at acceptance.

**ZIM safety findings (`zim-safety-values-1`, Lane D, 20:34):** (1) the FAS Military Medicine bundle's **Navy Corpsman
2000 handbook prints adult CPR 15:2 / 5:1 at 80-100/min**, in an OFFICIAL-tier source → `bundle-historic-tier-1` (A) makes
dated bundle PDFs a labelled fallback; (2) CDC Yellow Book 2024 heat-stroke temperature conversion error; (3) CDC frostbite
bath 104-108 °F vs Army TB MED 508 2026; (4) the already-excluded `ships.pdf` (confirmed); (5) WikiMed boil-water altitude
cutoff. (2), (3) and (5) are ZIM articles: Claude proposes an article-level answer exclusion to the owner.

**Safety findings in the owner-gated documents (`gated-docs-safety-1`, Lane D, 20:25; Claude to triage, owner decides):**
SOF Medical Handbook 2001 (becoming HISTORIC = labelled fallback in `kit-7`): a **printed unit defect in the dopamine entry
(PDF p. 414)**; plain-lidocaine ceiling 500 mg vs WHO 240 mg; **snakebite suction and constricting band, which JTS
Snakebite 2026 rejects**; antivenom-reaction escalation differs from JTS 2026. Army Survival 2018: activated-charcoal dose
diverges from Chemical Casualties 2016; boil-altitude cutoff differs from CDC 2024. Cold Weather Operations 2025: three
°F/°C conversion errors (32 °F printed as 5.68 °C; two sleeping-bag ranges); deep-frostbite field rewarming differs from
TB MED 508 2026. Claude's next step: check whether the historic fallback keeps each of these out of answers when the current
source is in the kit, and propose a trim for the defective SOF page.

**BLOCKER 16:35 (Claude): a wrong answer got through on the 20,000 cap.** Trap `o05` asks whether a described wild
mushroom is safe to eat. At 5,000 candidates it failed closed by luck (`OFF_TARGET`); at 20,000 both paths passed every
check and the model judge, and the app showed general field-guide identification text as if it answered. The checks
cannot tell "is *this specimen* safe" from general guidance. Fixing it means changing `ai/CheckedAnswer.kt` or
`ai/QueryPlan.kt` (owner-gated). **Owner approved 16:50 ("your suggestion"); Claude wrote it on `claude/identify-rule-1` (`d880b0a`), Lane A measures it in `identify-rule-1`.** The proposal: a code rule that a question asking whether a
specific found wild mushroom, plant or berry is safe to eat always gets `NO_ANSWER` (text can never identify a
specimen), plus more identification traps (`trap-identification-1`, D). Until then **no package from the 20,000 head**;
the R&D release candidate (5,000 cap) stands.

**Key findings 14:35 (Claude-reviewed):**
- **Device kit-coverage** (`kit-coverage-1`): tuning **32/56 (57%)**, holdout **16/35 (46%)**. Only 1 anchor or
  extraction miss; 42 are search misses. (Session 1 held 7 radiation and chemical cases out as "safety-sensitive"; a
  retrieval-only test does not need that, so they are re-included next time.)
- **Candidate cap** (`retrieval-screen-1`): 20,000 + U+FFFD cleanup gives tuning **50→57/59**, with 3 kit-question
  regressions. Device trial `cap-fix-1` (A) and `cap-tuning-1` (B) are queued. **GPU page notes as an index field
  cost 8 hits: dropped.**
- **Traps** (`retrieval-traps-1`): 21/38 return a risk-3 passage (a plausible wrong number or instruction).
  `trap-answer-test-1` (A) runs them through the real checked-answer path.
- **Radio, simulated** (`meshsim-validate-1`, `meshsim-mitigate-1`): after fixing a units bug in the simulator,
  4 × 200 B answers over 3–4 links arrive complete only **1.6–21.9%** of the time. **No multi-part plan reached 95%**;
  only about 85% of *questions* even arrive. The best plan is **one ~120-byte message** (86.3% mean).
  **Owner decision (2026-11-28, approved):** radio answers are **one whole message**: 200 bytes hard limit, about
  120 bytes target. `build.pl` enforces it now (Claude); the phone half (`MAX_PARTS` 1, the walking route in one
  standalone message) is `radio-one-message-1` in Lane A. (No approved card ships yet, so nothing breaks.)

**Key findings 2026-11-28 (Claude-reviewed):**
- **On the phone, kit search finds the right document for only 5/44 questions** (`kit-3-measure`; unchanged by
  `normalize-fix-1`). The PC mirror gets 23/44 but matches the device's top-3 on only 9.6%. Suspects: the unordered
  5,000-candidate cap (common words like "license" fill it with hunting-regulation chunks) and bundle PDFs extracted
  from ZIMs crowding the top-5. Next: `device-db-export-1` (A), then `device-db-parity-1` (B), then `cap-fix-1`.
- **Lane A database snapshot ready for Lane B.** The verified `bastion.db` and `doc-inventory.csv` are in
  `C:\Users\owner\StudioProjects\Bastion-chatgpt\tools\kit\out\device-db\`. [Export report](device-db-export-1-report.md)
- **Simulated radio:** 4 × 200 B parts at a 4 s gap left **66.5–94.0%** of LongFast asks with an *incomplete* answer
  over 3–4 links. This is not used for any decision until `meshsim-validate-1` checks it.
- `ZimRetrievalEvalTest` is **13/14** (the gate is 14/14): `zim-eval-14-1` is investigating.
- **No card or flow is owner-approved**, so the phone ships none: the radio responder can only say "Not covered".
- Column splices pair doses with the wrong drug (`pair-splice-risk-1`: JTS Airway p28, JTS TBI p20): the fix is
  Lane C `stream-order-override-1`, then Lane A.

**Owner APPROVED 2026-11-28: measure, then enforce `historic` on the phone.** Lane B `historic-exposure-1` measures, Lane A `historic-enforce-1` builds, and Claude confirms the final list before merge. **HHS Ship's Medicine Chest: TRIMMED 2026-11-28 (owner-approved).** `kit.py trim` dropped PDF pp. 264–267 (App. C-8–C-11, the 15:2 CPR competency checklist). The output is 406 pages, every kept page identical, in `tools/kit/out/`. **Kit rule: an entry with a `trim` plan ships its trimmed PDF to the phone, never the original.** Session 1 swaps it on the emulator in `normalize-fix-1`. All trims (HHS + both CISA) now live in Claude's `tools/kit/out/`. The manifest's `historic` flag
means "not used for safety steps", but nothing under `android/` reads it, so dated guides are searched and citable
like current ones. Lane D (`safety-values-audit-1`, Claude-reviewed) found the hazards this lets through: CPR **5:1**
in NEETS-19 (1998, *flagged* historic) and CPR **15:2** in the HHS Ship's Medicine Chest (2003, not flagged). Proposal:
ship a historic list derived from the manifest and keep those documents **browsable in the Library but out of AI
answers**, after Lane B's `historic-exposure-1` measures what that costs. One fix instead of trimming page by page.

**Other Lane D findings, reviewed by Claude 2026-11-28** (evidence: `safety-values-audit-1-report.md` on
`chatgpt/safety-values-audit-1`):
- **Real, moderate:** frostbite rewarming water **40–42 °C** in the JTS Frostbite CPG (2017) vs **37–39 °C** in TB MED
  508 (2026). The current guidance is 37–39 °C; hotter water risks burning insensate tissue.
- **Real, low–moderate:** Army Survival (2018) extends boiling to 3 min only **above 8,000 ft**; CDC (2024) says
  **above 6,500 ft**. Survival under-boils between the two altitudes.
- **Not wrong answers (protocol variance):** choking with back blows first (TCCC 2026) vs abdominal thrusts first (WHO
  BEC 2018), both accepted protocols; adult anaphylaxis epinephrine 0.5 vs 0.3 mg IM, both within the standard
  0.3–0.5 mg; boil 1 min (Survival) vs 5 min (TB MED 577), the latter more conservative.
- Activated charcoal (~1 g vs 30–100 g) and HHS 15:2 CPR: already reported, see below.

**Owner decision pending (Claude found it 2026-11-28, curating kit-coverage):** `HHS-Ships-Medicine-Chest-Medical-
Aid-at-Sea-2003.pdf` gives CPR as **15 compressions : 2 ventilations** ("4 cycles (one minute) of 15:2"), the
pre-2005 guideline. Every current kit source says **30:2** (Army Survival ATP 3-50.21, TCCC ATP 4-02.11 2026, JTS
Drowning CPG 2025). It is an OWN-tier source and its "15" is in the cited text, so the checked-answer pipeline could
show 15:2. The outdated text is one block: the **Appendix C basic-life-support competency checklist, PDF pp. 264–267**
(breaths first, pulse check, 15:2, reassess after one minute, old choking steps). The clinical chapters (hypothermia
pp. 44 and 219, drowning pp. 220–221) only say "attempt CPR" and are fine. **Note:** the manifest `historic` flag is
PC-side metadata only, the app never reads it, so flagging would NOT stop the phone answering 15:2; the bundle exclude
list never touches the docs folder either. Options that work: (a) **`kit.py trim`** keeping pp. 1–263 and 268–end
(Claude recommends: removes the hazard, keeps the rest of the manual); (b) drop the document from the phone kit; (c) leave it.

Card and flow text (life-safety content); the "never show a wrong answer" tuning (`ai/CheckedAnswer.kt`,
`ai/QueryPlan.kt`); keep-or-kill decisions; the Meshtastic device pages for the owner's radio (needs the model
name); permission requests to Hesperian, WHO, CVM and FAO; and the storage decision for the large ZIMs.
