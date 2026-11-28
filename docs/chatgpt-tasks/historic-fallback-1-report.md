# Historic sources as an Ask fallback

The branch starts at `chatgpt/historic-enforce-1` (`f180666`). `HISTORIC` passes the existing answer-eligibility filter and follows `REFERENCE` in source trust. An OWN or OFFICIAL passage with every subject term and a strong score suppresses both fallback tiers. The library-only path uses the existing term check without scores. Among duplicate passages, the existing comparator retains the higher-trust copy. Answer candidates still go through the existing BM25 selection and budgets. Returned historic passages follow other selected passages, preserving relevance order within each group. The final sort applies after shortlist selection.

`SourceTier.kt` defines the policy. `Retriever.kt` attaches the resolved tier to `Passage` from `Grounding.kt` in both retrieval paths. `AskScreen.kt` shows `historic: may be outdated` on each historic source card, including cited cards. The tier label travels separately from the prompt and citation text. The manifest-derived filename list and its parity check carry over from the parent branch.

`SourceTierTest.kt` exercises strong and weak current coverage, incomplete term coverage, historic-only eligibility, and reference-first deduplication. `HistoricLibraryRetrievalTest.kt` uses an isolated museum catalogue to check Library readability, Ask suppression with a current match, the order of reference and historic passages, and historic-only Ask retrieval in both ordinary and wide modes.

## Verification

- **Compile, tested on PC.** From `android`, Temurin 21 and `gradlew.bat --offline --no-daemon -Pandroid.builder.sdkDownload=false :app:assembleDebug :app:assembleDebugAndroidTest :app:testDebugUnitTest` completed successfully for the final diagnostics order. [Gradle log](../../android/build/historic-fallback-1/gradle-final.txt)
- **JVM behavior, tested on PC.** 262 passed, two real-map assumptions skipped, and zero failed. `python -I tools/kit/test_kit.py` passed all seven tests, including filename-list parity.
- **APK install, tested on emulator-5554.** `adb install -r` succeeded for the x86_64 debug APK and the test APK. The media question file already matched the branch SHA-256 `14588e7e40c010cebe6592c209b91dccd700327c92e6963c7ff7e114b3afad39`.
- **App launch and warning, tested on emulator-5554.** `am start -W` launched the app. The Ask query `burnwise` displayed two EPA historic sources. The accessibility hierarchy contained `historic: may be outdated` on both source cards. [Ask UI evidence](../../android/build/historic-fallback-1/ask-ui.txt)
- **Source policy, tested on emulator-5554.** The isolated `HistoricLibraryRetrievalTest` passed in both combined AndroidJUnitRunner runs, including the repeat on the final APK. [Instrumentation](../../android/build/historic-fallback-1/final-combined-instrumentation.txt)

## Device retrieval results

The all-ZIM run used `adb shell am instrument -w -e class` with `HistoricLibraryRetrievalTest`, `KitRetrievalEvalTest`, `RetrievalEvalTest`, and `ZimRetrievalEvalTest`. The ZIM test skipped under its existing one-archive rule. The separate WikiMed run held the three other ZIMs by exact temporary names, ran `ZimRetrievalEvalTest`, then restored and verified the four original names. [Final combined results](../../android/build/historic-fallback-1/final-combined-logcat.txt) [WikiMed results](../../android/build/historic-fallback-1/wikimed-logcat.txt) [ZIM inventory](../../android/build/historic-fallback-1/restored-zims.txt)

| Eval | Pre-historic | `historic-enforce-1` | Fallback |
| --- | --- | --- | --- |
| Kit answerable | 5/44 | 3/44 | **5/44** |
| Kit negatives returning candidates | 8/8 | 8/8 | **8/8** |
| Library | 13/13 | 13/13 | **13/13** |
| WikiMed only | 13/14 | 13/14 | **13/14**, existing CPR compression-rate miss |

All five pre-historic hit IDs returned (`el03`, `at01`, `bu01`, `bu02`, `hc03`). `bu01` and `bu02` recovered the dated USDA beef bulletin within the five passages inspected by the harness. The bulletin falls outside the top-three filenames printed in those log rows. No answerable case changed from hit to miss against either device baseline. `bu04` had been a hit in Lane B's PC replay and remained a miss in all device runs. All eight negative probes surfaced candidates, 37 passages in total. This run measured retrieval without generating answers.

Against the immediate pre-historic run (`normalize-fix-1`), two recovered cases and three other rows (`wx02`, `at03`, `un04`) had different logged filenames or candidate counts. Against `historic-enforce-1`, the two hit recoveries and three other rows (`pr04`, `un02`, `un04`) changed. The WikiMed gate remains open for `zim-eval-14-1`.

The carried-over historic list has 13 filenames. The owner requested historic treatment for the owner-gated SOF Medical Handbook. It still receives its provenance-derived tier pending a separate manifest update.
