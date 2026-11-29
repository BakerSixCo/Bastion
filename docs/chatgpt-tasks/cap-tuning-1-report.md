# Remaining retrieval misses at the 20,000-candidate cap

## Method and limits

**Tested on PC against saved emulator capture evidence.** The audit uses the only available read-only exported device database, with 253 documents and 93,848 FTS rows in native SQLite order. Lane A's paired cap trial ran later against different post-trim database bytes. The report identifies direct observations from the capture, exact trace results on the earlier export, and unresolved gaps between them.

The trial ran the pre-fallback provenance policy at `ec23d95`. The mirror uses an empty historic list, its ordinary provenance tiers, the four reference ZIMs, and the device's normal passage cutoff and budgets. The tuning input contains the 56 scored case IDs in the paired capture. The holdout was untouched. Baseline comparisons require the frozen filename and normalized phrase in the same returned library passage.

For each scored case, the audit locates exact body anchors in the expected file, records heading-only occurrences, follows matching chunks through 5,000, 20,000, and uncapped FTS results, and checks BM25 and final selection. Candidate positions and diagnostic outcomes apply to that exported SQLite snapshot. A replay HIT against a capture MISS remains a disagreement if the available artifacts cannot identify the later ranking or extraction difference.

**App build and launch untested in Lane B.** App results below come from saved Lane A artifacts. PC intervention runs hold the final 3,000-unit prompt budget, five-passage target and three-per-document limit unless an explicitly labeled diagnostic changes one constraint.

## Saved device comparison and index alignment

**Tested on PC against Lane A artifacts.** The paired emulator capture used the common product base `ec23d95`, the same four live ZIMs, and one stable post-trim index. That build assigned library tiers from provenance and used REFERENCE as the fallback tier. It predates the historic filename policy.

The capture covers 116 cases, including 100 answerable cases and 16 negatives. Kit-3 supplied 44 answerable cases and eight negatives. Kit coverage tuning supplied 56 answerable cases and eight negatives after Lane A omitted `kc001`, `kc051`, and `kc151`. Lane A recorded SHA-256 `820fc77359cee59329fd7877fcfa7c268053043862381b02764e2d022a4fabfc` for its 64-case tuning fixture. This comparison uses the shared IDs from those captures.

| Capture in Lane A’s `android/build/cap-fix-1/` | Observed anchor hits | SHA-256 |
| --- | ---: | --- |
| `5000-kit-3.txt` | 5/44 | `811d64b2d4eac4d78c21d9e666068b72ffd81dec8f7d89d47525979b91a96259` |
| `20000-kit-3.txt` | 24/44 | `812758b44d95e3ca71d6c255031589a9d6c1ed54520c845f9922dd7fb189136d` |
| `5000-tuning.txt` | 31/56 | `a8dbfb15ac2f99ee0fc0802a0d21c7ecc388642a101234bcb0eae127ea7dc40b` |
| `20000-tuning.txt` | 51/56 | `4c9ad03a508934084b305f167cd245fc78c049893c0ddb3ae66795e1a180d9d4` |

No measured 5,000-cap hit became a 20,000-cap miss. `rr01` and `wx02` gained hits, with the expected filename first in both 20,000-cap lists. `rr02` stayed a miss. Its expected FCC channel file rose to second in the displayed filename list, while the selected passages failed its phrase check.

The paired live database SHA-256 was `f130a02762361daea5a7ee57913e2d7e8d53d6d871390ef37abe637091b6d134` before and after both caps. `kit-trim-swap-1/post-swap-check.json` identifies that same digest. The earlier authorized export, `tools/kit/out/device-db/bastion.db` in Lane A’s worktree, came from APK source `3724e31`. It has SHA-256 `59b732517d00d8b4ecfb5c709cbcc2f72b97651a182e0f206ac881f24f3fb146`, SQLite schema 3, 169,566,208 bytes, 253 document rows, 93,848 chunk and FTS rows, and 95 filenames beginning with `files/`. The authorized artifact directories contained only the earlier export.

