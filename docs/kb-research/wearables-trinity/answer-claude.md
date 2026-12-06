**Claude (sealed before reading the others, 2026-12-06)**

1. **Worth it?** A small version is, but not the cluster alarm as stated.
   - In the backcountry, elevated heart rate across a group is mostly exertion, climbing, heat or excitement. True emergencies are rare, so an area-wide "elevated" alarm would mostly be false. Alarm fatigue then teaches people to ignore it.
   - The proven uses of wearable heart rate in the field are three:
     - man-down or lone-worker alerts: no heart rate, no movement, or a fall, as in BS 8484-style lone-worker devices;
     - heat-strain monitoring: military and firefighter physiological status monitoring. USARIEM's ECTemp estimates core temperature from a heart-rate series (Buller et al. 2013), and the Physiological Strain Index (Moran 1998) combines heart rate with core temperature;
     - a simple team roster: who checked in and when.
   - A cluster is only meaningful together with something else, for example several people elevated and not moving, or elevated at rest.
2. **Watches from an Android phone, offline:**
   - **Apple Watch:** not possible. It pairs only with an iPhone.
   - **Garmin:** "Broadcast heart rate" sends the standard Bluetooth heart-rate profile live. BASTION can read it directly, but that needs Bluetooth scan and connect permission (an owner decision).
   - **Wear OS / Galaxy Watch:** heart rate reaches Health Connect only periodically (minutes), so it is not live. A live feed needs a small companion watch app, which is more work.
3. **Simplest design:**
   - Opt in per person, with Health Connect read first (no Bluetooth permission) and the Garmin broadcast later.
   - On the wearer's own phone: an alarm for no heart rate or no movement for N minutes, which asks "Are you OK?". Unanswered, it sends a fixed "CHECK ON <name>" notice with the position over the mesh.
   - Optional team status: a compact heart-rate number plus "last seen", every 10 to 15 minutes, on the private channel only, using Meshtastic's standard health telemetry (heart_bpm) rather than a new format.
   - A "check in?" suggestion only when heart rate is high at rest for a sustained time. It is never an alarm for exertion.
   - Logged privately, covered by the wipe PIN, never on a public channel.
4. **Do not build:** an area-wide "elevated heart rate" cluster alarm, any diagnosis or illness label, wrist SpO2 or temperature as decision data, or live streaming over LoRa.

BUILD LATER (after the phone MVP): man-down check-in from watch heart rate and movement, plus an opt-in team status; no cluster alarm.
