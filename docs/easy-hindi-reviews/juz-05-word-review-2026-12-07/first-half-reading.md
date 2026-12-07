# Independent fresh Para 5 reading: 4:24–85

Date: 7 December 2026. Baseline: `3a61b4c` from current main.
Reviewer scope: **62 consecutive ayahs, 1,278 canonical Arabic body words**, no opening Bismillah in this range.

## Actual reading performed

I read every ayah continuously from 4:24 through 4:85, displaying the Arabic words and their actual generated base meanings, context meanings and word notes; full Hindi paragraphs and summaries; source clause boundaries and notes; and every Hindi primary/shared ownership span. Repeated stock notes were grouped by exact text only for display. The first display truncated 4:25, so that complete ayah was reopened and read before it was counted. The reading did not use a script to approve meaning or choose ownership.

After the main pass, I read the archived Arabic–Hindi–English word glosses for **all 62 ayahs**. Those archived source glosses have known missing and phrase-aligned values; they were comparison material, not silently copied or modified. The first source-gloss display used the archive's zero-based positions; subsequent displays added one. All proposed edit coordinates use the app's canonical one-based words.

I additionally read all three archived full references (Jalandhari, Omari, Saheeh) for 4:24,25,29,34,35,37,38,39,43,46,48,53,55,58,64,66,69,77,78,79,81,83,85. The 4:46 Jalandhari line was reopened after a small display truncation. These checks supported retaining the accepted contextual interpretations and making exact ownership changes, without rewriting source scripture or the original translations.

During the initial review I did not edit production files. The parent independently read the full para, discussed candidates, and applied the explicit proposal. During final verification, the parent then authorized me to correct eleven exact singleton card glosses and restore one omitted interpretive sentence in the first half, and to regenerate the Hindi assets. The parent and testing agent own the final native test, build and merge results.

## Private authoring material and final expectations

- `propose_first_half.py`: exact, asserted transformations for 32 source ayahs. It writes a separate proposal snapshot by default. It contains no inferred word mapping.
- `proposed-first-half-surah-004.json`: the current proposed source snapshot, structurally validated.
- `first-half-fixtures/literal-cases.json`: 93 independently authored exact forward-selection expectations.
- `first-half-fixtures/reverse-cases.json`: 96 independently authored Hindi primary-owner expectations.
- `first-half-fixtures/note-cases.json`: 27 independently authored word-card/note expectations (17 at proposal stage, ten added for actual final-review regressions).
- `author_first_fixtures.py`: explicit expectation authoring; it does not derive expected results from production alignments.

The private helpers and snapshots above were working review material. The retained, independently authored expectations are merged into this directory’s `literal-cases.json`, `reverse-cases.json` and `note-cases.json`.

Only two complete Hindi paragraphs are deliberately changed, 4:49 and 4:77: “उन्हें” in the opening seeing construction becomes “उन लोगों को”, so the directional preposition has a readable, distinct “को”. The other paragraph wording and all summaries are retained. The proposals also join the first two source clauses of 4:43 so the repeated prayer/approach wording can correctly reference its earlier Arabic owners.

## Per-ayah reading ledger

Each entry includes complete reading of that ayah's words, meanings, full Hindi, notes, clauses and mappings. “Retain” means no confirmed new change, not a skipped ayah.

