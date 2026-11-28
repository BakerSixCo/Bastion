# WikiMed retrieval parity

At this task’s start, `device-db-parity-1` was waiting for Lane A’s `tools/kit/out/device-db/` export. The export directory was absent after the queue refresh.

## Method

**Tested on PC and compared with saved emulator results.** The runner ports `android/app/src/androidTest/java/com/bastion/terminal/ai/ZimRetrievalEvalTest.kt`. It imports the sample, field manual, and first three distractors in Android order into a fresh in-memory library. The only open archive is `wikipedia_en_medicine_nopic_2026-10.zim`. It checks the exact source title or accepted alternative, a literal cue in the same passage, and the treatment-heading rule where Android applies it. The test records file, article, heading, and selection diagnostics.

Three saved Lane A runs had the same ordered article and section lists for all 14 questions. Each ran the fixture rather than skipping it. Each reported **13/14**, with a single failure on the compression-rate question and mean 2,259 passage characters. The logs are `android/build/kit-3-measure/wikimed-logcat.txt`, `android/build/normalize-fix-1/wikimed-logcat.txt`, and `android/build/historic-enforce-1/wikimed-logcat.txt` in Lane A’s worktree.

## Shared failure

For the compression-rate case, the PC and saved Android trace select the same exact-title hit and the same five strict search articles in the same order. The strict query returned 20 native PC hits in the fetched window, so Python’s loose-query score approximation was unused. Both runs re-ranked 185 passages with query terms `compression` and `cpr` and document frequencies 68 and 111. The five final scores agree to two decimals, with values 5.88, 5.45, 5.11, 2.91 and 2.43.

The extractor produced five eligible passages from the expected article that met the fixture’s literal cue check. The highest-scoring one ranked fourth at 5.097, after three passages from the same article that lacked the cue. The normal per-document limit at `data/Retrieval.kt:235–283` dropped the fourth passage. In a PC-only control that changed only that limit from three to four for this query, the same fourth passage was selected. The expected article and cue are present, and passage selection explains the shared failure.

Python libzim 4.1.0 supplies native hit order and lacks the match percentage used by the Android wrapper at `kiwix/ZimLibrary.kt:355–363`. Python title suggestions expose paths, which the mirror resolves to titles. The saved device trace exposes candidate articles only on the failed case. These boundary differences remain relevant to other searches. This fixture measures the 14 listed questions against WikiMed.

## Per-case comparison

The mirror matched the saved device verdict on **14/14** cases and the full ranked article/heading list on **14/14**. All three saved WikiMed-only device runs had identical case outcomes and article/heading lists. Each used an isolated five-file library fixture. The archive name was the same in all three logs. The logs did not record an archive content digest.

