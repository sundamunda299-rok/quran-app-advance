# Para 25: complete fresh rereading, 9 December 2026

Edition **1.3.71** applies **22 reviewed ayah corrections** within **41:47–45:37**.
The starting point is accepted main commit
ae01510318a6ddf82c4bb7d3606fd6d9842864d8, tree
1908ce14b7bf2987a21ec963edc336b5b7f86433. The review covers **246 ayahs,
2,668 Arabic body words, 373 authored clauses and 464 visible runtime clauses**,
plus 16 opening words. Earlier accepted fixes are not counted as new findings.

## What was actually read

Three reviewers each read every assigned ayah, Arabic word, Hindi paragraph,
base/context card meaning, teaching note, clause and link owner. Their second
complete passes reread words, paragraphs and ownership. The integrating reviewer
independently read all 246 ayahs, all Arabic words, all base/context meanings,
clauses and both directions of the Hindi owners across the whole para.

| Assigned scope | Ayahs | Arabic body words | Visible clauses |
| --- | ---: | ---: | ---: |
| 41:47–54 and 42:1–53 | 61 | 1,004 | 153 |
| 43:1–89 | 89 | 830 | 150 |
| 44:1–59 and 45:1–37 | 96 | 834 | 161 |
| Total | 246 | 2,668 | 464 |

A different reviewer subsequently reread the **complete 22 changed ayahs**,
including their **286 Arabic cards and 48 visible clause notes**, then checked
the source, expanded export and compact runtime data against one another. The
integrating reviewer also reread all changed paragraphs, cards and new notes.
Four small wording improvements to the newly written notes received a further
independent check before the final source successors were sealed.

The primary first passes covered every teaching note. We do not claim that the
root or every second pass independently reread every unchanged note. The three
reviewer reading files, root-reading.json and final-cross-review.json record the
actual scope and limits. Hashes and tests establish data and behavior consistency;
they do not perform linguistic reading.

## Accepted corrections

### Four clearer main paragraphs

| Ayah | Previous wording | Reviewed wording |
| --- | --- | --- |
| 41:49 | तो मायूस, उम्मीद खो देने वाला हो जाता है। | **तो बहुत मायूस हो जाता है, उम्मीद खो बैठता है।** The two intensive qualities retain distinct Hindi predicates and selections. |
| 41:51 | जब हम इंसान पर नेमत करते हैं | **जब हम इंसान को नेमत देते हैं**. The verb and recipient now use an ordinary Hindi construction. |
| 43:43 | तो मज़बूती से पकड़े रहो उसको जो तुम्हारी ओर वह्य की गई है। | **तो तुम्हारी ओर जो वह्य की गई है, उसे मज़बूती से पकड़े रहो।** The relative clause and its returning pronoun retain the same referent. |
| 43:63 | कुछ वे बातें तुम्हारे लिए | **तुम्हारे लिए वे कुछ बातें**. The word order is clearer and still says some of the disputed matters. |

These are wording and precision corrections. The review did not establish a new
wholesale reversal of the Arabic meaning in the main translation.

### Standalone card meanings and pronouns

Seven standalone card glosses now include the suffix or prepositional relation
already present in the Arabic word:

| Arabic location | Before | After |
| --- | --- | --- |
| 43:24, word 7, عَلَيْهِ | पर | **उस पर** |
| 43:24, word 13, بِهِ | के साथ | **उसके साथ** |
| 43:63, word 14, فِيهِ | में | **उसमें** |
| 45:9, word 9, لَهُمْ | के लिए | **उनके लिए** |
| 45:12, word 4, لَكُمُ | तुम्हारे | **तुम्हारे लिए** |
| 45:13, word 2, لَكُم | तुम्हारे | **तुम्हारे लिए** |
| 45:17, word 23, فِيهِ | में | **उसमें** |

Contextual Hindi sometimes uses a relative expression such as जिसपर or जिनमें,
or the idiom तुम्हारे काम में लगाना. Those contextual selections remain precise;
the standalone card now explains the complete Arabic word as well. The notes
explain the difference instead of forcing a redundant pronoun into the sentence.

The pronouns in **42:26, 42:41 and 45:9** also share the Hindi referent that the
sentence states once. For example, لَهُمْ in 45:9 now contributes **ऐसे लोगों के
लिए**, while the earlier demonstrative remains the primary owner of ऐसे लोगों.
The extra conjunction or consequence particle is not accidentally included.

In **44:49**, أَنتَ now selects **तू ही तो**, including its actual pronoun. The
single Hindi तू is shared with the pronoun suffix in إِنَّكَ. Tapping Hindi तू
selects أَنتَ as its explicit primary word. The teaching note retains the mocking
address in its context.

Two further base meanings accompany the wording corrections: 41:51 word 2 now
has हमने नेमत दी as its standalone form, and 42:11 word 11 has जोड़े without
incorrectly absorbing the additive भी. In total **27 effective cards** change,
including **nine standalone base meanings**. The exact old and new cards appear
in word-card-changes.json.

### Exact shared case markers

Ten coordinated expressions previously assigned a final Hindi case marker only
to the last Arabic noun. The final **का, की, को or के** is now shared with the
first noun as well, without sharing the neighboring noun:

**42:11, 42:12, 42:29, 42:49, 43:9, 43:82, 44:7, 45:5, 45:22 and 45:27.**

For example, in 42:11:

| Tap | Complete selected contribution |
| --- | --- |
| Arabic ٱلسَّمَٰوَٰتِ | आसमानों and the shared का |
| Arabic وَٱلْأَرْضِ | और ज़मीन का |
| Hindi आसमानों | ٱلسَّمَٰوَٰتِ only |
| Hindi का | وَٱلْأَرْضِ, its single primary owner |

