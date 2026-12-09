# Verification of the final Para 24 card-note follow-up

Baseline: `dd3e027c6f2488f11214347a2594b03641857771`.
Content edition: **1.3.75**.

The semantic decisions are recorded separately in the three reconciliation reports and `corrections.md`. Hash comparisons and passing tests verify their implementation; they are not substitutes for reading the Arabic and Hindi.

## Source scope

Exactly four source records change: **39:42, 39:48, 41:21 and 41:42**. Only three explicit word-card overrides, the 39:48 summary and its matching clause note change. All complete Hindi paragraphs, Arabic identities, clause ranges, links, fragments, primary owners and shared owners remain intact. Existing 41:21 word-13/14 corrections are preserved.

The builder changes only the edition and adds `paraTwentyFourCardNoteFollowup` metadata. Older audit metadata remains unchanged. Surah 039 and 041 runtime/export packs are rebuilt; other packs are preserved.

## Source, compilation and historical checks

| Check | Observed result |
| --- | --- |
| Complete content rebuild | PASS; all 6,236 ayahs and five attributed translations rebuilt. |
| Structural Easy Hindi validation | PASS. |
| Existing Python validation tests | **110/110 passed**. |
| Core/content checks | PASS; **163 core checks**, all 31,180 attributed translation texts and their stored notes retain source identity. |
| New live follow-up gate | PASS; exact four-row scope, three changed effective cards, zero paragraph/owner changes and 2,804 preserved accepted files. |
| Retained live semantic checks | PASS for Para 24 and the accepted Para 20/25/27/29 fixtures. |
| Authenticated accepted-main replay | PASS; unchanged dd3e publication gate and all **57 inherited controls**, with live and frozen inputs authenticated before and after. |
| Workflow syntax | PASS; YAML and all **16 shell run steps**. |
| Independent engineering review | No blocking defect found in scope, seals, compilation, native preservation or historical routing. |

The follow-up contract SHA-256 is `d6cb7ccea054dd555a43ccf0f8979ba0b08aaecafc52808b9808ab23d2591ae1`. Source/build/validation/core logs, the live receipt and the authenticated replay are retained under `tests/`.

## Focused native execution

The fresh harness ran the nine accepted Para 24 methods plus `juzTwentyFourFollowupWordCardsKeepPossessivesAndSkinSpeakerAtBothWidths`.

| Measure | Observed result |
| --- | ---: |
| Methods passed | **10/10** |
| Failures / errors / skips | **0 / 0 / 0** |
| Fresh JVM batches | 3 |
| Wall time | 80.188 seconds |
| Test time | 68.116 seconds |
| Repository inputs unchanged | 384/384 |
| Host inputs unchanged | 6/6 |
| Exact selected-method coverage | PASS |
| Reruns | None |

The three new card expectations produced **12 actual visible-card checks** across two widths and two starting layouts. The complete possessive base meanings appeared. The skins' reply note appeared, and the stale people-speaking note was absent. Selected Arabic identities, singleton underlines, detail identities, base lines and contextual meaning lines were checked.

The complete Para 24 traversal passed at each width: **175 ayahs, 2,520 body Arabic targets, 8 opening targets, and 5,335 Hindi targets**. It includes expanded Hindi taps, Arabic taps starting from another selection, and fresh Hindi long presses in both layouts.

Receipts are retained under `tests/native-focused/`: exact commands, before/after input hashes, aggregate results, batch receipts, Surefire XML/text and raw Maven output. Maven logs are stored losslessly as gzip archives, with original and compressed SHA-256 values in `maven-log-archives.json`.

Aggregate result SHA-256: `7cb0c52e7bc751967661f1cebe5f24747739909b36fef986a1241da12a6999f1`.

## Full CI requirement

All **233 inherited native method bodies** and existing helpers remain unchanged; the new card regression gives **234 total methods**. The Python validation file retains all **110 cases** unchanged. No fixture successor overlay was needed.

The follow-up PR must pass the complete API 35 native suite, offline rebuild and evidence checks, Android debug and release builds, lint and release bundle. The PR checks and native artifact identify the exact tested commit and complete method inventory. The focused result above is recorded separately from that full run.
