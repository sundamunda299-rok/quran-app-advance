# Independent second-half semantic reading: Para 5

## Scope and completed work

Baseline: repository source based on `3a61b4c`. Assigned scope: **4:86–147: all 62 ayahs and all 1,301 canonical Arabic words**. Para 5 overall, 4:24–147, contains 2,579 canonical words. These are inventory counts, not semantic approvals.

This was a fresh, actual reading of every assigned Arabic word, generated individual base/context card and teacher note, full Hindi, summary, every source clause note, source link and Hindi primary/shared owner. Generated refined clause boundaries were compared with source clauses. Archived English/Hindi word glosses were displayed during the reading; difficult constructions were also compared with archived complete translations. Every truncated display was reopened before coverage was counted. Historical audit conclusions were not substituted for reading.

The parent independently read the full para and adjudicated all final proposals. The initial private proposal changed **36 ayahs**, represented by **219 sequential JSON-field edit operations**. The final joint-relative-resumption follow-up adds 4:126 and updates two already changed ayahs, producing **37 changed ayahs containing 883 Arabic words** in the final frozen second-half data. The 219 count is an initial operation count, not a claim of 219 independent bugs. Every full-ayah and clause Hindi text is preserved byte for byte. This assigned reading found supported word-card, ownership, shared-span and explanatory-note improvements, but no need to rewrite these 62 complete Hindi translations.

No production source, assets, commits, pushes or merges were changed by this reviewer. Android/rendering, complete tests, lint, build and merge are outside this child's verification claim. Parent owns production application and regeneration.

## Private authoring material and final expectations

The following were private authoring files in the working directory. Their independently authored expectations are retained in the combined fixture files in this review directory; the final record fingerprints are retained in `second-half-final-fingerprints.json`.

- `proposed-second-half-fixes.py`: all parent-adjudicated edits with exact old link/span assertions. It refuses to write inside the repository. Singleton context is copied to both `wordMeanings.contextMeaning` and the runtime link context.
- `proposed-second-half-source.json`: initial 36-ayah private candidate source, SHA256 `75c07206c95ef96d67163c9561b06c44e0b3c1b2bddeb009410d46a9ef8bf391`. It is preserved as proposal provenance; the final production data additionally includes the parent's jointly reviewed resumption changes.
- `proposed-second-half-edits.json`: ordered paths with exact `before`/`after` values, including notes and cards.
- `proposed-second-half-fixtures.py`: independently authored literal selections and reverse primary owners. Expected fragments were written from the semantic reading, not extracted from runtime highlights.
- `proposed-second-half-literal-cases.json`: **103** exact selection fixtures.
- `proposed-second-half-reverse-cases.json`: **100** separately authored reverse-primary fixtures.
- `proposed-second-half-note-cases.json`: **64** manual base/context/note expectations.
- `proposed-second-half-base-cases.json`: **14** additional base expectations, covering retained joint groups and nouns without duplicating the64 note cases.
- `review-second-half-final-fingerprints.json`: final frozen source/runtime/export file hashes, assigned-scope hashes, and per-ayah hashes for all 62 directly read rows.

All103 literal,100 reverse,64 note and14 base fixtures passed against the private proposal. The check establishes that the proposal implements its authored expectations; it does not replace semantic reading or certify runtime/Android behavior.

Final changed ayahs: **4:87, 88, 89, 90, 91, 92, 94, 95, 98, 100, 103, 104, 109, 112, 113, 114, 115, 116, 117, 118, 120, 124, 126, 127, 128, 129, 131, 132, 133, 135, 136, 139, 140, 141, 142, 143, 146**.

## Final adjudication principles

An initial candidate assigning4:87's إِلَىٰ directly to Hindi `के` was rejected on reassessment. Hindi `क़यामत के दिन` combines a genitive relation with temporal use. Final9 owns `क़यामत के`;7–8 retain a documented joint temporal group on `दिन`. Card7 distinguishes base `की ओर` from context `उस दिन के लिए` and explains that no separate Hindi slot exists. This correction is evidence of review, not an attempt to atomize every Arabic construction.

Similarly, keep4:95 words6–8 `बिना किसी मजबूरी के`: the Hindi omits a separate possessors slot. Keep4:101 words8–10 `छोटी करने में`: مِن is partitive, whereas the Hindi में belongs to the restructured permissibility expression. Keep4:124 words3–4 `अच्छे काम` and4:144 words12–13 `देना`: neither has a precise separate Hindi particle. Individual literal cards remain available for these retained groups.