| Case | Expected title | Device / mirror | Device selections in order | Mirror selections in order |
| --- | --- | --- | --- | --- |
| z01 | Hypothermia | HIT / HIT | Hypothermia — Signs and symptoms<br>Hypothermia — Signs and symptoms<br>Hypothermia — Signs and symptoms › Moderate<br>Hypothermia cap — Medical uses › Cardiac arrest<br>Hypothermia therapy for neonatal encephalopathy — Mechanisms of action › Actions of hypothermia | Hypothermia — Signs and symptoms<br>Hypothermia — Signs and symptoms<br>Hypothermia — Signs and symptoms › Moderate<br>Hypothermia cap — Medical uses › Cardiac arrest<br>Hypothermia therapy for neonatal encephalopathy — Mechanisms of action › Actions of hypothermia |
| z02 | Carbon monoxide poisoning | HIT / HIT | Carbon monoxide poisoning — Signs and symptoms › Fatal poisoning<br>Carbon monoxide poisoning — Signs and symptoms › Acute poisoning<br>Carbon monoxide poisoning — Signs and symptoms › Chronic poisoning<br>Carbon monoxide detector<br>Suicide by poisoning — Substances › Carbon monoxide | Carbon monoxide poisoning — Signs and symptoms › Fatal poisoning<br>Carbon monoxide poisoning — Signs and symptoms › Acute poisoning<br>Carbon monoxide poisoning — Signs and symptoms › Chronic poisoning<br>Carbon monoxide detector<br>Suicide by poisoning — Substances › Carbon monoxide |
| z03 | Dehydration | HIT / HIT | Dehydration — Signs and symptoms<br>Dehydration — Prognosis<br>Dehydration — Treatment<br>Management of dehydration — In diarrhea › Severe dehydration<br>Management of dehydration | Dehydration — Signs and symptoms<br>Dehydration — Prognosis<br>Dehydration — Treatment<br>Management of dehydration — In diarrhea › Severe dehydration<br>Management of dehydration |
| z04 | Lyme disease | HIT / HIT | Lyme disease — Signs and symptoms › Early disseminated infection<br>Lyme disease — Signs and symptoms › Early localized infection<br>Lyme disease — Signs and symptoms › Early disseminated infection<br>Weather and climate effects on Lyme disease exposure — Risk › Vulnerability to Lyme<br>Lyme Disease Awareness Month | Lyme disease — Signs and symptoms › Early disseminated infection<br>Lyme disease — Signs and symptoms › Early localized infection<br>Lyme disease — Signs and symptoms › Early disseminated infection<br>Weather and climate effects on Lyme disease exposure — Risk › Vulnerability to Lyme<br>Lyme Disease Awareness Month |
| z05 | Altitude sickness | HIT / HIT | Altitude sickness — Cause<br>Altitude sickness — Cause<br>Altitude sickness — Cause › Extreme altitude<br>Decompression sickness — Causes › Ascent to altitude or exposure to a low ambient pressure<br>Decompression sickness — Epidemiology › DCS from hypobaric exposure | Altitude sickness — Cause<br>Altitude sickness — Cause<br>Altitude sickness — Cause › Extreme altitude<br>Decompression sickness — Causes › Ascent to altitude or exposure to a low ambient pressure<br>Decompression sickness — Epidemiology › DCS from hypobaric exposure |
| z06 | Snakebite | HIT / HIT | Snakebite — Treatment › First aid<br>Snakebite — Treatment › Chronic complications<br>Snakebite — Treatment<br>Epidemiology of snakebites<br>Epidemiology of snakebites — Asia | Snakebite — Treatment › First aid<br>Snakebite — Treatment › Chronic complications<br>Snakebite — Treatment<br>Epidemiology of snakebites<br>Epidemiology of snakebites — Asia |
| z07 | Heat stroke | HIT / HIT | Heat stroke — Treatment<br>Heat stroke — Treatment<br>Heat stroke — Treatment<br>Heat exhaustion — Physiology › Heat stroke<br>Heat exhaustion — Treatment › First aid | Heat stroke — Treatment<br>Heat stroke — Treatment<br>Heat stroke — Treatment<br>Heat exhaustion — Physiology › Heat stroke<br>Heat exhaustion — Treatment › First aid |
| z08 | Frostbite | HIT / HIT | Frostbite — Treatment<br>Frostbite — Treatment<br>Frostbite — Treatment<br>Aerosol burn<br>Frostbite — Society and culture | Frostbite — Treatment<br>Frostbite — Treatment<br>Frostbite — Treatment<br>Aerosol burn<br>Frostbite — Society and culture |
| z09 | Anaphylaxis | HIT / HIT | Anaphylaxis — Management<br>Anaphylaxis — Management › Preparedness<br>Anaphylaxis — Management › Epinephrine<br>Oral mite anaphylaxis — Treatment and prevention<br>Exercise-induced anaphylaxis — Treatment | Anaphylaxis — Management<br>Anaphylaxis — Management › Preparedness<br>Anaphylaxis — Management › Epinephrine<br>Oral mite anaphylaxis — Treatment and prevention<br>Exercise-induced anaphylaxis — Treatment |
| z10 | Burn or Thermal burn | HIT / HIT | Burn — Management<br>Burn — Management › Patient support<br>Burn — Management › Surgery<br>Thermal burn — Treatment<br>Pediatric burn — Treatment › Management | Burn — Management<br>Burn — Management › Patient support<br>Burn — Management › Surgery<br>Thermal burn — Treatment<br>Pediatric burn — Treatment › Management |
| z11 | Sprained ankle | HIT / HIT | Sprained ankle — Treatment › Rehabilitation and recovery › Ankle mobilization/manipulation<br>Sprained ankle — Treatment<br>Sprained ankle — Treatment › Rehabilitation and recovery<br>High ankle sprain<br>High ankle sprain — Treatment | Sprained ankle — Treatment › Rehabilitation and recovery › Ankle mobilization/manipulation<br>Sprained ankle — Treatment<br>Sprained ankle — Treatment › Rehabilitation and recovery<br>High ankle sprain<br>High ankle sprain — Treatment |
| z12 | Cardiopulmonary resuscitation | MISS / MISS | Cardiopulmonary resuscitation — Methods › Compression only<br>Cardiopulmonary resuscitation — Use of devices › Devices for assisting in manual CPR<br>Cardiopulmonary resuscitation — Methods<br>AutoPulse — Mechanism of CPR blood flow<br>AutoPulse | Cardiopulmonary resuscitation — Methods › Compression only<br>Cardiopulmonary resuscitation — Use of devices › Devices for assisting in manual CPR<br>Cardiopulmonary resuscitation — Methods<br>AutoPulse — Mechanism of CPR blood flow<br>AutoPulse |
| z13 | field-manual | HIT / HIT | field-manual — Section 33 — Weather | field-manual — Section 33 — Weather |
| z14 | field-manual | HIT / HIT | field-manual — Section 9 — Footwear | field-manual — Section 9 — Footwear |

## Verification and reproduction

The local WikiMed archive is 1,047,708,415 bytes with SHA-256 `718fadad40b3491be3fa8f95181a948e4d726f97a79a14e0ef1b90c6b2b03625`. The captures identify the same archive filename and do not record its hash.

```powershell
$py = 'C:/Users/owner/StudioProjects/Bastion/tools/.venv-npu/Scripts/python.exe'
$kit = 'C:/Users/owner/StudioProjects/Bastion/tools/kit'
$out = 'tools/retrieval-mirror/out'
New-Item -ItemType Directory -Force -Path $out | Out-Null
& $py -I -B -m unittest discover -s tools/retrieval-mirror
& $py -B tools/retrieval-mirror/retrieval_eval.py
& $py -X utf8 -B tools/retrieval-mirror/zim_eval.py --kit $kit --output "$out/wikimed.json"
```

**Python execution and correctness tested.** All 34 unit tests passed. The library-only fixture is **13/13** and WikiMed is **13/14**. All 14 verdicts and complete ordered article and section lists match the saved emulator runs. The WikiMed command writes its results and exits 1 on the reproduced miss, consistent with the Android assertion. **App build and launch untested in Lane B.** The separate WikiMed gate still has its shared ranking failure.
