# Para 20: complete fresh Arabic–Hindi reread and precise word selections

This review covers **27:56–93, 28:1–88 and 29:1–45**: all **171 ayahs**, **2,554 body words**, **8 opening Bismillah words**, and **416 compiled reading clauses**. The readings started from accepted `main` commit `23dc4622397386c1f2b3b559bd116190f7648ad6`, tree `ea05a41690cf500a7b866c89b3c25eba6eb60b8c`. During integration, Para 29 PR #176 landed as `d11874a4b6bab6253733fcbd065a08bb7f6c1a7a`, tree `b56a42dca93a3f3ac60b7ba1e9b666061503c608`. The final preservation baseline is that newer accepted commit. All nine Para 20 input packs are byte-identical between those two baselines; the reading evidence and the 63 reviewed source successors remain valid.

The publication changes **63 source ayahs**, including **7 full Hindi paragraphs**, **92 effective word cards**, and **33 standalone base meanings**. The edition becomes **1.3.73**. Arabic, the preceding boundary at 27:55, the following boundary at 29:46, and all other ayahs are preserved. No production selection algorithm is changed: the corrections repair the authored content and exact ownership consumed by the existing Android reader. The incoming Para 29 reader continuation implementation, its 224-test native baseline, its revised fixtures and its metadata are preserved. The combined native suite has 229 methods. Both the earlier Para 25 audit and the incoming Para 29 audit remain in manifest history.

## What was read

Three primary readers independently covered the assigned ranges without skipping unchanged ayahs:

| Range | Ayahs | Arabic body words | Compiled clauses | Individual reading record |
| --- | ---: | ---: | ---: | --- |
| 27:56–93 | 38 | 476 | 80 | [An-Naml](reading-naml.json) |
| 28:1–88 | 88 | 1,430 | 227 | [Al-Qasas](reading-qasas.json) |
| 29:1–45 | 45 | 648 | 109 | [Al-Ankabut](reading-ankabut.json) |
| **Total** | **171** | **2,554** | **416** | |

Each primary reader inspected the Arabic words, complete easy Hindi, every clause, individual base/context meanings, teaching notes, and both primary and shared Hindi owners. The integrating reader separately read the complete 171-ayah range, every Arabic word, the full Hindi, the base/context cards, the clauses and ownership, substantive custom notes, and every changed note. Repeated generic template notes are not claimed as separate independent semantic readings. The root reading record includes the retained interpretation decisions and findings sent back for independent assessment.

All 63 revised rows were reread against their predecessors, including exact changed fragments, base meanings, contexts and notes. The Qasas reader additionally cross-reviewed all 12 Naml and 16 Ankabut changed rows. The final acceptance receipt binds the source, compiled runtime and expanded export of every changed ayah by hash. Automated checks are used to verify the reviewed decisions, never to claim that a script has performed a semantic reading.

## Main Hindi changes

| Ayah | Correction | Reason |
| --- | --- | --- |
| 27:88 | **ठहरा हुआ** → **ठहरे हुए** | Natural Hindi plural agreement with mountains; the explained judgment-day context is preserved. |
| 28:21 | **डरता हुआ, चारों ओर देखता** → **डरते हुए, चारों ओर देखते हुए** | Completes the participial phrase naturally while retaining fear and watchfulness. |
| 28:73 | **उसके फ़ज़्ल में से रोज़ी** → **उसकी मेहरबानी से रोज़ी** | Uses familiar Hindi and explains the contextual livelihood sense of bounty. |
| 29:8 | **जो तुम करते रहे थे, तब मैं तुम्हें वह बता दूँगा।** → **तब मैं तुम्हें बता दूँगा कि तुम क्या करते रहे थे।** | Restores a natural order for the future informing action and its content. |
| 29:18 | **साफ़ तौर पर पहुँचा देना** → **साफ़ तौर पर पैग़ाम पहुँचा देना** | Gives the conveying action its understood message in ordinary Hindi. |
| 29:33 | **अपने को बेबस पाया** → **खुद को बेबस महसूस करने लगे**; **डरिए … होइए** | Repairs the shared-subject grammar and matches the existing respectful आपको/आपके address. |
| 29:44 | **सच्चे उद्देश्य के साथ** → **सही मक़सद से** | Keeps the accepted purpose reading in more natural wording; the base meaning still records सच्चाई के साथ. |

The remaining edits concern word cards, explanations, exact selection ownership or punctuation. They do not rewrite complete ayah meanings. Exact before/after rows and individual reasons are in [changes.json](changes.json), and every effective card change is in [word-card-transitions.json](word-card-transitions.json).

## Selection decisions

**Shared Hindi grammar keeps separate Arabic words.** A final को, की or के can apply to several coordinated nouns. Only that grammatical fragment is shared; tapping the first noun never selects a neighboring noun. Examples include 27:60, 27:63, 28:3, 28:6, 29:23, 29:38, 29:39 and 29:44. Hindi reverse selection keeps one explicit primary Arabic owner, so a shared fragment does not ambiguously underline several words.

