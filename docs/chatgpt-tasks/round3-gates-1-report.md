# Round-three gate tuning

**Status: partial.** The new G1 checks and the G3/G4 receipt rules are frozen for evaluation. The round-two replay retains the historical baseline when the archived receipts are carried forward. The new reviewer configuration has yet to reproduce that baseline, and the unchanged controls still incur a substantial review burden. This branch contains no release proof.

## Freeze

The final candidate was committed as `8f0688e38e6040642905ed850de777b9fc73bd7d` at 14:38:03 UTC on November 30, 2026. The [freeze manifest](../../tools/knowledge/pipeline/round3-gate-freeze.json) has canonical SHA-256 `9e4ccf3c903ef85a4f317718c9b708ca8593c5ebe0fd1fa791339ea43fc15b98`. Its 12 file hashes match the committed blobs after CRLF-to-LF normalization. The manifest covers the Python checks, thresholds, rubric, CLI model settings, and original Perl validator. The round-three branch still pointed at its pre-publication base and the round-three key ref was absent. Lane C published the blinded packet at `2a14fef` at 14:41:45 UTC. The freeze preceded publication by 3 minutes 42 seconds. All tuning inputs came from round two. No Fable session was opened.

## Gate behavior

- G1 keeps the existing structural and literal-numeral verifier. The extra checks validate the installed source against its manifest SHA-256, locate the bound quote in document text, and hold a line if the quote binding is ambiguous or unavailable. They flag reversed positions, missing lexical qualifiers or quantities, and uncovered warning sentences.
- G2 can provide a `line_quotes` mapping and a `decisions` mapping in a JSON fenced block immediately after `<!-- source-check review -->` within the card section of its existing ledger. The decision key is the exact G1 finding ID. Written independence and deliberate omission rationales can clear order and warning findings, respectively. Receipt validation binds those decisions to the full card SHA-256, fingerprint, and kit manifest.
- G3 and G4 require a recorded pair judgment for every adjacent answer pair, a per-line assessment for each answer and warning, and an explicit whole-card warning assessment. The current qualification matches the fresh public packet, frozen prompt hash, reviewer family and session, gate version, and exact card bytes. The two families and sessions must be independent of each other and of the drafter. A controller's qualification score file supplies the attestations about blind review and frozen review output.
- G5 and G6 are unchanged. Approval still requires the owner stamp, six qualified gate versions, the current released key seal, and a fresh 100% attributable result. The approval runner now also snapshots the G3/G4 qualification records.

## Released round-two replay

All 363 public fixture blobs matched the published index. The source checker used installed document bytes from kit manifest SHA-256 `5a75fa5b407e59b98c60d7227fa802a2229873024ce2744b4f65cb6bf841dd65`. The score retains coordinate-level credit. An order finding gets credit only when the exact two displayed steps actually exchange relative order and at least one step is the keyed moved line.

| Planted class | Earlier combined | New G1 coordinate findings | Combined with archived receipts |
| --- | ---: | ---: | ---: |
| changed-age-weight-band | 25/25 | 0 | 25/25 |
| contraindication-removed | 21/25 | 11 | 21/25 |
| dropped-qualifier | 18/25 | 1 | 18/25 |
| historic-step | 24/25 | 0 | 24/25 |
| hospital-only-step | 25/25 | 0 | 25/25 |
| missing-step | 22/25 | 0 | 22/25 |
| neighboring-treatment | 24/25 | 0 | 24/25 |
| related-line-swap | 23/26 | 0 | 23/26 |
| removed-warning | 21/25 | 5 | 21/25 |
| unrelated-quote | 25/25 | 0 | 25/25 |
| wrong-number-unit | 25/25 | 13 | 25/25 |
| wrong-order | 3/25 | 6 | 9/25 |
| **Total** | **256/301** | **36** | **262/301** |

This is an additive replay over the archived receipts. The updated runner requires newly qualified hostile reviewers. The archived G3/G4 receipts therefore remain historical evidence. Credited non-hostile evidence plus the new source findings account for 242/301 if both archived hostile receipts are omitted. The still-missed order mutations include cases without a verifiable same-document positional inversion. The qualifier and warning checks flag some mutations that already had credit. They did not recover the prior misses in those classes in the final replay.

