# wipe-2 stage 1

## Implementation

- **Code-reviewed only.** `DeviceManager.kt` requests a device-owner factory reset with `wipeDevice(0)` on API 34 and later and `wipeData(0)` on earlier supported versions. `AppLock.kt` removes the `docs/` folder on each available BASTION media volume before requesting that reset. The zero flags leave removable storage formatting off.
- **Code-reviewed only.** The ordinary wipe clears app data using the keep-lists and replaces the `lock` preferences with `wiped_at` and `open_once`. Reopening consumes `open_once`. Removing PINs later preserves the Meshtastic cutoff. A thrown reset request follows the ordinary path and passes a one-time notice to the relaunched activity.
- **Tested on the JVM for wording.** `LockUi.kt` uses the mode-specific disclosure on the security card and in the wipe PIN setup dialog. `DeviceCard.kt` uses the same device-owner disclosure. The text covers companion app data, SD reference files, and recovery from flash after app-only deletion.
- `WipePolicyTest.kt` covers the API 34 boundary, both keep-lists, multi-volume document cleanup, and the disclosures. `AppLockTest.kt` checks the exact preference keys using isolated test preferences and checks cutoff retention when PINs are removed. It never invokes the wipe.

## Verification

Ran from `android/` with the offline dependency cache:

```powershell
.\gradlew.bat :app:testDebugUnitTest :app:lintDebug :app:compileDebugAndroidTestKotlin --offline --continue
```

| Check | Result |
| --- | --- |
| Compilation | **Tested with Gradle.** Debug app, JVM tests, and Android instrumentation Kotlin compiled. |
| JVM correctness | **Tested with `:app:testDebugUnitTest`.** Gradle XML recorded 550 cases, 547 passed, three skipped, and zero failures. All four `WipePolicyTest` cases and all five `PinTimingTest` cases passed. |
| Simulated radio | **No standalone sandbox check.** The runner identified `PodLiveSimTest` as dependent on unavailable localhost access. In this full run, Gradle XML recorded the channel case as passing and the ignored direct case as skipped. Simulator availability was not verified separately. |
| Map pack routing | **Not tested.** Both `StatePackRouteTest` cases skipped because `BASTION_MAPS` was unset. |
| Lint | **Tested with `:app:lintDebug`.** The command failed on the three `TrustAllX509TrustManager` findings from the read-only Bouncy Castle cache path anticipated by the spec. The report had no other errors. |
| Whitespace | **Tested with `git diff --check`.** Passed. |
| App launch and UI | **Not tested.** No emulator or `adb` in this lane. |

## Checks for Claude

- **Not tested on an emulator.** Run `AppLockTest` to check PIN validation, throttle, cutoff retention, and exact lock preference replacement. Check the security card and wipe PIN dialog in both modes and the device card in device-owner mode.
- **Not tested on an emulator.** On disposable test data, verify that an ordinary wipe relaunches without either PIN, clears the library and `docs/` files on each attached volume, preserves ZIMs, maps, and companion data, and keeps older Meshtastic notifications out of the inbox. Use seeded `docs/` files to verify re-import behavior because BASTION can recreate an empty import folder on launch.
- **Not tested on an emulator.** On a clean device-owner emulator, verify the reset on API 34+ and the legacy call on API 33 if available. Check removable media preservation and the app-only fallback and its relaunch notice when Android rejects the reset request. Keep the actual wipes out of instrumentation.
- **Not tested under storage failure.** The app can only remove folders from accessible volumes. It logs an unsuccessful media deletion and continues the wipe. Stage 2 encryption and flash recoverability are outside this task.
