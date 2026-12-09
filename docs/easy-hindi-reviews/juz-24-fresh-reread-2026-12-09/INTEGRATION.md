# Para 24 final addendum and concurrent main integration

While the Para 24 review was being published as PR #181, `main` advanced from `23dc4622397386c1f2b3b559bd116190f7648ad6` to **`d11874a4b6bab6253733fcbd065a08bb7f6c1a7a`** through the accepted Para 29 PR #176.

The Para 24 publication is **`8578ddd508b53b78df2295a4a92f5f7c2d316787`**, tree `2fabbab134d11c11b663b5eae4f02b75cbb00acc`. The accepted Para 29 main tree is `b56a42dca93a3f3ac60b7ba1e9b666061503c608`.

This integration preserves both publications and records a separately reviewed, finite nine-ayah addendum to Para 24. The original published review evidence is immutable. The final Para 24 result contains **91 changed ayahs, 16 revised main paragraphs and 148 changed effective word cards**, measured against the accepted starting commit `23dc4622397386c1f2b3b559bd116190f7648ad6`.

The review covers all **175 ayahs and 2,520 body words**, from **39:32 through 41:46**, plus the eight opening basmala words. The canonical Arabic is unchanged. Source rows outside that range remain unchanged by this Para 24 work.

## Nine additional corrections

An independent comparison examined all 68 changed source rows in the other open Para 24 PR #179. Nine concrete omissions were accepted after reading their Arabic, complete Hindi paragraphs, word cards and both selection directions again. Its other proposed edits were not imported. The addendum changes no main paragraph or clause text.

| Ayah | Additional correction |
| --- | --- |
| 40:25 | `हमारी ओर` belongs to `عِندِنَا`; `से` belongs to `مِنْ`. Both cards now show the complete individual relation. |
| 40:39 | The base card for `هِيَ` is `वह`; its contextual emphasis remains `ही`. The note explains the reference to the Hereafter. |
| 40:48 | `जिन्होंने ... वे` retains its relative-pronoun owner; only `वे` is shared with the speaking verb. |
| 40:60 | `जो ... वे` retains its relative-pronoun owner; only `वे` is shared with the entering verb, while `जल्द` stays with that verb. |
| 40:61 | The emphatic prefix of `لَذُو` shares `बेशक` with `إِنَّ`; `मेहरबानी` remains exclusive to the following noun. |
| 40:70 | `जिन्होंने ... वे` retains its relative-pronoun owner; only `वे` is shared with the knowing verb. The 40:71–72 continuation note remains intact. |
| 41:23 | The possessive suffix in `ظَنُّكُمُ` is represented by the Hindi `तुम`, shared with `ظَنَنتُم`; `रखते थे` remains exclusive to the verb. |
| 41:29 | The first `जिन्होंने ... वे` pair stays together, with only `वे` shared with the speaking verb. It remains distinct from the later pair who misled others. |
| 41:37 | The single natural Hindi `और` represents the three Arabic conjunctions. `दिन`, `सूरज` and `चाँद` remain exclusive to their individual nouns. |

`additional-changes.json` stores each complete before/after source row and its reason relative to the published Para 24 commit. `additional-card-changes.json` stores the fourteen changed effective cards. Separate independent literal, reverse and card expectations cover the addendum; three unchanged boundary cards are also asserted. The original 82-row ledger and 134-card ledger have not been rewritten.

## Exact preservation boundaries

- Para 24 source and generated data preserve every published row except the nine exact addendum rows above. Surah 039 remains byte-identical to the original Para 24 publication. All 82 originally corrected ayahs and all 16 revised main paragraphs are retained; the nine additional ayahs are disjoint from those 82.
- The incoming Para 29 source, runtime/export data, accepted fixtures and production Java changes remain byte-identical to the new `main` commit.
- Every published Para 24 review artifact remains unchanged. The original verifier and seals continue to attest their exact publication; the integration has its own verifier, tests and receipts.
- Native and Python test files contain the reviewed combination of both parents. All 224 incoming-main native method bodies and all 226 original-publication method bodies remain intact. Their union has 227 methods; the independent addendum adds one method for a total of **228**. No further historical fixture overlay is required: the 473 retained Para 24 cases, 284 combined literal cases and 569 original fresh-review cases still pass their exact expectations.
- Easy Hindi edition **1.3.73** records the combined publication. Para 24 remains the latest audit, with the exact 91/16/148 counts in `additional-latest-audit.json`. Its original published audit is retained under `priorJuzTwentyFourFreshRereadAudit`. The incoming Para 29 latest audit is retained under `priorJuzTwentyNineSecondReadingAudit`, its `paraTwentyNineSecondReading` record is preserved, and the existing Para 25 audit history remains intact.

## Reader behavior from the accepted main

The incoming Java change connects supported inline continuation spans to the preceding reader. `MainActivity` installs that connection only for surahs 67–77. Its exact implementation is retained. Para 24's local word ownership continues to use its reviewed singleton Arabic identities and minimal shared Hindi segments.

The complete native suite is rerun against the combined production code and combined data. The earlier eight focused Para 24 test transcripts describe the original Para 24 publication; the integration validation separately identifies tests against the accepted incoming reader and the nine-ayah addendum. The addendum supplies **18 forward, 18 reverse and 17 card assertions**, exercised at 360 and 510 pixels, including both collapsed and expanded Hindi. These are native Android layout tests using Robolectric API 35, not physical-device testing.

## Publication checks

The integration verifier authenticates both parent commits and checks an explicit combination of their files plus the sealed nine-row addendum. It checks the live Para 24 meanings and selection expectations, the accepted Para 29 semantic checks, every retained neighboring source row, the rebuilt manifests, and the finite native/Python/workflow changes. Its negative controls reject drift from either parent or from the independent addendum expectations.

The workflow retains historical verification on authenticated snapshots. In particular, the immutable Para 24 verifier and its full predecessor replay are executed on the published Para 24 snapshot, while the live integration verifier checks the combined result.

The final integration receipt and PR checks record the test outcomes and exact native inventory. A full native run and offline/Android verification must pass on the combined PR head before it is merged into `main`.
