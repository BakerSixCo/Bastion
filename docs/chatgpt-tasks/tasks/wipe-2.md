---
id: wipe-2
lane: A
status: done  # blessed 12-10 (Claude): merged 990fd246; JVM on PC; device-owner reset and wording wait for a clean AVD
order: 4
branch: chatgpt/wipe-2b
updated: 2026-12-10 17:50
---

# wipe-2: a wipe that really erases, stage 1 (owner decision 11-30)

Start from the current base (new branch `chatgpt/wipe-2b`): harden-1 rewrote `AppLock` since `chatgpt/wipe-2` was cut.

Lane A stopped this task on 12-10 with three good questions (its report, commit 77b7d77b on `chatgpt/wipe-2`). Answers:
the editable paths are named below; Android 14+ needs `wipeDevice`; and encrypting the library database (stage 2)
needs a new dependency, so it moved to its own task, `wipe-3`, which waits for the owner. Do stage 1 only.

Standard method: Android's device-owner factory reset (`DevicePolicyManager.wipeDevice` on Android 14+, `wipeData`
below it; the GrapheneOS duress-PIN pattern) and plain, honest wording of what is and is not erased.

## Do

1. **Device-owner phones:** the wipe PIN erases the whole phone. On API 34+ call `wipeDevice(0)`; below it call
   `wipeData(0)` (both are in the admin XML's wipe-data policy already). Before the reset, delete BASTION's `docs/`
   folder on every `externalMediaDirs` volume (the SD card itself is not erased: it holds reference ZIMs and maps).
   If the reset call throws, fall back to the ordinary-install wipe below and say so on screen.
2. **Ordinary installs** (no new dependency): the wipe also deletes BASTION's `docs/` folders on every volume so
   nothing re-imports, and no longer keeps the `lock` prefs: clear them, then write back only `wiped_at` (the
   Meshtastic notification cutoff) and `open_once`. Keep the keep-list design (`KEEP_FILE_DIRS` / `KEEP_PREFS`).
3. **Wording:** the security card (and the device card on device-owner phones) says plainly what the wipe PIN erases
   and what it does not: companion apps' data (Meshtastic, ATAK, Kiwix), the SD card's reference files, and, on
   ordinary installs, that erased files may be recoverable from flash until stage 2 (`wipe-3`) encrypts them.

## Files you may change

- `android/app/src/main/java/com/bastion/terminal/security/AppLock.kt`
- `android/app/src/main/java/com/bastion/terminal/device/DeviceManager.kt`
- `android/app/src/main/java/com/bastion/terminal/ui/LockUi.kt`, `ui/DeviceCard.kt`
- New JVM tests under `android/app/src/test/java/com/bastion/terminal/security/` (pure logic: which API to call,
  what the wipe keeps, the wording), and `android/app/src/androidTest/java/com/bastion/terminal/security/AppLockTest.kt`
  for checks that do **not** run the wipe (CLAUDE.md: never run the wipe in an instrumented test).
- `docs/chatgpt-tasks/wipe-2-report.md`

## Not yours

The device-owner reset is checked by Claude on a clean emulator only. Lint's three `TrustAllX509TrustManager`
findings in the sandbox come from the read-only cache path, not the code: ignore them (CI and the PC match the
baseline).
