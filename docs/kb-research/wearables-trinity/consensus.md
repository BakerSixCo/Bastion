# Watches and heart rate for group safety: trinity answer (2026-12-06)

The owner asked: ordinary watches (Garmin, Wear OS, Apple Watch), heart rate only, no diagnosis. If several people in
one area are elevated, someone checks on them. Is it worth it, or over-engineering? Claude sealed its answer first
(`answer-claude.md`), then Gemini and GPT answered the same brief (`brief.txt`, `answer-gemini.md`, `answer-gpt.md`).

| Point | Agree |
|---|---|
| The "several people elevated in one area" alarm is over-engineered and mostly noise: climbs, heat, pack weight and wrist-sensor motion errors raise everyone together, and it can miss the one person in trouble. Don't build it | 3/3 |
| What works in practice is check-ins and man-down: scheduled check-ins, a manual "OK / Need help", and a missed check-in leads to a follow-up (lone-worker guidance, firefighter man-down devices). Heart-rate heat-strain models need chest straps and personal baselines, and agree poorly with core temperature | 3/3 |
| Apple Watch can't feed an Android phone (only through a third-party bridge, which needs Bluetooth permission) | 3/3 |
| Never stream heart rate over LoRa; at most one short fixed notice per check-in or status change, private channel, opt-in per trip, covered by the wipe PIN | 3/3 |
| **Build no watch integration now:** check-ins are measured by time and replies, not by the body | 2/3 (Gemini, GPT; Claude had suggested watch-based man-down "later") |
| A local "are you OK?" prompt on no movement, with a cancel countdown before anything is sent | 2/3 (Claude, Gemini; GPT: no automatic distress alerts) |
| If heart rate is ever piloted: only on the wearer's own phone, only a prompt after sustained poor recovery at rest against that person's own baseline | 2/3 (Claude, GPT) |

**Verdict: build opt-in timed buddy check-ins over the mesh (phone only, no watches).** This means:
- Per-trip opt-in and agreed check-in times. The trip and hunting pack templates already have check-in schedules in
  text, so the feature makes them live.
- "OK / Need help" at any time, and a local reminder.
- After a grace period, the assigned buddy is told to follow up and the person is marked overdue.
- A fixed short notice over the private mesh. Location is sent only when shared.
- Delivery failures are shown. Records expire after the trip and are covered by the wipe PIN.

Status: buddy check-ins approved by the owner 2026-12-06 ("Buddy check ins approved"), after the phone MVP; build-sheet
decision 16. Watch integration not built; chest-strap pacing is open decision 15.
