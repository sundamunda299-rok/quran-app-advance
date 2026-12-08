# Para 25: fresh Arabic, Hindi and bidirectional tap review

Review date: **9 December 2026**. Accepted predecessor:
`78d1f837bf302a1491d2b22427d06a97987ff960`.

The review covers **41:47 through 45:37**, including every intervening ayah.
It changes **37 source rows**, **13 main Hindi paragraphs** and **60 effective
word cards**. The remaining edits concern ownership fragments, contextual
meanings, sentence explanations and summaries. Canonical Arabic and content
outside Para 25 are preserved. The shared surah 41 file retains Para 24's
verses 1–46 unchanged.

## Complete reading coverage

| Section | Ayahs | Arabic body words |
| --- | ---: | ---: |
| Fussilat 41:47–54 | 8 | 144 |
| Ash-Shura 42:1–53 | 53 | 860 |
| Az-Zukhruf 43:1–89 | 89 | 830 |
| Ad-Dukhan 44:1–59 | 59 | 346 |
| Al-Jathiyah 45:1–37 | 37 | 488 |
| **Total** | **246** | **2,668** |

The four opening Bismillahs contribute another **16 Arabic word identities**.
The final Hindi layer has **5,690 local body lexical targets**, **48 opening
targets** and **five continued lexical targets**. There are **no meaningful
unlinked Hindi targets** and no merged neighboring Arabic word groups.

Three primary readers each performed two complete readings of their assigned
Arabic text, main Hindi, clauses, ownership fragments and freshly expanded
word cards/notes. Each ayah has its own recorded semantic and selection
decision. The lead separately read all 246 Arabic/main-Hindi/ownership records
and all changed effective cards. An independent reader then cross-reviewed
all 28 changed rows outside Surah 43; the Surah 43 reader reread every changed
card and note after integration feedback.

These are AI editorial readings, recorded as such. Tests establish alignment,
reproducibility and reader behavior; they do not replace scholarly judgment.
The native tests use Android API 35 and native graphics under Robolectric,
not a physical handset.

## Material repairs

| Ayah | Finding and final decision |
| --- | --- |
| **41:47** | The trailing “सिवा उसके इल्म से” made the negative exception awkward. “उसके इल्म के बिना न कोई फल … न कोई मादा …” retains its scope across fruit emergence, pregnancy and birth. Each negation, verb and exception fragment keeps its own Arabic owner. |
| **41:51** | “नेमत करते हैं” becomes the natural “मेहरबानी करते हैं”; the base card retains the blessing/favor meaning. |
| **42:7, 42:13, 42:15 and related relative clauses** | Repair malformed contextual wording and show separated relative-pronoun fragments accurately. Revelation remains explicit in 42:13. “उस पर जो” and causal/relative particles receive local explanations. |
| **43:5** | Remove an awkward duplicated turning-away construction while keeping the withdrawal of admonition and turning away separately represented. |
| **43:8** | **أَشَدَّ** now selects “ज़्यादा” and “लोगों को”. **بَطْشًا** selects only “ताक़तवर”. The people had incorrectly belonged to the word describing power. |
| **43:43** | Smooth the imperative while retaining “वह्य की गई है”. “जो बात” and “उसे” remain two fragments owned by the same relative word. |
| **43:52** | “तुच्छ” becomes “कम हैसियत वाला”. The note identifies this as Pharaoh's claim. Within “इससे”, “इस” and “से” remain independently selectable; the obsolete old quotation in the pronoun note is also corrected. |
| **43:63, 43:65, 43:79** | Improve relative-clause order, repair the people/relative construction, and complete “पक्का फ़ैसला करने वाले हैं”. Contextual supplied meaning is explained in the card. |
| **44:20** | Express the threatened act as a coherent Hindi nominal clause, retaining “तुम्हारे”, “मुझे” and the stoning action. **أَن** retains base “कि”; its contextual Hindi relationship is explained separately. |
| **44:24** | Use “ऐसी फ़ौज हैं जो डुबो दी जाएगी”, with grammatical agreement and a consistent “फ़ौज” in the sea-route note. |
| **44:39, 45:22** | In the creation context, use “सही मक़सद से”. The base card and note retain the truth/right dimension of **بِٱلْحَقِّ**. |
| **44:7, 45:5, 45:22, 45:27** | Share only the common **का/के/को/की** across coordinated nouns; tapping one Arabic noun cannot highlight the neighboring Hindi noun. |
| **44:49** | Share the single “तू” with the explicit Arabic pronoun while preserving its primary reverse owner. |
| **45:24** | Explain the deniers' statement in context, avoiding a mistaken resurrection reading. The single “हम” belongs to both “मरते हैं” and “जीते हैं” for forward selection; reverse tapping “हम” consistently selects word 7. |

The exact 37 edits, their reasons, complete predecessor/successor rows and all
60 changed effective cards are in [changes.json](changes.json). Main-text
expectations for all 13 changed paragraphs are handwritten in
[main-cases.json](main-cases.json).

## Tap behavior and independent expectations

All 2,668 body Arabic links remain single-word links. A shared grammatical
Hindi fragment may have two justified Arabic owners. Only that fragment is
shared; its neighboring noun or action is not. Reverse taps use the recorded
primary Arabic identity, checked independently of a prior forward selection.

