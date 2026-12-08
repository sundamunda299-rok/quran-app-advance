# Para 22 validation record

The complete current GitHub result and downloadable native-test evidence are available in [PR 159 checks](https://github.com/sundamunda299-rok/quran-app-advance/pull/159/checks). Both `verify` and `reader-taps` must succeed before this review is merged. The workflow tests the combined Para 19/22 checkout, not a substitute historical tree.

## Text and source identity

- Two independent complete readings: 169 ayahs, 2,638 body Arabic words and 12 opening words.
- 109 reviewed source rows changed; 117 explicit word overrides corrected or explained.
- Every canonical Arabic token and every surrounding ayah is preserved.
- All 2,638 runtime word cards match the expanded reviewed base/context/note fields.
- No grouped Arabic word selections remain in Para 22.
- The new static gate rejects **84 of the 101 literal expectations on the original baseline**. These expectations detect the actual prior defects; they are not snapshots inferred from the current runtime selections.
- All 11 new gate controls pass, including deliberate wrong gender, case-marker ownership, auxiliary spill, remote conjunction, continuation target, missing ellipsis note and premature quotation closure.

## Native Android verification

The focused original review run passed all eight selected native methods with zero failures, errors or skips. After the final 35:41 explanation was added, all 42 note fixtures were separately rerun and passed. The independent second-reading report records these runs separately.

At each of 360 px and 510 px, Para 22's complete traversal exercises 2,650 Arabic selections including openings and 5,494 local Hindi targets. Hindi is tested collapsed and expanded. Arabic is tested from a cleared selection and from another selected word. Independent cases add exact painted-range and reverse-owner checks. The three supplied explanations receive 112 tap/hold checks; the two continued comparisons receive 16 checks requesting the precise prior Arabic word.

The full workflow discovers **174 unique enabled native methods**. Its bounded runner rejects missing, additional, duplicated, skipped, failing or rerun-success results, and checks that the tested input hashes remain unchanged. Every original method is retained along with the five new Para 22 methods.

## Local build and regression checks

The following completed successfully on the reviewed Para 22 content before integration of the unrelated Para 19 source updates:

| Check | Result |
| --- | --- |
| Easy-Hindi validator | All 6,236 ayahs, shipped identities and canonical links pass |
| Hindi regression suite | 96 tests pass |
| Core/offline checks | All 6,236 coordinates, 77,881 word ranges, translation identities and Android source/resource compilation pass |
| Debug APK | `:app:assembleDebug` succeeds |
| Release APK | `:app:assembleRelease` succeeds |
| Lint | `:core:lint :app:lintDebug :app:lintRelease` succeed |
| Release AAB | `:app:bundleRelease` succeeds |

The combined edition is 1.3.57. The Para 19 source/runtime/export files, its independent literal expectations and publication helper/archive are preserved exactly from accepted main `da72868e700a417f613155590fb3a2441bf17ccb`. The combined Hindi regression suite also passes all 96 tests. The required final GitHub build repeats packaging and lint on that combined edition.

## Retained review evidence

All 19 commands—one runtime build and 18 retained verifier/control/replay commands—passed both before and after the Para 19 integration. They include 156 unittest cases and 11 Para 2 verifier controls, with all nine deliberately corrupted inputs rejected. Every command left its checkout's tracked files unchanged.

The publication helpers advance only recognized SHA-256/Git-blob predecessor pairs in the order Para 20 → Para 19 → Para 22. Their predecessor archives are disjoint and authenticated. Original review ledgers and original fixture generations are retained; historical replay uses their accepted bytes. Current content and all native tests always use the live reviewed checkout.

This verification uses Android API 35 Robolectric native graphics and actual production reader views. The two textual readings are AI-assisted reviews; no human scholarly certification or physical-device session is claimed.
