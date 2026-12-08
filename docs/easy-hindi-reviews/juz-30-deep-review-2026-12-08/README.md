# Para 30: complete Arabic/Hindi and bidirectional tap review

Review date: **2026-12-08**. Initial reading baseline:
`a7ec4bc443e1df9240c4fb827bf58cdd1d5bbc7e`.
Accepted upstream baseline after integration:
`2b1a19b373ae9ee49368608422a9e580db32d74c`.
Published Hindi edition: **1.3.68**.

This review covers **78:1 through 114:6**: all **37 surahs, 564 ayahs,
2,308 canonical Arabic body words, 148 opening Bismillah words and 608 effective
reading clauses**. It changes **68 authored ayah records in 33 source files**;
**15 complete Hindi paragraphs** change. Other corrections affect individual
word ownership, cards, summaries or explanatory notes.

## Reading and independent review

The three assigned reviewers read every ayah, Arabic word, source clause,
effective individual word card, explanatory note and Hindi ownership fragment
in disjoint ranges. Generated fallback cards were included. They compared the
Arabic with the repository's pinned Omari/Saheeh translations and consulted
grammar or tafsir references for specific uncertainties. Their ledgers contain
per-ayah decisions and hashes of the final reviewed source rows.

| Reviewer scope | Ayahs | Arabic body words | Changed ayahs |
| --- | ---: | ---: | ---: |
| 78–82 | 176 | 669 | 11 |
| 85–94 | 189 | 745 | 27 |
| 83–84 and 95–114 | 199 | 894 | 30 |
| Total | 564 | 2,308 | 68 |

The integrator separately read all 564 complete Arabic/Hindi ayahs and every
changed source field in context. Every changed ayah also received an independent
review by a reviewer outside its assigned range. That cross-review found the
89:6 idiom issue; the final continuous question was reread through 89:11 after
89:6/7/9/10 were corrected together. These are actual AI reading records, not a
claim that a structural validator proves the interpretation. The integrator
does not claim a second complete reading of every unchanged word note.

See `root-independent-reading.json`, the three `reviewer-*-ledger.json` /
`reviewer-78-82-reading-ledger.json` files, `reviewer-*-changes.json`, and the
cross-review receipts. Each change record retains the original and final row
with its reason. `verify_review.py` requires exactly one matching assigned
reading receipt for every one of the 564 final source rows.

## Corrections that affect reading

| Ayah | Correction and reason |
| --- | --- |
| 79:26; 79:30 | Normal Hindi spelling **इसमें** and **उसके** replaces separated spelling. Pronoun and postposition retain their distinct tap owners inside the joined word. |
| 80:41 | **कालापन उन्हें ढक रहा होगा।** Correct masculine agreement consistently in the paragraph, summary, clause, card and note. |
| 84:25; 85:11; 95:6 | Add **जिन्होंने** to the coordinated past action: **जो ईमान लाए और जिन्होंने … काम किए**. Both Hindi relative forms belong to the existing Arabic relative pronoun. |
| 87:7 | **बेशक वह खुली बात और छिपी हुई बात जानता है।** Repairs the awkward coordination while retaining the preceding exception and the separate relative/predicate owners. |
| 89:6/7/9/10 | **आद का क्या हाल किया … इरम का … समूद का … फिरऔन का?** Keeps the full question's Hindi idiom and continuation relations consistent. Literal base meanings remain distinguished from contextual Hindi. |
| 89:27 | **ऐ सुकून पा चुकी जान!** replaces the unnatural **सुकून पाई हुई**. |
| 99:1 | **अपने ज़ोरदार झटके** replaces **अपने ज़ोर के झटके**. |
| 105:1 | **हाथी वालों का क्या हाल किया?** repairs the Hindi idiom and its word-card context. |
| 111:2 | **उसका माल और जो उसने कमाया, उसके काम नहीं आए।** Corrects agreement with the coordinated subject. |

Additional changes correct stale notes that refer to Hindi words no longer
displayed, missing words in summaries, accidentally fused words, obsolete
glossary keys, malformed word-card phrases and ambiguous **पतंगों** in 101:4.
The latter now explicitly describes small flying insects. Discontiguous Hindi
relative fragments use an ellipsis in the card so they are not presented as an
unnatural contiguous phrase.