All four captures printed the same 134 import receipts, including 131 indexed paths, two rejected paths, and one pending path. The export matches 128 indexed filenames by chunk count and provenance-derived tier, for 40,937 shared chunks. The three live trim receipts were `CISA-AUXFOG-v1.1-kit-trim.pdf` (60 chunks), `CISA-NIFOG-v2.02-kit-trim.pdf` (257), and `HHS-Ships-Medicine-Chest-2003-kit-trim.pdf` (1,352). All three had OWN tier during the trial. The trim check records removal of the original HHS owner-folder document. The FAS `ships.pdf` bundle copy still appears in the 20,000-cap results for `kc149` and `kc176`. The 125 export documents outside the indexed receipt list have unverified trial-time chunk counts.

At 20,000, three of the five tuning misses require original filenames displaced by the trim deployment. `kc035` and `kc176` require the original CISA NIFOG filename, which is absent from the export and device receipts. The trial indexed its approved trim under a distinct filename. `kc187` requires the explicitly retired original HHS filename. The approved HHS trim has its own filename and cannot satisfy that fixed-file criterion. The other misses, `kc173` and `kc242`, have expected filenames in the shared receipts.

| 20,000-cap group | Cases | Ranked filename slots from shared receipts | Slots from export outside receipts | New trim slots | Live ZIM slots |
| --- | ---: | ---: | ---: | ---: | ---: |
| Kit-3 hits | 24 | 47 | 11 | 0 | 4 |
| Kit-3 misses | 20 | 30 | 16 | 4 | 4 |
| Kit-3 negatives | 8 | 15 | 6 | 0 | 3 |
| Tuning hits | 51 | 64 | 16 | 1 | 7 |
| Tuning misses | 5 | 4 | 6 | 1 | 1 |
| Tuning negatives | 8 | 15 | 4 | 2 | 1 |

Every logged slot mapped to one of those categories. Filename, count, and tier agreement gives a measurable inventory comparison. The logs do not establish passage-body or SQLite row-ID equality between the export and the live trial.

| Device 20k MISS | Evidence | Earliest anchor FTS row | Best eligible BM25 rank at 20k | Uncapped PC pass |
| --- | --- | ---: | ---: | --- |
| rr02 | Unresolved; earlier snapshot passed | 14414 | 2 | Yes |
| md01 | Expected phrase only in headings 11–13 | — | — | No |
| md03 | Expected phrase only in headings 14–16 | — | — | No |
| wx01 | Library shortlist | 15542 | 2177 | No |
| wx04 | Library shortlist | 15571 | 42 | No |
| ln01 | Library shortlist | 4624 | 9 | No |
| ln02 | Library shortlist | 2251 | 4 | No |
| ln03 | Library shortlist | 4888 | 34 | No |
| ln04 | Beyond 20k raw candidate window | 28250 | — | Yes |
| pr01 | Library shortlist | 8083 | 76 | No |
| pr02 | Library shortlist | 7254 | 46 | No |
| pr03 | Library shortlist | 4603 | 66 | No |
| bu03 | Library shortlist | 6046 | 4 | No |
| ft02 | Library shortlist | 13999 | 8 | No |
| ft04 | Library shortlist | 6154 | 436 | No |
| fo01 | Library shortlist | 19664 | 620 | No |
| fo02 | Library shortlist | 13725 | 5577 | No |
| fo03 | Library shortlist | 9246 | 50 | No |
| fo04 | Beyond 20k raw candidate window | 22322 | — | Yes |
| hc02 | Expected phrase only in headings 6–8 | — | — | No |
| kc035 | Original CISA filename absent on emulator | — | — | No |
| kc173 | Library shortlist | 2281 | 35 | No |
| kc176 | Original CISA filename absent on emulator | — | — | No |
| kc187 | Original HHS filename absent on emulator | 2791 | 1 | Yes |
| kc242 | Beyond 20k raw candidate window | 28896 | — | Yes |

