# Para 24: fresh complete Hindi and word-selection reread

Date: **9 December 2026**. Easy Hindi edition: **1.3.74**.

Accepted starting commit: `23dc4622397386c1f2b3b559bd116190f7648ad6`.
Accepted tree: `ea05a41690cf500a7b866c89b3c25eba6eb60b8c`.

During verification, main first advanced to `d11874a4b6bab6253733fcbd065a08bb7f6c1a7a` and then to `7200dccee529bcfaae322b8278fa1da0a2737def` (tree `b363fe71b304550cf905cbca053dc980295d014c`). The final integration preserves the latter accepted main, including its Para 29 and Para 20 changes. The three Para 24 source files are byte-identical across these accepted baselines, so the original readings and all reviewed source transitions retain their actual provenance.

## Scope and completed reading

This review covers **39:32–75, 40:1–85 and 41:1–46**: all **175 ayahs**, **2,520 Arabic body-word tokens**, and the **8 opening Bismillah words** for Surahs 40 and 41. Counts use this application's canonical tokenization.

Every ayah received two independent AI readings. The readers examined the actual Arabic, full Hindi, clauses, source links, Hindi primary/shared owners, effective word-card base/context meanings and visible teaching notes. They manually traced Arabic-to-Hindi selections and Hindi-to-Arabic primary targets. Returned readings checked the corrections in their full source records; the final generated cards were then read again. Earlier audit conclusions were not used as a substitute for these readings.

| Range | Ayahs | Body words | First reader | Independent reader | Changed source records | Changed full Hindi paragraphs |
| --- | ---: | ---: | --- | --- | ---: | ---: |
| 39:32–75 | 44 | 651 | `read_surah39` | `read_surah41` | 13 | 3 |
| 40:1–85 | 85 | 1,219 | `read_surah40` | root integrating reviewer | 38 | 12 |
| 41:1–46 | 46 | 650 | `read_surah41` | `read_surah39` | 17 | 1 |
| **Total** | **175** | **2,520** | | | **68** | **16** |

Two teacher summaries also changed, at **39:48** and **40:4**. The remaining changes within the 68 records concern individual card meanings, explanations and precise selection ownership. A changed record is not necessarily a previously mistranslated full ayah.

Across these records, **116 effective word cards** changed: 89 base meanings, 87 contextual meanings and 115 notes. These categories overlap. `word-card-changes.json` records the actual effective-card differences separately from source-row differences.

The six reading ledgers retain a specific entry for every ayah:

- [Surah 39 first reading](reading-039-first.md) and [independent reading](reading-039-second.md).
- [Surah 40 first reading](reading-040-first.md) and [independent reading](reading-040-second.md).
- [Surah 41 first reading](reading-041-first.md) and [independent reading](reading-041-second.md).

`sed`, `rg` and bounded `jq` displays exposed exact stored fields for reading. No script translated, scored or certified the meaning. Truncated displays were reopened in smaller complete sections before being counted as read. Mechanical comparisons, hashes and tests described below verify the implementation of the manually chosen corrections; they do not replace the semantic reading.

## Main corrections

### Complete and natural Hindi

- **39:50:** completed the tense with `थे`, made the relative subject/result readable, and corrected the source of the resumptive `वे`. The attached suffix in `क़ालहा` refers to the statement; it is not the subject represented by that Hindi pronoun.
- **39:62:** replaced the awkward `देखभाल रखने वाला` with `हर चीज़ की निगरानी और देखभाल करने वाला`, retaining creation and guardianship as distinct predicates.
- **39:68:** made the exception grammatical as `सिवा उनके जिन्हें अल्लाह चाहे`. `सिवा` remains on the exception particle and `उनके जिन्हें` belongs to its relative word.
- **40:9:** restored the explicit second-person action in `तो सच में तूने उस पर रहम किया`.
- **40:13:** made the restriction natural: `और नसीहत सिर्फ़ वही लेता है जो उसकी ओर लौटता है।` The negation/exception expression and the relative subject retain individually traced owners.
- **40:35:** rendered evaluative `عند` as `की नज़र में`, matching the sentence's judgment rather than suggesting a physical location.
- **40:62, 40:63 and 40:69:** used natural passive wording such as `कैसे बहकाए जा रहे हो` and `बहकाए जाते हैं`. Cards retain the lexical turning-away sense and explain the contextual rendering.
- **40:66:** made the prohibition read naturally as `मुझे उनकी इबादत करने से रोका गया है जिन्हें…`, with a note for the nominal complement rather than an invented extra Arabic word.
- **41:10:** made the retained need-based provision interpretation explicit as `माँगने वालों की ज़रूरत के मुताबिक़`. The note preserves the attested alternative connection to the exact number of days. The total four-day explanation remains intact.

Other paragraph changes repair resumptive subjects, tense agreement and the order of ordinary Hindi modifiers. The full before/after source records in `changes.json` identify every actual change.

### Accurate standalone word cards

An ayah can read correctly while its isolated word card omits an attached pronoun or presents a misleading fragment. Examples corrected here include:

- **39:42:** the base of `مَوْتِهَا` includes `उनकी मौत`.
- **39:64:** `أَعْبُدُ` explicitly means `मैं इबादत करूँ`; its note explains the Hindi infinitive construction without turning it into a command addressed to somebody else.
- **41:6:** `إِلَىَّ` has base `मेरी ओर`, while contextual Hindi remains `मुझ पर` in the revelation sentence.
- **41:29:** the two misleaders remain explicitly dual in `उन दोनों ने हमें भटकाया` and `ताकि वे दोनों हों`.
- **41:30:** `كُنتُمْ` has the complete base `तुम थे`; its contextual note explains Hindi agreement with the passive promise construction.
- **41:42:** `خَلْفِهِ` includes the attached possessive in `उसके पीछे`.

Discontinuous Hindi fragments now read clearly in the relevant cards, for example `जिन्होंने ... उनके पास` at **39:47** and `उन ... जो` at **41:27**. The ellipsis explains a split correspondence; it does not insert an ellipsis into the full ayah text.

### Exact shared and reverse ownership

The implementation keeps a separate Arabic target for every word. A Hindi fragment may contribute to more than one Arabic word when the actual construction requires it. That shared fragment has one explicit primary owner for reverse tapping; neighboring nouns and verbs remain separate.

- **39:61:** the first `उन्हें` now points to the relative group expressed by `जिन्होंने`, the object of the saving verb. The later `उन्हें` keeps its distinct suffixed-verb owner.
- **40:25:** `हमारी ओर` belongs to `عِندِنَا`, and `से` belongs to `مِنْ`.
- **40:77:** only `हम` is shared across the relevant first-person plural verbs. Their separate objects, including `उन्हें`, are not swept into the shared selection.
- **40:84:** the first `उन्होंने` and first `हम` are shared only by the coordinated verbs that express them. The later subordinate `हम` remains separate.
- **41:20:** shared `उनके` accounts for the possessive endings on ears, eyes and skins. The final list `और` accounts for the corresponding conjunctions; the three nouns remain independently selectable.
- **41:30:** `तुमसे` is split internally into `तुम` and `से`, with no added space. Only `तुम` is shared with `كُنتُمْ`; the case particle remains with the passive promise construction. Both sides of this internal word boundary have independent test expectations.
- **41:37:** the one Hindi list conjunction `और` is shared by the Arabic conjunctions before day, sun and moon. Their noun meanings are not shared.

Purpose clauses at **40:67** and **40:80** have clearer explanations tying them to the preceding creation/livestock provision. No separate source verb was invented to make the Hindi clause appear self-contained.

## Interpretive checks

Interpretive alternatives were examined before changing wording. An attested rendering was not marked wrong merely because another translation differs.

- **41:10:** [Tabari](https://quran.ksu.edu.sa/tafseer/tabary/sura41-aya10.html) records the need-based provision reading and the days/count reading. The revised Hindi makes the edition's retained interpretation clear while keeping the alternative explanation visible.
- **39:73:** [Baghawi](https://quran.ksu.edu.sa/tafseer/baghawy/sura39-aya73.html) and [Qurtubi](https://quran.ksu.edu.sa/tafseer/qortobi/sura39-aya73.html) record grammatical analyses underlying coordinated and already-open-gate readings. The current coordinated rendering was retained.
- **40:62, 40:63 and 40:69:** the published translations at [40:62](https://quran.com/40/62), [40:63](https://quran.com/40/63) and [40:69](https://quran.com/40/69) were compared when clarifying passive turning-away language. No published Hindi passage was copied into the edition.

Original Arabic, imported attributed translations, and authored ayahs outside Para 24 are preserved against the accepted integration baseline. These Para 24 corrections require no production Java changes: the existing renderer supports their precise shared fragments. The concurrently accepted main's production reader changes are retained exactly and tested with the corrected Para 24 data.

## Regression evidence and preservation

Fresh independent expectations were written as explicit literals, without deriving expected owners from the production owner arrays:

- `native-literal-cases.json`: **169** complete Arabic-to-Hindi selection sets, including exclusion of neighboring text.
- `native-reverse-cases.json`: **232** exact Hindi fragment-to-primary-Arabic targets.
- `native-card-cases.json`: **114** exact base/context meaning and meaningful note assertions.
- `summary-cases.json`: **2** exact expectations for the changed summaries.

The historical Para 24 fixture files remain unchanged. Every affected historical expectation has an explicit before/after successor with its path, index and reason. The corrected `39:61` reverse owner is declared explicitly; obsolete wording at `41:10` has explicit successor phrase assertions. No inherited case is dropped or silently skipped. The separate Para 29 and Para 20 changes already accepted on main are also preserved.

The fresh integration gate checks current Para 24 source, expanded data and runtime assets, exact source successors, manifest metadata, fixture transitions, and preservation outside this scope against accepted main `7200dcce`. It additionally proves that the manually read source predecessors match `23dc4622`. Frozen earlier Para 24/25 gates and their corruption controls replay on that authenticated reading-baseline tree. The unchanged Para 20 publication gate and controls replay on authenticated `7200dcce`, while its compilation and semantic fixtures also run against live data. Their original scripts and assertions remain intact. The older Para 25/27 replay chain also remains in CI.

The native harness retains all **229** methods from the accepted integration baseline and adds three fresh Para 24 fixture methods, for **232** in total. It exercises the actual production reader using Robolectric API 35 native graphics at **360 px and 510 px**, with collapsed and expanded Hindi layouts. Full traversal, opening identities and fresh expectations are complementary checks. Final commands and observed results are recorded in [verification.md](verification.md).

This is an AI semantic review and engineering verification. It is not a human scholarly sign-off. Native test execution is reported separately from manual tracing; no physical-device test is claimed.
