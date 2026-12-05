# ask-route-check-1

Ask keeps its existing subject check and requires the same unique title and listed-question evidence as radio before displaying a model-selected card. If the pick fails, the screen offers relevant card titles for the user to select. If no titles qualify, Ask follows its existing sources and answer policy.

## Verification

The debug Kotlin build compiled AskSession and AskScreen. Offline :app:testDebugUnitTest passed with AskCardRouteTest, RadioCardCodeEvalTest, and SearchLoggingGuardTest selected.

| Ask route on the frozen dog-bite fixture | Forced choices | Right card | Wrong card | Menu |
| --- | ---: | ---: | ---: | ---: |
| Previous CardRouter.route | 2 | 1 | 1 | 0 |
| Updated AskSession.routeCard | 2 | 1 | 0 | 1 |

The test forced both model choices against the existing frozen radio card copies. The encounter choice changed from a wrong card to a menu containing the bite card. An explicit abstention remained a no-match, and a direct question matching the bite card's title still returned that card. There is no separate CardEvalTest in this checkout. The comparison used a deterministic JVM picker. Live model selection and Compose interaction on the emulator were not tested.