At 82:5, **ما** is a relative pronoun. Its note now explains the thing a person
has sent ahead or left behind; it no longer calls this a separate question.
The card also excludes the conjunction belonging to the following Arabic word.
The [Quranic Arabic Corpus analysis of 82:5](https://corpus.quran.com/treebank.jsp?chapter=82&verse=5)
supports the relative-pronoun distinction.

## Exact selection decisions

The app distinguishes a segment's **primary owner**, selected by a Hindi tap,
from **shared contributors**, whose Arabic taps also highlight that Hindi
segment. A shared meaning does not make a Hindi tap select two Arabic words.
These decisions preserve that interface contract and are tested separately in
each direction.

| Ayah | Reviewed ownership |
| --- | --- |
| 78:40; 80:25; 108:1 | In **हमने**, **हम** is primary-owned by word 1 and shared with the following verb. **ने** is owned only by word 2. The first Arabic word no longer takes the verb's agentive ending. |
| 86:10 | **कोई** retains the negative construction's primary owner and also contributes to the indefinite **ताक़त** noun. |
| 89:26 | **وَثَاقَهُ** now highlights the binding meaning in **जकड़ेगा**, in addition to **उसकी तरह**. The verb remains the primary reverse owner of **जकड़ेगा**. See the [Arabic noun/verb analysis](https://corpus.quran.com/treebank.jsp?chapter=89&verse=26). |
| 90:3; 91:1/5/6/7; 95:1 | The one displayed **क़सम** contributes to both coordinated oath referents. Its existing primary Hindi owner is retained. |
| 91:8 | The final **की** is shared by the coordinated objects while retaining its primary owner. |
| 96:5 | **था** is primary-owned by **لَمْ** and shared with **يَعْلَمْ**, explaining the past negative construction. **जानता** remains the knowing verb's meaning; the two Hindi subjects retain their separate identities. |
| 98:1 | **थे** remains primary-owned by **يَكُنِ**, with **لَمْ** sharing the past-negative contribution. |
| 106:2 | In **सर्दी और गर्मी के सफ़र**, **के** is primary-owned by summer and shared with winter; **सफ़र** belongs only to the journey noun. The [Arabic analysis](https://corpus.quran.com/treebank.jsp?chapter=106&verse=2) identifies both seasons as genitive. |

The precise Hindi primary/shared allocation is the review's implementation
decision based on the Arabic construction, not a claim that the grammar
reference specifies a user-interface mapping. All 2,308 body links remain
single-word links. Every lexical Hindi fragment is linked, and all 146 shared
spans have owners inside their own clause.

## Verification

### Semantic expectations and publication consistency

The five combined fixture files contain **295 independently authored
expectations**:

| Kind | Count |
| --- | ---: |
| Complete Arabic → Hindi character selections | 86 |
| Hindi → Arabic primary owners | 89 |
| Exact word-card base/context and meaningful note excerpts | 79 |
| Complete Hindi paragraphs | 15 |
| Exact summaries, clause notes, glossary or editorial fields | 26 |

`case-authorship.json` records the three independently authored inputs for each
combined file. Combining only concatenates those literal expectations; it does
not derive expected selections from the implementation's current link arrays.

`verify_review.py` checks all source → refined/enriched → expanded export →
runtime relationships, all canonical Arabic identities, all 2,308 individual
cards, complete word and Hindi ownership, clause coverage, both manifests,
reading hashes and all independent expectations. It also retains the Para 30
subset of the existing 29/30 fixtures. `fixture-adjustments.json` documents each
reviewed adjustment to those old expectations. The existing case inventory and
all Para 29 cases are retained.

`inline-fixture-adjustment.json` records one additional preserved inline
expectation at 98:1. **لَمْ** contributes both the negation and the shared past
meaning in **नहीं थे**; **يَكُنِ** retains the primary Hindi owner of **थे**.
The older inline expectation now includes that shared contribution, matching
the independently authored literal and reverse cases.

`test_review.py` has four tests. Ten separately specified semantic/ownership
expectations fail on the recorded actual baseline and pass on the final
publication. Two deliberate mutations also fail: adding a neighboring meaning
to an Arabic word and swapping a Hindi primary owner while preserving shared
membership. This checks that the oracles detect extra highlights and incorrect
reverse ownership, rather than merely confirming that link arrays are readable.

`scope-baseline.json` authenticates **266 unchanged files** outside the editing
scope against the accepted upstream baseline, including pre-78 Hindi data,
canonical Arabic, reference translations, Fatiha and production Java.

While this review was underway, the Para 29 review was merged into upstream as
`2b1a19b`. `upstream-integration.json` records its integration. All **111 Para 30
source, export and runtime files** are identical between the initial reading
baseline and that accepted upstream commit, so the Para 30 reading baseline
remains valid. The integrated publication preserves upstream's Para 29 content,
fixtures and native tests. Edition **1.3.68** records Para 30 as the latest audit
and retains the prior Para 29 audit metadata.

`preserve_main.py` checks all **2,645 files** in that accepted Git tree and its
index inventory, allowing only the documented Para 30 and publication changes.
It pins all **111 reviewed Para 30 production files** to the independent
integration receipt, preserves all **3,832 inherited Para 29 fixture cases**,
and freezes the reviewed native helper and workflow changes. All **29
preservation controls** pass, including complete content reversion, extra
fixture edits, deleted tests and altered shared helpers. The final merged
checks also pass all **110 Hindi validation tests** and the **13 live Para 29
controls**; all **25 historical Para 29 controls** pass on its accepted worktree.

### Actual native touch execution

The five selected tests in `validation/native-current.xml` pass with **zero
failures, errors or skipped tests**, using Robolectric 4.16.1, Android API 35 and
native graphics with the production reader classes after upstream integration.
Four cover the complete
Para 30 traversal and its literal, reverse and word-card expectations. The
fifth is the existing `juzTwentyToThirtyKeepsCompleteHindiMeanings` preservation
test, whose 54 inline literal expectations run at 510 px.

In the Para 30 tests, at **each** of **360 and 510 px**, the complete traversal
and independent expectations check:

- All 564 ayahs, 2,308 Arabic body targets and 148 opening targets.
- All **5,661 local Hindi touch targets**, including openings, with fresh short
  taps and long presses in both collapsed and expanded layouts.
- The selected Arabic identity, exact Arabic underline, exact Hindi fragments,
  visible card and note, callback count and long-press pin state.
- Every Arabic word from a clear state and, where another word exists, from a
  different selected word. The exact clause backdrop and full clause note are
  also asserted after every Arabic selection.
- All new literal, reverse and card expectations through the actual reader.
  The reverse fixtures additionally make 364 fresh gesture checks per width.

The full traversal uses the compiled mapping to test its geometric behavior;
the independently authored fixtures establish the reviewed semantic targets.
The baseline traversal also passed before this review, which is why native
self-consistency alone is not presented as evidence of correct meaning.

Execution logs, sanitized Surefire XML, input hashes and static check results
are in `validation/`. The repository's existing complete native suite now has
**211 methods** and remains enabled in CI; none of its previous methods was
removed. The three new methods cover this review's independently authored
literal, reverse and word-card expectations.

## Reproduce

From the repository root:

```sh
python3 tools/build_content.py
python3 docs/easy-hindi-reviews/juz-30-deep-review-2026-12-08/verify_review.py
python3 docs/easy-hindi-reviews/juz-30-deep-review-2026-12-08/test_review.py
python3 docs/easy-hindi-reviews/juz-30-deep-review-2026-12-08/preserve_main.py
python3 docs/easy-hindi-reviews/juz-30-deep-review-2026-12-08/test_preserve_main.py
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
```

The pinned native preparation and bounded full-suite runner are documented in
`../native-reader/README.md` and run by `verify-offline-content.yml`. That
workflow also runs the new semantic gate, the retained live Para 24/27/28
checks, the live Para 29 semantic checks and Android packaging/lint. The Para 29
publication freeze and its full gate run on the authenticated accepted upstream
worktree. The Para 30 successor preservation gate protects the current checkout,
including the retained Para 29 files, fixtures and native checks.

## Limits

This records an AI Arabic/Hindi review and real automated Android view events.
It does not record a human scholar review, physical-device taps, or validation
of every screen size, font scale or accessibility configuration. Canonical
Arabic and the other paras' content match the accepted upstream snapshot. The
current review fixes the documented findings and leaves reproducible checks
against their return.
