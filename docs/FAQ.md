# The basics

## What is BASTION?
An offline field terminal on an Android phone: a library you can search, checked answers, maps and routes, a sky tool, calculators, an emergency guide, and messages over Meshtastic radios. It is built to work with no signal at all.

## Does BASTION use the internet?
No. BASTION never connects to the internet. Its one network connection is to the Meshtastic app's TAK server on the same phone (address 127.0.0.1), which never leaves the phone. Maps, references, documents and models are files copied onto the phone; BASTION never downloads them.

## Does it need a Google account?
No. A dedicated BASTION phone is set up with no accounts at all (the device-manager setup requires that), and everything BASTION needs comes in its kit. Google's own offline speech pack does need an account to download, which is why BASTION brings its own speech model.

## What works with no signal?
Everything: the guides, library search, maps with walking and driving routes, the Sky tool, the calculators, the emergency guide, and radio messages through Meshtastic. Nothing in BASTION waits for a network.

# Asking questions

## Where are the first-aid and survival guides?
In Guides. They are official U.S. government pages, shown word for word. Tap a red emergency tile or a topic to open a page, or type a few words to list the pages whose topic names or headings hold them. Typing does not answer a question; it only finds pages. "Search the library" at the bottom searches your own documents and references.

## Why does Ask sometimes say "Not answered, read these"?
BASTION only shows an answer that was written and checked before it reached the phone (a "card"). When no checked card matches your question, it shows the best passages from your library instead, so you read the source yourself. Showing nothing is better than showing a wrong answer.

## Does the AI make up answers?
Not in BASTION's release builds: AI-written answers are switched off, because in blind tests every model small enough for a phone got about half of its shown answers wrong. The phone's model is used only for narrow jobs, such as choosing between close matches, and only where that has been measured.

## Can I speak a question?
Yes. In Guides, tap the microphone and say a topic: the words fill the box and narrow the list, and nothing opens by itself. In library search, say one question: the words appear in the box, and BASTION waits two seconds before searching so you can fix a mishearing. Speech is turned into text on the phone; nothing is recorded or sent. The microphone is used only in Guides and library search, never for radio messages.

## Can I add my own documents?
Yes. In Library, import a PDF, EPUB, text or Markdown file, or copy files over USB into BASTION's docs folder (Android/media/com.bastion.terminal/docs); they are added when BASTION starts. Group them into packs (trip, hunting, team and others) and choose which packs Ask searches.

## A big PDF was "left out". Why?
Some very large PDFs need more memory than a phone has. If reading a file stops BASTION, it is left out from then on instead of stopping BASTION again, and the Library says so. A file picked in Library can be up to 20 MB; one copied into the docs folder, up to 200 MB. A smaller edition, or the file split on a computer, will work.

# Maps and finding your way

## Where do the maps come from?
Map packs are built on a computer from US government data (USGS topo maps and elevation, BLM public land, Forest Service roads and trails) and OpenStreetMap roads, then copied to the phone. BASTION never downloads map tiles.

## Can I trust the routes?
Routes, distances and times are computed from the map data, never by the AI. They do not know about rivers, small cliffs, deadfall, snow, private land, closures, washouts or gates, and the screen says so. Check the ground.

## Why is BASTION's bearing different from my compass?
BASTION gives true bearings (map north). A magnetic compass points to magnetic north, which differs by the local declination printed on USGS topo maps. Correct for it as the map's declination diagram shows.

## How do I find north at night?
In Guides, tap "Search the library", then open "Sky: north star, moon and twilight". It shows where Polaris (or, south of the equator, the south celestial pole), the Big Dipper, Cassiopeia and the Southern Cross are right now, with moonrise, moonset and twilight times, all computed from your GPS position and the phone's clock. The button under it opens the Army manuals on finding direction by the stars.

## Does it speak directions with no signal?
Only with an offline voice installed on the phone. Without one, BASTION shows directions on screen and says so; it never uses an online voice.

# Radio messages (Meshtastic)

## What does BASTION send over the radio?
Only answers from approved cards (in their short radio form), fixed notices, navigation lines (distance and bearing), and text you typed and chose to send. Never text written by the AI, and never dictated speech.

## Why do I press Send in the Meshtastic app?
The Meshtastic app does not let other apps send for it. BASTION hands your text to Meshtastic, and you press Send there. A reply to a message in BASTION's inbox can go back through Meshtastic's own reply button. A USB radio that BASTION drives itself (the "pod") is being built.

## What do "?", "@", and "+" do at the start of a message?
"?" asks BASTION for a card. "@" asks where a unit is ("@base" is this phone), and "+" shares a map pin. Location requests and map pins require a direct message from a radio whose node ID you approved. Earlier name approvals still allow card questions. Ask the radio to send a direct message, then approve its node in the inbox. Auto-answer is off until you switch it on.

## Can BASTION tell me a message arrived?
Not through the Meshtastic app: BASTION can only say it handed the message to Meshtastic, so check delivery in Meshtastic. With the USB pod, BASTION will say "delivered" only when the other radio confirms it; a channel message can only ever show "heard by the mesh".

# Doing it in Meshtastic, ATAK and Kiwix

