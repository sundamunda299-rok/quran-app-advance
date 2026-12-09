# Para 19: fresh Arabic/Hindi and reader review

Reviewed on 2026-12-09 against accepted main
`23dc4622397386c1f2b3b559bd116190f7648ad6`.

The review covers every ayah of Para 19, from 25:21 through 27:55.
It corrects **35 source rows**, including **9 main Hindi paragraphs**
(one of those is a closing quotation mark). The canonical Arabic is unchanged.

| Surah and range | Ayahs read | Arabic body words | Corrected source rows |
| --- | ---: | ---: | ---: |
| Al-Furqan, 25:21–77 | 57 | 618 | 15 |
| Ash-Shuara, 26:1–227 | 227 | 1,318 | 13 |
| An-Naml, 27:1–55 | 55 | 675 | 7 |
| **Total** | **339** | **2,611** | **35** |

The eight opening Bismillah words before Surahs 26 and 27 were also reviewed
and exercised by the native reader tests.

## Reading method and evidence

Two independent content reviewers read the assigned ranges ayah by ayah, using
the canonical Tanzil Arabic, authored Hindi, clauses, effective word cards,
base/context meanings, explanatory notes and primary/shared Hindi owners.
The root reviewer separately read the complete 339-ayah effective layer with
the archived Saheeh translation for comparison, then reread all 35 changed
generated rows in full. Clipped output was reread in smaller ranges.

The per-ayah records are in [reviewer-furqan-naml.json](reviewer-furqan-naml.json)
and [reviewer-shuara.json](reviewer-shuara.json). The independent second reading
and final row identities are in [root-reading.json](root-reading.json).
[changes.json](changes.json) contains every complete before/after source row
and its reason. These records document AI source comparison and actual test
execution separately; they do not claim formal scholarly certification.

Supported interpretive alternatives were assessed in context. In particular,
the existing readings at 25:22, 25:50, 25:59, 25:77, 26:200, 26:223 and
27:8, 27:12, 27:25, 27:41–43 were retained with their explanatory notes.

## Main Hindi changes

| Ayah | Previous wording | Corrected wording or punctuation |
| --- | --- | --- |
| 25:63 | विनम्रता से | बिना घमंड के |
| 25:68 | जिस जान को मारना | जिस जान को लेना |
| 26:51 | क्योंकि ईमान लाने वालों में हम सबसे पहले हुए हैं | क्योंकि हम सबसे पहले ईमान लाए हैं |
| 26:97 | खुले भटकाव में थे | साफ़ तौर पर गलत राह पर थे |
| 26:101 | गहरा दोस्त | क़रीबी दोस्त |
| 26:110 | Noah's speech lacked its closing quotation | इसलिए अल्लाह से डरो और मेरी बात मानो।” |
| 26:215 | नरमी और विनम्रता से | नरमी से और बिना घमंड के |
| 27:19 | जो तूने मुझ पर और मेरे माँ-बाप पर की है | जो तूने मुझे और मेरे माँ-बाप को दी है |
| 27:33 | सोच लीजिए, क्या हुक्म देती हैं। | तो आप सोच लीजिए कि क्या हुक्म देंगी। |

The matching clauses, word meanings and Hindi ownership were updated together.
The nine independently specified complete paragraph expectations in
[text-cases.json](text-cases.json) include punctuation and are checked in the
authored, runtime and expanded layers.

## Meaning and selection corrections

- **25:31, 25:56, 25:66, 25:75, 25:76:** narrow shared Hindi endings such as
  `के लिए`, `वाला`, `की`, `जगह` and `के साथ` now serve both relevant Arabic
  descriptions. Neighboring content words remain separate.
- **25:39 and 25:55:** shared `हमने` and `उन्हें` now include the second Arabic
  verb's explicit subject/object suffix.
- **25:64, 65, 67, 68, 72, 73, 74:** the note for `والذين` now explains that
  these are further qualities of the same servants of the Most Merciful from
  25:63. The old generic note incorrectly suggested a different group.
- **26:44, 26:49, 26:79, 26:220:** restored the precise shared pronouns
  `अपनी`, `हम`, `तुम्हारे`, `मुझे` and `वही`, including their visible word cards.
- **26:136:** the note for `الواعظين` points to its own `नसीहत देने वालों`,
  rather than the earlier verb's `नसीहत दो`.
