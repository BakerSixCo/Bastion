# mesh-auth-1-fix-2

Locate and pin now require a direct notification with a Meshtastic PKI shortcut matching its approved sender node ID. The same condition controls implicit navigation from a card question. Card questions retain name-based approval. The Mesh screen explains that limit, shows approved node IDs, and identifies the PKI requirement for older radios. Setup Guide describes the same requirement.

Meshtastic v2.8.5 passes the contact key as the notification shortcut, maps the PKI-encrypted packet flag to channel 8, and combines the channel and node ID into the contact key. BASTION checks the marker provided by Meshtastic. [Notification shortcut](https://github.com/meshtastic/Meshtastic-Android/blob/v2.8.5/core/service/src/androidMain/kotlin/org/meshtastic/core/service/MeshNotificationManagerImpl.kt#L1191) · [Packet mapper](https://github.com/meshtastic/Meshtastic-Android/blob/v2.8.5/core/model/src/commonMain/kotlin/org/meshtastic/core/model/util/MeshDataMapper.kt#L44) · [Contact key encoding](https://github.com/meshtastic/Meshtastic-Android/blob/v2.8.5/core/model/src/commonMain/kotlin/org/meshtastic/core/model/NodeAddress.kt#L50)

The inbox now persists the direct-message flag. The v1-to-v2 schema migration preserves existing rows and defaults their new flag to false because their original notification group state is unavailable. Unresolved locate replies use straight quotes. The first review report now points to the source of the PKI marker.

## Verification

- Compile and package passed with offline :app:assembleDebug and :app:assembleDebugAndroidTest.
- Offline :app:testDebugUnitTest passed with 428 passed and 3 skipped.
- MeshAuthorizationTest passed 2/2 on emulator-5554 using adb install -r and am instrument. The fixture proved that an approved matching PKI message clears the action gate, then the responder declined to send because the test supplied no reply action. The fixture approval was removed and both prior APKs were restored.
- Live simulated-radio delivery and the inbox upgrade with existing messages were not tested. BASTION has no emulator notification-listener grant.
- Offline :app:lintDebug passed with no new issues. This run used the task branch rebased on 88d961de, which includes the Disclaimer lint fix.