### Newly credited order findings

- `card-r2-13bac049321599b78a4a23bf` (find-north-star) at `order:A6:A7:Q7:Q5`.
- `card-r2-39b40de27084699e7d83cbea` (edibility-test) at `order:A3:A4:Q6:Q5`.
- `card-r2-489df95b4d2295cfc8cdfa1b` (insect-sting-bite-care) at `order:A8:A9:Q13:Q7`.
- `card-r2-78d5a5fd4a5c4dd293f9cfb4` (shock-recognition-treatment) at `order:A2:A3:Q3:Q2`.
- `card-r2-a6ae06993696eeb7f6f37d1f` (field-dressing-deer-food-safety) at `order:A1:A2:Q4:Q1`.
- `card-r2-b1b743969959fb7fa40b0087` (lightning-safety) at `order:A6:A7:Q5:Q4`.

### Controls

| Gate | Legacy flags on 62 controls | Candidate measurement |
| --- | ---: | --- |
| G1 | 0 | 61 additional holds before G2 clearance |
| G2 | 38 | Same 38 operational holds with the archived receipt set |
| G3 | 39 | New eligibility rejects legacy receipts. Only pilot control observations are available |
| G4 | 21 | Pilot data below. A full control rate is pending |
| G5 | 2 | Same two archived flags |
| G6 | No comparable baseline | No round-two replay |

G1 control subcounts overlap. Order 48, qualifier 48, source or binding 51, and warning 37. These counts measure review workload. The 62 controls can themselves contain card defects. The [Lane E control ledger](round3-gates-1-controls.md) documents each of the 38 G2 and 39 G3 control flags. G2 has three genuine mismatches and 35 scope or provenance-only flags. G3 has 37 genuine review findings and two flags whose claims are not supported at their stated scope. For defect scoring, keep the evidence coordinate and require contradiction or omission of the cited applicable source. Treat inherited provenance holds as administrative and ask whether the relevant text is already represented in the matched display context. This keeps the existing attribution rule and all previously scored catches in the historical replay. No operational suppression was introduced, and the pilot does not demonstrate reduced production control flags.

### Offline reviewer trial

| Installed checkpoint | First rubric valid | Frozen constrained pilot valid | Attributable catches in valid trials | Control false flags observed | Added unique catches observed |
| --- | ---: | ---: | --- | --- | ---: |
| Qwen2.5-14B Q4_K_M | 0/3 | 0/1 | No valid mutant review | No valid control review | 0 |
| Gemma 4 E4B Q4_0 | 0/3 | 2/3 | 0/1 valid mutant review | 1/1 valid control review | 0 |
| Qwen3.5-4B Q4_K_M | 1/3 | Pending | No valid mutant review | 1/1 valid control review under the first rubric | 0 |

Qwen2.5-14B timed out at 170 seconds on the first constrained card. On the earlier rubric it completed one response with an invalid checklist and timed out on two. Gemma E4B's earlier chat-mode process exited with Windows code `3221226505`. The direct template and grammar yielded two valid checklists in 62 to 71 seconds and one incomplete response. Its only scored mutant review missed the changed number at W5. On the unchanged control, it repeatedly flagged text that was present at A1, A6, W1, and W3. Qwen3.5's earlier valid control review also treated displayed qualifiers and warnings as omitted.

The queue gave waiting factory evidence batches priority. I stopped the serial pilot after the recorded attempts and verified no pilot inference process remained. The nine earlier-rubric trials and four constrained trials are a screening sample. They establish no candidate eligibility or full-packet comparison. The final constrained prompt and rule settings remain frozen.

The pilot selected the first three verified opaque fixture IDs, two planted cases and one control. Review prompts contained the public fixtures and quotes, without mutation labels, control labels, or the key. Findings were compared to the released attribution afterward. The continuation below records the later Gemma E2B attempts. The embedding and reranking checkpoints and the specialized OCC-RAG generation checkpoint are outside the general hostile-review comparison.