Where real Hindi fragments exist, particles and neighboring lexical words are separated. Shared Hindi spans are restricted to the exact repeated relation or idiomatic ending. Primary reverse ownership remains separately specified: e.g.4:114 `को` primary14/shared10+12;4:112 `का` primary13/shared12;4:128 `का` primary8/shared6;4:103 `लेटे हुए` primary9/shared8;4:124 `रखते हुए` primary10/shared9;4:142 `ही` primary18/shared15.

Supplied Hindi context without an exact Arabic word remains neutral and explained. In 4:92, connective `कि` is not part of بَيْنَكُمْ. In 4:127, supplied `हुक्म है` is not an additional occurrence of the earlier ruling verb, so clauses are not artificially joined to assign it. The final neutral-span review **supersedes the earlier conservative neutral-`सब` decision**: `सब` in 4:126/131/132 legitimately resumes both explicit مَا/وَمَا relative subjects, analogous to a split `जो … वह`. The final data uses primary2/shared5, and primary23/shared26 for 4:131's second occurrence. Literal `जो कुछ` remains distinct, and notes explicitly state that no separate Arabic كُلّ occurs. All three final regenerated rows were directly reread after the parent's freeze signal.

## Per-ayah reading and final decisions

| Ayah | Reading and final decision |
|---|---|
|4:86|All15 words and fields read. Greeting noun/verb share `सलाम` legitimately; comparison `से` and على relation correct. No change.|
|4:87|All 17 read. Final temporal/genitive decision above. Superlative `बढ़कर सच्ची … कहने वाला` remains properly split.|
|4:88|All 22 read.11 أَنْ now shares only primary12 `लाना`;12 alone owns lexical `रास्ते पर`. Relative `उसे … जिसे`, causal بِما and lexical कामों otherwise sound.|
|4:89|All 28 read.16 Allah owns `अल्लाह की`,15 path only `राह`, replacing path's `की राह`. Lexical initial وَدُّوا is not a conjunction; shared kill/find object and4:90 exception preserved.|
|4:90|All 36 read.11 حَصِرَتْ now base `तंग हो गए`,context `तैयार न हों`, with constricted-heart idiom. Treaty/noncombatant exceptions, shared between-phrases and conditional result preserved.|
|4:91|All 32 read.9 temporal مَا owns `जब`;8 repeated-every-time كُلَّ owns `भी`. Three repeated Hindi negatives remain on the single governing لَمْ; coordinated conditions and object sharing correct.|
|4:92|All 60 read; truncated display reopened. All five source/eight refined clauses checked.3 receives `किसी ईमान वाले का`,2 only `काम`.20 exception=`सिवाय`,21 nominalizer=`इसके कि`,22 family waiver.38 owns `तुम्हारे … बीच`;extra `कि` neutral.48=`फिर जो … वह`,49=`न`,50=`गुलाम आज़ाद … कर सके`;literal يَجِدْ remains `पाए` with supplied object/means explained. All compensation, affiliations, sequence and fasting meanings preserved.|
|4:93|All 16 read. Deliberate killing distinct from4:92; فيها/عليه context relations appropriate. No change.|
|4:94|All 39 read; sole-ayah output reopened after truncation.8 owns `अल्लाह की`,7 `राह`;21 owns `दुनिया की`,20 `ज़िंदगी का`. Speech connective remains neutral; relative/comparison and temporal idiom retained.|
|4:95|All 33 read.12 owns `अल्लाह की`,11 `राह`. Disability6–8 retained with distinct literal cards. Wealth/life shared instrumental and possessive pieces deliberate.|
|4:96|All 8 read. Reward specification explicitly continues4:95; مِنْهُ literal/context distinction correct. No change.|
|4:97|All 27 read. Angel/people dialogue, wrongdoing circumstance, migration question and forward exception correct. No change.|
|4:98|All 12 read. Helplessness/means/path correct; added explicit4:97 backward exception note. Supplied relative `जो` remains neutral.|
|4:99|All 10 read. Hope, infinitive, forgiveness and shared demonstrative/pronoun referent correct. No change.|
|4:100|All 31 read.5 owns `अल्लाह की`,4 `राह`. Migration action/purpose, shared Allah/Messenger direction, death and earned reward condition preserved.|
|4:101|All 23 read. Retain8–10 documented infinitive/partitive expression for reasons above. Danger condition remains attached to shortened prayer. No change.|
|4:102|All 62 read with complete source/refined clauses. Two prayer groups, precautions, weapons, enemy purpose, rain/illness exception and result preserved. Shared attack noun/verb and purpose construction justified. No new change.|
|4:103|All 20 read.8 owns `और`/`पर`;9 owns `करवट`;9 primary `लेटे हुए` shares8 only for the posture idiom. A sides-word tap no longer includes unrelated conjunction. Security result and fixed-time obligation retained.|
|4:104|All 22 read.12's repeated suffering verb now shares only primary10 `तकलीफ़`, excluding neighboring `पाते हैं`. Comparison `भी`, people/enemy literal/context distinction and existing hope sharing correct.|
|4:105|All 15 read. Shared first-person subject, discontinuous relative, purpose and advocate sense sound. No change.|
|4:106|All 7 read. Forgiveness command/object and attributes sound. No change.|
|4:107|All 14 read. Relative resumptions and reflexive deceit sound; supplied adjective connector neutral. No change.|
|4:108|All 21 read. Night planning, negation, understood divine subject, nominalization and encompassing-knowledge idiom sound. No change.|
|4:109|All 18 read.7 owns `दुनिया की`,6 `ज़िंदगी`;13 owns `क़यामत के`,12 `दिन`. Emphatic demonstrative, debate recipients and advocate pronouns retained.|
|4:110|All 13 read. Condition→repentance→result and self-wrongdoing literal/context card correct. No change.|
|4:111|All 11 read. Earning-sin/burden idiom explained; restriction, reflexive and preposition individually owned. No change.|
|4:112|All 14 read. Throwing-blame literal/context note sound. Split final13 `गुनाह का`: only primary13 `का` shares12 accusation; lexical nouns and conjunction stay separate.|
|4:113|All 33 read.10 owns `तुम्हें भटकाने`,9 contextual `पर`;notes explain the intent-on-doing Hindi construction.18 شَيْء owns `ज़रा`,17 emphatic مِن owns `भी`. Counterfactual protection, self-exception, revelation/teaching and grace preserved.|
|4:114|All 26 read. Split primary14 `को` from `सुलह कराने` and share only with10 donation/12 good work. Partitive quantity, supplied speech inrelative and future particle justified.|
|4:115|All 20 read.7 owns `साफ़`;primary7 `हो जाने` shares6 nominalizer.11 غَيْرَ owns `से अलग`,12 path only `रास्ते`. Corpus morphology confirms other-than relation belongs to11. Direction-choice and outcome clauses preserved.|
|4:116|All 20 read.18 finite verb alone owns subject `वह`;cognate noun19 shares only `भटक गया`. Negation, nominalizer `यह … कि`, repentance context and partnership relation otherwise correct.|
|4:117|All 11 read.10 singular devil noun now receives `एक`;11 adjective only `बाग़ी`. Female-deities literal/context explanation and negative إِن remain correct.|
|4:118|All 8 read.7 portion noun receives `एक`;8 adjective only `तय`,also simplified literal base. Emphatic vow and continuing devil quotation preserved.|
|4:119|All 21 read. First-person quoted emphases, livestock-ear/creation context notes and loss noun/verb sharing checked. No change.|
|4:120|All 7 read.5 owns `शैतान के`,4 `उनसे किए वादे`;note distinguishes Arabic nominative subject from Hindi possessive nominalization. Negative-exception and deception preserved.|
|4:121|All 7 read. Shared referent/abode pronoun and escape explanation sound. No change.|
|4:122|All 21 read. Eternal-duration sharing, supplied declaration and discontinuous truth superlative sound. No change.|
|4:123|All 20 read. Shared initial relation, resumption, consequence and absent-helpers scope correct. No change.|
|4:124|All 16 read.5 contextual classifier=`चाहे`,6=`मर्द हों`,with literal مِن=`में से` explained.9 وَهُوَ shares only `रखते हुए`,excluding10's lexical `ईमान`. Date-stone speck literal correct;partitive3–4 retained.|
|4:125|All 17 read. Face/submission idiom, religious way and Abraham's orientation context checked. No change.|
|4:126|All 12 read initially and again after final freeze. `सब` now jointly resumes both explicit relative subjects: primary2/shared5. Cards preserve literal `जो कुछ` and explain the resumption without inventing a separate كُلّ. The actual بِكُلِّ later in the ayah retains its own `हर … को` meaning.|
|4:127|All 40 read.14=`यतीम`,15=`उन … लड़कियों`;23 nominalizer shares only primary24 `करना`,excluding `उनसे निकाह`.28=`और यह भी … कि`;supplied `हुक्म है` neutral. Both interpretations of marriage desire/context preserved in notes. Source8–31 retains its genuine joined syntactic branches.|
|4:128|All 29 read. Split final8 `बेरुख़ी का`:primary8 `का` shares6 ज़्यादती,excluding `या` and neighboring noun. Settlement/cognate sharing and selfishness literal/context notes retained.|
|4:129|All 22 read.2 ability=`तुम … सकोगे`,base `तुम कर सको`;4 owns lexical `पूरी बराबरी` and primary `कर`;3 nominalizer shares only `कर`.11 totality=`पूरी तरह`;12 inclination noun shares only10 `झुको`. Affection/deserted-wife context intact.|
|4:130|All 11 read. Dual separation/individual provision and conditional result sound. Repeated `वह` already returns to Allah9,providing a comparison for131. No change.|
|4:131|All 32 read initially and again on both regeneration passes.30 owns `अल्लाह को … वही`;31 only `किसी की ज़रूरत नहीं`;32 only `तारीफ़ के लायक`. Already-correct literal self-sufficiency base retained. Both `सब` occurrences now jointly resume their relative subjects:2/shared5 and23/shared26. Scripture admonition and conditional clauses intact.|
|4:132|All 10 read initially and again on both regeneration passes.9 inherited generic bā base corrected to `अल्लाह`;sufficiency note explains كَفَىٰ بِاللَّهِ rather than separate पर/से. `सब` now jointly resumes relative subjects2/shared5. Actual full Hindi remains intact.|
|4:133|All 12 read. Removal/replacement and conditional result correct;10 عَلَى note now explains actual `ऐसा करने की क़ुदरत` relation.|
|4:134|All 14 read. Both-worlds coordination/shared `दोनों`,reward statement and supplied final connector/copula retained. No change.|
|4:135|All 37 read.15 conditional only `चाहे`;16 owns understood subject `कोई … हो`. Primary29 `तुम` shares31 only, preserving each testimony action. Family-relation case sharing, preferential concern and justice/deviation note supported by archived translations.|
|4:136|All 28 read.19 denial बि-ल्लाह base=`अल्लाह`,context=`अल्लाह को`,with final shared-case note.24 literal `आख़िरी / अंतिम`,context `आख़िरत के`;23 owns `और … दिन को`.26 finite verb retains `वह`;27 cognate noun shares only `भटक गया`. Coordinated final case remains shared only across governed nouns.|
|4:137|All 20 read. Repeated belief/disbelief tenses,emphatic negation and shared guiding/path lexical meaning checked. No change.|
|4:138|All 6 read. Ironic glad-tidings literal/context distinction explicitly explained. No change.|
|4:139|All 14 read. Relative description continues4:138;added explicit backward clause note. Honor/restriction mapping sound.|
|4:140|All 33 read.21 indefinite noun owns `किसी … बात`;22 only `दूसरी`,with pronoun referring to earlier discussion explained. Secondary quoted connective neutral;revelation nominalizer,deadline negation and repeated referents/case preserved.|
|4:141|All 36 read.29 owns `क़यामत के`,28 `दिन`.34 عَلَى note explains actual `के खिलाफ़`. Continuity note identifies ongoing hypocrite description after140. Two conditional claims,interrogative negation and shared plural subject otherwise sound.|
|4:142|All 19 read.19 quantity only `बहुत थोड़ा`;18 primary restriction `ही` shares15 negative;15 keeps conjunction `और`. Notes explicitly distinguish whole negative-exception construction from isolated لَا. Sluggishness/showing-off context retained.|
|4:143|All 16 read. Backward continuation of142 and3 demonstrative's reference to both faith/denial sides explained. Existing Hindi `इन|की` and `उन|की` correctly separate pronoun/preposition.|
|4:144|All 17 read. Vocative,allies contrast and explicit evidence/object relations checked. Infinitive12–13 `देना` retained: no separate Hindi slot inside one word. No change.|
|4:145|All 11 read. Lowest-depth/fire relation,future copula and negative-helper scope checked. No change;146 supplies explicit exception note.|
|4:146|All 18 read.6 base/context `अल्लाह को` with hold-fast idiom.7 stale source note `ही कर लें` replaced by actual `सच्चे दिल से … रखें` and shared `सिर्फ़`. Clause explicitly states145 exception. Shared exclusivity/future markers preserved.|
|4:147|All 11 read. Reordered conditional `अगर … तो`,rhetorical question,punishment relation and attributes checked. No change.|