| Ayah | Decision and substantive checks |
| --- | --- |
| 4:24 | Split the separable demonstrative/exception/relative referent: इनके→15, अलावा→14, दूसरी औरतों से→13. Add explicit continuation note linking the supplied हराम हैं to 4:23. Read marriage, mahr and mutual agreement clauses. Retain the historical possession idiom and the fixed مِن بَعْدِ temporal group. |
| 4:25 | Separate secret lovers (34) from taking/keeping (33). Restrict nominalizer 52's shared highlighting to करना, excluding lexical सब्र. Read the expense condition, community-address note, owners' permission, half-punishment comparison and patience clause. |
| 4:26 | Retain guidance, predecessors' ways and acceptance of repentance. The guidance verb note already distinguishes showing a path from merely showing an object. |
| 4:27 | Retain the emphasis noun ميلًا sharing भटक जाओ with its cognate verb. The comparison of divine repentance and following desires reads correctly. |
| 4:28 | Retain तुम पर से versus contextual तुम्हारा and the lightening/weakness sequence. |
| 4:29 | Retain mutual consent, negative exception and the supplied concluding bridge तो ठीक है. Shared जानें belongs to both the life noun and killing verb; the prohibition stays separate. |
| 4:30 | Retain the aggression/injustice shared से without sharing the conjunction. Fire and ease clauses read correctly. |
| 4:31 | Separate removal verb 7 from عَنْكُمْ 8; only possessive तुम्हारी is shared with 8. The conditional तो, relative pronoun and final entrance are already distinct. |
| 4:32 | Separate the two earned-income subjects/nouns from the partitive relation का; split हर/चीज़. Read the relative gift chain, envy prohibition and request for bounty. |
| 4:33 | Split हर/चीज़. Retain oaths meaning of أَيْمَانُكُمْ and correct भी ownership on the coordinated relative group. |
| 4:34 | Retain full meaning and existing contextual notes, including responsibilities, بِمَا, serious marital discord and the continuation into mediation. Do not replace the accepted contextual interpretation with a new doctrinal claim. |
| 4:35 | Retain the two mediators, family-versus-house distinction, conditional तो and note acknowledging the dual pronoun's readings. |
| 4:36 | Separate each neighbor noun from its description, and companion from proximity. Retain ذِي الْقُرْبَى as the kinship phrase, ابن السبيل as traveler idiom and historical possession phrase. |
| 4:37 | Add explicit note that the opening relative description continues 4:36's statement about those Allah does not like. Retain lexical hiding and the punishment clause. |
| 4:38 | Add the same cross-ayah continuation explanation; separate आख़िरत के from दिन पर. Retain shared relative possessive for the Satan-companion clause. |
| 4:39 | Separate rhetorical उनका from क्या नुकसान होता, and last-day descriptor from day/conjunction/preposition. Retain the final shared पर with belief in Allah. |
| 4:40 | Retain minuscule-weight imagery, conditional-to ownership and multiplying the good deed. |
| 4:41 | Retain witness question and the two bringing verbs; the present translation preserves the future scene. |
| 4:42 | Retain passive leveling scene and note clarifying metaphorical मिट जाएँ. The same disbelieving group also disobeys the messenger; no group switch occurs. |
| 4:43 | Correct the broad وَلَا/جُنُبًا group. Rejoin source words 1–19, reuse earlier prayer/approach owners for repeated Hindi, isolate conjunction/negative and impurity. Return second हो in travel condition to كُنتُمْ 21. Read the adopted passing-through-place and touch/intercourse interpretations and their source support. |
| 4:44 | Separate seeing verb from directional إِلَى by assigning visible को to 3. Retain contextual भी with the note explaining comparison rather than literal verb meaning. |
| 4:45 | Correct both كفى بالله base cards to अल्लाह with sufficiency-construction notes; the generic “अल्लाह पर या अल्लाह से” misteaches this usage. |
| 4:46 | Separate explicit न from the passive hearing phrase. Split the final negative-exception idiom from the believing verb; only बहुत कम stays shared among negative, exception and small-quantity words. Retain the documented alternative reading of “few”. |
| 4:47 | Separate इससे/पहले/कि. Retain the Sabbath people phrase with its contextual note and the shared subject across the stated actions. |
| 4:48 | Separate इसके/अलावा के/गुनाह, with a note that गुनाह is the relative pronoun's contextual referent. Retain the तौबा explanation and existing anticipatory यह…कि correction. |
| 4:49 | Expand opening उन्हें to उन लोगों को; separate को from seeing. Retain the thread-on-date-seed image and purification contrast. |
| 4:50 | Retain झूठ shared by the fabrication verb and explicit lie noun; no word is swallowed by the adjacent preposition. |
| 4:51 | Separate seeing from directional को. Retain interpretations of jibt/taghut and the believing/disbelieving nominal groups; all cards distinguish individual base meanings. |
| 4:52 | Retain explicit object suffix shared with जिन्हें and the warning that no helper can be found. |
| 4:53 | Correct literal فَإِذًا to “तो उस हालत में”; retain contextual “अगर होता, तो” with a note explaining the preceding hypothetical question. |
| 4:54 | Retain the gift-relative chain and shared हम across the two giving verbs; भी belongs to the later coordinated verb. |
| 4:55 | Retain pronoun ambiguity that the comparison references also preserve, rather than inventing a new named antecedent. |
| 4:56 | Retain explicit earlier-skin pronoun in غَيْرَهَا and the separate replacement verb. All result and punishment spans read correctly. |
| 4:57 | Retain shared permanence between خالدين and أبدا, and the entering-shade contextual note. |
| 4:58 | Restrict أَنْ's shared highlight to governed करो, excluding lexical फैसला; clarify the note. Retain justice/trust conditions and independent जब…तो. |
| 4:59 | Split last-day descriptor from day/conjunction; preserve shared पर. Read obedience, authority and returning disagreement to scripture/messenger explanation. |
| 4:60 | Separate seeing/directional को. Retain the prior-time phrase, judgment/false authority contrast and cognate verbal/noun sharing for भटकाकर. |
| 4:61 | Retain the complete conditional clause and emphatic cognate noun's साझा मुँह मोड़ते हैं. Hindi कि is a supplied complement bridge, not a new Arabic conjunction. |
| 4:62 | Retain the hands-sent-forth idiom for one's deeds and the negative إِنْ reading, distinct from a conditional. |
| 4:63 | Retain the distinction between قلوب and أنفس and explanatory दिल तक पहुँच जाए. The supplied relative जो introduces the Hindi explanatory clause without pretending there is an Arabic relative word. |
| 4:64 | Separate generalizing हर from रसूल को; retain the negative-exception purpose relation. The historical wronging and hypothetical later repentance sequence is preserved. |
| 4:65 | Retain separate decree/decision, inner discomfort and emphatic submission meanings and exact negative owners. |
| 4:66 | Separate थोड़े लोगों को from छोड़कर. Retain the explicit note that this is a hypothetical condition, shared subject, advice pronoun and strengthening clauses. |
| 4:67 | Retain explicit note connecting the promise to the preceding condition. |
| 4:68 | Retain preceding-condition continuation and guidance-versus-literal-motion note. |
| 4:69 | Share only final की across Allah and messenger; do not share the conjunction or messenger noun. Retain distinct जिन/में linking into the list of favored people. |
| 4:70 | Correct كفى بالله base/context card to sufficiency use of अल्लाह. The bounty/source clause otherwise reads correctly. |
| 4:71 | Retain security precautions, group/all-together choices and wartime context note. |
| 4:72 | Retain condition/result split and existing explanatory contrast of claimed favor and companions' distress. |
| 4:73 | Retain genuine emphatic result marker on the saying verb, shared between, first-person wish, and cognate success wording. |
| 4:74 | Retain selling the world for the hereafter, source of the fought-in path and kill/win alternatives. |
| 4:75 | Retain the oppressed people list, prayer for rescue and repeated requests for protector/helper. Explanatory जिनमें expresses the مِن enumeration in natural Hindi. |
| 4:76 | Retain nominal believing/disbelieving phrases and distinct path/fighting clauses. |
| 4:77 | Expand opening उन्हें to उन लोगों को; separate seeing/direction. Split थोड़े/समय/तक. Retain sudden إِذَا, comparative fear, imperative and tiny-thread image. |
| 4:78 | Split both source preposition/near constructions. Separate इन/लोगों and assign को to the lām in فَمَالِ. Retain لا يكادون as the compact “मुश्किल से” idiom, separate lexical समझते हैं. |
| 4:79 | Separate universal/type qualifier भी from good/bad nouns, sharing it with the condition as appropriate. Correct sufficiency card. Retain the responsibility-versus-divine-source distinction in notes. |
| 4:80 | Retain obedience mapping and contrast with the messenger not being a guard over those who turn away. |
| 4:81 | Separate तुम्हारी कही from contextual relative referent बात; correct sufficiency card. Retain night-planning verb, recording and trust clauses. |
| 4:82 | Separate की तरफ़/से, keeping counterfactual wording and the many-contradictions clause. |
| 4:83 | Separate थोड़े लोगों को/छोड़कर. Retain information verification, authority and skilled inference wording. |
| 4:84 | Retain “your own responsibility” contextual sense of نفسك with literal-base note; strength/punishment comparison reads correctly. |
| 4:85 | Separate हर/चीज़. Retain recommendation verb/noun sharing and distinct reward/burden interpretation notes. |

