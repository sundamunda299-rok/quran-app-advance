# Para 15: fresh Arabic/Hindi reading and precise tap ownership

Date: 2026-12-09. Accepted main baseline: `82cef20175e6ab9be1cbeeb500fb9602541c9904`.

## Scope and method

The review covers **17:1–111 and 18:1–74: all 185 ayahs, 2,684 Arabic body words, 402 reading clauses, and eight words in the two unnumbered openings**. Three primary readers covered 17:1–55, 17:56–111, and 18:1–74. The root reader independently reread the full Arabic sequence, every Hindi clause fragment, all base/context cards, the primary/shared/continuation edges, and non-generic and changed notes. Every proposed source edit was displayed and reconsidered before acceptance. The primary readers also covered all existing explanatory notes; the root did not claim a second reading of every unchanged generic note.

This was a manual editorial reading and mental bidirectional tap trace. Scripts serialize agreed changes, compare representations, verify coordinates and preservation, and execute tests. They do not read or certify the meaning of an ayah. The individual reading ledgers and `root-reading-ledger.json` record the actual reading coverage.

The Arabic text, word order and canonical identities are unchanged. **18:75–110 belongs to Para 16 and is unchanged in authoring, exported and runtime data.** Both openings retain their existing Fatiha alignment. Other paras' authored content and accepted review evidence are preserved by the integration gate.

## What changed

| Measure | Count |
|---|---:|
| Authoring rows changed | 106: 53 in each reviewed surah portion |
| Runtime rows changed | 104 |
| Exported rows changed | 103 |
| Full Hindi paragraphs changed | 10 |
| Effective word cards changed | 184 |
| Base-meaning fields changed | 152 |
| Context-meaning fields changed | 47 |
| Word-note fields changed | 87 |

A row can change an explicit authoring value without changing the compiled effective value. Card field counts overlap and therefore must not be added to obtain the number of changed cards. `changes.json` contains exact before/after source rows and card deltas; `review-summary.json` records the mechanical totals.

### Main Hindi paragraphs

| Ayah | Reason and resulting wording |
|---|---|
| 17:5 | Make the partitive relation natural: “इन दोनों में से पहले वादे”. |
| 17:10 | Remove the supplied “यह भी बताता है कि” that had been attributed to the conjunction; retain the complete warning beginning “और जो लोग आख़िरत पर ईमान नहीं रखते…”. |
| 17:30 | Make the recipient of provision clear: “जिसके लिए चाहता है, रोज़ी बढ़ा देता है और जिसके लिए चाहता है, कम कर देता है”. |
| 17:38 | Clarify that the evil among the preceding matters is condemned: “इन सब बातों में जो बुराई है, वह तुम्हारे रब के यहाँ नापसंद है।” |
| 17:83 | Replace the awkward “नेमत करते हैं” with the natural “मेहरबानी करते हैं”. |
| 18:4 | Remove the supplied revelation clause from the warning verb: “यह उन लोगों को भी ख़बरदार करती है जिन्होंने कहा…”. |
| 18:8 | Retain the opening conjunction and emphatic construction: “और जो कुछ उस पर है, हम उसे ज़रूर बंजर मैदान बना देंगे।” |
| 18:19 | Repair the word order of the silver-coin instruction: “अपने ये चाँदी के सिक्के”. The quotation continues into 18:20 as before. |
| 18:48 | Preserve the direct divine address beginning “सचमुच तुम हमारे पास आ गए…” without falsely assigning the supplied “उनसे कहा जाएगा” to لَقَدْ. The note explains the speaker. |
| 18:67 | Restore the explicit emphasis and pronoun: “बेशक तुम मेरे साथ सब्र नहीं कर सकोगे।” |

The remaining changes refine literal meanings, everyday card phrasing, contextual notes and exact ownership. For example, 17:66 now assigns “रोज़ी” to the bounty noun rather than the seeking verb; 17:107 repairs “इस पहले” to “इससे पहले”; 18:68 replaces a broken context-card fragment with “तुम पूरी तरह जानो”, while keeping the negation and knowledge noun on their own Arabic words. The note for 18:55 explains the contextual sense of demanding/awaiting the earlier peoples' punishment without silently replacing the Arabic construction. Reference pages and the adjudications are recorded in `reference-sources.md`.

### Exact ownership and shared meaning

The renderer intentionally has two different responsibilities:

- An Arabic word paints every Hindi fragment whose owner list contains that word. A shared case marker or restrictive particle can therefore light up for either genuine contributor.
- A Hindi fragment selects its **explicit primary Arabic owner**. It does not automatically select every shared contributor. Genuine contiguous Arabic groups retain their authored group behavior.

The review preserves that contract and separates exact word ink/underline from the broader clause context background. A shaded clause is not evidence that its neighboring words have become the selected word.

Concrete repairs include the `min + duni` constructions in 17:2, 17:56, 17:97, 18:14, 18:15, 18:26, 18:27 and 18:50; the two action nouns and truth phrases in 17:80; the shared restrictive meaning in 17:47, 17:85 and 18:56; the case marker in 17:92; “उसके बाद” in 17:104; and the postpositions in 18:6 and 18:39. Independent forward and reverse fixtures encode the intended Hindi text and owner, rather than deriving every expected result from the current owner table.

