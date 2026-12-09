# Para 6 fresh Arabic–Hindi reading and precise tap ownership

This review covers **4:148–176 and 5:1–81: 110 ayahs, 2,503 body words, plus the existing four-word opening**. The source reading started from accepted `main` commit `5d376b0c7badfb3937517aa85a1144480b0c1f09`. During CI, Para 8 was independently merged into `main` as `42623728faa491c0e9920d131172e8d2de71662b`; this publication preserves that accepted work and integrates against it. The combined Easy Hindi edition is **1.3.92**.

Every ayah in this range received a fresh reading of its Arabic, complete Hindi paragraph, summary, clauses, individual base/context/note cards, and forward/reverse Hindi owners. The work was divided among four AI reviewers; changed proposals received a separate counter-review. This is not a claim that a human scholar reviewed the text or that two reviewers independently reread every unchanged word.

## Outcome

| Item | Final result |
| --- | ---: |
| Ayahs read | 110 |
| Arabic body words and individual card triplets checked | 2,503 |
| Authored source rows changed | 87 |
| Full Hindi paragraphs changed | 12 |
| Teacher summaries changed | 0 |
| Effective word cards changed | 240 |
| Runtime clauses checked | 368 |
| Hindi segments with additional shared owners | 116 |
| Neighboring ayahs in surahs 4 and 5 preserved | 186 |
| New independent expectations | 184: 79 forward, 73 reverse, 32 cards |

Source, expanded export, and Android compact data were rebuilt and compared. Every body-word card has identical base meaning, contextual meaning, and note across the export and the Android reader. The 186 neighboring ayahs remain unchanged in all three data layers. The original Arabic, attributed translation archives, and existing Fatiha opening remain unchanged. The accepted Para 8 continuation fix is preserved byte-for-byte; Para 6 adds no production reader changes.

## Main language corrections

The twelve changed paragraphs are **4:160, 4:161, 4:174, 5:6, 5:17, 5:19, 5:31, 5:40, 5:44, 5:61, 5:63, and 5:66**.

- **4:160–161:** clarified the causal sentences, including who consumed people's property. The revision avoids the misleading phrase “उनके लोगों का माल”.
- **4:174:** replaced the awkward “खुली रोशनी” with “साफ़ रोशनी”.
- **5:6:** corrected “शारीरिक संबंध बनाया हो” to “शारीरिक संबंध बनाए हों”. The visible card distinguishes the literal touch/contact sense from the interpretation already used in this translation; the selected interpretation was retained.
- **5:17, 5:19, 5:40:** corrected “हर चीज़ की क़ुदरत” to the natural construction “हर चीज़ पर क़ुदरत”.
- **5:31:** replaced “क्या मैं इस कौए जैसा होने से भी रह गया” with “क्या मैं इस कौए जैसा भी न हो सका”. The question, inability, comparison, and shared infinitival wording have separate reviewed owners.
- **5:44, 5:63:** replaced the unclear role label “अल्लाह वाले” with “दीन के रहनुमा”, while preserving the distinction from the adjoining scholars and explaining the religious role in the word card.
- **5:61:** made the completed action explicit as “बाहर निकल चुके थे”, allowing **قَدْ** to own “चुके थे” while **خَرَجُوا** retains the plural subject and action.
- **5:66:** changed the awkward relative clause to “लेकिन उनमें से बहुत-से लोग जो करते हैं, वह बुरा है।” Its subject, relative construction, action, and evaluation remain separately traceable.

## Tap and card corrections

Separable phrases now select their actual components: **ईमान / वालो**, **मस्जिदे- / हराम**, **बनी / इसराईल**, and **इनकार करने / वाले**. Genuine shared grammatical contributions remain shared. A repeated pronoun, case marker, or auxiliary is not assigned to an unrelated neighboring Arabic word merely to force a one-to-one mapping.

Specific reviewed cases include:

- **4:157:** the compact card for **لَفِي** now says “ज़रूर … में हैं”. It no longer imports “शक” from the following **شَكٍّ**. Its authored card, export, and actual reader agree.
- **4:166, 4:171:** the sufficiency construction involving Allah has a context-appropriate meaning instead of a generic “अल्लाह पर/से” reading.
- **5:6:** the second “हो” belongs to **كُنْتُم**, not **عَلَى**.
- **5:13:** **بِهِ** refers to the lesson/reminder, not the plural recipients represented by “उन्हें”.
- **5:19:** **أَن** retains the purpose construction “ताकि … न”; **تَقُولُوا** owns “तुम यह कहो कि”. Reverse taps on “कि” now reach the saying predicate.
- **5:33:** the shared “से” applies to Allah and His messenger. The common “उन्हें” belongs to the relevant passive actions; it does not replace the explicit hands/feet objects of the cutting clause.
- **5:44, 5:45, 5:47:** **هُم** contributes to the shared emphasis “वही”; the copula “हैं” remains with the predicate.
- **5:53:** **بِاللَّهِ** has the oath sense “अल्लाह की क़सम से” in its base card and “अल्लाह की” in context.
- **5:61:** tapping **قَدْ** does not capture the neighboring subject “वे”.

The final proofreading pass also repaired mixed Devanagari/Arabic glyphs in quoted Arabic inside explanatory Hindi notes. It did not modify Quranic Arabic. Singleton link glosses were synchronized with their already-reviewed custom contextual cards so that the compact reader cannot display stale meanings.

## Reading records and evidence

[reading-index.json](reading-index.json) lists every reviewed ayah, its reading record, final change flags, and baseline/final row hashes. The four original reading records are retained under [reading-records](reading-records). Independent proposal, incremental, migration, and final implementation reviews are under [counterreviews](counterreviews).

These records preserve their original review stage. An intermediate proposal hash does not identify the final integrated file. The final index, final counter-review, and [data verification](validation-evidence/data-verification.json) identify the integrated publication. Hash agreement proves byte identity; the written reading observations and semantic expectations document the meaning review.

The comparison sources are the repository's canonical Tanzil Arabic and attributed Jalandhari Urdu, Omari Hindi, and Saheeh English archives. Focused grammar checks used the [Quranic Arabic Corpus](https://corpus.quran.com/), including its [5:53 oath construction](https://corpus.quran.com/treebank.jsp?chapter=5&verse=53&token=7) and [5:44 morphology](https://corpus.quran.com/wordbyword.jsp?chapter=5&verse=44). Alternative legitimate interpretations were not silently replaced by a different interpretation.

## Initial local verification before concurrent integration

The final data verifier passes all **110 ayahs, 2,503 card triplets, and 184 independent expectations**. All **nine negative-control tests** pass; these deliberately introduce neighboring-word bleed, lost shared ownership, a wrong reverse primary, a wrong card, and dropped or duplicated fixtures. The existing **117 general Easy Hindi tests** also pass on the current data.

Actual native-layout touch execution used **Robolectric 4.16.1, Android API 35, and native graphics**, at **360 px and 510 px**. The initial publication run executed **20 distinct methods with zero failures, errors, or skips**, including:

| Native check | Executed coverage |
| --- | --- |
| Complete Para 6 traversal | All 110 ayahs at both widths |
| Arabic taps | 2,503 body words + four opening words, from clear and different-word selections |
| Hindi taps | 5,460 targets per width and layout, collapsed and expanded |
| Grouped member cards | 89 members per width |
| Runtime/export card parity | All 2,503 triplets and 1,502 explicit authored fields |
| New independent forward expectations | 79 at both widths |
| New reverse expectations | 73, producing 344 tap/hold checks per width |
| New card expectations | 32 at both widths |
| Existing global inline meaning expectations | 86, unchanged |

All 489 frozen inputs remained unchanged throughout the final traversal/parity execution. The runner's 21 unit tests and parallel-runner's 32 unit tests pass. Exact commands, logs, Surefire XML, frozen input hashes, and the executed-method inventory are in [native-evidence](native-evidence).

The initial retained native suite contained **307 methods: all 303 existing identities plus four additions**. Concurrent accepted Para 8 work added six methods, bringing the combined live suite to **313**. The initial local evidence above covers the 20 relevant methods; it does not claim that the full suite ran locally. The complete combined suite remains mandatory in CI. These runs exercise Android text layout and touch handling under Robolectric, not a physical phone.

## Preserving existing regression checks

Six historical fixture files remain byte-identical. [native-fixture-transitions.json](native-fixture-transitions.json) specifies **19 exact, independently reviewed expectation successors** where a corrected meaning or owner supersedes an older expectation. Each transition checks the predecessor file hash, case count, exact old case, exact new case, and semantic reason. The loader rejects missing or mismatched predecessors. It does not discard cases or reduce assertions.

