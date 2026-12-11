---
id: wipe-3
lane: A
status: blocked
needs: owner OK to add SQLCipher for Android (new pinned dependency)
order: 5
branch: chatgpt/wipe-3
updated: 2026-12-10 17:50
---

# wipe-3: crypto-erase on ordinary installs (stage 2 of the 11-30 wipe decision)

**Blocked:** waits for the owner to approve adding SQLCipher for Android (`net.zetetic:sqlcipher-android`, pinned,
BSD-style licence) as a dependency. Lane A found (12-10, report commit 77b7d77b on `chatgpt/wipe-2`) that the library's SQLite FTS4 tables
hold document and passage text, so encrypting files or values one by one would leave the search index readable.

Standard method: an encrypted SQLite database (SQLCipher, the established library for this on Android) whose
random 256-bit passphrase is stored wrapped by an Android Keystore AES-GCM key; other private files (casualty log,
mesh inbox, approved radios, TAK certificates) encrypted with the same Keystore key (Keystore directly; Jetpack
Security is deprecated). The wipe deletes the Keystore key first, then the files: without the key, any copy left on
flash cannot be read (crypto-erase, NIST SP 800-88 "purge" by cryptographic erase).

1. Migrate existing data once (plain DB → encrypted DB, then delete the plain copy), with a JVM test of the
   migration logic and an instrumented test that runs the migration on a throwaway database (never the wipe).
2. Measure library search speed before and after on the emulator (`RetrievalEvalTest` 13/13 and
   `ZimRetrievalEvalTest` 14/14 must hold).
3. The security card's stage-1 caveat ("may be recoverable from flash") goes away only when this ships.

Files: named when it is unblocked.
