# Design audit against known best practice (2026-11-30)

Owner: "you are from now on not let us make bad design decisions and to only go of known best practices" and "this is
our 3rd swerve". Four independent reviews on Claude Fable (owner: "use fable for this please"), one per area, each told
to judge the design rather than defer to it, cite the standard practice, and rank by risk. **Code-reviewed only; nothing
was built or run by the reviewers.** Claude verified the top claims in code (marked ✔). Sources the reviewers cited
from memory rather than fetched are marked as such in their notes; treat those as leads, not proof.

## Ranked: what is wrong and what the standard is

| # | Risk | Area | Finding | Standard practice | Fix |
|---|---|---|---|---|---|
| 1 | **Critical** | Answers | ✔ AI-written answers are **not** gated off in release builds (CLAUDE.md says they are). `AskSession.kt:114` calls `CheckedAnswer.twoPaths` in every build; the only `BuildConfig.DEBUG` in the app is `guide/FlowStore.kt:25`. With 0 approved cards, every answer the phone shows is AI-written (measured 49-61% wrong among shown). | Do not show free generation that measures unsafe in a high-stakes domain (WHO 2024 guidance on LMMs in health; Magesh et al. 2024: grounded legal tools still 17-33% hallucination). | Gate in code + test. **Claude, 11-30.** |
| 2 | **Critical** | Cards | ✔ `tools/knowledge/build.pl:101,120` ships any card whose file says `status: approved` with a non-empty `approved_by`; it never checks the pipeline's receipts (`approve.py`). The owner "release stamp" is a line in `QUEUE.md` on a branch Claude writes. | The release artifact verifies approval provenance; a label is not proof. | `build.pl` calls `approve.py --verify` (card hash, gate receipts, release proof); release stamp moves to something only the owner can write. Lane D. |
| 3 | High | App | Field phones get a **debuggable** build with USB debugging left on (`provision.ps1:34`): any authorised PC can `run-as` and copy the library, inbox, casualty log, TAK certs, bypassing the PIN. | Non-debuggable release builds; `DISALLOW_DEBUGGING_FEATURES` on dedicated devices (OWASP MASVS-RESILIENCE; Android Enterprise). | Provision the release APK, set the restriction after setup (half a day). Needs the release key (#5). |
| 4 | High | App | ✔ Wipe PIN deletes app files only, keeps `lock` prefs (`AppLock.kt:111-112`); kit docs re-import at next start; Meshtastic/ATAK data untouched; no crypto-erase. | Duress wipe destroys keys or the device (GrapheneOS duress PIN, Wasted `wipeData`, NIST SP 800-88 crypto-erase). | Device-owner phones: `DevicePolicyManager.wipeData()`; ordinary installs: Keystore-encrypted private store + key deletion; reword the screen now. **Owner decision.** |
| 5 | High | App | ✔ Release builds signed with the debug key (`build.gradle.kts:41`): a build from another PC or a cloud session cannot update a provisioned device-owner phone without data loss. | Private, backed-up release key, v2/v3 signing (v3 allows rotation). | Generate now, before more phones (1 hour). **Owner decision** (CLAUDE.md made it an M4 decision). |
| 6 | High | App | PIN asked once per process (`AppLock.kt:33-36`, in-memory state; `BastionService` keeps the process alive); lockout on wall clock, reset by force-stop; PBKDF2 120k < OWASP 600k, and no count protects a 4-digit PIN once the hash is copied. | Re-lock on background/timeout, persistent throttling (MASVS-AUTH, Gatekeeper); Keystore-bound key (StrongBox). | Re-lock on `ON_STOP` + timeout, persist counters, `elapsedRealtime`; Keystore key later. Lane A. |
| 7 | High | Mesh | ✔ Auto-answer approves a radio by **display name** (`ApprovedRadios.kt`, its own comment admits it); `@locate` and `+pin` work from any approved name; asker↔TAK contact by substring (`MeshAutoResponder.kt:203`). Anyone with the channel key can rename a node and make BASTION transmit, reveal positions, plant pins. | Identify senders by node number / public key; Meshtastic channels have no sender authentication by default; signed broadcasts and PKI DMs prove the sender (meshtastic.org/docs/overview/encryption). | Now: `@`/`+` in DMs only, exact match, global transmit cap, signature policy + AES-CCM in the setup guide. Real fix: #8. Lane A. |
| 8 | High | Mesh | The notification-listener + RemoteInput bridge is an **unsupported workaround**: Meshtastic closed the AIDL request "not planned" (May 2026); any update can silently break it; no node IDs, no delivery state, messages lost when muted or chat open. | BASTION owns a radio through Meshtastic's client API (BLE/serial/TCP protobuf). | USB pod with the official client API (`field-pod-study-1`: 20/20 simulated, ~$50-57). **Owner decision** (CLAUDE.md forbids a direct radio client without one). Interim: GeoChat over the existing TAK link; a canary test per pinned Meshtastic version. |
| 9 | High | Maps | Driving routing is hand-written (A*, own turn rules, own OSM tag handling, Overpass cells, ~255/256 MiB peaks). | Maintained OSM engine on tiled graphs from Geofabrik extracts: Valhalla (MIT, built for offline tiles), GraphHopper (Apache-2.0); OSRM impractical on phones. | Spike Valhalla (+ Ferrostar guidance) against the 14 `StatePackRouteTest` trips and the memory ceiling; replace only if it passes. |
| 10 | High | Maps | Renderer is one Compose `Canvas` that rebuilds every `Path`, list and scaled bitmap each frame (`MapScreen.kt:416-520`) and recomposes on every drag (`:300`); one lock for all tile reads (`MapPack.kt:98`). Measured: 10.7% janky, 99th 117 ms. | MapLibre Native Android (BSD-2, GPU) reading MBTiles/PMTiles; hillshade from the existing Terrarium DEM. | Spike MapLibre on the S24+ with one pack converted to MBTiles and re-measure. **Owner decision:** MapLibre bundles an HTTP stack, so it needs a `NetworkGuardTest` extension with local-only sources. |
| 11 | Medium | Maps | Turn instructions: 10 turn types, no roundabouts/exits/merges/lanes; linear-scan map matching (`Guidance.kt:53-94`). | Ferrostar or MapLibre Navigation, fed by the engine's maneuvers; Ferrostar documents Android Auto. | After #9. Android Auto apps ship through Google Play review; sideloading needs Android Auto's developer setting. **Owner decision** when it comes up. |
| 12 | Medium | Answers | "0 wrong" rules cannot be certified: 0 wrong of 85 bounds the true rate at ≤3.5% (95%); 100% catch of 300 planted errors bounds the miss rate at ≤1.0% overall but ≤11-18% per class (25 or 15 per class). Repeating rounds until one passes is optional stopping; no ceiling on clean controls flagged. | Selective prediction / conformal risk control with a stated risk and confidence (Geifman & El-Yaniv 2017; Angelopoulos et al. 2022); mutation testing as a necessary, not sufficient, check (Just et al. 2014). | Restate as bounds: matcher ≤1% wrong at 95% on a new sealed holdout (~300 automatic matches); planted-error test with pre-registered N (≥60 per class), a control pass rate, two consecutive frozen passes, and an expert audit sample. **Owner decision.** |
| 13 | Medium | Search | Word-only search with hand-tuned multipliers (`Retriever.kt:135-211`); "splint" → shin splints; evaluation is 13 + 14 pass/fail cases, no recall@k or nDCG. | BM25 first stage + cross-encoder re-rank over the top 20-100 (Nogueira & Cho 2019; BEIR); a judged set of a few hundred queries with recall@20 and nDCG@10. | `context-rerank-1` (Lane B, in progress) + a ≥200-query judged set; report recall at the cutoff on held-out data. |
| 14 | Medium | App | Question words and titles in logcat in every build (`ZimLibrary.kt:287,365`, `AskSession.kt:76-77`, sender names in `MeshAutoResponder`). | No user data in logs (MASVS-STORAGE). | `log-privacy-1` (Lane A, queued) + guard test. |
| 15 | Medium | App | Kiosk allow-lists Settings and sets only `DISALLOW_MODIFY_ACCOUNTS`; silent installs accept any `.apk` in the kit folder; no `FLAG_SECURE`; private data in plaintext beyond Android's file encryption. | Lock-task allow-list + user restrictions; pin package name and signing-cert SHA-256; `FLAG_SECURE` on sensitive screens; Keystore (Jetpack Security is deprecated). | Lane A, after #3-6. |
| 16 | Medium | Mesh | Rule vs code: `MAX_PARTS = 4`; NAV routes in up to 3 more parts; no global transmit cap. | Gate automated transmissions on channel utilization; one message per answer (the project's own measurement: 4-part answers complete 10.2%). | `one-message-1` (Lane A, queued) + global cap. |
| 17 | Medium | Sharing | Share server: plain HTTP on the hotspot, one client at a time, fixed port; never run on two phones. | Matches Kiwix host-books / kiwix-serve; fine with the QR as the secret. | Hold `share-1` merge until a two-phone run passes. |
| 18 | Low | App | No ViewModels, process-singleton state, unscoped coroutine scopes; no benchmark module or baseline profile; no UI tests. | Android architecture guide; Macrobenchmark `FrameTimingMetric`. | Screen by screen; add a benchmark module before the map work. |

**Kept as sound:** card-first answers with abstain-and-menu matching; source tiers and pack scoping; walking routes
by least-cost path over the DEM with Tobler's function (state the constants' sources); `nav/Nav` computed positions;
every "does not know" notice; the TAK link (mutual TLS to Meshtastic's built-in server is what its maintainers now
recommend); exported components permission-guarded; backups off; R8 JNI keep rules.

## Decisions only the owner can make

1. **Maps stack:** allow MapLibre (local file sources only, `NetworkGuardTest` extended) and spike it plus Valhalla on
   the S24+, replacing the custom renderer and driving router if the spike passes.
2. **Mesh:** the USB pod with Meshtastic's client API as the standard send/receive path.
3. **Release signing key now**, not at M4.
4. **Wipe PIN:** on device-owner phones, wipe the whole phone (`wipeData()`), not only BASTION's files.
5. **Restate the two "zero" rules as measured bounds** (#12).

## Order of work (no owner decision needed)

1. AI answers gated off in release builds (Claude, now).
2. `build.pl` verifies approval receipts (Lane D, first).
3. Mesh hardening: DMs only for `@`/`+`, exact match, transmit cap, one message (Lane A).
4. Log privacy, Location-off message (Lane A, queued).
5. Re-lock and persistent PIN throttle, kiosk restrictions, kit APK pinning, `FLAG_SECURE` (Lane A).
6. Cross-encoder re-rank and a judged retrieval set (Lane B, in progress).
7. Hold: `map-drive-1` (until decision 1), `share-1` merge (until a two-phone test).
