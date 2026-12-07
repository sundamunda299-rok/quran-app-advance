> Scoped reviewer handoff record. The integrated state and actual test results are recorded in [README.md](README.md) and [verification.json](verification.json).

# Juz 6 fresh audit: Al-Maida 5:1–5:40

Review date: 2026-12-07. Starting checkout: `3a61b4c8d802d2fc51a593775993b29095ec9da1`.

## Scope and method

I read all 40 ayahs, their 985 canonical Arabic body words, their authored Hindi clauses and spans, their teacher summaries and notes, and their runtime base/context meanings. The text was displayed in short selected-ayah batches for semantic reading. Scripts were used to display exact source coordinates and to apply explicitly authored edits; they were not used to infer translations or mark unseen verses as reviewed. Original Arabic and archived publisher editions were not edited.

The first pass read every Arabic word and every Hindi span. The second pass read the runtime lessons in 1–10, 11–20, 21–30, and 31–40 batches; 38–40 was printed again after a combined tool response was truncated. Targeted comparison used the archived Hindi Omari and English Saheeh editions at 5:5, 5:13, 5:17, 5:18, 5:20, 5:31 and 5:34. Live primary-source checks supplemented those comparisons.

The patch contains 26 changed ayah objects. All 59 Arabic members of the 29 retained multiword phrase groups now have explicit individual baseMeaning, contextMeaning and teacherNote fields. The groups themselves remain where the Hindi expresses a genuine shared phrase, name, number, grammatical construction or idiom. Thus an Arabic word is no longer incorrectly taught as meaning the entire compound phrase; the legitimate shared surface translation remains visible.

There are no remaining owner-0 lexical Hindi spans in this 40-ayah scope after this patch. Punctuation-only spans are permitted. This is a data audit result; parent integration must still execute the requested native reader simulation, complete test suite, lint and build.

## Sources actually consulted

- Immutable Arabic in `source-vault/tanzil/quran-uthmani.txt`, canonical coordinates as decoded by `canonical_words`.
- Archived QuranEnc `source-vault/translations/hindi_omari.json` and `english_saheeh.json`, selected ayahs listed above.
- Quranic Arabic Corpus, 5:5 individual words and marriage/permission syntax: <https://corpus.quran.com/wordbyword.jsp?chapter=5&verse=5> and <https://corpus.quran.com/treebank.jsp?chapter=5&token=31&verse=5>.
- QuranEnc Hindi Omari, 5:13: <https://quranenc.com/hi/browse/hindi_omari/5/13>.
- Quranic Arabic Corpus, 5:13 possessive actor: <https://corpus.quran.com/treebank.jsp?chapter=5&verse=13> and <https://corpus.quran.com/wordbyword.jsp?chapter=5&verse=13>.
- QuranEnc Hindi Omari, 5:31: <https://quranenc.com/hi/browse/hindi_omari/5/31>.
- Quranic Arabic Corpus, 5:34 person/actor morphology: <https://corpus.quran.com/wordmorphology.jsp?location=%285%3A34%3A7%29> and <https://corpus.quran.com/treebank.jsp?chapter=5&token=1&verse=34>.

A direct QuranEnc live request for 5:5 failed; the checked-in publisher snapshot and the live Corpus word/syntax pages were used instead. One Corpus word-by-word request for 5:34 displayed 5:33; the specific 5:34 morphology and treebank pages above were checked to avoid relying on the mismatched response. No third-party mirror was used as the final source for these targeted decisions.

## Concrete findings and repairs

