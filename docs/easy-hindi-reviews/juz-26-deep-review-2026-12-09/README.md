# Para 26: fresh Arabic, easy Hindi and reader review

Review date: **2026-12-09**. Accepted starting commit:
`78d1f837bf302a1491d2b22427d06a97987ff960`.
Hindi edition after this review: **1.3.70**.

## Exact scope and reading record

The scope is **46:1 through 51:30**, comprising **195 ayahs and 2,612 Arabic
body words**, with **24 opening Bismillah words** displayed before the six
surahs. The canonical Arabic text is preserved. The second half of surah 51,
beginning at 51:31, belongs to Para 27 and is preserved.

| Range | Ayahs | Arabic body words | First reader | Independent second reader |
|---|---:|---:|---|---|
| 46:1–47:38 | 73 | 1,182 | audit_46_47 | audit_48_49 |
| 48:1–49:18 | 47 | 907 | audit_48_49 | audit_50_51 |
| 50:1–51:30 | 75 | 523 | audit_50_51 | audit_46_47 |

Both readings covered every Arabic word, the complete Hindi paragraph,
individual clauses, each word card's base meaning, contextual meaning and
visible explanation, and primary/shared/continued Hindi ownership. The lead
also reread all Arabic and main Hindi paragraphs and reviewed the corrections.
The per-ayah reading ledgers distinguish these readings from mechanical checks.
Prior audit reports were not used as proof that the current wording was correct.

## Meaning and everyday Hindi

The changes include these concrete repairs:

* **47:4 — الوثاق:** the Hindi now explicitly says **क़ैदियों के बंधन**.
  The noun denotes the bonds; **फ़शुद्दू** supplies the instruction to tighten
  them. Selecting the noun must not show only the prisoners or absorb the verb.
* **46:15–16:** clearer **जन्म दिया**, natural case markers for the bestowed
  blessing, and **माफ़ कर देंगे**. The corresponding cards and links follow
  the revised sentence.
* **48:11, 48:16, 49:14:** the unfamiliar **बदू** is replaced with
  **देहाती अरब**, with a visible explanation of the desert/rural Arab group.
* **48:20:** war gains are expressed with **लड़ाई में मिलने वाले माल** and
  matching Hindi agreement. **49:15** uses **अपना माल … लगाकर** naturally.
* **50:7:** the context of growing plants is explicit in **हर तरह के सुंदर
  पौधे**, replacing a vague reference to things.
* **51:19:** **रोज़ी न पाने वाले** explains deprivation; the note includes
  needy people who do not ask, without restricting the expression to them.

Established terms such as हिकमत, तक़वा and बैअत retain clear contextual
explanations. A defensible interpretive alternative was not rewritten merely
to make it agree with another translation. For example, the explanation at
47:17 clarifies that understanding how to follow the right path includes
acting on it, rather than merely possessing information.

`changes.json` records the final source changes. `text-cases.json` freezes the
complete revised paragraphs; the word/card cases separately check lexical
and contextual meaning.

Final change totals are **100 ayahs**, including **14 main paragraphs** and
**192 effective word cards**. Many other changes are precise pronoun/case
sharing or the separation of an understood predicate from a written word.

## What a tap means

Every Arabic body link in this para has one word identity. Arabic selection
highlights exactly its reviewed Hindi characters, including non-adjacent and
shared pieces. Hindi selection uses its reviewed primary Arabic owner. These
are distinct checks: sharing a Hindi pronoun between two Arabic words does
not allow its reverse tap to choose an arbitrary neighbor.

Repeated personal pronouns such as **हमने**, **तुम** and **वे** are shared
where one written Hindi pronoun realizes the person in more than one Arabic
word in the same reading clause. Conjunctions, verbs and whole noun/relative
phrases are not swept into that shared span. Meaningful sentence boundaries
are preserved; an implicit subject in a later clause is explained in its card.

Some complete Hindi predicates explain an omission in the Arabic sentence.
They are explicitly documented as supplied text, with no fabricated local
Arabic owner. Examples include the conditional answer at 46:10, the
remembering instruction at 46:29, the benefit predicate at 47:18, the implied
predicate at 47:21, the understood actions/condition at 48:20 and 48:25, and
the understood return/exit at 50:3 and 50:44. Their exact inventory is in
`neutral-cases.json`. Taps and holds on these fragments must preserve the
existing selection and pin state and emit no false word-selection callback.

Three genuine previous-ayah continuations remain exact:

| Displayed ayah | Continued Hindi | Actual earlier word |
|---|---|---|
| 46:25 | वह आँधी | 46:24 word 15 |
| 48:19 | भी इनाम में दिया | 48:18 word 17 |
| 51:21 | निशानियाँ हैं | 51:20 word 3 |

The preserved **49:11** repeated **मज़ाक़ उड़ाएँ** refers to the earlier
**يسخر** in the same clause. At **51:23**, **مثل** owns **उतना / जितना**,
while the emphatic **ما** owns **ही**.

## Independent expectations and executable checks

The literal fixtures specify exact visible Hindi characters for Arabic
selection. Reverse fixtures independently specify the Arabic word for each
Hindi target. Card fixtures specify base/context meaning and an explanatory
note excerpt. Neutral fixtures specify the complete supplied fragment,
its exact refined clause, its visible grammatical explanation, and two
independently chosen seed selections.