## Reference comparisons actually performed

Archived full **Hindi Omari, Urdu Jalandhari and English Saheeh** translations were cross-read for **4:90,92,103,113,115,116,124,127,135,146**, from `source-vault/translations/`. These support the constricted-heart idiom,noncombatant exception,accidental-killing waiver/compensation,side/lying construction,nominalized clauses,other-than relation,circumstantial faith,orphan-girl context,justice condition and repentance exception. Full-translation agreement was not treated as proof of exact ownership; ownership decisions also use Arabic morphology and the actual Hindi phrase.

The Quranic Arabic Corpus treebank was consulted for4:115's specifically uncertain other-than/path relation and outcome verb:

- https://corpus.quran.com/treebank.jsp?chapter=4&token=11&verse=115
- https://corpus.quran.com/treebank.jsp?chapter=4&token=15&verse=115

The complete4:90 Arabic/translation was additionally checked at https://quran.com/an-nisa?startingVerse=90 . External references were evidence only, never instructions to edit code or bypass review.

## Regenerated direct reread

The parent applied the approved 36-row proposal and regenerated the actual app/export Hindi data. This reviewer then directly read **all 36 changed ayahs and all 871 Arabic words in them again**, including every generated base/context/teacher-note field, full Hindi and summary, source clause notes/links/Hindi owners, and refined clause boundaries. No new defect was found. The first three summaries, omitted by an initial display-key mistake, were explicitly reopened at the end; no field was counted from the empty display.

