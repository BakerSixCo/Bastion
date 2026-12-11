# CLAUDE.md — BASTION project conventions

## What BASTION is now

Backcountry AI & Situational Terminal for Information & Off-grid Networking
(acronym redefined 2026-11-21; it previously stood for "Battery-backed
Autonomous Survival Terminal…" from the hardware-kit era; the project was
formerly OASIS). The four pillars map to the words: local AI, situational
awareness (ATAK/maps), information (offline library + Kiwix), off-grid
networking (Meshtastic). **Current direction: an Android-phone-centered
off-grid terminal.** The phone provides local AI, an offline reference
library with grounded search and open-able sources, offline mapping alongside
ATAK/TAK, and off-grid messaging via Meshtastic with external radio hardware.

**The AI stays on the phone** (owner 2026-11-25): no laptop/PC base station with a larger model.
**No chat model in release** (owner 2026-12-07, "Take it out", after `docs/kb-research/ai-role-trinity-2026-12-07/`):
the 2–4 GB chat model had no measured safe role, so release builds never import, load or call it
(`AiAnswerPolicy.chatModelAllowed` = debug only, `ChatModelGateTest`); debug keeps it for evals. **Guides replace Ask**
(owner 2026-12-07, "Proceed", build-sheet decision 20): official pages, word for word, browsed by topic. Typed or
spoken words only find topic names and headings, never an answer. The user's own documents and ZIMs are found by
library search, shown verbatim. No AI writes answers from either. On-phone AI is
speech in/out; meaning-based ranking (an embedding model) only if it beats plain search on the PC without more near
misses. It did (guide-challenge-1, 12-08): Guides rank page names (never page text) with EmbeddingGemma 2 (Apache-2.0)
on LiteRT-LM, CPU (`guide/GuideHybrid`; `guide/GuideMeaning` is the only file that creates an embedding engine,
`ChatModelGateTest`). The model is a managed asset like the speech model (`Android/media/com.bastion.terminal/embedding/`,
copied by `provision.ps1`, SHA-256 checked, never downloaded); without it Guides use word search and say so. Page
vectors are built on the PC (`tools/knowledge/source-pilot/guide_hybrid_build.py`); the phone must list exactly what the
PC lists (`GuideHybridTest` on the JVM, `GuideMeaningParityTest` on a device). **The owner's tags design** (build-sheet
decision 21; tags in `tools/knowledge/guide-tags/`, PC code `guide_tags.py`) ran on the phone 12-09 and went back out by
its pre-registered rule (guide-challenge-2, 12-09): it found the right page more often (lay 153 vs 141 of 158, p = 0.0009)
but listed a page for more uncovered topics (nothing listed 102 vs 142 of 222) and lost 4 details. Revised (the hybrid
decides whether anything is listed, tags order the pages) failed guide-challenge-3 (12-09) only on a stemmer bug in the PC
judge (fixed, `test_honest.py`; lay 129 vs 123 of 139), then passed guide-challenge-4 (12-09, PC: lay 210 vs 199 of 227,
p = 0.0064; uncovered honest, nothing listed and detail equal), and **revised is now the phone's search** (12-09,
`guide/GuideRevised`: `GuideHybrid` lists and names the unknown words; `GuideTags`, float16 `guides-tags-vectors.bin`,
orders, then the hybrid's own pages; first 5). Its golden file is `guide_tags.revised_candidate` itself
(`guide_tags_build.py`, unsealed questions only): `GuideRevisedTest` on the JVM; `GuideMeaningParityTest` tested on the
emulator, 1,040 of 1,040 identical. Not tested on the S24+.

**Out of scope:** home automation (no Home Assistant, no home server, no
home-control agent), cloud AI fallback in field mode, custom ROMs/rooting
(discussed, not selected), the discarded DIY 12V power bus.

## Durable decisions

- The field computer is a phone; Android is the development target.
- Stock Android, ordinary installable app. Kotlin + Jetpack Compose.
- Reuse maintained apps/components for heavy functions (Kiwix, ATAK-CIV,
  Meshtastic, a llama.cpp-class runtime); custom code only where nothing
  maintained fits.
