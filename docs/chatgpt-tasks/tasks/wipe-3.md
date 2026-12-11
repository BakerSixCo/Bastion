---
id: wipe-3
lane: A
status: done  # blessed 12-10 (Claude): merged with review + emulator fixes (2a27c788); release smoke and S24+ speed not yet measured
order: 5
branch: chatgpt/wipe-3
updated: 2026-12-10 18:20
---

# wipe-3: crypto-erase on ordinary installs (stage 2 of the 11-30 wipe decision)

Owner 12-10, asked "Add SQLCipher to BASTION so the wipe PIN can truly erase the library on ordinary installs?",
answered "Yes". Claude added the two libraries (you cannot download): SQLCipher for Android 4.21.0
(`libs.sqlcipher.android`, Zetetic BSD-style licence) and Tink 1.24.0 (`libs.tink.android`, Apache-2.0; the 11-30 spec
already said "Keystore directly, optionally Tink"). Do not add or change any other dependency.

Stage 1 (wipe-2) is merged into the base; build on it (both change the wipe in `AppLock`).

## Why

Lane A found (12-10, report commit 77b7d77b on `chatgpt/wipe-2`) that the library's SQLite FTS4 tables hold
document and passage text, so encrypting files one by one would leave the search index readable.

## Standard method

- **Key:** one Tink keyset (AES256_GCM `Aead` and AES256_GCM_HKDF_4KB `StreamingAead`) kept by Tink's
  `AndroidKeysetManager`, wrapped by a non-exportable Android Keystore AES-256-GCM master key. No user
  authentication on the key: the mesh inbox is written in the background before the user unlocks.
- **Databases:** the library DB (`data/LibraryStore.kt`, FTS4 included) and the mesh inbox (`mesh/MeshInbox.kt`,
  `mesh.db`) open through SQLCipher's `net.zetetic.database.sqlcipher.SQLiteOpenHelper`. The passphrase is 32 random
  bytes, stored only as Tink `Aead` ciphertext in `noBackupFilesDir`.
- **Files:** library originals (`files/<name>-library/`) with `StreamingAead`; the casualty log (`guide/FlowSession.kt`),
  TAK files (`link/TakConfig.kt`, `link/LinkClient.kt`) and approved radios (`mesh/ApprovedRadios.kt`, now plain
  prefs) with `Aead`. Where a viewer needs a real file, decrypt to `cacheDir/open/`, delete it when the reader closes
  and at every start. The wipe already clears the cache.
- **Wipe:** delete the Keystore master key first (`KeyStore.deleteEntry`), then the keyset, the files and the
  databases. Without the key, any copy left on flash cannot be read: cryptographic erase (NIST SP 800-88 "purge").
- **Migration**, once, off the main thread, with progress, and safe to resume if it stops halfway:
  - plain DB → encrypted DB with SQLCipher's `ATTACH … KEY` + `sqlcipher_export`, then delete the plain DB;
  - each plain file → encrypted copy, then delete the plain file.
- **Not encrypted, on purpose:** ZIMs, map packs, speech and embedding models, and the kit folders. These are
  shared reference files, not private data. Say so on the security card.
- **R8:** add SQLCipher's keep rule (`-keep class net.zetetic.database.** { *; }`) to `app/proguard-rules.pro`. Tink
  ships its own consumer rules.

## Files you may change

- New: `android/app/src/main/java/com/bastion/terminal/security/DataKey.kt` (keyset, passphrase, file
  encrypt/decrypt helpers, key deletion).
- `security/AppLock.kt` (wipe order), `data/LibraryStore.kt`, `mesh/MeshInbox.kt`, `mesh/ApprovedRadios.kt`,
  `guide/FlowSession.kt`, `link/TakConfig.kt`, `link/LinkClient.kt`, `ui/LockUi.kt` (drop stage 1's "may be
  recoverable from flash" caveat), and the reader that opens originals (find it from `LibraryStore`'s original-file
  path; name it in your report).
- `android/app/proguard-rules.pro`
- Tests:
  - JVM tests under `android/app/src/test/` for the pure parts: migration state, wipe order and what is and is not
    encrypted.
  - Instrumented tests under `android/app/src/androidTest/` that use throwaway databases and files in a temp folder:
    an encrypted DB opens and FTS4 search works, a wrong key fails, a plain DB migrates. **Never run the wipe.**
- `docs/chatgpt-tasks/wipe-3-report.md`

## Claude checks after you (no emulator in the sandbox)

- The instrumented tests on the emulator.
- `RetrievalEvalTest` 13/13 and `ZimRetrievalEvalTest` 14/14.
- Library search speed before and after.
- A release-build smoke test: ZIM search, PDF import, a note, and the mesh inbox.