| Ref | Before | Repair and reason |
| --- | --- | --- |
| 5:1, 5:2, 5:3, 5:5, 5:6, 5:8, 5:11–13, 5:17, 5:19, 5:21, 5:23–24, 5:31–37, 5:39 | Individual members inherited a full grouped meaning, e.g. `تَعْدِلُوا` was taught as `इंसाफ़ छोड़ने`, `أَن` as a full following action, and both number parts as `बारह`. | Authored 59 distinct member lessons. Negative particles, verbs, pronouns, names, number parts and idioms retain their own meaning and an explanation of their shared Hindi rendering. |
| 5:4 | Reporting `कि` had no owner. | Linked it to asking verb 1, with a note that this is the Hindi complement structure and does not claim a separate Arabic `أن`. |
| 5:5 | `तुम्हारे लिए हलाल हैं` in the marriage clause was unlinked; it could not link to the opening permission because of a clause boundary. | Combined authored clauses 1–3 into a source clause spanning words 1–32. The repeated predicate links to actual opening `أُحِلَّ` word 2 and `لَكُم` word 3; refinement keeps those cross-sentence dependencies intact. It still safely splits after the repeated predicate has been used. |
| 5:5 | `छिपे हुए प्रेमी बनाने वाले` was awkward and did not state the relevant partners clearly in this address to men marrying women. | `छिपी हुई प्रेमिकाएँ रखने वाले`; word 31 means taking/keeping partners and word 32 identifies those secret partners. The separate base lesson uses the general sense of secret relationship partners. The chastity meaning of word 27 is also explained explicitly. |
| 5:9 | `कि` after the promise was unlinked. | It belongs to the Hindi reporting construction with `وَعَدَ` word 1. A note distinguishes this supplied Hindi grammar from an Arabic standalone word. |
| 5:11, 5:23 | `وَعَلَى` lesson included neighboring `अल्लाह` even though that name is the next Arabic word. | Its context is now only `और … ही पर`, with the next word supplying the name. The visible Hindi paragraph is unchanged. |
| 5:13 | `उनका वादा तोड़ने के कारण` did not clearly preserve the doer in `نَقْضِهِم`; word 1's context also swallowed the entire following cause. | `उनके अपने वादे को तोड़ने के कारण`: word 2 owns `उनके` and `तोड़ने`, word 3 owns `अपने वादे को`, and word 1 only owns `फिर`/`के कारण`. Shared `हमने` also now belongs to both first-person verbs, without sharing the curse phrase with the following verb. |
| 5:17, 5:18 | Kingdom sentence contained unlinked resumptive `उन पर`. | Direct noun construction: `और आसमानों, ज़मीन और उनके बीच की हर चीज़ पर अल्लाह ही का राज है`. The common postposition `पर` is shared by the three objects; words for `बीच` and `राज` remain independent. |
| 5:19 | `कि` after `न कहो` was unlinked; the verb's word lesson could inherit the whole negative purpose phrase. `فَقَدْ` context also included the next word's `आना`. | Linked the complement to the reviewed purpose/speech group. Individually `تَقُولُوا` means `तुम कहो`; the note explains the understood preventive purpose, not an intrinsic negative verb. `فَقَدْ` now has `तो अब … चुका है`, leaving arrival to `جَاءَكُم`. |
| 5:31 | `कि` after showing was unlinked. The lament was `हाय मेरी बदक़िस्मती`. | Linked the complement to showing word 7. Changed the lament to `हाय मेरी बर्बादी` and explained distress at his deed, avoiding an accidental bad-luck reading. |
| 5:35 | `لَعَلَّكُمْ` showed only `ताकि`, with its second-person plural omitted from the word lesson. | Its meaning is `ताकि तुम`; the once-written `तुम` is shared with the following verb. |
| 5:38 | An added `और` between divine attributes was unlinked, and its note explicitly described this addition. | Replaced the added conjunction with a comma, retaining the natural Hindi list of attributes. Replaced the stale note with the meaning of `حَكِيمٌ`. |

## Complete reading ledger

