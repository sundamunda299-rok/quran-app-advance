# Para 28: fresh Arabic–Hindi and tap review

**Publication edition 1.3.68 · 8 December 2026 · 58:1 through 66:12**

Baseline: [`a7ec4bc443e1df9240c4fb827bf58cdd1d5bbc7e`](https://github.com/sundamunda299-rok/quran-app-advance/commit/a7ec4bc443e1df9240c4fb827bf58cdd1d5bbc7e).
That baseline already contained an earlier Para 28 audit. This review actually reread the current text and mappings; the earlier report was not treated as evidence that the data needed no further corrections.

## Coverage and actual reading method

The review covers **137 ayahs, 2,618 Arabic body words and cards, 36 opening Bismillah words, 214 authored clauses, and 371 compiled reading clauses**.

| Primary reading | Ayahs | Body words/cards | Compiled clauses |
|---|---:|---:|---:|
| 58:1–60:13 | 59 | 1,265 | 183 |
| 61:1–64:18 | 54 | 817 | 120 |
| 65:1–66:12 | 24 | 536 | 68 |
| Total | **137** | **2,618** | **371** |

Each primary reviewer read every Arabic word, full Hindi paragraph, summary, base/context meaning, teacher note, authored/compiled clause and ordered Hindi ownership span in their assigned range. All ayahs were compared with the archived Omari and Saheeh translations; the 65–66 reviewer also compared Jalandhari. Targeted grammar or tafsir uncertainties were checked against the primary references recorded in the individual ledgers.

The root reviewer separately read all 137 Arabic/Hindi paragraphs, every effective base/context meaning, clause range, and primary/shared/continued Hindi owner. Every changed paragraph and changed note was reread. This second root pass is **not** claimed to be a second reading of every unchanged teacher note. Separate peer reviewers additionally read all notes and mappings in 61–64 and 65–66. Every changed row received independent cross-review, including the final subject/object clarifications in 64:4 and 64:11.

The per-ayah reading records are [58–60](review-58-60.json), [61–64](review-61-64.json), and [65–66](review-65-66.json). Complete additional peer readings are recorded for [61–64](peer-61-64-by-65-66.json) and [65–66](peer-65-66-by-61-64.json). [change-summary.json](change-summary.json) records the final per-ayah hashes, complete paragraph changes, and all changed effective card fields.

## Corrections

**16 source rows changed: 10 full Hindi paragraphs and 20 effective word cards.** The editable source, runtime assets, expanded data and both manifests were rebuilt together. Changes are confined to Para 28 content and its review/test infrastructure. Canonical Arabic, word numbering, archived translations and production reader Java remain identical to the baseline.

| Ayah | Finding and resulting behavior |
|---|---|
| **59:7** | “और जो रसूल तुम्हें दें” became “और रसूल तुम्हें जो दें”, making the object of giving clear. Existing word owners were retained. |
| **59:19** | The card for **فَأَنسَىٰهُمْ** now explicitly says “तो उसने उन्हें ऐसा बना दिया कि वे भूल गए”. This preserves the causative meaning and avoids suggesting that Allah forgot them. **أنفسهم** remains a separate word. |
| **59:21** | **نَضْرِبُهَا** now also highlights **मिसालें**, which expresses its attached object pronoun **ها**. It highlights “मिसालें / हम / बयान करते हैं”; it does not acquire “ये” or “लोगों के लिए”. Hindi “मिसालें” still opens its primary noun **ٱلْأَمْثَٰلُ**. |
| **60:1** | **أَعْلَمُ** has the literal card “सबसे ज़्यादा जानने वाला”, with the natural contextual meaning “खूब जानता हूँ”. The separate **मैं** remains the preceding **أنا**. |
| **60:2** | **अपने** now contributes to both hands and tongues. Tapping **وَأَلْسِنَتَهُم** selects “अपने / और ज़बानों / से”, without selecting “हाथों”. Reverse “अपने” remains primary w8; “ज़बानों” and “से” remain primary w9. |
| **62:3** | The previously combined continuation **उसे भेजा है** was split: **उसे → 62:2 w6 رَسُولًا**, **भेजा है → 62:2 w3 بَعَثَ**. The bare sending verb contains no attached object pronoun. Main Hindi is unchanged. |
| **64:4** | The knowing subject is explicitly **अल्लाह**, primary w1/shared w6. “जो कुछ…उसे” belongs to w2; the second **उसे** belongs to w7/shared w9. This separates the knowing actor from the known things. |
| **64:9** | “अल्लाह उसकी बुराइयाँ उससे दूर कर देगा…” makes the understood actor clear after the **जो…** condition. The name is primary w13/shared w16; both notes explain the contextual subject. |
| **64:11** | “अल्लाह उसके दिल को राह दिखाता है” makes the guiding actor clear. This contextual name belongs only to w11. The w12 note now plainly explains that its **हु** refers to the believer. |
| **64:15** | “और अल्लाह, उसी के पास…” became “और अल्लाह के पास…”. The single name is primary w5/shared w6, covering both the explicit name and the following pronoun. **और** stays only w5; **के पास/है** stay only w6. |
| **65:5** | Natural sentence order for the revealed command; explicit **अल्लाह** as the actor removing sins and enlarging reward, primary w9/shared w12. Literal verb bases remain intact. |
| **65:7** | Added the natural resumption **वह** after “जिसके पास गुंजाइश है”. It belongs only to the explicit subject **ذُو**, not the adjacent spending verb. **مِمَّا** now has clear literal “उसमें से जो” and contextual “जो / उसी में से” cards. |
| **65:11** | Moved **उन्हें** before “अँधेरों से रोशनी की ओर”, preserving its relative-object owner and the direction words' separate owners. |
| **66:3** | Moved subjects and recipients to natural Hindi positions while retaining all exact verb/pronoun owners, including shared **उन्होंने** and the result-clause **तो**. |
| **66:6** | Corrected the teaching note to explain the actual plural **हैं**. |
| **66:12** | Reordered “और उसने अपने रब की बातों…” without changing owners or the earlier-ayah **मिसाल / दी** targets. |

Some Hindi spans express more than one Arabic contribution, such as an explicit noun and a pronoun referring to it. Forward selection includes each reviewed contribution; a Hindi tap opens the designated primary Arabic word. The fixtures assert both behaviors separately, so a correct forward highlight cannot conceal an incorrect reverse primary.

The documented supplied consequence **तो बेहतर है** in 66:4 remains neutral: the Arabic leaves that result understood. Its three Hindi words have no invented neighboring Arabic owner. Native tap/hold tests require them to preserve existing selection, highlights and pin state without firing a word/details/continuation callback.

## Regression checks

The new expectations were manually authored from the reviewed meanings: **27 complete forward-selection cases, 28 reverse-primary cases and 20 exact card cases**. All 20 changed effective cards have card coverage. Independent reviewers checked these expectations against the Arabic/Hindi semantics.

The [fixture migration ledger](fixture-migrations.json) records **28 selective changes** to inherited literal/reverse/card/full-text expectations, with complete before/after values and reasons. Their indices, references, word identities, order and counts were retained; all original cases were verified against the original baseline. The separate continuation fixture deliberately changes from four fragments to five because “उसे” and “भेजा है” now have distinct real targets.

The new negative controls rebuild source/runtime/export coherently before checking that these mistakes are rejected:

- Losing shared **मिसालें**, **अपने**, or the second **उसे** contribution.
- Reversing the primary of the shared **अल्लाह** in 64:15 while keeping forward owners unchanged.
- Giving the first **वह** in 65:7 to the adjacent spending verb.
- Restoring the misleading noncausative card in 59:19.

The preceding gate additionally rejects both wrong-object/wrong-verb substitutions in 62:3, an incorrect current-word attachment for the neutral consequence, missing neutral explanations, and divergent source/runtime card meanings.

The local native receipt is [native-results.json](native-results.json), with input hashes and per-method outcomes. It covers **15 selected native tests** using real production reader classes under **Robolectric 4.16.1, Android API 35, native graphics**, at **360 and 510 pixels**. The traversal exercises all **2,654 Arabic body/opening targets** from both a clear and another-word-selected state. It exercises **5,837 locally linked Hindi targets** (5,729 body + 108 opening) with fresh taps and long presses in collapsed and expanded layouts at both widths. The five continuation fragments and three neutral words have separate exact callback/no-op tests. Existing shared Para 27–28 helpers also exercise the unchanged neighboring para.

[verification.json](verification.json) records the original edition 1.3.67 local build, structural, 110-test Hindi, review-gate and preservation results. The broader repository CI retains the complete native suite and its no-missing/no-skipped coverage check, offline content verification, Android packaging and lint. Three follow-up native methods initially raised the full suite from **204 to 207 methods**. The subsequent integration with accepted Para 29 work retains all its additional methods, so the final combined suite contains **211 methods**. Merge is contingent on that complete CI result.

## Resumed publication and integration

The previous chat stopped after local commit `8f6e9efebfe9d3827f80e6e55efecf4fb15c42a3`. Its exact reviewed tree `231fbb299dd88977307323cb0e4fb332cdf7aaee` was recovered and published as `4a18c3fa57c26af364aeb6b8ea1116a10c4adb7a` in [PR #170](https://github.com/sundamunda299-rok/quran-app-advance/pull/170). All 137 final-source row hashes and all 341 original native input hashes matched before integration. Independent resumed readers rechecked all 16 changed rows, all 20 changed cards and the exact forward/reverse ownership; no further semantic change was needed.

While the initial CI was running, [PR #169](https://github.com/sundamunda299-rok/quran-app-advance/pull/169) merged Para 29 work as `2b1a19b373ae9ee49368608422a9e580db32d74c` (tree `5fe989b97328eb7f00a254573fd13afe75259316`). Publication edition 1.3.68 integrates that accepted work without changing its content, fixtures or review evidence. Its named audit and complete previous latest-audit receipt remain in the manifest. The Para 28 source rows and authored semantic expectations remain those of the original reviewed tree.

The historical Para 29 preservation gate deliberately accepts only its original 208-method publication. CI therefore runs that unchanged gate and its full controls in an authenticated detached Git worktree of the accepted Para 29 commit. Its live semantic verifier and `LiveReviewControls` continue to run on the combined checkout. The new [integration verifier](verify_integration.py) and [negative controls](test_integration.py) separately protect the exact accepted-main-to-Para-28 delta, retained metadata, reader methods/helpers and current workflow. Neither historical assertions nor current semantic checks are weakened.

The original 15-method native receipt remains evidence for its recorded pre-integration inputs. The final 211-method CI run is required to validate the combined native harness and edition 1.3.68; the older receipt is not represented as a run of that later tree.

## Reproduction

```sh
python3 tools/build_content.py
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
python3 docs/easy-hindi-reviews/juz-28-deep-review-2026-12-08/verify_review.py
python3 docs/easy-hindi-reviews/juz-28-deep-review-2026-12-08/test_review_gate.py
python3 docs/easy-hindi-reviews/juz-28-followup-2026-12-08/verify_review.py
python3 docs/easy-hindi-reviews/juz-28-followup-2026-12-08/test_review_gate.py
python3 docs/easy-hindi-reviews/juz-28-followup-2026-12-08/verify_integration.py
python3 docs/easy-hindi-reviews/juz-28-followup-2026-12-08/test_integration.py
```

Prepare and run the native harness using the existing [native-reader instructions](../native-reader/README.md). The CI workflow runs every discovered native test in bounded fresh-JVM batches. Local execution requires a complete JDK and the pinned Maven dependencies.

## Sources and limits

Canonical Arabic and comparison translations are the repository's pinned, read-only sources. The individual reading records identify the exact archived files and targeted primary references. Examples directly supporting the less obvious corrections are the Corpus records for [59:21 w15, verb plus object pronoun](https://corpus.quran.com/wordmorphology.jsp?location=(59:21:15)), [60:1 w37, nominative noun](https://corpus.quran.com/wordmorphology.jsp?location=(60:1:37)), [62:2, separate sending verb and messenger noun](https://corpus.quran.com/treebank.jsp?chapter=62&verse=2), and [65:7 w2, the overt spending subject](https://corpus.quran.com/wordmorphology.jsp?location=(65:7:2)).

This is a documented AI linguistic review with independent cross-readings and automated/native regressions. It is not certification by a human Quran scholar. Native graphics tests do not claim physical Android device testing. No APK installation or device-specific visual inspection is claimed.
