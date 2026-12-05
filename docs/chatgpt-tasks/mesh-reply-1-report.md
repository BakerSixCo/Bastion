# Mesh inbox replies

**Lane A queue. No further task is runnable at upstream `b52b705`.** The new matcher task belongs to Lane B. Lane A is waiting for a zero-wrong matcher replay, the accessibility prerequisite merge, or a Trail Sense APK. Factory evidence is complete through batch 35.

The Mesh inbox opens a blank reply composer for the selected message. It shows the destination, any public-channel warning, and the live UTF-8 byte count. Send requires a user tap and one valid payload. Text comes from the editor or from an explicit selection of bundled approved radio text. The selected card text is read-only. An oversized payload stays in the editor for correction.

The listener binds the composer to an exact live message and conversation, then looks up the notification again at send time. The typed reply and automatic responder share one Android RemoteInput handoff. A successful handoff says “Handed to Meshtastic.” If the action is gone or unusable, the user can open the ordinary Meshtastic share screen and choose a destination there.

## Verification

- **Compile tested.** With Temurin 21, `android/gradlew.bat -p android --offline :app:testDebugUnitTest :app:assembleDebug` succeeded. The x86_64 test APK SHA-256 was `351d147bad63b13ffb1fae0f97d8d8e58368c58387e62a7f937c514a4298bea4`.
- **JVM correctness tested.** 270 passed, two skipped, zero failures. All four new tests passed. They cover the 200-byte boundary with multibyte text, approved radio text and its prefix, exact message and conversation matching, and the manual composer’s permitted inputs.
- **App launch tested on emulator.** Installed with `adb install -r -d`, launched `com.bastion.terminal/.MainActivity`, and opened Mesh on `emulator-5554` (API 37, x86_64) with Meshtastic Android `2.8.4 (29322943) google`.
- **Reply correctness tested on simulated radio.** Sim B sent a synthetic LongFast message using `meshtastic --host localhost:4404 --ch-index 0 --sendtext … --listen`. BASTION showed the channel and public warning. I typed a fresh test reply and tapped Send. The UI showed “Handed to Meshtastic” and the Sim B CLI decoded the exact payload in a text packet. A prior direct-message setup attempt received a simulator `NO_CHANNEL` NAK, so the live test used LongFast. Direct-message delivery, a real radio, and companion version 2.8.5 remain untested.
- **Expired reply tested on emulator and simulated radio.** Reopening the same inbox record after the reply showed the action was unavailable. Send was absent. “Open in Meshtastic” opened the companion’s share screen, and the fallback test text did not appear at Sim B. I dismissed the preview without sending.
- **Emulator cleanup verified.** Ordinary installation hit the storage reservation despite available space. I temporarily adjusted the emulator’s thresholds and restored both defaults after reinstating the prior APK. I restored the pending PDF and the original Meshtastic profile selection, and removed the task’s temporary ADB tunnel. The prior APK and Library database hashes matched. The simulated inbox records and the recent loopback profile may remain visible in the companion.

Changed `MeshInbox.kt`, `MeshAutoResponder.kt`, `MeshReply.kt`, `MeshScreen.kt`, `MeshReplyDialog.kt`, and `MeshReplyTest.kt`.
