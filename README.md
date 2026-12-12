<p align="center"><img src="docs/design/icon/bastion-512.png" width="128" alt="BASTION icon: a mountain with linked mesh radio nodes and a signal rising from the summit"></p>

# BASTION

**An Android app for when there is no signal.** It puts official first-aid and survival guides, an offline library,
offline topo maps with routes, and team messaging over Meshtastic radios on one phone. Free and open source. No
account, no ads, no tracking, and it never connects to the internet.

[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue)](LICENSE)
![Android 10+](https://img.shields.io/badge/Android-10%2B-3ddc84)
[![CI](https://github.com/BakerSixCo/Bastion/actions/workflows/android.yml/badge.svg)](https://github.com/BakerSixCo/Bastion/actions/workflows/android.yml)

> [!IMPORTANT]
> **In development, not ready for field use.** There is no release download yet. You can build it from source.

<p align="center">
  <img src="docs/screens/readme/home.webp" width="240" alt="Home screen: emergency button, battery, GPS and radio state, companion apps, position and mesh inbox">
  <img src="docs/screens/readme/map-route.webp" width="240" alt="Offline topo map with a walking route: 5.9 km, about 1 h 40 min on foot, 221 m up">
  <img src="docs/screens/readme/map-places.webp" width="240" alt="Offline topo map around a lake with campgrounds, trails and roads">
</p>

BASTION stands for *Backcountry AI & Situational Terminal for Information & Off-grid Networking*. It is for hunters,
hikers, search-and-rescue teams, preppers and anyone who may need to look something up, find their way or reach their
group where phones do not work.

## Features

### Guides
- Official first-aid and survival pages from the CDC, the National Park Service, MedlinePlus (National Library of
  Medicine), NOAA, FEMA and other US government sources. Each is shown word for word, with its publisher and edition.
- Browse by topic, or type or speak a few words to find pages by topic name, heading and meaning. Search finds pages;
  it never writes an answer. Words that appear in no guide are named.
- One tap on **EMERGENCY** opens the most urgent pages, your position in large print, and "walk back the way I came".

### Library
- Import PDFs, text files and your own notes. Search them together with offline references in Kiwix's ZIM format,
  such as WikiMed. Each result shows the matching passage and opens the original page.
- Packs group documents for a trip, a hunt or a team, each with its own search setting.

### Maps and navigation
- Offline map packs: USGS topo, BLM public land, trails, forest roads, streams, shaded relief, steepness, an MGRS
  grid, and sun and shade.
- Walking routes are worked out on the phone from elevation. Driving routes use OpenStreetMap roads, cross state
  lines, offer up to three choices and avoid roads you mark blocked.
- Every route lists what it cannot know: rivers, small cliffs, deadfall, snow, closures and private land.
- Your position in MGRS and latitude/longitude, and a trail recorder that guides you back the way you came.
- Map packs are built on a PC from public data and copied to the phone. The app never downloads map data.

### Team messaging (Meshtastic)
- A mesh inbox for messages that reach the [Meshtastic](https://meshtastic.org) app through a LoRa radio. You can
  reply from the inbox.
- Distance and bearing to teammates, and a "Send HELP by mesh" message from the position page.
- Optional automatic replies, off by default, to radios you approve: where a unit is (`@`) and map pins (`+`).
- With ATAK-CIV, the team's alerts, markers, routes and shapes are shown read-only.

### Field tools
Bleach-for-water calculator, MOA/MRAD, windage and elevation, north star, moon and twilight.

### Security
- An optional app PIN, and a wipe PIN. BASTION's private data is encrypted with a key kept in the phone's hardware
  keystore. The wipe destroys that key first, then the files.
- **Dedicated-phone mode.** On a phone set up for it, BASTION becomes the device manager and the home screen. It
  installs its companion apps from a local kit folder and can lock the phone to BASTION and those apps. Its wipe PIN
  then erases the whole phone.

## Principles

- **Offline only.** BASTION's one network connection is to the Meshtastic app on the same phone (127.0.0.1). An
  automated test fails the build if any other network code appears.
- **No AI-written answers.** Guides and library results are the publishers' own words. Nothing written by AI is shown
  as an answer or sent over the radio.
- **Limited on-phone AI.** It is used only for speech recognition (push-to-talk) and to rank guide pages by meaning.
  Both models run on the phone.
- **Computed, not generated.** Every route, distance, bearing and position is calculated.
- **Honest states.** With no GPS fix, no radio, no model or a missing file, the app says so instead of pretending.

## Privacy

- No accounts, analytics or ads.
- Phone backups are off. Your position and trail are kept in memory only.
- Message text and keys are never written to logs.

## Requirements

- Android 10 or newer on a 64-bit (arm64) phone.
- Room for map packs and reference files, which can run to tens of gigabytes. Reference files can go on an SD card.
- For messaging: the Meshtastic app and a Meshtastic radio.
- Optional: ATAK-CIV and Kiwix.

## Build from source

```bash
cd android
./gradlew :app:assembleDebug        # APKs in app/build/outputs/apk/debug/ (one per ABI)
./gradlew :app:testDebugUnitTest    # unit tests
```

- You need JDK 17 or newer and the Android SDK (platform 36, build-tools 35.0.0), or open `android/` in Android Studio.
- Install the `arm64-v8a` APK on a phone, or `x86_64` on the emulator.
- Map packs are built with `tools/map-build.ps1`.
- `tools/provision.ps1` (Windows PowerShell, over USB) sets a phone up. It copies the map packs, reference files and
  models, and can make BASTION the device manager on a phone that has no accounts.

## Documentation

- [docs/FAQ.md](docs/FAQ.md): questions and answers.
- [docs/build-sheet.md](docs/build-sheet.md): specifications and component choices.
- [docs/status.md](docs/status.md): progress and test results.

## Contributing

Bug reports and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License and credits

- **Code:** [GPL-3.0](LICENSE).
- **Guide pages** are works of the US government. Reference files keep their publishers' terms.
- **Map data:** USGS and BLM (public domain). Roads © [OpenStreetMap](https://www.openstreetmap.org/copyright)
  contributors (ODbL).
- **Built on:**
  - [Kiwix](https://kiwix.org) (libkiwix, GPL-3.0) and [Meshtastic](https://meshtastic.org) protobufs (GPL-3.0);
  - Google's LiteRT-LM and EmbeddingGemma (Apache-2.0);
  - [Vosk](https://alphacephei.com/vosk/) (Apache-2.0) and PdfBox-Android (Apache-2.0);
  - SQLCipher (BSD-style), Tink (Apache-2.0) and usb-serial-for-android (MIT).

BASTION is an independent project. It is not affiliated with or endorsed by Meshtastic, TAK, Kiwix or any government
agency.

## Disclaimer

BASTION gives best-effort emergency information. It is not medical advice, and it does not replace training, a paper
map and compass, or calling for help. If you can reach emergency services, call them. BASTION is provided as is,
without warranty (GPL-3.0, sections 15 and 16).
