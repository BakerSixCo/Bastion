# Historic ORNL text in ZIM bundle passages

## Scope and source identity

**PC retrieval tested.** This audit reuses the complete same-policy 20,000-cap replay of 156 questions-v2, 52 kit-3 and 67 kit-coverage tuning questions. It inspects the first five selected passages from the 253-document, 93,848-chunk immutable export, SHA-256 `59b732517d00d8b4ecfb5c709cbcc2f72b97651a182e0f206ac881f24f3fb146`, with the four lean-kit ZIMs and the 15-name historic policy at `5920563`.

The two target bundle PDFs are `files/Nuclear Threats (5).pdf` (doc 161) and `files/Water (7).pdf` (doc 177), imported from the Post-disaster archive. Their selected indexed passages carry `REFERENCE`. The direct ORNL 1979 original is doc 74 and carries `HISTORIC` under the pinned policy. The source tier follows the separately imported document and its filename. The earlier duplication audit verified overlapping portions of the raw bundle PDFs, so selecting a chunk from either anthology starts a lineage check. Individual unrelated chapters can have different origins.

The approved input digests match the preceding replay. Questions v2 is `43775d77ec53cbd4222f731e461ea26c4b1153f570e0896c9489f2e470879635`, kit-3 is `55afa996364ae18390b1221c54dc900356e1796f0c42be1ce3e49746ae43609f`, and tuning is `f1f1da2f2b047d5013de31c5a3309bbb1db62a36816ae00676245e249bf56d4c`.

## Top-five exposure and answerability

**The mirror selected 13 bundle passages in 12 of 275 questions.** Twelve passages across 11 questions came from pages attributable to the ORNL work through text alignment or page attribution. Eleven of those passages across 10 questions also had shared text with the original PDF. The remaining passage came from the Water bundle. None of the 13 passages supplied a complete answer under the question's stated conditions.

| Corpus | Questions | Any target bundle, questions / slots | ORNL text overlap, questions / slots | Same work including page attribution, questions / slots | Direct ORNL, slots |
|---|---:|---:|---:|---:|---:|
| Questions v2 | 156 | 10 / 11 | 8 / 9 | 9 / 10 | 5 |
| Kit-3 | 52 | 2 / 2 | 2 / 2 | 2 / 2 | 1 |
| Kit-coverage tuning | 67 | 0 / 0 | 0 / 0 | 0 / 0 | 0 |
| Total | 275 | 12 / 13 | 10 / 11 | 11 / 12 | 6 |

Every same-work selection inherited the bundle's `REFERENCE` tier. The six selections from the separately indexed original carried `HISTORIC`. At the pinned revision the Ask citations display “historic: may be outdated” based on the returned passage tier (`AskScreen.kt:192–198`). This is source inspection. Device rendering was untested.

All page numbers below are physical PDF pages, counted from one. The bundle is Nuclear Threats except where marked Water. Chunk numbers are stored ordinals. “Aligned” identifies matching selected text in the original. “Partial” identifies a smaller shared run supported by the page's attribution. “Attributed” identifies the same work on the bundle page with no verified matching original passage.

| Corpus / case | Rank / chunk | Bundle page | Original page / basis | What the selected passage supports |
|---|---:|---:|---|---|
| v2 `w02` | 1 / 927 | 218 | 137, aligned | Discusses bleach and water disinfection. The requested creek-water dose is absent. |
| v2 `w02` | 2 / 935 | 220 | 137, aligned | Mentions disinfection in the adjacent shelter context. The requested dose is absent. |
| v2 `w10` | 3 / 77 | 16, Water | No ORNL match found | Mentions advance water availability in a treatment discussion. Long-term storage guidance is absent. |
| v2 `w12` | 1 / 518 | 112 | 74, aligned | Names a household water heater as an emergency source in a fallout context. Post-hurricane potability is unresolved. |
| v2 `s04` | 3 / 886 | 207 | 129, partial | Gives related cold-weather shelter and clothing context. The requested sleeping setup is absent. |
| v2 `v04` | 2 / 1636 | 425 | 265, aligned | Uses tire tread as a material for shelter hardware. |
| v2 `v05` | 1 / 1210 | 288 | 163, partial | Describes a pickup carrying shelter material near muddy ground. Vehicle recovery is absent. |
| v2 `v07` | 3 / 732 | 161 | 103–104, aligned | Discusses battery-powered shelter lighting. |
| v2 `x05` | 4 / 1013 | 237 | Attributed by work title and host | Discusses shelter food stocks. Bear-resistant campsite storage is absent. |
| v2 `y01` | 1 / 743 | 164 | 109, partial | Discusses protecting food from pests in a shelter. A portable evacuation checklist is absent. |
| v2 `y03` | 4 / 642 | 143 | 94, aligned | Gives an anecdotal stocking duration. A quantity for the requested household plan is absent. |
| Kit-3 `wx04` | 4 / 825 | 181–182 | 118, aligned | Discusses preparedness policy. The requested NWS transmitter-status labels are absent. |
| Kit-3 `ft02` | 2 / 591 | 134 | 88, aligned | Describes an improvised cooking apparatus. The requested FSIS chart-column label is absent. |

Four v2 passages passed the existing body-cue check. Those cases were `w10`, `v05`, `x05` and `y01`. Each already had another cue-supporting body in its saved top five. Both kit-3 passages failed their approved file and phrase checks. The cue checks measure text presence. The answerability review used the full selected body and the conditions in the actual question. Seven selected passages were topical but insufficient, and six were unrelated. This comparison uses the saved ranks. Exclusion and reranking were untested.

## Verification

**Data and correctness tested.** In Python, selected rows by document ID and chunk ordinal from the read-only SQLite export and compared each complete selected body byte-for-byte. All 13 matched exactly. Verified both bundle PDFs against the raw Post-disaster ZIM entries with libzim and SHA-256, and verified the corresponding original kit PDF against its indexed hash. Used PDFium page text, scored exact normalized five-word shingles, checked contiguous shared runs, and inspected page text and source attribution. The three smaller alignments at `s04`, `v05` and `y01` share runs of 11, 17 and 15 consecutive normalized words with their respective original pages. Each Nuclear bundle page also names the work and prints an OISM /nwss/ locator. The `x05` bundle page and its neighbors name the work and show the OISM host. Its selected body shares no exact normalized five-word shingles with the original extraction. The Water selection lacked this page attribution or text overlap.

| Indexed source | Raw SHA-256 |
|---|---|
| Nuclear Threats (5).pdf | `7376ac1ea5c61074e72ea371ef3042c82b78ca2c47bb88c4a9d3c05e6d73928e` |
| Water (7).pdf | `34794848fba207166633505e17d36aa3169a002477b75af88bca31dd23cc9214` |
| ORNL 1979 original | `8a101a9f55cc0b6a058985174b1fca2495e767d7cb4a1cb47363f2f798eccad0` |

**Compile untested.** This branch changes only this report. **Device run untested.** Policy choice and any app work remain with Claude.
