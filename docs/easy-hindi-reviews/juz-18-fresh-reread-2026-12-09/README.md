# Para 18: fresh Arabic–Hindi reading and precise word selections

Review date: **2026-12-09**. Hindi edition: **1.3.81**.

This review covers **23:1–118, 24:1–64 and 25:1–20** from the accepted main
publication `363add2e85716f52d06115f24e80ca88079acf4e` (tree
`4d4f105d056ad61acb2c9b4ab140452d521b6f4d`). The authoring data, expanded export
and compact offline runtime contain the same **66 reviewed ayah successors**.
There are **23 changed full Hindi paragraphs** and **105 changed effective word
cards**. An effective card here means its base meaning, contextual meaning and
individual teaching note; changing a clause boundary alone is not counted as a
new word meaning.

| Scope | Ayahs read | Arabic body words | Final runtime clauses | Changed ayahs | Changed paragraphs | Changed cards |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 23:1–118 | 118 | 1,050 | 183 | 30 | 12 | 39 |
| 24:1–64 | 64 | 1,316 | 175 | 23 | 7 | 47 |
| 25:1–20 | 20 | 275 | 40 | 13 | 4 | 19 |
| **Total** | **202** | **2,641** | **398** | **66** | **23** | **105** |

Three opening basmalahs add **12 Arabic word targets**. The final paragraphs
have **5,463 local Hindi lexical targets**, plus **36 opening Hindi targets**.
There are **85 narrow shared Hindi fragments**. All body Arabic links remain
single-word links. The supplied verb in **23:20** still leads to its exact
preceding-ayah source, **23:19 word 1**; its two Hindi lexical targets are
tested separately from the local-target count.

## What was read

Four primary assignments covered 23:1–60, 23:61–118, 24:1–64 and 25:1–20.
Each was followed by an independent second reader. Together, the eight original
receipts in [readings](readings/) record **202 primary and 202 independent
ayah observations**. These records describe actual manual AI reading and
ownership tracing. A count, compiler or hash is not presented as linguistic
reading.

The completed primary work included every Arabic word, complete Hindi paragraph,
summary, base/context card, teaching note, clause and Hindi owner. The initial
Surah 24 primary pass read every base/context pair and every nontrivial note;
its remaining **651 full generated notes** were displayed with their Arabic
word identities and read in an explicit later completion pass on the frozen
final data. [That separate receipt](readings/primary-24-generic-note-completion.json)
records the exact notes and all 64 final row identities. The original primary
receipt is unchanged; the later work is not attributed to its initial pass.

The second reading covered every ayah, every Arabic word and base/context
meaning, clause and owner. Unchanged generic notes in Surah 24 were not all
displayed again by the independent reader; they are explicitly **not claimed
as a second complete note reading**. Every changed row and changed note was
cross-reviewed. The 23:1–60 second reader
rendered tautological notes as an explicit equivalent-to-context marker, as
recorded in that reader's original receipt.

The original receipts are retained without silently updating their hashes to
the final data. `read-time-rows.json` preserves the independently reviewed
23:92 stage before the final ordinary-Hindi wording follow-up.
`runtime-context-sync-stages.json` preserves source rows before the final
compact-runtime context synchronization. One original receipt calls an
expanded-export row hash `runtimeBeforeSha256`; the verifier authenticates it
against the expanded export and documents that original naming error.

The complete, exact before/after ayah records and concrete correction reasons
are in [changes.json](changes.json).

## Main corrections

