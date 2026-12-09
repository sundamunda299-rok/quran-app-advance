# Para 23: fresh Arabic–easy-Hindi and bidirectional word review

Date: 2026-12-09. Edition: **1.3.72**.

Accepted predecessor: `23dc4622397386c1f2b3b559bd116190f7648ad6`
(`ea05a41690cf500a7b866c89b3c25eba6eb60b8c` tree).

## Result and exact scope

This review covers **36:28–83, 37:1–182, 38:1–88, and 39:1–31**: all **357 ayahs**, **2,628 Arabic body words**, and **12 prefatory opening words** in Para 23. It changes **37 authored ayahs**, **27 effective word cards**, and **three main Hindi sentences**. All other main Hindi sentences remain identical. No canonical Arabic text or production reader code is changed.

The review found no substantiated reversal of meaning in the main translations. The implemented corrections concern incomplete standalone word meanings, attached pronouns, exact Hindi ownership, and three awkward sentences. Valid documented interpretive choices were retained. In particular, the existing interpretation and alternative-interpretation note for **غَسَّاق** in 38:57 were not replaced with a new tafsir preference.

| Portion | Ayahs read | Changed ayahs | Changed effective cards | Main sentences changed |
| --- | ---: | ---: | ---: | ---: |
| 36:28–83 | 56 | 9 | 12 | 0 |
| 37:1–182 | 182 | 20 | 6 | 2 |
| 38:1–88 | 88 | 3 | 3 | 1 |
| 39:1–31 | 31 | 5 | 6 | 0 |
| Total | **357** | **37** | **27** | **3** |

The final generated scope contains **374 authored clauses**, **527 runtime clauses**, **3,086 Hindi fragments**, **123 shared-owner fragments**, and **5,670 local Hindi lexical targets**. All body-word links are singletons; no local lexical fragment is unlinked and no Para 23 continuation or neutral lexical fragment is present. These are structural results, not evidence by themselves that a translation is correct.

## What was actually read

Three primary reviewers divided the contiguous scope without gaps. Each read Arabic, full easy Hindi, summaries, every word card's base/context meaning and note, every clause, and all primary/shared Hindi owners. The per-ayah records are in [reading-36.json](reading-36.json), [reading-37.json](reading-37.json), and [reading-38-39.json](reading-38-39.json).

The lead separately read **all 357 Arabic and main-Hindi ayahs**, their summaries, clauses and Hindi owners, all cards/notes in 36:28–83, and every changed card/note after editing and regeneration. The lead reread all changed source rows. Another semantic reviewer independently cross-reviewed all 20 changed Surah 37 rows; see [independent-changed-37-review.json](independent-changed-37-review.json). The main-text and finite-subject rereads are not described as a second complete reading of every unchanged word-card note. [root-reading.json](root-reading.json) records this distinction explicitly.

Automation was used for inventories, reconstruction, exact character ranges, corruption checks, and runtime verification. It was not counted as semantic reading. These are AI reviews; **no human-scholar review or physical-device test is claimed**.

## Corrections

### Main Hindi sentences

Only these three full paragraphs changed. Their complete predecessors and successors, with all word ownership, are in [changes.json](changes.json).

| Ayah | Final easy Hindi | Reason |
| --- | --- | --- |
| 37:112 | और हमने उन्हें इसहाक़ की खुशखबरी दी, जो नेक लोगों में से एक नबी होंगे। | The good news and the description of Isaac as a future prophet now form a normal Hindi relative sentence. |
| 37:150 | या हमने फरिश्तों को औरतें बनाया, जबकि वे गवाह थे? | Move हमने before the object for natural Hindi order; retain the original question. |
| 38:57 | यह है खौलता पानी और पीप; तो वे इसे चखें। | Place the named punishment before the command and explicitly retain the third-person plural subject. |

### Precise ownership and standalone word cards

| Ayah(s) | Reviewed correction |
| --- | --- |
| 36:32 | The restrictive إن / لما construction contributes jointly to ज़रूर. Word 1 now shares that exact fragment; the reverse primary stays word 3. |
| 36:45 | The attached كم of لعلكم contributes तुम. Share only that pronoun with the following passive verb. |
| 36:47 | لِلَّذِينَ card now says वालों से rather than borrowing ईमान from the following آمَنُوا. |
| 36:63 | Restore the तुम subject in كنتم. Split existing तुमसे at तुम/से, sharing only तुम; retain the reverse primary and the original full sentence. |
| 36:74 | Restore the attached هم in لعلهم; share only उनकी with the passive verb. |
| 36:76 | Share हम with नعلم and वे with يعلنون. Keep बेशक, hiding, and conjunction fragments separate. |
| 36:79 | Attach the Hindi relational को to the prefixed ب of بِكُلِّ; خَلْقٍ retains पैदाइश. Both word cards explain their own contribution. |
| 36:81 | عَلَىٰ context is the relation की; remove neighboring creation/ability meanings from that standalone card. |
| 36:83 | Split visible जिसके into जिस → relative pronoun and के हाथ में → بِيَدِهِ. The paragraph remains continuous and unchanged. |
| 37:14, 21, 37, 47, 56, 69, 70, 94, 95, 116, 125, 137, 143, 151 | Share the explicit Hindi subject with the finite Arabic verb that also encodes it. Do not expand ownership to adjacent particles, tense, emphasis, or predicates. |
| 37:56 | Replace broken तुम के क़रीब थे with तुम … करने के क़रीब थे and explain the near-completion sense. |
| 37:98 | Restore इरादा किया / … चाहा in the standalone card; चाल belongs to the following noun. |
| 37:102 | Use जो … वह to represent the two separated Hindi pieces of the same relative construction. |
| 37:112 | Explain एक नबी होंगे as the prophetic description within the good news, without adding another person. |
| 37:159, 180 | Explain अम्मा as उस बात से जो; use ordered ellipses to show its separated Hindi pieces. |
| 38:29 | أَنزَلْنَٰهُ includes the attached object: हमने इसे उतारा. The main sentence already names the book. |
| 38:57 | Word 2 card now explicitly says तो वे इसे चखें. |
| 38:61 | Replace incomplete तो उसकी कर दे with तो उसके लिए बढ़ा दे. The note restores the lexical increase meaning of زِدْ. |
| 39:3 | Share only वे between هُمْ and يَخْتَلِفُونَ. |
| 39:19 | Split जिसके above the correct Arabic relative/possessive boundary. Share only तुम between أَفَأَنتَ and تُنقِذُ; तो क्या stays with the interrogative word. |
| 39:27, 28 | Share only वे with the finite verb; ताकि remains with لعلهم. |
| 39:31 | Share only तुम सब with تَخْتَصِمُونَ; बेशक remains with إنكم. |

