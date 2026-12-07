# Para 5: fresh word-by-word Hindi and reader review

Date: **7 December 2026**. Baseline: **`3a61b4c8d802d2fc51a593775993b29095ec9da1`**.
Scope: **Surah An-Nisa 4:24–147 — 124 ayahs, 2,579 canonical Arabic body words, no opening Bismillah**.
Hindi edition: **1.3.39**.

This review found and corrected inaccurate Hindi ownership, over-broad phrase selections, stale popup contexts and several literal/context explanations. The final source changes **69 ayahs** within Para 5. Two full Hindi paragraphs, 4:49 and 4:77, expand **उन्हें** to **उन लोगों को**, giving the directional relation a separate, readable **को**. Other full paragraphs and all summaries retain their wording.

## Execution results and merge gate

The complete [local verification report](verification.md) and [machine-readable receipt](verification.json) retain exact commands, outcomes, logs, input identities and artifact hashes.

| Local gate | Observed result |
|---|---|
| Full Hindi content validation | PASS: 6,229 authored ayahs plus seven Fatiha ayahs |
| Hindi validator tests | PASS: 89 tests |
| Offline corpus/gloss/core checks | PASS: seven gloss tests, 163 core checks and all 31,180 reference translation texts |
| Retained Para 1–2 and Para 6–7 checks | PASS, including exact protected-scope identity |
| Hadith data and production host/runtime checks | PASS |
| Complete initial API 35 reader run | 137 executed; 136 passed, one obsolete retained 4:77 expectation failed |
| Corrected retained reader method | PASS: all 71 meaning/note cases; one method, zero failures/errors/skips |
| Core Lint | PASS: zero issues |
| App Debug and Release Lint | PASS: zero errors and45 pre-existing warnings in each variant |
| Debug APK, unsigned Release APK, Release AAB | PASS |
| Embedded Hindi asset identity | PASS: both Surah4 data and manifest match the frozen bytes in all three artifacts |

The initial full run's only failure was an old fixture still expecting **उन्हें … जिन** after the independently reviewed repair to **उन लोगों … जिन**. Its old generic-note expectation was reconciled to the already reviewed specific note as well. The complete retained method then passed; all cases were preserved. The initial full XML and both targeted attempts remain in the report. All five new fixture methods and both complete Para5 traversals passed in the initial full run.

**A clean complete 137-test run on the exact final GitHub commit is required before merge.** The local receipt deliberately does not claim a second full local137/0 run. The GitHub workflow performs that final full run together with its independent offline/build gates; its result must be checked against the PR head before merging.

The existing app lint warnings are38 `DrawAllocation`, three `ViewConstructor`, two `UsableSpace`, one `InlinedApi` and one `DataExtractionRules` per variant. Their source identities and unchanged lint severities are recorded in the verification report.

## Reading coverage

The root reviewer read the entire para continuously. Two additional reviewers independently read disjoint halves, completing a second full reading of the para. Each reading included the actual Arabic words, each generated base/context meaning and teacher note, the full Hindi and summary, every source clause note, clause boundaries, every primary/shared Hindi owner and the retained multiword expressions. Display scripts formatted the records; they did not decide meanings or produce semantic approvals. Truncated displays were reopened before being counted.

| Reviewer scope | Ayahs | Arabic words | Record |
|---|---:|---:|---|
| Root, 4:24–147 | 124 | 2,579 | [Root reading](root-reading.md) |
| Independent first half, 4:24–85 | 62 | 1,278 | [First-half reading](first-half-reading.md) |
| Independent second half, 4:86–147 | 62 | 1,301 | [Second-half reading](second-half-reading.md) |

After application and regeneration, the two reviewers freshly reread **all 69 changed ayahs, covering 1,671 Arabic words**: 32 ayahs/788 words in the first half and 37 ayahs/883 words in the second. The root also reread the final three resumption ayahs, including all 54 words and their notes/owners. The ledgers distinguish initial proposals, later findings, rejected candidates and completed readbacks.

## Main corrections