| Ayah | Problem and reviewed result |
| --- | --- |
| 23:15 | The nominal plural `لَمَيِّتُونَ` was incorrectly borrowing Hindi **तुम**. Only the justified emphasis **ज़रूर** remains shared; the addressed pronoun retains its own source. |
| 23:24 | The awkward **बाप-दादा में** becomes **बाप-दादा के यहाँ** in this reported objection. |
| 23:53 | **लोगों ने अपने दीन को…** makes the people/religion referent clear after the address to messengers; it does not attribute the splitting to the messengers. |
| 23:92 | The unseen/seen construction reads **छिपी और खुली बातों का जानने वाला है**; only the common **बातों का** is shared. **साझेदार** is used consistently in the associated wording and cards. |
| 23:104 | The ungrammatical **वे उसमें मुँह खिंचे हुए होंगे** becomes **उसमें उनके होंठ खिंचे हुए होंगे**, preserving the pronoun, location and drawn-back-lips meanings. |
| 23:110 | The standalone causative card **उन्होंने तुम्हें भुला दिया** could mean that they forgot you. **उनकी वजह से तुम भूल गए** preserves the causative sense. The already correct paragraph and tap spans remain. |
| 24:1 | The adjective describing the signs is **साफ़**, and the common subjects **हमने** and **तुम** get only their matching attached-pronoun contributors. |
| 24:24 | Isolated hand/foot cards use grammatical **उनके हाथ / और उनके पैर** while the coordinated paragraph retains its valid shared **उनकी**. |
| 24:47 | **हम ईमान लाए और हमने बात मानी** gives normal Hindi case marking; **हमने** belongs directly to the obedience verb. |
| 24:52 | **और उसकी नाफ़रमानी से बचे** explains the contextual sense in ordinary Hindi. The accompanying note explains the relation to taqwa. |
| 25:8 | **बाग़ होता, जिसमें से यह खाता** supplies natural relative-clause order, with the garden relation and verb subject on their correct words. |
| 25:17 | Only **तुमने** and **वे** are shared with their matching plural verbs; **क्या** and **खुद** remain exclusive to the words expressing them. |
| 25:20 | **वे** is shared with the eating and walking verbs. Emphatic **ही** is not borrowed by the walking verb. |

Other changes improve negative word order, possessive relations, natural
standalone card meanings and explanatory summaries. The complete ledger
documents each one, including changes which leave the full paragraph intact.

Vocatives now remain with their actual instruction or prayer in **23:23,
23:51, 23:106, 23:107, 23:109, 24:21, 24:27 and 24:58**. The attention marker
in **24:64** stays with the following declaration. These nine repairs remove
orphan fragments while preserving the inner Arabic word identities and
subsequent complete clauses.

The review retained the existing explained readings in 24:26, 24:33, 24:35,
24:41 and 24:43. It did not silently replace a documented interpretive choice
with another one.

## Selection and runtime behavior

Arabic selection includes all Hindi fragments contributed by that one word,
including a narrowly shared fragment where Hindi expresses more than one
Arabic grammatical contribution once. Reverse selection retains the
fragment's fixed primary Arabic owner. A shared pronoun does not make an
entire neighbouring noun phrase, negative or verb selectable with it.
This is not a rule to attach every grammatical noun subject to every verb:
existing noun-like relative-subject phrases such as **लोग / वे लोग** retain
their reviewed lexical ownership. The new subject-sharing corrections are
the specifically reviewed reused Hindi pronouns.

The new expectations cover positive and excluded targets. For example,
selecting the verb in 25:17 includes **तुमने … भटकाया था**, but excludes
**क्या**; selecting the other verb includes **वे … भटक गए थे**, but excludes
**खुद**. Similarly, the shared **तुम** in 24:2 does not transfer **हो**, and
the shared **वे** in 24:62 does not transfer **हों** or the permission phrase
to the departure verb.

The new verifier exposed ten inconsistent card contexts: the expanded export
used the corrected custom context while the compact runtime still used the
old singleton-link gloss. The source link contexts were synchronized with
their already reviewed custom contexts. The verifier now checks all
**2,641 runtime cards against their expanded counterparts**, so the correction
is present in the Android data as well as the authoring source. Executable
compiler logic and production reader Java are unchanged.

## Executable evidence

The new independent native fixtures cover:

- **173** exact Arabic-to-Hindi selections;
- **180** fixed-primary Hindi-to-Arabic cases;
- **105** word-card cases, covering every changed effective card;
- **23** complete corrected Hindi paragraphs;
- **11** exact clause expectations, including reviewed boundaries and visible notes.

Five added JUnit methods exercise those cases on the production reader using
API 35 native graphics at **360 px and 510 px**, including collapsed/expanded
states and selection from a different Arabic word. The existing complete
Para 18 traversal still exercises all **202 ayahs**, **2,653 body/opening
Arabic words** and **5,499 local/opening Hindi lexical targets**. Exact
continuation gestures, long holds, opening identities, older semantic
fixtures and the combined Para 17–20 tests are retained.
Every target receives tap coverage. Long holds have independently specified
reverse and continuation coverage; this does not claim that every Para 18
word receives an exhaustive long hold.

