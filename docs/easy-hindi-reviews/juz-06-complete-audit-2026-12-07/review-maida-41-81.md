> Scoped reviewer handoff record. The integrated state and actual test results are recorded in [README.md](README.md) and [verification.json](verification.json).

# Fresh semantic reading: Al-Maida 5:41–81

Base: `3a61b4c8d802d2fc51a593775993b29095ec9da1`, 2026-12-07.

Read all 41 ayahs and all 952 canonical body words in this assigned range. The reading used small printed groups of complete ayahs, followed by every numbered Arabic word, its authored link, Hindi spans, existing custom lesson and clause note. This was semantic reading by the reviewer; extraction and checks only displayed data or validated structure. Previous audit reports were not treated as fresh evidence. Original Arabic and archived translations were not edited.

Artifacts:

- `/tmp/juz6-maida-second-patch.json`: complete replacement objects for 30 changed ayahs.
- `/tmp/juz6-maida-second-fixtures.json`: independent hand-written target/lesson expectations.
- `/tmp/juz6-maida-second-preview.txt`: final paragraph preview for the main reading changes.

## Evidence and comparison references

Canonical source: repository Tanzil Uthmani text and coordinate rules. Reference comparison used archived Hindi Omari and English Saheeh for 5:41,46,48,51,54,55,59,60,66,68,69,71,72,73,75,79,80,81; Urdu Jalandhari was additionally read for 5:51,55,60,68,69,73,80. These editions were comparison sources, not replacement text. New wording below is independently authored from the Arabic and context.

Live primary-source checks:

- <https://quranenc.com/hi/browse/hindi_omari/5/60> — comparative question and following identification of the people.
- <https://quranenc.com/hi/browse/hindi_omari/5/68> — being on no foundation until upholding the revealed message.
- <https://corpus.quran.com/wordbyword.jsp?chapter=5&verse=73> — explicit negative, emphatic min, exception, two separate occurrences of ilah, and wahid.
- <https://corpus.quran.com/treebank.jsp?chapter=5&verse=73> — thalith as third and the clause structure.

## Main repairs and reasons

1. **5:41,42,54: unlinked supplied conjunctions.** Unowned `और` was added where Arabic juxtaposes two descriptions. Natural punctuation preserves the list without assigning a nonexistent conjunction to a neighboring word. 5:42 now says `वे झूठ बहुत सुनते हैं, हराम माल बहुत खाते हैं।` The word 17 lesson in 5:41 now says only `और … में से भी`; it no longer claims the separate word for Jews as its own meaning.
2. **5:52,62,80: unlinked कि after seeing.** Recast the Hindi as direct object-plus-action constructions. For example, `तुम उनमें से बहुतों को इनकार करने वालों का साथ देते हुए देखते हो।` Every part now belongs to its actual subject, seeing verb or action. In 5:52, also fixed agreement and an omitted explicit subject: `बातों ... छिपाए हुए थे` became `जो उन्होंने ... छिपाई थीं`.
3. **5:60: question and explanation.** Unlinked `कि` and `किनका है?` are no longer supplied as unsupported tokens. The question now asks about people worse in recompense, as introduced by the comparative بِشَرٍّ and identified by the following مَن. `मَثُوبَةً` is separately `बदले के लिहाज़ से`. Notes explain the comparative ellipsis. The following relative pronouns retain their specific shared owners.
4. **5:68: preposition and noun.** `तुम्हारे पास कोई आधार नहीं है` was rendered `तुम किसी आधार पर नहीं हो`. عَلَىٰ now owns only `पर`, شَىْءٍ owns `किसी आधार`, and لَسْتُمْ owns `तुम … नहीं हो`. The note explains the foundation idiom.
5. **5:70,72,78: children and the name Israel.** `बनी इसराईल` is made easier as `इसराईल की औलाद`. The name and the children/descendants are separate word targets, including the call `ऐ … औलाद` in 5:72.
6. **5:73: broad selection groups.** Preserve the Arabic negative/exception explicitly: `जबकि एक ही ख़ुदा के सिवा कोई ख़ुदा नहीं है।` The six words 9–14 now each have separate targets. The two identical Hindi `ख़ुदा` occurrences are intentionally distinct: word 13 is in the exception; word 11 is in the negative statement. `ثَالِثُ` has the correct base `तीसरा`, with the contextual expression `में से एक है` explained.
7. **5:79: adjective and action.** `जो बुरे काम वे करते थे` previously put the badness into فَعَلُوهُ. New Hindi leaves `उन बुराइयों` with مُنْكَر and `जो वे करते थे` with فَعَلُوهُ. The opening `वे … थे` belongs to كَانُوا.
8. **5:80: conjunction/preposition lesson.** وَفِي now teaches only `और … में`; `सज़ा` remains the separate next word. The note on `आगे भेजी है` explains preparing one's future outcome through deeds.
9. **Clear grammatical splits.** 5:49 `कि` is separate from `वे तुम्हें … भटका न दें`; 5:52 `अपनी ओर` is separate from `से`; 5:61,62,63,79 separate the tense/subject from the action verb; 5:75 separates `गुज़र` from the completion `चुके थे`.
10. **Individual lessons in genuine phrases.** Every retained multiword group in this range now has an authored base, contextual meaning and note for each Arabic member. This fixes the previous runtime state, which had no grouped-member lessons at all in 5:41–81. Temporal constructions, `بَيْنَ يَدَيْهِ`, relative-plus-verb nouns and infinitive clauses are kept grouped where a simple independent Hindi split would be misleading.