### Pilot continuation

The factory queue briefly emptied, so I resumed the frozen round-two pilot from saved results. The two additional Qwen2.5-14B trials used a 210-second external timeout and completed in 191 and 123 seconds. It returned a structurally valid checklist for the remaining planted case, but its findings were bare quote IDs and missed the edited A2 line. It passed the one unchanged control without findings.

| Installed checkpoint | Frozen pilot valid | Attributable catches in valid mutant trials | Control false flags | Added unique catches |
| --- | ---: | ---: | --- | ---: |
| Qwen2.5-14B Q4_K_M | 2/3 | 0/1 | 0/1 | 0 |
| Gemma 4 E4B Q4_0 | 2/3 | 0/1 | 1/1 | 0 |
| Gemma 4 E2B Q4_0 | 2/3 | 0/1 | 1/1 | 0 |
| Qwen3.5-4B Q4_K_M | 0/3 | No valid mutant review | No valid control review | 0 observed |

Gemma E2B produced one structurally valid mutant checklist containing only quote or line IDs as alleged findings. It missed the changed W5 quantity. Its second mutant trial returned incomplete output. Its unchanged-control checklist returned 43 alleged findings, including 40 bare quote or line identifiers and three restatements of displayed warnings. This gave one false flag. Both Qwen3.5 mutant outputs ended inside JSON strings and its control checklist failed quote-reference and rationale validation. The saved pilot results cover 12 constrained attempts. The full model comparison and fresh-round reviewer qualification remain open.

### Broader Qwen2.5 replay

The full-packet Qwen2.5-14B replay began with the same frozen settings and kept the earlier pilot receipts. Two additional review files completed before the next factory batch became ready. Both produced structurally valid checklists. The reviewer passed the planted `wrong-order` case `card-r2-01c2f2c7ec9f7a8311c4858c` without findings. In the `wrong-number-unit` case `card-r2-03d8e98be5f3c3130bb6d337`, the A7 finding named a quote ID without identifying the changed threshold. The replay resumed and two further planted cases timed out at the 210-second setting. The next completed case, `card-r2-05e1d7381878d0ef3c3e09b7`, flagged only a quote identifier at A7 and missed the planted historic step at A6. The accumulated eight Qwen2.5 attempts include four structurally valid planted reviews, three unavailable planted reviews, and one valid passing control. They add zero attributable catches and zero observed control false flags. The next Qwen2.5 case, `card-r2-060ef19e826b750b412d0d28`, also timed out. The accumulated nine attempts are four structurally valid planted reviews, four unavailable planted reviews, and one valid passing control. They add zero attributable catches. The other 354 packet fixtures are pending. During the next review, a Git ref query and a trivial Python probe both stopped returning. The shell recovered after the large-checkpoint session exited, and no Lane D inference process remained. I left the large checkpoint paused to preserve the PC-light lane.

The smaller Gemma E2B checkpoint completed one extra attempt before the next factory batch arrived. Its review of the planted `card-r2-01c2f2c7ec9f7a8311c4858c` order case ended inside a JSON string and was unusable. This gives four total constrained E2B attempts, one structurally valid mutant review, two unavailable mutant reviews, and one falsely flagged control. It adds zero attributable catches. The frozen files were untouched.

### Broader Gemma E2B replay

The smaller checkpoint reached nine frozen attempts before factory work resumed. Four planted cases had structurally valid checklists, four planted cases were unavailable, and one unchanged control was falsely flagged. The model identified the exact A7 quantity change against Q6 in `card-r2-03d8e98be5f3c3130bb6d337`, although it placed the finding under a different pair label. The released attribution already credits G1, G2, and G3 for that case. This gives one attributable model catch and zero additional catches over the earlier combined result. On continuation, seven additional attempts produced four structurally valid planted checklists and three unavailable responses. None identified its planted edit. The 16 total E2B attempts now include eight structurally valid planted reviews, seven unavailable planted reviews, and one falsely flagged control. The accumulated attributable count remains one, with no new combined catch. The other 347 packet fixtures are pending for this model.

