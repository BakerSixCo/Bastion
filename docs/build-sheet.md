# BASTION Build Sheet — Android pivot (source of truth)

**Date:** 2026-11-21. **Supersedes** the hardware-kit sheets now in
[archive/](archive/) (12V DIY build; KISS three-module build). This pivot
replaces the mini-PC terminal with an Android phone. The physical kit
concepts that survive (case, owned power, nested-bag EMP doctrine) return at
Milestone 4; nothing here re-opens the discarded 12V bus or home automation.

## Reconciliation with the previous sheets

| Old element | Disposition |
|---|---|
| Mini PC terminal (MeLE/N150, Pelican 1500) | **Replaced** by an Android phone (model not yet selected) |
| Jackery 300-class + SolarSaga 100W | **Owned** (confirmed by owner, 30 Jul 2026 session). Kit power module; the phone runs on its own battery |
| Starlink Mini | **Owned** (same confirmation). Optional uplink, own case; irrelevant to field-mode software |
| Baofeng/Wouxun handhelds, RTL-SDR v4, switched USB hub (Wio Tracker L1 Pro: 2 ordered, see Hardware) | **Planned, not verified owned.** Verify inventory before any test that assumes them |
| Kiwix / local AI / library | **Carried over** as Android components (see reuse assessment) |
| Home Assistant / home agent / N.O.M.A.D. stack | **Dropped** — out of scope |
| Nested Faraday-bag EMP doctrine | **Carried over** as a physical requirement; never a software claim |

## Current requirements (phone-centered)

1. Local AI assistant running on the phone (Milestone 2).
2. Offline reference library stored on the phone; search grounded in it with
   sources the user can open (Milestone 1 — in progress).
3. Offline mapping alongside ATAK/TAK (Milestone 3).
4. Meshtastic messaging + location via external LoRa hardware (Milestone 3).
5. Practical UI that can become a repeatable kit/install package (Milestone 4).
6. Field functions work with no internet, no cellular, no companion computer.

## Software choices (current)

