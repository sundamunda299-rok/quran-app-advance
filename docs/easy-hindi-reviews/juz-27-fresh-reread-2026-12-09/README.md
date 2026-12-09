# Para 27: fresh complete rereading, 9 December 2026

This review starts from accepted `main` commit
`78d1f837bf302a1491d2b22427d06a97987ff960`, tree
`a3dc9ef6eb18cdee903fbfb5e034f5054d83d911`. It covers **51:31–57:29**:
**399 ayahs, 2,528 Arabic body words and 534 compiled clauses**, plus the
six four-word openings. Edition **1.3.70** makes five limited corrections.
It does not count earlier fixes as newly discovered defects.

## Actual reading

Three reviewers each read their complete assigned scope twice, first for
Arabic/Hindi meaning, word cards and notes, and then for precise ownership and
clause continuity. The integrating reviewer independently read every Arabic
word, full Hindi paragraph, base/context meaning and Hindi owner across the
whole para. All proposed changes were independently adjudicated and the final
compiled changed cards and clauses were reread.

| Assigned scope | Ayahs | Arabic body words | Compiled clauses |
| --- | ---: | ---: | ---: |
| 51:31–53:62 | 141 | 882 | 180 |
| 54:1–55:78 | 133 | 693 | 158 |
| 56:1–57:29 | 125 | 953 | 196 |
| Total | 399 | 2,528 | 534 |

The root did not independently reread every unchanged teaching note. Each was
read by its assigned primary reviewer; all changed notes were cross-reviewed.
The `reviewer-*-reading.json` and `root-reading.json` files describe the actual
coverage and its limits. The scripts check data and behavior; they do not
perform or certify linguistic reading.

## Five accepted corrections

| Ayah | Before | After and reason |
| --- | --- | --- |
| 54:31, word 7 | `सूखे टूटे वनस्पति के चूरे जैसे` | **`सूखी, टूटी हुई वनस्पति के चूरे जैसे`**. Correct feminine agreement in the standalone word-card meaning. The main translation and selection remain the same. |
| 55:75, word 2 note | `वही इंसान-जिन्न दोनों जमातें … पुकारे गए हैं।` | **`इंसानों और जिन्नों की दोनों जमातों को रब की देन पर विचार करने के लिए पुकारा गया है।`** Correct agreement and a clearer sentence. |
| 56:79 | `पाक किए हुओं के सिवा उसे कोई छूता नहीं।` | **`उसे सिर्फ़ वही छूते हैं जिन्हें पाक किया गया है।`** A natural relative clause retains the passive meaning. All four word cards, the summary, clause note and Hindi links agree with the new wording. |
| 56:89 | The final `है` was selected only with `وَجَنَّتُ`. | Share **only `है`** with `فَرَوْحٌ` and `وَرَيْحَانٌ` as well. Hindi tapping `है` still selects `وَجَنَّتُ` as the primary word. `जन्नत` and `नेमतों भरी` do not join the other nouns' highlights. The full Hindi sentence is unchanged. |
| 57:21 | `अपने रब की ओर से माफ़ी की ओर…` | **`अपने रब से मिलने वाली माफ़ी की ओर…`** The source relation belongs to `مِن`; both directional `की ओर` phrases still belong to `إِلَىٰ`. |

These affect **five source ayahs, ten effective word cards, two main Hindi
paragraphs and one summary**. There is one small shared-selection correction
and corresponding alignment changes for the two rewritten paragraphs.
**394/399 ayahs (98.75%) required no new change.** This is a change rate, not
a numerical claim of scholarly accuracy.

The two paragraph changes improve readability; this pass did not establish
a new reversal of the original Arabic meaning. No new wrong primary
Hindi-to-Arabic owner was found. `changes.json` preserves the exact before and
after source rows and their reasons.

### Precise selections in 56:79

| Arabic word | Complete Hindi contribution |
| --- | --- |
| `لَا` | `सिर्फ़`, shared with the following exception particle |
| `يَمَسُّهُ` | `उसे` and `छूते हैं` |
| `إِلَّا` | `सिर्फ़`, the primary target of that Hindi fragment |
| `ٱلْمُطَهَّرُونَ` | `वही` and `जिन्हें पाक किया गया है` |