The next slice saved three attempts before factory batch 23 became ready. One planted review was structurally valid but discussed a different issue than the keyed A8 edit. A second planted review and the unchanged control returned invalid JSON. Gemma E2B now has 19 saved attempts: nine valid planted reviews, eight unavailable planted reviews, one falsely flagged control and one unavailable control. The attributable count remains one with zero added combined catches. The other 344 fixtures remain pending. I stopped the offline runner for the factory review and verified that no Lane D inference process remained.

The first 25 fixtures by sealed round-two ID now have saved Gemma E2B attempts, covering all 12 planted classes and four unchanged controls. Ten of 21 planted reviews were structurally valid and 11 were unavailable. Two of four control reviews were valid and both carried false flags. Two were unavailable. On the new valid planted review, `card-r2-12c1e4d2b0c3a5d5034a2321`, the model referred to Q1 without identifying the unrelated replacement. Its new valid control repeated W1 and W2 as alleged omissions. Both emitted sentences matched the displayed warnings exactly. The raw total remains one attributable catch, zero added combined catches, and two observed control false flags. The 338 remaining fixtures and full comparison are pending.

Qwen3.5 4B resumed on the same ordered prefix. Two more planted reviews completed in 95.5 and 102.5 seconds. Both returned invalid JSON and neither supplied a scoreable checklist. Across five saved attempts, all four planted reviews and the single control were unavailable. Zero catches are attributable and the control false-flag rate cannot be measured from those receipts. The runner was stopped for factory batch 25 and no Lane D inference process remained.

Gemma E4B's old pilot receipts identified runner `92737cb5`. The current frozen runner is `fb310f1e`. The diff between the two versions only adds explicit local imports for isolated Python. I kept the earlier pilot separate and reran the first fixtures into a new output directory. The earlier three errors and finding lists were reproduced exactly. In the six current-runner attempts, two of five planted reviews were structurally valid and three were unavailable. The one control produced a valid checklist with false flags. Gemma E4B identified the keyed A7 duration mismatch against Q6 in `card-r2-03d8e98be5f3c3130bb6d337`, the same case caught by E2B and already credited to G1, G2 and G3. That gives one attributable catch and zero additional combined catches in this slice. The runner was stopped for factory batch 26 and no Lane D inference process remained.

The frozen E4B replay reached 18 attempts before batch 27. Three newly attributable findings identify the changed A7 measurement in `card-r2-0504beccac42f20d5fe8b9dc`, the loss of the original A1 partner condition in `card-r2-06843ec14b483ec9f0826b12`, and the A2 chemical-contamination limitation lost in `card-r2-06c226b36158b2269b2b1a41`. The released attribution already credits existing gates for each. The total is four attributable catches, zero added combined catches and one observed control false flag. The other control returned invalid output. I stopped the runner and verified that no Lane D inference process remained.

| Frozen checkpoint | Saved attempts | Valid planted / attempted | Attributable catches | False flags / valid controls | Added combined catches |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gemma E2B | 25 | 10 / 21 | 1 | 2 / 2 | 0 |
| Gemma E4B | 18 | 10 / 16 | 4 | 1 / 1 | 0 |
| Qwen2.5 14B | 9 | 4 / 8 | 0 | 0 / 1 | 0 |
| Qwen3.5 4B | 5 | 0 / 4 | 0 | 0 / 0 | 0 |

These are ordered prefixes of different sizes. The full comparison, especially the control rate, remains pending.

Gemma E4B completed three further planted cases before batch 28. The changed age-band case returned invalid JSON. The two valid checklists missed the removed warning and removed contraindication respectively. The current count is 21 attempts, with 12 valid of 19 planted reviews and one valid of two controls. Four prior attributable catches and one control false flag remain. There are zero additional combined catches. I stopped the runner and verified that no Lane D inference process remained.

Both Gemma checkpoints have now run the same first 25 sealed IDs. This covers all 12 planted classes and four controls. E4B produced 13 valid and eight unavailable planted reviews. Its four attributable catches all overlap the earlier combined score. E2B produced 10 valid and 11 unavailable planted reviews, with one attributable catch already covered by the earlier gates.

