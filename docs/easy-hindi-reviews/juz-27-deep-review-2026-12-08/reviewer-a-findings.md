# Reviewer A: Para 27, 51:31–54:55

Date: 2026-12-08. Baseline: `34142914ab2f95f38af8b7becf1dd761d3ae3e87`.

## Scope and reading evidence

I read all 196 ayahs in the assigned scope, comprising 1,224 canonical body words: 51:31–60, 52:1–49, 53:1–62 and 54:1–55. For each bounded passage I read the Arabic, the complete easy-Hindi paragraph, every word's base/context/card note, every Hindi ownership segment and the clause/continuation notes. Truncated displays were reread in smaller batches. The work is an AI linguistic review, not a claim of certification by a human Quran scholar.

The comparison sources were the repository's canonical `source-vault/tanzil/quran-uthmani.txt` and the archived translations `source-vault/translations/english_saheeh.json`, `urdu_jalandhari.json` and `hindi_omari.json`. Targeted morphology and tafsir references are listed below. Existing supported interpretations were retained rather than replaced merely because another translation used different wording. In particular, the visible alternatives around 51:47 and the interpretation notes for the vision passage in Surah 53 remain intact.

`reviewer-a-reading-record.json` has a separately authored conclusion for every ayah. Its 196 before/after SHA-256 pairs bind those conclusions to the baseline and reviewed final source rows. The hash convention is SHA-256 over Python `json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')`. The final hashes were rechecked against the current source after the last correction. Root also independently read this complete 196-ayah scope and reviewed the principal findings.

## Corrections

Sixty-nine source rows changed. The changes include 63 explicitly reviewed word-card expectations, one complete Hindi paragraph, exact shared fragments, and 22 continuity notes. `reviewer-a-changes.json` records the original and corrected source rows with reasons; `reviewer-a-continuity-notes.json` identifies the authored continuation explanations.

### Word boundaries, idioms and natural Hindi

- **52:42, يريدون / كيدا:** The verb means that they want/intend; the plot is the next noun. The earlier word card and highlight assigned `चलना` to the verb. The Hindi idiom is now divided as `वे ... चाहते हैं` for يريدون and `कोई चाल चलना` for كيدا. The full paragraph stays natural and unchanged, while each tap has the correct word boundary.
- **53:22, قسمة / ضيزى:** The awkward sentence `यह तो नाइंसाफ़ी की बाँट हुई।` is now `यह तो नाइंसाफ़ी वाला बँटवारा हुआ।` The noun owns `बँटवारा हुआ`; the adjective owns `नाइंसाफ़ी वाला`. The noun's card explains division rather than fate.
- **53:29, ولم:** The base card now explicitly retains `और नहीं`. Its note explains how negation combines with the following exception to yield the natural Hindi restriction `सिर्फ`.
- **53:32, تزكوا / أنفسكم:** The verb's base is `पाक ठहराओ / पाक जताओ`, without absorbing the following reflexive object. The Hindi `अपने आपको` remains linked to the separate Arabic object.
- **54:45, ويولون / الدبر:** The verb's base no longer absorbs `पीठ`, which belongs to the following noun. The note still explains the full idiom of turning one's back and retreating.
- **54:44, نحن:** A generic card incorrectly described the speakers as Allah. The corrected note identifies the human boast about the strength of their assembly.

Other narrow corrections include the passive subject in 51:32; the capability meaning in 51:45; the pronoun in 52:28; the partitive base in 52:49; and the proper-name bases in 53:19. Forty local particle overrides give the actual contextual function of negation, conjunction, emphasis, relative pronouns and restrictions. No global lexicon was changed. An editorial typo in 51:31 was also corrected.

### Exact shared fragments

Several Arabic forms express a subject or object that Hindi displays once for two related words. The corrections share only that displayed fragment and preserve one explicit primary reverse target:

| Ayah | Arabic word | Added/retained exact shared Hindi fragment | What stays separate |
| --- | --- | --- | --- |
| 51:32 | أرسلنا | Existing `हम` retained; card now includes its subject | Emphasis and criminal people |
| 51:40 | فنبذناهم | `हमने` | `तो`, `उसे`, and the first verb |
| 51:44 | ينظرون | `वे` | The preceding conjunction |
| 52:15 | تبصرون | `तुम` | Negation and the alternative particle |
| 52:41 | يكتبون | `वे` | `कि` |
| 52:46 | ينصرون | `उन्हें` | Negation |
| 54:19, 54:31, 54:34 | أرسلنا | `हमने` | `बेशक` and the following object |
| 54:52 | فعلوه | `चीज़`, representing the explicit हु object | `हर` and unrelated clauses |

These are grammatical overlaps justified by the Arabic forms, not broad selection of neighbouring words. The reverse target of a shared fragment remains explicit and is checked independently.

### Clauses that continue beyond an ayah

