# ask-route-eval-1

Ask and Mesh now call the same CardChoiceEvidence.supportsChoice implementation in ai/. The move keeps the evidence rules, abbreviation expansion, and radio ranking unchanged. AskCardRouteTest now verifies the current contract and tests the rare-term rule with five and six cards.

## Measurement

AskCardEvalTest uses a frozen snapshot of the 55 real source cards at 5f480b50, the same population as RadioCardCodeEvalTest. The checked-in Android card asset is empty, so the fixture includes the 52 reviewed and 3 draft source cards in test resources only. The snapshot preserves the fields used by ranking and subject validation. Both question corpora were used as-is.

The oracle picks the expected option when shortlisted and otherwise abstains. The adversary forces every wrong option, including all options on questions labeled none. The abstaining picker returns zero. The counts are per attempt. Each cell shows right / wrong / menu / not answered in that order.

| Corpus | Picker | Attempts | Previous CardRouter.route | Current AskSession.routeCard |
| --- | --- | ---: | --- | --- |
| Tuning | Oracle | 91 | 25 / 0 / 0 / 66 | 13 / 0 / 46 / 32 |
| Tuning | Adversary | 481 | 0 / 13 / 0 / 468 | 0 / 0 / 297 / 184 |
| Tuning | Abstain | 91 | 0 / 0 / 0 / 91 | 0 / 0 / 0 / 91 |
| Holdout | Oracle | 59 | 7 / 0 / 0 / 52 | 1 / 0 / 27 / 31 |
| Holdout | Adversary | 313 | 0 / 3 / 0 / 310 | 0 / 0 / 152 / 161 |
| Holdout | Abstain | 59 | 0 / 0 / 0 / 59 | 0 / 0 / 0 / 59 |

The new route showed zero wrong cards across 794 adversarial attempts. The oracle lost 12 direct answers on tuning and 6 on holdout. All 18 became menus. No tuning changes were made using either corpus.

## Verification

- Compile passed. Offline Gradle :app:testDebugUnitTest :app:lintDebug --continue completed successfully.
- Full JVM suite passed with 434 passed and 3 skipped, including AskCardEvalTest, AskCardRouteTest, and RadioCardCodeEvalTest. Debug lint reported no new issues.
- Radio code-only counts exactly matched the prior radio-wrong-s24-1 report. Tuning was 11 right, 0 wrong, 48 expected menus, 0 menus missing the expected option, 1 menu on none, and 31 not covered. Holdout was 1 right, 0 wrong, 26 expected menus, 1 menu missing the expected option, 2 menus on none, and 29 not covered.
- This JVM measurement tested deterministic model choices with production routing. Live model and emulator UI were not tested.
