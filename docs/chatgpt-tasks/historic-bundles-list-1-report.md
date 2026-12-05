# Candidate list for historic bundle fallback

The [paste-ready JSON](historic-bundles-list-1.json) contains 12 proposed archive and path matches covering nine distinct PDF digests. Each object uses `zim`, `path` and `reason`. The list is an evidence artifact for review.

| Evidence group | Distinct PDFs | Reason |
|---|---:|---|
| Adult CPR and poisoning first aid | 2 | FAS Navy Hospital Corpsman Part 2 gives retired adult CPR ratios and favors induced vomiting. *Where There Is No Doctor* prints a child poisoning branch without the newer professional-instruction condition. |
| Tourniquet release and snakebite | 2 | USMC *Wilderness Medicine Course* gives older tourniquet-release and venom-extractor directions. *Nuclear War Survival Skills* gives a periodic loosening instruction. |
| Drinking-water and food safety | 4 | Two water PDFs give an abbreviated boiling endpoint or a different same-stock bleach quantity. One recipe uses a lower inferred Fahrenheit endpoint for ground pork. FAS *Preventive Medicine Services* PDF pp. 23 and 48 explicitly describe cold food below 45°F. Army ATP 4-25.12 C2 (2025) PDF p. 65 specifies a cold food product temperature of 41°F or below. That direct food wording supports the FAS candidate independently of the PDF p. 97 equipment checklist. |
| Frostbite rewarming | 1 | *Emergency War Surgery* PDF p. 393 gives a longer dwell beyond anticipated thaw. The current Army treatment passage ties rewarming to tissue findings under stated care conditions. The published temperature bands overlap. |

Three Medicine entries also have byte-identical copies at the same paths in the installed Post-disaster ZIM. The JSON names both archive identities for each of those documents because the planned match uses an archive prefix and literal path. The Medicine archive names come from the offline export. Their PDF bytes were verified through the installed Post-disaster copies and the original stored digests.

The existing FAS `ships.pdf` exact-path exclusion covers the retired CPR checklist cited by the sweep. Corpsman Part 3 supplied a quiz option, and the Ethicon compilation supplied a title and provenance lead. The Knots PDFs yielded zero verified numeric disagreements. These cases are outside the paste list. The source findings and caveats are recorded in the [bundle sweep report](bundle-safety-sweep-1-report.md).

## Verification

- **Format tested.** Parsed the JSON array and verified the exact three keys, nonempty strings and unique prefix/path pairs.
- **Correctness tested.** Joined each pair to the sweep inventory or an authenticated backing copy. All 12 identities resolved to the expected exact PDF bytes, with nine distinct SHA-256 values. Replayed the cited PDF evidence for each document, including the original cold-food passages on *Preventive Medicine Services* pp. 23 and 48.
- **Untested.** App parsing and device behavior. The proposed runtime asset was outside this evidence task.

Changed files are the paste-ready JSON and this report.
