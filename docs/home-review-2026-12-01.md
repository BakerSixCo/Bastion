# Home screen review (S-tier, 2026-12-01)

Owner on the S24+: "I thought we were going to move all of BASTION settings to a gear icon… it says settings but I
originally thought it was BASTION settings but it's phone settings… confusing, specifically the home page."
Reviewed: `ui/HomeScreen.kt`, `ui/BastionApp.kt`, `ui/DeviceCard.kt` at `c28c1f0` (code-reviewed; screen seen on the
S24+ by the owner). Standards: Material 3 (navigation bar for 3–5 top-level destinations, settings as a top app bar
action), Nielsen's consistency heuristic (one name per thing), Android Enterprise dedicated-device practice (the user
home shows tasks; admin controls stay behind settings and a lock).

## Why it looks unchanged

The approved redesign (`nav-home-1`, owner 11-30: field-first Home, BASTION settings behind a gear at the top right)
has **not been built**. It is fifth in Lane A's queue. What changed on 12-01 was only the order of the old cards.

## Findings, worst first

1. **Two things called "Settings".** The Home button "Settings" opens Android's settings, while BASTION's own
   settings are the Home tab itself. One name must mean one thing. Fix: BASTION's settings are the gear (top right,
   "Settings"); Android's become "Phone settings", inside BASTION Settings → Phone, not on Home.
2. **Home is a settings page.** Of 13 blocks, 9 are setup: AI model import, reference files, security PINs, screen,
   device manager, phone check, storage, library counts, setup guide. This is the screen the phone opens to (BASTION
   is the device's home screen). Fix: `nav-home-1` as approved: all of these move to Settings behind the gear.
3. **Admin controls one tap from Home.** "Lock phone to BASTION", "Hide other apps" and "Stop managing this phone"
   sit on Home. Dedicated-device practice keeps these behind settings, and behind the app PIN when one is set.
4. **Nothing a field user needs at a glance.** No position or grid, no GPS state, no unread mesh messages, no
   battery or radio state. Fix: `nav-home-1` item 3 (honest states: "Location is off", "Waiting for GPS", "unknown").
5. **Apps in two cards with two patterns.** Phone, Messages and Settings are outlined buttons; companion apps are text
   rows with "Open"; added apps are rows with "Open" and "Remove". Fix: one Apps row of icon tiles (the app's own icon
   and name): Phone, Messages, Meshtastic, ATAK, Kiwix, F-Droid, apps the user added, then "+ Add app". Same tap
   target (48 dp) for all.
6. **"Remove" is always visible on Home.** One stray tap removes an app. Fix: remove from an edit mode (long-press
   a tile, or Settings → Apps), as the spec said.
7. **Developer text on Home.** "“Open” only launches the app. No live data integration exists yet…" and
   "Off-grid field terminal — v0.1". Fix: drop the first; the version goes to Settings → About.
8. **Icons say the wrong thing.** Mesh uses the Email icon; Map uses a pin. Fix: a chat or antenna icon for Mesh,
   a map icon for Map, a book icon for Library.
9. **No UI tests.** Nothing checks the bar, the gear or Home's honest states (the 11-30 design audit found the same).

What is already right: Emergency is the first thing on Home; five bar destinations; a side rail when the phone is
sideways; 48 dp buttons on the new cards; Phone and Messages are reachable and never hidden.

## Fix

Build `nav-home-1` with the corrections above folded in (its spec in `chatgpt-tasks/lane-a-queue.md` is updated).
Done when: Compose UI tests pass (five destinations, gear opens Settings, Home shows honest states with no flows, no
fix and no messages, the Apps row lists the defaults and added apps), screenshots upright and sideways on the
emulator, and the owner checks it on the S24+.
