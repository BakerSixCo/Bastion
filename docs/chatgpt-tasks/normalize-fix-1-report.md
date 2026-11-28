# PDF replacement-character normalization

## Change

`DocExtract.normalizePdf` replaces every U+FFFD with an ASCII space before its existing normalization. The production change is one replacement operation. The JVM tests cover the malformed canning caption, repeated replacement characters, and byte-for-byte stability for already normalized Unicode text.

## Evidence

- **Compile and JVM tests, tested on PC.** The offline debug app, Android test APK and JVM suite built on base `203441b`. The suite recorded 261 passes, two real-map assumption skips, and zero failures. Both new `DocExtractTest` cases passed.
- **Tokenizer behavior, tested on PC.** A one-row SQLite FTS4 fixture using the simple tokenizer returned zero hits for the quoted caption prefix with U+FFFD separators and one after replacing the separators.
- **Existing index and isolated extraction, tested on emulator-5554.** The live guide was already at rank 5 for `recommended process time` because the PDF contains other matching phrases. The live index still contained the malformed caption and had two matching chunks containing the clean caption. The fresh isolated import of the same guide had no malformed caption and eight matching chunks. Its rank of 1 is an isolated-library result. The initial probe's zero-match assumption for the whole document was too strict. The reported counts came from the probe log before that assertion. [Old live index](../../android/build/normalize-fix-1/before-logcat.txt) [Fresh isolated import](../../android/build/normalize-fix-1/isolated-logcat.txt)
- **Live re-extraction and search, tested on emulator-5554.** Source review showed that Home Rescan restores ZIMs and startup import memoizes unchanged local files. After isolated extraction passed, the built-in `LibraryAdminTest` removed the single stale derived index entry by exact title. I stopped the picker automation while it was waiting for confirmation. The next probe found the guide freshly indexed under ID 261. The reimport retained the `OWN` tier and source hash. The literal Library query matched 137 documents. Its 50-result cap omitted the new ID. A one-shot instrumentation transaction restored the guide's original ID 9, reattached all 670 chunks, and verified that the capped query returned the guide before committing. The live app's search then returned it at rank 5. The malformed caption was absent and eight chunks matched the clean caption. The original PDF's SHA-256 was verified throughout. [Exact-title maintenance](../../android/build/normalize-fix-1/admin-logcat.txt) [New index before ID restoration](../../android/build/normalize-fix-1/reimport-logcat.txt) [Live search after ID restoration](../../android/build/normalize-fix-1/restoreid-logcat.txt)

## Retrieval regressions

Both APKs were installed in place with `adb install -r`. The combined suite ran through `adb shell am instrument -w`. The one-shot measurement code was removed from the worktree after its verification.

| Eval | Result on emulator-5554 | Comparison |
|---|---|---|
| `RetrievalEvalTest` | **13/13 passed** | Matches kit-3 measurement. |
| `KitRetrievalEvalTest` | **5/44 HIT**, eight of eight negative probes returned candidates | Same HIT IDs as before (`at01`, `bu01`, `bu02`, `el03`, `hc03`). Zero HIT→MISS transitions. |
| `ZimRetrievalEvalTest` | **13/14 failed** on the WikiMed-only rerun | Combined run skipped its exact-one-ZIM assumption. WikiMed-only repeated the pre-existing CPR compression-rate miss. All four original ZIM filenames were restored. |

After the regressions, `/data` had 2,442,108 KiB free. [Combined eval log](../../android/build/normalize-fix-1/combined-logcat.txt) [WikiMed-only eval log](../../android/build/normalize-fix-1/wikimed-logcat.txt) [Kit-3 before-state log](../../android/build/kit-3-measure/combined-logcat.txt)