| Component | Choice | Status |
|---|---|---|
| App | Native Kotlin + Jetpack Compose, package `com.bastion.terminal` | Scaffolded; see status.md for build evidence |
| Toolchain | Gradle 8.14.3 (wrapper) · AGP 8.7.3 · Kotlin 2.4.21 · Compose BOM 2024.12.01 · min SDK 29 / target 35 | Pinned in `android/gradle/libs.versions.toml` (Kotlin raised from 2.1.0 for LiteRT-LM, 2026-11-21) |
| Library index | SQLite FTS4, on-device; originals preserved + SHA-256 provenance | Implemented (v0.1) |
| Packs | Named sets of documents with fill-in templates (trip, hunting, bug-out, team, contacts, reference), an on-phone editor, and per-pack "Use in Ask" / "Answer over the mesh" switches (mesh off by default, including the general library) | Implemented 2026-11-22; tested on emulator incl. a mesh question answered from a pack |
| Import formats | `.txt`, `.md`, **PDF** (text layer, PdfBox-Android 2.0.27.0, Apache-2.0), **EPUB** (spine order) via SAF picker; original kept, extracted text indexed | Implemented 2026-11-22; tested on emulator (`DocImportTest`). No OCR: scanned PDFs are rejected with a clear message |
| Offline guarantee | Works with no internet; never connects to the internet. INTERNET is declared only for the loopback link to Meshtastic's local TAK server (owner decision 2026-11-22, replacing "no INTERNET permission"); enforced by code + `NetworkGuardTest`, not by Android | Implemented |
| Local inference | **Provisional: Google LiteRT-LM 0.19.1** (official Kotlin artifact; MediaPipe LLM Inference is maintenance-only; MLC-LLM dropped). Behind the `LocalModel` interface; **llama.cpp** (GGUF via JNI) is the fallback adapter if model choice requires it | Spike works on the emulator (2026-11-21, see status.md); final after physical-phone measurements. Compute setting Auto (GPU with a one-token warm-up, else CPU) / GPU / CPU — emulator falls back to CPU; GPU untested on hardware |
| Model | **Provisional: Gemma 4 E2B** (`litert-community/gemma-4-E2B-it-litert-lm`, file `gemma-4-E2B-it.litertlm`, 2,588,147,712 bytes, **Apache-2.0**, not gated). User-imported, never bundled. Smaller fallback for 4 GB phones: Gemma 3 1B (Gemma license — review before use) | Emulator: ~1.5 GB app RAM; phone numbers pending |
| Retrieval for AI answers | Paragraph-aligned passages (DB v2) ranked by BM25 × coordination + query-term coverage, from FTS4 `matchinfo` | Implemented 2026-11-21; 13/13 on `RetrievalEvalTest` |
| Embeddings/reranking | **Guides only:** EmbeddingGemma 2 740M (`embeddinggemma-2-740m.litertlm`, 484,622,336 bytes, **Apache-2.0**) on LiteRT-LM 0.19.1, CPU, ranks Guides page names (never page text); a managed asset copied by `provision.ps1`, never bundled or downloaded. Library search stays lexical | Won guide-challenge-1 on the PC (12-08); phone = PC on 578/578 golden cases, tested on emulator; S24+ not yet |
| Offline reference in AI answers | libkiwix 2.7.0 reads every Kiwix ZIM in BASTION's folders (phone storage + SD card); ZIM full-text search → article text → same chunking/BM25 as the library; cited articles open in BASTION's reader | Implemented 2026-11-21; tested with WikiMed (Wikipedia Medicine, 1.0 GB) on the emulator; exact-title lookup + section-aware ranking, 14/14 on `ZimRetrievalEvalTest`. Field target: `wikipedia_en_top1m_nopic` (16 GB) or full English |
| Mesh (M3) | Meshtastic app owns the radio; BASTION sends via Android text share (`MeshBridge`), user presses Send in Meshtastic. Receiving: BASTION reads Meshtastic's message notifications (`MeshInboxService`; user grants notification access; no network/Bluetooth permission), since Meshtastic 2.8.4 exports no third-party service. PC dev: two simulated nodes in WSL (`tools/meshsim`) | Send, inbox and the ask-over-mesh loop tested on emulator against simulated nodes 2026-11-22; no real radio yet |
| TAK / units (M3) | BASTION connects directly (loopback, mutual TLS) to the Meshtastic app's local TAK server; shows units + TAK chat and sends TAK chat. The separate "BASTION Link" app was merged in at the owner's decision | Tested on emulator with simulated nodes 2026-11-22; real ATAK users and radios untested |
| Companion apps | Kiwix Android, ATAK-CIV, Meshtastic — detected & launched (Organic Maps dropped 2026-11-25: BASTION's map now does driving routes); Kiwix's own ZIMs are not shared with BASTION (scoped storage), so a ZIM is placed in BASTION's folder too | v0.1 detects/launches |

## Hardware (owned vs. undecided)

**Owned:** Jackery Explorer 300-class + SolarSaga 100W panel, Starlink Mini
(each with case), iPhone (owner's current phone — possible second comms
endpoint later, subject to its actual TAK/Meshtastic app capabilities).

**Ordered 2026-11-26 (owner; used, via Swappa), in transit:**

| Role | Phone | Price | Notes to check on arrival |
|---|---|---|---|
| 12 GB kit phone | Samsung Galaxy S24+, 12 GB RAM / 256 GB, black | $374 | Chip (U.S. units are Snapdragon 8 Gen 3; others Exynos 2400); Android/One UI version; GPU (OpenCL) backend; Gemma 4 E4B fits; factory reset, no Google or Samsung account before device-owner setup. No microSD slot. |
| 8 GB test phone | Google Pixel 9a, 8 GB RAM / 256 GB, Iris | $370 | Tensor G4; whether the GPU backend loads or BASTION falls back to CPU; Gemma 4 E2B at the 8 GB floor. No microSD slot. |

LoRa radios for Meshtastic: ordered 2026-11-26, in transit: **2× Seeed Wio Tracker L1 Pro** (owner 12-01; nRF52840 +
SX1262, GPS, OLED, battery, case, Meshtastic pre-installed). Verify hardware, firmware and US 915 MHz region before
configuring. The first tests on them replace "simulated radio" with "tested on named physical hardware". Plan
(12-01): they are the phones' Bluetooth radios (Meshtastic app + TAK); pod development starts by plugging one into the
S24+ over USB while the Meshtastic app is disconnected from it, the other as the far radio. The full setup (both
paths at once on each phone) needs two more pod radios (same model) and USB-C data cables, bought once the pod software
passes on one. The L1 is not on Reticulum's RNode list: a Reticulum test needs a listed board (e.g. RAK4631).

Neither phone has a microSD slot: references, maps and models go in the 256 GB internal storage
(enough for the current kit: about 12 GB of references, 2.6 GB model, state map packs of 0.8–1.7 GB
each). The SD-card checks in decision 9 need another phone.

**Not purchased / not decided:** GMRS handhelds, RTL-SDR, rugged phone case.

**R&D buy scope (owner decision, 2026-11-22):** only the phone and the
mesh/ATAK hardware for now — nothing else until R&D says otherwise.
- **Dedicated device (owner, 2026-11-22):** the BASTION phone is not a daily-use
  phone. Keep it in airplane mode except during setup and updates; this is why
  one app holding the loopback-only network permission is acceptable.
- **Phone:** cheapest phone that meets the floor — **not a flagship**
  (owner decision, 2026-11-22). Floor: ≥8 GB RAM (12 preferred), Android 10+
  64-bit, a mid-range chip (Dimensity 7300 / Snapdragon 6 Gen 3 class or
  better), microSD slot preferred, 6.5"+ screen. Candidates: CMF Phone 2 Pro
  (8/12 GB, microSD), Moto G Stylus 2025 (8 GB, microSD, IP68), or a used
  12 GB flagship from 2022–23. The floor is a judgment from emulator numbers;
  the phone pass decides whether it holds.
- **Meshtastic:** two LoRa nodes (Wio Tracker L1 Pro candidate; US 915 MHz)
  so messaging can be tested end to end; the owner's iPhone can drive the
  second node via the Meshtastic iOS app.
- **ATAK:** software only (ATAK-CIV, free); no hardware to buy.
- Deferred: power bank, Faraday bags, GMRS, RTL-SDR, rugged case.

**Budget posture:** historical kit budgets ($900–1,300 KISS; $3,050
discarded DIY) are context, not an approved phone or dev budget. Phone
recommendation comes with measured workload numbers at the end of
Milestone 2.

## Open decisions (tracked)

1. Phone model/RAM/storage/Android version/quantity — R&D phones ordered 2026-11-26 (Galaxy
   S24+ 12 GB, Pixel 9a 8 GB; see Hardware). The kit phone model and quantity are decided after
   both have been measured.
2. Inference runtime + model + licensing — M2. Provisionally LiteRT-LM +
   Gemma 4 E2B (Apache-2.0); confirm on the physical phone (CPU vs GPU).
3. ZIM-wide search vs. selected imported documents first — current answer:
   selected documents first; ZIM retrieval is its own capability.
4. Depth of ATAK/Meshtastic integration in first release — M3.
5. BASTION as launcher — not now; revisit after M3.
6. Voice in/out — optional later investigation.
7. Distribution beyond prototype APK (store/sideload/kit image) — M4.
8. Custom ROM — not selected; requires a demonstrated need. Owner asked about GrapheneOS (2026-11-30). Claude's recommendation: keep BASTION built for stock Android, and test GrapheneOS on the Pixel 9a (the S24+ cannot run it): stronger whole-phone duress wipe, USB data lock, no Google services by default, per-app network switch. To check on the phone: BASTION's native libraries under its hardened memory allocator, ATAK, Quick Share (likely needs sandboxed Google Play), and two defaults that would break field use (auto-reboot after 18 h locked stops auto-answer until unlocked; USB data off while locked would cut a future pod). **Owner 2026-11-30: no** (asked "Should we put GrapheneOS on the Pixel 9a as a test phone?"); stock Android stays.
9. **Compatible-device list** (owner, 2026-11-26) — to be published with the kit (M4) and grown
   from phone passes. Three tiers, each labelled like any result: **Verified** (named phone, tested:
   model loads and answers, ZIM search, maps and routing, GPS, Meshtastic text share and inbox,
   ATAK-CIV installs, device-owner setup, SD card), **Expected** (meets the floor, not tested),
   **Not supported** (with the reason). Hard requirements already set by the code: Android 10+
   (`minSdk 29`), 64-bit ARM (`arm64-v8a`; no 32-bit build), GPS, Bluetooth LE for the Meshtastic
   app; storage for the 2.6 GB model plus about 1 GB free to start it (measured on the emulator) plus
   references and maps (microSD preferred). Judged, to confirm on phones: ≥8 GB RAM (12 GB for
   Gemma 4 E4B), a mid-range chip, OpenCL GPU optional (CPU fallback). Per-phone measurements to
   record: model load time, tokens/s, app RAM, battery per hour, routing time on a state pack.
10. **JS8Call over HF: maybe** (owner 2026-12-11, "Log it as a maybe"; not planned, not started). This is long-range
    text over HF radio, hundreds to thousands of miles with no infrastructure, beyond Meshtastic's range.
    - JS8Android, the official Android port of JS8Call, has had stable releases since 2026-09. It is GPL-3.0 and
      published as GitHub APKs, so it needs no Google account.
    - It sends and receives, and it controls the radio over USB.
    - It has no API for other apps: no share target, and no local API like the desktop version's.
    - If taken up, follow the reuse rule. Add it as a kit companion app (like Meshtastic and ATAK), test it on the Pixel
      9a with a real radio, and ask upstream for a share target or API before any BASTION code. Do not embed the engine.
    - Needs:
      - an amateur licence to transmit (in the US, General for the usual JS8 frequencies; Technician only on 10 m);
      - an HF radio, such as a (tr)uSDX, and a wire antenna;
      - the owner's OK to download the APK.
    - Limits:
      - no encryption on amateur bands, so all traffic is public;
      - slow, about a minute per short message;
      - the phone's one USB-C port is shared with the planned radio pod.

## Licensing watchlist (for resale ambitions)

To review before bundling anything: model licenses (per-model), ZIM content
licenses (CC-BY-SA for Wikipedia and friends), map data (ODbL for OSM),
ATAK-CIV distribution terms (TAK.gov), Meshtastic (GPL-3.0 app — launch/
integrate via supported interfaces, don't embed), Kiwix (GPL-3.0 — same).
A public download is not automatically commercial-redistribution rights.

**Non-commercial gap fills (2026-12-03, `docs/kb-research/gapfill/`):** current OpenStax books are CC BY-NC-SA 4.0
(only retired editions are still CC BY; checked on OpenStax's catalogue API), Hesperian's books and *Where There Is No
Animal Doctor* may be copied only free or at cost, the Honey Bee Health Coalition Varroa guide and CORE Econ are
CC BY-NC-ND, and PhET became CC BY-NC on 2026-03-29 (PhET counts institutional distribution programmes as
commercial). Fine while BASTION is free and not sold (GPL-3.0, owner 11-22); they would have to come out of any kit
that is sold. Card text adapted from a ShareAlike source carries that source's licence.

**Non-commercial library sources (2026-12-04, `findings-overrides-1`):** WHO's current guidelines and charts are
CC BY-NC-SA 3.0 IGO (F0120 malaria guidelines, F0197 growth-standard charts), FAO's INFOODS databases and guides are
non-commercial (F0522), and the WEDC latrine guides carry WEDC's free-copy permission (non-commercial, credited).
Borden Institute books (F0015, F0016, F0025, F0032, F0397) keep their copyrighted figures all rights reserved: check
them before a pack is shared between phones. Pre-2016 WHO books whose imprint reserves all rights are left out even
where WHO's repository page shows a CC licence (F0191, as F0110, F0204, F0223), until WHO confirms.

## Owner decisions, 2026-11-22 (asked one by one)

| # | Decision | Answer |
|---|---|---|
| 1 | BASTION uses the phone's GPS location (adds the location permission) | **Yes** — needed for navigation, map, sharing own position |
| 2 | Who may query the AI over the radio | **Approved radios only** (allow-list; unknown radios get no answer) |
| 3 | Run in the background permanently (foreground service + permanent notification) | **Yes** — dedicated device |
| 4 | Emergency wipe (duress PIN erasing library, packs, inbox, TAK certificates) | **Yes**, optional, off until set |
| 5 | Voice between team members | **Keep the plan**: Meshtastic text/positions, GMRS voice, OpenMANET later |
| 6 | AI model | **Middle ground**: support two models side by side (small/fast for radio answers, larger for on-phone Ask); pick the larger model after phone measurements |
| 7 | Audience | **Team now, product later** — no shortcuts that would block selling it (licences, signing key, setup polish stay on the list) |

Also discussed: **BASTION as the OS.** Recommendation accepted in principle:
(1) BASTION as the home screen, (2) BASTION as Android *device owner* on the
dedicated phone (installs/updates companion apps, grants their permissions,
locks the phone to chosen apps, enforces airplane mode, can wipe) — both on
stock Android, after the real-phone pass. A custom ROM only if selling
multiple units and level 2 hits a wall (GrapheneOS is Pixel-only; patching
burden). Emulator graphics: ATAK crashes in every hardware-GPU mode on this
PC, so the emulator runs software graphics when ATAK is needed.

**Device-manager mode approved (owner, 2026-11-22):** BASTION as Android device
owner on the dedicated phone — home screen, installs/updates companion apps,
grants their permissions, locks the phone to chosen apps, enforces airplane
mode, can wipe. Stock Android; needs a one-time factory reset per phone.

Build queue: ~~location + team navigation~~ (done) → approved-radio list →
always-on service → two-model support → wipe PIN → device-manager mode →
offline map → missed check-in alarm → structured reports → pack sharing.

**Provisioning decision (owner asked for the single best option, 2026-11-22):**
an **offline kit built by a PC setup tool**. The tool (on a PC with
internet) downloads BASTION + companion apps at pinned, tested-together
versions, the AI model and reference/map data, verifies each against a
known SHA-256, then over USB enrols the factory-reset phone with BASTION as
device owner, copies the kit and installs everything silently. The phone
itself never connects to the internet; updates = run the tool again. Not
chosen: a hand-assembled kit (error-prone) and a phone-side online setup
mode (breaks "never connects to the internet", fails once the internet is
gone). Before selling: licence review for redistributing companion apps
(Meshtastic/Kiwix GPL-3.0; ATAK-CIV terms). Inside-app settings that device
owner cannot press (e.g. Meshtastic's TAK server switch) stay guided steps
unless those apps add managed configuration.

**Open source (owner, 2026-11-22):** BASTION will be open source, not sold —
GPL-3.0 (`LICENSE`). The setup tool downloads companion apps and data from
their official sources rather than redistributing them. To confirm before
publishing: libkiwix's exact licence, ATAK-CIV's public-release terms, a
notices page listing bundled libraries, and trademark-safe wording ("works
with Meshtastic and ATAK").

## Owner decisions, 2026-11-25

- **No base station** (owner, same day): a laptop base station with a larger model was proposed and rejected —
  the AI stays on the phone. Radio users without BASTION are served by a BASTION phone (auto-answer).
  Order: ChatGPT review fixes → field-guide design (topic tree, figures, AI picks topics) → field guide.
- Radio answers are for people without BASTION; cards go over radio only as approved short versions.
- Organic Maps dropped; BASTION's map does driving routes (`docs/navigation-design.md`).
- ChatGPT may be used as a read-only reviewer (`docs/chatgpt-review-tasks.md`); building side by side later.

## Owner decisions, 2026-11-30

- **Sharing between phones** approved over local Wi-Fi (CLAUDE.md "Sharing between phones"): files BASTION to
  BASTION through Android's share sheet; the library to any browser through libkiwix's own server on a local-only
  hotspot, `share_ok` default off. Never internet.
- **Field radio pod (eventual, not now; not the base station):** the owner is open to a custom LoRa radio in a 3D-printed
  case, with other radio parts, attached to each phone by **cable or Bluetooth** to add capabilities. Until it is
  designed and decided: radio and sensor access stays behind small interfaces with emulator test doubles; the
  Meshtastic rule is unchanged (BASTION never takes over the Meshtastic app's radio; a pod radio would be a separate
  radio). Cable first is the default proposal (no pairing, no Bluetooth permission); Bluetooth needs its own documented
  decision. Open decision 10 below.
- **Garmin inReach:** the owner plans to buy one (2026-11-30). Satellite SMS as a BASTION channel stays on hold (CLAUDE.md) until the owner approves a specific use; the proposed first use is handing text to the Garmin Messenger app for the user to send. Model and plan: owner's choice; Claude suggested the inReach Mini 3.
- **Reticulum** is under evaluation (`reticulum-eval-1`), including as the pod's radio protocol (RNode firmware).

10. **Field radio pod** (owner 2026-11-30, eventual): which radios and sensors (LoRa with RNode or Meshtastic firmware,
    better GNSS, receive-only SDR for NOAA Weather Radio alerts, environment or radiation sensors, battery), cable or
    Bluetooth, case, cost and licensing (915 MHz ISM is licence-free within power limits; GMRS and ham transmit need
    licences). Study first (`field-pod-study-1`), after the phone MVP work in progress.
11. **Wi-Fi between phones** (owner 2026-11-30, reserved for later): "let's reserve WiFi between phones for later
    that would be a good way to transfer in the fields." Not approved yet; BASTION adds no phone-to-phone network code
    beyond the approved read-only library server (CLAUDE.md "Sharing between phones"). Until LoRa radios arrive, mesh
    tests use the PC's simulated radios over the USB cable.
12. **Kit from phone to phone** (owner 2026-11-30, later): set up a new phone from another BASTION phone, no PC.
    Files (apps, models, ZIMs, documents) can already move by Android's share sheet into BASTION's normal import; the
    device-manager role is the PC-only step today (`adb dpm set-device-owner`). Android's welcome-screen QR setup could
    replace it, with the first phone serving BASTION's APK on its local-only hotspot; that is phone-to-phone Wi-Fi
    (decision 11), so it waits for that decision.
    - **Owner idea (12-02), for decisions 11 and 12; design note only, nothing approved:** "Can I host the install
      files on a phone and share via hotspot to other phones that don't have the applications?" A BASTION phone would
      serve the app files (BASTION, Meshtastic, Kiwix, F-Droid; ATAK-CIV only if its licence allows passing it on) to
      nearby phones over its local-only hotspot, with no PC and no internet.
      1. **Status:** deferred with decision 11 (reserved for later); needs an explicit owner decision before any code.
      2. **Works today, no new code** (prefer these maintained tools first): Android's share sheet (Quick Share) sends
         app files with no internet; F-Droid's Nearby swap (F-Droid is in the kit) shares installed apps over local
         Wi-Fi or a hotspot, and a phone without F-Droid can fetch it from a QR code or a browser address.
      3. **If BASTION builds it later,** it follows the approved library server's rules: local-only hotspot, started by
         the user, off by default, stopped by the user or a time limit; read-only, never connects out, no name lookups;
         serves only kit files whose SHA-256 matches `tools/kit/sources.json` or the kit manifest; all code in one file
         in `share/`, with `NetworkGuardTest` extended to exactly that file; never serves notes, contacts, the casualty
         log, PINs, approved radios or keys.
      4. **The receiving phone's user installs each app** (allowing "Install unknown apps"); BASTION never installs on
         another phone.
      5. **Device manager on the new phone** still needs the PC (`adb`); the welcome-screen QR setup with the first phone
         serving BASTION's app file is decision 12 and waits for decision 11.
      6. **Licences:** GPL and Apache apps may be passed on; ATAK-CIV has its own licence agreement, to be checked before
         it is ever served.
13. **Design audit decisions** (owner 2026-11-30: "Approve all five", `docs/design-audit-2026-11-30.md`; rules in
    CLAUDE.md): (a) spike MapLibre Native + Valhalla and replace the custom renderer and driving router if they beat
    the S24+ baseline and the 14 route trips; (b) the USB pod with Meshtastic's client API is the standard mesh path;
    (c) release key created now (`~/.bastion/`, not in git; the owner backs it up); (d) the wipe PIN wipes the whole
    phone on device-owner phones; (e) "zero wrong" rules are certified as measured bounds (≤1% at 95% on fresh sealed
    sets; planted-error rounds of fixed size, a control ceiling, two consecutive passes, an expert audit sample).
14. **Card gate acceptance method** (owner 2026-12-06, "Adopt it" then "Adopt all";
    `docs/kb-research/card-gate-acceptance-method-2026-12-06.md`, a three-round Claude/Gemini/GPT Delphi consensus; rules
    in CLAUDE.md):
    - a hazard register for each card;
    - an unsealed pilot, then blind plant validation;
    - two sealed rounds of 720 plants plus 100 clean controls, with cluster-aware bounds;
    - 0 critical misses, stopping at the first; at most 1 major miss per class, pooled bound 1% or less;
    - only located catches count; at most 15 of 100 clean holds;
    - natural-defect holdout plus capture-recapture estimate;
    - a clinician census, blind and seeded, with two clinicians on the highest-severity cards (owner to recruit);
      **dropped 12-09 (decision 22: no people)**;
    - simulated-use tests with about 15 lay users; **dropped 12-09 (decision 22)**;
    - signed validity manifest, revocation by kit or phone share, an age banner;
    - a 120-plant drift check.
15. **Chest-strap heart rate for pacing** (owner 2026-12-06, "I like the pacing part"; later, after the phone MVP;
    trinity review in `docs/kb-research/wearables-trinity/`):
    - **For:** the wearer only. A standard Bluetooth heart-rate chest strap (Heart Rate service 0x180D, for example
      Polar H10, Garmin HRM, Wahoo TICKR) shown on the wearer's own phone, with heart-rate zones for pacing on hard,
      hot days. A heart-rate trend could also go into the casualty log if the injured person wore one.
    - **Not:** no diagnosis, no group or area alarm (the trinity, 3/3: mostly noise), and no heart rate sent over LoRa.
      Wrist watches are not used (wrist readings are unreliable on the move; Apple Watch cannot feed Android).
    - **Needs first:** an owner decision on Bluetooth permission. Scanning only for the heart-rate service keeps the
      reason for the current "no Bluetooth" rule: BASTION never touches the Meshtastic radio. Heat-strain estimates
      from heart rate have mixed evidence, so they are shown as a pacing aid, never as a warning of illness.
    - **Related:** opt-in mesh buddy check-ins, approved as decision 16.
16. **Mesh buddy check-ins** (owner 2026-12-06, "Buddy check ins approved"; after the phone MVP; the trinity's
    recommendation for group safety, `docs/kb-research/wearables-trinity/consensus.md`; makes the "missed check-in
    alarm" in the 11-22 build queue concrete). Standard method: lone-worker check-in practice, where the monitor, not
    the worker's device, notices a missed check-in.
    - **Opt-in per trip:** the group agrees on check-in times and buddy pairs; the trip and hunting pack templates
      already hold a check-in schedule as text, and this makes it live.
    - **Sending:** "OK" and "Need help" are fixed notices, sent only on the user's tap, on the private channel, one
      whole message within `MeshBridge.MAX_BYTES`. A position is added only when the user chooses to share it, and it
      is computed (`nav/Nav`). A local reminder comes before each check-in time.
    - **Missed check-in:** the buddy's own BASTION notices that no "OK" arrived within the grace period, marks the
      person overdue and prompts the buddy to follow up. No phone sends anything by itself, so the person in trouble
      does not need to act.
    - **Recognized only by a fixed leading marker**, chosen at design time (standing symbol rule), never by guessing at
      wording. Received check-ins are data.
    - **Honest states:** "handed to Meshtastic" on the fallback path; delivery state only through the pod. A check-in
      that could not be sent is shown plainly.
    - **Privacy:** check-in records expire after the trip and are erased by the wipe PIN. No heart rate or other body
      data is sent.
    - **Not decided:** a local "are you OK?" prompt on no movement, with a cancel countdown (trinity 2/3; GPT
      advises no automatic distress alerts). Settle it against man-down device practice at design time. If it is
      adopted, it only prompts on the phone and never transmits by itself.
17. **Source cards** (owner 2026-12-06: "We are not giving advice we're providing information", "we need a tremendous
    more", then "No one is going to spend their time for free to review and I'm not going to pay anyone. Find a better
    solution"; design in `docs/source-cards-design.md`, not built). **Decided: no reviewers are assumed, and BASTION
    stops writing card text.** A source card shows one whole section of a current official publication, unchanged,
    with its source, edition and page; BASTION adds only the question wordings it answers. Standard method:
    extractive over abstractive text for high-stakes content, whole-topic reuse, a reference library's split (the
    publisher answers for the words, the library for the shelf). Code gates (verbatim, parse check against the PDF, whole
    with inherited context, stands alone, current, lay audience, rights) must catch 100% of planted defects. The phone
    never shows one card as the answer: the user picks from a short list showing source, audience and date, and
    "No matching source found" when nothing fits. That list is measured by menu recall and false matches, on publisher
    FAQs and negatives built to be not covered, never by model labels (trinity 12-06, `docs/kb-research/source-cards-trinity/`). The 55 written cards are rebuilt as source cards and
    retired; "without a clinician, no medical card ships" stays true because no medical text of ours ships. Radio
    sends a source unit only if the whole unit fits one message. Volunteer feedback is welcome, never required.
18. **Plain search, one list** (owner 2026-12-07: "just cut them up and use exactly what is there", then "Ask
    trinity"; `docs/kb-research/search-list-trinity-2026-12-07/`). Cards are found by plain word search (BM25 over
    heading path and text, no model): one list, strict hits first, an abstention floor, each entry showing which
    question words it lacks ("Not mentioned: spider"). Measured on tuning before any phone work: 131 of 158 lay-worded
    questions in the top 5; the floor is set on the 142 near-miss negatives and frozen before the holdout opens.
    AI-written question wordings (asks) and 19 lexical relaxations were measured and not adopted (`asks-1`, `matcher-2`).
19. **No chat model in release** (owner 2026-12-07, "Take it out", after `docs/kb-research/ai-role-trinity-2026-12-07/`,
    3/3). User documents are searched by the same plain search (SQLite FTS4), shown verbatim, labelled as the user's
    own; no AI writes answers from them. Release builds never import, load or call the chat model
    (`AiAnswerPolicy.chatModelAllowed`, `ChatModelGateTest`); radio card matching is code-only in every build (2/3).
    `provision.ps1` copies a model only with `-WithChatModel` (debug/eval phones). On-phone AI: speech in/out; an
    embedding model for ranking only if it beats plain search. **Open:** move LiteRT-LM (about 10.5 MB compressed, an
    estimated 29% of the release APK) to debug-only; whether decision 9's 8 GB RAM floor still applies without the
    model.
20. **Guides replace Ask** (owner 2026-12-07: "Proceed", after the make-it-work trinity of each family's top model,
    `docs/kb-research/make-it-work-trinity-2026-12-07/`, 3/3, and the PC test `docs/chatgpt-tasks/guide-test-1-report.md`).
    No trusted offline first-aid product answers free-text questions, so BASTION stops trying. The Guides tab is a
    table of contents of official pages:
    - It shows emergency tiles, then topics by area. Every page is at most 2 taps away, and a page opens only on the
      user's tap, whole and word for word.
    - Typed or spoken words only find topic names and page headings, and words no guide holds are named; it is never
      an answer. Any word may match. Since 12-08 (owner "Yes", `docs/chatgpt-tasks/guide-tuned-1-report.md`), a word
      on a fifth of the pages or more ("signs", "first aid") lists pages only with a rarer word (Elasticsearch's
      common-terms rule), so "signs of malaria" lists nothing.
    - "Search the library" (ZIMs and the user's documents) stays a separate screen, labelled as reference passages.
    - No model and no score floor. Decision 18's one-list matcher and its holdout are stopped. The 142 near misses stay
      as regression cases.
    - Measured on tuning: the right page is in the first 5 for 86% of lay question groups. For uncovered topics,
      pages are still listed 70% of the time, with "Words not in any guide: …" above them. The owner accepted this
      after trying the prototype.
    - **Open:**
      - Severe bleeding has no guide yet: its pages are PDFs, not yet cut.
      - Official aliases (MeSH, MedlinePlus "also called") are untested.
      - People test: none (decision 22, 12-09).
21. **Tags per page: the owner's design, being built** (owner 2026-12-03, then 2026-12-09).
    - The owner's words:
      - 12-03: "I want to use AI for understanding the context of a question and determine tag categories of the
        question. I want an "index" that live on the device … instead of giving an "ai" answer we produce the flash
        card with the actually information for them to read".
      - 12-09: "Each article could have a dozen or so tags based on key words that would be used. AI extracts context
        from a user into keywords that then match the tags with the best results first meaning if something match 5/5
        and something else is 4/5 then 5/5 would be displayed first but others would be displayed all the way down
        to a threshold."
    - **What went wrong.** Claude's 12-03 reply narrowed this, saying tags must not filter, but the design ranks and
      never filtered. Decision 20 (names only) then dropped per-page wordings without saying so. The sealed test of
      12-08 showed the cost: 80 of 166 lay situations.
    - **The trinity agreed 3/3** on build-time situation aliases (`docs/kb-research/guide-lay-fix-trinity-2026-12-08/`),
      which are the same idea.
    - **How it is built:**
      - On the PC, each page gets tags written from its own text by flagship models. A different family checks each
        tag blind, and that checker is tested with planted errors.
      - On the phone, the meaning model (EmbeddingGemma 2, already shipped) maps the user's words to tags. This is
        not a chat model.
      - Pages are ranked by how many tags match, rarer tags weighing more, and listed down to a cutoff.
      - Tags are never shown, and the page opens word for word.
    - **Measurement:** compared with today's search on situation descriptions written by a model family that wrote no
      tags. It ships if it is better with no more near misses.
    - **Measured on the PC (12-09, `tools/knowledge/guide-tags/`, phone's model and runtime).** Tuned on a Gemini dev
      set (342 everyday situations, 120 uncovered), so optimistic until a sealed test. Today's names-only search found
      the right page in the first 5 for 175 of 342 situations and left 81 of 120 uncovered ones empty. The setting
      being ported found 295 and left 86 empty, with no loss on the older tuning sets (exact page 85 = 85, same topic
      86 = 86, uncovered 18 vs 17, covered subject 86 = 86). Each part of the owner's design:
      - "a dozen or so tags" per page: **adopted** (966 tags, 12–20 per page, plus 487 situations; each has a verbatim
        snippet checked by code).
      - "5/5 before 4/5 … down to a threshold": **adopted**. Pages are ranked by matched tag words, rarer words
        weighing more; the ranking is fused with the meaning ranking (reciprocal rank fusion), because tag count alone
        pushed the right page out of the first 5 on 9 older questions.
      - "AI extracts context … into keywords that then match the tags": **changed, measured**. Matching each keyword
        to tags with the meaning model scored the same as plain word matching on the tags (293 vs 295 of 342) and needs
        about 10 more model runs per question on the phone, so the tags are matched by plain words. The meaning model
        still reads the whole question: it ranks pages alongside the tags and decides whether a page is close enough.
        That keyword path stays in `guide_tags.py` for re-testing.
      - Added: about 200 hidden "not covered" entries (CLINC150-style out-of-scope class). A page is listed only if the
        question is closer to it than to the nearest of them; without it, an uncovered question listed a page 111
        times out of 120.
    - **This replaces "names only" in decision 20, for tags.**
    - **Rule from this (trinity 12-09, Claude):** no owner idea is narrowed or dropped without a line here in the
      owner's own words, marking each part adopted, changed or dropped, with the evidence. A part dropped without a
      measurement is "untested", not "rejected".
    - **Sealed test, 12-09 (guide-challenge-2, `docs/chatgpt-tasks/guide-challenge-2-report.md`; tested on the PC).**
      Uncovered topics were written by Gemini; lay situations and details by local Qwen2.5-14B; two blind Sonnet
      auditors checked them; no people. Each part of the owner's design:
      - Tags, and "5/5 before 4/5": **confirmed.** The right page came first-5 for more lay situations: 153 vs 141
        of 158 (13 better, 1 worse, p = 0.0009).
      - "Down to a threshold": **failed the near-miss rule.**
        - For topics no page covers, a page was listed more often. Nothing was listed for 102 of 222 topics (the
          hybrid: 142). Honest results: 195 vs 222.
        - 4 fewer details passed: 57 vs 61 of 67.
      - So by the pre-registered rule, the phone went back to the names-only hybrid. The tag code is kept (phone:
        5ac015e3).
    - **Next (Claude's call):** keep the tags for ranking, and use the hybrid's certified threshold to decide whether
      anything is listed at all. Measure it on the unsealed sets, then on a fresh sealed set (guide-challenge-3, same
      writers). The blind tag check by local Qwen2.5-14B is still to do.
    - **How to fix the threshold (owner 12-09: "How do we fix it? Ask trinity flagship";
      `docs/kb-research/tags-fix-trinity-2026-12-09/`):**
      - **3/3 on the causes.** Tags inflate each page's best cosine. The tag-word door lowers the bar on shared symptom
        words. Tag words silenced "Words not in any guide". The decoys do not cover fresh topics.
      - **3/3 on the method.** Decide listing and order separately. The warning words come only from the official pages.
        Any new threshold is set by risk control on held-out writers.
      - **guide-challenge-3 tests "revised" as planned.** On dev it is 54 lines better than the hybrid and 0 worse.
      - **guide-challenge-3 (opened 12-09, tested on the PC; `docs/chatgpt-tasks/guide-challenge-3-report.md`).**
        - Revised found the right page for more lay situations: 129 vs 123 of 139 (6 better, 0 worse, p = 0.016).
        - Nothing listed was tied at 138 vs 138 of 218, and detail was 58 vs 57 of 60.
        - It failed on uncovered honest: 197 vs 214. So by rule 2 the phone keeps the hybrid.
        - The gap was a scoring bug. The judge read revised's Snowball stems with another stemmer. Post hoc, judged with
          its own stemmer, revised scores 214. The judge now refuses a search that does not name its stemmer
          (`test_honest.py`).
      - **guide-challenge-4 (opened 12-09, tested on the PC; `docs/chatgpt-tasks/guide-challenge-4-report.md`): revised
        passes rule 1.** It re-tested revised with the fixed judge on a fresh sealed set.
        - Lay: 210 vs 199 of 227 (14 better, 3 worse, p = 0.0064).
        - Uncovered honest: 180 vs 180 of 183.
        - Nothing listed: 123 vs 123.
        - Detail: 63 vs 63 of 65.
        - All bars pass.
      - **So revised replaces the hybrid on the phone** once a JVM golden test and an emulator parity check of the same
        frozen code pass. The S24+ install waits for the owner's OK.
      - **Revised is on the phone (12-09, `guide/GuideRevised`; the hybrid lists, `guide/GuideTags` orders).**
        - Tested on the PC: the golden file is `revised_candidate` itself on 1,040 unsealed questions.
        - JVM: every case gives the PC's pages and unknown words (`GuideRevisedTest`).
        - Tested on the emulator: 1,040 of 1,040 identical (`GuideMeaningParityTest`).
        - Not tested: the S24+ and a release build on a device.
      - **Then a second door, for questions the hybrid leaves empty (2/3).** It must pass its own sealed set
        (guide-challenge-5).
22. **No people** (owner 2026-12-09: "NO ONE will provide help to you. There will no people writing questions, there
    will be no asking people questions you will do it all. Period. This is you working and me telling you what to do
    unless I want trinity assistance.").
    - Claude writes and runs every test set, audit and check, with fresh blind Claude agents and local models on the
      PC. Where another family is needed (a firewall), it is a local model. Gemini and GPT are used only when the
      owner asks.
    - No step may wait on a person other than the owner: no human-written test sets, clinicians, lay users, volunteers
      or reviewers.
    - This drops decision 14's clinician census and lay-user tests, and settles decision 20's "people test" (none).
      "Without a clinician, no medical card ships" stays true, because no medical text of ours ships (decision 17):
      Guides and source cards show official pages unchanged.

## Owner decisions, 2026-12-01

Asked (gap plan `docs/gap-plan-2026-12-01.md` section 8): "Do you approve the downloads and all six of my
recommendations, or do you want to pick item by item?" Owner: **"Yes"**.

- **Downloads approved:** one online Gradle run for MapLibre Native 13.7.1 (OpenGL and Vulkan builds),
  valhalla-mobile 0.6.6 (+ valhalla-models), androidx benchmark / profileinstaller / baseline-profile 1.4.1,
  `lint-gradle`, and AGP + SDK platform 36 if they are needed; then `org.meshtastic:protobufs` 2.8.2, Meshtastic SDK
  0.2.0 (comparison only, never in the APK) and `usb-serial-for-android` 3.12.0 (JitPack, scoped to that one group,
  after dependency verification is in place).
- **Valhalla gate:** at least 1 legal route on every one of the 14 trips (alternates shown when Valhalla finds them),
  peak PSS ≤ 400 MB for the worst trip with the rest of the app loaded.
- **Pod service type:** `FOREGROUND_SERVICE_CONNECTED_DEVICE` for the USB pod link in `BastionService`.
- **Microphone:** `RECORD_AUDIO` for speech input, push-to-talk only, on-device recognizer only
  (`createOnDeviceSpeechRecognizer`), never a wake word or always-listening.
- **No dictation into radio messages:** a transcript is model output; mesh text stays "only text the user typed".
- **CI:** GitHub Actions runs the JVM tests and lint on every push; no secrets, no release key in CI.
- **Re-provisioning the S24+ with the release build** (erases BASTION's data once): later; Claude asks before doing it.
  **Owner 12-02 ("A"): before the field trial**, the next time the S24+ is on USB; Claude asks once more right before
  anything is erased, then runs `provision.ps1`, `phone-check.ps1` and the release smoke test (ZIM search, PDF import,
  maps; R8 can break JNI). Prerequisite: the owner's backup of the release key folder (`~/.bastion/`).

## Owner decisions, 2026-12-01 (later)

- **Channel QR codes stay in Meshtastic** (owner: "It should be done from meshtastic we just need a faq or something
  for shit like that"). BASTION does not show or handle channel keys; the in-app FAQ (Settings → Questions and answers,
  `docs/FAQ.md`) explains how to do it in Meshtastic, and has a section for other companion-app tasks.
- **Sky tool** built (stars, moon, twilight; computed, true bearings). **Bowditch** (owner "A", 12-02: use the
  archived copy): NGA Pub. 9, 2024 edition, both volumes (low-resolution, same text) added to the kit from Internet
  Archive captures of NGA's own download links, each matching the archive's content digest; NGA's site was still down.
  Rights: no domestic copyright claimed (17 U.S.C.); NGA reserves foreign rights; some sections third-party protected.
- **The whole TAK picture comes into BASTION, read-only; acting on it happens in ATAK** (owner: "I'm of the mindset
  of centralizing information but to act on it you would use the app", then "It's all" to the ranked list). Built:
  team alerts (911, ring the bell, troops in contact, geofence, custom; cancels honoured) as a red Home banner and a
  loud notification with computed distance/bearing; CASEVAC 9-line requests in plain words; units and markers in
  MIL-STD-2525 affiliation colours with notes, accuracy and stale state; routes, lines, areas, rectangles, circles and
  range lines on BASTION's map; deletions honoured. Formats checked against ATAK-CIV's own source. "Open ATAK" to act;
  Map → Go to computes BASTION's own route. BASTION sends none of it. Video, sensors, mission sync, imagery and plugin
  data stay in ATAK.
- **Team alerts vibrate, felt not heard** (owner: "a slow low vibration that can be felt but not heard"): no sound;
  seven slow, soft pulses at low strength, about ten seconds (the length of a Wireless Emergency Alert signal), then
  it stops; alarm priority, so it also works on Mute and through Do Not Disturb's default. BASTION plays it itself
  (One UI overrides notification channel patterns). Turning the channel off stops it. Mesh → Units and TAK has a sample.
- **ATAK licence accepted on the test emulator** (owner: "Yes accept it") to measure live TAK traffic. Result: with
  radio firmware below 2.8, Meshtastic carries only TAK positions and chat; alerts, markers, shapes, routes and CASEVAC
  need **firmware 2.8.1 or newer on every radio** (2.8.0 was withdrawn). The two L1 Pro radios must be on 2.8.1+.
  "Send to ATAK" replaces the save-and-import steps (ATAK 5.5's Choose App rejects .zip files).
- **Firmware 2.8 measured end to end (owner "Yes", 12-02; simulated radios on 2.8.3):** alerts, markers, routes,
  shapes and CASEVAC from another radio reach BASTION and its map. One gap, upstream: ATAK's CASEVAC crosses the mesh
  as a plain marker, so its 9-line is lost (Meshtastic's TAKPacket-SDK). BASTION says so and tells the user to ask the
  sender; reported to Meshtastic (owner OK): https://github.com/meshtastic/TAKPacket-SDK/issues/261 .
- **Fix submitted upstream (owner "fix it so it works", 12-02):** https://github.com/meshtastic/TAKPacket-SDK/pull/262 (opened with the owner's OK, 12-02; CI green on all five bindings) keeps the 9-line and writes Lines 6/7 the
  way ATAK reads them, in all five SDK bindings, with a redacted real ATAK 5.5.1.8 capture as the test fixture.
  Verified end to end on the emulator with simulated radios. Live once Meshtastic releases it.

## Owner decisions, 2026-12-05

- **Library goal: a seed of civilization** (`docs/library-goal.md`). The owner's spec (40 domains, technology levels
  0-8) is the long-term goal of the library; "millions of topics" live in the library, not in cards. Built by reuse of
  maintained collections, with three places (phone field subset, base-station archive, printed core for levels 0-3),
  a technology tree linking topics to what they need, free-to-share licensing for the kit, and provenance tiers.
  **Religion: history and reference only.** Nothing new enters the phone kit until the library rebuild finishes;
  `library-coverage-map-1` (Lane B, Monday 12-07) measures what the kit already covers.

## Owner decisions, 2026-12-10

- **Encrypt BASTION's private stores so the wipe can crypto-erase them** (owner "Yes" to adding SQLCipher; task
  wipe-3). This completes the 11-30 wipe design for ordinary installs: a Keystore key that the wipe deletes. The method
  is NIST SP 800-88 cryptographic erase.
  - SQLCipher for Android 4.21.0 (Zetetic, BSD-style) holds the library index and the mesh inbox.
  - Tink 1.24.0 (Apache-2.0, the 11-30 spec's "optionally Tink") encrypts the library files, casualty log, TAK
    package and approved radios. Its keyset is wrapped by a non-exportable Android Keystore key.
  - Existing data migrates on first start. Evidence: `docs/status.md`, wipe-3.
