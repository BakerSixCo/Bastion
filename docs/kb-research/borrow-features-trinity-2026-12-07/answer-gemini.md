### 1. Now, Later, Never

**Now (ranked for a lay person without signal):** 1. **SOS beacon** (flash Morse, siren, mesh coordinates); 2. **In-memory GPS breadcrumb track**; 3. **Multi-stop routes with Naismith time**; 4. **Emergency radio frequency reference**; 5. **Barometric storm alert and wind chill**; 6. **USFS public-land overlay**.

**Later:**
- **Base station:** NOMAD-style curated ZIM, map, and APK packs (loaded onto phones via USB or share sheet); RTL-SDR feeds (`readsb` ADS-B aircraft, `Direwolf` APRS weather and stream gauges, NOAA, SSTV, 406 MHz SARSAT monitor) relayed over LoRa as TAK or text.
- **LoRa pod:** Autonomous position beacon and SOS relay while the phone sleeps.

**Never:** Plant or mushroom edibility (lethal, banned); AI chat (hallucinations, banned); Bluetooth chat or direct BLE radio links (banned, short range); phone map downloads or live stream gauges (banned); avalanche or altitude-sickness scores (dangerous false confidence—keep verbatim guides and slope shading); phone two-bearing triangulation (10°–20° compass error); wildlife, hunting, or journal features (use Kiwix and Notes); gunshot, drone, jamming, gamma detectors, LoRa voice, geologic maps, CyberChef, media, games (gimmicks or bloat).

### 2. "Now" Feature Specs

1. **SOS beacon:** Copy **Garmin inReach SOS** (guarded slider) and **Trail Sense** (strobe, siren). *Constraint:* No BT or radio permission; pass WGS84 and MGRS text to Meshtastic via Intent or USB serial with zero disk writes. *Check:* With zero network or BT permissions, a 3 s slide emits ITU Morse SOS (±10% timing), ≥85 dBA 3 kHz tone at 1 m, hands simulated GNSS coordinates (<5 m error) to Meshtastic in <2 s, and writes zero flash bytes.
2. **Breadcrumb track:** Copy **Garmin TrackBack**. *Constraint:* Volatile RAM ring buffer only; no disk saves or GPX files; clear on close or wipe PIN. *Check:* 5 km walk draws a polyline within 15 m at <3% battery/h; zero coordinate bytes on flash before or after wipe PIN.
3. **Multi-stop Naismith time:** Copy **CalTopo** (Naismith-Langmuir math on local DEM). *Constraint:* Deterministic code; GPS start stays in RAM. *Check:* Benchmark route (+600 m, -800 m) matches reference math within ±1 min offline and warns past sunset.
4. **Radio frequencies:** Copy **DHS NIFOG** and **RepeaterBook**. *Constraint:* Verbatim FCC, NOAA, and USCG tables with publisher and date. *Check:* FRS, GMRS, CB, NOAA, Marine Ch 16, and simplex channels match official tables to exact kHz with source and date.
5. **Barometric alert and wind chill:** Copy **Garmin Fenix Storm Alert** and **2001 NWS Wind Chill**. *Constraint:* Sea-level-adjust pressure via DEM elevation so climbs never fake storms; hide without sensor. *Check:* 4 hPa/3 h sea-level drop alerts; 300 m steady climb does not; wind chill matches NWS chart within ±0.5°F.
6. **USFS overlay:** Copy **CalTopo (USGS PAD-US)**. *Constraint:* Built offline on PC. *Check:* Matches PAD-US within 10 m across 10 test inholdings.

### 3. Existing Apps Beside BASTION

Reuse maintained apps instead of custom code: **KeePassDX** or **Cryptomator** (encrypted ID/prescription vault), **Meshtastic** and **ATAK** (BLE link, node map, tactical action), **RTranslator** (offline translation), **Briar** (local P2P chat outside BASTION's permission model), **APRSdroid** and **Robot36** (APRS/SSTV via audio cable), plus **PeakFinder**, **VLC**, and **Kolibri** (AR peaks, media, education).

### 4. What Project NOMAD's AI Teaches BASTION

NOMAD spots a real gap BASTION shares, then picks a reckless fix. Panicked laypeople search plain symptoms ("generator headache"), not agency headings—where BASTION's title-only Guide search fails. Yet NOMAD's uncited, unverified Ollama chat is dangerous: LLMs hallucinate procedures, hide provenance, and drain battery. Fix **retrieval**, never **generation**: index the 57 guides with deterministic offline passage search (**SQLite FTS5/BM25**) plus a curated symptom-synonym table jumping straight to the highlighted verbatim paragraph, publisher, and date.
