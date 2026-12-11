# wipe-3 — Crypto-erase on ordinary installs

**Status.** Continued the implementation in `93c46d3c`. The offline verification used a temporary Gradle init script. The standard build still needs AndroidX SQLite on its compile classpath, and device correctness is pending.

## Changes

- **Code-reviewed.** `security/DataKey.kt` maintains one Tink keyset wrapped by Android Keystore. It encrypts the random SQLCipher passphrase before persisting it in `noBackupFilesDir`. `data/LibraryStore.kt` and `mesh/MeshInbox.kt` migrate the old databases, including the library's FTS4 indexes, using `ATTACH … KEY` and `sqlcipher_export`. Migration publishes the encrypted copy before removing the plaintext source or its sidecars. The library reports progress while migrating its index and files.
- **Code-reviewed.** `LibraryStore.kt` uses streaming encryption for private originals and extracted text. `ui/ReaderScreen.kt` opens an imported PDF through a decrypted lease in `cacheDir/open/`. The lease releases the file on close or cancellation, and startup clears abandoned copies. `guide/FlowSession.kt`, `link/TakConfig.kt`, `link/LinkClient.kt`, and `mesh/ApprovedRadios.kt` migrate and encrypt the casualty log, TAK package and credentials, and radio approvals. Sending a TAK package to ATAK still creates a temporary export.
- **Code-reviewed.** `security/AppLock.kt` deletes the Keystore master key before clearing the keyset and private stores. It retains a pending marker if cleanup fails, including when an available media volume's docs directory cannot be removed. `ui/LockUi.kt` describes the BASTION-only and device-owner cases and identifies the unencrypted shared references. `app/proguard-rules.pro` keeps SQLCipher's JNI classes.
- **Code-reviewed.** Added `DataKeyTest` and `EncryptedDatabaseTest`. Updated `WipePolicyTest`, `FlowSessionTest`, and `OriginalPdfTest` for encrypted storage. The device fixtures exercise FTS4, wrong-key rejection, interrupted cleanup, SQLite sequence and schema-version preservation, and the lifetime of an imported PDF's decrypted copy.

## Verification

Gradle commands were run from `android/`. The plain offline commands could not resolve the pinned SQLCipher 4.21.0 and Tink 1.24.0 coordinates, even though the pinned files were present in the read-only cache. I copied the existing files into a temporary Maven layout under `$env:TEMP` and used `$env:TEMP/wipe-3-cache.init.gradle` to expose them. This used the existing dependency verification and required no downloads.

With the artifacts resolved, the unmodified compile classpath failed because SQLCipher's `SQLiteDatabase` and `SQLiteOpenHelper` implement types from `androidx.sqlite:sqlite:2.7.0`, which SQLCipher publishes as runtime-only. The diagnostic init script also exposed that already-selected version as an `implementation` dependency of `:app`. The fix needs to be made in `android/app/build.gradle.kts`, which the task's editable file list excludes.

| Check | Result |
| --- | --- |
| Debug compilation and packaging | **Tested.** `--offline -I $wipeInit :app:assembleDebug :app:assembleDebugAndroidTest` completed successfully on the final sources. The debug build packaged SQLCipher's native library unstripped in this sandbox. |
| Full JVM correctness | **Tested.** `--offline -I $wipeInit :app:testDebugUnitTest` ran 554 tests. 550 passed, three skipped, and one failed. `PodLiveSimTest` is **not runnable in this sandbox**. Its channel-message test reported `java.io.IOException` and its direct-message test skipped. The two map route tests skipped because `BASTION_MAPS` was unset. |
| Focused JVM correctness | **Tested.** `--offline -I $wipeInit :app:testDebugUnitTest --tests 'com.bastion.terminal.security.*' --tests 'com.bastion.terminal.guide.FlowSessionTest' --tests 'com.bastion.terminal.link.NetworkGuardTest'` passed all 29 tests on the final sources. |
| Lint | **Tested.** `--offline -I $wipeInit :app:lintAnalyzeDebug --rerun :app:lintDebug` reported three `TrustAllX509TrustManager` errors in the existing Bouncy Castle `bcpkix-jdk15to18:1.72` JAR and zero source errors. The three baseline entries point to the Gradle user cache path. Lint reported the same checks under the read-only cache path. |
| App launch and Android correctness | **Not tested.** This sandbox has no emulator or `adb`. The real wipe PIN was never exercised. |

`$wipeInit` denotes `Join-Path $env:TEMP 'wipe-3-cache.init.gradle'`. No dependency declaration, baseline, or simulator test was edited.

## Claude's device checks

- **Not tested.** Run `EncryptedDatabaseTest`, `OriginalPdfTest`, and the non-destructive `AppLockTest` on the emulator. Check migration from existing app data, including notification receipt behind the PIN screen.
- **Not tested.** Run `RetrievalEvalTest` for 13/13 and `ZimRetrievalEvalTest` for 14/14. Measure library search before and after.
- **Not tested.** Release-build smoke test for ZIM search, PDF import, a note, and the mesh inbox.

Key deletion covers the encrypted stores. Previously written plaintext and temporary viewer or export copies are removed through filesystem deletion. Physical flash recovery was not tested.