`verify_semantics.py` checks every scoped row against the canonical Arabic,
fresh authored-data compilation, both shipped data formats, gap-free
singleton links, visible word meanings, the independent fixtures, and the
complete neutral/continuation inventory. `test_semantics.py` deliberately
introduces wrong primaries, lost sharing, stale cards, missing ayahs, false
neutral owners and wrong continuation destinations and requires rejection.

The production Android reader is exercised by Robolectric 4.16.1 with native
graphics on Android API 35 at **360 px and 510 px**. The full Para 26 traversal
tests each Arabic body/opening word from clear and previously selected
states, and every local Hindi lexical target with fresh taps and long presses
in collapsed and expanded layouts. It checks exact Arabic underlines, Hindi
paint, word identity, card meaning, visible word/clause explanations and pin
state. Focused independent fixtures supplement this traversal, so internally
consistent but linguistically wrong data cannot satisfy the review by itself.

Run the semantic checks after rebuilding:

```sh
python3 tools/build_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
python3 docs/easy-hindi-reviews/juz-26-deep-review-2026-12-09/verify_semantics.py
python3 docs/easy-hindi-reviews/juz-26-deep-review-2026-12-09/test_semantics.py
python3 docs/easy-hindi-reviews/juz-26-deep-review-2026-12-09/publication.py
python3 docs/easy-hindi-reviews/juz-26-deep-review-2026-12-09/test_publication.py
```

The native suite uses the existing `native-reader/prepare.py` and
`native-reader/run_all.py` workflow. Every pre-existing native test is retained.
The complete CI suite remains required before merge. Test execution evidence
is recorded in `validation.json`, including hashes of the tested inputs.

### Local results on the final authored data

| Check | Observed result |
|---|---|
| Complete Hindi rebuild | All 6,229 authored ayahs and 7 existing Fatiha ayahs pass |
| Independently authored Para 26 case entries | 539 pass: 173 literal, 159 reverse, 176 card, 13 neutral, 17 paragraph/summary, 1 clause |
| Semantic corruption tests | 16 pass |
| Existing and updated Hindi validation tests | 111 pass |
| Offline integrity and core checks | Pass, including 163 core checks |
| Native Para 26 and neutral compatibility run | 7 tests pass, no failures/errors/skips |
| Native inherited fixture run | 5 tests pass, no failures/errors/skips |

The 539 executed entries contain **535 distinct cases**: four reverse
expectations were recorded twice during the iterative reading. They are
retained as authored evidence and are not counted as additional unique coverage.

At each native width, the complete Para 26 traversal verified **195 ayahs,
2,612 Arabic body words, 24 opening words and 5,807 local Hindi lexical
targets**. Both Hindi layouts and fresh tap/hold gestures passed. The
**43 supplied Hindi lexical targets** additionally passed **860 gestures**
covering both widths, five selection states and both gesture types. The
three earlier-ayah continuations passed their exact destination checks.

## Preserve previous reviews and other paras

`fixture-migrations.json` records every changed inherited Para 26 expectation,
including its exact old/new values and semantic reason. No old case is
deleted and no expectation outside this para is changed. An old test for a
newly identified supplied predicate remains a test of the same Hindi target;
it now requires no false Arabic selection.

The new publication contract authenticates the accepted baseline Git tree,
freezes the reviewed source/evidence changes, preserves all other content
and existing tests, and permits only the new review metadata in the builder.
Earlier sealed publication checks run unchanged on an authenticated detached
clone of their accepted snapshot. Current semantic checks and the full reader
suite continue to run against the live candidate. This retains historical
evidence without reblessing old incorrect Para 26 wording as current truth.

## Sources and limits

The local Tanzil Uthmani text supplies the unchanged canonical Arabic and
word positions. Targeted grammatical questions were checked against primary
grammatical/tafsir sources, including:

* [Quranic Arabic Corpus: 46:29](https://corpus.quran.com/grammar.jsp?chapter=46&verse=29), understood remembering instruction.
* [Quranic Arabic Corpus: 47:18](https://corpus.quran.com/grammar.jsp?chapter=47&verse=18), omitted predicate.
* [Al-Baghawi: 47:21](https://quran.ksu.edu.sa/tafseer/baghawy/sura47-aya21.html), omitted opening predicate.
* [Quranic Arabic Corpus: 48:20](https://corpus.quran.com/grammar.jsp?chapter=48&verse=20), implied action governing the purpose.
* [Quranic Arabic Corpus: 48:25](https://corpus.quran.com/grammar.jsp?chapter=48&verse=25), conditional and purpose construction.
* [Quranic Arabic Corpus: 50:3](https://corpus.quran.com/grammar.jsp?chapter=50&verse=3), omitted return and separate following statement.
* [Quranic Arabic Corpus: 50:44](https://corpus.quran.com/grammar.jsp?chapter=50&verse=44), speed as a circumstantial description.
* [Quranic Arabic Corpus: 51:23](https://corpus.quran.com/grammar.jsp?chapter=51&verse=23), comparison and emphasis.

The reading ledgers include further targeted source references. This is an
AI content and software review, not a human scholar's certification. Native
automated layout/gesture tests do not claim physical-device or human-finger
testing.
