# Historical focused native execution: dd3 integration

This32-method receipt records the dd3-based Para22 publication, later published
as`05bfd59d570c6d1d2fce24a330166096eeb66b3e` with the same tested tree. That
publication also passed its complete237-method CI. The final ff57365 union has
247 methods; its separate full execution is reported in
[PR183](https://github.com/sundamunda299-rok/quran-app-advance/pull/183). None of
the historical measurements below are relabeled as a new247-method local run.

Completed: 2026-12-09T03:09:43.037664+00:00. Total wall time: 429.139 seconds.

**PASS: 32 expected methods, 32 passed, 0 failures, 0 errors, 0 skipped.** Every batch ran in a fresh JVM, with reruns disabled. The before/after hashes of all recorded inputs are identical.

Environment: Apache Maven 3.9.9, OpenJDK 21.0.13.1, Robolectric 4.16.1, Android API 35 native graphics, the pinned SHA512-verified Android SDK artifact. These tests instantiate the real production Android views, use the shipped font and data, and dispatch native-view touch/hold events. They are not physical-phone or AVD tests.

This execution uses accepted main `dd3e027c6f2488f11214347a2594b03641857771` plus the unchanged Para 22 corrections. Production reader Java retains its exact accepted bytes. It exercises all previous 23 focused Para 22/20/21/29 methods and nine additional Para 24 traversal, fresh/addendum and retained-overlay methods. All 233 accepted methods remain present, with the four Para 22 additions making 237 total.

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

- Accepted Para 24 integration: its complete native traversal, all four new fresh/addendum methods, and four retained literal/reverse/card methods that consume the accepted overlays pass. These are integration regressions, not a new Para 24 linguistic review.

## Method outcomes

| Method | Outcome | Seconds |
| --- | --- | ---: |
| `productionTapsForEveryJuzTwentyOneAndTwentyTwoWord` | passed | 55.574 |
| `juzTwentyTwoFreshRereadLiteralTargetsAtBothWidths` | passed | 14.538 |
| `juzTwentyTwoFreshRereadClausesKeepVocativesAndSharedSubjects` | passed | 0.558 |
| `juzTwentyTwoFreshRereadReverseTargetsAtBothWidthsAndLayouts` | passed | 8.53 |
| `juzTwentyTwoFreshRereadWordCardsAtBothWidths` | passed | 4.58 |
| `juzTwentyTwoReviewedLiteralTargetsAtBothWidths` | passed | 12.801 |
| `juzTwentyTwoIndependentReverseTargetsAtBothWidthsAndLayouts` | passed | 6.185 |
| `juzTwentyTwoReviewedWordMeaningsAtBothWidths` | passed | 1.195 |
| `juzTwentyOneAndTwentyTwoSelectReviewedHindiWords` | passed | 8.298 |
| `juzTwentyOneAndTwentyTwoUsePreciseHindiTouchesWithinTanzilBoundaries` | passed | 0.205 |
| `juzTwentyTwoContinuedComparisonOpensItsSourceWordAtBothWidths` | passed | 0.419 |
| `openingBismillahAndAyahBodyKeepTheirExactIdentities` | passed | 0.062 |
| `juzTwentyTwoSuppliedContextIgnoresTapsAndHoldsAtBothWidths` | passed | 1.293 |
| `paraTwentyNineContinuationHighlightsBothAyahs` | passed | 0.302 |
| `productionTapsForEveryJuzTwentyWord` | passed | 53.99 |
| `juzTwentyFreshRereadSuppliedVerbsNeverSelectNeighbors` | passed | 11.032 |
| `juzTwentyFreshRereadOpeningWordsAtBothWidths` | passed | 0.608 |
| `juzTwentyFreshRereadReverseTargetsAtBothWidths` | passed | 5.335 |
| `juzTwentyFreshRereadWordCardsAtBothWidths` | passed | 2.374 |
| `juzTwentyFreshRereadLiteralTargetsAtBothWidths` | passed | 2.7 |
| `juzTwentyToThirtyKeepsCompleteHindiMeanings` | passed | 9.482 |
| `reviewedJuzTenToTwentyPhrasesKeepCompleteMeanings` | passed | 2.282 |
| `juzSeventeenToTwentyIndependentMeaningsAndHindiHolds` | passed | 53.272 |
| `productionTapsForEveryJuzTwentyFourWord` | passed | 59.813 |
| `juzTwentyFourFreshRereadReverseTargetsAtBothWidths` | passed | 21.315 |
| `juzTwentyFourFreshRereadWordCardsAtBothWidths` | passed | 3.308 |
| `juzTwentyFourFreshRereadLiteralTargetsAtBothWidths` | passed | 3.551 |
| `juzTwentyFourFinalAddendumTargetsAndCardsAtBothWidths` | passed | 1.065 |
| `paraTwentyFourIndependentReverseTargetsAtBothWidthsAndLayouts` | passed | 18.907 |
| `paraTwentyFourIndividualMeaningsAndNotesAtBothWidths` | passed | 1.3 |
| `paraTwentyFourReviewedLiteralSelectionsAtBothWidths` | passed | 3.439 |
| `juzTwentyThreeAndFourReviewedLiteralTargetsStayExactAtBothWidths` | passed | 10.575 |

## Reproduction and evidence

Use the unchanged `docs/easy-hindi-reviews/native-reader/prepare.py` to prepare the production-view harness, then invoke the ten explicit Maven argument batches recorded in `native-execution.json`. The checkout, prepared harness and verified Android SDK directory are the three environment-specific paths. The focused local runner checked exact method inventories from Surefire XML, rejected failures/errors/skips/reruns, and compared inputs before and after execution.

`native-execution.json` contains every method result, all batch logs, exact reproducible Maven arguments and the complete before/after SHA256 input maps. It additionally records all fixture-transition files consumed by the overlays.

This focused receipt covers 32 of the 237 preserved/added methods. The unchanged `run_all.py` still discovers and requires the complete 237-method suite in CI, with no method removal, skip or weakening. A full-suite CI success must be reported separately; it is not inferred from these 32 focused successes.

The preceding publication `881a5a514b0d6b1ee6ead627b6d4400fdb370535` passed its complete 228-method CI suite and offline/Android jobs in [run 48209026915](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/48209026915). That result remains evidence for that earlier revision; the 237-method dd3 integration later passed [run48219058656](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/48219058656). The final247-method ff57365 integration is validated separately.
