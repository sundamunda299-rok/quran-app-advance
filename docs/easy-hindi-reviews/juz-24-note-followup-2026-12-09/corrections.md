# Four narrow Para 24 card and Hindi-note corrections

## Baseline and scope

These corrections follow the independent comparison of the accepted Para 24 review on main with the separately reviewed PR 179 candidate.

- Accepted main: `dd3e027c6f2488f11214347a2594b03641857771`.
- Accepted tree: `7d9c8d198397c38a11407c8f7c5bcf070a224b6f`.
- Earlier comparison candidate: `2b9f28fb3f54657b1737900719480ce4eb2c2010`.
- Date: 2026-12-09.

The user requested complete word meanings, clear everyday Hindi, and accurate taps. The follow-up therefore includes one contextual speaker correction, two explicit possessive gloss completions, and one smoother summary. It does not replace the accepted translation or its alignment choices.

## Exact change rationale

| Reference | Accepted input | Narrow correction | Reason and preserved behavior |
|---|---|---|---|
| 39:42, word 5, مَوْتِهَا | Effective base and context were both `मौत के`; the note only repeated that contextual phrase. | Add an explicit card with base `उनकी मौत`, unchanged context `मौत के`, and a note explaining the attached हा pronoun. | The full Arabic word includes the possessive pronoun referring to the previously mentioned souls. The standalone card now includes that relation. The full paragraph, the `मौत के` fragment, and its owner remain unchanged. |
| 39:48, summary and the single clause note | `उनकी कमाई की बुराइयाँ सामने होंगी और मज़ाक उड़ाया हुआ अज़ाब उन्हें घेर लेगा।` | Use `उनकी कमाई की बुराइयाँ सामने होंगी और जिस सज़ा का वे मज़ाक उड़ाते थे, वही उन्हें घेर लेगी।` in both fields. | The relative construction is natural Hindi and makes clear that the punishment is what they mocked. The full ayah paragraph, individual word meanings, and every owner remain unchanged; the clause explanation displayed with them uses the smoother sentence. |
| 41:21, word 6, قَالُوا | Base `उन्होंने कहा`, context `वे कहेंगी`, but the generic note said `यह कई लोगों की कही बात बताता है।` | Preserve the base and context; add a note identifying the answering speakers as their skins and explaining the past form in the future scene. | The generic note named the wrong kind of speaker. The full Hindi paragraph and summary already identified the skins correctly. Existing word 13/14 cards and their shared subject remain intact. |
| 41:42, word 9, خَلْفِهِ | Effective base and context were both `पीछे`; the note repeated that gloss. | Add an explicit card with base `उसके पीछे`, unchanged context `पीछे`, and a brief note tying the attached हि pronoun to the book mentioned in 41:41. | The paragraph already has the correct referent; the explicit base now includes the whole possessed form. Word 8 still owns `से`, word 9 still owns `पीछे`, and the earlier `आगे` idiom retains its existing owners. |

## Exact card expectations

### 39:42, word 5

- Base: `उनकी मौत`.
- Context: `मौत के`.
- Note: `मौतिहा में मौत के साथ हा का जुड़ा सर्वनाम है, जो पहले बताई गई रूहों की ओर लौटता है। इसका अर्थ उनकी मौत है; हिंदी मौत के वक्त में उन्हीं की मौत का समय बताया गया है।`

### 41:21, word 6

- Base: `उन्होंने कहा`.
- Context: `वे कहेंगी`.
- Note: `यहाँ बोलने वाली उन्हीं लोगों की खालें हैं, जिनसे पूछा गया कि उन्होंने गवाही क्यों दी। क़ालू भूतकाल का रूप है; आने वाले इस दृश्य को पक्का बताने के लिए आया है। हिंदी में खालों के अनुसार वे कहेंगी कहा गया है।`

### 41:42, word 9

- Base: `उसके पीछे`.
- Context: `पीछे`.
- Note: `ख़ल्फ़ का अर्थ पीछे है और जुड़ा हि प्रत्यय उसी किताब की ओर लौटता है जिसका ज़िक्र 41:41 में है।`

The three explicit cards are added to their existing `wordMeanings` maps. Their `links` arrays are unchanged. The existing note enricher gives these explicit notes precedence over generic notes, and the compiler uses the explicit base meanings.

## Reading and preservation record

The reviewer read each complete affected source record, its Arabic word sequence, and the existing effective card before editing, then reread all four complete final source records after editing. The Surah 39 reviewer supplied and confirmed the exact 39:48 replacement sentence.

A separate mechanical comparison confirmed that the source edits affect exactly these four records. Removing the three new card overrides and restoring only the two 39:48 text fields reconstructs the accepted records exactly. All full paragraphs, clause ranges, connectors, `links`, Hindi fragments, primary and shared owners, `clauseHindi` values, and unrelated fields are preserved. Source 039 retains its compact record format; source 041 retains its existing pretty format.

This reading record does not claim that a script assessed Arabic or Hindi semantics. Generated-file, gate, and native-reader verification are recorded separately by the integration owner.

## Primary references checked

- [Quranic Arabic Corpus: 39:42, word 5](https://corpus.quran.com/wordmorphology.jsp?location=(39:42:5)) identifies the noun and attached possessive pronoun in مَوْتِهَا.
- [Ibn Kathir on 41:21](https://quran.ksu.edu.sa/tafseer/katheer/sura41-aya21.html) explains that the organs answer after being questioned about their testimony.
- [Quranic Arabic Corpus: 41:21, word 6](https://corpus.quran.com/wordmorphology.jsp?location=(41:21:6)) identifies the perfect plural verb and its subject suffix.
- [Quranic Arabic Corpus: 41:42, word 9](https://corpus.quran.com/wordmorphology.jsp?location=(41:42:9)) identifies the noun and attached possessive pronoun in خَلْفِهِ.

These are an AI source comparison and editorial rereading, not a claim of human scholarly approval or a physical-device test.