- **26:137:** the main text already uses the chosen `خُلُق` ancestral-custom
  reading. Its note now consistently refers to the people's own inherited
  practices. It no longer mixes in the alternate old-tales interpretation of
  Hud's message. The primary comparison is
  [Al-Tabari, 26:137](https://quran.ksu.edu.sa/tafseer/tabary/sura26-aya137.html).
- **26:183:** `تعثوا` includes the shared `बिगाड़ फैलाते हुए` as well as `फिरो`;
  its selection no longer suggests mere wandering.
- **26:227:** `होने` belongs to the passive `ظُلِمُوا` as well as the preceding
  nominalizing `ما`. The card preserves **being wronged**, rather than doing wrong.
- **27:10 and 27:29:** the first-person pronoun in `إني` shares only `मेरे`.
  The separate relation `पास` is not added to that selection.
- **27:16:** `لهو` includes `यही … तो`; the repeated pronoun is shared with
  `هذا`, while the following description stays separate.
- **27:42:** `كأنه` owns `लगता है … यह`, and `هو` owns `वही है`.
  Both written Hindi pronouns were previously assigned to `هو`. The
  [Quranic Arabic Corpus analysis](https://corpus.quran.com/wordmorphology.jsp?location=(27:42:7))
  identifies the attached pronoun in `كأنه`.
- **27:49:** only `क़सम` is shared between the oath-taking verb and `بالله`.
  `खाओ कि` stays with its own verb.

The five genuine previous-ayah continuations at 26:30, 58, 134, 148 and 219
retain their exact original Arabic target. Their Hindi is not attached to an
unrelated nearby word to satisfy a coverage count.

## Executed verification

The unchanged starting data was tested first. The corrected final assets were
then rebuilt and tested separately. See [engineering-review.md](engineering-review.md)
for the runtime behavior, commands and exact distinction between those runs.

| Final local check | Observed result |
| --- | --- |
| Source rebuild and shipped Hindi validation | Complete 6,236-ayah offline Hindi layer; hashes, word ranges and exports pass |
| Standard Hindi validation regressions | 110 tests pass |
| Unchanged `tools/check.py` | 163 core checks, 6,236 ayah coordinates, 77,881 word ranges and all 31,180 archived translation coordinates pass |
| Focused Para 19 gate | 339 ayahs, 390 authored / 467 effective clauses, 3,234 Hindi spans; 35 changed rows / 9 paragraphs |
| Independent expectations | 60 complete Arabic→Hindi cases, 77 Hindi→Arabic cases, 45 word-card cases, 9 complete paragraphs |
| Adversarial gate checks | 8 tests pass, including lost shared owners, adjacent-word leakage, wrong reverse owner, removed notes, missing ayah and closing-quote deletion |
| Corrected-assets native execution | 5 methods pass; 0 failures, 0 errors, 0 skips |
| Retained current Para 24, 28 and 29 gates | All 9 commands and 59 regression tests pass |
| Preceding Para 25 publication gate | Passes unchanged on its authenticated accepted tree |

The final native run uses **Robolectric 4.16.1 with API 35 native text and
graphics**, production Android classes and **360 / 510 px** widths. It covers
every Arabic body/opening word and **5,684 locally owned Hindi lexical targets
per width and layout**, in continuous and expanded layouts, with tap and hold
checks. The five continued fragments contain eight additional lexical runs and
also pass their exact previous-ayah target checks. The retained 1,527 independent
Paras 17–20 expectations pass as part of the same final run.

[final-native.json](final-native.json), [final-native.log](final-native.log) and
[final-native-surefire.xml](final-native-surefire.xml) contain the actual methods,
input hashes and execution results. No physical-device or Android Emulator
session is claimed.

## Integration and preservation

The three authored surah files were rebuilt into the shipped runtime and
expanded exports. Rows outside 25:21–77, 26:1–227 and 27:1–55 are compared with
accepted main and remain unchanged. Production Java, canonical Arabic and the
shared build implementation did not require a change.

The native harness adds three fixture methods and preserves all existing
methods exactly. Fourteen inherited fixture expectations were updated only
where the reviewed meaning or selection changed; complete old/new entries and
reasons are in [legacy-fixture-transitions.json](legacy-fixture-transitions.json).
No inherited fixture was removed or moved to another Arabic word.

The previous publication gate seals a complete repository tree. The workflow
therefore runs that gate unchanged on its authenticated historical tree and
runs the new Para 19 gate on current files before and after rebuilding. Existing
historical checks remain in the workflow. Pull-request CI also runs the complete
226-method native suite and the Android debug/release packaging and lint gates.

Reproduce the focused data checks with:

```sh
python3 tools/build_easy_hindi.py
python3 docs/easy-hindi-reviews/para19-fresh-2026-12-09/verify.py
python3 docs/easy-hindi-reviews/para19-fresh-2026-12-09/test_review.py
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
```