The added notes explain where a sentence is still open and what completes it. Coverage includes the messengers' purpose and marked stones in 51:32–34; the oath sequence and answer in 52:1–7; the same-day sequence in 52:9–11; participles modifying the righteous people in 52:17–20; the day described in 52:45–46; the oath answer in 53:1–2; the second sighting, place and time in 53:13–16; teachings from the earlier scriptures in 53:36–38; the pair and drop in 53:45–46; and the question continuing through 53:59–61. Surah 54 notes distinguish the completed command at 54:6 from the following scene and connect 54:14 to the boat, 54:20 to the wind, 54:35 to the rescue and 54:55 to the righteous people of 54:54.

The source clauses and the runtime refinement are distinct. Authored boundary fixtures check the actual production split for 52:20, 52:42, 53:32, 54:6 and 54:35. Visible-note fixtures separately check 11 representative word/continuation combinations.

## Independently authored regression expectations

The new files contain literal expectations written from the reviewed Arabic/Hindi relationships, not snapshots generated from the current UI:

| File | Cases | Purpose |
| --- | ---: | --- |
| `reviewer-a-literal-cases.json` | 39 | Complete exact Hindi character sets for Arabic selections |
| `reviewer-a-reverse-cases.json` | 64 | Exact primary Arabic targets for Hindi phrases and grammar fragments |
| `reviewer-a-note-cases.json` | 63 | Exact base/context cards and distinctive note text |
| `reviewer-a-clause-cases.json` | 5 | Complete runtime clause boundaries |
| `reviewer-a-clause-note-cases.json` | 11 | Word plus visible continuation notes |

The fixtures include confirmed corrections that contradict the baseline, so they test the intended repair rather than just preserving a successful build. The reader engineering owner incorporates these cases into the Android API 35 checks at both requested widths.

## Strict reconciliation of inherited fixtures

The inherited Dec 6 suite contains 4,146 cases: 1,784 literal, 1,421 reverse and 941 word-card cases. I compared each against the corrected production refinement and reviewed each contradiction. Exactly eight cases required changes: six literal expectations gain one precise shared fragment, and two word-card expectations gain the missing subject or conjunction. All other 4,138 cases are unchanged as parsed JSON; the entire reverse file is unchanged byte-for-byte. All 2,299 Para 28 cases remain unchanged.

The six literal transitions are 51:40 word 3, 54:52 word 3, 55:33 word 7, 56:65 words 3 and 6, and 56:70 word 3. The two card transitions are 56:65 word 6 and 57:19 word 8. Reviewer B confirmed the six cases within B's scope. The correction to 57:19 adds the prefixed `और` while preserving the existing separate-clause interpretation.

`legacy-fixture-transitions.json` contains every exact before/after case, its reason, the unchanged case counts, and before/after whole-file hashes. No inherited fixture collection, report or verifier was regenerated. All 4,146 inherited cases pass the in-memory production check after these eight targeted changes.

## Validation completed by this reviewer

- The repository source validator passed all 6,229 authored rows, with 9,522 source clauses, 76,933 word groups and zero pending rows.
- Production `refine`, `enrich` and `expanded` functions were used in memory to check the changed word cards and the complete authored literal, reverse, boundary and visible-note expectations. All pass.
- The enrichment-aware language check caught one prohibited heavy conjunction in a newly authored 53:19 note; it was changed to everyday `और`, and the affected receipt and row hash were refreshed after inspecting that single change.
- All 196 final source-row hashes match the finalized reading record.
- All 4,146 inherited fixture expectations now pass against the corrected production data, with the preservation checks described above.

These are source and in-memory semantic/alignment checks. The Android simulation, complete reader test suite, lint, app build, CI and merge are reported separately by their owners; this report does not claim they have run merely because the source checks passed.

## Targeted references

- [Quranic Arabic Corpus, 52:42 word 2](https://corpus.quran.com/wordmorphology.jsp?location=(52:42:2)): the plural verb expressing intention.
- [Quranic Arabic Corpus, 52:42 word 3](https://corpus.quran.com/wordmorphology.jsp?location=(52:42:3)): the separate indefinite accusative noun for a plot.
- [Quranic Arabic Corpus, 53:29 word 7](https://corpus.quran.com/wordmorphology.jsp?location=(53:29:7)): conjunction and negation in ولم.
- [Ibn Kathir, 54:44, King Saud University Quran project](https://quran.ksu.edu.sa/tafseer/katheer/sura54-aya44.html): the disbelievers' claim of mutual support.
- [Ibn Kathir, 52:7, King Saud University Quran project](https://quran.ksu.edu.sa/tafseer/katheer/sura52-aya7.html): the statement functioning as the answer to the preceding oaths.

The Arabic, archived translations, exact reading conclusions and versioned before/after rows remain the primary reproducible evidence for the complete scope.
