# One whole message per radio answer

`MeshAutoResponder` uses the existing one-message formatter for approved card radio text. A matched card whose complete reply exceeds 200 UTF-8 bytes gets the fixed unavailable notice. When the titled notice itself exceeds the limit, the existing untitled notice fits in one message.

Locate and nearest-place commands each send one position or place reply. When a walking route is available, both paths use the same sender to follow with one unnumbered `NAV:` message. The route names its destination and includes its summary, the consecutive whole legs that fit, and the count of any omitted legs. If the summary cannot fit with the required count, one bounded route notice carries the count. The existing four-second gap precedes the route reply.

## Changed files

- `android/app/src/main/java/com/bastion/terminal/mesh/MeshAutoResponder.kt` sends one card message and shares the route sender between both NAV paths.
- `android/app/src/main/java/com/bastion/terminal/mesh/MeshBridge.kt` formats a standalone route within the UTF-8 byte budget.
- `android/app/src/test/java/com/bastion/terminal/mesh/MeshAutoResponderTest.kt` and `MeshBridgeTest.kt` cover the 200-byte and 201-byte card replies, oversized title, route with omitted legs, and summary overflow.

## Verification

- **Compile tested.** Gradle completed `:app:compileDebugKotlin` and `:app:compileDebugUnitTestKotlin` in the final run.
- **JVM correctness tested.** From `android/`, ran `.\gradlew.bat --offline --continue :app:testDebugUnitTest :app:lintDebug`. The JVM task recorded 529 tests, with 525 passing, three skipped, and one failure. `MeshAutoResponderTest`, `MeshBridgeTest`, and `MeshReplyTest` passed all 33 cases. `RadioCardCodeEvalTest` recorded zero wrong matches on 91 tuning cases and 59 holdout cases. The skips were two state-pack route tests and the ignored pod direct-message test.
- **Pod simulator not runnable in the sandbox.** `PodLiveSimTest.aChannelMessageReachesTheOtherRadioWithTheSendersNodeNumber` was the only JVM failure. The simulator connection closed with `java.io.IOException: simulator closed the link`.
- **Lint tested, failed on the sandbox cache location.** `:app:lintDebug` reported three `TrustAllX509TrustManager` errors, all in the cached Bouncy Castle `bcpkix-jdk15to18-1.72.jar`. The lint XML and baseline have the same three messages and artifact. The baseline locates the JAR under `$GRADLE_USER_HOME/caches`, while the lane uses `$HOME/.bastion-lanes/ro-cache`. Lint reported no errors in the changed source files. Dependency and baseline edits are outside this task.
- **Source inspection only.** Both NAV paths send their position or place reply once before invoking the shared route sender, which has one handoff. The card path has one handoff. `git diff --check` passed.
- **App launch not tested.** The sandbox has no emulator or `adb`. Debug APK installation and launch, `MeshAuthorizationTest`, and `RadioCardEvalTest` remain unverified here.
- **Simulated radio delivery not tested.** In the `mesh-reply-1` Sim A/Sim B setup, check the decoded payload at Sim B for one fitting card reply and one titled unavailable notice for a 201-byte reply. This branch has an empty bundled card set, so these cases need disposable synthetic card fixtures in a debug build. Check an approved PKI direct locate and nearest-place request where an offline map supplies a long route. Each should yield the position or place message followed by exactly one route with the omission count. Confirm each payload is at most 200 UTF-8 bytes. The historical simulator `NO_CHANNEL` result may block the direct-message checks.
