# Disclaimer gate

- Build. Offline debug and test APKs assembled. Both disclaimer JVM tests passed. The unrestricted JVM run failed at the existing `KitImportGuardTest.eachKitFileIsMarkedBeforeItIsRead` assertion for document bundles. Neither file involved in that assertion changed on this branch.
- Emulator. Both Compose tests passed. First consent appeared with no stored record. Accepting wrote the terms hash, terms version, app versions and timestamp. A temporary terms bump from 1 to 2 reopened the screen. A separate app versionCode bump from 29939992 to 29939993 with terms 1 opened normal navigation. The bump edits were reverted.
- Scope. Settings → About → Legal uses the same text. Emergency access before acceptance offers approved guides. The foreground service was running with the gate open. Mesh notification handling and TalkBack were code-reviewed. Wipe coverage checks the preference keep-list without running a wipe.

The screenshots precede the final emergency-button color adjustment. The emulator retains its test consent record because automatic approval review rejected removing the preference file under the standing app-data rule.

[First consent](../screens/disclaimer-1/first-consent.png) · [Terms bump](../screens/disclaimer-1/terms-bump.png)