| Example | Corrected behavior |
|---|---|
| 4:25, 4:58, 4:88, 4:115, 4:127, 4:129 | Nominalizing particles share only the governed Hindi verb form, such as **करना**, **करो**, **लाना** or **हो जाने**. They no longer select the neighboring lexical noun or entire action phrase. |
| 4:43 | Repeated prayer/approach text now refers to the original prayer and approach words. **وَلَا** no longer owns a large phrase containing those repeated meanings. The travel-condition **हो** returns to **كُنتُمْ** rather than the preposition. |
| 4:44,49,51,60,77 | Seeing, the relative people-reference and directional **को** have separate owners. Popups no longer retain an obsolete **को** or fused **उन्हें**. |
| 4:32,33,36,85 | **हर** and **चीज़**, neighbor and description, companion and proximity are separated where the Hindi has distinct units. |
| 4:89,94,95,100,109,131,136,141 | Hindi case/genitive fragments follow their actual relationship: **अल्लाह की**, **दुनिया की**, **क़यामत के**, **आख़िरत के**, and **अल्लाह को … वही**. |
| 4:92 | Exception, nominalizer and family waiver are separate; the later conditional, negative and ability/means phrase are separate. Supplied **कि** is no longer falsely attributed to **بَيْنَكُمْ**. |
| 4:103,104,112,114,124,128,135 | Shared posture, repeated suffering, coordinated case markers and subjects are limited to the exact shared fragment. Neighboring nouns, conjunctions and predicates are excluded. |
| 4:116,136 | The cognate noun shares **भटक गया**, excluding the finite verb's subject **वह**. |
| 4:117,118,140 | Indefinite **एक/किसी** belongs to its noun rather than the neighboring adjective. |
| 4:142 | **قَلِيلًا** owns **बहुत थोड़ा**; the exception/negative construction shares only **ही**. Quantity and restriction no longer select each other. |
| 4:45,70,79,81,132 | **كَفَىٰ بِاللَّهِ** cards explain the sufficiency construction; generic “अल्लाह पर या अल्लाह से” no longer misstates this context. |
| 4:90,133,136,143,146 | Literal meanings and the actual contextual Hindi are distinguished for constricted hearts, ability, the last day, the two wavering sides, denial and holding fast. A stale note quoting absent Hindi wording was corrected. |

### Clauses and supported interpretations

The opening of 4:24 explicitly continues 4:23's prohibition. Notes identify 4:37–38's continuation of 4:36,4:98's exception to 4:97, the continuing descriptions in 4:139/141/143 and 4:146's exception to 4:145. The first two source clauses of 4:43 are joined so repeated Hindi can genuinely refer to earlier Arabic owners; refinement retains the supported boundaries.

Existing supported interpretive qualifications were preserved, including marriage/guardianship context, the prayer/impurity expressions, and the alternative reading of “few” in 4:46. The final reread caught and restored that existing alternative-reading sentence after an earlier note edit had omitted it.

Not every Arabic construction has separately divisible Hindi words. Documented groups remain where splitting would teach a false correspondence: for example 4:101's partitive/nominalized shortened-prayer phrase,4:144's **देना**, and 4:87's temporal **إِلَىٰ يَوْمِ** relationship. Each member's own base meaning remains available. An initial 4:87 proposal assigning **के** to **إِلَىٰ** was rejected; **क़यामत के** now belongs to its noun, while the inseparable temporal realization stays documented.

## Every unlinked fragment was considered

The [neutral-span reading](neutral-reading.md) and [independent neutral fixtures](neutral-cases.json) account for every final source fragment with no Arabic word owner.

Four formerly unlinked occurrences of **सब** are now connected to both explicit **مَا/وَمَا** relative phrases:4:126,4:131 twice, and 4:132. The first relative is the reverse primary owner and the second is a shared owner. Literal bases remain **जो कुछ / और जो कुछ**; notes explain the Hindi resumption without inventing an Arabic **كُلّ**.

The remaining **37 fragments comprise 34 lexical additions, one punctuation fragment and two layout spaces**. Examples include a Hindi **और** between bare Arabic descriptions, a supplied **कि**, the prohibition continued from the previous ayah, and 4:127's two supplied **हुक्म है** phrases. Each has an explicit reason and note assessment. They are not assigned to a neighboring word with a different meaning. The native tests check their real tap/hold behavior and verify that they do not cause an unrelated Arabic selection.

