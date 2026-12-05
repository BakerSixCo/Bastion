---
id: mesh-auth-1-fix
lane: A
status: fix
order: 1
branch: chatgpt/mesh-auth-1
updated: 2026-12-04 23:50
---

# mesh-auth-1-fix: four blocking bugs in `mesh-auth-1` (Claude review 12-04 23:00)

**Claude:** Rebase `chatgpt/mesh-auth-1` on `origin/claude/hello-e9r4rq` first. The original task (`mesh-auth-1`) is in the history of `lane-a-queue.md`.

Fix on your `chatgpt/mesh-auth-1` branch (rebase it on `origin/claude/hello-e9r4rq` first: `radio-wrong-s24-1` is merged).
1. **A DM is not the public channel.** `MeshAuth` calls a message direct when the channel name is blank (right for
   Meshtastic 2.8.5: a DM gets no conversation title), but `MeshAutoResponder` then drops it in `isPublicChannel`, whose
   `PUBLIC_CHANNEL_NAMES` holds `""`, so `@` and `+` never run unless public answers are on. Classify first: a DM is
   private; a broadcast keeps the private-channel-only default. JVM test: a DM from an approved sender through `offer()`
   runs `@`.
2. **Actions need the sender's node ID** (standard: Meshtastic proves the sender only for PKI DMs and signed packets,
   meshtastic.org/docs/overview/encryption; a display name can be copied). Meshtastic 2.8.5 puts the sender's node ID on
   each notification message's `Person` (`setKey(msg.node.user.id)`, `MeshNotificationManagerImpl.kt` ~line 1129; check
   it in the 2.8.5 source and cite it). `@` and `+` run only in a DM whose `Person.key` is on the approved list; approving
   a radio from the inbox stores its node ID with its name; existing name-only approvals keep `?` cards but get no actions
   until approved again (say so on the Mesh screen); no key, no action, no reply. `?` keeps its current rule.
3. **Exact match on callsign parts, not the whole string.** Meshtastic's TAK server names a unit "SHORT - Long Name"
   ("SIMB - BASTION Sim B") while the notification sender is the long name, so the asker never resolves and distances
   come from BASTION, not the asker. Match exactly (case-insensitive) against the whole callsign, the short name or the
   long name; never a substring. Test with the simulator's names: `@SIMB`, `@BASTION Sim B`, and "from you" distances.
4. **"Known: none." is false.** `Nav.answer` gets `listOfNotNull(to)`; pass the known units again (or drop the clause).
5. **The pin half of `MeshAuthorizationTest` tests nothing**: `+Fixture 0,0` does not parse (`Pins.parse` needs 3-7
   decimals). Use `+Fixture 44.14470,-114.91700` and reset/check the status on each iteration.
6. With it: reserve the global cap per answer, not per packet; `navigationTarget(direct = false)` by default (fail
   closed); update `assets/help/faq.md` and `docs/FAQ.md` (`FaqTest` keeps them identical) for the DM and node-ID rules.
7. **Release logs name no radio** (follow-up to `log-privacy-1`, Claude 23:50): `MeshAutoResponder` logs `pin-saved sender=`, `nav-answered sender=`, `nav-route sender=`, `nav-nearest sender=` and `auto-answered sender=` at INFO in every build, which puts the user's contacts in the system log. Release builds log the event, counts and bytes only; names and node IDs only under `BuildConfig.DEBUG`, through one helper like `ai/SearchDiagnostics`. Extend `SearchLoggingGuardTest` to `mesh/MeshAutoResponder.kt`, and add `sender=` to the release-build leak pattern in `tools/phone-check.ps1` (its privacy check, with the mesh tag).
Full JVM suite and lint; on the emulator with the simulated radios if notification access can be granted (if not, say so).

(Moved from `lane-a-queue.md` on 2026-12-05; this file is the spec now.)
