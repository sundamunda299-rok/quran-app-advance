# Para 19: fresh Arabic/Hindi reading and exact word selection

This review covers **25:21–77, all of surah 26, and 27:1–55**: **339 ayahs,
2,611 Arabic body words, and eight opening Bismillah words**. Every ayah was
read against its actual Arabic, Hindi paragraph, clauses, word cards, and
forward/reverse word ownership. The changes concern Para 19 only.

The reading started from accepted main `c3d3baeebbf023ca6e46cbbface4cfdd1fd6f07e`.
While the review was in progress, Para 24 PR #185 reached main. Its accepted
publication `31aaaede180cda2b1ee81ca315a44479f3475b68` was merged into the review
branch, including its source, generated data, metadata, native assertions, and
workflow. While PR #187 was in CI, Para 23 PR #186 also reached main at
`384725bbde52980b8785809624c01bf1b8d84fba`. That accepted publication was then
merged into this review. Its surah 36–39 data, review evidence, metadata, and
four new native methods are preserved. The integration gate authenticates the
complete **3,031-file** accepted publication around the explicit Para 19
successors. The final edition is **1.3.80**.

All Para 19 source/runtime/export rows and independent semantic fixtures remain
byte-for-byte identical to the initially published PR head
`8991035799515d3b45140cf1a32d3430120270cd`. The concurrent merge changes the
shared publication metadata and combines the two sets of reader tests. The
merged inventory has **257 native methods in 59 bounded batches**. Fresh local
native evidence and the PR's new complete CI run verify that combined version.

## What changed

| Layer | Changed items |
| --- | ---: |
| Authored ayahs | 79 |
| Runtime ayahs | 79 |
| Expanded export ayahs | 79 |
| Full Hindi paragraphs | 14 |
| Effective word cards | 110 |
| Cards with a changed base meaning | 49 |
| Cards with a changed context meaning | 81 |
| Cards with a changed teaching note | 105 |

The three card-field counts overlap. These are 32 changed ayahs in surah 25,
22 in surah 26, and 25 in surah 27. At **26:227**, the runtime contains the
corrected second-clause explanation, and all layers also contain the reviewed
shared “होने” contribution of the passive verb. The expanded export has no
separate clause-note field; its individual word card and targets are checked.

[changes.json](changes.json) preserves every complete before/after source row
and its editorial reason. [corrections.md](corrections.md) lists all 79 decisions
and the 14 paragraph changes. [effective-card-deltas.json](effective-card-deltas.json)
records the exact changed base/context/note fields after the real compiler.

