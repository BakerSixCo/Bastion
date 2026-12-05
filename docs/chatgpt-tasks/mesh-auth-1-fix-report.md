# mesh-auth-1-fix

- Blank-title, non-group notifications with a named sender are classified as direct messages before the public-broadcast setting is checked.
- Locate and pin require a direct message with an approved Meshtastic node ID. The inbox stores ID approvals alongside the sender name. Legacy name approvals still allow card questions. The inbox and FAQ explain how to approve a node.
- Locate matches a unique full callsign or either side of a combined short and long callsign, ignoring case. Distance uses the sender's matched position. Unknown targets receive a message naming the unresolved target.
- The channel-pin regression uses valid coordinates, verifies parsing, and checks for a fresh rejection on each attempt.
- The rolling transmit cap reserves one slot per answer, including multi-packet replies. Implicit navigation requires explicit direct-message authorization.
- Release mesh logs use fixed event names and numeric counts. Sender details are guarded by the debug build flag. The source guard and phone check cover the mesh path.

Meshtastic Android v2.8.5 builds each message's Person key from the node's user ID and supplies a conversation title for channel messages. The second review identified the conversation shortcut as Meshtastic’s PKI indicator. See the mesh-auth-1-fix-2 report for the updated authorization rule. [Meshtastic notification implementation](https://github.com/meshtastic/Meshtastic-Android/blob/v2.8.5/core/service/src/androidMain/kotlin/org/meshtastic/core/service/MeshNotificationManagerImpl.kt)

## Verification

- Compile and package passed with offline Gradle tasks :app:assembleDebug and :app:assembleDebugAndroidTest.
- Emulator regression passed 1/1 with adb install -r and am instrument on emulator-5554. Both previous APKs were restored.
- Offline :app:testDebugUnitTest rerun passed with 427 passed and 3 skipped. The first attempt had one pod simulator socket abort that did not recur.
- Offline :app:lintDebug still fails on the existing UseKtx finding in Disclaimer.kt:39, present on the origin base. The mesh finding was fixed and cleared on rerun.

Live simulated-radio delivery was not tested. The emulator has no BASTION notification-listener grant.
