# Para 9: fresh Arabic, Hindi and selection audit

**Scope:** Al-A‘raf 7:88–206 and Al-Anfal 8:1–40 — **159 ayahs and 2,487 canonical Arabic words**. Date: 2026-12-09. Source baseline: `0f71b7f554913a80c2bad45e7d4c341e3f794fe4`.

All 159 ayahs received a complete first reading and a second reading by a different reviewer. The review covered the full Hindi paragraph, every Arabic word’s base meaning/context/note, all clauses, and Arabic-to-Hindi plus Hindi-to-Arabic owner traces. **86 source rows changed; 73 were retained.** These are counts of edited ayah records, not 86 mistranslations. Many edits clarify an individual word card while preserving an already sound complete translation.

**Status of this report:** source/export validation, the API 35 native reader checks and the focused regression controls pass. The exact results are recorded in [verification.json](verification.json). This report does not claim physical-device testing or human scholarly certification. Publication is authenticated separately by the Para 9 main-integration gate.

## Coverage and evidence

| Passage | First reader | Independent second reader | Ayahs | Arabic words | Edited rows |
|---|---|---|---:|---:|---:|
| 7:88–127 | A | Root | 40 | 466 | 19 |
| 7:128–167 | B | C | 40 | 836 | 14 |
| 7:168–206 | C | B | 39 | 595 | 19 |
| 8:1–40 | Root | A | 40 | 590 | 34 |
| **Total** | | | **159** | **2,487** | **86** |

[first-reading-ledger.json](first-reading-ledger.json) contains all 159 actual primary-reading decisions and observations, exact baseline/final row hashes, counts and second-reading provenance. The original reading files are preserved unmodified under `evidence/`.

[second-reading-index.json](second-reading-index.json) links every ayah to its actual peer receipt. Root’s second reading of 7:88–127 is **explicitly recorded as a session attestation** covering all 40 ayahs, 466 words, 78 effective clauses and 563 Hindi fragments. There was no pre-existing per-ayah narrative file for that reading; this report does not invent one. The other three second readings have preserved per-ayah records.

## What changed

| Measured difference | Count |
|---|---:|
| Edited authored ayah rows | 86 |
| Complete Hindi paragraphs changed | 27 |
| Teacher summaries changed | 4 |
| Effective word cards with at least one changed field | 151 |
| Card base-meaning fields changed | 118 |
| Card contextual-meaning fields changed | 61 |
| Card explanation fields changed | 147 |
| Ayah rows with changed Hindi fragment arrays | 34 |
| Ayah rows with changed primary/shared owner arrays | 17 |

The fragment-array counts include wording, ordering and segmentation changes; they are not counts of faulty links. A card can change in several fields. [change-ledger.json](change-ledger.json) gives **all 86 rows**, exact before/after paragraphs and summaries, per-word card differences, complete changed selection-fragment lists, rationales and reversible field patches. Every patch was applied back to its baseline row in memory and reproduced the final row exactly.

### Corrections with direct meaning or tap consequences