## Independent regression expectations

| Fixture | Cases | Purpose |
|---|---:|---|
| [Literal selections](literal-cases.json) | 204 | Exact Arabic-to-Hindi selected fragments, including all genuine aliases. |
| [Reverse owners](reverse-cases.json) | 200 | Separately specified Hindi-to-Arabic primary owners. |
| [Visible cards and notes](note-cases.json) | 99 | Actual popup base, context and explanatory-note checks. |
| [Additional lexical bases](base-cases.json) | 14 | Distinct member meanings of retained groups and additional nouns. |
| [Neutral fragments](neutral-cases.json) | 37 | Every retained unowned source fragment, with independent anchors and reasons. |

These expectations were authored from the reading, not copied from the implementation's output. The whole-para traversal separately checks the rendering contract for every Arabic word and linked Hindi target. Para 5 now exercises every Arabic identity both from a clear reader and with a different word already selected. Reverse fixtures exercise each lexical token with fresh taps and holds, at **360 px and 510 px**, in collapsed and expanded layouts. Neutral fixtures include precise offsets for the two standalone spaces.

Five selected new expectations were also run against the baseline assets and failed as expected, demonstrating the original defects. Their actual observed failures, including the fact that execution stopped at the first failing width, are recorded in [baseline-negative-controls.json](baseline-negative-controls.json) and the retained test logs. Earlier positive first-half runs are historical evidence; final whole-suite receipts determine the final result.

The complete traversal accounts for **5,435 linked Hindi lexical runs** per width and checks each again with expanded clauses. The 34 lexical neutral fragments contain39 lexical runs; punctuation and layout spaces are recorded separately.

An [independent code review](independent-code-review.md) confirmed that all132 previous native test methods and all retained fixture cases remain. Five new methods bring the suite to137. The reviewer also independently reconstructed the three shared Surah4 files from the pinned receipt and matched the original baseline byte for byte.

The [native harness](../native-reader/README.md) uses production reader classes with API 35 native graphics under Robolectric. This is Android simulation, not a physical-device or AVD test. The [CI workflow](../../../.github/workflows/verify-offline-content.yml) runs the complete `ReaderHitTest` suite and the offline content/build checks. Its path filters now also cover future edits to this review's fixtures.

## Scope and integrity

Canonical Arabic and the archived original translations are unchanged. Source/runtime ayahs outside 4:24–147 are checked for equality against the baseline. The Hindi edition is incremented to 1.3.39, and the manifest retains the preceding Para 7 audit when recording this review.

Earlier Para 5 expectations that explicitly encoded superseded ownership were updated to the newly reviewed meaning while retaining their cases. The historical Para 6–7 checker keeps its existing evidence pins: a strict receipt reconstructs only the exact reviewed Para 5 changes in the shared Surah 4 files. It does not waive checking for the rest of the surah.

## Reference use and limits

The input was the repository's canonical Tanzil Arabic stream, authored Hindi source and generated cards. The two ledgers list the specific archived Omari Hindi, Jalandhari Urdu and Saheeh English full translations actually cross-read, as well as the complete word-gloss reading. Targeted primary grammar checks included the Quranic Arabic Corpus pages for [4:58](https://corpus.quran.com/wordbyword.jsp?chapter=4&verse=58), [4:78–79](https://corpus.quran.com/wordbyword.jsp?chapter=4&verse=79), [4:87](https://corpus.quran.com/wordbyword.jsp?chapter=4&verse=87), [4:115](https://corpus.quran.com/treebank.jsp?chapter=4&token=11&verse=115) and [4:135](https://corpus.quran.com/wordbyword.jsp?chapter=4&verse=135).

Grammar tags support the distinctions; exact Hindi realization and ownership are editorial decisions made from the complete sentence. Passing software tests verifies the specified data and interaction behavior. This record describes an AI editorial review and source comparison, not external human scholarly certification.
