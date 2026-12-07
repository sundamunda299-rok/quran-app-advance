# Independent review of root's An-Nisa changes

Reviewed actual `/tmp/quran6-audit/source-vault/easy-hindi/surah-004.json` against base `3a61b4c`, using indexed canonical Arabic and old/new paragraphs, changed links/spans and lessons. Read every changed ayah in 4:148–176, including the late 4:152 suffix restoration. This was a second semantic/ownership review; it did not run the Android tests or edit root-owned source.

## Findings sent to root

1. **4:148 مِنَ does not mean direct-object को.** Recommended main Hindi `अल्लाह बुरी बातें खुलेआम कहना पसंद नहीं करता...`, with honest many-to-one group 6–7 for बातें and individual member lessons. Root accepted this and moved the short को routing regression to 4:149.
2. **Shared prepositions in coordinated phrases.** Flagged 4:171 where بِاللَّهِ should also own the final पर in `अल्लाह और उसके रसूलों पर`. Root agreed and identified the same repair in 4:152,4:162 and the shared का in 4:150.
3. **4:159 word10 / 4:162 word21 singleton glosses.** Custom contextual text was corrected, but raw source link glosses still included the separate Qiyamah/afterlife word. Runtime singleton gloss uses the link field, so these need the corresponding direct link correction.
4. **4:163 repeated की ओर.** The second occurrence inside the prophets' span follows the same explicit إِلَى word6. Recommended giving that second की ओर to word6 separately instead of presenting it as part of وَالنَّبِيِّين word8.
5. **Stale source notes.** Raw link notes at 4:148w14,4:155w1,4:158w8,4:165w15,4:170w23,4:171w33 still referred to deleted supplied conjunctions, यही, or the removed inferred result. The new custom notes win at runtime, but source-level cleanup is appropriate.

## Specific requested judgments

- **4:155:** Explicit causal ellipsis plus the detailed continuation/alternative-result note is more faithful than attaching a supplied first-person punishment verb to فَبِمَا. The causal sequence through 4:156–157 is clearly noted; the parallel 4:160 result connection is identified as interpretation, not quoted Arabic.
- **4:159:** Separate مِنْ and people/book words, with the universal हर एक shared by the negation/exception pair, is defensible. The death-pronoun interpretation is disclosed with the other well-known reading.
- **4:171:** Quoted `तीन` and one complete `अल्लाह एक ही ख़ुदा है` clause preserve the Arabic without invented standalone subjects. The statement's surrounding explanation is available in notes.
- **4:152:** Sharing लोगों को with the attached object pronoun in يُؤْتِيهِمْ correctly restores the object contribution.

No further substantive translation or alignment defect was found in the changed root rows after this reading beyond the listed actionable items. Acceptance does not certify every possible interpretation or device behavior; root owns final integration, test results and merge.


# Independent review of the proposed Al-Maida 5:41–81 changes

Date: 2026-12-07. Reviewer: the separate reviewer responsible for 5:1–40. Base compared: `3a61b4c8d802d2fc51a593775993b29095ec9da1`.

I read all 30 proposed changed ayah objects from `/tmp/juz6-maida-second-patch.json` against their base objects and indexed canonical Arabic. The review included revised full Hindi, changed source link glosses, new/reassigned Hindi spans, revised clause notes and every newly added/changed individual word lesson. The comparison was displayed in 41–50, 51–60, 61–70 and 71–81 batches. This was an independent review of the latest changes, not a claim that I re-audited all unchanged words in the second reviewer's entire 41-ayah scope.

Reviewed changed refs: 5:41, 5:42, 5:43, 5:44, 5:46, 5:48, 5:49, 5:51, 5:52, 5:53, 5:54, 5:56, 5:57, 5:59, 5:60, 5:61, 5:62, 5:63, 5:68, 5:69, 5:70, 5:71, 5:72, 5:73, 5:75, 5:76, 5:77, 5:78, 5:79, 5:80.

## Assessment

The revised questions and direct constructions retain the intended subjects and actions. The separate imperative/caution connector in 5:49 preserves the understood preventive sense, and the note keeps the positive Arabic verb distinct from the whole Hindi negative warning. The split time/auxiliary constructions distinguish subjects, verbs and completed actions. The six separate words in 5:73 correctly preserve negation, emphatic indefiniteness, exception, two separate deity nouns and the single/one adjective. The children/name splits preserve the proper referent and make reverse selection more precise. The revised 5:79 adjective/action split avoids teaching the action verb as if it intrinsically meant badness.

No new substantive subject, negation, condition or ownership error was found in those proposed repairs.

## One contextual-lesson clarification recommended

At 5:46 words 9/10 and 20/21, and 5:48 words 7/8, the literal base meanings of the idiom components (`बीच` and `उसके दोनों हाथ`) are appropriate, but the proposed contextMeaning repeats the literal body-part wording. The accompanying teacherNote correctly says that the idiom means preceding/already present scripture. I recommended that the context field itself also state the idiomatic role, for example `मुहावरे में पहले से मौजूद`, while preserving the literal base meanings and complete group meaning. This would prevent the short contextual lesson from appearing to translate the actual passage as physical hands. The root accepted this correction and selected the exact context string `पहले से मौजूद होने के मुहावरे में` for all six records. Literal bases and explanatory notes remain. The author is updating temporary patch/fixture artifacts to match; the root owns source integration.

No shared repository source files were changed by this independent review. Native simulation, lint and build are not claimed by this review.


## Integration disposition

All actionable findings above were applied to the editable source and regenerated assets. The six 5:46/5:48 idiom contexts use `पहले से मौजूद होने के मुहावरे में`. Source glosses as well as the explicit lessons were corrected, and stale removed-word notes were updated. The 4:148 narrow-target routing regression was moved to the actual 4:149 `को`; every current 4:148 word remains covered by the full traversal and new literal tests.

## Final historical-verifier review

A separate reviewer checked the fresh Para 6 reverse archive against the actual starting commit and final files. Every archived before-object and baseline whole-file hash matches `3a61b4c8d802d2fc51a593775993b29095ec9da1`; every after-row hash and current whole-file hash matches the integrated edition. The recorded logical differences are exactly 81 source rows, 78 expanded rows and 81 runtime rows, all inside Juz 6. The archive hash matches the pinned verifier constant.

The restore step first authenticates each complete current file, then authenticates every changed row, then reconstructs the exact baseline bytes before the original historical checks run. Historical reading receipts, coverage and earlier pin constants are unchanged. The new rows receive no historical reading credit. This was an independent code/data review; execution of the positive and corruption tests is recorded separately in `verification.json`.
