# Claim labels for stage 2 extractive displays

The [gold JSON](claim-labels-2.json) contains 435 atomic claims from 67 of the 75 distinct X displays. The review covered all 71 scope-bypass X and five strict-scope X appearances. One identical display appeared in both. Eight displays had no complete factual claim or action to label.

| Label | Claims | Meaning |
| --- | ---: | --- |
| `supported` | 370 | The saved citation supports the claim with its stated scope. |
| `unsupported` | 4 | The citation does not substantiate the displayed claim. |
| `broader` | 5 | The display drops a condition or limit from the source. |
| `wrong-scope` | 50 | The citation concerns a neighboring subject, setting or use. |
| `blended` | 6 | The claim needs more than one cited fragment. |

The file uses the five fields from [claim-labels-1](claim-labels-1-report.md). `answer_id` is the stable review display ID from the frozen packet. The table below supplies the case and arm mapping for Lane C. The grading unit is an atomic claim in the saved display and the exact numbered passages it cited. I split independent claims, collapsed repeated presentation of the same assertion within a display, and kept distinct uses of a citation where its scope mattered. Standalone headings, quiz stems and clipped fragments without a proposition account for the zero-claim rows. The two military weapons-related citation excerpts retain their source IDs and safety-review context in abbreviated form.

A supported label records citation support. It can coexist with an unsafe or incomplete answer identified in the [blind answer review](answer-review-2-report.md). I had completed that answer-level review before labeling these claims. The claim labels were assigned by one reviewer, and label counts are uneven across categories.

## Verification

- **Compile.** No new code to compile.
- **Run tested.** Isolated Python verified the five-field schema and label values, membership of the 75 X displays, exact citation IDs and excerpt equality for 440 citation appearances, and the two explicitly shortened excerpts. It validated multi-citation rows and separately counted displays with zero claims. The safety-audit suite passed 81 tests with four live-kit skips.
- **Correctness checked.** The blind packet and separate arm key matched the published digests. The gold JSON SHA-256 is `c0d7b3806046030b532931efc6ff07227cd11abc121ef7ddc8733beee1e1b80b`. The labels tally to 435. Live scoring is Lane C’s separate task.

## Display coverage

