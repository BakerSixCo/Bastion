<p align="center"><img src="docs/design/icon/bastion-512.png" width="128" alt="BASTION icon: a mountain with linked mesh radio nodes and a signal rising from the summit"></p>

# BASTION

**A free, open-source Android app for when there is no signal.** Offline maps, an offline reference library,
first-aid and survival cards, and text messaging over Meshtastic radios. No account, no ads, no tracking, and it never
connects to the internet.

[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue)](LICENSE)
![Android 10+](https://img.shields.io/badge/Android-10%2B-3ddc84)
[![CI](https://github.com/BakerSixCo/Bastion/actions/workflows/android.yml/badge.svg)](https://github.com/BakerSixCo/Bastion/actions/workflows/android.yml)

> [!IMPORTANT]
> **In development, not ready for field use.** There is no download yet; you can build it from source. The first-aid
> and survival cards are being checked and do not ship in the app until they pass. [You can help check them.](#help-wanted)

<p align="center">
  <img src="docs/screens/readme/home.webp" width="240" alt="Home screen: emergency button, battery, GPS and radio state, companion apps, position and mesh inbox">
  <img src="docs/screens/readme/map-route.webp" width="240" alt="Offline topo map with a walking route: 5.9 km, about 1 h 40 min on foot, 221 m up">
  <img src="docs/screens/readme/map-places.webp" width="240" alt="Offline topo map around a lake with campgrounds, trails and roads">
</p>

BASTION stands for *Backcountry AI & Situational Terminal for Information & Off-grid Networking*. It is for hunters,
hikers, search-and-rescue teams, preppers and anyone who may need to look something up, find their way or reach their
group where phones do not work.

## What it does

- **Offline maps.** USGS topo, public land (BLM), trails, forest roads, streams, shaded relief, steepness, an MGRS
  grid, and sun and shade. Walking routes are worked out on the phone from elevation; driving routes use OpenStreetMap
  roads and cross state lines. Every route says what it cannot know: rivers, small cliffs, deadfall, snow, closures,
  private land. Map packs are built on a PC and copied to the phone; BASTION never downloads map data.
- **Offline library.** Import PDFs, text and your own notes, and search them all at once together with offline
  references such as WikiMed (Kiwix ZIM files). Every result opens the original page.
- **Field cards.** Short steps for emergencies (bleeding, hypothermia, snakebite, safe water and more), each line
  quoted word for word from an official source: US Army, CDC, FEMA, EPA, the military's Joint Trauma System, WHO and
  others. Ask in your own words; BASTION shows the matching card, or says plainly that it has none and shows what to
  read instead.
- **Off-grid messaging** with the [Meshtastic](https://meshtastic.org) app and a LoRa radio: a mesh inbox, positions
  and bearings to teammates, and, off by default, automatic replies to radios you approve, so a person with only a
  radio can ask for a card. With ATAK, BASTION also shows the team's alerts, markers and routes (read-only).
- **Field tools.** Bleach-for-water calculator, MOA/MRAD, windage and elevation, north star, moon and twilight.
  Push-to-talk questions use a voice recognizer that runs on the phone.
- **Lock and wipe.** An optional app PIN, and a wipe PIN that erases BASTION's private data.

## How it keeps answers honest

- **Nothing on screen is written by AI.** Answers are cards written and checked ahead of time. The phone only picks
  the card that matches your question, or tells you it is not covered.
- **Every card line is quoted from its source,** and code checks that every number in a line appears in the quote.
  Cards then go through independent reviews, and people who do this work for real (paramedics, EMTs, nurses, search
  and rescue, survival instructors) check them.
- **Nothing is faked.** No GPS fix, no radio, no card, no model: the app says so.
- **Nothing written by AI goes out over the radio.**

## Privacy

- **It never connects to the internet.** Its only network connection is to the Meshtastic app on the same phone
  (127.0.0.1), and an automated test fails if any other network code appears.
- No accounts, no analytics, no ads. Phone backups are off, and your position is kept in memory only.
- Free and not for sale. Nobody makes money from BASTION.

## Help wanted

BASTION is a community project, and most of the help it needs is not code.

- **Check the cards.** If you are a paramedic, EMT, nurse, physician, wilderness medic, survival or SAR instructor,
  or work in emergency management or public health, one batch is about 6 cards and takes under an hour on a phone.
  [Volunteer here](https://github.com/BakerSixCo/Bastion/issues/new?template=volunteer-review.yml).
- **Report a problem with a card** with [this form](https://github.com/BakerSixCo/Bastion/issues/new?template=card-problem.yml).
- **Test it** on your phone and radios, and [report bugs](https://github.com/BakerSixCo/Bastion/issues/new/choose).

Details are in [CONTRIBUTING.md](CONTRIBUTING.md). Volunteers who chose to be credited are listed in
[CONTRIBUTORS.md](CONTRIBUTORS.md).

## What you need

- An Android 10 or newer phone with a 64-bit (arm64) processor. Maps, the library and cards work on any such phone;
  the optional on-phone AI model needs 12 GB of memory. Development and testing use a Samsung Galaxy S24+ and the
  Android emulator.
- For messaging: the Meshtastic app and a Meshtastic radio. Optional: ATAK-CIV for the team picture, Kiwix for
  reading ZIM files.

## Build from source

```bash
cd android
./gradlew :app:assembleDebug        # APKs in app/build/outputs/apk/debug/ (one per ABI)
./gradlew :app:testDebugUnitTest    # unit tests
```

Needs JDK 17 or newer and the Android SDK (platform 36, build-tools 35.0.0), or open `android/` in Android Studio.
Install the `arm64-v8a` APK on a phone, `x86_64` on the emulator. Map packs are built with `tools/map-build.ps1`, and
a phone is set up with `tools/provision.ps1` (Windows PowerShell).

## Documentation

- [docs/FAQ.md](docs/FAQ.md): questions and answers.
- [docs/build-sheet.md](docs/build-sheet.md): specifications, component choices and open decisions.
- [docs/status.md](docs/status.md): progress and test results, each labelled emulator, named phone, simulated or not
  tested.
- [CLAUDE.md](CLAUDE.md): the project's rules and decisions. BASTION is built with help from AI coding assistants
  (Claude and others) working under these rules; the maintainer sets the direction, and every change is tested.

## License and credits

- **Code:** [GPL-3.0](LICENSE).
- **Card text** keeps its sources' terms. Most quotes are from US government works, which are public domain. Quotes
  from WHO and ICRC's *Basic Emergency Care* (2018) are © WHO and ICRC, used under
  [CC BY-NC-SA 3.0 IGO](https://creativecommons.org/licenses/by-nc-sa/3.0/igo/).
- **Map data:** USGS and BLM (public domain); roads © [OpenStreetMap](https://www.openstreetmap.org/copyright)
  contributors (ODbL).
- **Built on** [Kiwix](https://kiwix.org) (libkiwix, GPL-3.0), [Meshtastic](https://meshtastic.org) protobufs
  (GPL-3.0), Google's LiteRT-LM (Apache-2.0), PdfBox-Android (Apache-2.0) and [Vosk](https://alphacephei.com/vosk/)
  (Apache-2.0).

BASTION is an independent project. It is not affiliated with or endorsed by Meshtastic, TAK, Kiwix, or any government
agency.

## Disclaimer

BASTION gives best-effort emergency information. It is not medical advice and does not replace training, a paper map
and compass, or calling for help. Check a card against its source when you can, and if you can reach emergency
services, call them. BASTION is provided as is, without warranty (GPL-3.0, sections 15 and 16).
