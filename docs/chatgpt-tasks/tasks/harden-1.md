---
id: harden-1
lane: A
status: done  # blessed 12-10 (Claude): merged 0bdd26d6 with idle-lock hold during directions; kiosk and PIN device checks wait for a clean AVD
order: 3
branch: chatgpt/harden-1
updated: 2026-12-10 06:10
---

# harden-1: phone hardening that needs no owner decision (design audit items 6, 15, Claude 11-30)

1. App PIN re-locks when BASTION leaves the screen (ON_STOP) and after a timeout; wrong-try counter and lockout persist
   across restarts and use `SystemClock.elapsedRealtime` (not the wall clock).
2. `FLAG_SECURE` on the lock screen, mesh inbox, casualty log and notes (no screenshots, blank in recents).
3. Kit installs: only APKs whose package name and signing-certificate SHA-256 match a pinned list in the kit manifest.
4. Kiosk mode: add user restrictions (factory reset, safe boot, add user, USB file transfer, debugging features when a
   release build is installed) and reach radio pairing through specific Settings intents instead of all of Settings.
Each with a JVM test where possible; emulator check on `Bastion_Clean` for the device-owner parts.

(Moved from `lane-a-queue.md` on 2026-12-05; this file is the spec now.)
