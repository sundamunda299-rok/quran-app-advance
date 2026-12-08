# Para 27: complete Arabic/Hindi word and reader review

Review date: **2026-12-08**. Hindi edition: **1.3.65**. Accepted starting commit:
`34142914ab2f95f38af8b7becf1dd761d3ae3e87`.

This review continues the Para 27 work previously merged in PR #115. It reads
the complete current Para 27 again, preserves subsequent accepted work, and
adds independent regression expectations for newly identified problems.

## Complete reading coverage

| Surah | Ayahs in this review | Ayahs | Arabic body words | Changed source rows |
| --- | --- | ---: | ---: | ---: |
| Adh-Dhariyat, 51 | 31–60 | 30 | 210 | 11 |
| At-Tur, 52 | 1–49 | 49 | 312 | 19 |
| An-Najm, 53 | 1–62 | 62 | 360 | 25 |
| Al-Qamar, 54 | 1–55 | 55 | 342 | 14 |
| Ar-Rahman, 55 | 1–78 | 78 | 351 | 10 |
| Al-Waqi'ah, 56 | 1–96 | 96 | 379 | 32 |
| Al-Hadid, 57 | 1–29 | 29 | 574 | 11 |
| **Total** | **51:31–57:29** | **399** | **2,528** | **122** |

The six surah openings contribute another **24 independently identified Arabic
Bismillah words**. They are separate from numbered ayah words. The compiled
body contains **534 reading clauses**, **5,687 Hindi lexical targets**, and
**201 bounded shared Hindi segments**. Including the six Hindi openings gives
**5,759 Hindi targets at each tested width**.

Two independent AI readings cover every ayah. The root reviewer read all 399
ayahs; reviewer A independently read 51:31–54:55, and reviewer B independently
read 55:1–57:29. Each reading included canonical Arabic, every actual base and
context meaning, the Hindi ownership fragments, individual teaching notes,
full Hindi text, and clause/idiom explanations. Tool displays that were
truncated were reread in smaller batches. All 31 repeated refrains of Surah 55
were read in their own surrounding passages rather than sampled once.

The root then reread every changed field in all 122 changed source rows.
`reviewer-a-reading-record.json`, `reviewer-b-reading-record.json`, and
`root-reading-ledger.json` bind these readings to exact baseline and final row
hashes. Hashing and structural checks record coverage and detect later changes;
they do not themselves perform a linguistic reading or certify an interpretation.
Human scholarly review was not performed.

## Corrections and their reasons

The changes affect **96 individual word cards**, **16 ayahs' Hindi ownership
arrays**, **55 explicit continuity notes**, and one additional note accompanying
the revised full sentence at 53:22. Thus **56 authored clause-note fields** change.
Only **one full Hindi paragraph** changes in this follow-up; correct paragraphs
and supported explanatory alternatives were retained.

| Location | Problem identified | Accepted correction |
| --- | --- | --- |
| 52:42 | `चलना` was attributed to the verb meaning “intend/want.” | `युरीदून` owns `वे … चाहते हैं`; `कैदन` owns the complete Hindi idiom `कोई चाल चलना`. Tapping `चलना` selects W3. |
| 53:29 | The standalone base of `वलम` said `और सिर्फ`, hiding the negative. | Base `और नहीं`; the note explains how the negative together with `इल्ला` supplies contextual `सिर्फ`. |
| 53:22 | `नाइंसाफ़ी की बाँट हुई` was awkward everyday Hindi. | `यह तो नाइंसाफ़ी वाला बँटवारा हुआ।` The judgment and division noun retain separate owners. |
| 53:32 | The purification verb's base absorbed the following separate reflexive object. | The verb means `पाक ठहराओ / पाक जताओ`; `अपने आपको` remains with its own Arabic word. |
| 54:44; 56:67 | A generic note about divine plural speech appeared in quoted human speech. | Notes identify the people actually speaking in these ayahs. |
| 54:45 | The verb's base included `पीठ`, which is a separate following noun. | Literal turning remains with the verb; `पीठ` stays a separate target, with the combined retreat idiom explained. |
| 51:40; 54:19,31,34; 56:65,70 | A Hindi subject printed once was missing from another Arabic verb that explicitly contains that subject. | Share only `हमने` or `हम`, preserving each verb, object, conjunction and negative separately. |
| 57:14 | The shared subject needs different Hindi case marking across coordinated verbs. | Split the displayed `तुमने` into adjacent `तुम` and `ने` spans without adding a space. The waiting verb shares `तुम` only; the trapping and doubting verbs also share `ने`. |
| 55:33; 56:65 W6; 57:23 | Another verb with an explicit plural subject lacked the printed subject's shared ownership. | Share only `तुम`, leaving ability, surprise, grief, pride and the other predicates separate. |