## Complete ayah reading ledger

| Ayah | Reading result |
| --- | --- |
| 5:41 | All 67 words read. Kept full warning, false hearing, judgment, fitnah and purification sequence. Removed supplied conjunction; fixed word 17 overbroad lesson; supplied member lessons for Jewish identity, temporal phrase and purification clause. |
| 5:42 | Read all words and all conditions. Linked intensive listening/eating descriptions cleanly, with previous-ayah subject noted. Conditional judgment/withdrawal and justice wording retained. |
| 5:43 | Read every word. No main translation defect found. Added individual meanings to the after-time phrase. |
| 5:44 | Read every word, including shared judgment verb and entrusted-book clause. Main Hindi retained; supplied separate lessons for the relative and Jewish identity phrase. |
| 5:45 | Read every word in the equal-recompense list, remission clause and closing warning. Existing distinct body-part targets and meaning retained; no repair needed. |
| 5:46 | Read both confirmation clauses and their different referents. Added per-member lessons and idiom notes for the prior scripture phrases. Main wording retained. |
| 5:47 | Read every word. Existing Book/people, judgment, negation and warning targets are coherent; no repair needed. |
| 5:48 | Read all clauses, including truth/criterion, laws, test, race to good and return. Added the individual prior-scripture idiom lessons and clarified criterion note. Existing shared return and relative targets retained. |
| 5:49 | Read all words and the caution's implied Hindi negation. Split कि from the warning action; supplied distinct lessons for the punishment infinitive. No semantic change to the warning. |
| 5:50 | Read every word. Existing rhetorical question, comparison preposition and certainty wording retained. |
| 5:51 | Read every word; compared the alliances wording with all three reference editions. Kept the contextual deep-support note, and added individual relative/faith lessons. |
| 5:52 | Read every word and conditional outcome. Removed unlinked कि through a direct construction, corrected छिपाई थीं agreement and subject, split अपनी ओर/से, and supplied infinitive member lessons. |
| 5:53 | Read every word, oath emphasis, shared oath noun and reported speech pronoun. Existing oath links retained; added individual faith-group lessons. |
| 5:54 | Read all words and paired adjectives. Removed two unsupported और fragments using punctuation; corrected their stale notes; added faith-group lessons. |
| 5:55 | Read every word and bowing predicate; compared both translation editions and Jalandhari. Existing individual prayer, charity and bowing targets retained. |
| 5:56 | Read all words and the condition/result relation. Main Hindi retained; added individual conjunction-relative and faith lessons. |
| 5:57 | Read every word, limited relative group and apostrophe. Main Hindi retained; added individual faith and before-you phrase lessons. |
| 5:58 | Read all words. Existing when/then ownership, ridicule/play and understanding negation are coherent; retained. |
| 5:59 | Read every word, except/because rhetoric and majority qualification. Main Hindi retained; added individual before-time phrase lessons. |
| 5:60 | Read every word and shared relative suffix. Rephrased unlinked question parts, clarified comparative/recompense lessons, retained the described people and separate worship action, checked reference editions. |
| 5:61 | Read all words, incoming/outgoing disbelief and hidden action. Added completion-particle/outgoing-verb lessons; split the final auxiliary from concealing. |
| 5:62 | Read every word, including the possessive eating action and emphatic condemnation. Removed unlinked कि by direct construction and split the final auxiliary/action. |
| 5:63 | Read every word, religious leaders' failure to stop wrongdoing and final criticism. Main Hindi retained; separated final auxiliary/action and their lessons. |
| 5:64 | Read all 47 words, hand idiom, counterstatement, increases, hatred, war fire and corruption. Existing main wording and note are coherent; retained. |
| 5:65 | Read all words and counterfactual promise. Existing sins-removal and garden entry targets retained. |
| 5:66 | Read every word, keeping the provision idiom and explicit moderate group distinct from the majority. Reference comparison supported the existing wording; retained. |
| 5:67 | Read every word, message condition, protection and negation. Existing relation of जो/उसे and protection preposition retained. |
| 5:68 | Read every word and both scripture/defiance clauses. Split foundation preposition/noun, corrected the grammatical perspective and explained the idiom. |
| 5:69 | Read all words, communities and full faith/good-deeds conditions. Main Hindi retained; added faith/Jewish-identity member lessons and clarified common scope of conditions. |
| 5:70 | Read every word, covenant and repeated messenger rejection. Split and simplify Israel/descendants; remainder retained. |
| 5:71 | Read every word, fitnah, blindness/deafness, restoration and recurrence. Retained the correctly shared verbal endings, clarified idiom and punishment/test context. |
| 5:72 | Read every word, the quoted claim, Jesus' speech and warning. Split vocative descendants/Israel; added result-completion/prohibition member lessons. |
| 5:73 | Read every word, explicit negation/exception and conditional warning. Split all six assertion words, distinguish both ilah occurrences, correct thalith base, add individual denial-group lessons. |
| 5:74 | Read every word, rhetorical call to repentance and forgiveness. Existing separate targets retained. |
| 5:75 | Read every word, messenger comparison, truthful mother and shared human eating. Split passing/completion and add individual prior-time lessons. |
| 5:76 | Read every word, other-than worship, powerlessness and divine hearing/knowledge. Retained context; added individual min/dun lessons for the genuine phrase. |
| 5:77 | Read every word, excess, desires, completed straying and causing others to stray. Added separate member lessons for the completion and temporal phrases; main wording retained. |
| 5:78 | Read every word, restricted disbeliever group and tongues of the named prophets. Split descendants/name; note now links the next ayah's mutual nonrestraint. |
| 5:79 | Read every word in its preceding-ayah context. Give the badness only to مُنْكَر, preserve the following action and explicit auxiliary, split final auxiliary/action. |
| 5:80 | Read all words and the result clause. Remove unlinked कि after seeing; correct وَفِي lesson, explain sending-ahead idiom, add denial-group member lessons. |
| 5:81 | Read all 15 words and shared पर, conditional तो and negative मा. Existing precise targets and continuation note retained; no repair needed. |

## Verification actually performed here

All 41 rows were checked for remaining unlinked lexical spans; none remain in the proposed range. All retained groups have individual authored member lessons. All 30 replacement rows pass `check_row`, Hindi wording rules for every custom field, `enrich`, `refine`, expanded-export validation and `runtime_clause` generation. These are local data checks; the parent agent owns API 35 tests, lint, builds, integration and GitHub merge. This report does not claim those tasks ran here or scholarly certification.

## Independent peer refinement

A second reviewer read all 30 changed rows and recommended that the six بَيْنَ / يَدَيْهِ idiom-member context fields describe their idiomatic role rather than repeat the literal physical-word base. Final context is `पहले से मौजूद होने के मुहावरे में` at 5:46 words 9,10,20,21 and 5:48 words 7,8. Literal bases and the explanatory notes are preserved. Patch and fixture artifacts match that accepted refinement.
