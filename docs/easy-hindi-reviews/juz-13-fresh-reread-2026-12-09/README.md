# Para 13: fresh Arabic–Hindi and bidirectional word review

Date: 2026-12-09. Reading baseline: `3494c42760bf614c649965ddd54f609eb302202b`.
Publication baseline after the concurrent Para 12 merge:
`68ccc016017975b207af586010ec9fc87b3f62fd` (PR #195).

This review covers **12:53–111, 13:1–43, and 14:1–52**, exactly 154 ayahs,
2,614 Arabic body words and eight opening Bismillah words. It reads the current
source, the shipped compact data and the expanded cards. The older Para 13
review supplies regression expectations, not credit for a fresh reading.

## Result and preserved scope

There are **32 changed source rows, 30 changed runtime/export rows and 70 changed
effective word cards**. No full Hindi paragraph or teacher summary changed.
Two rows, 14:4 and 14:43, only correct stale authoring notes that did not reach
the compiled cards. The complete before/after inventory is in
[`changes.json`](changes.json), including all 70 base/context/note triplets.

| Portion | Ayahs read | Arabic body words | Changed source rows | Changed cards |
| --- | ---: | ---: | ---: | ---: |
| Yusuf 12:53–111 | 59 | 930 | 12 | 25 |
| Ar-Ra’d 13:1–43 | 43 | 854 | 7 | 19 |
| Ibrahim 14:1–52 | 52 | 830 | 13 | 26 |
| Total | 154 | 2,614 | 32 | 70 |

Canonical Arabic, the original translation corpus, all other paras and all
source bytes for Yusuf 12:1–52 remain identical to the reconciled incoming main. Application reader code is
unchanged. The native test helper applies exact, reviewed successors to the
existing Para 13 expectations; all 281 accepted `@Test` method bodies remain
identical. The edition advances from 1.3.85 to 1.3.86 with the previous review
history retained.

## Actual fresh readings

Each ayah received two complete readings by different AI reviewers:

| Portion | Primary reader | Independent reader |
| --- | --- | --- |
| Yusuf | `review_yusuf` | `review_ibrahim` |
| Ar-Ra’d | `review_rad` | `review_yusuf` |
| Ibrahim | `review_ibrahim` | `review_rad` |

They sequentially read the Arabic, complete Hindi paragraph, summary, clauses,
each base/context/note card and each primary/shared Hindi fragment. They compared
the bundled Saheeh International and Jalandhari translations and consulted
primary grammar and commentary references for disputed attachments. The six
receipts in [`readings/`](readings/) retain verse-specific observations, reader
identity and the SHA-256 of the final canonical source row. The assembled
[`reading-ledger.json`](reading-ledger.json) requires all 154 final rows and two
distinct readers per row. It does not manufacture reading credit from a script.

All changed rows were reread after correction. A final bounded consistency pass
also reconsidered explicit personal pronouns, pronoun-bearing particles and
finite predicates throughout the scope. It distinguished nominal predicates,
ordinary noun subjects and other constructions rather than sharing a fragment
merely because two words had the same grammatical person.

These are AI semantic readings and automated Android tests. Human scholarly
certification and physical-device testing have not been performed. Interpretive
alternatives already explained in the content remain acknowledged; the work
does not claim that every disputed interpretation has only one possible reading.

## Corrections

### Yusuf

| Ayah | Accepted correction |
| --- | --- |
| 12:59 | Share the written **मैं** with the first-person giving-measure verb; retain **कि** separately. |
| 12:62 | The first **वे** belongs to words 7, 8 and 10; the second belongs to 13 and 14. Recognizing and returning retain their own predicates; **शायद**, **जब** and **तो** are not borrowed. |
| 12:78 | Restore the first-person plural meaning and share **हम** with the seeing/considering verb. |
| 12:88 | Replace the nonsensical card-note phrase **अगले-पूर्व** with a clear explanation separating the preceding full-measure verb and the measure noun. |
| 12:94 | Share only the first **मुझे** with the first-person sensing verb; keep the later occurrence and emphatic fragments distinct. |
| 12:96 | Share **मैं** with the knowing verb. |
| 12:97 | Share **हम** with the first-person plural past verb. |
| 12:100 | Explain **لِمَا** as **जिस बात के लिए**, with the separated contextual wording **जो … उसे** and a clear note. |
| 12:102 | Share **वे** with the plotting verb. |
| 12:107 | Share **इन्हें** with the perceiving verb; **और** and **भी न** remain separate. |
| 12:108 | Share only the first **मैं** with **أَدْعُو**. Keep the singular base **मैं बुलाता हूँ**, natural contextual predicate **बुलाते हैं**, and the explanation of the coordinated Hindi subject. The later **मैं** remains with its own clause. |
| 12:110 | Share **उनसे** with the selected passive-verb interpretation; **कि** and **पहले ही** retain their owners. The existing interpretation and its qualification remain unchanged. |

### Ar-Ra’d

| Ayah | Accepted correction |
| --- | --- |
| 13:2 | Share **तुम** between the personal particle and certainty verb; **ताकि** stays with word 23. |
| 13:10 | **هُوَ** shares the third **कोई**. It no longer owns **हो**, which belongs with **छिपा हुआ हो**. Simplify the explanatory grammar wording. |
| 13:13 | Share **वे** with the disputing verb while keeping the predicate distinct. |
| 13:30 | Let **خَلَتْ** retain the complete **गुज़र चुकी थीं** and share only the completion fragment with **قَدْ**. Separately share **वे** with the denying verb; **और** remains separate. |
| 13:33 | **भर** belongs to **ظَاهِر**, **की** to **مِن**; the speech-word note describes the corrected boundary. |
| 13:41 | Share **हम** with words 3, 4 and 6. Keep **कि**, **चले आ रहे हैं** and **घटाते** with their respective words. |
| 13:43 | **जिस** belongs only to the relative word; **عِندَهُ** owns **के पास** rather than also selecting **जिस**. |

### Ibrahim

| Ayah | Accepted correction |
| --- | --- |
| 14:4 | Correct stale grouped-phrase authoring metadata and its negative–exception description. |
| 14:8 | Share **तुम** with the addressed finite verb and restore its complete card meaning. |
| 14:9 | Remove lexical **बाद** from **مِن** while retaining defensible relational **के** sharing. Also share **हम** with the rejecting verb, without moving **बेशक**. |
| 14:14 | Apply the same **मِن / बाद** boundary repair. |
| 14:16 | Remove lexical **आगे** from **مِن**; the following word retains its full pronoun/direction meaning. |
| 14:17 | Preserve **और … के** separately from **उसके आगे**. |
| 14:21 | Share **हम** with **كُنَّا** while keeping emphasis and predicate separate. |
| 14:22 | Share **मैं** with the rejecting verb; retain **बेशक** separately. |
| 14:25 | Share **वे** with the remembering verb; retain **ताकि** separately. |
| 14:36 | Share **इन बुतों ने** with the feminine plural verb, retaining the separate emphasis. Correct **अगले आयत** to **अगली आयत** in the clause note. |
| 14:37 | Share **मैंने** with the settling verb and the final **वे** with the thanking verb. The earlier prayer-clause **वे** remains separate. |
| 14:38 | Share **तू** with the knowing verb; retain **यक़ीनन** separately. |
| 14:43 | Correct stale metadata claiming a grouped idiom when the actual links are separate lexical words. |

## Exact expectations and native behavior

[`fixture-successors.json`](fixture-successors.json) pins all eight original
fixture files. It contains **22 explicit before/after migrations and 240 added
cases**, authored from the fresh readings. An obsolete shared-case entry can be
removed only when complete literal assertions remain for every former owner.
New expected owner sets are not derived from the current rendered selection.
Primary proposals and separately authored independent proposals are retained in
[`proposals/`](proposals/).

| Resolved assertion category | Cases |
| --- | ---: |
| Exact Arabic-to-Hindi literal selections | 495 |
| Independent Hindi-to-Arabic targets | 401 |
| Exact base/context and visible note assertions | 395 |
| Exhaustive primary/additional owner sets for shared fragments | 77 |
| Clause ranges and continuation notes | 58 |
| Quotation ownership | 38 |
| Ellipses | 2 |
| Previous-para boundary | 1 |

Separate full-scope checks compare all **2,614 base/context/note triplets**
between source-derived, compact and expanded data. Every Arabic word owns visible
Hindi meaning characters. No Hindi lexical fragment is left without an owner.
The final pack contains **410 clauses and 5,855 Hindi targets per width/layout**,
including the two openings.

The focused native suite uses the production reader and Android API 35 under
Robolectric, at **360 and 510 pixels**, with collapsed and expanded Hindi layouts.
It traverses every Para 13 Arabic word and opening identity, every Hindi target,
exact selections, reverse targets, visible card values, independent opening
identities and neighbor/case-marker boundaries. The same existing traversal also
checks Para 14 as an unchanged regression neighbor. It exercises Arabic selection
from a clear reader and from another already selected word. All 5,855 Hindi
targets receive taps in both layouts. The 401 independent reverse fixtures
separately exercise tap and hold behavior, totaling 1,940 fresh gesture checks
per width across both layouts. This does not claim a hold on every one of the
5,855 targets.

The eight focused methods in the reconciled run are:

- `productionTapsForEveryJuzThirteenAndFourteenWord`
- `paraThirteenWordReviewLiteralSelectionsAtBothWidths`
- `paraThirteenWordReviewIndependentReverseTargetsAtBothWidths`
- `paraThirteenWordReviewIndividualMeaningsAndNotesAtBothWidths`
- `paraThirteenOpeningWordsKeepTheirOwnIdentities`
- `paraThirteenSeparatesNeighboursAndCaseMarkers`
- `juzThirteenAndFourteenSelectPreciseHindiPhrases`
- `juzTwelveFreshVerbCardKeepsExactIndependentHindiOwners` (retained incoming Para 12 regression)

Final executions and input-stability evidence are recorded in
[`validation.json`](validation.json) and [`native-verification.json`](native-verification.json).

## Preservation and repeatable validation

Earlier publication checks pin complete accepted repository trees, so directly
running those historical publication checks on a new content edition would
incorrectly reject an intentional, reviewed update. [`integration.py`](integration.py)
authenticates this successor and then runs the unchanged previous checks in a
separate checkout of the exact accepted main. All fourteen historical workflow
invocations retain their original forwarded arguments. The three inherited `--previous-script` routes keep their exact arguments, and
the direct Para 12 regression script executes on its authenticated snapshot. Current semantic and native
checks always exercise the live Para 13 data.

[`publication.json`](publication.json) seals all added review files and exactly
14 changed accepted paths: three source files, six compiled/export files, two
manifest mirrors, builder metadata, the native fixture helper and the workflow.
Every other accepted file and mode must remain identical. A rebuilt SQLite
serialization is allowed only with its matching content-manifest checksum.
The previous source, receipts and test assertions are never rewritten to make
this successor pass.

Run from the repository root with a full JDK 17 or newer:

```sh
python3 tools/build_content.py
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
python3 tools/check.py
python3 docs/easy-hindi-reviews/juz-13-fresh-reread-2026-12-09/verify.py
python3 docs/easy-hindi-reviews/juz-13-fresh-reread-2026-12-09/integration.py --current-only
python3 docs/easy-hindi-reviews/juz-13-fresh-reread-2026-12-09/test_review.py
```

For the complete accepted-publication replay, prepare the pinned snapshots as
specified in `.github/workflows/verify-offline-content.yml` and run the new
integration script without `--current-only`. The workflow retains the full
281-method native suite, offline rebuilding, packaging checks, core checks and
isolated historical replay jobs.

## Concurrent-main reconciliation

The first complete Para 13 review was published at
`91c06f96230442a59f2321a3a4ea6f026115b100`. While its CI was running, PR #195
merged the fresh Para 12 review into main. The resulting merge retains both
histories and every incoming Para 12 review artifact without alteration.

[`main12-source-preservation.json`](main12-source-preservation.json) records an
independent comparison of exact source row bytes and both generated forms:
Yusuf 1–52 equals the new main, Yusuf 53–111 equals the completed Para 13 review,
and the whole Ar-Ra’d and Ibrahim source/runtime/export files are unchanged.
All 154 scoped reading hashes still match. Source/runtime/export 011 is also
preserved byte for byte from main. No semantic rereading credit is claimed for
this mechanical preservation check.

The accepted snapshot chain now includes the unchanged Para 12 gate.
[`main12-integration-review.json`](main12-integration-review.json) records the
independent root inspection of native preservation and all fourteen forwarded
historical argument paths. Its added
native method remains intact, bringing retained methods to 281. The current
publication uses edition 1.3.86 while retaining the entire incoming Para 12
metadata object at its original edition. Final native inputs and validation
records describe this combined version. The earlier gate-review receipts
explicitly identify their original reading/publication snapshot; the new
reconciliation evidence records the later preservation checks.

## Reference evidence

The bundled Tanzil Arabic and original translation files are preserved inputs.
The reading receipts list the comparison sources actually consulted. Relevant
primary grammar examples include [13:10:10](https://corpus.quran.com/wordmorphology.jsp?location=(13:10:10)),
[13:41](https://corpus.quran.com/grammar.jsp?chapter=13&verse=41),
[14:21:9](https://corpus.quran.com/wordmorphology.jsp?location=(14:21:9)) and
[12:108:4](https://corpus.quran.com/wordmorphology.jsp?location=(12:108:4)).
The [Ibn Kathir discussion of 12:110](https://quran.com/yusuf/110/tafsirs/en-tafisr-ibn-kathir)
was read for its reported interpretations and pronoun attachments; its alternatives
were not silently erased. Further consulted URLs and their specific uses appear
in [`sources.json`](sources.json).
