# Release search log privacy

- Ask and ZIM release diagnostics emit fixed event names, result counts and elapsed milliseconds. Query words, titles, passage choices and model error details are debug-only.
- Tested. Two JVM logging guards passed. Offline minified arm64 and x86_64 release builds succeeded. Both APKs retain the metrics markers in DEX and omit the detailed query, title and passage markers. Runtime logcat and physical-phone checks were outside this verification.