- **7:113:** distinguish emphatic `إِنَّ` from conditional `إِنْ`. Conditional `अगर … तो` belongs to word 8; emphatic `ज़रूर` belongs primarily to word 5 and is shared with the emphatic prefix on the reward word. The complete Hindi paragraph stays intact. The [Corpus word sequence](https://corpus.quran.com/wordbyword.jsp?chapter=7&verse=113) supports this distinction.
- **7:127:** the verb at word 12 is singular. `और वह … छोड़ दे` now points to Moses, distinct from the preceding plural reference to his people; the entire phrase remains on word 12. See the [word morphology](https://corpus.quran.com/wordmorphology.jsp?location=(7:127:12)).
- **7:139, 7:172 and 7:203:** repair exact auxiliary/pronoun/postposition ownership. Hindi `ये / आए हैं` follows `كَانُوا`; `हमें` is legitimately shared with the first-person plural in `كُنَّا`; `के` belongs to the Hindi following construction on `أَتَّبِعُ`. Each Arabic identity remains distinct.
- **8:1, 8:4, 8:7 and 8:28:** preserve conditional particles, shared demonstrative/pronoun expressions, attached pronouns and shared case/list constructions. Sharing a necessary Hindi fragment does not collapse the separate Arabic word cards.
- **8:9:** use the natural verb construction `अपने रब को मदद के लिए पुकार रहे थे`; the addressed Rabb is the object of the call. **8:32** places emphatic `ही` with `सच`. **8:38** uses a clearer relative sentence while retaining the individual benefit/relative/past-time owners.

### Natural Hindi and precise individual cards

Targeted prose repairs include `भूकंप`, `दुख मनाऊँ`, `दिन चढ़े`, `सब्र बरसा`, neutral `समूह`, ordinary `मदद नहीं कर सकते`, complete recalled-event openings and clearer forgiveness/past-action sentences. Existing acceptable prose was retained wherever a card-only correction was sufficient.

Individual cards now separate a literal noun, pronoun, tense or preposition from words supplied by natural Hindi. Examples include serpent/whiteness, covenant, divine plan in context, passive phrasing, pronoun antecedents, plural Arabic verbs beneath a singular Hindi collective noun, and possession/control. Supplied `याद करो` is identified as contextual wording. The latest **7:200 word-10 note** explains divine knowledge in the immediate refuge context and is present in the integrated source.

## Decisions deliberately retained

The review did not force a different established interpretation where the current one was supported. The quotation placement at 7:158, favorable-test reading at 8:17 and persecution reading at 8:39 were reviewed and retained with appropriate local explanations. Suggested `keepTogether` changes for some vocatives were considered but not applied: root and B confirmed that the existing clause split preserves all vocative/action meanings and word identities, making this a layout preference without an identified defect. See [review-resolutions.json](review-resolutions.json) and the corresponding peer receipts.

Public references and local comparison material are listed in [source-references.json](source-references.json). They include canonical Tanzil Arabic, the archived Saheeh English comparison, Quranic Arabic Corpus morphology and named tafsir/translation pages. Interpretation notes are documented as interpretation; automated structural checks are not presented as theological proof.

## Validation and scope preservation

At report assembly:

- All 159 source rows, enriched/refined rows and expanded rows pass production schema validation.
- All 159 compiled baseline rows match their archived baseline exports; all 159 current compiled rows match the current exports.
- All **2,487 base/context/note triples** agree between compact runtime compilation and expanded export; no mismatches remain.
- All **86** current source rows exactly match the latest accepted A/B/C/root proposals, including peer additions.
- All **122 out-of-scope rows** in the touched chapters — 7:1–87 and 8:41–75 — remain exactly equal to baseline in both source and expanded data.
- Canonical Arabic bytes remain unchanged.

[validation.json](validation.json) records counts, affected references, source hashes, checks and remaining gates. The assembly HEAD includes concurrent main-branch work elsewhere; this report does not incorrectly describe those unrelated files as unchanged.

### Executed final checks

The fresh API 35 Robolectric harness executed **27 methods, with zero failures, errors or skipped tests**. It used the actual production Java after the accepted Para 11 and Para 14 merges. At **360 and 510 px**, all **2,487 body words and 4 opening words** passed Arabic taps from both clear and previously selected states. All **5,514 Hindi lexical targets** passed collapsed and expanded-clause selection. Every one of the **2,487 Android-loaded cards** matched its expanded export in base meaning, contextual meaning and local note.

The independent cases passed **78 exact forward selections, 118 reverse-owner cases and 65 exact card cases**. Fresh Hindi taps and holds tested both layouts at both widths. The retained Para 5–10/8–10 fixture families and the complete Para 10 traversal also passed. The incoming Para 14 exhaustive traversal, semantic/continuation checks and two Para 11 displayed-continuation methods passed in the same final 27-method run. The earlier 17-method run is preserved under `tests/before-main14/`. See [tests/native-results.json](tests/native-results.json), the original JUnit XML/log, and [tests/native-inputs.json](tests/native-inputs.json) for executed method names and input hashes.

The data-side verifier independently checks the complete Para 9 source, compilation, export and compact runtime, all **7,461 card fields**, canonical text, **366 preserved neighboring rows across three layers**, and all 261 manual cases. The unchanged pre-review baseline fails **195** of those semantic cases. **17 coherent mutation tests** confirm that successfully rebuilt but semantically incorrect ownership still fails the independent expectations.

Global checks passed **117 alignment tests**, **21 native-runner controls**, **32 parallel-runner controls**, validation of all **6,236 ayahs**, and the unchanged offline/core verifier (**163 core assertions**, canonical corpus and archived translation identity). The parallel-runner synthetic input list now includes only the two new Surah 7 files; no control assertion was removed. Full repository publication and inherited historical checks are authenticated by the separate [main-integration gate](../juz-09-main-integration-2026-12-09/README.md).

## Files

- `first-reading-ledger.json`: 159 primary decisions, observations and coverage counts.
- `second-reading-index.json` and `evidence/peer-*.json`: actual second-reading evidence with explicit provenance.
- `change-ledger.json`: complete 86-row before/after audit and exact patches.
- `review-resolutions.json`: accepted additions and considered changes that were not warranted.
- `source-references.json`: reference URLs and local source paths.
- `validation.json`: completed data checks, preservation evidence and pending native/publication gates.
- `evidence-inventory.json`: hashes of the preserved raw receipts and final proposal inputs.

## Concurrent main integration

Para 11 (`0e6b6c88`) and then Para 14 (`590a4296`) reached main during this review. Their accepted data and production reader changes were preserved; the final edition is **1.3.90**. The final Para 9 successor uses the published Para 14 tree as its whole-repository baseline, preserving all 299 accepted native method bodies and adding four Para 9 tests (303 total). The original 0e6 pre-review negative baseline remains valid because Para 14 leaves chapters 7–8 and canonical Arabic byte-identical.

The final independent integration review is [integration-main14-peer-review.json](integration-main14-peer-review.json). It found no open issues after checking all 3,614 accepted files, 13 explicit successors, all 299 retained native test bodies, 25 inherited workflow argument vectors, and current Para 11/14 semantics. The preceding review and resolved integration findings remain in [integration-peer-review-before-main14.json](integration-peer-review-before-main14.json).
