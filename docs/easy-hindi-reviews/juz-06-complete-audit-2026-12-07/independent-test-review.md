# Independent read-only review of the Juz 6 test changes

Date: 2026-12-07. Repository: `/tmp/quran6-audit`. Comparison baseline: `3a61b4c8d802d2fc51a593775993b29095ec9da1`.

Scope: the current `ReaderHitTest.java` diff, the live historical fixture changes, the new Juz 6 fixture files, logical source/generated verse deltas, and the new report arithmetic. This is a code/data review, not a claim that this reviewer executed the Android suite or build. The test owner was running those separately. No production/source/test files were edited during this review.

## Conclusion

No test-weakening blocker found. The added checks materially strengthen Juz 6 coverage at both requested widths, and the historical expectations are reconciled to reviewed wording without deleting cases or using blanket skips. The complete traversal tests consistency of real assets with rendered behavior; the additional hand-authored literal and reverse fixtures provide independent semantic expectations for reviewed corrections. These are complementary forms of evidence and should not be described as interchangeable.

## Checks that actually run

- The class retains Android API 35 Robolectric native text/graphics, the bundled Arabic font, measured 360 px and 510 px layouts, and real `MotionEvent` input.
- The full Juz 6 entry points retain the exact range 4:148 through 5:81 and hard assertions of 110 ayahs, 2,503 body words and four opening words.
- Both collapsed and expanded Hindi traversals now fail on any unlinked lexical text. Every surviving lexical run receives a tap, with a fresh callback assertion, exact primary Arabic identity, selected Hindi spans, Arabic underline, and visible lesson assertions.
- Every Arabic target is tested from a clear selection and again with another Arabic word already selected and its clause expanded. Every Arabic owner must have visible Hindi meaning characters, a nonempty base/context meaning and a learning note.
- Every retained phrase member must have its own base/context/note fields. The Arabic tap must underline the individual member when its own lesson exists.
- New literal tests take expected text/anchors from fixtures, require unique anchors, and compare the exact set of selected Hindi letter/mark/digit positions. They do not derive expected meaning characters from production span ownership.
- Explicit reverse tests take the expected Arabic position directly from the independent fixture. They exercise tap and hold in both layouts at both widths. They assert one fresh callback, exact identity, correct tap/hold flag and pinning, and visible notes. Even where an expanded state is seeded with the expected word, the fresh callback assertion prevents a missing touch from passing by preserving the seeded selection.
- Base/context/note expectations remain exact independent strings. The popup is exercised through a real Arabic tap at both widths; separate base meanings must be visible where they differ from contextual meanings.

## Live fixture changes

Historical JSON lengths are unchanged:

| Fixture collection | Literal | Neutral | Notes | Reverse |
| --- | ---: | ---: | ---: | ---: |
| Juz 05–10 rereview | 145 | 8 | 45 | 218 |
| Juz 06–07 fixes | 27 | — | 71 | 21 |
| Juz 06 focused audit | 118 | — | — | — |

All logically changed historical rows belong to Juz 6. Large line diffs in some JSON files are formatting changes; they do not represent removed cases. Reviewed changed assertions include the new 5:60 relative wording, exact 5:68 preposition/subject ownership, neighboring-word removal from 4:159 and 5:13 word contexts, and five precise 5:73 assertion-word expectations in place of older broad selections. Repeated `ख़ुदा` targets have distinct literal contexts.

All eight old neutral examples had their unsupported lexical wording removed by the content review. The original anchors remain in the fixtures, with independently specified replacement anchors. The new branch asserts the old wording absent and the replacement present, and restricts this migration to Juz 6. The printed result accurately distinguishes zero remaining neutral gesture cases from eight wording replacements. Strict traversal tests all current lexical targets. These eight replacements must not be reported as eight newly executed neutral tap/hold cases.

The short `को` geometry regression has moved from the semantically incorrect 4:148 `مِنَ` mapping to the actual 4:149 rendering for word 8. It retains neighboring-word, whitespace, tap, hold, pinning and details checks at both widths/layouts. This preserves a valid current geometry regression. It is not evidence that the historical 4:148 bug was independently reproduced in the new location.

