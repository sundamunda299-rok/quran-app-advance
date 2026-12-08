# Para 29: complete Arabic, Hindi and reader review

Review date: **2026-12-08**. Baseline: `da72868e700a417f613155590fb3a2441bf17ccb`.
Hindi edition: **1.3.60**. The concurrently merged Para 22 update at `f977b4f`, Para 30 update at `f13af50` and Para 18 update at `ff72bb1` are retained in the final integration; the Para 29 reading baseline and accepted source rows remain unchanged.

## Scope and actual reading

The review covers **67:1 through 77:50: 431 ayahs, 2,661 canonical Arabic body words and 44 prefatory Bismillah words**. The previous combined Para 29/30 review is retained. This is a new reading of Para 29 on the current repository baseline, with further corrections and independent regression expectations.

Two reviewers read disjoint sections in bounded, displayed batches: reviewer A read 67–71 (206 ayahs, 1,334 body words); reviewer B read 72–77 (225 ayahs, 1,327 body words). They inspected the Arabic, complete Hindi, effective base/context meanings, word notes, primary/shared owners and clause boundaries. Repeated identical explanatory boilerplate was reused only after its content had been read. The lead separately read the Arabic/Hindi word mapping across the whole para and cross-reviewed every changed row. Reviewer B and the lead checked the shared opening layer; all 11 occurrences retain the same four-word mapping.

The reading records identify each accepted authored row and record retain/change decisions. Their hashes bind the reviewed content; a hash, validator or generated fixture is **not** evidence that semantic reading occurred. The literal test expectations were written from the readings and then checked against the implementation.

**38 authored rows change.** Thirteen complete Hindi paragraphs change, including punctuation; five of those have substantive wording or agreement changes. Other changes repair ownership, card wording or explanatory notes. Surah 67 was read and retained. The canonical Arabic and the archived comparison translations are unchanged.

## Corrections and their purpose

| References | Correction |
| --- | --- |
| 68:10–14 | Explain the selected causal connection from 68:14 back to the prohibition in 68:10; close the intervening description with a dash. Retain the alternate tafsir connection in the note. |
| 69:34 | `उभारता` belongs to `يَحُضُّ`; `था` continues `كَانَ` at **69:33, word 2**. The auxiliary uses that exact previous-ayah identity. |
| 70:8–10 | Keep the description of the Day connected through the following clauses and explain its continuation. |
| 70:40 | The oath card explains the emphatic construction and includes the oath sense of `فَلَا`; it does not introduce a negation of the oath. |
| 71:1–4 | Mark the direct command and the following explanation of the warning with coherent quotation, colon and word notes. |
| 72:11, 72:14 | Share only `हम` in `हममें` with `وَأَنَّا`. Leave `में` with the local `مِنَّا` word. |
| 72:19 | Restore the plural subject: **वे उनके गिर्द भीड़ बन जाने के क़रीब थे**. Share `वे` between the two plural verbs while retaining separate becoming/proximity phrases. |
| 72:23 | `إِلَّا` selects **मगर**. The supplied explanation **मेरे ज़िम्मे है** has no separate Arabic word; a visible clause note explains this and the phrase cannot select a neighboring word. |
| 74:16, 74:18; 76:2–4, 76:10, 76:23, 76:28; 77:32, 77:44 | Include the displayed shared pronoun in the appropriate Arabic verb selection. Do not attach the adjacent **बेशक** to those verbs. |
| 74:31 | Split **जिनके** precisely: the relative word selects **जिन**, while **के** belongs to the possessive relationship in **their hearts**. |
| 75:3 | `أَلَّن` means **कि हरगिज़ नहीं**; its base card no longer borrows an action from the following verb. |
| 73:13–14; 75:14–15; 75:26–30 | Correct punctuation and notes where the list, concession or time clause continues into later ayahs. Preserve the actual question inside the death scene. |
| 76:4 | Correct plural agreement to **तैयार कर रखी हैं**. |
| 76:14–16 | Use natural wording for the low/near shade and clarify the cups as **चाँदी के शीशे जैसे साफ़ प्याले**. The base cards preserve the literal sense and the notes explain the tafsir basis. |
| 77:42 | `में` continues `فِي` at **77:41, word 3**. It no longer belongs to the current **और फलों** noun. |
| Reader explanation panel; 23 changed-clause rows | A nonempty word note previously hid a distinct clause explanation. The panel now displays the word, group and clause explanations together, removing exact or contained duplication. For example, 70:9 now exposes its connection to 70:8–10. Word selection, context/base prefixes and pin behavior are preserved. |

The supplied predicate in 72:23 is the only reviewed lexical neutral phrase in this para. Assigning it to `إِلَّا` would incorrectly teach that “except/but” means “is my responsibility.” It is therefore an explicit, tested explanation, not an unnoticed missing link. Every other displayed lexical segment has a local owner or one of the two exact, reviewed previous-ayah owners.

