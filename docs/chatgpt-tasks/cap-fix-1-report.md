# 20,000-candidate retrieval trial

The sole product change on `chatgpt/cap-fix-1`, based on origin `ec23d95`, is `LibraryStore.MAX_CANDIDATES` from `5000` to `20000`. The SQL still takes an unordered bounded FTS4 candidate set before the existing scoring and passage selection.

## Measurement design

I built both APKs from the same origin source and used the same debug test APK against each. A temporary test-only change borrowed optional fixture selection from `kit-coverage-1` and logged `SystemClock.elapsedRealtime()` immediately around each `Retriever.retrieve` call. The test source was restored before staging. The emulator retained the post-trim library and four ZIMs. Both APKs were installed in place and tested with `adb shell am instrument -w`.

The control and the trial ran the original 44 answerable and eight negative kit-3 cases, then the previously measured tuning fixture of 56 answerable and eight negative cases. The tuning file retained the earlier safety exclusions `kc001`, `kc051`, and `kc151`. Its SHA-256 was `820fc77359cee59329fd7877fcfa7c268053043862381b02764e2d022a4fabfc`. This device trial did not repeat the holdout. Earlier scores from branches with different source policy or different indexes are contextual results. The comparison below uses the paired 5,000-candidate control.

I discarded the initial control because the main database hash changed when the app opened it. It returned to the previously verified post-trim hash. The measured rerun started after the journal cleared and checked the database fingerprints before and after each cap setting.

- **Build and unit tests, tested on PC.** Using Temurin 21 from `android`, `gradlew.bat --offline --no-daemon -Pandroid.builder.sdkDownload=false :app:assembleDebug :app:assembleDebugAndroidTest :app:testDebugUnitTest` built both app and test APK configurations. Both JVM runs had 259 passes, two real-map assumption skips, and zero failures. The timed Android test APK came from the control build. [Control Gradle log](../../android/build/cap-fix-1/gradle-5000.txt) [Trial Gradle log](../../android/build/cap-fix-1/gradle-20000.txt)
- **Install and instrumentation, tested on emulator-5554.** Both `adb install -r` steps succeeded in each configuration. The same test APK with SHA-256 `0b1de856e3d835283edcf9f800d7a64d89c1eb1a1006aa42c6a531f61fb70211` exercised the normal `Retriever` entry point and logged timings by case ID. No holdout file was opened for this trial.

## Paired emulator results

The main database SHA-256 remained `f130a02762361daea5a7ee57913e2d7e8d53d6d871390ef37abe637091b6d134` across both measured runs. Each timed suite used the same four ZIMs, question order, and index. I used all cases in each suite for latency, including negatives, and nearest-rank p95. The timings come from a single sequential emulator comparison, so they describe the observed runs without establishing a general speedup.

| Suite | Cases timed | 5,000 hit | 20,000 hit | Median ms, 5,000 → 20,000 | p95 ms, 5,000 → 20,000 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Kit-3 | 52 | 5/44 | **24/44** | 1,168.5 → 853.5 | 4,651 → 4,239 |
| Kit coverage tuning | 64 | 31/56 | **51/56** | 1,737.0 → 1,696.5 | 4,287 → 3,917 |

- **Kit-3.** Nineteen cases improved, and every control hit stayed a hit. `rr01` and `wx02` changed from miss to hit with their expected files first. `rr02` stayed a miss even though its expected FCC channels file rose to second among the displayed unique filenames. None of the selected passages met that case's expected phrase check.
- **Tuning.** Twenty cases improved, and every control hit stayed a hit. All eight negative cases in each suite still returned candidates. Candidate totals were 37 → 38 for kit-3 and 35 → 34 for tuning. The trial scored retrieval only.
- **Library regression.** `RetrievalEvalTest` scored **13/13** at both caps.
- **WikiMed regression.** `ZimRetrievalEvalTest` skipped in the all-ZIM runs under its one-archive rule. In the separate WikiMed-only runs, both caps had the existing **13/14** failure on CPR compression rate with identical selected headings. The three other archives were moved by temporary names and all four original paths were restored after both runs.

[Paired case timings](../../android/build/cap-fix-1/paired-retrieval-ms.csv) [Hit changes and filenames](../../android/build/cap-fix-1/cap-comparison.json) [5,000 WikiMed](../../android/build/cap-fix-1/5000-wikimed-logcat.txt) [20,000 WikiMed](../../android/build/cap-fix-1/20000-wikimed-logcat.txt)
