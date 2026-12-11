---
id: gps-off-1
lane: A
status: done  # blessed 12-10 (Claude): merged 0bdd26d6; Location off/on and settings-in-task checked on emulator
order: 2
branch: chatgpt/gps-off-1
updated: 2026-12-10 06:10
---

# gps-off-1: say plainly when Location is off (found on the Galaxy S24+, Claude 11-30)

The phone was set up offline and Android's Location setting was off. `nav/LocationSource` returns silently when the GPS
provider is disabled (line 48), so the map said "No GPS position yet. Outdoors it can take a minute." (CLAUDE.md: honest
states everywhere.)
1. When Location or the GPS provider is off, every place that waits for a fix (map, NAV replies, Find) says
   "Location is off" with a button to Android's location settings (Settings stays reachable in kiosk mode).
2. "Apply setup" (device owner) turns Location on with `DevicePolicyManager.setLocationEnabled` (API 30+) and lists it in
   its result lines; if it fails, say so.
3. With no internet there is no assisted GPS: the first fix can take several minutes outdoors with open sky. Say that
   instead of "a minute".
4. JVM tests for the three states (off, on with no fix, fix); emulator check with location toggled off and on. Physical
   check on the S24+ is Claude's (owner's phone).

(Moved from `lane-a-queue.md` on 2026-12-05; this file is the spec now.)

**Claude 12-10:** Home already says "Location is off" (`ui/HomeText.kt`). Still open: the map and route notes
(`ui/MapScreen.kt`, `ui/RouteSession.kt`) and NAV replies, item 2 (Apply setup) and item 3 (no assisted GPS wording,
Home's "a minute or more" included).