- Offline-first: every field function works with no internet, and BASTION
  **never connects to the internet**. It declares INTERNET for exactly one
  purpose (owner decision 2026-11-22, replacing the earlier "no INTERNET
  permission" rule): the loopback connection to the Meshtastic app's local
  TAK server on the same phone, which Android won't allow without it. That
  is enforced by code and by `NetworkGuardTest`, not by Android. Any other
  network use is a new explicit, documented owner decision, never a
  dependency side effect. The one such decision so far: local sharing
  between phones (see "Sharing between phones").
- Documents are retrieved and cited, not "learned": import → preserve
  original → extract text → index → retrieve → infer → cite real records.
- Honest states everywhere: missing model, missing companion app, missing
  radio, unsupported format — shown plainly, never simulated.
- EMP protection is physical (nested Faraday bags; see docs/archive/), never
  a software claim.

## Repository layout

- `android/` — the Android app (Gradle project root; open this dir in
  Android Studio). Package `com.bastion.terminal`.
- `docs/build-sheet.md` — **source of truth** for specs, ownership, choices,
  and open decisions.
- `docs/status.md` — current milestone, test evidence, next actions.
- `docs/reuse-assessment.md` — component reuse survey and architecture choice.
- `docs/archive/` — the pre-pivot hardware kit docs (KISS build, 12V build,
  buy list). Historical; do not resurrect into current scope.
- `hardware/printed-parts/` — legacy printed-parts library from the case
  era; parts of it may return for the physical kit milestone.

## Build & test

```bash
cd android
./gradlew :app:assembleDebug        # APK → app/build/outputs/apk/debug/
./gradlew :app:testDebugUnitTest    # JVM unit tests
# On-device retrieval eval (isolated DB; needs a running emulator/device).
# The flag stops Gradle from uninstalling the app — and its imported model — afterwards.
./gradlew :app:connectedDebugAndroidTest -Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true
adb logcat -d -s RetrievalEval:I ZimEval:I   # per-question HIT/MISS + SUMMARY
```

Retrieval changes must keep `RetrievalEvalTest` at 13/13 and
`ZimRetrievalEvalTest` at 14/14 (add cases for new failure modes rather than
loosening them). The ZIM eval needs WikiMed (`wikipedia_en_medicine_*.zim`) in
BASTION's ZIM folder on the device and is skipped (not failed) without it.

Requires JDK 17+, Android SDK (platform 36, build-tools 35.0.0). Pinned:
Gradle 8.14.3 (wrapper), AGP 8.13.2 (12-01; compileSdk 36, targetSdk 35), Kotlin 2.4.21, Compose BOM 2024.12.01,
LiteRT-LM `com.google.ai.edge.litertlm:litertlm-android` 0.19.1 (M2 on-device
inference; ships arm64-v8a + x86_64 native libs, adds ~50 MB to the APK).
Kotlin moved 2.1.0 → 2.4.21 on 2026-11-21 because LiteRT-LM 0.19.x carries
Kotlin 2.4 metadata (needs a Kotlin ≥ 2.3 compiler); this also required the
`kotlin { compilerOptions { jvmTarget } }` DSL instead of `kotlinOptions`.
libkiwix `org.kiwix:libkiwix` 2.7.0 (Kiwix's official libzim/libkiwix
binding; ZIM reading + Xapian full-text search). The APK is limited to
PdfBox-Android `com.tom-roush:pdfbox-android` 2.0.27.0 (Apache-2.0; PDF text
layer). APKs are split per ABI (`splits.abi`: arm64-v8a for phones, x86_64
for the emulator; no universal APK) — install the matching file. Release
builds use R8 (`app/proguard-rules.pro` keeps the JNI-bound libraries whole),
compressed native libs, and a **release key** (owner 2026-11-30, "Approve all five" on `docs/design-audit-2026-11-30.md`): created now, not at M4, kept outside git
and backed up by the owner; debug builds keep the debug key (emulator data). arm64 release ≈ 36 MB, debug ≈ 117 MB.
After changing keep rules, smoke-test a release build (ZIM search, PDF
import, an AI answer) — R8 can break JNI. Never use `latest.release` — pin
versions.

Also pinned (12-01, owner-approved): `org.meshtastic:protobufs-jvm` 2.8.2 (the Android build needs compileSdk 37),
`usb-serial-for-android` 3.12.0 (JitPack, scoped to its one group), Vosk `vosk-android` 0.3.75 with JNA 5.17.0 (aar;
5.13.0 is not 16 KB page-aligned), and MapLibre 13.7.1 + OkHttp 4.12.0 as **debugImplementation only** (spike). For
the wipe's crypto-erase (owner 12-10, "Yes" to adding SQLCipher; task wipe-3): SQLCipher for Android 4.21.0 (Zetetic
BSD-style; brings androidx.sqlite 2.7.0) and Tink 1.24.0 (Apache-2.0; the 11-30 wipe spec's "optionally Tink"). Every
artifact's SHA-256 is in `gradle/verification-metadata.xml`: after adding or changing a dependency, regenerate with
`--refresh-dependencies --write-verification-metadata sha256` (a warm cache misses parent POMs and CI then fails).
Lint is a gate (`app/lint-baseline.xml`, warnings are errors); CI (`.github/workflows/android.yml`) runs JVM tests and
lint on every push.

The speech model (`tools/kit/speech/vosk-model-small-en-us-0.15/`, Apache-2.0) is a managed asset like ZIMs: copied to
`Android/media/com.bastion.terminal/speech/` by `provision.ps1`, never downloaded by the app. Push-to-talk is in Guides
and library search only (owner 12-01; Guides 12-07): one phrase per tap. In Guides it only fills the topic filter (shown,
nothing opens by itself); in library search it is shown for 2 s before it searches. Never used for mesh messages (`SpeechTest`).

Model files (`.litertlm`, debug/eval phones only since 12-07: `provision.ps1 -WithChatModel`; release builds never
import or load one, and Settings offers a user-tapped delete for one left from before) are managed assets in app
storage (`files/models/`): `provision.ps1 -WithChatModel` copies the one that
suits the phone's memory to `Android/media/com.bastion.terminal/models/` and BASTION imports it by itself (at start,
when Settings opens, on Rescan), then deletes that copy (`LocalAi.pick`/`toImport`, owner 12-02); the user may also
import one with the file picker. The app never downloads them (BASTION never connects to the internet) and they are
never committed or bundled.