**Real attached pronouns are not lost.** A single Hindi मैंने/हम/वे/वह or a relative जिन/जिस/जिन्हें can express both an explicit Arabic pronoun and an inflected verb or attached suffix. The fixes share only the corresponding Hindi pronoun: for example 27:68, 27:76, 27:86, 28:16, 28:29–33, 28:52–53, 28:58, 28:63–64, 28:83, 29:8, 29:10, 29:23–26, 29:40 and 29:43. Emphasis such as यक़ीनन, ही or तो stays with its own word unless the specific construction justifies sharing it.

**Neighboring meanings are separated.** In 28:45, लंबा belongs to the prolonging verb فَتَطَاوَلَ and समय to الْعُمُرُ. In 28:59, كُنَّا no longer selects तबाह: it shares only the auxiliary करते in the natural Hindi phrase. In 28:76, बोझ belongs to the burdening verb لَتَنُوأُ, while the keys remain with مَفَاتِحَهُ. In 28:78, هُوَ is a pronoun and no longer teaches थे as its context meaning. In 28:82, the change of state लगे belongs to أَصْبَحَ and कहने to يَقُولُونَ. In 29:6, the conditional return-वह belongs to وَمَن, not the restriction particle فَإِنَّمَا.

**Supplied Hindi is explicitly explained.** Eight existing याद करो fragments are grammatical explanations without a separately written Arabic remembering verb: 27:83, 27:87, 28:62, 28:65, 28:74, 28:76, 29:16 and 29:28. They remain visible, receive a clause explanation, and become neutral instead of selecting a day or proper name incorrectly. The three already accepted supplied verbs at 29:36, 29:38 and 29:39 remain neutral. The exact inventory is eleven fragments; this is not a general exception for other untranslated words.

**Cards distinguish literal and contextual forms.** Preposition/pronoun bases such as उनके लिए, मेरे लिए, तुम्हारे लिए, उसके लिए and हमारे लिए are kept separately from natural possessive or wish constructions. Old notes referring to Hindi fragments that no longer existed have been corrected. The valid explanation in 29:11 that divine knowledge does not imply previous ignorance, and the explanation of hypocritical profession of faith, are retained along with the corrected word-specific notes.

## Verification

The live integration guard authenticates the accepted baseline tree, exact reviewed source successors, all source/runtime/export layers, the complete 171-ayah inventory, 2,554 individual complete word cards, the eleven documented neutral fragments, manifest history and compiler metadata. It rejects source or generated changes outside the reviewed rows. The compiler's executable logic is unchanged.

The native harness uses production `QuranText`, `LinkedAyahTranslation`, `ReadingAlignment` and `EasyHindiStore` under **Robolectric, Android API 35 native graphics**. It exercises widths **360 and 510**, collapsed and expanded Hindi, clear and different-word-selected states, and Hindi tap and long press. Para 20's full traversal now receives the stronger fresh-gesture checks already used for other reviewed paras. Independent fixtures additionally check exact forward Hindi characters, deterministic reverse Arabic owners, visible base/context/note cards, the opening words, and neutral supplied text with clear, selected and pinned states.

The immutable 1,527-case Para 17–20 fixture remains intact. Only explicitly recorded stale expectations receive exact reviewed successors through an authenticated overlay. All cases, Arabic identities, note assertion types and reverse assertion types remain present. Three inherited native test bodies have narrow recorded changes: the corrected 27:76 full selection, the revised 28:73 मेहरबानी phrase with रोज़ी preserved, and loading that exact overlay with the real opening clauses for Surahs 28 and 29. The latter matters for 29:1: its sole body word must still be tested after selecting a different visible Bismillah word. The initial CI run exposed that the older fixture constructor omitted those opening targets; the setup is corrected while every semantic expectation remains unchanged. One inherited Python test receives the eight exact new neutral fragment identities. All other inherited test bodies remain unchanged.

The previous Para 25 publication guard and its tests remain unchanged and are replayed in their authenticated accepted worktree. Earlier Para 27 historical replays remain required. Current Para 25 and Para 27 semantic fixtures also run on the live tree. This prevents a Para 20 change from silently weakening or discarding earlier review evidence.

Run the local gates with:

```sh
python3 tools/build_easy_hindi.py
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
python3 docs/easy-hindi-reviews/juz-20-fresh-reread-2026-12-09/verify_integration.py
python3 docs/easy-hindi-reviews/juz-20-fresh-reread-2026-12-09/test_integration.py
python3 docs/easy-hindi-reviews/native-reader/test_run_all.py
```

The repository workflow additionally performs the unchanged offline content checks, historical replays, full native reader suite and Android build checks. A complete successful CI run on the final reviewed head is required before merging. This report does not claim a physical-device run or human scholarly certification.

## Evidence

- [Exact source transitions](changes.json)
- [Every changed effective word card](word-card-transitions.json)
- [Completed independent root reading](reading-root.json)
- [Final changed-row acceptance](final-cross-review.json)
- [Literal selections](native-literal-cases.json), [reverse owners](native-reverse-cases.json), [word cards](native-card-cases.json), [neutral gestures](native-neutral-cases.json)
- [Inherited fixture transitions](native-fixture-transitions.json) and [exact test method transitions](test-input-transitions.json)
- [Preserved metadata history](latest-audit.json) and [consulted sources](sources.json)

The canonical Arabic is the repository's unchanged Tanzil Uthmani text. Morphological source consultation and context checks are recorded with direct links. Accepted contextual interpretations were retained where the existing notes explain them; this review is not a new translation or an exclusive theological reading.