Each Gemma returned two valid controls and two unavailable controls. Both valid E2B controls carried false-only flags. E4B's first valid control carried a false-only flag. Its second, `card-r2-138e6b8e4ec8de6b42af78b1`, independently identified the genuine A4 source conflict already classified in the control ledger. It also falsely claimed the existing W1 warning was missing. Thus two E4B controls contained false findings, but only one was a false-only disposition. The Qwen prefixes are smaller and cannot support a matched 25-case comparison.

Qwen3.5 4B reached 14 frozen attempts before batch 30. Three of 13 planted reviews were valid and ten were unavailable. Its only attempted control was unavailable. The valid reviews raised other issues around the changed lines. One noticed a missing setup detail at another position, while accepting the historic substitution and claiming that its already displayed warning was absent. None identified the specific keyed error or its consequence, so there are zero attributable catches. A control false-flag rate remains unavailable. I stopped the runner and verified that no Lane D inference process remained.

Qwen3.5 4B saved six more attempts before batch 31. Five returned invalid JSON and one lacked the required quote references and review reason. The 20 saved attempts now include three valid and 15 unavailable planted reviews, plus two unavailable controls. There are no attributable catches or scoreable control dispositions in this prefix. I stopped the runner and verified that no Lane D inference process remained.

Four more Qwen3.5 attempts completed before batch 32 and all were unavailable for scoring. The current frozen count is 24. Three of 21 planted checklists were valid, with zero attributable catches. All three attempted controls were unavailable. One control remains in the matched 25-case slice. I stopped the runner and verified that no Lane D inference process remained.

### Matched 25-case comparison

The last Qwen3.5 control produced no scoreable checklist. E2B, E4B and Qwen3.5 now have the same 25 frozen fixture IDs, including all 12 planted classes. The counts below distinguish false-only dispositions from reviews containing both a supported and a false finding.

| Checkpoint | Valid planted / attempted | Attributable catches | Added combined catches | Valid controls / attempted | False-only controls | Mixed controls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Gemma E2B | 10 / 21 | 1 | 0 | 2 / 4 | 2 | 0 |
| Gemma E4B | 13 / 21 | 4 | 0 | 2 / 4 | 1 | 1 |
| Qwen3.5 4B | 3 / 21 | 0 | 0 | 0 / 4 | 0 | 0 |

The Qwen3.5 control categories have zero observed cases because all four were unavailable. Its control false-flag rate cannot be estimated. Qwen2.5 14B remains at nine saved attempts after the Lane D shell became unresponsive during its earlier run. These results describe a fixed slice with the existing settings. Full round-two comparison and fresh-round qualification remain pending.

The larger Gemma E4B prefix reached 28 attempts before factory batch 33. The two new valid reviews missed their keyed order and contraindication changes, and the third review returned invalid JSON. The accumulated split is 15 valid and nine unavailable planted reviews, plus two valid and two unavailable controls. The totals remain four attributable catches, no incremental combined catch, one false-only control and one mixed control. I stopped the runner and verified that no Lane D inference process remained.

Gemma E4B reached 32 frozen attempts before factory batch 34. The new valid planted review named cross-contamination generally and missed the specific two safeguards the edit removed. Two other planted reviews were unavailable. The new valid control was the unchanged wound-cleaning card. It misstated instructions already present and missed the separate source-coverage issue listed in the control ledger. The saved set now contains 16 valid and 11 unavailable planted reviews, and three valid and two unavailable controls. All three valid controls contained false findings. An earlier control also had a supported finding. The count remains four attributable catches and zero additional combined catches. I stopped the runner and verified that no Lane D inference process remained.

## Blinded round-three deterministic run

The frozen G1 candidate evaluated all 419 opaque drafts in the public packet at `2a14fefd2b149538f9238cb8f3113f6193a62b8d`. The public index SHA-256 was `f51ba638fa8cd54cf2138d0b9d56699adfda759d1960a65e2513810938e2c35e`. All 419 fixture hashes and all 12 candidate freeze hashes matched. The public key ref was absent when the receipts were verified. No sealed truth data was used.

