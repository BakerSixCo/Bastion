# Integration checks and release package

The release branch builds integration commit `6692a17`. It includes the owner-approved trim and historic fallback, the FAS archive exclusion, and the integrated tests from the lane branches. The 20,000-candidate trial is a separate branch and is outside this build.

## Integration verification

- **Build and JVM tests, tested on PC.** Temurin 21 and `gradlew.bat --offline --no-daemon -Pandroid.builder.sdkDownload=false :app:assembleDebug :app:assembleDebugAndroidTest :app:testDebugUnitTest` succeeded. 264 tests passed, two real-map tests skipped, and none failed. The shipped bundle-exclusion asset test passed. `python -I tools/kit/test_kit.py` passed all seven tests. [Gradle log](../../android/build/release-package-1/gradle-debug.txt)
- **Debug launch and rescan, tested on emulator-5554.** Both APKs installed with `adb install -r`. `am start -W` returned `Status: ok`, and Home displayed `Rescanned the reference folders.` The startup importer ran with all four ZIMs present. I briefly deferred the pending large GPO import by renaming its file in place, then restored the exact path and verified its SHA-256. [Launch](../../android/build/release-package-1/debug-launch.txt) [UI evidence](../../android/build/release-package-1/ui-verification.txt)
- **HHS archive removal, tested against the emulator's live index.** A read-only, SHA-matched database snapshot had zero rows for document 88, the separately archived `irp.fas.org/doddir/milmed/ships.pdf` filename, or its hash. The exact retired phrase matched zero documents. The ordinary prefix-term query still matched 14 documents. [Database checks](../../android/build/release-package-1/integrated-db-check.json)
- **Historic warning, tested on emulator-5554.** An Ask search for `auxfog connector` placed `CISA-AUXFOG-v1.1-kit-trim` first. The accessibility tree showed `historic: may be outdated` in that same source card. The trim stayed indexed as document 262 with its original approved SHA-256. [UI evidence](../../android/build/release-package-1/ui-verification.txt)
- **Kit distribution files, tested on PC.** `python -I tools/kit/kit.py verify C:/Users/owner/StudioProjects/Bastion/tools/kit/docs` recorded **137 verified, zero missing and zero mismatched**, with eight previously documented owner-gated unknowns. The CLI returned one because unknowns are included in its failure condition. This checked Claude's source kit folder. [Kit verifier](../../android/build/release-package-1/kit-verify.txt)

## Debug gates on emulator-5554

The debug tests used `adb shell am instrument -w` with the same installed APKs. Radio ran in `codeOnly` mode with hashes verified for the 55 test cards and the two corpora. The model-backed Ask check is part of the release smoke.

| Gate | Observed result |
| --- | --- |
| `RetrievalEvalTest` | **13/13** |
| `KitRetrievalEvalTest` | **5/44**, at the required floor. All eight negative probes returned candidates. |
| `RadioCardEvalTest` tuning | **0 wrong** in 91 cases, 11 direct right-card matches |
| `RadioCardEvalTest` holdout | **0 wrong** in 59 cases, one direct right-card match |
| `ZimRetrievalEvalTest` | **13/14**, meeting this task's 13/14 floor. The existing CPR compression-rate case still failed. |

WikiMed ran alone under the test's existing precondition. The exact three other ZIM names were restored afterward, and the four-file inventory was verified. [Debug instrumentation](../../android/build/release-package-1/integration-gates-logcat.txt) [WikiMed-only instrumentation](../../android/build/release-package-1/wikimed-logcat.txt)

## R8 release smoke and package

- **Release build and signatures, tested on PC.** `tools/release-smoke.ps1 -Serial emulator-5554 -SkipUncachedAuxiliaryTasks -AnswerTimeoutSeconds 1200` built the two native splits. The offline switch skipped vital lint and the two Compose mapping tasks, whose dependencies were absent from the local cache. `:app:minifyReleaseWithR8` ran, emitted Kotlin metadata compatibility warnings, and the build succeeded. `apksigner verify --verbose --print-certs` verified both APKs with the same Android Debug certificate and Signature Scheme v2. I also verified each ZIP's ABI and the two integrated Library policy assets. [Build and smoke log](../../android/build/release-package-1/release-smoke.txt) [APK content check](../../android/build/release-package-1/apk-content-check.txt)
- **PDF, tested on the x86_64 release APK on emulator-5554.** The x86_64 APK installed in place and launched. The app imported the smoke fixture, opened it in Reader, and displayed the text-layer extraction status and expected marker. The script reported `PDF=PASS`.
- **AI, tested on the x86_64 release APK on emulator-5554.** With `CPU` temporarily selected, LiteRT-LM loaded Gemma 4 E2B and produced an accepted two-path checked answer from the newly imported PDF. The answer cited `[1]` with no invalid citations. The script reported `AI=PASS`. Model load was 40.0 s, and the logged generation total was 33.6 s. `/data` had 2,423,572 KiB free before the smoke and 1,691,220 KiB afterward. I restored the original `Auto` selection and restored the deferred GPO file to its original path with the same SHA-256. [Backend check](../../android/build/release-package-1/compute-selection.txt)
- **ZIM, tested on the same x86_64 release APK.** The automated smoke returned exit **1** with `ZIM=FAIL, PDF=PASS, AI=PASS`. Its ZIM step had positive native results and timed out locating the source list. A direct retry in the same release app logged 20 WikiMed matches and showed `Sources (5)` with WikiMed's Hypothermia article first in the Ask accessibility tree. The release ZIM behavior passed this independent check. [ZIM log and UI confirmation](../../android/build/release-package-1/release-zim-ui.txt)

The R&D sideload package is in the Git-ignored `tools/kit/out/release/2026-11-28/` directory of this worktree. `PACKAGE.txt` records the full integration commit, both hashes and gate outcomes. The copied bytes matched the signed build outputs. The arm64 split was verified on PC. Release runtime was exercised on the x86_64 emulator.

| APK | Bytes | SHA-256 |
| --- | ---: | --- |
| `app-arm64-v8a-release.apk` | 36,642,414 | `0e4fd7fb0e86f9ae960373b43f007879bf46cf374012ae6392500262d9d97156` |
| `app-x86_64-release.apk` | 37,741,741 | `fbce839f093fc6e5ee223c358a0023fa49bdc22898155cc9ab48388d822651bb` |
