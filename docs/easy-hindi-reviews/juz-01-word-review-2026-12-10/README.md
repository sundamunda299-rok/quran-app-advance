# Para 1: fresh Arabic–Hindi reading and word-selection review

**Scope:** Al-Fatiha 1:1–7 and Al-Baqarah 2:1–141. This is 148 ayahs and
2,522 Arabic body words, plus the four opening Bismillah words shown with
Al-Baqarah. The accepted publication parent is `328f1e3883fef6e6835d7a1538f648356152c84e`
(merged Para 3, PR #207), recorded in `scope-baseline.json`. The original
recovered reading began at `6e57ebdb05fff2bc59a812d89bf5717125f20447`;
`scope-baseline-before-para3.json` preserves that earlier boundary.

The request was to read the current source from beginning to end, repair
meaning and everyday Hindi, inspect every clause and individual card, verify
both directions of selection, and merge the reviewed work into main while
preserving concurrent work. This directory records this fresh review rather
than reusing a previous review's claim of having read the verses.

## What was actually read

Every ayah received two complete readings by different reviewers. Each reading
included the original Arabic, the complete easy-Hindi paragraph and summary,
every individual base/context meaning and explanatory note, clause boundaries,
group members, and Hindi primary/shared owners. The readers compared the
archived Hindi Omari and Saheeh International translations alongside the
authored text. Changed fields were read again after the independent reader's
corrections. `coverage.json` binds those original observations to their actual
reviewed source hashes. The resumed seven corrections have a separate exact
predecessor/successor approval, described below; the old readers' hashes are
not relabeled as new readings.

| Ayahs | First reader | Independent second reader | Body words |
| --- | --- | --- | ---: |
| 1:1–7 and 2:1–45 | `review_001_045` | `review_046_095` | 680 |
| 2:46–70 | `review_046_095` | `runtime_audit` | 434 |
| 2:71–95 | `review_046_095` | `root` | 505 |
| 2:96–141 | `root` | `review_001_045` | 903 |
| **Total** | | | **2,522** |

| Final reviewed result | Count |
| --- | ---: |
| Ayahs with any source/card/note/ownership correction | 130 |
| Main easy-Hindi paragraphs changed | 26 |
| Summaries changed | 0 |
| Individual cards with a changed base, context, or explanation | 433 |
| Runtime clauses | 422 |
| Alignment links, including genuine groups | 2,463 |
| Genuine multiword groups | 55 |
| Hindi segments with shared forward contributors | 153 |
| Independent complete forward-selection cases | 201 |
| Independent reverse-selection cases | 195 |
| Independent individual card cases | 99 |
| Independent neutral-fragment cases | 5 |
| Independent clause-boundary cases | 16 |

`accepted-changes.json` identifies the recovered changes and their reasons;
`resumed-corrections.json` and its separate approval document the later seven
repairs. `final-change-statistics.json` compares the final publication with
incoming accepted main, and `card-change-inventory.json` separately counts
effective individual card differences. Of the 433 changed cards, 331 have a
base-meaning change, 160 a context-meaning change and 431 an explanatory-note change; these categories
overlap and must not be added as a count of distinct cards.
`card-change-inventory-before-resume.json` preserves the recovered 426-card
inventory without presenting it as the final result.

The structural checker does not claim to read or understand an ayah. The
per-ayah observations and separately authored expected selections are the
record of the semantic work; automatic checks establish narrower properties
such as exact ownership, source/export parity, and actual Android behavior.

## Resumed complete rereading

The previous workspace and its completed ten-method native run were recovered.
A new independent reader then read all 148 ayahs and every displayed word card,
clause and owner again. `resumed-content-review.json` records those actual
reading inputs. That reading found seven further narrow improvements:

- **2:47:** attach `की` in `इसराईल की औलाद` to Israel, preserve the separate
  vocative/children target, clarify five literal/context cards, and keep the
  address with its remembering command. The repeated opening in 2:122 provides
  an exact Arabic comparison.
- **2:54, 2:55 and 2:61:** join each opening vocative to its first complete
  statement. Every individual word owner and the main Hindi remain unchanged.
- **2:63:** share only `तुम` with the plural verb; `ताकि` stays on its own
  particle and the Hindi tap keeps its original primary target.
- **2:85:** include the explicit expulsion referent when selecting `وَهُوَ`,
  while keeping the Hindi event phrase's primary reverse target on
  `إِخْرَاجُهُمْ`.
- **2:102:** share `वे` with the plural knowing verb, matching the identical
  construction in 2:103; the auxiliary remains the Hindi reverse primary.

The root reviewer independently read every proposed delta with the Arabic and
approved the exact before/after rows in `resumed-corrections-approval.json`.
That approval binds the original proposal bytes and distinct observations.
The proposal retains its original proposed status as historical evidence;
the separate approval and current-source equality establish its application.
The seven changes do not alter any main paragraph or summary. Their eight
forward, eight reverse, seven card and four clause cases are appended to the
original independent expectations. No old reader observation is rewritten.

## Main corrections

### Meaning and everyday Hindi

- In 2:49, the slaughtering verb is expressed specifically instead of losing
  that distinction in a generic killing verb.
- In 2:58, the relation in مِنْهَا is retained in the food instruction.
- In 2:76, the contextual meaning of disclosed/explained information is used
  instead of an awkward literal opening expression.
- In 2:99 and 2:83, negative-plus-exception constructions are rendered as
  natural exclusive Hindi. A supplied indefinite expression is no longer
  falsely attributed to the exception particle alone.
- In 2:100, 2:105 and 2:109, `में से` makes the partitive relation explicit.
- In 2:102, separating a husband and wife is described as the action stated in
  the verse, not reduced to the ability to do it. The card for `हम` explicitly
  identifies Harut and Marut as the speakers in that passage.
- In 2:113 and 2:118, the word order and comparison read naturally in Hindi.
- In 2:128, the possessive suffix in the rites expression is preserved in
  `हमारी इबादत के तरीक़े`.
- In 2:134 and 2:141, the parallel statements about each community's earned
  deeds are complete and consistent. `गुज़र चुके हैं` separates the going
  verb from the completion particle.
- In 2:137, the wording clearly refers to the same beliefs, not merely a
  similar manner of believing. In 2:139, exclusive, sincere worship is
  expressed in clear Hindi.

These examples do not imply that every edited ayah had an incorrect main
translation. Many edits concern a single word card, a grammatical relation,
a subject shared by two verbs, or an explanation beneath an otherwise sound
paragraph. The exact before/after rows and reasons are retained in the three
reviewer proposal files and the separate Fatiha proposal file.

### Word cards and precise ownership

The review distinguishes a word's own meaning from a contextual phrase. It
restores relevant conjunctions, prepositions, passive forms, plural subjects,
and pronoun referents in cards without assigning an entire neighboring phrase
to the individual word. Examples include وَمِنَ in 2:8, the near-event verb
in 2:20, the two quoted expressions in 2:104, and the prohibition/emphasis
members in 2:132.

Possessive Hindi endings such as `की` and `के` now follow the actual possessor
where appropriate: Allah's permission, Solomon's rule, Abraham's religion,
Mary's son, and the ancestors named in 2:133. Separable source phrases such
as مِنْ عِندِ have separate word targets. Genuine multiword idioms retain their
groups and individual explanatory cards.

An explicit Hindi subject such as `हम`, `तुम`, or `वे` can serve more than one
Arabic verb. Forward selection includes that shared fragment for each actual
contributor. A separately expressed past auxiliary remains on its own Arabic
word; it is not automatically assigned to every neighboring verb.

Five explanatory additions have no standalone Arabic word at that location:
`तो कहा` in 2:63 and 2:93, `वह जाने कि` in 2:97, `उन्होंने कहा` in 2:127,
and `हम` in 2:135. They are explicitly neutral, with reasons in
`neutral-cases.json`. They must not open an unrelated word card, move an Arabic
underline, or disturb an existing pinned selection.

### Direction of selection

The existing reader deliberately has a primary Hindi owner. Tapping a Hindi
fragment selects that primary Arabic word, or the complete primary group for
a genuine phrase. Shared ownership means that touching another contributing
Arabic word can also paint that same Hindi fragment. It does **not** mean
that every shared contributor is underlined by a Hindi tap. This distinction
is tested explicitly; see `README-native.md` for the production code paths.

The clause background is also different from the word underline. The former
shows the complete reading unit; the latter identifies the exact word/group
opened in the card. Vocatives were kept with their associated command or
prayer where an isolated heading would fragment the meaning.

## Reference discipline

The canonical Arabic is the repository's existing Tanzil Uthmani archive.
The local reference translations are under `source-vault/translations/`;
their attribution and archived text remain unchanged. Additional primary
checks were used where grammar or an acknowledged interpretation required
care:

- [Para 1 boundary and Arabic text](https://quran.com/juz/1)
- [Hindi Omari, Al-Baqarah](https://quranenc.com/en/browse/hindi_omari/2)
- [Word morphology for 2:102](https://corpus.quran.com/wordbyword.jsp?chapter=2&verse=102)
- [Word morphology around 2:106](https://corpus.quran.com/wordbyword.jsp?chapter=2&verse=106)
- [Conjunction and pronoun in 2:85:19](https://corpus.quran.com/wordbyword.jsp?chapter=2&verse=85)
- [Tabari on 2:97](https://quran.ksu.edu.sa/tafseer/tabary/sura2-aya97.html)
- [Ibn Kathir on 2:26](https://quran.ksu.edu.sa/tafseer/katheer/sura2-aya26.html)
- [Tabari on 2:61](https://quran.ksu.edu.sa/tafseer/tabary/sura2-aya61.html)

Supported interpretive differences, such as the size comparison in 2:26 and
the food term in 2:61, were explained rather than silently replaced with a
different reading presented as the only possible meaning. This is an AI
source-comparison and editorial review; it does not record a human scholar's
certification.

## Verification and retained evidence

`verify.py` checks all 148 source rows, canonical word identities, nonempty
individual card fields, source/export/runtime parity, every word's linked
selection, every neutral lexical fragment, and independently written complete
selection/reverse/card/clause cases. It also checks the final review hashes
and the outside-scope preservation manifest. The numeric result is retained
in `verification.json`.

`ParaOneReviewTest.java` runs on Android API 35 through Robolectric with the
production reader classes and font. The separate ten-method suite covers
all Arabic and Hindi lexical targets at 360 px and 510 px, tap and long press,
cleared and previously selected Arabic states, collapsed and expanded Hindi,
all individual ContentStore card fields, exact independent expected targets,
clause boundary gestures, and neutral taps in cleared, selected and pinned
states. Input hashes are recorded around every method. A dependency failure,
missing XML result, skipped case, failed test or changed input cannot count
as a pass. This is native Android execution, not a physical handset test.

Older tests remain active. Exact predecessor inline expectations are preserved
in place; narrowly scoped transition records retain the reviewed before/after
meaning and provenance where a current correction intentionally supersedes
an old literal. Historical snapshot gates are retained through the existing
integration pattern, not removed or weakened.

Run the source/card/ownership checks after building content:

```sh
python3 tools/build_content.py
python3 tools/validate_easy_hindi.py
python3 docs/easy-hindi-reviews/juz-01-word-review-2026-12-10/verify.py
```

The exact native command and the verification summary are in
`README-native.md` and `native-verification.json`.

## Scope and concurrent work

`scope-baseline.json` protects the accepted parent's original Arabic,
reference translations, production Java, fonts, other authored surahs, and
Baqarah 2:142–286. Only Para 1 content is changed; the content edition,
generated manifests, review documentation and verification wiring accompany
that content change. Integration checks use the accepted parent and preserve
other agents' published work.

The combined edition is **1.3.98**. All **4,075 incoming files** must remain
identical or be one of the twelve explicitly authenticated Para 1 successors.
All **336 incoming native methods** remain active, supplemented by the
dedicated ten-method Para 1 suite. The global validation inventory retains all
117 original cases and adds one precise particle/verb regression.

The incoming Para 3 publication is preserved across **378 exact layer rows**
for its 126 ayahs, and its 144 forward, 167 reverse, 139 card, 35 clause and
three text expectations are exercised on the live combined data. Para 2,
Para 4 and Para 6 semantic/card/reading checks also remain live. Their original
whole-file scope gates and all accepted offline commands execute unchanged
inside authenticated accepted snapshots. These preservation checks give no
new reading credit for another para.
