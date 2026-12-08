# Para 15: complete independent word rereview

Date: 2026-12-08. Hindi edition: 1.3.52.

This rereview covers **17:1–111 and 18:1–74: 185 ayahs, 2,684 body Arabic words and eight opening Bismillah word occurrences**. Two AI reviewers each read the entire range, including every Arabic word, the complete Hindi paragraph, individual base/context meanings, teacher notes and Hindi ownership. All 99 changed authored rows received a final correction reread. The remaining 86 rows preserve their reviewed baseline identities.

The initial reading baseline is `0fbb5720d13e34e6971e7b9830facc9f908377b1`. This is a new full rereview; the earlier Para 15 publication was not treated as sufficient proof of current correctness. Human scholarly certification and physical-device testing are not claimed.

## Findings and corrections

The changes affect 54 authored ayahs in Al-Isra and 45 in Al-Kahf. Many changes are individual word cards or explanatory notes; the number does not mean that 99 complete translations were replaced.

| Area | Examples and resulting behavior |
|---|---|
| Clear main Hindi | 17:6 expresses regained advantage once; 17:29 retains the possessive in “अपनी गर्दन”; 17:34 says reaching a mature age; 17:38 distinguishes the evil in the preceding matters from the good commands; 17:75 clarifies the consequence after death; 18:4 expresses the continuing purpose naturally; 18:8 restores the explicit emphasis. |
| Word boundaries | 17:39 gives “समझदारी” to हिकमत, rather than मिन; 17:66 gives the contextual “रोज़ी” to फ़ज़्ल, rather than the seeking verb; 18:6 gives “पर” to the prefixed preposition in बिहाज़ा. |
| Independent Arabic selections | All 11 former multiword groups, covering 22 Arabic words, were split. Each Arabic word now has its own identity and card. A shared Hindi expression can still belong to more than one individual Arabic word. |
| Minimal shared Hindi | Kinship and traveler expressions in 17:26, conditional syntax in 17:74, action/cognate nouns in 17:80, pronouns in 17:84 and 18:39, “को” in 17:92/104, and “के लिए” in 18:56 are shared only where their actual grammatical contribution requires it. |
| Base versus context | Negative particles remain negative in their literal cards even when a negative/exception construction is rendered with “सिर्फ़” or “ही”. Possessive suffixes, participles and emphasis are retained in individual meanings. |
| Idioms | The bird/deeds image in 17:13, the date-pit fiber in 17:71, turning the back in 17:46, hand-wringing in 18:42, support/arm in 18:51, tracing steps in 18:64 and encompassing knowledge in 18:68 are explained without treating every contextual phrase as a separate literal word. |
| Continued clauses | 17:74–75 remains counterfactual. The demand quotation in 17:90–93 stays open until the response. The conditions and alternatives in 18:39–41 and the continuing dialogue in 18:67–68 are documented. The Para boundary after 18:74 does not end the story. |

The delivery check found **46 stale single-word link glosses across 30 ayahs**. The reviewed expanded cards already had the intended context meanings, but the packaged runtime used the old gloss. Those source glosses were reconciled to their individually reviewed context meanings. Both reviewers read the complete reconciliation list. Reversing exactly the 46 copies reconstructs the entire previous 185-row source snapshot. No main Hindi, Arabic, selected ownership, base meaning or teacher note was changed by that reconciliation.

The new verifier compares **all 2,684 packaged word-card triplets**—base, context and note—with the reviewed expanded export and explicit source overrides. This prevents a correct review export from masking a stale card in the Android app.

## Honest treatment of supplied Hindi

A natural Hindi sentence sometimes supplies a verb or introduction that is implicit in the Arabic. A nonexistent local Arabic word is not manufactured to satisfy a link count.

Exactly five reviewed supplied regions remain neutral, with a visible explanation in the owning clause:

| Ayah | Supplied Hindi | Reason |
|---|---|---|
| 17:7 | हमने उन्हें भेजा | The sending verb is elided in this second-promise clause. The earlier sending in 17:5 describes the first event, so it is not presented as this second event's direct word. |
| 17:60 | याद करो, | The Arabic opens with “and when”; remembering is an explanatory introduction. |
| 17:87 | इस पैगाम का बना रहना | This completes the contrast with the condition in 17:86; it is not the literal meaning of “रहमत”. |
| 18:48 | उनसे कहा जाएगा, | The Arabic begins the quoted speech directly. “सचमुच” alone belongs to लक़द. |
| 18:60 | याद करो, | This is another explanatory introduction to “and when”. |

Native tests require taps/holds on these regions to preserve the current local selection without falsely selecting a neighboring Arabic word. Punctuation and whitespace are also neutral.

Eight other supplied fragments have explicit earlier-ayah owners:

| Current ayah | Hindi | Exact source word |
|---|---|---|
| 17:10 | यह भी बताता है | Q:17:9:W:8 |
| 17:51 | बन जाओ | Q:17:50:W:2 |
| 18:2 | उसने | Q:18:1:W:4 |
| 18:2 | इसे | Q:18:1:W:7 |
| 18:2 | उतारा है | Q:18:1:W:4 |
| 18:4 | यह किताब | Q:18:1:W:7 |
| 18:4 | उतारी है | Q:18:1:W:4 |
| 18:24 | यह कहने के | Q:18:23:W:2 |

The structural validator now accepts an existing word in any strictly earlier ayah of the same surah, which is needed for 18:4 → 18:1. It still rejects same/future ayahs, another surah, nonexistent coordinates, malformed IDs and nonlexical fragments. Eight new adversarial tests preserve the previous 91 Hindi tests. Exact semantic targets are independently enumerated in the review fixtures.

## Reading and regression evidence

`reading-ledger.json` covers every ayah in canonical order and binds it to the two independent receipts. The receipts distinguish the complete baseline reading, changed-row rereading and unchanged baseline identity. They do not describe automated assertions as semantic reading, or pretend that a hash is proof of scholarly authority.

| Independent fixture | Count |
|---|---:|
| Complete Arabic → Hindi selections | 93 |
| Hindi → primary Arabic owners | 91 |
| Individual base/context/note cases | 145 |
| Neutral supplied regions | 5 |
| Earlier-ayah continuation actions | 8 |
| Clause partitions/explanations | 24 |
| Quotation/continuing-sentence facts | 13 |
| Complete Hindi paragraphs | 7 |

The source contains 284 authored clauses. The deterministic reading layout refines them to 402 runtime/export clauses without changing a single lexical owner or the Hindi paragraph. There are 57 minimal shared Hindi fragments. Each layout/width contains 5,744 local Hindi targets including the two openings; the 15 neutral and 17 continued lexical runs are checked separately.

The native harness uses production Android text, layout, highlight, pin and selection code, real `MotionEvent` tap/hold events and Robolectric's Android API 35 runtime at **360 px and 510 px**. Both collapsed and expanded Hindi layouts are exercised. Arabic selections are checked from a clear state and from a different selected word. Hindi targets require a fresh callback and exact primary word, not a stale selection left over from an earlier tap. This is native Android simulation, not an AVD or physical-device claim.

## Publication and verification status

The Para 15 publication gate authenticates its predecessor bytes and exact reviewed successor, preserves canonical Arabic/word identities and rejects unauthorized changes outside the reviewed range. Historical review receipts and semantic checks remain active. The new gates are present in the offline CI workflow.

During final verification, main advanced to the separately published Para 16 review in PR #151 (`ae1e0f0353ec198cfe7c187e5ac1bcc74e98a217`). The combined version preserves that publication's exact Surah 18:75–110 and Surah 19–20 rows in all three data layers. The first 74 rows of Surah 18 and all of Surah 17 remain the exact Para 15 rereview. Both siblings' semantic gates remain active.

The published Para 15 checkpoint is `a10e80ee24340dca8bae116825117b30b2a5b168`, with tree `7e3a326cdf37211b8c53bfc70e9d61b5dd78618d` and sole parent `0fbb5720d13e34e6971e7b9830facc9f908377b1`. This is byte-identical to the local `75540600` checkpoint; GitHub assigned different commit metadata. Both checkpoint identities and the parent/tree equivalence were verified from GitHub and the fetched Git object.

`concurrent-publications.json.gz` and `integration-publication.json` bind the exact sibling union, 31 integration paths and 633 preserved inputs. The original Para 15 publication receipt and both original reading receipts remain unchanged. Their complete-Surah-18 file hashes describe the actual pre-integration reading snapshot; per-ayah hashes authenticate the reviewed first 74 rows, and the integration proof authenticates the separately published remainder.

The native harness contains all 165 earlier tests and both independent sets of four new tests, for 173 methods. The integration gate also compares all 232 test/helper declarations: 231 bodies are exact inherited sibling bodies, and the single merged traversal helper has an independently reviewed exact hash. Baseline imports, fields and the API 35/NATIVE configuration are preserved. All 25 integration adversaries pass, including repinned weakened assertions, skipped 510 px traversal, changed API level, wrong boundary rows and altered reading receipts.

The first full native run was explicitly interrupted for the Para 16 integration and is not counted as a completed pass. The fresh combined full-reader run and complete CI data-gate sequence are being finalized. Final results are recorded with their actual commands, timestamps and tested file hashes; the earlier interrupted run and pre-integration build are excluded.

## Reference material

The complete local comparison used the immutable Tanzil Uthmani Arabic stream and the repository's Omari Hindi reference. Focused grammatical checks used the Quranic Arabic Corpus and Quran.com verse/tafsir pages. URLs and purposes are recorded in `scope.json`; relevant checks include 17:7, 17:52, 17:74, 18:12, 18:23–24 and 18:58. Existing valid interpretations were retained when a new wording was merely stylistic.