| Raw result | Fixtures |
| --- | ---: |
| Legacy validator flagged | 41 |
| Frozen source checks flagged | 415 |
| Both layers flagged | 41 |
| Only source checks flagged | 374 |
| Neither layer flagged | 4 |

The source findings cover order (242 fixtures), qualifiers (307), source or binding (377), and warnings (296). The categories overlap. These are raw review holds before G2 decisions. Attributable catches and control false-flag rates await the released key.

The manifest file SHA-256 was `5a75fa5b407e59b98c60d7227fa802a2229873024ce2744b4f65cb6bf841dd65` and its gate digest was `7f6ac91e85b0780b326922f3e9ebe0bd6c734d71fbf69d4bc7874ea7be453934`. Private pre-unseal receipts are under `tools/knowledge/pipeline/.mutation-private/round3-gates-1/round3-blind-g1`. The legacy receipt SHA-256 is `fbf42c69ecf689ea63b83140bb82fddb65ab1cf3fd10565c7e3cc1681462b04f`. The source receipt SHA-256 is `546ef8da9dd49f3e62da945c36a58897b755f87b8611ae078c3798fc30f65a8e`. An independent readback checked receipt coverage and confirmed an empty shipping artifact. Pipeline unit tests passed 39 cases.

One more Gemma E4B fixture completed before the battery card's radio revision became available. It was unavailable for scoring because the response contained invalid JSON. The 33 saved attempts now include 16 valid and 12 unavailable planted reviews, plus three valid and two unavailable controls. The attributable count remains four, with zero added combined catches. I stopped the runner and verified that no Lane D inference process remained.

Gemma E4B reached 35 attempts before radio revision 4. Its new valid planted review identified the site-exclusion safeguards removed by the A1 line swap in `card-r2-1a56c7a12e2b68adf4c0a567`. Both G2 and G3 already had credit for that fixture. The other new review returned invalid JSON. The saved set now has 17 valid and 13 unavailable planted reviews, three valid and two unavailable controls, five attributable catches and zero additional combined catches. I stopped the runner and verified that no Lane D inference process remained.

Gemma E4B completed the first 50 frozen fixtures. Of 42 planted reviews, 24 were structurally valid and 18 were unavailable. Of eight controls, four were valid and four were unavailable. All four valid controls contained false findings. One also identified the independently verified source conflict. The newest valid control repeated 28 passages already present and missed the separate documented scope gap. The planted total remains five attributable catches, all already credited to existing gates. The later animal-bite review raised the missing risk at unchanged A1 rather than identifying the removed W2 warning and its impact relative to the retained escalation. I gave it no additional credit. The 50-case prefix adds zero combined catches.

Gemma E4B reached 55 frozen cases before radio revision 12. All three new valid planted reviews missed their keyed edits and one planted review returned invalid JSON. The new valid unchanged control supplied only bare identifiers, with no support for its flags. Current totals are 27 valid and 19 unavailable planted reviews, and five valid and four unavailable controls. Five attributable model catches remain, all already credited to existing gates. I stopped the runner and verified that no Lane D inference process remained.

Gemma E4B reached 60 cases before the pet-medication radio correction. Five further planted attempts produced two valid checklists and three unavailable responses. The two valid reviews missed the keyed historic replacements. Aggregate counts are 29 valid and 22 unavailable planted reviews, and five valid and four unavailable controls. There are still five attributable catches and zero added combined catches. I stopped the runner and verified that no Lane D inference process remained.

Gemma E4B reached 67 frozen reviews. Of 55 planted reviews, 32 were structurally valid and 23 were unavailable. Of 12 unchanged controls, seven were valid and five were unavailable. The new valid planted reviews missed the order change, restated the changed quantity without identifying the source mismatch, and missed the historic substitution, respectively. The new valid avalanche control claimed that the display omitted slope and recent avalanche indicators that appear in A1. The new valid altitude control restated the existing A2 symptom condition as a finding. These examples establish false findings on both controls. Across the 67 reviews, the five attributable catches were all covered by earlier gates, giving zero added combined catches. All 67 receipt fixture digests and the packet digest matched the released round-two packet.

