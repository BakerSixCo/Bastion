## 1. What should BASTION adopt?

**Now, in order:** (1) a “Where am I?” card people can read aloud or send, (2) search inside the official emergency guides, (3) a check that the trip’s maps actually work offline, and (4) a temporary trail to retrace. All four help someone carrying only a phone.

**Later:** Put curated Kiwix and Kolibri collections at the base station. Prioritize receiving local NOAA weather warnings over aircraft tracking. Try a LoRa relay pod only after a two-radio field test shows where messages stop getting through. Regional radio references and USFS layers can travel as dated content packs. [NOAA Weather Radio](https://www.weather.gov/nwr/allhazards)

**Never build into BASTION:** wild-food edibility ratings, personalized avalanche or altitude-sickness verdicts, live stream gauges, or a mesh button that implies dispatch. Drop drone, gunshot, jamming, radiation and 406 MHz beacon detection from this layperson roadmap. Skip phone whistles, Morse flashers, AR peaks, games and media. A physical whistle works with a dead phone.

## 2. What counts as passing?

1. **Location card.** Copy OS Locate’s readable grid reference. From Emergency, show latitude/longitude, MGRS, fix age and estimated accuracy. Let the user choose a recipient and hand the message to Meshtastic. **Pass:** nine of ten first-time users read a test position correctly within 30 seconds. With GPS unavailable, users can still request help; with the receiving radio off, the app never claims delivery. BASTION saves no coordinates. A radio acknowledgment proves no person has read the message. [OS Locate](https://shop.osmaps.com/os-locate-faq/) · [Meshtastic delivery states](https://meshtastic.org/docs/software/android/user/messages-and-channels/)
2. **Guide search.** Copy Kiwix full-text lookup. Search the 57 official pages using typed or spoken words and human-reviewed synonyms. Open the complete matching section with its heading, publisher and date so warnings stay attached to instructions. **Pass:** on 20 predefined layperson queries, at least 18 put the reviewer-selected section in the first three results. Every displayed passage matches its source. [Kiwix search](https://pwa.kiwix.org/)
3. **Map readiness.** Copy Avenza’s local map import. Show exactly where each PC-built pack supports viewing, elevation and routing. **Pass:** in airplane mode, a complete pack draws the map and calculates the test route. Removing elevation data or crossing the pack boundary identifies the specific gap before departure. [Avenza offline import](https://support.avenzamaps.com/hc/en-us/articles/360035193192-How-can-I-load-maps-with-no-internet-connection)
4. **Retrace.** Copy Apple Watch Backtrack. Recording starts deliberately and stays in memory. Explain up front that closing the process loses the trail. **Pass:** record a forked walk with the screen locked, follow the recorded fork back, show gaps where fixes were lost, and recover zero points after restart or wipe. [Apple Backtrack](https://support.apple.com/en-gb/guide/watch/apd25bfcec3f/watchos)

## 3. What belongs beside BASTION?

Use OsmAnd for permanent GPX tracks and multi-stop planning, Meshtastic for the live node map, ATAK for team actions, Briar for offline phone-to-phone messaging, and Cryptomator for a local document vault. BASTION’s wipe PIN cannot erase another app’s records. [OsmAnd](https://osmand.net/docs/user/plan-route/create-route/) · [Meshtastic](https://meshtastic.org/docs/software/android/) · [Briar](https://briarproject.org/manual/) · [Cryptomator](https://docs.cryptomator.org/android/vault-management/)

## 4. What does NOMAD teach?

Copy its curated collections. Skip its chat. Searching uploaded documents can locate a passage; it cannot establish that a generated instruction preserves a warning or exception. NOMAD’s README supplies no answer-validation evidence. BASTION can measure whether people find the right official passage and show them exactly what the publisher wrote. [Project NOMAD](https://github.com/crosstalk-solutions/project-nomad)