## Decisions deliberately not applied

- Do not split fixed lexical expressions merely to force a one-token display: ابن السبيل, historical ما ملكت أيمانكم, kinship ذي القربى, faithful/disbelieving relative nominal phrases, and the temporal مِن بَعْدِ phrase retain documented grouping where there is no clean separate Hindi unit.
- Do not attach supplied Hindi और between two bare Arabic adjectives to one adjective. Those authentic Hindi additions remain neutral.
- Shared ownership is allowed only for genuinely shared realization, such as the final postposition or the lexical verb plus cognate noun. Nominalizer sharing is narrowed to the governed verb form, not the whole lexical noun.
- Candidate 4:43 “उससे” on the wipe verb is accepted as contextual ellipsis; the source gloss explicitly renders “wipe (with it)”. No new manufactured pronoun identity is added.
- 4:34, 4:35, 4:43, 4:46, 4:55 and 4:85 have acknowledged interpretive choices. Existing notes/archived references support retaining them; the changes address concrete precision defects rather than replacing one supported reading with another.

## Verification status at proposal stage

- All 62 proposed source, refined/enriched and expanded rows pass `check_row` against immutable canonical words.
- All 93 literal and 96 reverse expectation anchors are unique and their explicit target text occurs inside the anchor.
- No emulator, native test or build pass is claimed by this proposal record. Parent owns those executions.
- The post-application reread is completed below; this section records the earlier proposal-stage status only.

## Completed post-application reread