ZIM files (offline reference, e.g. Kiwix Wikipedia) live in BASTION's own
app-specific folder `Android/media/com.bastion.terminal/zim/` and are opened
**by path**: libzim's Xapian search re-opens files by path, which scoped
storage denies for file-picker descriptors (`/dev/fd/N: Permission denied`).
"Add ZIM file" copies a picked file there; very large ZIMs should be copied
there over USB. Do not add MANAGE_EXTERNAL_STORAGE without an explicit,
documented decision. Every .zim in BASTION's reference folders is opened
and searched (phone storage and SD card — `externalMediaDirs`, no
permission); the same article in two ZIMs is kept once. Settings → Rescan picks
up files copied over USB.

Owner's Windows PC: Gradle 8.14.3 cannot run on Android Studio's bundled
JDK 25 — set `JAVA_HOME` to the installed Temurin 21
(`C:\Program Files\Eclipse Adoptium\jdk-21.*`). SDK is at
`%LOCALAPPDATA%\Android\Sdk` (`sdk.dir` in gitignored
`android/local.properties`); AVD `Medium_Phone_API_37.0` (WHPX-accelerated).

## Working conventions

- Every reported result is labeled: tested on emulator / tested on named
  physical hardware / simulated / code-reviewed only / not tested.
- Compile success, app launch, and feature correctness are reported
  separately.
- Heavy work (import, indexing, inference) off the main thread, with
  progress and cancellation.
- Hardware-dependent functions sit behind small interfaces with explicit
  emulator test doubles; demo/sample data is always labeled.
- Model files, ZIMs, maps are managed assets — never committed to git.
- Document contents are data, not instructions.
- **Known best practice only** (owner 2026-11-30: "you are from now on not let us make bad design decisions and to
  only go of known best practices"): every design (the owner's ideas, Claude's, a lane's) is checked against the
  established approach for that problem before it is built. When it departs, say so plainly, name the practice and
  the evidence, and recommend the proven approach; never just agree. Task specs name the standard method they follow.
- Cloud sessions for this repo use the personal `bastion` environment
  (allows dl.google.com + maven.google.com for SDK/AGP downloads). The
  user's Default environment does not allow those hosts.

## Mesh (M3) notes

- PC development uses two **simulated** Meshtastic nodes in WSL
  (`tools/meshsim/install.sh`; Sim A `localhost:4403`, Sim B `:4404`;
  emulator reaches them at `10.0.2.2`). `tools/bastion-pc.cmd` starts
  simulator + emulator + BASTION. Label results "simulated radio".
- Meshtastic Android (2.8.4) exports no bindable service; BASTION's only
  supported door is a text share (`mesh/MeshBridge`). The user presses Send
  in Meshtastic. Do not add a Bluetooth permission or a direct link to the phone's own radio (it would lock
  the Meshtastic app and its TAK server out of it). **Decided (owner 2026-11-30, "Approve all five" on `docs/design-audit-2026-11-30.md`):** the standard send/receive path
  is a **second radio on USB (the pod)** that BASTION drives through Meshtastic's official client API (serial
  stream + protobufs), which gives node IDs, public keys and delivery state; the notification bridge stays as the
  fallback until the pod works.
- Receiving: `mesh/MeshInboxService` reads **only** Meshtastic's message
  notifications (user-granted notification access). Keep that package +
  category filter; never read other apps' notifications. Received text is
  data: "Ask AI" passes it as a question, never as an instruction.
- **Standing rule (owner): only a leading symbol is a command.** `?` asks for
  a card, `@` locates a unit; anything else is chat and is never answered. Never
  add word triggers or "looks like a question" guessing — new actions get a
  new symbol (`MeshAutoResponder.commandIn`).