### Bidirectional behavior

An Arabic word can contribute several separated Hindi fragments, and one Hindi pronoun can express information present in more than one Arabic word. The review preserves this distinction: Arabic taps include the complete independently reviewed Hindi meaning; Hindi taps and holds retain one exact primary Arabic target. Shared ownership does not make neighboring words selectable.

Examples include 37:21: tapping تُكَذِّبُونَ selects **तुम झुठलाते**, without **थे** or **जिसे**. Tapping Hindi **तुम** still targets the reviewed primary **كُنتُمْ**. In 37:116 only **वे** is shared, while **ही** remains with its emphatic owner. In 36:83 and 39:19, the joined visible word **जिसके** is tested on both sides of the **जिस / के** boundary.

## Sources used for meaning decisions

The review used the repository's archived Tanzil Arabic and word text, Hindi Omari, Urdu Jalandhari, English Saheeh, and the authored easy-Hindi source. The canonical Arabic remains the immutable reference. External checks resolved specific lexical or grammatical questions rather than replacing verse-by-verse reading:

- [36:83 word-by-word morphology](https://corpus.quran.com/wordbyword.jsp?chapter=36&verse=83): relative pronoun and possessive hand phrase.
- [38:29:2 morphology](https://corpus.quran.com/wordmorphology.jsp?location=%2838%3A29%3A2%29): first-person plural subject and attached object pronoun.
- [38:61:7 morphology](https://corpus.quran.com/wordmorphology.jsp?location=%2838%3A61%3A7%29): increase imperative and attached object.
- [38:57](https://quran.com/sad/57): third-person plural command and the offered punishment.
- [37:56 near-completion verb](https://corpus.quran.com/qurandictionary.jsp?q=kwd), [37:98 intention](https://quran.com/ar/37%3A98/tafsirs/ar-tafsir-al-tabari), and [37:112 future prophethood](https://quran.ksu.edu.sa/tafseer/katheer/sura37-aya112.html).

The individual ledgers distinguish reviewer judgments from corroborating references.

## Verification and preservation

`tools/build_easy_hindi.py` regenerates the expanded export and compact Android data from the reviewed sources. The manifest preserves the previous Para 25 audit under `priorJuzTwentyFiveFreshRereadAudit`; existing audit history remains intact.

`verify_integration.py` authenticates the accepted predecessor tree, the exact before/after source rows, independently reviewed successor hashes, generated bytes, evidence files, native/Python test inventories, and metadata. It checks all **411 inherited Para 23 semantic cases** and the new hand-authored literal, reverse and word-card cases. Historical fixture bytes remain unchanged. Only one active inherited assertion needs an explicit transition: 37:21 word 7, from झुठलाते to तुम झुठलाते. Its exact index, identity, predecessor, successor, reason, and original file hash are recorded in [native-fixture-transitions.json](native-fixture-transitions.json).

The previous acceptance gates run against their authenticated accepted snapshots, and the new gate checks the exact reviewed live successor. This avoids treating legitimate Para 23 edits as changes to already accepted Para 25 content. Every accepted file outside the explicitly listed paths remains byte-identical, including all earlier fixture files. In the four touched surahs, all source and generated rows outside this review's changed ayahs remain equal to the predecessor.

`test_integration.py` exercises rejection of unauthorized ayah changes, missing rows, forged review receipts, wrong predecessors, duplicate or unexplained transitions, altered overlay order, neighboring Hindi attachment, and incorrect word cards. The shared Python validation suite retains all inherited tests. The native harness retains all **223 inherited test methods** and adds exactly **three** focused methods for the new literal, reverse and card fixtures.

### Native acceptance requirement

Before merging, the complete GitHub Actions verification must pass for the reviewed head. The Android API 35 Robolectric harness traverses all Para 23 Arabic words at **360px and 510px**, checks Hindi reading/selection behavior in **collapsed and expanded** layouts, and tests reverse tap/hold identities and word-card contents. Independently authored exact-character expectations reject extra neighboring highlights. The existing clause/card regressions remain active.

This report does not label a source-level simulation as physical-phone testing. The workflow result attached to the pull request is the authoritative execution record for the native suite and build checks.
