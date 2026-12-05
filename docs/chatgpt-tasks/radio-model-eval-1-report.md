# radio-model-eval-1

Built the exact pre-fix revision f20addff and the reviewed merge 6f49440c with offline :app:assembleDebug and :app:assembleDebugAndroidTest. Installed app and instrumentation APKs on emulator-5554 using adb install -r. Both runs use the same 55-card snapshot and the same tuning and holdout corpora staged from f20addff. The harness runs without the codeOnly argument and uses the emulator's locally imported Gemma 4 E2B model.

The JVM regressions freeze the two source cards in test resources. They require a menu when the listed evidence ties and the model picks one card. They also require the bite card to remain available when the model selects it, and retain the existing regression for an encounter card incorrectly selected for bite treatment. Offline :app:testDebugUnitTest filtered to MeshAutoResponderTest passed.

## Model-mode results

| Revision | Corpus | Cases | Right | Menu with expected | Menu without expected | Menu on none | Wrong | Not covered | Model requests |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| f20addff | Tuning | 91 | 20 | 39 | 0 | 1 | 0 | 31 | 80 |
| f20addff | Holdout | 59 | 4 | 23 | 1 | 2 | 0 | 29 | 58 |
| 6f49440c | Tuning | 91 | 17 | 42 | 0 | 1 | 0 | 31 | 80 |
| 6f49440c | Holdout | 59 | 2 | 25 | 1 | 2 | 0 | 29 | 58 |

All four instrumentation invocations passed. The harness reported LiteRT-LM 0.19.1 on CPU for all four. The reviewed build produced zero wrong cards across 150 cases, matching the baseline on this emulator. The tuning totals show three fewer direct answers and three more menus containing the expected card. The holdout totals show the same shift for two cases. No runtime matcher code was changed in this task. Both prior emulator APKs were restored with the app data in place.

The targeted JVM suite passed 20/20.