Against the initial baseline, all 303 native method identities were retained and 301 method bodies were unchanged. Against the new accepted Para 8 baseline, all 309 identities remain and 307 bodies are unchanged; two only switch to the authenticated composed Para 6 fixture loader. The full Hindi traversal count changes from 5,455 to 5,460 because of the reviewed Hindi segmentation changes; the independent final review reconciles the five-target net difference ayah by ayah.

The publication gate authenticates the complete accepted baseline, restricts changes to explicitly reviewed successors and this review folder, verifies Para 6 scope and metadata, checks native-method preservation, and seals the final file inventory. Historical content-specific commands run unchanged against an authenticated accepted baseline. The complete current native suite, general validation, current builds, and fresh Para 6 checks run against the live tree. The original accepted-main integration replay passed locally. The concurrent integration also authenticates the accepted Para 8 tree and pins the first published Para 6 tree as a second preservation reference.

## Concurrent Para 8 merge preservation

While PR #202 was being checked, PR #200 merged Para 8 into `main`. The combined publication preserves all its accepted source data, generated data, reading records, continuation handling, regression expectations, and CI time budget. Para 6 source/export/runtime data remain byte-identical to their reviewed first publication `6bfc0d570d558955474b2d05e7ef0ba879d7fe34`. Para 8 data and its production Java change remain byte-identical to accepted `main` `42623728faa491c0e9920d131172e8d2de71662b`.

The overlapping changes are explicitly composed: manifest history includes both reviews, the edition advances to **1.3.92**, both native fixture-transition loaders remain active, and all **313 native test identities** are retained. The incoming Java change is restricted to Para 8 continuation coordinates and does not alter the Para 6 handler branches.

The live gate runs Para 8's entire unchanged verifier with the first Para 6 publication as its explicit preservation reference. That reference already contains the exact current Para 6 data; Para 8 is the verifier's allowed change scope. This preserves its outside-scope checks while testing all 2,566 Para 8 card triplets, independent fixtures, and reviewed continuations against the combined tree. The exact accepted-main workflow commands also remain in the authenticated historical replay.

Additional merged-tree validation and independent preservation evidence are recorded under [post-main8](post-main8). On the combined tree, the following have passed:

- All **2,503 Para 6 card triplets** and **184 independent expectations**.
- The unchanged Para 8 verifier: **2,566 card triplets**, **170 independent expectations including nine continuations**, and its full outside-scope preservation check.
- **117 general tests**, **nine Para 6 semantic controls**, and **21 + 32 runner controls**.
- **31 distinct native methods**, with zero failures, errors, or skips. These include every initially executed Para 6 method, all six new accepted Para 8 methods, the connector and both complete para traversals, plus historical forward/reverse/card cases that exercise both exact fixture-transition loaders.
- All **498 input hashes** remained unchanged across both merged native phases. All 309 accepted native identities and all four Para 6 additions remain; 307 accepted method bodies are byte-identical and the other two retain the exact reviewed Para 6 loader transitions.
- The unchanged accepted Para 8 integration gate passed in its authenticated checkout, including its retained Para 9, 11, and 14 semantic checks.

The combined publication controls contain **26 tests**, adding three checks for the retained live Para 8 meaning, continuation source, and pinned Para 6 lineage. The complete **313-method suite** remains required in CI; the local merged execution covers the 31 methods stated above. The initial evidence remains available separately and is not relabeled as a later execution.

## Reproduction

From the repository root, with the baseline commit available:

```sh
python3 tools/build_content.py
python3 docs/easy-hindi-reviews/juz-06-fresh-reread-2026-12-09/verify.py --json
python3 docs/easy-hindi-reviews/juz-06-fresh-reread-2026-12-09/test_review.py
python3 -m unittest discover -s tools -p test_easy_hindi_validation.py -v
python3 docs/easy-hindi-reviews/juz-06-fresh-reread-2026-12-09/integration.py
python3 docs/easy-hindi-reviews/juz-06-fresh-reread-2026-12-09/test_integration.py
```

The CI workflow retains the full dependency preparation and offline native-suite commands. The source audit, independent expectations, data reproduction, and actual touch execution provide different kinds of evidence; passing structural or touch tests alone does not establish translation correctness.