Other scoped cards restore conjunctions, attached pronouns, relative/negative
particle senses, literal noun meanings and context-dependent verb senses.
These are authored overrides for the reviewed ayahs; the global lexicon is
unchanged. The complete before/after rows and reasons are in
`reviewer-a-changes.json`, `reviewer-b-changes.json`, and `change-summary.json`.

### Source, export and actual popup agreement

The new all-word parity check found seven singleton link glosses that still had
the old shorter contextual meaning after their reviewed word-card overrides
were corrected: 55:33 W7; 56:65 W3/W6; 56:70 W3; 57:14 W10/W11; and 57:23 W7.
The expanded export used the custom meaning while the compact runtime serialized
the older link gloss. Those seven authored glosses were synchronized to the
already-reviewed context, then the complete Hindi layer was rebuilt. The final
gate checks all **2,528 body words**, not just these seven examples, across
authored source, expanded export and the actual runtime payload.

### Clause continuity and interpretation

New notes explicitly connect such passages as 51:32–34; the oath and answer at
52:1–7; 52:17–20; the scriptures' teaching beginning at 53:38; 54:19–20 and
54:34–35; the carried subject at 55:1–4; the purpose at 55:7–8; the lists at
55:11–12 and 56:17–21; 56:49–52; 56:60–61; the oath at 56:75–80; and 57:22–24.
The notes distinguish a continued subject, description, purpose, list or oath
answer without inventing a new Arabic word identity.

Supported existing explanations remain qualified, including 51:47, the seeing
passages of Surah 53, 54:47, 57:19, the pronoun in 57:22, the exception in 57:27,
and the first `ला` in 57:29. The opening of Surah 56 describes the continuing
resurrection scene without declaring a disputed grammatical answer uniquely
settled. The 57:23 note distinguishes the admonition against boastful pride from
ordinary human grief and happiness.

## Reader verification design

The API 35 suite exercises the production Android text views and Hindi linking
classes using **Robolectric with native text graphics**, at **360 px and 510 px**.
It checks collapsed and expanded Hindi layouts. This is programmatic Android
simulation; no AVD or physical-phone session is claimed.

The complete Para 27 traversal checks every Arabic body word and opening word,
every Hindi lexical target, exact Arabic identities, exact selected Hindi
fragments, singleton Arabic underlines and visible meanings. Eligible Arabic
targets are tested both from a clear selection and after another word is already
selected. Each Para 27 word must retain its complete trimmed clause explanation.
Independent Hindi reverse cases also require fresh callbacks and a singleton
selected Arabic word; fresh long presses are included in the independent
reverse and note tests.

Four new native methods add **318 independently authored expectations**:

| Expectation type | A | B | Total |
| --- | ---: | ---: | ---: |
| Complete Arabic-to-Hindi selection | 39 | 33 | 72 |
| Hindi-to-Arabic primary target | 64 | 31 | 95 |
| Exact base/context and teaching note | 63 | 33 | 96 |
| Clause boundaries | 5 | 6 | 11 |
| Visible word and clause notes | 11 | 33 | 44 |

