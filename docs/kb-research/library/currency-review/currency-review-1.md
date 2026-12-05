# Currency review of card sources (`currency-review-1`, Claude 12-04)

**Counts.** 290 comparisons (53 cards × the newer or higher-class documents the scanner listed for each flagged card
source; Lane D's inventory), all decided at the card's own point: 675 point verdicts. **20 superseded on this point**,
1 real tie, 3 where an older source differs (the card's source is current), 333 same guidance, 75 different audience or
setting, 243 not covered. Every quote (1,107, each at least 8 words) was re-checked on its cited file page by an
independent script: 0 problems. Data: `currency-review-1.json` (inventory + verdicts). Lane D's 13 earlier verdicts are
replaced (review 12-04 23:10: title-level scope calls, an invented "protected navigation" status).

## Superseded on this point (the card must follow the current source)

| Card | Point | Older (card's source) | Current |
|---|---|---|---|
| bleeding-severe-limb | when to use a tourniquet | HHS Ship's Medicine Chest 2003 p59 ("last resort"); WHO-ICRC BEC 2018 p170 ("only if all else failed") | ATP 4-02.11 (2026) p57: a TQ is immediately needed for severe limb bleeding ("last resort" only for improvised TQs) |
| bleeding-severe-limb | loosening | WHO-ICRC BEC 2018 p170 (release every 2 h for 10 min; facility health workers) | ATP 4-02.11 (2026) p62: never removed except by medical personnel |
| choking-adult | act while the person can still make sounds? | WHO-ICRC BEC 2018 p155 | ATP 4-02.11 (2026) p81: act on high-pitched sounds or poor air exchange |
| choking-adult | back blows or abdominal thrusts first | WHO-ICRC BEC 2018 p155 (thrusts) | ATP 4-02.11 (2026) p81 (five back blows first) |
| sucking-chest-wound | breathing worse after sealing | WHO-ICRC BEC 2018 p165 (remove the dressing) | ATP 4-02.11 (2026) p91 (lift the seal, release trapped air, reseal) |
| snakebite-first-aid, snakebite-do-not | constricting band | ATP 3-50.21 (2018) p48 | JTS Snakebite CPG (Apr 2026) p16: no constricting bandages or tourniquets |
| frostbite-treatment | rewarming water temperature | JTS Frostbite CPG 2017 p6 (40-42 °C); ATP 4-02.11 p191 ("warm, not hot") | TB MED 508 (Feb 2026) p50-51 (37-40 °C, measured); Alaska guideline 2025 p5 (37-39 °C). TB MED 508 is cold-injury class 1, ATP class 2 (class first) |
| frostbite-treatment | deep frostbite > 2 h from care | TC 21-3 (2025) p62 (never thaw in the field) | TB MED 508 (2026) Table 4-7 p50: field rewarming allowed when care is > 2 h away |
| hypothermia-signs | when to treat as severe | HHS 2003 p44 | TB MED 508 (2026) Table 6-3 p69: no shivering + altered mental status but conscious = moderate; severe = unconscious |
| hypothermia-treatment | food and drink | HHS 2003 p219 (fully conscious only) | TB MED 508 (2026) p115: warm food or fluid to conscious casualties |
| animal-bite-first-aid | rabies shots after a provoked pet bite | HHS 2003 p386 (may be withheld with 10-day observation) | ATP 4-02.11 (2026) p174: post-exposure vaccine unless the pet is verified up to date |
| emergency-food-supply | cold holding / refrigerator | ATP 4-25.12 p65, HHS 2003 p90 (41 °F) | USDA FSIS (2026) line 186: home refrigerator 40 °F or below (41 °F is the food-service figure) |
| lost-what-to-do | stay or move | ATP 3-50.21 (2018) p153 | NPS Trip Planning Guide (printed Dec 2022) p11: retrace steps if safe, otherwise call for help and stay put |
| fire-starting-methods, ground-to-air-signals | fires | ATP 3-50.21 (2018) p117-118 | NPS (Dec 2022) p11: no fire when fire risk is high or in wildland fire season (adds a condition) |

**Real tie (show side by side):** heat-exhaustion-treatment, when to get medical help: ATP 4-02.11 (2026) p189 (watch
30 minutes) vs TB MED 507 (2022) p51 (every suspected case medically evaluated). On heat illness TB MED 507 is class 1
and ATP class 2, so under class-first TB MED 507 would lead; the reader kept it a tie because TB MED 507 is older.
Decide in the card redraft, with both quotes.

## Gaps the readers found (no verdict change; for the card redrafts)

- potassium-iodide-radiation: FEMA Nuclear Detonation Preparedness (2024) p60 "Do NOT take potassium iodide (KI)" after a
  detonation; the card answers only from FDA (reactor releases) although its asks include fallout.
- heat-exhaustion-treatment: OSHA 3154, the 2024 heat CPG, TB MED 507 and EWS ch. 27 list confusion under heat
  exhaustion; the card says "Mental status is normal".
- lost-what-to-do A4 says the library has no civilian lost-hiker guidance: NPS p11 is that guidance. A8 (light a fire)
  and tinder-kindling-fuel W1, debris-shelter W4, shelter-site-selection lack the NPS fire-risk condition.
- drowning-rescue-care: card quote Q6 is on HHS file p265, inside pages the trimmed HHS copy may leave out: check the
  shipped copy. HHS p264 gives rescue breaths before the pulse check, as JTS does.
- sucking-chest-wound W4 rests on WHO alone; bleeding-severe-limb W4 (tourniquet over a fracture) on WHO alone.
- water storage: WHO's drinking-water guidelines give 5.3 L per person per day for hydration, above the card's 1 gallon.
- snow-cave W3: TC 21-3 p98 recommends candles for heat with no carbon monoxide warning.
- cpr-adult: Lane D's 15:2 → 30:2 finding concerns an HHS passage the card no longer cites (not a card defect).

## Documents whose printed date differs from the library name

"Emergency Disinfection of Drinking Water (2026)" is EPA 816-F-15-003, printed September 2017. The NPS Trip Planning
Guide is printed December 2022. The NWCG "(2023)" folder holds PMS 560 (March 2023) and PMS 551 (July 2012). Nuclear
War Survival Skills in the library is ORNL-5037 (1979).

## Next

Card redrafts for the 20 superseded points, the tie and the gaps go through the card approval pipeline (no card ships
until the planted-error test qualifies). `currency-eval-1-fix` (Lane D) can draw cases from the table above.