## Source comparison

The archived Tanzil Arabic and attributed Hindi, Urdu and English translations were retained as comparison sources. The complete reading covered the Arabic and the app's Hindi words, cards and clauses; focused grammatical and interpretive questions were checked against primary analyses:

- [Al-Baghawi on the connection of 68:14](https://quran.com/ar/al-qalam/15/tafsirs/ar-tafsir-al-baghawi).
- [Quranic Arabic Corpus morphology for 72:19](https://corpus.quran.com/wordbyword.jsp?chapter=72&verse=19).
- [Quranic Arabic Corpus analysis of 72:23](https://corpus.quran.com/treebank.jsp?chapter=72&verse=23) and [Ibn Kathir on its exception](https://quran.com/ar/72%3A23/tafsirs/en-tafisr-ibn-kathir).
- [Ibn Kathir on 76:13–22](https://quran.com/al-insan/16/tafsirs/en-tafisr-ibn-kathir), including the near shade, silver and glasslike transparency.
- [77:41–42 in context](https://quran.com/al-mursalat/42).

Interpretive alternatives are distinguished from grammatical errors. The notes explain the selected reading where a classical alternative exists. This is an AI source comparison and editorial review, not certification by a human scholar.

## Independent regression expectations

| Fixture | Count | What it checks |
| --- | ---: | --- |
| `literal-cases.json` | 95 | The complete selected Hindi character set, including disjoint/shared pieces and excluding neighboring content. |
| `reverse-cases.json` | 109 | The primary Arabic identity selected by the indicated Hindi word or subword. |
| `note-cases.json` | 35 | Exact base/context card wording and a required explanatory note phrase. |
| `continuation-cases.json` | 2 | The exact earlier Arabic owner for **था** and **में**. |
| `neutral-cases.json` | 1 | The explained supplied predicate cannot select or replace an Arabic neighbor. |
| `clause-cases.json` | 18 | The corrected punctuation, clause boundary and continuing sentence explanations. |
| `clause-note-cases.json` | 23 | Actual visible word and clause explanations together after selection in both directions and at both widths. |

The aggregate fixtures preserve the separate reviewers' authored expectations. The old Para 29/30 regression set remains active, with changed expectations reconciled to the corrected content. After retaining the concurrent Para 30 additions, that combined set contains **2,914 literal, 3,062 reverse and 2,247 card cases**. No historical case is removed to make the new content pass.

## Reader and release verification

The production-reader harness uses **Android API 35 through Robolectric 4.16.1 with native graphics and actual `MotionEvent` dispatch**, at **360 px and 510 px**. It is an Android simulation, not a physical-device or emulator-AVD claim.

The exhaustive Para 29 traversal covers all body and opening words, both an initially clear selection and selection of another word, plus Hindi touches in collapsed and expanded clause layouts. It asserts single-word Arabic link cardinality. The independent cases separately verify exact complete highlights, Hindi reverse owners, word cards, earlier-ayah continuations, neutral tap/hold behavior and visible clause explanations. The five new test methods extend the retained native suite to **185 methods in 49 isolated batches**: all 180 incoming methods, the four initial Para 29 additions and the dedicated clause-note visibility test. Earlier review revisions contained 173, 178 and 179 methods before the successive upstream integrations and display regression test.

The release gate requires the complete Hindi validator and data tests, all retained review checks, the full native reader suite, core checks, debug/release APK builds, debug/release lint and the release app bundle on the final PR revision. `.github/workflows/verify-offline-content.yml` records the run and publishes the native receipts, inputs, logs and XML. Local focused runs are diagnostic evidence; they do not substitute for the complete CI gate.

The publication successor preserves immutable earlier reading scopes and run receipts. The initial Para 29 transition kept all 169 previous native test bodies intact and added four named methods. The explicit integration with Para 22 also preserves its five new methods and authenticated strengthened Para 22 traversal. The subsequent Para 30 integration retains its stronger single-word and alternate-selection traversal conditions and all its updated meanings and fixtures. The display successor retained all 178 previously accepted method bodies and added the named clause-note test, giving 179 methods. The subsequent Para 18 integration preserves all 180 incoming test bodies and all five Para 29 additions, giving 185 methods. Its single inherited correction to the 23:83 literal expectation is retained exactly from accepted main. Both reviews require visible clause explanations; the combined app retains the exact Para 29 implementation with the stronger contained-note deduplication. The guards authenticate the production display change and its independent fixtures. Mutation tests reject a wrong predecessor, altered retained body and unrecognized extra method. Historical receipts continue to describe their original runs; no old receipt is relabeled as a run of the combined revision.
