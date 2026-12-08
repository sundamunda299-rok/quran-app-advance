# Para 27 reader engineering review

## Canonical scope and runtime

The app's Tanzil para table defines Para 27 as **51:31–57:29**: 399 ayahs,
2,528 Arabic body words and the 24 separately identified Bismillah words at
the starts of Surahs 52–57. The canonical count comes from the complete
Arabic stream, not the number of Hindi source rows or review fixtures.

The retained native harness runs production `QuranText`,
`LinkedAyahTranslation`, `ReadingAlignment`, `EasyHindiStore` and the packaged
Amiri Quran font under Robolectric 4.16.1, **Android API 35 with native text
and graphics**. Both Android's reported SDK level and Robolectric's level
must equal 35. The requested 360 px and 510 px reader widths are real layout
constraints within this simulation. This is not a physical-device run.

## Gaps found and strengthened assertions

The existing Para 27/28 method already traversed every Arabic word and every
meaningful Hindi segment at both widths. It also tested every Hindi lexical
run separately in collapsed and expanded clause layouts. The new review
retains that method and every previous native method.

Para 27 was absent from several stricter checks that had been added for
other recent reviews. Its traversal now also requires:

- Each Arabic body link has exactly one Arabic word. Legitimately shared
  Hindi grammar is represented by explicit owners, not a grouped Arabic link.
- Every Arabic word is tapped from a clear state and, when another word is
  present, after selecting a different word and expanding its reading clause.
  The selected word identity and the exact painted Hindi spans must match
  after each physical gesture.
- The Arabic underline contains only that word, including identical-looking
  repeated words with different identities.
- Every word keeps the complete explanation of its own reading clause
  visible, alongside its own base/context meanings and teacher note.
- Independently authored Para 27 reverse fixtures must produce one Arabic
  underline and a details selection containing that exact word alone.

These additions strengthen existing expectations. They do not make a test
pass by deriving a changed linguistic answer from the production owner
arrays. The complete traversal verifies execution consistency; the authored
literal, reverse and note fixtures separately verify the intended answer.

Four new methods load the two reviewers' separately authored fixture files:
exact forward highlights, exact reverse targets, base/context/teacher-note
cards, and complete clause boundaries with visible word/sentence notes.
The note method performs 12 physical gesture checks per case: Arabic tap,
Hindi tap and Hindi hold, each in two layouts at both widths. It requires
the exact expected word, a singleton underline, and both independently
authored note excerpts. Complete word and clause lessons remain visible;
identical complete lessons appear once. Short excerpts can legitimately
occur in both lessons, and authored surrounding whitespace is trimmed as in
the production reader. The 194 inherited methods remain; the final
suite contains 198 methods.

## Existing gestures and retained safeguards

The Hindi traversal checks every Unicode letter/mark/number run, including
short case markers inside a segment. Each tap must produce a fresh callback;
an old selection cannot satisfy the assertion. The selected Arabic identity,
Arabic underline, Hindi painted fragments, visible context meaning and
teacher note must all agree. Unreviewed unlinked Hindi is rejected.

Independent reverse fixtures exercise both taps and long presses in both
clause layouts at both widths. Only long presses may pin the selection.
Separate opening-Bismillah tests retain all four Arabic identities and the
reviewed shared Hindi grammar. Existing boundary tests retain 51:30/51:31
and 57:29/58:1, so the adjacent paras remain within their accepted reader
behavior.

## Execution provenance

The four new native methods were first executed against the immutable
pre-review `34142914ab2f95f38af8b7becf1dd761d3ae3e87` Hindi assets, using
the final independently authored fixtures. All four failed for actual
semantic assertions, with **zero setup errors and zero skipped tests**:

| New gate | First demonstrated baseline defect |
| --- | --- |
| Word meanings | 51:51 W1 had the broader `और नहीं या और मत` base instead of the reviewed prohibitive `और मत`. |
| Exact forward highlights | 51:40 W3 omitted Hindi meaning characters required by its independently authored selection. |
| Visible clause notes | 51:33 did not expose the required sentence explanation. |
| Exact reverse targets | At 52:42, the Hindi target for W3 selected W2. |

The [regression receipt](baseline-regression-evidence.json) authenticates the
fixture and Java hashes and preserves each assertion message. The
[complete Maven log](baseline-regression.log) records the executed failures.
These expected failures demonstrate that the new cases detect the original
defects; they are separate from the required passing final-input suite.

Execution outcomes are recorded after the final content rebuild and in the
commit-bound CI checks. Compiling the harness or bootstrapping dependencies
is not evidence that the full reader suite passed.

The complete suite runner discovers every `@Test` method and runs bounded
fresh-JVM batches. Its receipts reject missing, extra, duplicated, skipped,
failed or errored methods and compare all executed input hashes before and
after the run. Local parallel orchestration uses the same discovery,
batching, hash and Surefire-report functions; separate worker directories
prevent generated reports from overwriting one another.

The pinned API 35 instrumented runtime used locally is the same version and
SHA-512 as the workflow. Temporary proxy configuration and downloaded build
dependencies stay outside the repository. No test gate, Android SDK check,
linguistic assertion or packaging gate is disabled.
