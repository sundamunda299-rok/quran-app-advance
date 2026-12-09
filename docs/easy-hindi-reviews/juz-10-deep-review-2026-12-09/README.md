# Para 10: complete Arabic/Hindi reading and precise bidirectional selections

Date: 2026-12-09. Edition: **1.3.85**. Accepted starting main:
`3494c42760bf614c649965ddd54f609eb302202b`.

## Scope and result

This review covers **Al-Anfal 8:41–75 and At-Tawbah 9:1–92**. The Tanzil
boundaries give **127 ayahs and 2,389 Arabic body words**, with no opening
Bismillah in this range. Every ayah received two independent AI readings.

| Reviewed result | Count |
| --- | ---: |
| Ayahs read in each complete pass | 127 |
| Arabic words/cards read in each complete pass | 2,389 |
| Final reading clauses | 317 |
| Source ayah records changed | 77 |
| Full Hindi paragraphs changed | 36 |
| Summaries changed | 8 |
| Effective base/context/note card triplets changed | 170 |
| Cards with changed base meanings | 117 |
| Cards with changed contextual meanings | 91 |
| Cards with changed teaching notes | 152 |
| Hindi lexical targets with explicit owners | 5,380 |
| Meaningful unlinked Hindi fragments | 0 |
| Retained genuine phrase groups / member cards | 29 / 59 |

Card-field totals overlap because one card can change more than one field.
Paragraph changes include natural word-order improvements, not just meaning
errors. The exact before/after card and paragraph changes are in
[changes.json](changes.json). The independent final expectations are in
[literal-cases.json](literal-cases.json), [reverse-cases.json](reverse-cases.json),
[base-cases.json](base-cases.json), [clause-cases.json](clause-cases.json) and
[text-cases.json](text-cases.json).

## Two actual readings

The three first readers divided the para into contiguous sections. On the
second pass they rotated sections, so no reviewer merely rechecked their own
first-pass decisions. Each second reviewer read unchanged ayahs as well as
changed ones.

| Section | Ayahs / words | First reader | Independent second reader |
| --- | ---: | --- | --- |
| 8:41–75 | 35 / 644 | `review_anfal` | `review_tawbah_a` |
| 9:1–45 | 45 / 895 | `review_tawbah_a` | `review_tawbah_b` |
| 9:46–92 | 47 / 850 | `review_tawbah_b` | `review_anfal` |

The six [reading records](readings/) contain individual ayah findings, source
references and input identities. [reading-coverage.json](reading-coverage.json)
authenticates all 127 coordinates and all 2,389 words in each pass. Counting
records is a coverage check; it is not presented as a substitute for reading.

Each reader examined the canonical Arabic words, full Hindi paragraph, summary,
clause notes, every effective base/context/teaching-note card, and every primary
and shared Hindi owner. They traced both Arabic-to-Hindi membership and the
primary Arabic result of a Hindi tap. Archived Hindi Omari, English Saheeh and,
where recorded, Urdu Jalandhari/Rwwad translations were compared. The root
reviewer read all complete Arabic/Hindi paragraphs and all proposed corrections.
The Anfal and later Tawbah first readers also cross-reviewed the additional
second-pass changes to their original sections. These receipts and the small
agreed note clarifications are preserved in `readings/`.

## Meaning and language decisions

- **8:48 and 8:52 — العقاب:** The lexical card is **सज़ा**. A noun should not
  teach the whole sentence predicate “सज़ा देने वाला है” as its standalone
  meaning. The contextual sentence remains complete. The reciprocal seeing
  verb in 8:48 is also explained separately from the natural contextual phrase
  **आमने-सामने आईं**.
- **8:59:** The escape assertion is now **यह न समझें कि वे बच निकले हैं**.
  This is clear everyday Hindi; the complete **वे बच निकले हैं** belongs to
  the Arabic escape verb.
- **8:60:** The preparation sentence reads **उनके मुकाबले के लिए ताक़त और
  तैयार घोड़ों का जितना इंतज़ाम कर सकते हो, करो।** The two Arabic مِن
  relations retain their lexical meanings while explaining the one written
  Hindi **का** used by the coordinated construction.
- **9:17:** The standalone meaning of كان is distinguished from the whole
  construction. The note ends **अकेले काना का मतलब यह काम नहीं है।**
- **9:40:** **वे अपने साथी से कह रहे थे** places the subject naturally.
  Word 17 owns **वे** and **कह रहे थे**; **अपने साथी से** remains word 18's
  separate meaning.
- **9:54:** The opening now says **उनके खर्च के कबूल होने में बस यही बातें
  रुकावट हैं कि…**. Its following coordinated causes keep their own objects,
  predicates and restrictive particles. Words 12–22 form one connected reading
  clause so the cause list can share its final conjunction precisely.
- **9:60:** The heart noun remains distinct from the people whose hearts are
  to be reconciled. The separate additive **भी** belonging to word 9 is kept;
  it is not replaced mechanically with another list's **और**.
- **9:62:** The consequent **तो** belongs to the **अगर…तो** condition, rather
  than the divine name. The singular suffix is explained with a qualified
  reference to tafsir, without presenting a disputed grammatical explanation
  as the only possible reading.
- **9:81:** The relative subject owns **वे** and the causal construction owns
  **कि**. The conjunction on word 7 is preserved in the lexical base and its
  sentence-boundary explanation; it does not borrow word 15's later **और**.
- **9:90:** **रेगिस्तान में रहने वाले अरबों** preserves the specificity of
  الأعراب, rather than referring generally to all desert residents.

Established contextual readings were retained where the compared sources
support them, including 8:67's battle context, 9:16's testing/disclosure wording,
9:29's existing own-hand interpretation, 9:43's pardon opening and 9:87's
contextual description of those staying behind. This review does not claim to
settle differences among tafsir traditions.

