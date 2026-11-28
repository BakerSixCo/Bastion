# Kit trim swap on emulator-5554

**All three approved trims imported. The Library zero-results check failed.** The watched docs folder and its derived index no longer have the original owner-folder HHS entry. A separate `ships.pdf` from the Military Medicine ZIM also contains the retired checklist phrase and remains indexed. Its SHA-256 differs from the retired HHS file. Retiring that ZIM bundle copy needs a separate change to the bundle exclusion rules.

## Deployment

- **File transfer, tested on emulator-5554.** I read the approved files from Claude's `tools/kit/out`, pushed them with temporary suffixes, and checked their SHA-256 before and after promotion into `/sdcard/Android/media/com.bastion.terminal/docs/`.
- **Original retirement, tested on emulator-5554.** The original HHS file was moved outside the watched folder to `retired-kit-docs/` in app media so the change is reversible. Its original SHA-256 `c3395c1c01b93705d7b06c965c64b9d7c33fa99fd6161f0025a561bd115289cf` matched after the move. I found neither CISA original in the watched folder or pre-swap index.
- **Index change, tested on emulator-5554.** Following a stable database preflight, the existing `LibraryAdminTest` matched and deleted exactly one row by title, `HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003`. `adb shell am start -W` reported a cold launch. The startup importer recorded `ok` for all three trim filenames. [Exact-title log](../../android/build/kit-trim-swap-1/delete-index-logcat.txt) [Import receipts](../../android/build/kit-trim-swap-1/import-receipts.txt)
- **Rescan and storage, tested on emulator-5554.** Home displayed `Rescanned the reference folders.` The final watched folder held all three trims and the retired HHS file was in its separate folder. `/data` had 2,426,080 KiB free. [UI check](../../android/build/kit-trim-swap-1/ui-verification.txt) [Free space](../../android/build/kit-trim-swap-1/storage-after.txt)

| Approved filename | Indexed ID | Chunks | Tier | SHA-256 |
| --- | ---: | ---: | --- | --- |
| `HHS-Ships-Medicine-Chest-2003-kit-trim.pdf` | 264 | 1,352 | OWN | `6eebcfb04c55c88e483dbe56bdfd96e392fa7084cbfa6bf47a7420f86db59b7f` |
| `CISA-AUXFOG-v1.1-kit-trim.pdf` | 262 | 60 | OWN | `c25c1cf9cf7ab03f1a5dcf811ae4ddb52fa754770c8b95b30ec6ea129e5d4ec0` |
| `CISA-NIFOG-v2.02-kit-trim.pdf` | 263 | 257 | OWN | `16ca74c3e4b66e8dbd7841b7107ba892d62ee499c34894b47e7209fb83bcdc32` |

## Search acceptance check

**Tested on PC against a verified copy of the emulator's live database.** I ran the app's documented FTS4 prefix-term search for `15 chest compressions` and a second exact-phrase query. The app-equivalent search returned **15 documents**. The exact phrase matched **one document**, `irp.fas.org/doddir/milmed/ships.pdf` (document ID 88, SHA-256 `c46a3cfcad68606ef641ba48579b57a643d22b4253fc50c01bb6598c5715de1b`). The pre-swap exact phrase had matched both the old HHS file and this ZIM copy. All three trims had zero exact-phrase matches. The post-swap database had zero rows matching either the retired HHS filename or its hash. [Index check](../../android/build/kit-trim-swap-1/post-swap-check.json)

**Tested in the Library UI on emulator-5554.** The exact requested input showed results. The database query identified the remaining exact-phrase source. [UI check](../../android/build/kit-trim-swap-1/ui-verification.txt)

The replacement checks pass. The whole-Library zero-results criterion remains open. A bundle rule for the separately archived document would address the exact-phrase match. The ordinary Library query matches prefixes across a document, so it can still return unrelated results even after that archived copy is retired.