Four continuing source fragments remain unchanged:

| Displayed location | Hindi fragment | Actual Arabic source |
| --- | --- | --- |
| 42:53 | “की ओर,” — two lexical targets | 42:52 word 25 |
| 45:5 | Three occurrences of “में” | 45:4 word 1 |

The fresh cases add **43 complete forward selections**, **42 independent
reverse targets**, **37 base meanings**, **34 contextual note checks** and
**13 complete paragraphs**. They explicitly cover new wording and shared
fragments missing from earlier fixtures. The reverse native helper was
strengthened for the exact Para 25 range: tap/hold tests now also require the
visible Arabic underline and the details card to contain exactly one expected
Arabic word.

All earlier expectations remain. The earlier review families contain **1,153
Para 25 cases**. Exactly six cases needed explained, minimal updates for
41:47's anchor, 43:8's corrected ownership, and 44:39's current phrase. No
case was removed. **940 cases outside Para 25** in those files are unchanged.
The full before/after lineage is [fixture-transitions.json](fixture-transitions.json).

## Verification

The following local checks passed on the final source and generated data:

| Check | Result |
| --- | --- |
| Hindi build and validation | PASS; source/runtime/export agreement |
| Existing Hindi validation suite | **110/110 tests** |
| Fresh Para 25 semantic and scope gate | PASS; 246 readings, 37 exact changed rows, 13 paragraphs |
| Fresh mutation/scope controls | **15/15 tests** |
| Retained live checks for Paras 24, 27, 28 and 29 | **11 commands; 78/78 controls** |
| Para 25/26 inherited gate | **7/7 tests**; also included in the 110-test suite |
| Native reader tests affected by this review | **15/15 tests**, zero failures, errors or skips |
| Earlier accepted publication commands | All three pass on the authenticated accepted tree; the last command includes **30 tests** |

The native run used **360 px and 510 px**, collapsed and expanded Hindi,
forward and reverse interaction, and independent tap/hold cases. Its full
Para 25 traversal covers every body/opening Arabic word and every local Hindi
lexical target. Separate tests cover continued fragments, clause-note display,
short postpositions and both para boundaries. All **371 input hashes** stayed
unchanged during the three isolated JVM batches. The exact 15 methods and
outcomes are recorded in [native-results.json](native-results.json).

The complete **220-method native suite**, offline rebuild, broader checks,
Android debug/release packaging, lint and release bundle remain required in
GitHub Actions before merge. The local 15-method result is not presented as a
complete-suite or physical-device result.

Reproduce the focused data checks from the repository root:

```bash
python3 tools/build_easy_hindi.py
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
python3 docs/easy-hindi-reviews/juz-25-rereview-2026-12-09/verify_review.py
python3 docs/easy-hindi-reviews/juz-25-rereview-2026-12-09/test_review_gate.py
```

## Preservation of earlier review gates

Earlier publication gates authenticate a complete immutable repository
snapshot, including material outside their own para. Exactly three such
commands now replay at their original workflow positions on the authenticated
accepted tree. Current semantic checks continue to run against current data.

The new publication guard checks all **2,704 accepted files and modes**, exact
reviewed successor hashes, the complete new-file inventory and the exact
workflow transformation before and after each replay phase. Only the generated
Quran database digest may vary, and it must match the generated database.
Unlisted changes, redirected paths, dropped gates and stale Python caches are
rejected. See [integration-notes.md](integration-notes.md),
[publication-scope.json](publication-scope.json) and [prior_review.py](prior_review.py).

## Reading records and sources

- [fussilat-shura-review.json](fussilat-shura-review.json): two readings of all 61 assigned ayahs.
- [zukhruf-review.json](zukhruf-review.json): two readings of all 89 ayahs plus the final changed-card rereading.
- [dukhan-jathiyah-review.json](dukhan-jathiyah-review.json): two readings of all 96 ayahs; the lead's later integration additions are separately recorded.
- [cross-review.json](cross-review.json): independent decisions for all 28 changed rows outside Surah 43, including the resolved shared “हम”.
- [final-review.json](final-review.json): final 246-row identities, coverage, exact source hashes and integration additions. This receipt binds the actual readings to the final files; it is not an automated semantic verdict.

The immutable local Tanzil Arabic and archived reference translations were
used throughout. Targeted linguistic questions were also checked against
primary morphology and tafsir sources; their full inventories are in the
primary reading records. Relevant examples:

- [Quranic Arabic Corpus, 43:8](https://corpus.quran.com/wordbyword.jsp?chapter=43&verse=8): comparative and specification-of-power construction.
- [Ibn Kathir, 44:39](https://quran.ksu.edu.sa/tafseer/katheer/sura44-aya39.html): purposeful/right creation in contrast to play and falsehood.
- [Al-Saadi, 45:22](https://quran.ksu.edu.sa/tafseer/saadi/sura45-aya22.html): creation with wisdom and just individual recompense.
- [Ibn Kathir, 45:24](https://quran.ksu.edu.sa/tafseer/katheer/sura45-aya24.html): the deniers' “some die, others live” statement and its relation to denial of resurrection.
