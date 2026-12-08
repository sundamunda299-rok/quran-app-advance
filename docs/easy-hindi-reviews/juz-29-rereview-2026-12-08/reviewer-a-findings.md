# Reviewer A — fresh Para 29 rereading, 67:1–71:28

Baseline: `a7ec4bc443e1df9240c4fb827bf58cdd1d5bbc7e`. Review date: 2026-12-08.

## Actual reading coverage

Read every one of the **206 ayahs and 1,334 canonical Arabic body words** in Surahs 67–71. Each bounded display included canonical Arabic, complete Hindi, authored primary/shared owners, effective individual base/context/note text, refined clause boundaries and visible clause explanations. Both directions of a word tap were reasoned from the shown fragments, including shared particles and previous-ayah continuations. Identical repeated notes were read once and subsequently referenced by ID. Truncated output for 68:47 and 70:34–39 was reread explicitly with full notes.

The common four-word opening in `fatiha-hindi.json` was also read: name phrase, Allah relation and the two mercy qualities retain distinct identities; only `जो` and `है` are shared by the two qualities. The body count above excludes the twenty prefatory word occurrences in these five surahs. This reviewer does not claim a physical device test or a separate runtime traversal; engineering verification is recorded by the parent task.

`reviewer-a-reading-record.json` gives a specific retain/change conclusion for every ayah and a hash of its accepted authored row. The hashes bind content; they are not evidence that a semantic reading happened.

## Accepted changes

| Reference | Change | Reason and scope |
| --- | --- | --- |
| 69:42, word 3 | Replace unexplained `काहिन` with `भविष्य या छिपी बातें बताने का दावा करने वाले किसी व्यक्ति की` in the main Hindi; explain the same noun in the base card. | The old main text and base card merely transliterated an unfamiliar Arabic word. The long definition remains entirely with **كَاهِنٍ**. `और न` stays with word 1 and `बात है` with word 2. Its note explains the historical claim to unseen knowledge and distinguishes ordinary evidence-based inference. |
| 70:40, word 4 | Context/link gloss becomes `पूरबों के`; explain the shared genitive in the word note. | The existing highlight already included `पूरबों` plus shared `के`. The card had omitted that relation. Main Hindi and every ownership array remain unchanged. |
| 67:11 | Correct editorial metadata describing `रहमत से` as neutral and words 3–5 as a group. | Current visible phrase correctly belongs to word 3; words 4 and 5 are individual links. No visible behavior change. |
| 68:44 | Clarify that the description of the denier uses individual words 2–5 and that `निपटने दो` belongs to word 1's idiom. | Remove an ambiguous obsolete group description. No visible behavior change. |
| 69:17 | Correct metadata saying the second `फ़रिश्ते` occurrence has owner zero. | The contextual expansion correctly belongs to word 9, **ثَمَانِيَةٌ**. |
| 69:27 | Correct metadata saying `मौत` is a neutral object. | It explains the **ها** pronoun in word 1; it is neither a separate object nor unlinked text. |
| 69:45 | Describe the current separate `उसका` / `दाहिना हाथ` owners. | Retain the chosen direct-object interpretation without describing a nonexistent word 2–3 group. |

There are **two rows with visible wording/card changes and five rows with editorial-only corrections**. No authored row in Surah 71 was changed. Correct but slightly formal vocabulary was retained where a rewrite would only trade one accepted rendering for another. Concise context cards were not automatically expanded to every shared pronoun: a shorter card is not by itself a wrong meaning.

## Focused source checks

- [Quranic Arabic Corpus, 69:42:3](https://corpus.quran.com/wordbyword.jsp?chapter=69&verse=42) identifies **كَاهِنٍ** as a soothsayer and confirms the noun's individual word identity.
- [Al-Baghawi on the same noun at 52:29](https://quran.ksu.edu.sa/tafseer/baghawy/sura52-aya29.html) explains the claimant's reporting of tomorrow without revelation. This supports explaining the unfamiliar noun instead of leaving only its transliteration. The displayed plain-Hindi formulation is an editorial paraphrase.
- [Ibn Kathir, 67:30](https://quran.ksu.edu.sa/tafseer/katheer/sura67-aya30.html) confirms deep, inaccessible water versus water emerging and flowing on the ground. The accepted current rendering was retained.
- [Ibn Kathir, 68:42](https://quran.ksu.edu.sa/tafseer/katheer/sura68-aya42.html) presents the hadith-related interpretation and the difficult-Day interpretation. The current note preserves both; the Arabic text itself has no supplied possessive.
- [Ibn Kathir, 69:12](https://quran.ksu.edu.sa/tafseer/katheer/sura69-aya12.html) links the receptive ear to understanding and remembering. The current repeated remembrance metaphor was therefore retained rather than rewritten solely for style.

## Independent regression expectations and checks

The newly authored files contain **8 exact full-selection cases, 10 primary reverse-owner cases and 2 base/context/note cases**. Their expected strings were written from the above reading, independently of runtime-generated spans. They cover every word of the changed 69:42 ayah, the complete expanded noun phrase, its neighboring word boundaries, and the eastern/western shared genitive at 70:40.

All **206 authored rows and their refined/enriched forms passed `check_row`** against the canonical Arabic. That is a structure check, not a translation correctness score. The two visible changes were displayed and reread after editing. Final native test execution, runtime regeneration and publication are owned by the parent task.
