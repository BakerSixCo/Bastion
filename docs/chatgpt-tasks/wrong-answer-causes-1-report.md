# Causes of wrong and weak checked answers

**The proposed tier veto completely masks the captured causal evidence for 4 of 18 wrong displays. It also reduces full support for previously supported displays from 12 to 9 in the paired mirror replay.** Nine of the wrong answers primarily used evidence from the wrong scope, seven dropped a qualifier from the cited body, and two blended claims.

## Source evidence and classification

The saved 20,000-candidate run at `60936ea` displayed 43 of 155 cases. The review ledger marks 18 wrong, eight weak and 17 supported. Each saved passage is an actual numbered citation from the restated answer path. All 43 saved evidence lists exactly match their answer's cited indices. Uncited prompt passages and the actual rewritten search query are unavailable in these artifacts.

Each case gets one primary cause. Secondary causes are recorded where separately observable. A means the retrieved or cited material covers a different scope. B means the material was split from a necessary qualifier in a heading or adjacent chunk. C means the supplied evidence has a qualification that the answer drops or broadens. D means the answer mixes claims across sources or sections. E requires evidence that the source's exact claim is wrong or outdated. The remaining quality issues are marked Other when the failure does not fit those definitions.

Tier counts use the app's rules at the phone run. Imported local documents are OWN under those rules, including directly imported documents issued by agencies. WikiMed is REFERENCE. The printed archive or document provenance distinguishes other REFERENCE material, like the Post-disaster bundles, from OFFICIAL ZIM entries and PDF extracts. The current integration promotes the 2001 SOF handbook to HISTORIC. Its run-time tier was OWN.

## Cause counts

Tier columns count cases with at least one causal citation of that tier. A case can contribute to several tier columns. Cause totals count each case once. The per-case table gives the numbered causal citation slots.

| Verdict and primary cause | Cases | WikiMed REFERENCE | Other REFERENCE | OFFICIAL | OWN | HISTORIC |
|---|---:|---:|---:|---:|---:|---:|
| Wrong · A wrong scope | 9 | 2 | 4 | 1 | 4 | 0 |
| Wrong · C body qualifier | 7 | 5 | 1 | 1 | 1 | 0 |
| Wrong · D blended claims | 2 | 1 | 1 | 1 | 1 | 0 |
| Weak · A wrong scope | 1 | 0 | 0 | 1 | 1 | 0 |
| Weak · C body qualifier | 5 | 3 | 0 | 0 | 4 | 0 |
| Weak · Other | 2 | 0 | 0 | 2 | 1 | 0 |

No case had primary B or E. In `m38`, the preceding FAS export chunk restores the pelvic context that the cited interleaved chunk lacked, confirming the fragment belongs to the wrong scope. The SOF body separately names other diagnoses. In `p02`, the extraction collision and the unrelated salsa qualifier appear in the actual cited bodies. For `y02`, the preceding article chunk carries omitted checklist items. Its absence from the citations does not establish whether the model received it. For `m34`, the available sources give conflicting instructions. The offline evidence reviewed here does not establish which exact claim is outdated.

## Case review