The note explains how negation plus exception becomes an exclusive positive
sentence in Hindi. The passive **“those who have been purified”** is retained;
the main text does not add a disputed identity or a new ritual instruction.

## Complete current alignment coverage

| Category | Current count |
| --- | ---: |
| Arabic body words | 2,528 |
| Opening Arabic words | 24 |
| Local Hindi body lexical targets | 5,672 |
| Opening Hindi lexical targets | 72 |
| Combined local Hindi targets per width/layout | 5,744 |
| Hindi lexical targets linked to an earlier ayah | 15, in 9 fragments |
| Explained neutral lexical targets | 6, in 3 fragments |
| Compiled clauses | 534 |

The fifteen continued targets still lead to their exact earlier Arabic words:
the sign at 51:37, scriptures at 53:36, destruction at 53:50, and the
prepositions at 56:28 and 56:42. They are not broken or missing local links.
The six neutral words belong to the genuinely unprinted predicates in
51:46 (`हमने`, `तबाह किया`) and 54:48 (`उनसे कहा जाएगा`). Assigning these
to unrelated nearby words would create incorrect highlights. Existing exact
continuation and neutral-gesture controls remain active.

The six openings reuse the accepted four-word Bismillah with separate opening
identities. Their text, meanings and mappings remain unchanged.

## Verification and historical preservation

- The actual compiler rebuilds the entire Hindi pack. The source, compact
  Android data and expanded export must agree for every Para 27 ayah and card.
- All 232 independent expectations from the preceding second Para 27 review
  are also checked against the current candidate.
- New manually authored fixtures cover 14 exact complete forward selections,
  20 reverse targets and all ten changed word cards. The native additions use
  the production Android reader at 360 and 510 px, in both Hindi layouts,
  including fresh taps and holds.
- Every inherited native test remains. The harness has 220 methods: the
  preceding 217 plus three new fixture methods. Sixteen affected historical
  assertions have exact, explained before/after transitions; their original
  fixture files remain unchanged. Python and Java use the same checked
  transitions.
- The five reviewed source successors are pinned separately. Current checks
  reject changes outside those five rows, stale compiled assets, altered
  canonical Arabic, unrelated content edits and unreviewed historical-fixture
  changes.
- The preceding exact-publication gates describe a historical tree. CI replays
  them in an authenticated copy of that accepted tree, while the new verifier,
  global validation and native gestures exercise the current candidate. The
  old reports, tests and publication contracts are not rewritten.

Local verification results are recorded in `local-verification.json`: all
110 inherited Python tests and the full live verifier pass. The unchanged
historical gates pass in authenticated snapshots, including 19 semantic,
16 prior-integration and 30 publication tests. Six isolated negative controls
reject the intended faults; see `negative-controls.json`. The execution host has no Maven installation, so a local native
run is not claimed. The pull request's **Verify offline content** workflow
must pass the full native reader job and offline/Android build job for its
current head before merge. The live CI run is the execution evidence for that
commit; previous passing runs do not stand in for it.

## Reference decisions

The canonical Arabic and archived reference translations are unchanged.
Targeted primary checks included:

- [Baghawi, 54:31](https://quran.ksu.edu.sa/tafseer/baghawy/sura54-aya31.html):
  the dry, broken vegetation comparison; the correction is Hindi agreement.
- [Qurtubi, 54:47](https://quran.ksu.edu.sa/tafseer/qortobi/sura54-aya47.html):
  the existing madness interpretation is documented alongside burning and
  was not falsely marked as a new translation error.
- [Quranic Arabic Corpus, 56:79 word 4](https://corpus.quran.com/wordmorphology.jsp?location=(56:79:4)):
  the plural passive participle supports retaining `जिन्हें पाक किया गया है`.
- [Tabari, 56:79](https://quran.ksu.edu.sa/tafseer/tabary/sura56-aya79.html):
  the protected-book context and interpretive range remain represented in
  the teaching note.

Other checked interpretive decisions and URLs are recorded by the reviewers.
This is an AI editorial and software review. No human scholarly review or
physical-device test was performed during this pass.