Useful primary reference checks include the
[Quranic Arabic Corpus analysis of 8:48:36](https://corpus.quran.com/wordmorphology.jsp?location=(8:48:36)),
[9:90:4](https://corpus.quran.com/wordmorphology.jsp?location=(9:90:4)),
and [Quran.com 9:62](https://quran.com/en/at-tawbah/62). More ayah-specific
references are recorded in the six reading ledgers. The archived Arabic text
and source translations were not edited.

## Exact selection behavior

A shared Hindi phrase can express meaning from more than one Arabic word.
Every contributor receives its precise shared fragment, while the Hindi
fragment retains one explicit primary Arabic owner. This does not make its
neighboring nouns, verbs or case markers selectable together indiscriminately.

The review repairs repeated conjunctions in compact lists, including 8:41,
8:60, 8:72/74/75 and 9:5/13/14/16/20/21/24/31/54/60/65/70/91. In 9:24,
the family/property list and the Allah/Messenger/striving list keep different
**और** targets. In 9:35 the shared **और** and **को** are limited to the
coordinated body parts. The sentence-boundary conjunction in 9:81 is explicitly
handled differently because it has no separate written Hindi conjunction.

The compressed Hindi **वही** in 8:74 and 9:88 and **यही** in 9:72 remain
whole readable words. Their Arabic components have separate links and cards.
The one primary Hindi target is documented and tested; no artificial split of
a Devanagari letter is introduced. The remaining 29 genuine idiomatic/phrase
groups and their 59 independently explained members are listed in
[retained-groups.json](retained-groups.json).

## Regression and preservation checks

The new semantic fixture sets protect complete selected character sets,
independently authored reverse owners, visible word-card meanings/notes,
corrected paragraphs and two distinct 9:11 clause notes. Historical JSON
fixture files retain their original bytes. Each changed historical expectation
has an exact predecessor, successor and semantic reason in
[native-fixture-transition-cases.json](native-fixture-transition-cases.json).
Old inline assertions likewise retain their original method bodies and receive
only exact reviewed predecessor-to-successor updates.

The API 35 Robolectric harness uses the production Android reader classes and
real text layout/hit-testing. It covers 360 and 510 px, collapsed and expanded
Hindi, Arabic taps from clear and different selections, and fresh Hindi taps
and holds. A separate Android-loaded parity test compares all 2,389
base/context/note triplets with the expanded export. The exact execution
results and tested-input receipts are retained under [tests/](tests/).

| Executed verification | Result |
| --- | --- |
| Complete Python alignment/regression suite | 117 tests passed |
| Complete authored Hindi structure gate | 6,229 authored ayahs, zero missing/pending |
| Offline content build | 6,236 ayahs and five complete attributed translations passed |
| Native bounded-runner controls | 21 tests passed |
| Final focused Android suite, including retained Para 5–10 fixtures | 15 methods passed; zero failures, errors or skips |
| Actual Android-loaded base/context/note parity | All 2,389 triplets agree |
| Final native input identity | All 456 source/asset/fixture hashes unchanged during execution |

The final native traversal checked all 127 ayahs, 2,389 Arabic targets and 5,380
Hindi targets at each width, with both Hindi layouts. The new independent
fixtures add 150 complete selections, 149 reverse cases and 164 word-card cases.
All 24 historical JSON successors and eight inline successors retain their
exact predecessors and review reasons. The old 280 native test bodies remain
intact, with four new methods added to the complete CI inventory.

One parallel JVM emitted a performance-counter file-lock warning under
`/tmp/hsperfdata_agent`; both Surefire reports contain every requested passing
method, and both commands exited successfully. This diagnostic did not skip a
test or change the hashed inputs.

[scope-proof.json](scope-proof.json) compares 356 tracked content files with
the accepted baseline. Only the two requested surahs in the editable,
expanded and compact layers, plus both manifests, change. All 348 other
tracked content files match their previous hashes. Within surahs 8 and 9,
all 77 out-of-Para-10 ayahs remain identical in each of the three layers.
Canonical Arabic, archived translations and production Android Java retain
their previous bytes.

The publication wrapper verifies this current successor and runs the earlier
sealed publication gates on an authenticated checkout of accepted main. It
preserves the historical commands and their arguments; live Para 10 semantic
checks and the full current reader tests run on this checkout. This permits a
new scoped edition without rewriting another para's accepted review evidence.

These are AI readings and automated native-layout checks. No human scholar
review or physical-device test is claimed.

## CI follow-up: synthetic parallel-runner inputs

The initial PR #198 CI run `48299918410` stopped in the parallel-runner controls
before Maven execution. Their temporary repository lacked
`data/easy-hindi/008.json`, which the new Para 10 input hashing now requires;
the later missing `results.json` errors were consequences of that early failure.
The synthetic setup now supplies the four Surah 8/9 source and expanded-export
files. **All 32 parallel-runner controls pass**, with every existing assertion
unchanged. The publication boundary permits only those two added fixture lines
as its fifteenth exact successor. The diagnosis and passing log are retained in
[parallel-runner-ci-followup.json](tests/parallel-runner-ci-followup.json) and
[parallel-runner-controls-ci-followup.log](tests/parallel-runner-controls-ci-followup.log).

The earlier focused native execution remains its original 15-method run and
456-input receipt. All 456 recorded inputs still match; that receipt used
`run_all.input_hashes` and does not contain the parallel fixture file. The full
parallel CI runner separately includes that file through `CONTROL_INPUTS`, so
its next receipt records the updated fixture hash. This setup correction does
not relabel the earlier native run or claim a new native execution.