A shared Hindi grammatical marker can have more than one valid Arabic
contributor. The reverse primary target is explicit and deterministic; it must
not cause an unrelated Arabic word to become selected.

In **42:11**, the additive भी now belongs with وَمِنَ instead of the noun
أَزْوَاجًا. Noncontiguous card contributions are displayed clearly as
**और … के … भी** and, in 43:43, **जो … उसे**. The separators clarify the card;
they do not alter the main Hindi text or add tap targets.

All source predecessors, final successors and reasons are retained in
changes.json. **224 of 246 ayahs required no new source change**. This is a change
count, not an accuracy percentage or a scholarly certification.

## Complete alignment scope

| Category | Final count |
| --- | ---: |
| Arabic body words | 2,668 |
| Opening Arabic words | 16 |
| Visible runtime clauses | 464 |
| Expanded Hindi spans | 3,088 |
| Local body Hindi lexical targets | 5,685 |
| Earlier-ayah Hindi lexical targets | 5, in 4 fragments |
| Unowned meaningful body Hindi targets | 0 |
| Changed source ayahs | 22 |
| Changed main Hindi paragraphs | 4 |
| Changed effective cards | 27 |

The four continued fragments remain exact: the two-word की ओर at **42:53**
continues the path word at **42:52, word 25**; three occurrences of में at
**45:5** continue the preposition at **45:4, word 1**. They are not missing local
owners. Unowned punctuation is distinct from an unowned meaningful Hindi word.

The four Bismillah openings retain their accepted separate opening identities.
The canonical Arabic, archived reference translations, and ayahs outside this
para remain unchanged.

## Behavioral checks and preserved earlier evidence

- The production compiler regenerates the Hindi pack. Current source rows,
  expanded output, compact Android assets and effective word cards must agree.
- **146 new independently authored fixtures** cover all 22 changed ayahs:
  **49 complete Arabic-to-Hindi selections, 70 Hindi-to-Arabic primary targets,
  and 27 displayed cards**. The selections include relevant neighboring words
  so an overbroad highlight cannot pass as correct.
- Three new native test methods use the production Android reader at **360 and
  510 px**, in both collapsed and expanded Hindi layouts. Forward and reverse
  cases use fresh taps and long presses; reverse cases also require precisely
  one Arabic underline and the matching card identity.
- The complete native inventory is **223 methods**, preserving every one of
  the preceding 220 methods. The inherited 110 executed Python tests remain.
  No production Java change was needed.
- Exactly **three** earlier literal assertions became stale because of the new
  41:49 predicates and the 42:11 additive link. Their original fixture file is
  unchanged. Sealed before/after transitions retain the same ayah and Arabic
  word identities, and both Python and Java apply the same transitions after
  the earlier accepted overlays.
- The first full-suite CI attempt exposed one additional stale **aggregate**
  assertion in the shared traversal helper. The rewritten 41:49 has 21 local
  Hindi lexical targets instead of 20; all other ayahs keep their totals.
  The exact expected traversal count is therefore **5,685 body targets + 48
  opening targets = 5,733**, replacing 5,732. The assertion remains exact and
  every inherited test body remains intact. native-aggregate-transition.json
  records the independent recount, precise helper change and original failure.
- All inherited Para 25 semantic fixtures still run against current data. The
  unaffected latest Para 27 fixtures also remain live. Existing live Para 24,
  28 and 29 workflow checks remain in place.
- Older exact-publication contracts describe their accepted historical trees.
  CI replays those immutable gates in authenticated snapshots. The new live
  integration guard separately pins the 22 independently reviewed successors,
  enforces source scope, preserves other baseline files and rejects stale
  compiled data. Eleven negative controls exercise the important failure paths,
  including rejection of the stale native aggregate count.

Local verification is recorded in local-verification.json. The execution host
has no Maven installation, so no local native execution is claimed. The current
pull request must pass the full **Verify offline content** workflow, including
native reader tests and the Android/offline build, before merge. A passing run
for an earlier commit is not execution evidence for this change.

The first CI attempt passed the complete offline/Android build job and all three
new focused Para 25 native methods. Its full native traversal stopped at the
stale aggregate: 197 methods executed, 196 passed, one failed, with no errors or
skips; 26 methods had not yet run. That attempt is recorded as failed, not as a
complete native pass. After the exact count correction, the full 223-method
suite is required again for the new head before merge.

## Reference decisions

The stored Arabic and reference translations were read alongside the edition.
Targeted primary checks included:

- [Quranic Arabic Corpus, 43:24 word 7](https://corpus.quran.com/wordmorphology.jsp?location=(43:24:7)):
  the preposition and third-person suffix are both present in عَلَيْهِ.
- [Quranic Arabic Corpus, 45:17 word 23](https://corpus.quran.com/wordmorphology.jsp?location=(45:17:23)):
  فِيهِ includes the pronoun as well as the preposition.
- [Quranic Arabic Corpus, 44:49 word 3](https://corpus.quran.com/wordmorphology.jsp?location=(44:49:3)):
  أَنتَ is an independent second-person pronoun, in addition to its contextual
  emphasis.

Other primary-source checks and valid retained interpretations are listed in
the assigned reviewers' reports. In particular, alternative accepted readings
in 42:23, 43:61 and 45:23 were not automatically classified as translation errors.
This is an AI editorial and software review. No human scholarly approval or
physical-device testing was performed during this pass.