After the parent applied the proposal, I freshly reread every changed source/export ayah: **4:24,25,31,32,33,36,37,38,39,43,44,45,46,47,48,49,51,53,58,59,60,64,66,69,70,77,78,79,81,82,83,85**. These are **32 ayahs and 788 Arabic body words**. This reread covered the full paragraphs and summaries, each Arabic word's actual generated base/context meaning and note, every source primary/shared Hindi span, source clause notes, and every refined clause's complete Hindi text, range and connector. The first oversized post-application display was truncated; it was not counted, and the records were reopened in bounded batches.

I also displayed and read the actual generated selected spans for all **93 independently specified literal cases**, including both repeated prayer/approach occurrences in 4:43, the exact shared particles, the separate negative/exception words in 4:46, and the retained joint idioms. Differences in display segmentation or trailing punctuation did not introduce another Hindi word. Hindi primary ownership was read separately from the source spans; the testing agent owns the native reverse-tap result.

The final pass found and resolved these concrete issues with the parent's authorization:

1. **Six stale singleton popup contexts.** The exporter uses the singleton source link gloss as its runtime context, even when `wordMeanings.contextMeaning` says something else. The testing agent's native positive check exposed 4:43:24, and its inventory identified the same issue at 4:43:6, 4:58:13, 4:69:3 and 4:79:1/7. I asserted and corrected those six source glosses to the already approved meanings, then regenerated all assets. No paragraph, clause or tap ownership changed in this repair.
2. **Five stale relative-pronoun contexts after the seeing/को split.** Rereading actual generated cards showed that 4:44/51 word 4 still contained को, 4:49/77 retained the old fused उन्हें, and 4:60 word 4 still contained को. The final contexts are respectively **उन लोगों … जिन्हें**, **उन लोगों … जो** (4:49/60), and **उन लोगों … जिन** (4:77). Their notes explain that को belongs to the separate إِلَى. I reread the corrected source cards, regenerated cards, complete paragraphs and exact selected spans.
3. **One dropped interpretive qualification.** The new precision note for 4:46 word 38 had omitted an existing alternative reading. I restored the original sentence verbatim: “एक प्रचलित व्याख्या यह भी है कि उनमें से थोड़े ही लोग ईमान लाते हैं।” The main translation and the carefully separated highlight ownership remain unchanged. This is now covered by an explicit note expectation.

The latest `python3 tools/build_easy_hindi.py` completed successfully: **6,229 authored ayahs + 7 existing Fatiha ayahs**. A final source-versus-export inventory found **zero singleton authored-context mismatches in 4:24–85**. The private explicit proposal was refreshed from baseline and checked to reproduce the final source records in this entire review range exactly; that reproduction check did not write production files. The proposal helper now keeps an explicitly authored singleton context and its source gloss synchronized.

Final independently authored fixture counts are **93 literal masks, 96 reverse-owner cases and 27 word-card/note cases**. The added note cases cover all six observed singleton-context fixes, all five relative-pronoun fixes, and the restored alternative reading (two of those twelve cases were already present). The testing agent was informed to refresh the note fixtures before its final native run. This ledger does not substitute an inferred pass for an observed emulator result.

No additional confirmed semantic, ownership or clause defect remained after this reread and the targeted correction reread. This records an AI editorial review and source comparison, not human scholarly certification.

### Reviewed record fingerprints

These hashes cover the ordered list of the 32 ayahs above, encoded as UTF-8 JSON with sorted keys, `ensure_ascii=False` and compact separators. They intentionally exclude changes to the other half of the surah.

- Source 32-record SHA-256: `ebd09f50f40fa834caa5fdcdf97c365f654086fbaede9145b8da74b3714380b6`
- Expanded 32-record SHA-256: `b8d9061d750cfca5aaf9179c17954c30a8d36f765ce6b89fdad906c22bc0ee82`

## Targeted primary grammar checks

The [Quranic Arabic Corpus page for 4:58](https://corpus.quran.com/wordbyword.jsp?chapter=4&verse=58) labels word 13 as a subordinating/masdari conjunction and word 14 as the subjunctive judging verb. The [page covering 4:78–79](https://corpus.quran.com/wordbyword.jsp?chapter=4&verse=79) distinguishes 4:78:30's interrogative plus preposition from the demonstrative and people noun, and separates the understanding verb from the preceding negative/near auxiliary. It also identifies 4:79:1/7 as conditional nouns and 4:79:3/9 as prepositions. These support grammatical distinctions; the exact Hindi realization and shared ownership remain editorial decisions made from the full sentence, not claims that a grammar tag automatically determines a Hindi span.

## Additional para-wide neutral-span review

The first-half reviewer subsequently read every neutral Hindi fragment throughout4:24–147 and independently reviewed the four shared resumptions in4:126/131/132. The final decisions, per-fragment reasons and actual post-generation card readback are recorded in `neutral-reading.md`; all37 final source-neutral fragments have independent fixtures. This extra work does not change the original62-ayah/1,278-word full-reading scope recorded above.