The final reconciliation also read every one of the **35 source decisions** in
the older, unmerged [PR #180](https://github.com/sundamunda299-rok/quran-app-advance/pull/180)
at `eeab9e9414ef7aecd43d8dc7033ef4f9930fb1fd`. Its already covered corrections
were retained through the current implementation. Independently approved
remaining improvements affected **17 current rows**, including 12 additional
references. [pr180-followup-changes.json](pr180-followup-changes.json) preserves
their exact intermediate before/after objects, and
[pr180-reconciliation-reading.json](pr180-reconciliation-reading.json) records
all 35 individual decisions. The final aggregate count is
79, not the initial 67. No older branch was copied over the current data.

### Meaning and plain Hindi

- **25:38:** correct the Hindi object forms and verb agreement: “कुएँ वालों …
  पीढ़ियों को … तबाह कर दिया”.
- **25:45, 25:58:** use natural Hindi negative ordering and retain the actual
  separate negative Arabic word's ownership.
- **25:69:** make the subject change explicit with “वह”: punishment is doubled,
  and the person remains in it.
- **26:101:** “क़रीबी दोस्त” replaces the awkward “गहरा दोस्त”.
- **27:17:** “क्रम में” replaces “तरतीब में”, preserving the ordering sense.
- **25:63 and 26:215:** use “बिना घमंड के” in the existing humility reading.
  **25:68** uses the natural expression “जान को लेना”.
- **26:51, 26:97, 27:19, and 27:33:** simplify awkward Hindi while retaining
  the occasion-specific meaning, the emphasis, the blessing recipients, and
  the queen's prospective command respectively.
- **26:110:** close Noah's speech before the next ayah begins his opponents'
  reply. **25:64–74** has seven corrected relative-word notes explaining further
  qualities of the same servants introduced in 25:63.
- Correct misleading base meanings and stale explanations, including the
  separate question/command at **26:35**, the chosen reading of ancestral
  practice at **26:137**, the wrong clause explanation at **26:227**, and
  explicit pronouns/emphasis at **26:212, 26:216, 26:220**.

### Precise taps in both directions

Arabic and Hindi can express the same pronoun, case relation, or verb ending in
different places. A Hindi fragment can therefore have an explicit primary
Arabic owner and additional reviewed owners. The primary owner still determines
the reverse Hindi tap; additional owners make Arabic-forward selection complete.
This review specifies those identities rather than selecting an adjacent word
merely because it is nearby.

Examples include the shared possessives at **26:44 and 26:49**, the common
recipient and auxiliary of feeding/drinking at **26:79**, corruption at
**26:183**, the pronouns in **27:40**, and the separate “लगता है यह” / “वही है”
at **27:42**. At **27:44**, the subject and object in the seeing/thinking clause
keep their distinct Arabic identities.

The final reconciliation also shares “बेशक” with the emphatic form at **26:97**,
“होने” with the passive verb at **26:227**, “आप” with both relevant second-person
verbs at **27:33**, and only “क़सम” with the oath relation at **27:49**. Their
primary reverse owners remain explicit and independently checked.

The remembering directives **“याद करो” at 26:10, 27:7, and 27:54** are supplied
Hindi narrative wording; there is no separately written Arabic remembering verb
in those ayahs. These three exact fragments are neutral, with visible
explanations. Their taps and holds must preserve the current selection and must
never select a neighbor, open details, or navigate to another ayah.

The five existing actual continuations remain linked to their exact earlier
Arabic words:

| Ayah | Hindi continuation | Earlier Arabic identity |
| --- | --- | --- |
| 26:30 | मुझे क़ैद करोगे | `Q:26:29:W:6` |
| 26:58 | से | `Q:26:57:W:2` |
| 26:134 | से | `Q:26:133:W:2` |
| 26:148 | में | `Q:26:147:W:1` |
| 26:219 | देखता है | `Q:26:218:W:2` |

No canonical Arabic, para boundary, unrelated ayah, or production Android
selection code is changed by this Para 19 review.

## Reading coverage and sources

| Scope | Ayahs | Body words | Primary reader | Independent reader |
| --- | ---: | ---: | --- | --- |
| 25:21–77 | 57 | 618 | `review_furqan` | `review_shuara_second` |
| 26:1–125 | 125 | 748 | `review_shuara_first` | `review_furqan` |
| 26:126–227 | 102 | 570 | `review_shuara_second` | `root` |
| 27:1–55 | 55 | 675 | `root` | `review_shuara_first` |

The eight `*-reading.json` files record per-ayah judgments. Primary readers
read every word's base/context meaning and teaching note, full Hindi, source
clause note, and ownership. Independent readers read all 339 ayahs and their
Arabic, Hindi, base/context meanings, clauses, and owners. Every proposed
changed row and changed note was cross-reviewed. For **26:146–227**, the
independent root pass does not claim a second reading of every unchanged
generic teaching note; those notes were included in the complete primary pass.
The independent **25:21–77** pass also did not repeat every unchanged generic
teaching note for untouched cards; its reader checked every changed note and
the specific custom notes in modified rows. The complete primary pass included
all those unchanged notes. Both qualifications are recorded in the respective
reading ledgers; the manifest claims complete second-pass base/context and
ownership coverage, and cross-review of all changed notes.

The canonical and comparison sources are the repository's archived
[Tanzil Arabic](../../../source-vault/tanzil/quran-uthmani.txt),
[Hindi Omari](../../../source-vault/translations/hindi_omari.json),
[Urdu Jalandhari](../../../source-vault/translations/urdu_jalandhari.json),
[Urdu Junagarhi](../../../source-vault/translations/urdu_junagarhi.json),
[English Rowwad](../../../source-vault/translations/english_rwwad.json), and
[English Saheeh](../../../source-vault/translations/english_saheeh.json).
Their provenance is retained in the
[translation archive](../../../source-vault/translations/README.md).

Specific interpretation checks also used the Quranic Arabic Corpus and
Quran.com. Relevant examples are
[27:17 word 9 morphology](https://corpus.quran.com/wordmorphology.jsp?location=(27:17:9)),
[27:25 parallel translations](https://corpus.quran.com/translation.jsp?chapter=27&verse=25),
[27:42](https://quran.com/an-naml/42), and
[26:183 morphology](https://corpus.quran.com/wordbyword.jsp?chapter=26&verse=183).
Existing defensible interpretive choices were retained, including the
negative-causal reading at 27:25, the stated speaker reading at 27:42, and the
explained lowered-wing idiom at 26:215. A grammatical possibility alone was
not treated as proof that a different established interpretation was wrong.

These are AI readings and software checks. A human scholar review and a
physical-device test are not claimed.

`final-peer-review.json` records the final 79-row content approval at the first
publication boundary, before the concurrent Para 23 merge. Its recorded hashes
identify that exact earlier publication. The later combined publication is
reviewed separately in
[para23-integration-independent-review.json](para23-integration-independent-review.json),
with exact helper/metadata preservation proofs in
[para23-harness-union.json](para23-harness-union.json) and
[para23-metadata-validation-union.json](para23-metadata-validation-union.json).

## Executable evidence

`verify.py` rebuilds the entire Para 19 scope from its authored rows and checks
the actual runtime/export against the reviewed inputs. The independent fixture
strings and word identities were authored during reading; they are not learned
from current rendered spans. Its negative controls deliberately introduce
incorrect meanings/owners and require rejection.

The native harness exercises the real production `QuranText`,
`LinkedAyahTranslation`, `ReadingAlignment`, and `EasyHindiStore` through
Robolectric **API 35 with native graphics**, at **360 and 510 pixels**. It checks
collapsed and expanded Hindi, fresh Arabic selections, Hindi taps and long
presses from clear and different-word states, and the three supplied verbs
from clear, selected, and pinned states.

| Independent native evidence | Cases |
| --- | ---: |
| Complete literal Hindi character selections | 110 |
| Exact reverse Arabic identities | 121 |
| Base/context/teaching-note and clause-note checks | 114 |
| Exact supplied-verb cases | 3 |
| Supplied-verb no-op gesture checks | 120 |
| Complete paragraph and punctuation cases | 14 |

The full Para 19 traversal additionally covers every body/opening Arabic word
and all 5,656 locally linked Hindi body targets, plus 24 opening Hindi targets.
Five continuation cases exercise
their earlier-ayah identities separately. `native-fixture-transitions.json`
records **27 exact successors** for the inherited Para 17–20 fixture after
the existing Para 20 overlay. All **1,527** inherited cases, original fixture
bytes, and assertion types remain present. At 25:45, the formerly contiguous
“ग़ौर किया” reverse check becomes two exact checks around “नहीं”, preserving
both lexical checks without selecting the negative word. This is the only
reverse-entry count change: 746 becomes 747. No old inline selection oracle
needed replacement.

`integration.py` authenticates every accepted-main file, permits only sealed
Para 19 successors and new review evidence, and retains the other paras' live
semantic checks, including the accepted Para 23 source, compilation, reading,
and mapping controls. Its unchanged complete publication gate and controls
run on the authenticated Para 23 snapshot; all older historical routes remain
intact through the accepted Para 24/22 publication. The current 1,527-case
fixture view composes the exact reviewed successors. The full native CI job
remains required before merge.

Local commands and observed results are recorded in [verification.md](verification.md).
The PR's workflow results establish the final publication check after merge
integration. A finite set of passing checks is evidence of coverage, not a
claim that no future defect is possible.