New fixture counts: 100 literal cases, 75 reverse cases, 42 base/context cases and 12 contextual-note cases. All are in Juz 6, and no exact duplicate rows were found.

## Independently recomputed scope and arithmetic

| Quantity | Verified value |
| --- | ---: |
| Reviewed ayahs | 110 |
| Canonical body words | 2,503 |
| Separate opening Arabic words | 4 |
| Changed editable source rows | 81 = 25 in surah 4 + 56 in surah 5 |
| Changed shipped runtime verse objects | 81 |
| Changed expanded data verse objects | 78 |
| Changed main Hindi paragraphs | 30 |
| Changed summaries | 1 |
| Changed expanded word base/context/note tuples | 270 |
| Retained phrase members with explicit lessons | 147 of 147 |
| Formerly unlinked lexical spans | 27 |
| Lexical runs within those former spans | 40 |
| Current unlinked lexical spans/runs | 0 / 0 |
| Current body Hindi lexical runs | 5,443 |
| Opening Hindi lexical runs | 12 |
| Traversal Hindi count | 5,455 |

The previous linked Hindi count was 5,434 = 5,422 body + 12 opening. The old body also had 40 unlinked runs, making 5,462 total body runs. The current body has 5,443 runs after natural wording changes, all linked. Thus the increase from 5,434 to 5,455 is not a count of newly added words. These are lexical runs within authored segments, not unique vocabulary entries. The full traversal taps each of them in both layouts at each width; the full traversal itself does not long-press every run.

The 270 word-card figure was independently verified by comparing `(baseMeaning, contextMeaning, teacherNote)` for every expanded canonical token. It is a count of distinct changed records, not a claim of 270 separate translation errors. Individual changed-field counts overlap: 203 base meanings, 230 contexts and 268 notes.

No source, expanded data or shipped runtime verse object outside 4:148–176 and 5:1–81 changed. The different expanded-data versus runtime counts are consistent with note-only source changes not being represented identically in the expanded schema. The tracked original Arabic and archived comparison translations are unchanged.

## Report review

The current new README's scope arithmetic, distinction between data consistency and independent fixtures, and API simulation limitation agree with the implementation. It correctly distinguishes Robolectric simulation from a physical device or booted emulator. One small documentation fix was sent to the parent: the bullet claiming 42 base/context and 12 note cases linked only to `note-cases.json`. The parent subsequently corrected the links to point separately to `base-cases.json` and `note-cases.json`. No outstanding documentation blocker remains from this review.

Final pass/fail receipts, aggregate test counts and CI status must come from the test owner's completed runs. This review does not preempt those results.


## Bounded native runner: independent review

After a single-JVM full run ended with exit 137, the test inventory reviewer added `native-reader/run_all.py`. A separate reviewer verified discovery of all 136 distinct methods, exactly once across 44 bounded batches, at most eight methods and one complete traversal per batch. The runner compares fresh Surefire XML with each selected batch and the full inventory, requires a successful Maven exit, and verifies unchanged inputs.

The review caught and resolved two actual runner risks before the final run: the pinned Surefire plugin does not honor the assumed report-directory user property, and recovered flaky failures could otherwise appear successful. Fresh standard reports are now moved after each batch; reruns are disabled and every flaky/rerun failure or error node is rejected.

The independent review exercised 18 mocked aggregate scenarios, with a passing control and 17 rejection cases, including missing, extra, duplicate, failed, errored, skipped and recovered-flaky methods, malformed/count-inconsistent XML, unexpected suites, stale reports, process exit 137 and input drift. These validate runner safeguards; they do not count as Android reader test methods. The complete actual Robolectric execution is recorded separately.

The runner safeguards are retained in `native-reader/test_run_all.py`: 21 passing tests comprise the 18 aggregate scenarios and three method-discovery/batching checks. The actual committed test file passed from outside the checkout, uses no Maven/Android/network dependency, and runs in CI before the full native suite.