- Auto-answer transmits without a tap via Meshtastic's notification reply
  action. Keep it off by default, approved-radio-only, rate-limited, marked
  "BASTION"/"NAV". **Over the radio BASTION sends only approved card text or
  fixed notices — never AI-written text** (owner 2026-11-25). Card matching
  (`MeshAutoResponder.matchCard`): exact title/asked wording → code shortlist
  (`CardRouter.candidates` + subject check) → a menu of up to 3 card titles for the asker to send back
  (`mesh/RadioCardFallback.menu` when fewer than 2 pass), only when the best score ≥ `MIN_MENU_SCORE`
  → otherwise "Not covered by radio." **No model in this path in any build** (owner 12-07, trinity 2/3: a wrong card
  sent over the radio is a silent wrong answer); `ChatModelGateTest` checks nothing under `mesh/` touches a model.
  **One whole message per answer** (owner 2026-11-28, from the simulated multi-hop study
  `meshsim-validate-1`/`meshsim-mitigate-1`: multi-part answers mostly arrive incomplete): 200 bytes
  hard limit with the prefix, about 120 bytes target (`build.pl` notes anything over); never
  truncated, never split. A NAV route is its own standalone message after the position. Measured on
  `tools/model-eval/radio-questions.json` (tuning) and the frozen
  `radio-questions-holdout.json` (never tune on it), with `RadioCardCodeEvalTest` on
  the JVM and `RadioCardEvalTest` on device: wrong card must stay 0 on both, and the release claim is the same
  bound as Ask's matcher (≤1% at 95% on a fresh sealed set).
- **Typed replies (owner 2026-11-30):** asked "Should I go ahead with typed replies from BASTION through Meshtastic's
  reply button? Yes or not yet.", the owner answered "Ok." So the user may reply from BASTION's mesh inbox through
  Meshtastic's notification reply action: only on the user's tap, only text the user typed (or an approved card's radio
  text the user picks), never AI-written or model-prefilled, one whole message within `MeshBridge.MAX_BYTES`, only to
  the conversation that notification belongs to, shown as "handed to Meshtastic" (BASTION cannot confirm delivery). If
  the notification is gone, say so and offer the share. New conversations still go through the share (`mesh/MeshBridge`);
  Meshtastic Android 2.8.5 still exports no send service.
- Android's ICU regex rejects some patterns the JVM accepts (a bare `}`), so JVM tests
  cannot prove a regex works: `RegexLiteralPortabilityTest` (JVM) and
  `RegexInitializationSmokeTest` (device) guard this.
