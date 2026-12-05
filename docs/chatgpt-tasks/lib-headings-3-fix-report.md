# lib-headings-3-fix

Removed Docling's inferred depth from tree construction and tested the printed baseline offset. Numbered headings with two different identifiers no longer qualify as 2c. A missing number on one side remains a spelling or convention difference. The tuning replay stayed at 23/156 exact and 118/156 aligned, with 58 ancestor misses. The stricter taxonomy moved no passages in this run. Holdout was untouched.

The committed `heading_diagnosis.py` reads saved section rows and compares the normalized expected leaf with cached headings and outline destinations through the passage page. It reproduces selection/detection counts of 69/12 and 53/9 on the two repaired input streams using `--flat-cache`, and 20/6 for the final stream using its default body-tree view. The body-tree view gives 67/14 and 51/11 on the older streams. The prior broad counts included cached headings outside the reachable body. Use body-tree counts for production diagnosis. The independent review's 66/15, 50/12 and 19/7 use a different leaf key. Our key allows numbering and punctuation variants when asking whether a candidate leaf is available. This is an availability check, independent of exact path scoring.

Five ancestor examples from the repaired candidate follow. Pages are physical PDF pages.

| Source | Gold | Output |
| --- | --- | --- |
| HHS Maternal-Child Toolkit p. 5 | Introduction / Purpose and Audience | HHS MATERNAL-CHILD HEALTH EMERGENCY PLANNING TOOLKIT / Introduction / Purpose and Audience |
| HHS Maternal-Child Toolkit p. 13 | Module 1: Preparedness / Overall Planning Considerations for MCH Populations / Integrate MCH Partners and Stakeholders into Emergency Planning | Same path with the document title prepended |
| HHS Maternal-Child Toolkit p. 17 | Module 1: Preparedness / Overall Planning Considerations for MCH Populations / Support the Development of Individual Emergency Plans | Same path with the document title prepended |
| USDA ABCs of Mending p. 8 | Patching and Darning Pointers / Darns | Darns |
| USDA ABCs of Mending p. 14 | Three-Corner Tears / All Materials Except Wool | All Materials Except Wool |

Verification used nine Python regression tests and a tuning-only replay with existing Docling caches. The shared source lookup now resolves frozen PDFs absent from the current plan by filename and SHA-256. That removes the named Home Canning fallback while allowing the diagnosis to read the verified source. No conversion ran. The branch was kept in place under the user's no-rebase rule.