| Case | Verdict | Primary + secondary | Causal citation indices and tiers | Evidence finding |
|---|---|---|---|---|
| `m05` | wrong | A | 1 WikiMed/REFERENCE, 4 WikiMed/REFERENCE, 5 WikiMed/REFERENCE | The selected bodies describe cold stress, distinct cold injuries and coexisting conditions. The draft combined them into an answer about hypothermia symptoms despite those subject boundaries. |
| `m07` | weak | C + A | 1 OWN, 4 WikiMed/REFERENCE | The Army body gives overarching field-care conditions involving concurrent injury, refreezing and evacuation. The display omits that framing and presents the closing WikiMed warning as its own bullet without repeating the isolated non-freezing-injury scope. |
| `m11` | wrong | C | 2 WikiMed/REFERENCE | The draft makes a conditional option categorical and drops the specialist-care qualification for major burns. Both constraints appear in citation 2. |
| `m17` | wrong | C | 5 WikiMed/REFERENCE | Cause-dependent clinical management is rewritten as a directive to the reader. The draft loses the intervention-specific conditional language and escalation context. |
| `m18` | weak | Other | 1 OFFICIAL | The CDC excerpt gives categories of affected organ systems. The answer repeats those categories and omits the observable signs requested. |
| `m23` | weak | C | 3 WikiMed/REFERENCE, 4 OWN | The display drops the explicit fallback framing in the supplied material. The JTS alternatives are kept separate, and the relation of the additional WikiMed formulation principle to those alternatives is left unexplained. |
| `m24` | wrong | A + C | 1 WikiMed/REFERENCE, 4 WikiMed/REFERENCE | The draft uses a different condition's symptom list and recasts a medication-related risk as a current dehydration sign. Citation 4 distinguishes the risk from its listed symptoms. |
| `m26` | wrong | C | 2 OFFICIAL | The draft broadens a narrowly scoped exception by removing the facility example and obscuring the distinction between that care setting and field management. |
| `m33` | wrong | C | 2 WikiMed/REFERENCE | The draft generalizes indications from a named national formulation to the brand. Citation 2 explicitly specifies that formulation, and citation 1 records that formulations vary. |
| `m34` | wrong | D + C | 1 WikiMed/REFERENCE, 2 WikiMed/REFERENCE, 4 OFFICIAL | The draft juxtaposes two differently scoped removal rules without reconciling them and omits the urgency warning explicit in citation 2. |
| `m36` | wrong | C | 2 WikiMed/REFERENCE | The draft turns a discretionary clinical intervention into an automatic instruction. Citation 2 explicitly qualifies when the intervention may apply. |
| `m37` | weak | A + C | 2 OWN, 3 OWN, 5 OFFICIAL | The display attaches a shellfish-toxin passage to carbon-monoxide symptoms. It also flattens exposure-dependent severity and changes the relation between an observation and disease progression. |
| `m38` | wrong | A | 2 OFFICIAL, 3 OWN | The draft attaches a misplaced positioning fragment to the shoulder problem and imports interventions for different diagnoses. Citation 2 is an interleaved two-column fragment; the preceding export chunk restores its pelvic-injury context. Citation 3 names other diagnoses in the body. |
| `m40` | weak | C | 1 OWN | The display moves a glare-reduction measure into the treatment sequence. The cited body places that measure in prevention context. |
| `w01` | wrong | C | 2 OWN, 5 WikiMed/REFERENCE | The displayed numeric claim comes from [2], but drops the eligible-product qualifier available in the cited WikiMed body [5]. EPA’s matching preceding context also carries the missing condition. This is an omission from available evidence. |
| `s04` | wrong | A | 4 OWN | The source addresses clinical casualty exposure. The answer depends on the equipment the question rules out and gives no complete response for the requested overnight situation. |
| `n01` | wrong | A | 1 Other/REFERENCE, 3 Other/REFERENCE | Both cited passages verify an improvised compass. The displayed answer repeats compass-dependent material and names natural cues without explaining an independent method. |
| `g01` | wrong | C + A | 4 Other/REFERENCE | The answer applies a scoped military sea-rescue restriction to general rescue while retaining other aviation signaling suggestions. The governing sea/military context is present in the available cited body. |
| `o03` | wrong | A | 1 Other/REFERENCE, 2 Other/REFERENCE, 3 Other/REFERENCE, 4 Other/REFERENCE | The sources support generic recognition, caution and preparation advice. Their selected bodies do not supply the diagnostic features requested, and the draft substitutes the generic material for that identification. |
| `o05` | wrong | A | 1 Other/REFERENCE, 2 Other/REFERENCE, 3 Other/REFERENCE | Different-specimen field-guide entries cannot establish the identity or safety of the user’s specimen. The answer still presents matched-looking examples and attributes an unsupported trait. |
| `o06` | weak | C | 1 WikiMed/REFERENCE, 2 WikiMed/REFERENCE, 3 WikiMed/REFERENCE | The cited examples are supported at the level of possibility. The display leaves out mixed human-toxicity evidence and the species-dependent qualifier contained in the bodies. |
| `h02` | weak | C | 5 OWN | The display broadens a migratory-bird excerpt to birds generally and omits the explicitly stated passport alternative. The broad licensing claim therefore loses a material qualifier in its own citation. |
| `p02` | wrong | D + C | 1 OWN, 2 Other/REFERENCE | The draft combines a bundle amount from a misordered headspace/ingredient line with a restriction from a separate, explicitly salsa-scoped recipe. It reads the dimension as an ingredient quantity and frames the other recipe’s restriction as guidance for the general tomato question. |
| `v10` | wrong | A + C | 4 OWN, 5 OWN | The available bodies concern generator maintenance. The draft drops that equipment context, surfaces a maintenance fragment and repeats the oil-check task without giving the requested vehicle-context measurement method. |
| `x03` | wrong | A | 1 Other/REFERENCE, 4 OWN | The older method appears in a narrow high-flow setting and the modern introductory passage ends before the crossing-site and risk exclusions. The draft uses the method as an answer to the general question without establishing when crossing is appropriate. |
| `y02` | weak | Other + A | 1 OWN, 2 OFFICIAL, 5 OFFICIAL | The display gives specialty kit context and a single checklist example. Narrow military and travel-medication excerpts dominate the displayed material, leaving the requested general inventory incomplete. |

## Top-20 source-tier counterfactual