## Intervention results

Three modes passed a targeted pilot on the export. The two reservation modes each recovered the three cap-window misses. The wider library shortlist recovered `ln02` and `ft02` in the pilot. The full gate compared all 100 scored cases to the 20,000-row PC replay.

| Mode | Kit | Tuning | Gained | Lost | Cases with variant rank timed | Stock / variant median warm ms on that subset |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock 20,000 | 25/44 | 52/56 | — | — | — | — |
| Wider first-stage shortlist | 27/44 | 52/56 | 2 | 0 | 61 | 499 / 488 |
| Two-rarest-term reservation | 27/44 | 53/56 | 3 | 0 | 12 | 850 / 805 |
| Balanced posting quotas | 27/44 | 53/56 | 3 | 0 | 12 | 850 / 812 |

- **Wider first-stage shortlist** gained ln02, ft02 and lost zero.
- **Two-rarest-term reservation** gained ln04, fo04, kc242 and lost zero.
- **Balanced posting quotas** gained ln04, fo04, kc242 and lost zero.

Warm timings include local SQLite and Python ranking with native ZIM candidates already prepared. The reservation modes ran only for queries that exceeded the cap. The wider shortlist changed the first stage to eight passages and up to 5,000 UTF-16 units only when joint reranking occurred. Both modes preserve their unchanged rows by construction. The final limits stayed at the stock values. The PC measured the variants after stock for each question, so the warm medians also reflect fixed execution order and shared-machine load.

## Decision

Both reservation modes reached 80/100. The two-rarest-term mode is preferred for a trial because it changed fewer candidates on the three rescued cases. Its gains were ln04, fo04, kc242. These results support a device trial on the post-trim dataset.

At `data/LibraryStore.kt:446–449`, for an overflowing FTS window reserve up to 1,000 early postings from each of the two lowest-frequency query prefixes. Deduplicate row IDs, fill the remaining 20,000-row budget in original OR-query order, then fetch the original query’s matchinfo for eligible rows with a single FTS outer scan and retain its cursor ordering. Keep temporary row membership on one SQLite connection and leave BM25 and `Retriever.kt` unchanged.

## Reproduction

The committed tools accept the available export in read-only mode. Use an empty historic filename list and the 116 saved Kit and tuning observation rows. The observation records join by corpus filename and case ID and retain the device verdict and top-three source filenames. The four capture files and their hashes are listed above. Case anchors came from the allowed tuning inputs. The combined gate reuses the same four native ZIMs across variants for each question.

```powershell
$py = 'C:/Users/ccie5/StudioProjects/Bastion/tools/.venv-npu/Scripts/python.exe'
$kit = 'C:/Users/ccie5/StudioProjects/Bastion/tools/kit'
$db = 'C:/Users/ccie5/StudioProjects/Bastion-chatgpt/tools/kit/out/device-db/bastion.db'
$out = 'tools/retrieval-mirror/out'
& $py -I -B -m unittest discover -s tools/retrieval-mirror
& $py -B tools/retrieval-mirror/cap_miss_audit.py $db --kit $kit --eval-dir "$out/evals" --observations "$out/cap-device-observations.json" --historic-list "$out/empty-historic.json" --output "$out/cap-miss-audit.json"
& $py -B tools/retrieval-mirror/cap_reservation.py --db $db --kit $kit --eval-dir "$out/evals" --case ln04 --case fo04 --case kc242 --output "$out/cap-reservation-focused.json"
```

**Python tests and execution verified.** All 46 tests passed. The focused phase-one and final-selection runs and the 100-case gate completed. For the wider shortlist, the experiment calls the usual library ranking with `k=8` and `char_budget=5000` and runs the standard merge and final selection. For cap reservation, the original MATCH matchinfo is byte-equal for each retained row in the unit tests. Qualification on the later live database remains unverified.