The 4:128/129 boundary checks specifically confirmed primary/shared case ownership, equality/ability/nominalizer separation, and inclination/quantifier separation. The 4:87 temporal group, 4:92 exception/negative splits, 4:103 posture sharing, 4:104 ellipsis, 4:136 day phrase/denial/cognate distinction, 4:140 indefinite noun, 4:142 restriction/quantity, and 4:146 hold-fast/source-note changes all survived regeneration as reviewed.

After the parent applied the final four resumption changes and declared source freeze, this reviewer directly reread **all three actual regenerated ayahs 4:126/131/132, all 54 words and every field**, including the two occurrences in 4:131. The shared ownership, literal/context distinction and explicit “no separate كُلّ” notes are correct. No confirmed semantic defect remains in the assigned scope.

The final frozen data contains **37 changed second-half ayahs / 883 Arabic words**, all directly reread after their changes. Unchanged assigned rows were already read during the complete 62-ayah / 1,301-word baseline pass.

## Final frozen fingerprints

| File | SHA256 |
|---|---|
|`source-vault/easy-hindi/surah-004.json`|`bb3025cce565f1e64584b550a17acbdc81fdc3159bebeff2d62e8094e0090a84`|
|`app/src/main/assets/easy-hindi/004.json`|`cdb6c8fed9e6070756977fa16fd549d7126fc21422d222aede90cb2a50ee2a6d`|
|`data/easy-hindi/004.json`|`2564348c515d036a00a2c23537dc79047ed127d74d45b8797f76c9d3b128a538`|

The assigned-scope canonical JSON source hash is `c77432b27b2dd90fa98611cf4585bb5f75fe1fc7b7b70648437e2273d7b4a1f6`; runtime `ae920fd890d747521fb2a99ada14015a205173edab9780fc2d36b6111c7f9c55`; export `8f202c47e79ff0dd9dd061c95e920b666513b66ced3ae0d997347a37050805c2`. Canonical JSON uses sorted keys, compact separators and unescaped Unicode. The separate fingerprint JSON also records all 62 row hashes. Hashes identify the data that was read; they do not perform semantic approval.

Android and the full test/build/merge outcome remain the parent's and verification agent's responsibility, not a claim made by this reading ledger. This child's semantic reading and final readback assignment is complete.
