# Borrow-features trinity, 2026-12-07: consensus

Owner 12-07: "Ask trin", after asking whether anything like BASTION exists and what to take from MeshTrail,
GridDown, Tony and Project NOMAD. Brief: `brief.txt` (facts from the products' own pages, no recommendation).
Top models:
- **Claude Fable 5.2.** It read only the brief and was sealed first, 777e22aa.
- **Gemini 4 Carbon (high)** and **GPT-6.2-Astra (effort "ultra")** answered blind and in parallel.

## 3/3: agreed

1. **An emergency position screen, from EMERGENCY.**
   - It shows lat/long and MGRS in large print.
   - It sends one fixed message with the computed position, handed to Meshtastic on the user's tap.
   - It never claims delivery or rescue. Claude: "This may reach no one. It does not call rescue." GPT: never a mesh
     button that implies dispatch.
   - Models copied: Claude, Emergency Plus and Garmin preset messages; Gemini, the Garmin inReach guarded slider; GPT,
     OS Locate.
2. **A retrace trail ("walk back the way I came"), started by the user.** Copied from Garmin TrackBack, Apple Watch
   Backtrack, Gaia and OsmAnd. Pass: a 5 km walk, screen locked, within 15 m (Claude, Gemini). GPT adds a forked walk
   followed back, with gaps shown where fixes were lost.
3. **Never build into BASTION:**
   - wild-food edibility ratings;
   - avalanche or altitude-sickness "assessments" (show the official pages instead);
   - live stream gauges (they need internet);
   - drone, gunshot, jamming and gamma detection;
   - AR peaks, games, media player;
   - AI chat;
   - Bluetooth phone-to-phone chat.
4. **Beside BASTION, not built:**
   - Briar for phone-to-phone messages without radios;
   - the Meshtastic app for the live node map, and ATAK for team actions;
   - Kolibri for education;
   - no new document vault.
5. **Project NOMAD:** nothing to copy from its AI chat. It shows uncited, unchecked generated answers, with no
   measured error rate. Copy its **curated content collections** that install in one step.
6. **Base station later:** receive NOAA Weather Radio. GPT puts it ahead of aircraft tracking.

## 2/3: majority

- **The trail stays in memory only** (Gemini, GPT): no stored track and no GPX, and closing the app loses it, which
  the screen says up front. That keeps today's rule that location is never stored. Claude would store it, off by
  default and erased by the wipe PIN, with GPX export, which needs an owner decision. GPT: permanent GPX tracks
  belong in OsmAnd.
- **A radio frequency reference now** (Claude, Gemini; GPT later, as a dated content pack): FCC FRS/GMRS channels,
  NOAA Weather Radio and marine channel 16. Official tables, word for word, with publisher and date.
- **A flashlight Morse SOS** (Claude, Gemini; GPT: skip it, since a physical whistle works with a dead phone). A siren
  or whistle tone has Gemini only.
- **Wind chill from the NWS 2001 formula** (Claude, Gemini). Pass: it reproduces the NWS chart.
- **Times on multi-stop walking routes** (Claude, Gemini; GPT: OsmAnd beside). Walking routes already show a
  computed time (Tobler's hiking function, `map/TerrainRoute.kt`), so only multi-stop routes would be new.
- **A barometric storm trend** (Gemini now, Claude later once measured on real phones). Gemini: adjust to sea level
  with the elevation data, so a climb does not look like a storm.
- **A public-land overlay beyond BLM, from USGS PAD-US** (Gemini now, GPT later as a content pack).
- **Search inside the guide pages, plus a synonym table** (Gemini, GPT; Claude silent). GPT's pass: the right section
  in the first 3 for at least 18 of 20 lay queries.
  - **This conflicts with the make-it-work trinity's 3/3** (12-07): the box finds topic names and headings only and
    never ranks page text.
  - **guide-test-1 measured the risk:** word search lists pages for most uncovered topics.
  - GPT's "human-reviewed synonyms" also meets the no-reviewers rule. Official vocabularies (MeSH, MedlinePlus "also
    called") are the earlier 2/3 lever.
  - If tried, test it on the PC with the guide-test-1 bars before building.
- **Base station later:** ADS-B and APRS by SDR (Claude, Gemini; GPT puts weather warnings first).
- **Never:** LoRa voice; wildlife, hunting and scat guides (Claude, Gemini).
- **Beside BASTION:** Cryptomator or KeePassDX for a document vault (Gemini, GPT); PeakFinder for peaks (Claude,
  Gemini).

## 1/3: noted

- **Never, Gemini: position from two landmark bearings.** A phone compass is off by 10–20°. No one recommended it.
  Claude's pre-trinity list had it third; it is dropped.
- **GPT, now: a map-readiness check.** In airplane mode, show where each map pack supports viewing, elevation and
  routing, and name a gap before the trip.
- **GPT: fix age and estimated accuracy on the position screen.** Pass: 9 of 10 first-time users read a test position
  correctly within 30 seconds.
- **Claude: say on the SOS screen that real rescue needs a 406 MHz PLB, a Garmin inReach or the phone's satellite
  SOS.**
- **Gemini: offline translation beside BASTION (RTranslator).** Claude would never add machine translation.
- **SARSAT 406 MHz reception at the base station:** Claude, only as a curiosity; Gemini, a monitor; GPT drops it.

## Recommended build (majority choices, no model, all computed or verbatim)

1. **Emergency position screen** (3/3), with GPT's fix age and accuracy and Claude's line about real rescue devices.
   - Pass: the sent text equals the current fix, in one message of 200 bytes or less, sent only on a tap.
   - No fix and no radio are shown honestly.
2. **Retrace trail in memory** (3/3 trail, 2/3 memory only).
   - Pass: a forked walk with the screen locked, followed back, with gaps shown; nothing on flash before or after the
     wipe PIN.
3. **Frequency reference page** (2/3), verbatim FCC, NOAA and USCG tables. Pass: it matches the sources exactly.
4. **Wind chill** (2/3). Pass: it reproduces the NWS chart.
5. **Flashlight Morse SOS** (2/3), only if cheap. Pass: ITU Morse timing.

Not now: guide page-text search, which conflicts with an earlier 3/3 and needs a PC test first; the barometer, PAD-US
and multi-stop times; and everything under "base station later".

## Decided and built (2026-12-08)

The owner left the choice to Claude ("Decision a to make"). Claude's decision: build the five in the order above, one at a
time, and skip the Morse SOS for now.
- The position screen comes first: all three wanted it, and it needs no new permission.
- The trail comes next. It needs a location foreground service while the screen is off.

1. **Emergency position screen: built** (`ui/PositionScreen.kt`, `ui/PositionText.kt`, `PositionTextTest`).
   - EMERGENCY → "My position" shows the MGRS grid and latitude/longitude in large print, with accuracy and age.
   - "Send HELP by mesh" hands one fixed ASCII message to Meshtastic, and only on a tap. The message holds the grid,
     latitude/longitude, accuracy and the fix's clock time, and calls an old fix "last known".
   - The page shows "This may reach no one. It does not call rescue." and names 911, PLBs, satellite messengers and
     the phone's satellite SOS.
   - While the page is open, GPS asks for a fix every second and the screen stays on.
   - Evidence is in `docs/status.md`.
2. **Retrace trail: built** (`nav/Trail.kt`, `nav/TrailSession.kt`, `ui/TrailScreen.kt`, `TrailTest`).
   - Home → "Trail", and EMERGENCY → "Walk back the way I came" once a trail exists. In memory only, as the majority
     chose; the page says so first.
   - Pass, simulated: a forked walk recorded with the screen locked on the emulator, followed back, with the stretch
     that had no GPS drawn dashed and warned about. Nothing was written to storage.
   - The trinity's 5 km real walk on a phone is still to do. Evidence is in `docs/status.md`.
