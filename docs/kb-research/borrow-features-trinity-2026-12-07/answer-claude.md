**1. Now, later, never**

Now, ranked by value to a lay person with no signal:
1. Track recording with "walk back the way I came" and GPX export. Getting lost is the commonest backcountry emergency, and backtracking is the proven fix.
2. An SOS screen: large-print coordinates (lat/long and MGRS), flashlight Morse SOS, and a fixed distress message with computed position that the user sends to the mesh by tap.
3. A radio frequency reference (FRS/GMRS channels, NOAA Weather Radio, marine 16) as an official Guides page.
4. Go-to-point: bearing and distance to a marked waypoint, plus Naismith time on multi-stop walking routes.
5. A wind chill calculator (NWS formula). Cheap, but low value.

Later:
- Pod: live node map and position broadcast, which the serial API provides properly.
- Pod or later: barometric storm trend, once measured on real phones.
- Base station: NOAA weather radio, APRS and ADS-B receive by SDR; 406 MHz beacon receive only as a curiosity; Kolibri; NOMAD-style browser serving, which the libkiwix server plan already covers.

Never:
- Edibility ratings (owner rule), and wildlife or scat guides.
- Avalanche and altitude-sickness "assessments". They are diagnosis by app and give false assurance; show the official pages instead.
- Drone, gunshot or jamming detection and the gamma spectrometer: unproven for lay users, with dangerous false negatives.
- Stream gauges (they need internet), AR peaks, games, media player.
- Bluetooth phone-to-phone chat, LoRa voice, machine phrase translation, AI chat.

**2. Method, constraint, acceptance check**

1. Tracks. Copy Gaia GPS and OsmAnd: a user-started foreground service, GPX 1.1, a backtrack line.
   - Constraint: this breaks "location never stored", so it needs an explicit owner decision. It should be off by default, kept in private storage, erased by the wipe PIN, and never sent anywhere automatically.
   - Pass: a 5 km walk with the screen off and one app kill gives a continuous track within 15 m of a reference GPS; the GPX opens in OsmAnd and ATAK; the wipe PIN removes it.
2. SOS screen. Copy the Emergency Plus app's coordinate screen and Garmin's fixed preset messages.
   - Constraint: fixed wording plus a computed position, in one message of 200 bytes or less, sent only on the user's tap through the Meshtastic share or pod. The screen must say plainly: "This may reach no one. It does not call rescue."
   - Pass: the sent position equals the current fix; no radio or no fix is shown honestly; Morse timing meets the ITU standard.
3. Frequencies. Copy the FCC Part 95 channel tables and the NWS station list, word for word with publisher and date.
   - Pass: the page matches the source exactly, and a filter on "GMRS" finds it.
4. Go-to-point. Copy Garmin's Sight 'N Go and Naismith's rule as used in CalTopo.
   - Constraint: computed in code, with GPS course preferred over the magnetometer and a calibration warning when the magnetometer is used.
   - Pass: the bearing is within 1 degree and the distance within 1% of a geodesic reference across 20 point pairs; times match hand-worked Naismith examples.
5. Wind chill. Copy the NWS 2001 formula.
   - Pass: it reproduces the NWS chart cell for cell.

**3. Recommend beside, don't build**

- Real SOS: a 406 MHz PLB, a Garmin inReach, or the phone's own satellite SOS. Say this on the SOS screen. Mesh SOS is not rescue.
- Phone-to-phone chat without radios: Briar (Bluetooth and Wi-Fi, proven and maintained).
- Node map, position sharing and team tracking: the Meshtastic app and ATAK, until the pod works.
- Peak identification: PeakFinder, which works offline.
- Education: Kolibri.
- Encrypted vault: Android's own encryption plus the planned Keystore scheme; no new vault.
- Plants and wildlife: none. Don't endorse any edibility app.

**4. Project NOMAD's AI**

It teaches nothing to copy. A general model answering over uploaded documents with no citations, answer checks or warnings is the design BASTION already rejected, and nothing on its page shows the wrong-answer rate was ever measured. Treat it as confirmation: keep "no chat model in release".

The useful lessons are outside the AI:
- Curated content collections that install in one step.
- Zero-install access from any browser on the local network, which BASTION's planned read-only hotspot share already matches.
- Honest labelling: if BASTION ever returns to generated answers, it should publish the measured error rate, which NOMAD does not.