The 44 note cases run through Arabic taps, Hindi taps and Hindi long presses in
both layouts at both widths: **528 gesture checks**. These semantic expectations
are authored separately from production owner arrays. The structural traversal
also checks every target against its actual loaded ownership.

All four new methods were run on immutable baseline assets and failed on real
semantic assertions, with zero harness errors or skipped tests. They detect a
wrong negative base, a missing shared subject, the absent continuation note and
the wrong reverse target for `चलना`. `baseline-regression-evidence.json` records
the exact final Java/fixture hashes and failures.

During the first candidate native run, two newly written assertions were found
to be overstrict: the renderer trims trailing note whitespace, and a short
expected phrase can legitimately occur in both a word lesson and a clause
explanation. The final assertions compare complete trimmed lessons, retain both
independent excerpts and all exact-selection checks, and require deduplication
when the two complete notes are identical. The final full suite starts afresh
with fixed inputs and rejects failures, errors, skips, flaky reruns, omissions,
duplicate method execution and before/after input-hash drift.

## Preservation of earlier reviews

The original Arabic and reference inputs are unchanged. All **106 authored
source files outside these seven surahs**, and the **raw object bytes and parsed
rows of 51:1–30**, are protected. Source/runtime/export row inventories and all
non-Para-27 rows are preserved.

All **4,146 inherited Para 27/28 fixtures** remain in the live global and native
gates. Exactly eight justified cases change: six literal selections gain only
the corrected shared fragment, and two word cards gain the missing subject or
conjunction. All **1,421 reverse fixtures remain byte-identical**, all **2,299
Para 28 cases remain unchanged**, and every other inherited case retains its
identity and order. `legacy-fixture-transitions.json` records each precise
before/after case and reason.

`publication.py` authenticates the complete **2,560-file accepted Git tree** and
only **28 enumerated existing-file transitions**. Every other accepted file,
including earlier verifier code, archives and reports, remains byte-identical.
All **194 inherited native test method bodies** are preserved, with four new
methods bringing the suite to **198**.

The older Para 24 publication gates intentionally bind the previous snapshot.
`prior_review.py` reconstructs that complete fixed tree from authenticated
original bytes and preserved files, then runs all five unchanged Para 24 gate
commands, their nested historical checks, and both inherited builders in their
original order. Current Hindi/core checks and the complete native suite run on
the live Para 27 application. The live publication is authenticated before and
after the historical replay, including on a child-process failure.

`test_review_gate.py` has 17 controls, including coherent wrong-ownership
mutants that still pass source/runtime/export parity but fail independent
expectations. `test_publication.py` has 14 controls for immutable evidence,
exact reconstruction, command routing and failure propagation. Neither test
module mutates the live reader inputs.

## Verification receipts

Final execution results are recorded in the adjacent native, build, core,
publication and review receipts and in the pull request's required GitHub Actions
checks. The full native and build receipts must be complete before merging.
Local execution cannot create a kernel network namespace in this container;
the GitHub content job runs its rebuild and evidence checks under `unshare --net`.
No local kernel-isolation claim is made.

## Sources consulted

- Canonical Arabic and para boundaries: `source-vault/tanzil/quran-uthmani.txt`
  and `source-vault/tanzil/quran-data.js`.
- Archived comparison translations: `source-vault/translations/english_saheeh.json`,
  `urdu_jalandhari.json`, and `hindi_omari.json`.
- [Quranic Arabic Corpus, 52:42 morphology](https://corpus.quran.com/wordbyword.jsp?chapter=52&verse=42).
- [Quranic Arabic Corpus, passage including 53:29](https://corpus.quran.com/wordbyword.jsp?chapter=53&verse=28).
- [Al-Tabari, 51:45](https://quran.ksu.edu.sa/tafseer/tabary/sura51-aya45.html).
- [Ibn Kathir, 52:42](https://quran.ksu.edu.sa/tafseer/katheer/sura52-aya42.html).
- Additional ayah-specific primary references are listed with the actual findings
  in `reviewer-a-findings.md` and `reviewer-b-findings.md`.