Two meaningful supplied fragments have **no literal Arabic owner**:

| Ayah | Supplied Hindi | Handling |
|---|---|---|
| 17:7 | “हमने उन्हें भेजा” | The previous context supplies the sending predicate. It is not falsely attached to the following purpose verb. |
| 17:87 | “इस पैगाम का बना रहना” | The preceding ayah supplies the revelation context. It is not presented as the literal meaning of “रहमत”. |

Both fragments have visible explanatory notes. Tapping or holding these neutral fragments intentionally preserves the existing selection and pin state. It never redirects to an unrelated neighboring Arabic word. The native cases exercise this behavior with no prior selection and with selected/pinned neighbors.

### Previous-ayah continuation fix

The existing renderer supports exact source identities from the previous ayah, but `MainActivity` previously connected preceding readers only for surahs 67–77 and 30:18. Para 15's existing 17:51 continuation could therefore miss live two-way highlighting when both ayahs were visible. The condition now additionally connects only the three reviewed Para 15 ayahs:

| Continued ayah | Hindi fragment | Earlier source |
|---|---|---|
| 17:51 | “बन जाओ” | 17:50 word 2 |
| 18:2 | “उसने”, “उतारा है” | 18:1 word 4 |
| 18:2 | “इसे” | 18:1 word 7 |
| 18:24 | “यह कहने” | 18:23 word 2 |

The canonical identity checks remain in place. With the previous reader visible, source Arabic selection paints the continued Hindi and a reverse Hindi gesture selects the actual earlier word. When that reader is absent, the existing exact-word details fallback remains available. `runtime-review.md` explains the full path; `runtime-changes.json` pins the one production code substitution.

### Source, export and app card agreement

A separate comparison found five scalar context cards whose exported overrides differed from the values the app loaded. The 17:19, 17:33, 17:36, 18:55 and 18:68 cases were independently reread and corrected at their source links. `card-parity-adjudication.json` records the decisions. All **2,684 × 3 base/context/note fields now agree between export and runtime**, with zero mismatches. This required no change to shared compilation behavior.

## Validation and its limits

Completed locally:

- Rebuilt the full offline Hindi pack with `tools/build_easy_hindi.py` and checked the generated scope.
- `tools/validate_easy_hindi.py`: 6,229 authored ayahs present, zero pending clauses; the seven existing Fatiha ayahs complete the 6,236-ayah layer.
- `tools/test_easy_hindi_validation.py`: **111 tests passed**, with no failures or errors.
- The Para 15 mechanical audit checks all 185 canonical word sequences, 402 clauses, 2,676 links, eight actual groups and 49 shared fragments. It checks all forward/reverse edges and all card fields, plus 60 independent forward cases, 39 reverse cases, 18 card cases, five continued fragments, four connected source identities and two exact supplied fragments.
- Exact source deltas, unchanged out-of-scope rows, previous test methods and accepted publication inputs are protected by the successor integration gate. Historical gates are replayed against authenticated historical snapshots, rather than rewriting their accepted expectations.

The Android native harness adds seven focused methods and retains every earlier method. It traverses the complete para at **360 and 510 px** with fresh Hindi taps/holds in collapsed and expanded layouts, Arabic word switching, card checks and opening targets. Its expected inventory is 5,727 local body Hindi lexical runs plus 24 opening runs, with eight continued and eight neutral lexical runs tested separately. Connected-reader cases add 32 Arabic and 64 Hindi gestures; the exact neutral cases add 160 no-op gestures. The retained 17:47 oracle is updated through an explicit before/after transition to include the reviewed shared restrictive particle.

**Native execution is recorded by CI, not asserted by the local fixture check.** This workspace could not resolve the required Maven dependencies, so local mechanical checks and Java inspection are not described as an Android run. The `Verify offline content` workflow executes the complete API 35 suite and preserves its input hashes, batch receipts and results as workflow artifacts. Consult the workflow run for the final commit before accepting the publication.

This is an AI editorial review and Android software validation, not a human scholar's certification or a physical-phone test. No claim of absolute translation infallibility is made.

## Evidence index

- `isra-opening-reading-ledger.md`, `isra-closing-reading-ledger.md`, `kahf-reading-ledger.md`: primary manual coverage and reasoning.
- `root-reading-ledger.json`: second reading coverage, contiguous spans and scope limits.
- `changes.json`, `review-summary.json`: exact source changes, effective card changes and counted inventory.
- `literal-cases.json`, `reverse-cases.json`, `base-cases.json`: independently authored expected text and targets.
- `continuation-cases.json`, `paired-continuation-cases.json`, `neutral-cases.json`: cross-ayah and supplied-text expectations.
- `runtime-review.md`, `runtime-changes.json`, `native-transition.json`, `native-scope.json`: implementation reasoning and exact retained-test transitions.
- `verify_review.py`, `integration.py` and preservation receipts: mechanical verification and authenticated predecessor replay.
