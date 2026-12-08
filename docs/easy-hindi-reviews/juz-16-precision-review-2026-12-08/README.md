# Para 16: reconciled Arabic–Hindi word and tap review

This publication combines the two completed Para 16 reviews, preserves their useful corrections and adds independently checked repairs for precise individual-word selection. It covers **Kahf 18:75–110, all of Maryam 19:1–98 and all of Taha 20:1–135**: **269 ayahs, 2,747 Arabic body words and eight opening words**. The Hindi edition is **1.3.54**.

The accepted Para 16 review was merged as [PR151](https://github.com/sundamunda299-rok/quran-app-advance/pull/151), commit `ae1e0f0353ec198cfe7c187e5ac1bcc74e98a217`. The separately completed precision review is commit `2abfa1a772c07800f036829daa195a827e11058e`. During reconciliation, [PR153](https://github.com/sundamunda299-rok/quran-app-advance/pull/153) published Para 17 and [PR154](https://github.com/sundamunda299-rok/quran-app-advance/pull/154) published Para 14. The integration baseline is therefore **`7c424a436025a85fb3f4b3a94ca7425663fa7b84`**, tree `9f4319cc7b06fd46f2ca426e8af9890069f39048`. Neither update changes the Para 16 source rows. Their source/export/runtime data, expectations, validation tests and publication adapters are preserved exactly; all added native assertions are retained alongside this Para 16 review.

The final merge and full CI results belong to [PR152](https://github.com/sundamunda299-rok/quran-app-advance/pull/152). Earlier successful runs on either parent are historical evidence; they do not replace the required complete run on this combined publication.

## Reading coverage and its limits

The complete original Para 16 reading records are retained. For this reconciliation, the Kahf/Maryam owner read all **134 ayahs and 1,412 Arabic body words**, then reread all **35 corrected complete rows**. The Taha owner reread all **98 rows changed against accepted main**, including the full cards, paragraph, ownership and clause explanations; its other **37 rows** retain the exact accepted-main source identities.

Independent reconciliation reading covers **33 Kahf rows**, **45 Maryam rows through 19:62**, **all 36 Maryam rows from 19:63–98**, and **all 98 changed Taha rows**. Every identified correction was read again on its final source row. The verifier permits inherited reading credit only when the final canonical row hash exactly equals a recorded predecessor reading. All 134 rows different from both prior reviews have distinct actual owner and independent-reader identities plus verse-specific notes; the remaining 135 rows match a recorded predecessor identity exactly.

These are recorded AI readings and independently authored semantic expectations. A JSON comparison or automated traversal is not counted as a linguistic reading. This publication does not claim two additional independent complete readings of every final ayah, a human scholarly certification, or infallibility of translation choices.

The detailed reading records are:

- [Kahf reading and individual row identities](kahf-review.md), [Maryam reading and individual row identities](maryam-review.md), and [Taha reconciliation](taha-review.md).
- [Kahf/Maryam owner acceptance](readings/kahf-maryam-owner-final-reading.json) and [Taha owner acceptance](readings/taha-reconciliation.json).
- [Independent Kahf/Maryam reading](readings/independent-kahf-maryam.json), [independent Maryam tail reading](readings/independent-maryam-tail.json), and [independent Taha reading](readings/taha-independent-final-reading.json).
- [Exact final differences from both parents](readings/reconciliation-differences.json) and [independent engineering review](readings/engineering-review.json).

## What changed

All **16 multiword Arabic groups remaining in accepted main** are now separate individual-word identities. Every Arabic body word has one link and its own literal/context card. The runtime contains **zero grouped Arabic meanings** in Para 16.

| Surah section | Ayahs | Arabic body words | Source rows changed from accepted main | Complete Hindi paragraphs changed |
| --- | ---: | ---: | ---: | ---: |
| Kahf 18:75–110 | 36 | 451 | 29 | 19 |
| Maryam 19:1–98 | 98 | 961 | 68 | 13 |
| Taha 20:1–135 | 135 | 1,335 | 98 | 32 |
| Total | 269 | 2,747 | 195 | 64 |

Source-row changes include word cards, exact ownership and explanatory notes; a changed row does not necessarily mean its paragraph was mistranslated. Paragraph counts also include quotation punctuation. Acceptable alternative synonyms were not treated as objective errors.

### Meaning, cards and Hindi wording

Useful distinctions from both reviews remain present: literal versus contextual prepositions, dual addressees, verbal subjects, completed action, returning pronouns, emphasis, verbal nouns and idioms. All **2,747 shipped word cards** are checked against their reviewed expanded export. The complete source, expanded export and compact runtime agree on the final Hindi paragraph.

Examples of the final corrections include:

- **18:93:** the context card now shows a natural gap in “उन दोनों … इस ओर”; the separate “से” stays with its preposition.
- **18:97:** “भी” belongs to `وَمَا`; the noun for a breach retains “छेद”. The shared plural subject is limited to the actual relevant predicates.
- **19:8:** the completion auxiliary “चुका” belongs to `وَقَدْ`; the reaching verb owns its own “मैं / पहुँच / हूँ” parts.
- **19:58:** the returning relative “जिन” is narrowly shared with the attached-pronoun relation, while “पर” remains relational and the lineage nouns retain their own owners.
- **19:63:** “यही वह” belongs to `تِلْكَ`; “जन्नत है” belongs to the following noun.
- **20:58:** the “हम” card correctly identifies Pharaoh and his side as speakers. It no longer gives an inappropriate divine-majesty explanation.
- **20:73:** the magic noun’s note no longer includes the separate “भी”.
- **20:134:** the following verb has a complete literal base and natural discontinuous context; the first divine “हम” remains separate from the quoted people’s second “हम”.

### Precise forward and reverse selection

Every lexical Hindi segment has an explicit local owner or a reviewed previous-ayah Arabic identity. Punctuation and whitespace do not acquire artificial word meanings. When Hindi writes one pronoun or grammatical word for more than one Arabic element, sharing is restricted to that exact Hindi fragment; emphasis, negation, conjunctions, predicates and neighbouring objects retain their own identities.

The current data contains **5,879 local Hindi body targets and 24 opening Hindi targets**, or **5,903 per width and layout**. Nine additional lexical targets occur in six explicitly reviewed continuation spans. Their previous-ayah Arabic IDs are checked separately. Reverse checks verify a deterministic primary Arabic owner even where a Hindi fragment is legitimately shared for forward highlighting.

The bounded final pronoun screen produced 14 candidates. Each was adjudicated using its actual sentence and referent: six confirmed targets were corrected, while eight candidates were valid oblique forms, relative constructions or different referents. The [recorded dispositions](readings/pronoun-screen-dispositions.json) identify every candidate. The screen itself is not represented as a linguistic reader.

### Clauses, continuations and quotation

The final runtime has **484 clauses**. Dependent clauses, combined instructions and idiom notes retain the necessary sentence context. In **20:80**, words 1–14 form one explicit `keepTogether` clause, allowing the common “हमने” to serve the three coordinated blessings without sharing the first action’s object.

The six inherited continuation spans in **19:13, 19:14 and 19:32** preserve their actual previous-ayah Arabic IDs. The native checks require the remote selection identity, suppress an incorrect local callback, clear unrelated highlights and retain the required pinned state in both collapsed and expanded layouts.

All six accepted continuing quotation ranges remain covered: **20:25–35, 20:36–44, 20:47–48, 20:105–107, 20:117–119 and 20:123–124**. A seventh expectation covers the enclosing **20:46–48** speech. The inner message at 20:47–48 uses its own quotation level, so its close does not prematurely close the surrounding speech.

## Independent expectations and retained lineage

The master fixtures deduplicate exact equivalent cases without discarding the original evidence:

| Expectation | Final cases |
| --- | ---: |
| Complete Arabic-to-Hindi highlighted fragment | 424 |
| Hindi-to-Arabic primary owner | 450 |
| Literal/context card and explanatory note | 351 |
| Clause ranges and required idiom notes | 75 |
| Previous-ayah lexical continuation targets | 9 |
| Continuing quotation ranges | 7 |

All **1,168 original expectations** from the two predecessor reviews are retained or explicitly mapped to a stronger same-ayah replacement with a linguistic reason. Literal and card replacements must retain the original Arabic word. The original accepted-main fixtures remain unchanged; the precision parent’s fixtures and row identities are archived. [case-lineage.json](case-lineage.json) records every mapping.

## Validation and publication guarantees

The native harness uses **Robolectric 4.16.1, Android API 35, native graphics, Android text layout and real dispatched `MotionEvent` taps/holds** at **360 px and 510 px**. It exercises collapsed and expanded Hindi layouts, exact highlights, fresh reverse selections, opening words, continuations and exhaustive reader traversal. This is API 35 simulation; it is not a booted Android Virtual Device or a physical-device test.

The final local focused receipt is [tests/reconciliation-focused.json](tests/reconciliation-focused.json). It passed **7/7 methods**, with **zero failures, errors or skips** and all **259 input hashes unchanged**, in **115.649 seconds** on the combined Para 14 and Para 17 integration baseline. The earlier pre-correction, pre-Para-17 and pre-Para-14 receipts are retained only as historical intermediate evidence, with their own original input hashes.

The [local data/core receipt](tests/local-data-gates.json) records all **23 commands passing**, including **95 Hindi regression tests, 36 current review controls, 20 original Para 16 controls, 21 native-runner controls, seven gloss-mapping tests and 163 core checks**. All retained Para 1–3, 6–7 and 11–13 review gates in the workflow passed. The real Hadith store and Android packaging/lint verification are required from the complete GitHub workflow. A final focused publication-guard rerun covers the additional dual SHA-256/Git-blob preservation binding identified during engineering review.

The merge gate requires **all 169 existing native test methods**, without omission, duplicate substitution, retry concealment or skip. The full run authenticates its inputs before and after and publishes per-batch logs/XML. The workflow also runs Hindi validation and its regression controls, all retained review gates, publication controls, native-runner controls, gloss mapping, core tests, offline Quran/Hadith rebuilding, the real Hadith store regression, core/debug/release lint, Debug APK, Release APK and Release AAB packaging.

### CI rebuild-order correction

The first full CI attempt on this reconciliation exposed a build-order defect in the new preservation gate. `build_content.py` had already replaced the tracked content manifest before the gate authenticated the checkout. Its generated SQLite database was serialized by SQLite **3.46.1**, while the checked-in manifest describes bytes produced by SQLite **3.53.1**.

An [isolated reproduction](tests/ci-sqlite-serialization-diagnostic.json) reproduced the exact failing CI pack digest: `a683dd0a5da0159d9a1250ad99218d6d389e18bc48ab92778629c8fc15751c5a`. The checked-in pack digest is `539bd53ba229e4798968dbb5be79ab591379adadbe3b42b07f1a515a5a243a57`. **Only the manifest’s SQLite digest differs; all seven logical tables, every row, the schema, generated licenses and validation report match.** The original [failed-run receipt](tests/ci-first-attempt-failure.json) records the exact tested tree and the gates not yet reached.

The workflow now rebuilds Hindi alone, runs the complete current Para 16 verifier, all 36 controls and the original 20-control historical replay while checkout identities remain available, and then rebuilds the complete content pack. A `git diff --exit-code HEAD` assertion binds all generated Hindi source/export/runtime bytes to the already authenticated checkout. Every legacy review gate remains in its original post-build order, including the Para 1–2 verifier that needs the generated database. The existing core checks subsequently validate the rebuilt database, its matching manifest, canonical content and all translation coordinates; Hadith, Android packaging and Lint follow. No preservation hash, gate or expected semantic result was relaxed. The [independent build-order review](readings/ci-build-order-review.json) records the exact code and dependency check. A [fresh-checkout replay](tests/fresh-checkout-workflow-replay.json), starting without any generated database and using the same SQLite 3.46.1 serialization as CI, passed all 23 data/core gates plus both Hindi identity assertions in **147.135 seconds**.

The old accepted review remains executable. [historical_review.py](historical_review.py) first authenticates every accepted-main tracked file and every exact current transition, then reconstructs the accepted snapshot and runs the original Para 16 verifier and all its original controls. It authenticates the live checkout again afterward. The new semantic verifier and native tests always use the live data. Historical replay does not mask a failing live source.

Only 15 existing paths are allowed to change from the accepted integration baseline: nine Para 16 source/export/runtime files, two Hindi manifests, the Hindi builder, the native test source, the workflow and the Para 16 publication adapter. Every other accepted-main file is pinned. Within those three surahs, all rows outside Para 16 are preserved, including Kahf 18:1–74. Canonical Arabic and production reader Java code are unchanged. Exact Git tree identities, predecessor bytes, publication transitions, current file hashes and reading identities are authenticated independently of checkout history depth.

The original accepted-main identity/archive for `ae1e0f…` and the intermediate `74f9135…` identity/archive remain intact as intermediate provenance. The current baseline uses separately named immutable identity/archive files for `7c424a…`; both concurrent publications are preserved. The digest chain advances only recognized exact predecessors through the original Para 16 transition, the accepted Para 17 and Para 14 transitions, and this final successor transition.

## Reproduction

```bash
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
python3 docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/verify.py
python3 docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/test_review_gate.py
python3 docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/historical_review.py
python3 tools/check.py
```

The full reader, Android build and lint commands are the checked-in [verification workflow](../../../.github/workflows/verify-offline-content.yml). Run its complete required jobs on the final commit before merging. The authored scope and fixtures are inputs to validation; rebuilding them is not a substitute for passing their fixed expectations.
