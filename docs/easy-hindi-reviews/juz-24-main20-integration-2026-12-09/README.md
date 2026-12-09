# Preserve accepted Para 20 while publishing the Para 24 review

While PR #181 was completing its final checks, `main` accepted Para 20 PR #182. This integration keeps that publication and the complete Para 24 review together. It makes no additional change to Arabic text, Hindi paragraphs, word-card meanings or word ownership.

## Authenticated parents

| Publication | Commit | Tree |
| --- | --- | --- |
| Reviewed Para 24, including the accepted Para 29 reader | `5c2e1e987112bcfbe9b571cc11b8642d3613969f` | `255379f6a78c0f3e091a799976315369a28dda6b` |
| Accepted main containing Para 20 | `7200dccee529bcfaae322b8278fa1da0a2737def` | `b363fe71b304550cf905cbca053dc980295d014c` |

Their common accepted ancestor is `d11874a4b6bab6253733fcbd065a08bb7f6c1a7a`. The Para 20 publication changes 33 paths. Its source/runtime/export files 027–029 and 18 review-evidence files are disjoint from the reviewed Para 24 files 039–041 and their evidence. Six shared files need an explicit combination: the workflow, builder, two manifests, native test class and Python validation tests.

## Content preserved exactly

- All nine Para 24 source/runtime/export files remain byte-identical to `5c2e1e9`. Its final review still covers **175 ayahs, 2,520 Arabic body words and eight opening words**, from **39:32 through 41:46**. The result remains **91 changed ayahs, 16 main paragraphs and 148 effective cards** against its original accepted baseline.
- All nine incoming Para 20 source/runtime/export files and all 18 of its review files remain byte-identical to `7200dcc`.
- All 49 previously published Para 24 review files remain byte-identical to `5c2e1e9`, including both generations of verifiers, their seals, complete reading records, exact correction ledgers and native expectations.
- Every production Java file remains the accepted version common to both parents. The Para 29 continuation behavior is retained without alteration.
- The remaining source, runtime data and historical evidence follow the exact parent-file union. This integration does not reauthor another para.

The independent `content-preservation-review.json` records these comparisons. The original complete content review and the nine-ayah addendum remain in `../juz-24-fresh-reread-2026-12-09/README.md` and `../juz-24-fresh-reread-2026-12-09/INTEGRATION.md`.

## Metadata and test merge

Easy Hindi edition **1.3.74** records the combined payload. The complete Para 24 latest audit and all its existing history are retained. The accepted Para 20 latest audit is preserved in full under `priorJuzTwentyFreshRereadAudit`, and its review-status marker is added before the existing human-review status. Only the digest entries for surahs 027–029 are taken from the incoming manifest; all other entries remain those of the Para 24 publication. `metadata.json` records the exact values and rule.

The native inventory is **233 methods**: all **229** incoming-main method bodies, including its five new Para 20 methods, plus the **four** published Para 24 methods. The shared reverse-selection condition includes both Para 20 and Para 24. Incoming Para 20 opening identities, expanded-Hindi seed handling, neutral-text cases, corrected historical assertions and fixture transitions are retained. Para 24's immutable fixture transitions and all four methods are retained exactly.

The Python merge preserves all **110** incoming test cases and its eight explicitly enumerated neutral `याद करो` cases, together with Para 24's authenticated fixture-loading helper. `test-merge-review.json` contains the constructive comparison against both parents. The new verifier reconstructs the permitted merge instead of accepting arbitrary edits to tests.

## Verification and historical evidence

The new finite integration verifier checks the exact parent-file union, the six reviewed shared-file changes, both live semantic inventories and their compiled data. The complete immutable publication contracts are replayed on authenticated detached worktrees. Their original source files, validators and expectations are not rewritten to accommodate a different publication.

The workflow retains the full API 35 native reader job, offline evidence rebuild, Android debug/release builds, lint and release bundle. The final combined head must pass those checks before PR #181 is merged. Focused native evidence, when present in `native-validation.json`, describes the combined test code and unchanged content; `validation.json` records the local publication checks. The final full-run result is retained in GitHub Actions artifacts for the exact published head.

Native layout and gesture tests use Robolectric with Android API 35 at 360 and 510 pixels, including collapsed and expanded Hindi, taps and long presses. No physical-device test is claimed.