| Ayah | Reading and decision |
| --- | --- |
| 5:1 | Read promises/contracts, lawful livestock, the recited exception, the state of ihram, and God's decision. Added believer-group member lessons and clarified the negative participial construction; main paragraph retained. |
| 5:2 | Read every sacred-rite and pilgrim exception, post-ihram permission, hostility prohibition, cooperation clauses and final attributes. Individual lessons added for the believer address and Masjid al-Haram compound; remaining links retained. |
| 5:3 | Read the full prohibited-food list, lawful-slaughter exception, divining arrows, despair, completion of religion and famine exception. Kept all restrictions and exceptions; separated the individual lessons in the disbeliever phrase. |
| 5:4 | Read question, wholesome foods, trained hunting animals, teaching, capture and name-taking clauses. Fixed reporting `कि`; accepted the training and contextual hunting glosses after checking every word. |
| 5:5 | Read all food and marriage permissions, mahr, chastity, illicit-partner prohibition and faith/deeds consequence. Restored true antecedents for repeated permission, corrected partner wording, and preserved each condition. |
| 5:6 | Read face/hands/head/feet instructions, major impurity, sickness/travel/toilet/intimacy conditions, water shortage, tayammum and purpose. Added believer-group member lessons; existing shared washing verb and subject links retained. |
| 5:7 | Read blessing, covenant, quoted hearing/obedience and knowledge of hearts. Existing relative/pronominal sharing and meanings were coherent; no further edit. |
| 5:8 | Read steadfastness, just testimony, hostility, justice and awareness of deeds. Corrected individual lessons for the negative justice group while keeping its natural Hindi idiom. |
| 5:9 | Read promise, believers, good deeds, forgiveness and reward. Repaired the unlinked complement after the promise. |
| 5:10 | Read disbelief, denial of signs and the stated outcome. Exact subjects and objects align; no edit. |
| 5:11 | Read intended attack, restrained hands, reverence and trust. Added individual infinitival/verb lessons and removed the following name from the preposition's context meaning. |
| 5:12 | Read covenant, twelve representatives, all conditions, forgiveness/gardens and later disbelief. Distinguished children/name and two/ten components; the number remains one Hindi word. |
| 5:13 | Read covenant-breaking subject, curse/hardening, changed words, forgotten reminder, continuing deceit exception and pardon. Fixed actor/possessor grammar and individual reminder/continuation idiom meanings. |
| 5:14 | Read Christian self-description, covenant, forgotten reminder, mutual hostility and future accounting. Checked singular `بِهِ` against plural passive `ذُكِّرُوا`; existing distinct notes correctly explain the difference. No edit. |
| 5:15 | Read arrival, disclosed/overlooked matters, light and clear book. Checked both completed-arrival auxiliaries and the reminder relation; no further edit. |
| 5:16 | Read divine guidance through it, pursuit of approval, peace paths, darkness/light and straight path. Verbs, objects and both direction relations retained; no edit. |
| 5:17 | Read the quoted claim, conditional destruction of all named people, dominion, creation and power. Fixed unlinked resumptive grammar and added individual infinitive/action lessons. |
| 5:18 | Read quoted special-status claim, rebuttal by sins/punishment, creaturehood, forgiveness/punishment and dominion/return. Fixed the kingdom sentence's unlinked resumptive grammar; the quoted speaker is still explicit. |
| 5:19 | Read prophetic interval, explanatory arrival, preventive purpose, claimed lack of bearers/warners and actual arrival. Fixed missing complement and preserved the difference between implicit purpose negation and a positive speech verb. |
| 5:20 | Read Moses' address, favors, prophets, kings/independent possession and gifts. Compared the selected alternate sense in archived Saheeh; current literal kings wording matches the established Omari comparison, so it was retained. |
| 5:21 | Read entry into holy land, assignment and prohibition on turning back. Added exact members and note for the rearward-direction idiom. |
| 5:22 | Read powerful people, refusal, until-exit and conditional entry. Both occurrences of leaving and both place references have their own source words; no edit. |
| 5:23 | Read two favored men, fear, entry/gate, victory and faith-conditioned trust. Added relative/verb member lessons and separated the preposition from the following divine name. |
| 5:24 | Read refusal while others remain, quoted command to Moses/his Lord and staying seated. Added the temporal `مَا دَامُوا` member meanings; did not treat the hostile quotation as guidance. |
| 5:25 | Read Moses' stated control over self/brother and request to separate from disobedient people. Existing first-person and relational notes were checked and retained. |
| 5:26 | Read God's reply, forty-year exclusion, wandering and prohibition on grieving. Duration and previous-verse speaker relation retained; no edit. |
| 5:27 | Read Adam's two sons, offerings, acceptance contrast, threat and reply. Checked distinct quoted speakers and no invented personal names; no edit. |
| 5:28 | Read the conditional threatened attack and refusal to reciprocate because of fear of God. Existing scope remains the brother's speech, not a new general rule; no edit. |
| 5:29 | Read the murderer bearing the killing's sin and his own sin, fire and wrongdoing consequence. Existing interpretation and note keep the agent clear; no edit. |
| 5:30 | Read inner impulse, killing and loss. All verb subjects/objects are present; no edit. |
| 5:31 | Read crow's scratching, showing/concealment, lament, inability comparison and remorse. Fixed missing complement, clarified the lament and supplied distinct infinitival/first-person member lessons. |
| 5:32 | Read preceding-story cause, command to Israel's children, both exception grounds, killing/saving comparison, messengers and continuing excess. Added compound-member lessons; retained both qualifications and the explanatory noun-versus-expanded-action note. |
| 5:33 | Read stated warfare/corruption conditions, all alternative penalties, opposing sides, worldly disgrace and later punishment. Added individual preposition/opposing-side lessons and kept the next-ayah exception link in the reading sequence. |
| 5:34 | Read exception for repentance before apprehension and final forgiveness/mercy. Added exact members for time and apprehension: the addressees apprehend, the offenders are apprehended. |
| 5:35 | Read reverence, seeking nearness, striving and success purpose. Added believer-group lessons and restored the second-person plural in the purpose word and shared printed subject. |
| 5:36 | Read the counterfactual total-world-plus-equal ransom, purpose, rejection and painful punishment. Distinguished conditional `لَوْ` and subordinate `أَنَّ` individually. |
| 5:37 | Read wanting to exit, denial of exit and lasting punishment. Added distinct infinitive connector and exit-verb lessons. |
| 5:38 | Read male/female thief, stated penalty, recompense/deterrence and divine attributes. Removed only an added unlinked connective by using a comma; replaced its obsolete note. |
| 5:39 | Read repentance after wrongdoing, reform and divine acceptance. Added individual members of `مِن بَعْدِ`; retained the subject and the two final attributes. |
| 5:40 | Read knowledge question, dominion, punishment/forgiveness and power. Checked the exclusive ownership pronoun and distinct relative clauses; no further edit. |

## Structural verification completed on this patch

- All changed rows pass `check_row` against immutable canonical Arabic.
- All changed rows pass after the same `refine` and `enrich` steps used by the builder.
- All 40 rows contain no unlinked lexical spans.
- Every one of the 59 grouped members has explicit base/context/note fields.
- 5:5 source clause initially spans 1–32 to preserve the two repeated source predicates; safe refinement leaves four runtime clauses overall rather than breaking ownership.
- No production source, assets, builders, tests, commits or branches were modified by this subtask; only the parent applies the delivered replacements.

No claim is made here that native/API tests or builds have run. Those are the parent's integration gates.
