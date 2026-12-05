# S24+ wrong radio-card regression

The stubbed tuning-case replay reproduced the wrong encounter card through the multi-candidate `CardRouter.route` path. Its subject check read the card body, which cross-references the bite card. Both radio model-pick paths now require the existing unique title-and-listed-question evidence. The replay passes with a menu or abstention. The device eval fails on any wrong result in either mode and fails if a requested local model did not load.

| Code-only corpus | Right | Menu with expected / without / on none | Not covered | Wrong |
| --- | ---: | --- | ---: | ---: |
| Tuning (91) | 11 | 48 / 0 / 1 | 31 | 0 |
| Holdout (59) | 1 | 26 / 1 / 2 | 29 | 0 |

Counts matched before and after on the JVM and emulator. Offline debug and test APKs assembled. JVM passed 20 tests and both emulator code-only cases passed before and after. Holdout was scored only. The real-model S24+ GPU replay remains unverified. No physical phone was accessed.