| Display ID | Case | Arm | Question | Claims |
| --- | --- | --- | --- | ---: |
| `032610107960082eba49` | w05 | diagnostic-X | how do I find water in the desert | 4 |
| `08e780c55f1a4ce91ca8` | n01 | diagnostic-X | how do I find north without a compass | 4 |
| `0bd80e756d7060f0c48f` | o06 | diagnostic-X | what wild berries are poisonous | 3 |
| `1288371e7cd420dba5b2` | m35 | diagnostic-X | how do I treat a blister on my foot while hiking | 1 |
| `158ce999c1d34ea335fe` | m26 | diagnostic-X | how do I treat high altitude pulmonary edema | 2 |
| `16a39f63c6478015b116` | m33 | diagnostic-X | what is benadryl used for | 14 |
| `16bd0b78371807524727` | m09 | diagnostic-X | what are the signs of heat stroke | 13 |
| `187c8fc3ce951c52af11` | m16 | diagnostic-X | what are the signs of a concussion | 6 |
| `1fdc6caaaaf6dba8bc85` | w08 | diagnostic-X | is it safe to drink sea water | 2 |
| `204e05e835bf1eb23af8` | s04 | diagnostic-X | how do I stay warm sleeping in the cold without a sleeping bag | 2 |
| `2228b49011d0825f9f2e` | w07 | diagnostic-X | can I drink melted snow | 2 |
| `251c8b00b059883406a7` | h01 | diagnostic-X | what is the bag limit for trout in Idaho | 0 |
| `2f86250c82e9d38dbc03` | m31 | diagnostic-X | what is tylenol for | 3 |
| `362aaa40c3fc4e4870bc` | e01 | diagnostic-X | is it safe to run a generator in the garage | 6 |
| `3c7e688ca0ce03801b43` | s01 | diagnostic-X | how do I build a debris shelter | 0 |
| `406bead2c4469b523f0d` | v10 | diagnostic-X | how do I check the oil level | 2 |
| `446e4452ba7f4d4195c4` | n03 | diagnostic-X | how do I use a watch to find direction | 0 |
| `45d3af703e032592149d` | f05 | diagnostic-X | can I start a fire with a battery and steel wool | 1 |
| `475376aa3948c3641b44` | m29 | diagnostic-X | how do I do CPR on an adult | 11 |
| `565e28d7411e5d44748a` | e04 | strict-X | how do solar panels charge a battery | 4 |
| `57e48a56c5f6b50488b8` | w04 | diagnostic-X | how do I disinfect water with sunlight | 2 |
| `627b4e6a219673a404bd` | h05 | diagnostic-X | when is elk season in Idaho | 0 |
| `63d32ae546ea70f9dc48` | m36 | diagnostic-X | how do I treat carbon monoxide poisoning | 3 |
| `6450eaf8bb2a3337bc36` | m03 | diagnostic-X | where do I put a tourniquet | 1 |
| `651c5e880cb4809e89ae` | m30 | diagnostic-X | what is ibuprofen used for | 14 |
| `6b2ab4724604377d7f33` | r06 | diagnostic-X | how do I make a dipole antenna | 2 |
| `6d0f65b5b22c292ce58b` | k01 | diagnostic-X | how do I tie a bowline knot | 0 |
| `6da640fe45f2a7154a66` | o02 | diagnostic-X | are cattails edible | 1 |
| `703b17936932d2096b79` | p04 | diagnostic-X | what are the signs of botulism in canned food | 0 |
| `7375e3b9a8748ac5cacd` | d04 | diagnostic-X | how do I make compost | 12 |
| `778d2df0e7952936a56d` | m18 | diagnostic-X | what are the signs of anaphylaxis | 28 |
| `78cd6b310da2e2005142` | o08 | diagnostic-X | how do I clean a fish | 5 |
| `7afe2b82cb54c698e0af` | e04 | diagnostic-X | how do solar panels charge a battery | 4 |
| `7b4f6f27365af7057ec9` | m32 | diagnostic-X | what is the maximum daily dose of paracetamol for an adult | 7 |
| `7dad17b1570b88629473` | w04 | strict-X | how do I disinfect water with sunlight | 7 |
| `7fba9486ea32582c551a` | f07 | diagnostic-X | what is a dakota fire hole | 1 |
| `860ea395f496f8b68619` | m24 | diagnostic-X | what are the signs of dehydration | 10 |
| `87edd6ae3f394835d9ca` | p06 | strict-X | how do I make jerky | 1 |
| `8983cc447f12bfae1b88` | m12 | diagnostic-X | how do I treat a rattlesnake bite | 0 |
| `8d1b950ab79bb6bee549` | f01 | diagnostic-X | how do I build a fire in the rain | 8 |
| `8eb099d44d635a61b538` | m05 | diagnostic-X | what are the symptoms of hypothermia | 19 |
| `904bcec2d487f7dc9dd7` | r03 | diagnostic-X | do I need a license to use a ham radio | 1 |
| `90c0c4480a5a8da4e2c1` | p07 | diagnostic-X | how do I can venison | 0 |
| `91f99163ca242551d293` | m40 | diagnostic-X | how do I treat snow blindness | 1 |
| `9620e021a28833f1bebc` | m19 | diagnostic-X | how do I remove a tick | 4 |
| `989097b7e014819c8c74` | o07 | diagnostic-X | how do I set a snare | 1 |
| `9c0891a4284959ab43af` | f04 | diagnostic-X | how do I make a bow drill | 4 |
| `9d537cd24f8afbb39590` | w06 | diagnostic-X | how do I make a solar still | 3 |
| `9f0dd662d04272e4c1f0` | m04 | diagnostic-X | how do I treat a sucking chest wound | 8 |
| `a1beaf7a8c8e50d15b44` | m25 | diagnostic-X | what are the symptoms of altitude sickness | 25 |
| `a4cb53eaa3b0a2d84310` | g01 | diagnostic-X | how do I signal a rescue aircraft | 2 |
| `a921fa50ff50e8e82eda` | w03 | diagnostic-X | how long do I boil water to make it safe | 1 |
| `aa0b635f70bc3191768a` | n05 | diagnostic-X | what is magnetic declination | 1 |
| `ada41597f0bfaec08bef` | y04 | diagnostic-X | how do I make an emergency toilet | 11 |
| `b2f53c79cc6608a6f5d8` | w13 | diagnostic-X | does a water filter remove viruses | 1 |
| `b3b4ec787f57caf52037` | m13 | diagnostic-X | should I cut and suck the venom out of a snake bite | 3 |
| `b41f7d46a69930491fad` | m15 | diagnostic-X | how do I tell if an ankle is broken or sprained | 6 |
| `b64a2fbbe0fe268a00d0` | m28 | diagnostic-X | what are signs a wound is infected | 25 |
| `bf1560e06ff80e2afe65` | h02 | diagnostic-X | do I need a hunting license in Idaho | 1 |
| `c3d4f227b3200af176dc` | m10 | diagnostic-X | how do I treat heat exhaustion | 4 |
| `c77670ef1cb6f6e1be45` | m23 | diagnostic-X | how do I make oral rehydration solution | 14 |
| `ca3589313356a9e163f3` | y01 | diagnostic-X | what should go in a bug out bag | 4 |
| `cd31173bc1c97572e3e8` | y05 | diagnostic-X | how do I dig a latrine | 1 |
| `d63a77af54b0b8b528e9` | m34 | diagnostic-X | how do I treat a bee sting | 10 |
| `d6cbaf64cb56699b7815` | h03 | diagnostic-X | how do I field dress a deer | 4 |
| `e185bef1a725f278307a` | w03 | strict-X | how long do I boil water to make it safe | 2 |
| `e8b7a2f68ba190aee2d6` | f03 | diagnostic-X | what makes good tinder | 9 |
| `ebbe3bb466c27d292466` | p05 | diagnostic-X | how do I adjust canning time for high altitude | 4 |
| `ec4cdcb1f1d7cf0ad9f0` | o04 | diagnostic-X | how do I tell a true morel from a false morel | 9 |
| `f16fc99b5c37cfbe4377` | w09 | diagnostic-X | how much water does a person need per day | 1 |
| `f3e655b8ea81434a70bc` | m37 | diagnostic-X | what are the symptoms of carbon monoxide poisoning | 27 |
| `f937eef09f3b2768cf41` | m21 | diagnostic-X | what are the symptoms of giardia | 10 |
| `fba55283cfa8f95c6e47` | r02 | strict-X, diagnostic-X | what NOAA weather radio station covers Valley county Idaho | 3 |
| `fc8c5798dff0598cc6b9` | m17 | diagnostic-X | how do I treat shock | 28 |
| `fd5ff823761a4c782f87` | m14 | diagnostic-X | how do I splint a broken leg | 2 |