The [recorded local native execution](native-test-results.json) passed all
**15 selected new, inherited and neighbouring-scope methods**, with zero
failures, errors or skips and unchanged captured inputs in every batch.
The complete Para 18 traversal dispatched **10,612 Arabic taps** and
**21,996 Hindi taps**. The final neighbouring regression also passed all
**902 ayahs in Paras 17–20** at both widths. This local selection is distinct
from the complete 262-method CI suite required below.

The complete native inventory contains **262 enabled tests**, preserving all
**257 accepted methods** and adding five. Only the two explicitly documented
old test procedures receive exact migration successors; the reviewed private
helper also updates the measured Para 18 Hindi target count and strengthens
expanded reverse selection. The immutable historical fixture files stay
unchanged. **21 exact before/after fixture successors** across five old files
are recorded in [native-fixture-transitions.json](native-fixture-transitions.json),
with unchanged case inventories, Arabic identities and explicit reasons.

The local validation commands are:

```bash
python3 tools/build_easy_hindi.py
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
python3 docs/easy-hindi-reviews/juz-18-fresh-reread-2026-12-09/verify.py
python3 docs/easy-hindi-reviews/juz-18-fresh-reread-2026-12-09/test_verification.py
python3 docs/easy-hindi-reviews/juz-18-fresh-reread-2026-12-09/integration.py
python3 docs/easy-hindi-reviews/juz-18-fresh-reread-2026-12-09/test_integration.py
```

The global structural gate covers all **6,229 authored ayahs**, with no missing
or pending clauses; the existing **111 validation tests** remain active.
The new semantic mutation controls reject wrong owners, borrowed neighbours,
missing shared fragments, stale runtime cards, altered Arabic identities,
lost continuation provenance, incomplete reading records and weakened legacy
fixture migrations. Structural success is not labelled scholarly approval.

The complete native CI job, offline rebuild, exact historical workflow
replays, Android debug/release packaging and lint are required before merge.
The native CI runner's method discovery, disjoint batch plan, no-skip/no-retry
policy and captured-input authentication remain unchanged.

## Preserving the accepted publication

[integration.py](integration.py) authenticates the fixed accepted main tree.
Its sealed contract permits exactly the reviewed 14 source/export/runtime,
metadata, native-test and workflow successors plus files inside this review
directory. Other accepted files stay byte-for-byte fixed; within shared
Surah 25, **25:21–77 remains unchanged in all three content layers**.
The previous `latestAudit` is archived intact as `paraNineteenFreshReread`.
Only the new review entry, version, status tag and three scoped pack hashes
advance. A regenerated SQLite digest must authenticate its actual database.

The original Para 19 gates and all their expected hashes are untouched.
Their complete integration gate and both mutation suites run on a separately
authenticated accepted-363 worktree, then forward the original accepted-384
Para 23 replay and all older snapshot arguments. The original Para 19 scoped
semantic, reading and reconciliation controls also run on the live checkout.
The workflow preserves the entire native job and every older replay command.

The integration tests reject out-of-18 edits, changed accepted controls,
missing native tests, unauthorized successor paths, ambiguous JSON,
redirected inputs, incorrect accepted trees, unsealed receipts and lost
historical routes. Historical expected hashes are not rewritten to make
new data pass an old assertion.

## Reference basis and limits

Arabic identities come from the repository's attributed Tanzil Uthmani
source. The archived Hindi Omari, English Saheeh and Urdu translations were
used for contextual comparison; the per-scope reading receipts list the
specific external references consulted. Particularly useful grammatical
checks include:

- [23:15 word 5: emphatic prefix and nominal plural](https://corpus.quran.com/wordmorphology.jsp?location=(23:15:5)).
- [23:110 word 4: causative verb and attached subject/object](https://corpus.quran.com/wordmorphology.jsp?location=(23:110:4)).
- [24:52: obedience, fear and mindfulness](https://quran.com/en/an-nur/52).
- [25:17: the question and plural subjects](https://corpus.quran.com/wordbyword.jsp?chapter=25&verse=17).
- [25:20: the eating and walking verbs](https://corpus.quran.com/wordbyword.jsp?chapter=25&verse=20).

This is a documented AI editorial review plus executable native reader
verification. It is not a claim of human-scholar certification or physical
phone testing. Those limits are also explicit in the published manifest.
