---
id: wipe-2
lane: A
status: ready
order: 7
branch: chatgpt/wipe-2
updated: 2026-12-04 17:00
---

# wipe-2: a wipe that really erases (owner decision 11-30)

1. Device-owner phones: the wipe PIN calls `DevicePolicyManager.wipeData` (the whole phone, like GrapheneOS's duress
   PIN). Confirm on `Bastion_Clean` only, never the main AVD or a real phone.
2. Ordinary installs: private data (library DB, notes, casualty log, inbox, TAK certificates, approved radios) under a
   Keystore AES-GCM key (Jetpack Security is deprecated: use Keystore directly, optionally Tink); the wipe deletes the
   key first, then the files; erase the kit docs folder too so nothing re-imports; do not keep `lock` prefs.
3. The setup and wipe screens say plainly what is erased and what is not (companion apps' data).
Stage 1 first (small); stage 2 with a migration for existing data and JVM/instrumented tests.

(Moved from `lane-a-queue.md` on 2026-12-05; this file is the spec now.)
