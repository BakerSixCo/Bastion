# Safety audit of Lane E replacement-sources batch 45

The staged UK Health Security Agency paragraph independently supports the STEC-specific caution in [ZIM sweep 7](zim-safety-sweep-7-report.md). It matches the final paragraph under the frozen publisher heading “How to treat STEC”.

| Review point | Evidence and disposition |
| --- | --- |
| **STEC treatment exception.** | UKHSA June 29, 2026, staged line 15 says “Antibiotics are not recommended, and are likely to increase the risk of getting complications such as HUS.” The archived CDC *Escherichia coli, Diarrheagenic* chapter has a general empiric passage at decoded lines 169–171 and a suspected-STEC caution at line 173. The stage supports carrying the pathogen-specific qualification with any relevant excerpt. It gives no general treatment rule for empiric travelers’ diarrhea or unrelated causes of bloody diarrhea. |
| **Attribution and scope.** | Staged line 13, “Treatment of STEC infection”, is an editorial heading. The native heading is “How to treat STEC”. The added scope note expands HUS and makes the condition explicit. Installed MedlinePlus `000510.htm` describes the corresponding STEC-associated kidney risk. The staged paragraph supplies no diagnostic criteria or separate medication regimen. |

## Verification

- **Compile.** No new code to compile.
- **Run tested.** The 1,077-byte file matched the stage manifest, Lane E report and review copy. The 88,691-byte original matched its SHA-256. The publisher paragraph matched after normalization and the editorial heading was accounted for separately. The original Crown copyright and Open Government Licence v3.0 notices were present. The scoped comparator used 234 eligible full-text installed documents of 301 entries and found no strict leads. Python tests passed 81 cases with four live-kit skips.
- **Correctness checked.** Verified the native UKHSA heading, selected paragraph and both archived CDC locators. Device retrieval was outside scope.
