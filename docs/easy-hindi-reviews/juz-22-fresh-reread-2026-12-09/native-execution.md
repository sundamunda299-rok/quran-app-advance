# Actual focused native execution

Completed: 2026-12-09T01:53:14.467365+00:00. Total wall time: 119.067 seconds.

**PASS:14 expected methods,14 passed,0 failures,0 errors,0 skipped.** Every batch ran in a fresh JVM, with reruns disabled. The before/after hashes of all recorded inputs are identical.

Environment:Apache Maven3.9.9, OpenJDK21.0.13.1, Robolectric4.16.1, AndroidAPI35 native graphics, the pinned SHA512-verified Android SDK artifact. These tests instantiate the real production Android views, use the shipped font and data, and dispatch native-view touch/hold events. They are not physical-phone or AVD tests.

This execution uses accepted main `d11874a4b6bab6253733fcbd065a08bb7f6c1a7a` plus the Para 22 corrections. Both production reader files retain their exact accepted bytes. The incoming Para 29 continuation regression is also executed after integration.

## Exact coverage

- Complete Para 22 traversal:169 ayahs,2,638 Arabic body words,12 opening words and5,498 local Hindi targets at **both 360 px and 510 px**. Every local Hindi target also passed expanded-clause tapping. Arabic reselection from another word was checked where the ayah has another word.
- The same inherited traversal method also passed neighbouring Para 21:178 ayahs,2,582 body words,16 opening words and5,452 Hindi targets at each width.
- Fresh handwritten semantic fixtures:157 forward cases per width;199 reverse cases producing800 tap/hold checks per width across collapsed/expanded layouts;200 base/context/note card cases at both widths.
- Inherited Para 22 semantic fixtures:101 forward cases per width,100 reverse cases with400 gestures per width,42 full word-card cases at both widths.
- Six clause cases:152 exact boundary taps.
- Five documented neutral fragments:136 tap/hold checks across both widths and layouts, preserving selection/underline and opening no neighbouring card.
- Both real previous-ayah comparison links:16 exact-source tap/hold checks.
- Existing boundary, selected-Hindi and opening-identity regressions passed.
- The accepted Para 29 inline continuation regression also passed, checking the newly integrated reader behavior without changing its implementation.

## Method outcomes

| Method | Outcome | Seconds |
| --- | --- | ---: |
| `productionTapsForEveryJuzTwentyOneAndTwentyTwoWord` | passed | 46.198 |
| `juzTwentyTwoFreshRereadLiteralTargetsAtBothWidths` | passed | 13.726 |
| `juzTwentyTwoFreshRereadClausesKeepVocativesAndSharedSubjects` | passed | 0.555 |
| `juzTwentyTwoFreshRereadReverseTargetsAtBothWidthsAndLayouts` | passed | 7.905 |
| `juzTwentyTwoFreshRereadWordCardsAtBothWidths` | passed | 3.692 |
| `juzTwentyTwoReviewedLiteralTargetsAtBothWidths` | passed | 11.061 |
| `juzTwentyTwoIndependentReverseTargetsAtBothWidthsAndLayouts` | passed | 5.149 |
| `juzTwentyTwoReviewedWordMeaningsAtBothWidths` | passed | 0.906 |
| `juzTwentyOneAndTwentyTwoSelectReviewedHindiWords` | passed | 7.331 |
| `juzTwentyOneAndTwentyTwoUsePreciseHindiTouchesWithinTanzilBoundaries` | passed | 0.153 |
| `juzTwentyTwoContinuedComparisonOpensItsSourceWordAtBothWidths` | passed | 0.328 |
| `openingBismillahAndAyahBodyKeepTheirExactIdentities` | passed | 0.066 |
| `juzTwentyTwoSuppliedContextIgnoresTapsAndHoldsAtBothWidths` | passed | 1.041 |
| `paraTwentyNineContinuationHighlightsBothAyahs` | passed | 0.293 |

## Reproduction and evidence

Use the unchanged `docs/easy-hindi-reviews/native-reader/prepare.py` to prepare the production-view harness, then invoke the four explicit Maven argument batches recorded in `native-execution.json`. The checkout, prepared harness and verified AndroidSDK directory are the three environment-specific paths. The focused local runner checked exact method inventories from Surefire XML, rejected failures/errors/skips/reruns, and compared inputs before and after execution.

`native-execution.json` contains every method result, all batch logs, exact reproducible Maven arguments and the complete before/after SHA256 input maps. It additionally records all fixture-transition files consumed by the overlays.

This focused receipt covers14 of the 228 preserved/added methods. The unchanged `run_all.py` still discovers and requires the complete228-method suite in CI, with no method removal, skip or weakening. A full-suite CI success must be reported separately; it is not inferred from these14 focused successes.