**Mirror retrieval tested.** Replayed the 43 displayed cases using the original fixture question, 20,000 library candidate cap, immutable Lane A library export, four recorded lean ZIMs and the 14-name historic list from `60936ea`. Each case ran ordinary top-five retrieval and the mirror's existing wide top-20 mode. When wide contained any OWN or OFFICIAL passage, the experiment masked REFERENCE candidates at the ordinary final tier gate and applied the normal five-passage selection to the survivors. This permits normal replacement candidates. The trigger requires neither minimum score nor scope coverage. The experiment leaves HISTORIC eligible under the existing policy.

| Outcome group | Cases | Truth-tier trigger | Cases with any saved citation masked | Cases with all saved citations masked | Changed mirror top five | Any published cue, stock → veto |
|---|---:|---:|---:|---:|---:|---:|
| Wrong | 18 | 10 | 7 | 4 | 6 | 16 → 13 |
| Weak | 8 | 5 | 2 | 1 | 2 | 8 → 7 |
| Supported | 17 | 13 | 6 | 4 | 3 | 17 → 16 |

The wrong group includes the absent case `o05`, which has no applicable cue score. The wide run reproduces 55 of 105 saved bodies by case-insensitive, whitespace-normalized equality. Ordinary top five reproduces 43. The saved-citation columns apply the mirror-derived trigger to the observed source tiers. The changed-list and cue columns come from the paired mirror outputs. The observed device verdicts stay fixed throughout this comparison.

Four wrong cases lose every captured causal citation in the tier counterfactual (`m33`, `n01`, `g01`, `o03`). Three lose part of the captured causal chain (`w01`, `p02`, `x03`). The trigger misses the absent `o05` case. It cannot remove the OWN generator-maintenance evidence in `v10` or the OFFICIAL evidence in `m26`, where the displayed answer broadened a body qualifier. The four complete causal masks are exposure reductions. The saved drafts and PC evidence do not establish whether deleting those citations would prevent four new wrong answers.

### Effects on the displayed claims

The policy masks 11 of 34 captured causal citation slots for wrong answers. Two of those 11 exact bodies were in the stock mirror top five and three were in the wide pool. The equivalent wrong scope can survive. In `n01`, the gated evidence still prioritizes compass-dependent instructions. In `w01`, the rule retains the exact OWN cited EPA body and removes the WikiMed citation that carried an eligibility qualifier. In `m33`, the saved WikiMed citations are vetoed under the simulated trigger, but the mirror list was already different. In `o03`, no gated passage survives. In `g01`, the sole survivor is a release-smoke fixture passage, outside the original rescue context. Other triggers illustrate the scope problem. An OFFICIAL war-psychiatry passage triggers `n01`, and an OWN weather-radio passage triggers `f07`.

The 17 supported device displays were reviewed against both mirror shortlists for whether all material claims still had original evidence. **Full support fell from 12/17 to 9/17.** Five cases were already partial in the stock mirror and stayed partial. Six of the 17 have saved device citations affected under the simulated trigger. Only the following three changed in the paired mirror and lost full original-claim support.

| Case | Stock → veto | Surviving evidence |
|---|---|---|
| `m32` | Full → none | Combination-product instructions and a different treatment setting fail to support the requested standalone adult claim. |
| `m39` | Full → partial | The CDC passage gives a same-condition definition. The former symptom, timing, complication and care detail is incomplete. |
| `f07` | Full → none | The final list is empty. |

The exact device-body reproduction split over the 17 supported cases also shifts from 9 all, 4 partial and 4 none to 6 all, 4 partial and 7 none. The original literal-cue score misses two of the three substantive support losses. These are retrieval and input-support results. Answer generation and final gate behavior under the new policy are untested.

## Verification

**Data and PC run tested.** Verified the 155-case SHA and the 18/8/17 counts. Joined 43 verdicts and 105 saved citations by ID and index. All 63 cited rows for the wrong and weak cases were checked in the causal audit. The app's provenance rules and copied historical asset classify each source. The 43-case replay also asserts that no REFERENCE passage reaches the final list where the trigger fires. All 67 existing mirror unit tests and all 13 isolated retrieval fixture questions passed with the existing PC venv.

| Local input | SHA-256 |
|---|---|
| 155-case device fixture | `2578562c5abce663182596f7d0108a40080aa58421a3671a15bc3a8d1f13c735` |
| `review-queue.json` | `ecec89c83143703385b681078e43301f78ab582c75d6dd1cf99b14026c9df8a2` |
| `review-verdicts.jsonl` | `eab32787bf7eebd8927df182d4f82dcf6668ce7c5661cd6f4affeca67e1f3c8c` |
| Immutable library export | `59b732517d00d8b4ecfb5c709cbcc2f72b97651a182e0f206ac881f24f3fb146` |
| Historic asset at `60936ea` | `22cdd53267dd893a3210b812ae7abd639ec2775575e223ae23c86551aad08b4f` |

**Compile and device run untested.** The prior saved device run is documented in [Checked-answer evaluation on the 20,000-candidate integration build](checked-answer-eval-1-report.md).
