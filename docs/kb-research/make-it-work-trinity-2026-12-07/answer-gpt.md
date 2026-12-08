## 1. Change the promise

**Ship an offline field guide. Drop the promise that BASTION can decide what guidance applies to a person.** An official CPR page can be reproduced perfectly and still leave “Can someone with asthma receive CPR?” unanswered. No finite test can establish that BASTION will always make that distinction correctly.

New Zealand Red Cross preloads step-by-step emergency guides for use without reception. St. John Ambulance Canada’s digital guide offers chapter tiles and keyword lookup. Kiwix lets readers find and open archived articles. Copy those interactions. WHO/ICRC’s *Basic Emergency Care* teaches first-contact healthcare providers, and WHO’s triage tool is designed for emergency units. Their intended users matter as much as their authority. [Red Cross](https://www.redcross.org.nz/first-aid/about-first-aid/first-aid-app) · [St. John guide](https://sja.ca/sites/default/files/2024-03/Digital_FARG_User_Guide.pdf) · [Kiwix](https://pwa.kiwix.org/) · [WHO/ICRC manual](https://www.who.int/publications/i/item/9789241513081) · [WHO triage tool](https://www.who.int/tools/triage)

## 2. Give the reader a table of contents

Replace **Ask** with **First aid guides** and **Search library**. Start with one US edition and at most 12 publisher-written topic headings on one scrollable screen. A reader can tap a heading directly or type or dictate a word to filter the headings. Show the transcript. Only a tap opens guidance.

For example, typing “snake” exposes CDC’s heading “Know what to do if you or someone else is bitten by a snake.” Tapping it opens that location in the complete offline page. Keep the page title, publisher, date, step order, and following warnings intact. Read aloud only on request. [CDC source page](https://www.cdc.gov/natural-disasters/response/what-to-do-protect-yourself-from-animals-after-a-disaster.html)

Match the entire entered phrase literally. If it matches no heading, show **“No matching heading. Individual questions are not covered.”** Keep **Show all topics** visible. Someone who dictates the rattlesnake story can still choose the snake heading. Someone asking about asthma and CPR gets no implied clearance. Library search remains a separate, deliberate action, with each result labeled by source.

## 3. Stop tuning the answer finder

Stop generating cards, paraphrases, and reviewer votes. Stop tuning a score to certify coverage. Your best zero-near-miss embedding setting found only 35 of 79 lay-worded groups on the tuning set. A sealed holdout could estimate that tradeoff. It cannot make the guarantee true. Keep the 142 near misses as regression tests.

## 4. Cap the build at three engineer-days

1. **Half a day — freeze the edition.** Include only complete official pages aimed at the public, with documented redistribution rights, source dates, and stable headings. Drop any page that fails. MedlinePlus explicitly restricts reuse of its A.D.A.M. encyclopedia. [MedlinePlus reuse terms](https://medlineplus.gov/about/using/usingcontent/)
2. **One day — build the index and reader.** Pass when every heading opens its intended location within two taps from home and automated comparison confirms all source text, warnings, and ordered steps survive.
3. **One day — test the release APK offline.** On the slowest supported phone, require every selected page to open within one second. Replay all 142 near misses through the filter. Require zero suggested treatments, automatic opens, or automatic readings. Test a mistranscribed voice query too.
4. **Half a day — decide.** Ship the guide if every check passes. Otherwise ship library search alone and record the failed check. These tests establish faithful offline navigation. Usability under stress remains unverified.