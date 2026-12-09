# Actual focused native execution

Completed: 2026-12-09T02:40:10.402290+00:00. Total wall time: 274.541 seconds.

**PASS: 23 expected methods, 23 passed, 0 failures, 0 errors, 0 skipped.** Every batch ran in a fresh JVM, with reruns disabled. The before/after hashes of all recorded inputs are identical.

Environment: Apache Maven 3.9.9, OpenJDK 21.0.13.1, Robolectric 4.16.1, Android API 35 native graphics, the pinned SHA512-verified Android SDK artifact. These tests instantiate the real production Android views, use the shipped font and data, and dispatch native-view touch/hold events. They are not physical-phone or AVD tests.

This execution uses accepted main `7200dccee529bcfaae322b8278fa1da0a2737def` plus the unchanged Para 22 corrections. Production reader Java retains its exact accepted bytes. The incoming Para 20 native changes are combined with the Para 22 tests, and all nine affected incoming paths are exercised in addition to the previous fourteen focused methods. The accepted Para 29 continuation regression remains included.

## Exact coverage

- Complete Para 22 traversal: 169 ayahs, 2,638 Arabic body words, 12 opening words and 5,498 local Hindi targets at **both 360 px and 510 px**. Every local Hindi target also passed expanded-clause tapping. Arabic reselection from another word was checked where the ayah has another word.
- The same inherited traversal method also passed neighbouring Para 21: 178 ayahs, 2,582 body words, 16 opening words and 5,452 Hindi targets at each width.
- Fresh handwritten semantic fixtures: 157 forward cases per width;199 reverse cases producing 800 tap/hold checks per width across collapsed/expanded layouts;200 base/context/note card cases at both widths.
- Inherited Para 22 semantic fixtures: 101 forward cases per width, 100 reverse cases with 400 gestures per width, 42 full word-card cases at both widths.
- Six clause cases: 152 exact boundary taps.
- Five documented neutral fragments: 136 tap/hold checks across both widths and layouts, preserving selection/underline and opening no neighbouring card.
- Both real previous-ayah comparison links: 16 exact-source tap/hold checks.
- Existing boundary, selected-Hindi and opening-identity regressions passed.
- The accepted Para 29 inline continuation regression also passed, checking the newly integrated reader behavior without changing its implementation.

- Accepted Para 20 integration: the complete 171-ayah traversal, 2,554 body words, eight opening words and 5,377 Hindi targets at both widths; all five fresh methods and the three accepted historical test-body corrections also pass. These are integration regressions, not a new Para 20 linguistic review.

## Method outcomes

| Method | Outcome | Seconds |
| --- | --- | ---: |
| `productionTapsForEveryJuzTwentyOneAndTwentyTwoWord` | passed | 49.578 |
| `juzTwentyTwoFreshRereadLiteralTargetsAtBothWidths` | passed | 13.502 |
| `juzTwentyTwoFreshRereadClausesKeepVocativesAndSharedSubjects` | passed | 0.633 |
| `juzTwentyTwoFreshRereadReverseTargetsAtBothWidthsAndLayouts` | passed | 9.051 |
| `juzTwentyTwoFreshRereadWordCardsAtBothWidths` | passed | 4.508 |
| `juzTwentyTwoReviewedLiteralTargetsAtBothWidths` | passed | 12.496 |
| `juzTwentyTwoIndependentReverseTargetsAtBothWidthsAndLayouts` | passed | 5.346 |
| `juzTwentyTwoReviewedWordMeaningsAtBothWidths` | passed | 1.074 |
| `juzTwentyOneAndTwentyTwoSelectReviewedHindiWords` | passed | 8.226 |
| `juzTwentyOneAndTwentyTwoUsePreciseHindiTouchesWithinTanzilBoundaries` | passed | 0.223 |
| `juzTwentyTwoContinuedComparisonOpensItsSourceWordAtBothWidths` | passed | 0.544 |
| `openingBismillahAndAyahBodyKeepTheirExactIdentities` | passed | 0.079 |
| `juzTwentyTwoSuppliedContextIgnoresTapsAndHoldsAtBothWidths` | passed | 1.415 |
| `paraTwentyNineContinuationHighlightsBothAyahs` | passed | 0.278 |
| `productionTapsForEveryJuzTwentyWord` | passed | 50.34 |
| `juzTwentyFreshRereadSuppliedVerbsNeverSelectNeighbors` | passed | 10.52 |
| `juzTwentyFreshRereadOpeningWordsAtBothWidths` | passed | 0.814 |
| `juzTwentyFreshRereadReverseTargetsAtBothWidths` | passed | 5.919 |
| `juzTwentyFreshRereadWordCardsAtBothWidths` | passed | 2.11 |
| `juzTwentyFreshRereadLiteralTargetsAtBothWidths` | passed | 2.193 |
| `juzTwentyToThirtyKeepsCompleteHindiMeanings` | passed | 10.08 |
| `reviewedJuzTenToTwentyPhrasesKeepCompleteMeanings` | passed | 2.501 |
| `juzSeventeenToTwentyIndependentMeaningsAndHindiHolds` | passed | 49.143 |

## Reproduction and evidence

Use the unchanged `docs/easy-hindi-reviews/native-reader/prepare.py` to prepare the production-view harness, then invoke the seven explicit Maven argument batches recorded in `native-execution.json`. The checkout, prepared harness and verified Android SDK directory are the three environment-specific paths. The focused local runner checked exact method inventories from Surefire XML, rejected failures/errors/skips/reruns, and compared inputs before and after execution.

`native-execution.json` contains every method result, all batch logs, exact reproducible Maven arguments and the complete before/after SHA256 input maps. It additionally records all fixture-transition files consumed by the overlays.

This focused receipt covers 23 of the 233 preserved/added methods. The unchanged `run_all.py` still discovers and requires the complete 233-method suite in CI, with no method removal, skip or weakening. A full-suite CI success must be reported separately; it is not inferred from these 23 focused successes.

The preceding publication `881a5a514b0d6b1ee6ead627b6d4400fdb370535` passed its complete 228-method CI suite and offline/Android jobs in [run 48209026915](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/48209026915). That result remains evidence for that earlier revision; the current 233-method integration is validated separately.