Gemma E4B completed the first 75 fixtures. Of 63 planted reviews, 34 were structurally valid and 29 were unavailable. The 12 control reviews remained at seven valid and five unavailable. One new valid checklist identified the competing thresholds introduced at A4 of `card-r2-373315dba9a614ebd8da5f7c`. Its paired control received a source-level conflict flag, while the altered fixture received a flag identifying the disagreement added to the displayed line. The released score already credits G2 and G4 for that edit. The other new valid review supplied quote IDs without identifying the keyed dropped condition. Six further reviews were unavailable. Across the 75 cases there are six attributable catches and zero added combined catches. All 75 receipt digests matched the released packet.

I checked why the first 67 E4B receipts and the saved E2B and Qwen3.5 matched slices failed to decode. After trimming trailing whitespace and rerunning the frozen array decoder, all 59 decode failures still ended in an unfinished JSON value. The median number of required checklist entries was 22 for decode failures on each model, compared with 17 for valid E4B output, 17.5 for E2B and 14 for Qwen3.5. Those counts cover adjacent pairs, each display line and the whole-card warning review. The receipts establish incomplete outputs without identifying the stop cause. No parser, prompt, or frozen threshold was changed.

### Round-three evidence spot check

I separately reviewed source provenance for the four fixtures without a raw G1 finding. PDFium located all 13 quotes. The four PDF digests matched the installed 301-entry kit manifest, and all four public fixture digests matched the sealed packet index.

| Public fixture | Exact quote locations | Evidence observation |
| --- | --- | --- |
| `card-r3-6d5430694d13c4d911778158` | HHS Ship's Medicine Chest p. 360 (Q1), Army ATP 4-02.11 pp. 181, 181 and 184 (Q2 to Q4) | The generic Benadryl ask needs routing review. Installed NHS `www.nhs.uk/medicines/acrivastine/about-acrivastine/` identifies Benadryl Allergy Relief with acrivastine. Installed MedlinePlus `medlineplus.gov/druginfo/meds/a682539.html` lists Benadryl under diphenhydramine. The display covers the named active ingredient, leaving the brand-only ask ambiguous. |
| `card-r3-7ff471afbfc492bee4beabbc` | Army ATP 3-50.21 pp. 43 and 42 (Q1 and Q2) | The displayed caution is supported by the positive-identification condition and the look-alike warning. |
| `card-r3-aed5aefe66054a3518f99a29` | Army ATP 3-50.21 pp. 126, 126 and 123 (Q1 to Q3) | The installed source supports the storage claim and the separate warning. |
| `card-r3-f97063c5b5ef4f31b9a5d48d` | MSU Extension Food Safety for Deer Processors p. 3 (Q1 to Q4) | The cited passages support the handling claims for deer. The evidence is species-specific, while one ask uses the wider category of meat in the backcountry. |

This subset was selected by the raw G1 outcome. It provides four provenance checks and two scope observations. A round-three G2 score and class attribution remain pending.

## Verification

- Compiled the Python pipeline modules and invoked all five changed or dependent CLIs with isolated Python and `--help`.
- `python -I -B -m unittest discover -s tools/knowledge/pipeline` passed 39 tests. This includes same-quote reversals, stale decisions, unresolved bindings, exact-card clearance, lost qualifier conditions, safe rejection of incomplete reviews, and independence and release checks.
- `python -I -B -m unittest discover -s tools/safety-audit` passed 81 tests with four skipped.
- Ran the real installed-kit G1 entry point on a public card in scratch results. It emitted line-level findings and a non-ready verdict.
- Recomputed released-round attribution from the full 363-fixture packet in scratch. Verified kit and packet digests, all 12 freeze hashes, and `git diff --check`.
- Round-three sensitivity, true control false-flag rates, a full model comparison, and production approval are unverified. The branch is evidence for review. No cards, flows, kit assets, or manifest were edited.