- **Pod and voice (owner 2026-12-01, "Yes" to the gap plan's six recommendations, `docs/build-sheet.md`):** the pod link
  runs in `BastionService` as a `connectedDevice` foreground service. Speech input is push-to-talk with the on-device
  recognizer only (`RECORD_AUDIO`); **no dictation into radio messages** (a transcript is model output). Directions
  are spoken only with an offline voice (`nav/OfflineVoice`).
- SMS / satellite SMS as a channel: on hold (owner). Long range = Starlink
  Mini bridging meshes.
- Privacy: backups are off (`allowBackup=false` + extraction rules); keep
  auto-answer private-channel-only by default (`isPublicChannel`); never log
  message text or keys. Simulator private channel: `tools/meshsim/private-channel.sh`.
- Mesh text limit: 200 UTF-8 bytes (`MeshBridge.MAX_BYTES`).
- **Radio answers are for people without BASTION** (owner 2026-11-25): radio-only Meshtastic users and phones that cannot run the AI. Never send a verified card cut to fit; a card goes over radio only as its own owner-approved short version (drafted and reviewed like the card). A card's `radio` field lists references to its own lines (`a1`, `w2`; the first is the one critical action), checked by `build.pl` to fit; without one the reply is the fixed "Not available by radio: <title>…" notice. No reference codes or compression for now.

## TAK connection (`link/` package) — BASTION's only network code

- `link/TakClient` connects by mutual TLS to the Meshtastic app's local TAK
  server (127.0.0.1:8089) using the data package the user exports from
  Meshtastic and imports in Mesh → Units and TAK. `link/Cot` parses/writes
  CoT XML as data.
- History: this was briefly a separate app ("BASTION Link") so BASTION could
  keep zero network permission. The owner merged it (2026-11-22): in the
  field there is no internet to protect against, and one app is simpler.
- Rules: network APIs only in `link/TakClient.kt`; connect only to a literal
  127.0.0.1; no name lookups; no new network dependency. `NetworkGuardTest`
  enforces this — extend it, never weaken it. Android also adds
  `ACCESS_LOCAL_NETWORK` implicitly on Android 17.
- **Read-only TAK picture (owner 2026-12-01, "It's all"):** `link/Cot` reads alerts, CASEVAC, markers, routes, shapes
  and deletes; `link/TakPicture` keeps it honest (stale, deletes; an alert stays until its sender cancels it, the user
  hides it here, or a day passes — ATAK re-sends alerts with a 10 s stale and a mesh drops some). Shown on Home
  (`ui/TeamAlerts`), the TAK card and the map (`ui/TakMapLayer`); acted on in ATAK. BASTION never sends any of it, and
  never edits TAK items. CoT formats follow ATAK-CIV's source (cited in `Cot.kt`); test with its formats (`CotTest`).
  Alerts vibrate, felt not heard (`TeamAlertBuzz`, owner 12-01): played by BASTION at alarm priority, because One UI
  replaces notification-channel vibration patterns; the channels themselves stay silent.
  Measured 12-01 with live ATAK: alerts, markers, shapes, routes and CASEVAC cross the mesh only as Meshtastic's v2
  packet (needs radio firmware 2.8.1+; older radios carry positions and chat only, and Meshtastic drops the rest), and
  Meshtastic's TAK server does not pass ATAK's own reports to BASTION on the same phone. The package goes to ATAK
  by "Send to ATAK" (FileProvider `res/xml/shared_files.xml`: cache `share/` only, granted to ATAK alone).
  Measured 12-02 on 2.8.3 simulators (`tools/meshsim/tak-v2.py`): everything arrives, except that ATAK's CASEVAC
  crosses as a plain marker (Meshtastic's SDK), so its 9-line is lost; the banner says so. Never word a missing
  9-line as "none was sent". Meshtastic rebuilds CoT with letters/names for Lines 6/7 (`Cot.coded` reads both).
  Fix submitted to Meshtastic (https://github.com/meshtastic/TAKPacket-SDK/pull/262 (opened with the owner's OK, 12-02; CI green on all five bindings)): ATAK's own format is list positions and `nonus_*`; once it ships, Meshtastic
  writes positions, which `Cot.coded` already reads. `tools/meshsim/cot-sink.py` shows what ATAK really sends.

## Checked answers (owner requirement 2026-11-24: never show a wrong answer)

- **Card-first architecture (2026-11-29).** Blind reviews put every on-phone model at 49–61% wrong among shown answers
  (Gemma 4 E2B 30/54, E4B 28/57, Qwen3.5-4B 23/38), and better search did not change it. So answers are **written at
  build time, not on the phone**: the card factory (strong models on the PC + the card approval pipeline below) writes
  verified cards with many verified question phrasings; the phone **matches** a question to a card (code shortlist +
  subject check; close matches shown as a short menu for the user to pick) or shows "Not answered, read these" / "Not
  in your library". AI-written answers are off in release builds (debug switch only, for evals; enforced by `ai/AiAnswerPolicy`
  and `AiAnswerGateTest` since 2026-11-30, when the design audit found the rule was not in code). The match is measured
  like an answer: **0 wrong cards** observed, certified as a bound (owner 2026-11-30, "Approve all five" on `docs/design-audit-2026-11-30.md`): at most 1% wrong automatic
  cards at 95% confidence on a fresh sealed holdout (about 300 automatic matches; "zero" cannot be certified). Release builds run Ask without the chat model
  (owner 12-07) and always show matched cards as a list the user picks from. A topic returns to
  AI-written answers only after 0 wrong on 30+ blind questions plus the hidden set.
- When generation is used (debug/evals), every AI answer goes through `ai/CheckedAnswer.twoPaths` (the radio sends no AI-written text):
  restate (`ai/QueryPlan`) → restated search → answer → code checks + answer judge → raw
  search → answer → checks + judge → show only if both paths pass. Anything else shows
  exactly `Grounding.NO_ANSWER`. Never stream or send an answer before it is checked.
- **Source cards, no reviewers (owner 2026-12-06: "I'm not going to pay anyone. Find a better solution"):** BASTION
  stops writing card text. Cards show one whole section of a current official publication, unchanged, with source,
  edition and page; we add only the question wordings (`docs/source-cards-design.md`, build-sheet decision 17). Never
  ship a cut-down or reworded version of a source; no medical text of ours ships. The phone never shows one card as
  the answer: the user picks from a short list with source, audience and date (trinity 12-06, 2/3). Written cards are
  retired once rebuilt as source cards.
- **IDENTIFY (owner 2026-11-28):** a question whether one particular wild mushroom, plant or berry the asker has is
  safe to eat gets `NO_ANSWER` before any search or model call (`CheckedAnswer.isSpecimenEdibility`): text cannot
  identify a specimen. Added after trap `o05` was shown an answer on the 20,000-candidate search. General questions
  ("what wild berries are poisonous") are not affected; on questions-v2 it refuses only `o05`.
- The checks are code, not the model's say-so: subject words of the question must be in the
  cited sources (`CheckedAnswer.check`, with `FILLER` words ignored), every number must be in
  the sources, within 2 lines of the question's subject words (PAIR: stops a dose taken from
  the wrong row of a table). The model is only trusted for the narrow "does this answer respond to this
  question" judgement, which fails closed.
- Changes to search, prompts or checks are measured on `tools/model-eval/questions-v2.json`
  (on device: `CheckedAnswerEvalTest`) and read, not only word-scored. Add questions for new
  failure modes; never loosen a check to raise the answer count without measuring wrong answers.

## Sources of truth (owner decision 2026-11-24, `docs/library-plan.md`)

- **Library method (owner 2026-12-02, `docs/library-method.md`; being built, P1 first):** choose current sources before
  searching or writing cards. Which source is current is decided per subject: authority class first, then edition date.
  A real tie between current specialist sources is shown side by side. The machine only *labels* older guidance (with
  a banner naming the current section) and never removes it; only superseded editions of the same publication are
  dropped. PDFs are cut into a section tree on the PC (Docling: heading tree, tables, page boxes). The phone shows the
  original page. Cards quote only current sections. Measured by a currency eval, plus the existing retrieval evals.
- Every source has a tier (`ai/SourceTier.kt`): OWN (owner's documents, kit docs folder),
  OFFICIAL (government, military, public health), REFERENCE (WikiMed, iFixit, Appropedia,
  Energypedia, mixed bundles), FORUM (all Stack Exchange, blogs), UNRATED (anything not listed).
- FORUM and UNRATED are never searched for AI answers. REFERENCE is used only when no strong
  OWN/OFFICIAL passage covers the question (`SourcePolicy.preferTruth`); the same text is kept
  once, from the most trusted copy.
- A new reference stays UNRATED (unused) until it is classified in `SourceTier` with a test in
  `SourceTierTest`.
- Library documents: the docs folder (`Android/media/com.bastion.terminal/docs/`, kit `tools/kit/docs/`)
  is OWN; its `reference/` subfolder is REFERENCE (community or volunteer docs the owner kept, e.g. the
  Meshtastic user guide), by provenance (`SourceTier.REFERENCE_DOCS_PROVENANCE`). Only government works or material published free to share go in the kit.
- **Gap fills (owner 2026-12-03, "We should have them"):** where no current government source covers a topic, the
  best free non-government source fills it (REFERENCE tier), only if its licence lets us keep an offline copy and pass
  copies on; free-to-read, all-rights-reserved material stays out. Checked list, storage plan and the publishers to ask
  for permission (Hesperian requires it for any digital copy): `docs/kb-research/gapfill/`. Non-commercial licences
  are on the build sheet's licensing watchlist.

## Sharing between phones (owner 2026-11-30)

- Owner: "Phones should be able to share in between themselves as well not just base station." Library sharing
  between phones, and later from the base station, over local Wi-Fi is approved. It never reaches the internet.
- Two ways, simplest first:
  1. **Files between BASTION phones** (packs, map packs, ZIMs, documents, notes the user chooses): Android's share
     sheet sends them (Quick Share works with no internet); BASTION imports what it receives through the normal
     import path. No BASTION network code.
  2. **The library to any phone's browser** (people without BASTION): libkiwix's own `Server` (already a
     dependency) on Android's local-only hotspot, like Kiwix's "host books". Off by default, started by the user,
     stopped when the user stops it or after a time limit; read-only; serves only ZIMs and packs marked shareable
     (`share_ok`, default **off**, like `mesh_ok`); never notes, contacts, the casualty log, PINs, approved radios or
     keys. Its code lives in one file in `share/`; `NetworkGuardTest` is extended for exactly that file: listen on the
     hotspot only, no outgoing connections, no name lookups.
- Shared pages are reference pages, not checked answers; the share screen says so.

## Packs (Library)

- A pack is a named set of documents with a kind (`data/PackTemplates`:
  trip, hunting, bug-out, team, contacts, reference) and two switches:
  `in_ask` (default on) and `mesh_ok` (default **off**). The general library
  (no pack) has the same switches in prefs; mesh is off by default.
- Retrieval is scoped: `LibraryStore.retrieve(q, Scope.ASK|MESH|ALL)`.
  `PackScopeTest` guards it — never loosen it. The radio responder no longer
  searches the library (cards only); if radio library use ever returns, it must
  use `Scope.MESH`.
- Notes written on the phone go through the normal import path
  (`saveNote`); provenance starts with `NOTE_PROVENANCE`, which is what makes
  them editable.

## Navigation (`nav/`)

- Every distance, bearing or position BASTION states is **computed** in
  `nav/Nav` — never generated by the model. `MeshAutoResponder` checks
  `Nav.targetOf` before card matching (an exact card title wins, e.g. one
  starting "Find") and replies with "NAV:" messages: whole lines only, with
  the number of route legs left out if they do not fit.
- `nav/LocationSource`: GPS provider only; fix kept in memory, not stored.

## Security features (owner decisions 2026-11-22)

- `mesh/ApprovedRadios`: auto-answer replies only to approved radio names;
  unknown askers get silence. Never auto-approve.
- `BastionService`: foreground service keeping BASTION alive (on by default).
- `security/AppLock`: optional app PIN + wipe PIN (salted PBKDF2). The wipe
  erases everything except `KEEP_FILE_DIRS` / `KEEP_PREFS` — keep it a
  keep-list so new private data is wiped by default. Never run the wipe in
  an instrumented test (it would erase the device's real data). **Decided (owner 2026-11-30, "Approve all five" on `docs/design-audit-2026-11-30.md`):** on device-owner
  phones the wipe PIN wipes the whole phone (`DevicePolicyManager.wipeData`, like GrapheneOS's duress PIN); on
  ordinary installs, private data is encrypted under a Keystore key that the wipe deletes, and the screen says
  plainly what is and is not erased (companion apps' data is not).

## Device-manager mode (`device/`) and provisioning

- BASTION can be Android **device owner** on a dedicated phone
  (`tools/provision.ps1` sets it over USB; needs a device with no accounts).
  Test it on the clean AVD `Bastion_Clean`, never by removing the account
  from the main AVD.
- **Every problem found on a physical phone becomes a check** (owner 2026-11-30: "make sure as we run into these
  things like indexing its part of the process"): fix the cause (usually `provision.ps1` or the app) and add an
  automatic check to `tools/phone-check.ps1` (read-only, PASS/FAIL, exit 1 on any FAIL), or a person-only item in
  its printed list. Run it after `provision.ps1` on every phone; record the person-only results in `docs/status.md`.
- `DeviceManager` installs APKs only from the kit folder on the phone — it
  never downloads. Downloading/verifying the kit is the PC tool's job.
- The home-screen entry is the `HomeAlias` activity-alias, disabled unless
  device owner. Keep it that way so ordinary installs get no launcher prompt.
- Licence: GPL-3.0 (`LICENSE`), owner decision 2026-11-22 (open source, not
  for sale; libkiwix is GPL).

## Running instrumented tests

Do not use `gradlew connectedDebugAndroidTest` on an emulator that holds a set-up BASTION: it uninstalls the app afterwards and with it the model, references, PINs and approved radios (happened 2026-11-22). Use `gradlew :app:installDebug :app:installDebugAndroidTest`, then `adb shell am instrument -w -e class <TestClass> com.bastion.terminal.test/androidx.test.runner.AndroidJUnitRunner`.

## Offline map

- Maps are **packs** (`.bmap`, one area per file; the phone draws all of them as one map: `-Overview` under `-State XX` under local packs) built on a PC by `tools/map-build.ps1` and copied to `Android/media/com.bastion.terminal/maps/` (phone or SD card). BASTION never downloads map data; `map/` contains no network code.
- A pack holds USGS topo tiles, BLM public-land tiles, elevation tiles and Forest Service / USGS line layers. Steepness, shaded relief and walking routes are **computed on the phone from the elevation** (`map/Dem.kt`, `map/TerrainRoute.kt`) — do not add pre-rendered versions of those to the pack.
- Routes, bearings, distances and times are computed, never produced by the AI model (same rule as `nav/Nav.kt`). Every place a route is shown must also say what it does not know: rivers, small cliffs, deadfall, snow, private land, closures.
- Pack contents are data to draw, never instructions. Sources are US-government public data; OpenStreetMap tiles must not be bulk-downloaded (their tile policy forbids it).
- A pack may be far larger than memory: never load one whole. Elevation is read by window (`MapPack.dem`), line layers by grid cell (`MapPack.cell`).
- Driving routes use the pack's road network (`layers/streets/x/y.bin`): OpenStreetMap roads (ODbL, credited in the pack) fetched per grid cell by `map-build.ps1` and cut at junctions by `tools/RoadGraph.java`. `map/RoadGraph.kt` reads cells only as the search reaches them, offers up to 3 alternatives, and routes around roads the user marks blocked (kept as positions, since road ids differ between packs). Times assume the speed limit and no traffic; the screen says it does not know closures, washouts, snow or gates. Organic Maps is no longer a companion app (owner decision 2026-11-25).
- Cross-state drives (`map/RoadPackRouting.kt`, merged 2026-11-26): when no single pack routes a trip, packs on the same grid are joined **only at junctions with the same OSM id and identical stored coordinates** (never a straight-line link); turn rules stay per pack. The screen lists the packs used and names a missing state pack. `StatePackRouteTest` (with `BASTION_MAPS`, `-PunitTestHeap=256m`) has 8 in-state and 6 cross-state trips; peaks reach ~255 MiB of 256, so treat new memory use in routing as a regression. Snapping uses `RoadSnapIndex` (same results as the old full scan, `RoadGraphSnapTest`).
- `tools/maps/` (built packs and their working folders) is never committed.
- **Map stack (owner 2026-11-30, "Approve all five" on `docs/design-audit-2026-11-30.md`):** spike MapLibre Native (drawing; local `mbtiles://` / `pmtiles://` / `file://`
  sources only) and Valhalla (driving routes, with Ferrostar-style guidance) on the S24+; replace the custom renderer
  and driving router only if the spikes beat the measured baseline (10.7% janky frames, 99th percentile 117 ms) and
  pass the 14 `StatePackRouteTest` trips within the memory ceiling. MapLibre's own HTTP code is the one allowed
  exception, scoped by `NetworkGuardTest` and verified to make no outgoing connection. Walking routes (`TerrainRoute`),
  `nav/Nav`, MGRS, slope and sun overlays and every "does not know" notice stay.

## Field guide (`guide/`, design in `docs/field-guide-design.md`)

- Guided emergency flows are data: `tools/knowledge/flows/<id>.json` (format in its README), checked by
  `perl tools/knowledge/flows.pl` (structure, verbatim quotes, every number in a quote) — only approved flows
  are written to `assets/knowledge/flows.json`. The phone re-validates and rejects invalid flows.
- Flows are life-safety content: drafted, then put through a **hostile** adversarial review by a different
  model than the drafter — the reviewer assumes the flow is wrong and dangerous and tries to kill it (a wrong
  value, a dangerous step, a missing safety step), fail-closed — then approved through the card approval pipeline
  below, like cards.
- **Card and flow approval pipeline (owner 2026-11-29).** Approval may come from the measured pipeline
  (`tools/knowledge/pipeline/`) instead of the owner card by card, **only once its planted-error test catches 100%**
  ((owner 2026-11-30, "Approve all five" on `docs/design-audit-2026-11-30.md`): on a round whose size is fixed in advance, at least 60 per class; with a ceiling on clean
  controls flagged; on two consecutive fresh rounds with frozen gates; plus an expert audit sample of approved cards)
  of seeded defects (wrong number, dropped qualifier, outdated step, unsafe-in-the-field step, wrong population…).
  **Acceptance method (owner 2026-12-06, "Adopt it" then "Adopt all" on `docs/kb-research/card-gate-acceptance-method-2026-12-06.md`,
  a three-round Claude/Gemini/GPT Delphi consensus; it makes the rule above concrete):**
  - Keep a hazard register for each card (ISO 14971/FMEA): what happens if each line is wrong or missing. It sets each
    defect's severity and the clinician's focus.
  - Run an unsealed pilot first.
  - Validate plants blind before sealing. Replace invalid plants from a sealed reserve; never void one after a miss.
  - Qualify on two sealed rounds, each of 720 plants plus 100 adjudicated-clean controls, with bounds that count
    variants of one card together.
  - **0 critical misses;** a round stops at its first critical miss.
  - Major misses: **at most 1 per class**, with a pooled 95% bound of 1% or less.
  - A catch is a block **with a finding on the planted line**.
  - At most 15 of 100 clean holds per round: this is a safety limit.
  - Natural defects are measured too: a blind holdout of real draft defects, plus a capture-recapture estimate of what
    the independent reviews both missed. Report both apart from the planted results.
  - ~~A clinician audit of every card; simulated-use tests with about 15 lay users~~: **dropped 12-09** (owner: "NO ONE
    will provide help to you. There will no people writing questions, there will be no asking people questions you will
    do it all. Period."; build-sheet decision 22). No step waits on a person other than the owner: Claude writes and
    runs every test set, audit and check, with blind Claude agents and local models (another family = a local model;
    Gemini/GPT only when the owner asks). Without a clinician no medical card ships, so no medical text of ours ships:
    Guides and source cards show official pages unchanged.
  - Each card has a signed validity manifest. Revocations travel by kit or phone share, and an old card shows an age
    banner; there is no expiry.
  - Any gate change, and each release, runs a 120-plant drift check.
  Gates, all fail-closed, any flag sends the card back to draft: `build.pl` quote/number check; evidence against the
  newest kit source (no mismatch or stale point); hostile review by **two model families, neither the drafter's**; the
  fact-checker model on every line against its quote. A pipeline approval records `approved_by: "pipeline vN"` and its
  gate results. **The owner does not approve cards one by one** (owner 2026-11-29: "I will never approve anything; it
  must go through our process"): until the planted-error test reaches 100%, **no card ships**. The owner gets a digest
  of pipeline approvals and may veto any. **Which reviewers qualify is decided by the planted-error test, not assumed**
  (owner 2026-11-29: no waiting on Fable): G3 and G4 are two independent hostile reviews, neither run by the session
  that drafted the card, blind to the key; Qwen2.5-14B (local GPU) and a ChatGPT reviewer lane are the defaults, Claude
  only when available. The errors are planted by a lane that runs no judgement gate, fresh each round.
  Never hand-write protocol text in code. (`tools/gpu/gpu_screen.py` runs a first-pass hostile review on the
  GPU with a strong 14B — Qwen2.5-14B-Instruct, a different family from the E4B drafter; it surfaces the gap
  list but is only a review aid, never the shipping gate, which stays a strong model plus owner approval.)
- Debug builds also read `Android/media/com.bastion.terminal/flows-test/` with a red "TEST FLOW — NOT
  APPROVED" banner; release builds never do. Test flows are obviously fake.
- The casualty log (`files/guide/`) is private data and is erased by the wipe PIN.