## How do I share our channel with someone?
In Meshtastic, not BASTION. Open Meshtastic → Settings → Channels: it shows a QR code for your channels. The other person scans it in their own Meshtastic app (on its channel screen, Scan QR code). If their app asks, they should add the channel rather than replace their channels. Do it in person and never send the code or its link by text, email or photo: anyone who has it can read the channel. Only scan codes from people you trust, because scanning also changes the radio's settings. This is not the same as sharing your radio as a contact (next question).

## How do I share my radio as a contact?
In Meshtastic → Nodes, tap your radio, then under Actions tap Share contact. A QR code appears ("Share Contact"). The code holds your radio's name, number and public key, not the channel key: it does not let anyone read your channel. Settings → Setup guide, step 5.

## How do I add someone else's radio from their contact QR code?
Scan their contact code with the phone's camera app (not inside Meshtastic). The link opens in Meshtastic, which offers to add the contact; with your radio connected, confirm it. You can then send their radio encrypted direct messages.

## How do I connect my radio?
In Meshtastic → Connection, pair the radio over Bluetooth (the PIN is on the radio's screen, or 123456 on radios without one). Set your region when Meshtastic asks (United States = US); a radio transmits nothing until its region is set. Then send a test message in Meshtastic. Settings → Setup guide, step 3, has the same steps.

## How do I make a private channel?
In Meshtastic → Settings → Channels, add a channel, give it your own name and let the app make a new key. The default channel (LongFast) uses a key everyone knows, so anyone in range can read it. Settings → Setup guide, step 5.

## How do I see mesh radios on the ATAK map?
In Meshtastic → Settings → Advanced → TAK Server, switch on the local TAK server, set the TAK mesh channel to your private channel, and export the TAK data package. Import it in BASTION (Mesh → Units and TAK) and tap “Send to ATAK” there. Settings → Setup guide, step 9, has every step.

## What does BASTION show from ATAK?
Everything your team shares over TAK, to read in one place: units and markers (coloured friendly, hostile, neutral or unknown, with their notes; a report past its stale time is marked stale and kept as a last known position for 12 hours), routes and shapes on the map, team alerts (911, ring the bell, troops in contact, geofence) as a red banner at the top of Home with the distance and direction from you, and CASEVAC 9-line requests. An alert vibrates the phone slowly and quietly for about ten seconds, with no sound (like an alarm, also on Mute; Mesh → Units and TAK lets you feel it). It stays until its sender cancels it; "Hide here" hides it on this phone only. To answer, cancel or edit anything, use ATAK ("Open ATAK" on the banner). To go there, use Map → Go to: BASTION computes its own route. Alerts, markers, routes, shapes and CASEVAC cross the mesh only when every radio has firmware 2.8.1 or newer; older radios carry positions and chat only. A CASEVAC sent from ATAK currently arrives without its 9-line (Meshtastic sends it as a map marker): BASTION says so; ask the sender for the details by radio or chat.

## Where are Wikipedia pages with pictures?
In the Kiwix app, if it is installed. BASTION searches its own copies of the reference files; files downloaded inside Kiwix are not shared with BASTION.

# Privacy and security

## Does BASTION track where I am?
It uses GPS while running and keeps the latest position in memory only; it is not stored. Your position leaves the phone only in a message you send, or when auto-answer (off unless you switch it on) answers an "@base" direct message from a radio with an approved node ID.

## What does the wipe PIN erase?
Typed on the lock screen, the wipe PIN erases BASTION's private data: messages, notes, your imported documents and their index, the casualty log, approved radios and settings. BASTION then opens as if the PIN were the normal one. It keeps the PINs, the AI model, and the maps, references and kit documents in BASTION's media folder. It does not erase other apps (Meshtastic, ATAK, Kiwix). A whole-phone wipe for dedicated phones is planned, not built.

## Are my messages encrypted?
Meshtastic encrypts each channel with its key. Use a private channel and share its QR code only in person. BASTION's auto-answer replies only on private channels unless you change that. Backups of BASTION's data are switched off.

# Phones and setup

## Which phones can run BASTION?
Android 10 or newer, a 64-bit ARM phone, with GPS. 8 GB of memory runs everything except the chat model, which needs 12 GB. Tested so far on a Galaxy S24+.

## How do I add maps, references and the speech model?
They come in the kit. Over USB, copy map packs (.bmap) to Android/media/com.bastion.terminal/maps, references (.zim) to its zim folder, documents to docs, and the speech model folder to speech (phone storage or SD card). Then use Settings, Rescan for references; maps and the speech model are found when you open them, and documents when BASTION starts.

## Why can't I leave BASTION?
"Lock phone to BASTION" (Settings, device manager) keeps the phone in BASTION and its companion apps. Switch it off there.

## Can I share files with another BASTION phone?
Send them with Android's share sheet (Quick Share works with no internet), then import them in the other phone's Library. Showing the library to phones without BASTION over a local hotspot is approved but not built yet.

## Something went wrong. How do I report it?
Settings, Phone check, Save report: it records the phone, BASTION's version and the last times BASTION crashed or stopped, with no message text, in BASTION's media folder for copying over USB.
