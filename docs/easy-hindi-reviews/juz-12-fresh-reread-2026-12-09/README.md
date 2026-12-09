# Para 12: fresh Arabic–Hindi reading and exact tap review

**Edition 1.3.85 · 9 December 2026 · 11:6–12:52 · 170 ayahs**

The fresh reading found four ayahs needing small corrections to a word card,
a summary or clause notes. All 170 main Hindi paragraphs retain their wording.
No additional substantiated Arabic/Hindi ownership or clause-boundary defect
was found. The corrections are in the authored source and both generated packs.

Accepted main for this review is
[`3494c42760bf614c649965ddd54f609eb302202b`](https://github.com/sundamunda299-rok/quran-app-advance/commit/3494c42760bf614c649965ddd54f609eb302202b),
tree `70483e2ab008bffa55d3a263612f9bbc5e501463`. This report records new reading
and execution on those inputs and their scoped successor; earlier reports are
retained as historical evidence.

## Corrections

| Ayah | Location | Before | Accepted text and reason |
| --- | --- | --- | --- |
| 11:6 | Two clause notes | हर जीव **का** रोज़ी देने वाला अल्लाह है और उसके हर ठिकाने को जानता है। | **हर जीव को रोज़ी देने वाला अल्लाह है और वह उसके हर ठिकाने को जानता है।** Corrects the beneficiary's case and makes the second subject explicit. |
| 11:62 | Teaching summary | उन्होंने **बाप-दादा की पूजा** छोड़ने से इनकार किया और सालेह के पैगाम पर शक जताया। | **वे बाप-दादा से चली आ रही पूजा पर अड़े रहे और सालेह के पैगाम पर शक जताया।** The Arabic refers to what their ancestors worshipped. |
| 11:62 | Clause note | सालेह की क़ौम ने **पुरखों की पूजा के कारण सच्चाई पर शक किया।** | **सालेह की क़ौम ने बाप-दादा से चली आ रही पूजा छोड़ने की बात पर शक जताया।** Removes the ambiguity that the ancestors themselves were worshipped. |
| 12:5 | Word 8, فَيَكِيدُوا۟, contextual card | वरना वे चलेंगे | **वरना वे चाल चलेंगे** restores the plotting meaning when the verb card is read on its own. |
| 12:34 | Clause note | रब ने यूसुफ़ की दुआ सुनी और **उनकी चाल** उनसे दूर कर दी। | **रब ने यूसुफ़ की दुआ सुनी और उन औरतों की चाल उनसे दूर कर दी।** Makes the feminine plural referent of كَيْدَهُنَّ clear. |

These are **six user-facing editorial corrections**: one card, one summary and
four authored clause-note fields, across **four ayahs**. They require **seven
source JSON leaf changes** because the 12:5 context must be corrected in both
`wordMeanings["8"].contextMeaning` and the corresponding singleton link gloss.
The compact Android card uses that gloss; changing the override alone would
leave the shipped card wrong. Generated split clauses repeat two notes, so
runtime leaf counts differ from authored counts.

The exact old/new fields and reasons are in [corrections.json](corrections.json).
The [final independent cross-review](readings/final-correction-cross-review.json)
read all four final source/runtime/export rows, including every retained card
and owner. It found exactly seven source, eight runtime and two expanded leaf
changes. Main paragraphs, Arabic, Hindi fragments, primary/shared owners and
clause boundaries are unchanged.

## What was actually read

| Range | Ayahs | Arabic body words | Runtime clauses |
| --- | ---: | ---: | ---: |
| Hud 11:6–123 | 118 | 1,846 | 295 |
| Yusuf 12:1–52 | 52 | 847 | 130 |
| **Total** | **170** | **2,693** | **425** |

The opening before Surah Yusuf contributes four additional Arabic words.

The independent Hud and Yusuf readers examined the original Arabic, easy Hindi
paragraphs, base/context meanings, teaching notes, summaries, clauses and
ownerships. The integrating reader freshly reread all 170 paragraphs and
summaries, all 2,693 Arabic tokens and their base/context meanings, all 425
runtime clauses, and the complete primary/shared Hindi segment streams. That
second pass reread every changed note, but does **not** claim a second complete
reading of every unchanged note. A separate technical reader traced all 170
ayahs' Arabic-to-Hindi and Hindi-to-Arabic ownership. The final four edited
rows then received another independent full cross-review.

Actual coverage and per-ayah observations are recorded in:

- [Hud independent reading](readings/hud-independent.json)
- [Yusuf independent reading](readings/yusuf-independent.json)
- [Integrating reader's fresh rereading](readings/root-reread.json)
- [Independent tap/ownership reading](readings/tap-independent.json)
- [Final correction cross-review](readings/final-correction-cross-review.json)

Archived Arabic and attributed translations were consulted for comparison.
Interpretive alternatives were not turned into defects merely because another
wording was possible. For example, the certainty idiom لا جرم in 11:22 and the
question-context card for عَلَيْهِ in 11:39 remain supported in context.

**166 of 170 ayahs (97.65%) needed no edit in this reading.** This is the
proportion left unchanged, not a statistical estimate of translation accuracy.
All 170 main Hindi paragraphs remain unchanged. The review is AI-assisted;
human-scholar review was not performed.

## Exact selection and deliberately neutral Hindi

The current pack contains **5,913 body Hindi lexical targets**, plus **12 opening
targets**, giving **5,925 per width and layout**. Checks run at **360 and 510 px**,
in collapsed paragraphs and expanded clauses. All 2,693 body words and four
opening words have their own tested Arabic identities. The retained data has
70 shared Hindi fragments and 37 genuine phrase links.

At 12:5, the corrected standalone verb card must not absorb the neighboring
noun's painted text:

| Arabic word | Exact Hindi selection |
| --- | --- |
| 8 — فَيَكِيدُوا۟ | वरना वे … चलेंगे |
| 9 — لَكَ | तुम्हारे ख़िलाफ़ |
| 10 — كَيْدًا | कोई चाल |

Thus word 8's complete contextual **card** says “वरना वे चाल चलेंगे”, while
reverse tapping “कोई चाल” still selects word 10. The new native regression
checks the displayed card and actual painted characters, including taps from
both clear and already selected states. It adds 16 reverse tap/hold checks for
the neighboring noun across the two widths and both layouts.

Exactly six lexical fragments remain deliberately neutral: **हमने / भेजा** at
**11:50, 11:61 and 11:84**. Hindi supplies an elided Arabic sending verb there.
Assigning these fragments to وَإِلَىٰ would invent a word meaning. Their gesture
tests preserve the existing selection and reject spurious callbacks. There are
**zero unexplained unlinked Hindi lexical fragments** in this para.

## Executed validation

| Check | Observed result |
| --- | --- |
| Full offline content rebuild | PASS; five archived translations and easy Hindi rebuilt |
| Easy Hindi structural validation | PASS; zero missing ayahs or pending clauses |
| Existing easy Hindi validation suite | **111 tests passed** |
| Live fresh Para 12 verifier | PASS; exact seven fields, deterministic generation and retained semantic cases |
| New scope/preservation controls | **11 tests passed** |
| Current integration gate | PASS; accepted 3,339-file inventory checked |
| Accepted Para 15 verifier through the new wrapper | PASS on authenticated `3494c42` snapshot |
| Final focused production-reader run | **5 passed; 0 failures, errors or skips; 49.437 seconds** |
| New regression against frozen pre-fix assets | Failed on the intended old context, “वरना वे चलेंगे” |

The five final native methods are:

1. `productionTapsForEveryJuzElevenAndTwelveWord`
2. `juzElevenAndTwelveSelectPreciseHindiPhrases`
3. `juzTwelveHindiParticlesSelectTheirArabicWord`
4. `juzTwelveSelectsOnlyTheReviewedHindiFragments`
5. `juzTwelveFreshVerbCardKeepsExactIndependentHindiOwners`

The existing combined traversal additionally covers Para 11. Retained Para 12
expectations include 231 exact selections, 187 reverse-owner cases, 169
card/note cases, 37 clause cases and 29 quotation cases. Reverse fixtures
produce 768 fresh tap/hold checks per width; neutral fragments receive 48
gesture checks. All recorded source, runtime, export, manifest, harness and
production-code inputs remained unchanged during the final run.

See [the final native receipt](tests/native-final/receipt.json),
[JUnit results](tests/native-final/TEST-com.aaris.quran.ReaderHitTest.xml),
[native log](tests/native-final/juz12-native-final.log),
[live semantic counts](tests/native-final/juz12-live-tap-gate.json),
[effective card delta](tests/native-final/juz12-final-card-delta.json), and
[controlled pre-fix failure](tests/native-before/receipt.json).
The valid pre-fix control used frozen baseline assets. An earlier attempt
overlapped a rebuild and failed on asset loading; it is not counted as evidence
that the corrected context was tested.

Native execution uses **production Android code, Robolectric API 35 native
graphics and real MotionEvent events**. It is not a physical-device or Android
Emulator run. The focused local run is not a claim that all 281 native methods
ran locally. GitHub's existing bounded runner discovers and executes the complete
281-method suite, retaining its exact-commit result artifact.

## Preservation and reproduction

The new gate accepts only the exact seven reviewed source leaves and their
generated output. It verifies all source rows of Surahs 11 and 12, including
rows outside Para 12. Builder logic is unchanged; only the edition and new
review metadata differ. Every prior metadata field and `reviewStatus` is
preserved. All previous **280 native test bodies and helper code** remain
byte-identical, with one independently reviewed method added.

Earlier publication gates bind whole historical trees. They now replay in an
authenticated checkout of accepted main, with all original command arguments
retained. The new wrapper checks live content and the accepted snapshot before
and after replay. No historical receipt, test fixture or assertion was edited.
The workflow retains its Android debug/release packaging, lint, full native
suite and two historical replay jobs.

From the repository root, with the accepted commit present in Git:

```sh
python3 tools/build_content.py
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
python3 docs/easy-hindi-reviews/juz-12-fresh-reread-2026-12-09/verify.py
python3 docs/easy-hindi-reviews/juz-12-fresh-reread-2026-12-09/test_review.py
python3 docs/easy-hindi-reviews/juz-12-fresh-reread-2026-12-09/integration.py --current-only
```

For the complete historical replay and all native methods, run the committed
`verify-offline-content.yml` workflow. It prepares and authenticates the required
historical snapshots before disabling networking for content verification.
