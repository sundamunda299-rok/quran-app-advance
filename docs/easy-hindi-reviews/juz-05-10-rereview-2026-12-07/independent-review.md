# Independent manual rereview

This record describes reading performed in this session, not inherited audit claims.
The minified JSON is displayed with `jq` in consecutive reference ranges. That tool
only formats source fields; judgments below are made by reading the Arabic,
Hindi spans, meaning cards and notes. No automated semantic approval is used.

## Fresh manual reading coverage

- Architecture: `LinkedAyahTranslation` create/render/select/hit handling and
  `ReadingAlignment` parsing, link ownership and word meanings inspected.
- Initial independent overlap: 4:148–160, every Arabic token, meaning/note field,
  and Hindi span read. The truncated first display of 4:150 was reread in full.
- Pass 1, para 8 complete: 6:111–165 and 7:1–87 read. Truncated displays of 6:123–124,
  7:30–33 and 7:37 were reread in full before counting coverage.
- Pass 1, para 9 complete: 7:88–206 and 8:1–40 read in full. Truncated displays of
  7:172–176, 7:179–180 and 7:188 clause 1 were reread before counting coverage.
- Pass 1, para 10 complete: 8:41–75 and 9:1–92 read in full. The first
  attempted display of 9:1–4 was unavailable because of output truncation;
  it was not counted and was redisplayed and read completely.
- Assigned pass 1 body coverage is therefore all 428 ayahs in 6:111–9:92.
  This includes every Arabic text/base/scope/context/note/group field, every
  Hindi primary/shared span, full ayah Hindi and teacher summary.
- Supplementary source-vault clause notes, connector and full clause Hindi
  independently read for every row in 6:111–165, 7:1–206, 8:1–75 and 9:1–92. No new
  clause-note defect found. These notes are omitted from generated data and
  therefore were read separately from `source-vault/easy-hindi`.
- Assigned pass 1 is complete. Source corrections are applied by the lead;
  this reviewer has not modified translation source files.
- Planned pass 2 after agreed fixes: paras 7, 6 and 5, with root doing the
  complementary reread of paras 10, 9 and 8.

## Findings sent for lead adjudication

1. 4:157 w21 `لَفِى`: context card says “ज़रूर शक में हैं” although “शक”
   belongs to w22. Existing Hindi spans are correctly split. Candidate narrower
   card: “ज़रूर … में हैं”. Existing note already explains the joint sentence.
2. 4:159 w10 `وَيَوْمَ`: context card says “और क़यामत के दिन” although
   “क़यामत” belongs to w11. Existing spans are correctly split. Candidate narrower
   card: “और … के दिन”. These two card candidates are not mislabeled as confirmed
   wrong Hindi tap targets.
3. Cross-review of lead's 4:152 g7_9 candidate: supports splitting contiguous
   group into w7 `بَيْنَ` → “बीच”, w8 `أَحَدٍ` → “कोई”, w9 `مِّنْهُمْ` →
   “उनके”, preserving complete Hindi prose. This gives the already separable
   Hindi words precise individual targets. w9 literal base can remain “उनमें से”.
4. 6:138 clause 3: “उस झूठ का” currently targets w24 `بِمَا`, while w26
   `يَفْتَرُونَ` owns “वे गढ़ते”. A precision candidate is to give “झूठ” w26
   ownership. After both reviewers read the actual source, agreed direct split:
   “उस”/“का”/“जो” remain w24, “झूठ” moves to w26 along with existing “वे गढ़ते”.
   A generic nominalized “what” remains legitimate, but the specific lexical
   noun “झूठ” comes from fabricating lies, not bare `بِمَا`.
5. After joint adjudication, candidates 1 and 2 above are retained: the literal
   base plus explicit sentence-level note makes these contextual cards reasonable,
   and the actual Hindi tap targets were already correctly separated.
6. Cross-review confirms lead's 4:171 clause 6: “यही” should be neutral while
   “बेहतर है” remains w33 `خَيْرًا`, matching the already separated 4:170 wording.
7. Cross-review confirms 5:25 clause 3 group can split into w11 `وَبَيْنَ` → “से”,
   w12 `ٱلْقَوْمِ` → “इन … लोगों”, w13 `ٱلْفَٰسِقِينَ` → “नाफ़रमान”.
8. Cross-review confirms 5:33 clause 1 “उनकी” resumes w3 `ٱلَّذِينَ`; split it
   from “सज़ा” owned by w2 `جَزَٰٓؤُا۟`, preserving the full sentence.
9. Cross-read 4:148 w14, 4:158 w8, 4:165 w15, 4:170 w23 and 5:38 w13:
   supplied Hindi “और” before the second Arabic adjective has no Arabic waw.
   Agreed with lead to make that connector neutral and retain the adjective's
   descriptive span. Existing 5:41/42 and 7:18/32 use this neutral convention.
10. Cross-read and agreed lead candidates: 5:48 clause 6 split “उसमें” into
    relative w39 and preposition w38; 5:53 clause 1 split “पक्की-पक्की” w8 from
    “कसमें” w9 while preserving the oath verb's shared ownership. The separate
    5:53 relative/faith noun phrase remains an intentional correct phrase group.
11. Cross-read and agreed supplied “और” candidates: 5:54 clauses 3/6, 5:88
    clause 1, 5:95 clause 9, 5:101 clause 5 and 5:118 clause 2.
12. Cross-read and agreed lead precision candidates: 5:77 “सच”/“से हटकर”;
    5:81 separate negation, companions and taking, with “तो” owned by w1 ولو;
    5:93 “उन” resumes the relative while “पर” belongs to على; 5:97 “उसे”
    resumes both relative objects, primary w17 and shared w20; 5:105 “तो”
    belongs to the conditional w10 إذا rather than relative w8; 5:107 “उन”
    resumes the existing relative phrase group while “में से” remains w10.
13. 7:132 clause 1 candidate: w7 لتسحرنا owns both “हम पर जादू करने के लिए”
    and “इस्तेमाल करो”, whereas w8 بها only owns “उसे”. Instrumental “उसे
    इस्तेमाल करो” belongs more precisely to w8. Accepted after lead cross-read;
    preserve w8 literal “उससे” and explain the instrumental Hindi rendering.
14. 7:148 clause 1 candidate: split resumptive “उनकी” from “क़ौम ने”; the
    former resumes w3 موسى, while the latter belongs to w2 قوم. Jointly accepted.
15. 7:162 clause 1 candidate: “उसकी” in “उसकी जगह” resumes w7 الذي;
    “जगह … कह दी” remains the replacement verb w1. Jointly accepted.
16. 7:166 clause 1 reverse-ownership defect candidate: “जिस” has a shared
    alias to bare preposition w3 عن, and “से” has a shared alias to relative
    w4 ما. Remove these two cross-category aliases; retain w6 عنه sharing
    “जिस” and w3 عن sharing “से”. Existing notes support this separation.
    Jointly accepted after lead inspected both reverse-owner lists.
17. 7:168 clause 2 candidate: “उतने” in “उतने अच्छे नहीं हैं” expresses
    demonstrative w9 ذلك, while the lower degree “अच्छे नहीं हैं” belongs to
    w8 دون. Currently the entire phrase points to w8. Jointly accepted.
18. 7:185 clause 2 low-priority candidate: “पर” in “और इस पर कि” continues
    w3 في from clause 1, but currently targets w12 وأن with the surrounding
    resumptive wording. Jointly accepted; the two authored clauses must be
    joined so that the owner remains available within the containing clause.
    Preserve the complete sentence, separator space and both clause notes.
19. Cross-read 6:31 clause 2 supports “इस बात” → nominalizing w15 ما and
    “पर” → w14 على. For 6:14 clause 5, “हरगिज़ न” is a joint emphatic negative;
    retaining primary w21 ولا is defensible, with optional shared w22 تكونن
    on “हरगिज़” to expose emphatic nun. Do not falsely label it a meaning error.
20. Cross-read confirms 6:45 clause 1 “उनकी” resumes relative w4 rather than
    bare noun w3 قوم. Also confirms 6:67 clause 1 “के लिए” belongs to w1 لكل,
    not w2 نبإ; 6:71 clause 4 “के आगे” belongs to w38 لرب, not w37 لنسلم;
    6:74 clause 1 “से” belongs to w4 لأبيه, not the appositive name w5 آزر;
    6:108 clause 2 “के लिए” belongs to w15 لكل, not w16 أمة. Existing word
    notes explicitly support these corrections. Plain nouns need no shared
    alias on the preposition once they retain their own lexical spans.
21. Cross-read confirms 6:104 clause 2 second “देखेगा” repeats w7 أبصر;
    w8 فلنفسه should retain only “अपने भले के लिए”. Its existing note already
    attributes the repeated action to the preceding verb.
22. 8:6 clause 1: “उस” in “उसके बारे में” resumes w3 الحق;
    “के बारे में” belongs to w2 في. Currently both select the bare preposition.
    Jointly accepted. Do not add a space inside “उसके” or duplicate “के”.
23. Conditional-result precision candidates: 8:2 clause 2 “तो” → w9 وإذا
    rather than w13 زادتهم; 8:19 clause 3 “तो” → w11 وإن rather than w13 نعد;
    8:29 clause 2 “तो” → w4 إن rather than w7 يجعل. They parallel existing
    8:17, 8:24, 8:31 and 8:38 conditional-result ownership. Jointly accepted.
24. Additional conditional-result precision read in para 10 and accepted by
    lead: 9:39 clause 1 “तो” from bare w3 يعذبكم to conditional w1 إلا;
    9:47 clause 1 “तो” from negative w4 ما to w1 لو (keep the restriction's
    “सिर्फ़” primary w4/shared w6); 9:50 clause 1 “तो” from w4 تسؤهم to w1 إن,
    and clause 2 first “तो” from w8 يقولوا to w5 وإن; 9:58 clause 2 “तो”
    from w9 رضوا to w6 فإن. These improve target precision, not Hindi meaning.
25. 9:79 clause 2 “उन्हीं पर” currently belongs to bare verb w15 سخر but
    resumes the same people as w17 منهم “उनका”. Jointly accepted split:
    “मज़ाक … लौटा देगा” stays w15; “उन्हीं पर” and existing “उनका” use w17.
26. 9:92 clause 2 “तो” currently belongs to bare w8 قلت. Proposed ownership
    is existing temporal group g4_5 إذا ما, with group meaning “जब … तो”.
    Keep “तुमने कहा” on w8; preserve literal individual meanings. Accepted
    after lead independently read the full actual row.
27. Independently redisplayed and read all of 5:101 and 6:31; confirmed
    lead's corresponding conditional-result refinements: 5:101 clause 2
    “तो” from w11 تسؤكم to w8 إن, and 6:31 clause 2 from w12 قالوا to w8 إذا.
    Adjacent 5:101 clause 3 already assigns its “तो” to the conditional word.

## Nonissues recorded

- 4:155 explanatory result sentence remains neutral, preventing a false Arabic
  word attribution.
- 4:156 shared “की वजह से भी”, 4:157 shared “हमने” and “उन्होंने”, and
  6:114/118/119/121/125 relative-pronoun aliases reflect genuine shared meaning.
- 6:116/123 negative-plus-exception restrictions share “सिर्फ़”; reverse owners
  preserve both grammatical contributors while Hindi tap retains its documented
  primary target.
- 6:122 neutral “और” and 6:124 neutral “कि” avoid inventing Arabic conjunctions.
- 6:141 negated trellised/similar phrases, 6:144 cattle pair, 6:146 hoof category,
  6:152 exception/capacity construction are valid phrase groups rather than
  blindly treating every multiword highlight as an error.
- 6:157 initial “न” explicitly continues the previous verse and is neutral;
  6:158 the repeated negation correctly remains owned by w24 `لَمْ`.
- 6:164/165 fused Hindi “जिनमें”/“उसमें” split into pronoun and preposition
  targets, with the first source shared back to `فِيهِ` where a suffix exists.
- 7:1 disconnected letters have one Arabic source token; 7:12/13 idiomatic
  negation and 7:17 directional idioms retain correct phrase ownership.
- 7:20/22/23 negation and pronoun sharing, 7:27/33 shared relative pronouns,
  and 7:32 shared “वालों” preserve their separate primary targets.
- 7:37 the resumptive “उस” belongs to the written decree; 7:40 “जब तक … न”
  correctly belongs to `حَتَّىٰ`, not the nearby independent negation.
- 7:42 exception/capacity grouping and 7:43 two separate negative constructions
  correctly follow the Hindi sentence. 7:48 nominalized “तुम्हारा घमंड” preserves
  the finite verb's actor and lexical action separately.
- 7:51 repeated relative “जिन्हें” has the right shared object suffix, while
  7:54 supplied cross-clause “उसी ने … बनाए” is neutral instead of pointing to
  the nouns “सूरज” or “तारे”.
- 7:56/85 “उसमें” resumes the separately expressed earth; 7:57 before-rain
  idiom, 7:58 bad-soil description, 7:63 shared purpose and 7:71 perfective group
  all have notes supporting the particular Hindi constructions.
- 7:72 “उनकी” explicitly resumes `ٱلَّذِينَ`, corroborating the 5:33 correction.
  7:75/76/87 relative-plus-preposition sharing is correctly scoped. 7:80 retains
  legitimate precedence and negative-indefinite groups. 7:86 repeats its single
  initial prohibition across three Hindi “मत” spans without selecting a later
  lexical verb by mistake.
- 7:89/94/96 shared prepositions and conditional groups, 7:100 nominalizer,
  and 7:103/113/115 idiomatic time and interrogative wording remain coherent.
- 7:124/126/129/130 direction, restriction and time groups preserve legitimate
  phrase meaning. 7:134 nominalized “वादे” correctly targets the lexical verb.
- 7:137/141/143/145/146 pronoun ownership, speaker notes, negations and neutral
  connectors were read; 7:149 is a legitimate regret idiom, not separable
  literal hand/fall meanings. 7:150 has a correctly neutral adjective connector.
- 7:154–158 relative/object suffix sharing and exclusive focus remain correct;
  7:160 number groups and perfective sharing are meaningful; 7:161 “और ज़्यादा”
  belongs to lexical increase, unlike a merely supplied conjunction.
- 7:163–165 repeated negations and relative/object ownership are correctly
  scoped. 7:169's lower worldly gain and 7:171 pronouns match their cards.
- 7:172 purpose negation belongs to أن; 7:173 continues it with a neutral “न”.
  7:175 “जिसे” shares the actual object suffix; 7:176 conditional “तो भी” and
  the omitted second object maintain valid ownership.
- 7:179 supplied “मगर” spans are neutral; 7:180 “उसका” resumes ما; 7:184 and
  7:187 restrictions share negation/exception correctly. 7:188 “वाला हूँ”
  shares both participles while their lexical meanings retain distinct targets.
- 7:189/190 conditional result connectors, 7:193/198 conditionals, 7:194/197
  relative resumption and 7:195 repeated body-part pronouns all match source.
- 7:200 neutral “और” between سميع and عليم corroborates the same convention;
  7:201–206 purpose, pronoun, preposition and separate negation mappings read
  without another concrete tap defect.
- 8:1 shared genitive, 8:2 relative/object and time sharing, 8:3 source
  preposition and 8:5 explicitly contextual comparison cards are coherent.
  8:9 angel-category group and 8:10 source/restriction groups are deliberate.
- 8:11–16 purpose, repeated propositions and exception structure retain correct
  separate word ownership. 8:17 keeps the two Arabic instances of throwing
  separate despite reordered Hindi, and neutralizes the supplied conjunction.
- 8:20/27 shared noun case endings and repeated prohibition, 8:22/26 neutral
  adjective conjunctions, 8:24 purpose/condition and 8:25 relative description
  were read. 8:30 correctly shares a single Hindi object among three actual
  Arabic object suffixes. 8:31 keeps two Hindi uses of “तो” on different sources.
- 8:33–40 negations, restrictions, relative pronouns, number/reciprocal phrases
  and conditional results match the selected Hindi wording. Valid name and
  perfective groups were retained; no separate device interaction is claimed.
- 8:41–75 fully read: coordinated list sharing, reordered repeated verbs,
  body-part idioms, named persons, conditional/result pairs and separate
  negations retain legitimate ownership. 8:69's neutral adjective conjunction
  corroborates the agreed 5:88 fix. 8:65/66/70/73 corroborate conditional “तो”.
- 9:1–35 fully read: 9:5 shares the actual object suffix; 9:8 uses the
  conditional word for “तो”; 9:16 shares the repeated negation across its list;
  9:17 shares the explicit possessive suffix. 9:20/30 relative resumption and
  9:29's joined “उनमें” split corroborate earlier corrections. 9:32's refusal
  plus exception is intentionally rendered “पूरी करके ही रहेगा”, with notes.
- 9:36–65 fully read: twelve is a legitimate Arabic number group; 9:37's
  “और बढ़ोतरी” is lexical increase, not a supplied conjunction. 9:42/46/57
  retain “तो” on result verbs with actual lam; 9:50's second, emphatic “तो”
  stays on قد. 9:58's “तो उसी वक्त” properly belongs to sudden-reaction إذا.
  9:62's waw connector may contextually render “तो” and is jointly retained.
  9:44 explains the permission-to-stay-behind construction; 9:60's categories
  and coordinated links, and 9:61's ear/listening idiom, remain coherent.
- 9:66–92 fully read: 9:66/74/76/86 already place conditional “तो” correctly.
  9:67 explains divine forgetting as abandoning to consequences; 9:71 shares
  the plural subject across coordinated verbs; 9:72 repeats the promise verb
  on the same actual source. 9:77 preserves relative/suffix sharing; 9:79's
  limited means and exception remain separate. 9:83 repeats correct second
  person and negation owners; 9:84 has an explicit joined-pronoun/preposition
  explanation; 9:90's subject pronoun in “वे बैठे रहे” remains defensible
  contextual verb wording rather than a confirmed defect. 9:91/92 relative,
  pronoun and preposition spans remain separated except the proposed “तो”.

This is not a final signoff. Coverage and changes will be updated as reading
continues; no device-level touch test is claimed by this source review.

## Pass 2 status

The lead regenerated the first agreed correction batch before this reread.
Assigned order: para 7 (5:82–6:110), para 6 (4:148–5:81), then para 5
(4:24–147). These are manual source readings, not automated semantic checks.

Completed so far:

- 5:82–120: all expanded Arabic tokens, literal/context cards, word notes,
  groups, Hindi primary/shared spans, complete Hindi and teacher summaries.
  All authoritative vault clause notes/connectors/Hindi for this range were
  read separately. A truncated 5:103–105 display was fully redisplayed before
  those verses were counted.
- 6:1–110: all expanded body/card/span fields and all authoritative vault
  clause notes/connectors/Hindi have now been read. A truncated vault display
  of 6:51–75 was redisplayed in smaller chunks before it was counted.
- Para 7 is complete for this pass: all 149 ayahs in 5:82–6:110, including
  their supplemental clause notes. Para 6 and para 5 are still pending.
- Common Bismillah mapping used before surahs 5 and 6: all four Arabic words,
  links, card fields, notes, Hindi spans, shared “जो”/“है”, neutral punctuation.
- Targeted regenerated 8:2, 8:47, 7:100, 7:149, 7:150, 7:155 and 7:165 were
  fully reread in response to the lead's independent questions; this does
  not count as a full para 9 reread.

New candidates sent to the lead for independent adjudication, not yet edits:

| Verse | Observation | Classification |
| --- | --- | --- |
| 5:83 | “तो” is bundled with bare ترى rather than its preceding وإذا. | Primary ownership precision, same conditional convention as batch 1. |
| 5:89 | “पास” is bundled with فمن rather than availability expressed by يجد. | Contextual ownership precision; adjudication required. |
| 5:95 | Resumed “वह” is bundled with recompense noun فجزاء instead of relative ومن. | Primary ownership precision candidate. |
| 5:104 | “तो” is bundled with bare قالوا rather than وإذا. | Primary ownership precision. |
| 5:111 | “तो” is bundled with bare قالوا while وإذ occurs in the preceding authored clause. | Conditional/time-response precision; may require authored clause merge. |
| 5:88, 5:96, 5:104 | Relative “जिस”, “जिसके”, “जिस राह” lack shared ownership by explicit suffixes in به, إليه, عليه respectively, despite the latter cards' explanations. | Reverse-owner precision; compare correct 5:117 shared जिसका. |
| 5:82 | Final coordinated object case “को” is only on the later object. | Optional coordination granularity, not a mistranslation. |
| 5:94 | Shared “तुम्हारे”/“की” could cover both coordinated noun suffixes; min alias on lexical “शिकार” may be broader than necessary. | Optional reverse granularity, not declared an error. |
| 5:97 | “को” is on noun شيء while ب in بكل supplies the relation. | Borderline case/preposition precision, not declared an error. |
| 5:114 | Final “के लिए” is primary وآخرنا/shared لأولنا although explicit li is in لأولنا. | Jointly retained as a valid coordinated shared construction. |
| 6:20 | “जिन्हें” lacks shared ownership by the explicit object suffix in آتيناهم. | Explicit object-suffix reverse-owner candidate. |
| 6:22 | “सबको” lacks shared ownership by the explicit object suffix in نحشرهم. | Object-suffix precision candidate; primary on جميعا is valid. |
| 6:36 | “मरे हुए लोगों को” lacks a reverse alias for the resumed object in يبعثهم. | Optional noun-resumption alias, not a wrong primary target. |
| 6:39 | Each “जिसे” lacks its distinct explicit object suffix: يضلله and يجعله. | Two explicit pronoun reverse-owner candidates; split second conjunction first. |
| 6:42 | Final “में” is on والضراء although explicit bi is in بالبأساء. | Revised after joint comparison with correct 7:94: retain primary on the final coordinated noun, add shared bi-owner بالبأساء. |
| 6:47 | “तो क्या” is bundled on هل although conditional إن precedes it. | Primary conditional precision: तो→إن, क्या→هل. |
| 6:57, 6:58 | “जिस सज़ा”/“जिस चीज़” have no reverse sharing by به, whose card explicitly says उसके लिए. | Split only “जिस” and share the actual suffix, retaining noun on ما. |
| 6:76 | “तो कहा” is on bare قال (w12) instead of time relation فلما (w10). | Primary conditional/time-response precision. |
| 6:77 | Both “तो कहा” spans are on bare قال (w5/w10), rather than respective فلما (w1/w8). | Two primary time-response precision candidates; later lam-result retained. |
| 6:78 | Both “तो कहा” spans are on bare قال (w5/w12), rather than respective فلما (w1/w10). | Two primary time-response precision candidates; emphatic यह तो retained. |
| 6:82 | “उन्हीं” on أولئك lacks shared ownership by the explicit pronoun in لهم. | Explicit pronoun reverse-owner candidate. |
| 6:89 | “जिन्हें” in the relative span lacks shared ownership by explicit هم in آتيناهم. | Split relative span, share only pronoun; neighboring 6:90 bare هدى does not receive this alias. |
| 6:109 | “निशानी आ जाए” is wholly on جاءت while preceding أنها supplies the actual feminine pronoun but owns only “कि”. | Primary pronoun precision candidate: निशानी→أنها, आ जाए→جاءت. |
| 6:110 | “उनके” modifies both hearts and sights, with explicit هم suffixes on both Arabic nouns. | Shared pronoun candidate; coordinated final को is optional case precision. |
| 7:100 | Root found “तो उन्हें” on bare أصبناهم rather than preceding لو. | Independently confirmed by full current-row reread; missed in my pass 1, new root pass 2 finding. |
| 7:149 | Root found “तो बोले” on bare قالوا rather than preceding-clause ولما. | Independently confirmed; may require authored clause merge; later لنكوننّ result retained. |
| 7:150 | Root found word card “क्या तुम से पहले ही जल्दी कर बैठे” can misleadingly read as “तुमसे पहले”. | Independently confirmed card polish: literal क्या तुमने जल्दी की; context क्या तुम … से पहले ही जल्दी कर बैठे. Primary spans already correct. |
| 7:155 | Root found c3 “तो इन्हें” on bare أهلكتهم rather than لو. | Independently confirmed conditional primary precision; c2 فلما response and emphatic तो बस remain correct. |
| 7:165 | Root found “तो हमने” on bare أنجينا rather than فلما. | Independently confirmed conditional primary precision. |

Targeted reread decisions:

- 8:2's corrected primary spans are right. Its newly written base card
  “उनका बढ़ाती हैं” is ungrammatical; agreed with the lead to use
  “उनमें बढ़ोतरी करती हैं”, context “उनका … बढ़ जाता है”, and a naturally
  worded explanatory note. This is polish to a first-batch card, not another
  ownership issue.
- 8:47's second generic “लोगों को” stays with ويصدون: it supplies the object
  of the Hindi verb “रोकना”. The preceding الناس explicitly names the audience
  for showing off; identical Hindi spelling does not prove an identical
  referent. Both reviewers independently agreed to retain this mapping.
- 5:106's supplied conditional “तो” is already neutral, hence no wrong Arabic
  highlight is asserted. 5:110's actual fa connectors remain on their words;
  5:112/117 conditional relations and 5:115 repeated punishment relation are
  correctly scoped. 5:118's neutral supplied conjunction was verified.
- 6:7/8/9/28/35/58/63 keep result “तो” on actual lam-bearing result words;
  6:15/25/40/46/70 have neutral supplied connectors and were not called wrong
  highlights. 6:14 retains the agreed joint negative emphasis. Corrected
  6:31/45/67/71/74/104/108 ownership and all associated cards were fully
  verified. In 6:104 both repeated देखेगा spans now use the same actual verb.
- 6:79/87 share actual repeated subjects and possessives correctly; 6:91
  shares the relative pronoun with its explicit به suffix. 6:99 retains
  legitimate repeated उगाए/निकाले ownership. 6:88 and 6:109's first result
  retain actual lam; 6:99/107/109's supplied neutral connectors do not create
  wrong Arabic highlights.
- 6:26 supplies a generic object for its transitive Hindi verb, corroborating
  the retained 8:47 decision. 6:46 properly shares coordinated possessive and
  faculty wording; 6:71 keeps both benefit/harm verbs on shared auxiliary
  wording. These conventions were distinguished from wrong primary targets.

### Pass 2 checkpoint: para 6 complete

Para 6 is now fully reread: 4:148–176 and 5:1–81, all 110 ayahs.
Every expanded Arabic token, literal/context card, word note, group, Hindi
primary/shared span, full Hindi and teacher summary was read in order.
Every authoritative vault clause note/connector/clause Hindi was separately
read. A truncated 5:67–69 output was redisplayed in full before being counted.
Para 7 was already complete; para 5 (4:24–147) is next and is not yet claimed.

Additional candidates sent to the lead, pending independent adjudication:

| Verse | Observation | Classification |
| --- | --- | --- |
| 5:14 | “उनसे” is primary وَمِنَ/shared ٱلَّذِينَ; “उन” comes from the relative, while “से” comes from min. | Primary precision: split without inserting a space inside उनसे. |
| 5:41 c2 | “उनमें से” is wholly on مِنَ while ٱلَّذِينَ owns “जो”. | Primary precision: उन→relative, में से→min, preserving joined spelling. |
| 5:58 | “तो वे उसे” is on bare ٱتَّخَذُوهَا rather than preceding وَإِذَا. | Conditional primary precision: move only तो. |
| 5:61 | “तो कहते हैं” is on bare قَالُوا rather than preceding وَإِذَا. | Conditional primary precision; emphatic सच तो यह है on وَقَد stays. |
| 5:33 | “उनका” is owned by अَيْدِيهِمْ only although coordinated وَأَرْجُلُهُمْ has the same explicit possessive suffix. | Explicit suffix reverse-owner precision; hand/foot primaries stay separate. |
| 5:41 c6 | “जिसे” lacks a shared owner for explicit hu in فِتْنَتَهُ. | Split और/जिसे, share only pronoun; no asserted primary error. |
| 5:52 | “जिनके” lacks shared ownership by explicit hum in قُلُوبِهِمْ. | Explicit possessive reverse-owner precision. |
| 5:60 | “जिन्हें” lacks shared ownership by explicit hu in لَعَنَهُ. | Split उनका/जिन्हें, share only relative pronoun. |
| 5:48 | The new fi note calls ma “पिछले मा” even though ma follows fi in Arabic. | Note clarity: remove ambiguous पिछले; actual primary fix is correct. |
| 5:81 | New context card “उन्हें अपने बनाते” joins discontinuous pieces around साथी. | Card polish: उन्हें अपने … बनाते; primary correction verified. |

Root's additional pass 2 candidates independently checked against full actual
expanded rows, not accepted on message text alone:

| Verse | Independent decision |
| --- | --- |
| 6:111 | Confirm तब भी→وَلَوْ, वे stays on كَانُوا. The li in لِيُؤْمِنُوا belongs to the negative construction, not a conditional result lam. |
| 6:124 | Confirm तो→وَإِذَا, कहते हैं stays on bare قَالُوا. |
| 6:136 | Confirm उन→مِمَّا and में से→مِنَ with shared मِمَّا; both min relations remain represented. |
| 7:53 | Confirm उस→ٱلَّذِى and से अलग→غَيْرَ, preserving the spelling उससे. |

The targeted cards and full clause Hindi/spans for 6:116 and 6:148 were also
read. Their primary mappings are correct, but “वे के पीछे चलते हैं” and
“तुम के पीछे चलते हो” should visibly mark the omitted object using ellipses.
These are card readability changes only.

During the completed para 6 reread, all first-batch changes were verified,
including 4:152's individual words, supplied neutral conjunctions, 4:171,
5:25/33/48/53/54/77/81. The 4:157/159/162 contextual cards remain defensible
because their literal forms and explicit notes distinguish whole-phrase
context from actual primary ownership. Deliberate phrase/name groups were
retained; 5:73's real result lam keeps its तो. No extra defect was asserted
merely for a generic Hindi object, a supplied descriptive relative, or a
coordinated case whose primary/shared construction is already legitimate.

No pass 2 source corrections were made by this reviewer. This remains a
progress ledger, not a final signoff; para 7 and para 6 are complete and para 5
follows.

### Pass 2 checkpoint: para 5 complete

All 124 ayahs in 4:24–147 have now been read manually in sequence. Coverage
includes every expanded Arabic token, base meaning and scope, context card,
word note, group, Hindi primary/shared span, complete Hindi and teacher
summary. All authoritative vault clause notes, connectors and clause Hindi
were separately read. The first attempted 4:101–102 display was truncated;
both ayahs were redisplayed separately and fully read before counting them.
No source-reading script or automated semantic approval substituted for this
reading.

My assigned pass 2 coverage is now complete: para 7 (149 ayahs), para 6
(110 ayahs), and para 5 (124 ayahs). The lead is independently reading all of
para 5 as well. Corrections and their subsequent full-row reread are still
pending, so this is not final signoff.

Para 5 findings sent to the lead and independently adjudicated against actual
source:

| Verse | Finding and proposed ownership | Classification / decision |
| --- | --- | --- |
| 4:24 | “जिस” on فما lacks the explicit pronoun in به w24 as a reverse owner. | Explicit suffix completeness, accepted. |
| 4:31 | “जिन” on ما lacks the explicit pronoun in عنه w6; group g7_8 still says “तो हम मिटा देंगे” although तो already belongs to إن. | Reverse completeness plus group-card polish, accepted. |
| 4:32 | Split “जिस नेमत” to share only जिस with به w6. | Explicit suffix completeness, accepted. |
| 4:34 c2 | “उस चीज़ की” is bundled with حافظات w17 although chosen Hindi resumes the relative بما w19. Move the relative fragment to w19, retain the protection action on w17. | Primary precision, accepted. |
| 4:34 c3 | “जिन औरतों की” on واللاتي needs the explicit possessive in نشوزهن w24; do not alias the conjunction और. | Explicit possessive completeness, accepted. |
| 4:38 | “जिसका” already has both relative ومن w12 and له w15, but primary is the latter. | Swap primary/shared to relative-first convention; consistency, not a previously wrong pair of owners. Accepted. |
| 4:48, 4:116 | “यह माफ़” is wholly on يغفر w4, while أن w5 introduces the nominalized statement. Move only यह to w5; माफ़ remains w4. | Primary precision, accepted. |
| 4:56 | “उनकी” in “हम उनकी जगह” refers to the skins, represented by feminine हा in غيرها w13; بدلناهم w11 has masculine plural हम referring to people. Move उनकी to w13, retain replacement action on w11. | Referent precision, accepted. |
| 4:66 | “उस” on ما lacks the explicit pronoun in به w22 as a reverse owner. | Explicit suffix completeness, accepted. |
| 4:69 | First जिन already has both الذين w7 and عليهم w10: make relative primary. Second जिनमें is wholly on من w11: split जिन→w7 / में→w11 without adding a space. | First is primary consistency; second is relative/preposition precision. Accepted. |
| 4:77 | “जिन” already has both الذين w4 and لهم w6: make relative primary, retain suffix shared. | Primary consistency, not a missing owner. Accepted. |
| 4:90 | Second “जो” is bundled with جاءوكم w10 but continues the alternative branch under الذين w2. | Relative primary precision; merge authored clauses if needed. Accepted. |
| 4:92 c2 | “वह एक” is on liberation noun فتحرير w13. वह resumes ومن w9; एक qualifies رقبة w14. | Primary precision, accepted. |
| 4:92 c3/c4 | “एक” in तो एक / और एक is on liberation nouns; it qualifies respective رقبة w32/w46. | Primary precision, accepted; conjunctions stay on their actual source words. |
| 4:121 | “ऐसे लोगों” on أولئك lacks a reverse alias for explicit هم in مأواهم w2. | Explicit suffix completeness, accepted. |
| 4:123 | Second उम्मीदों पर on أماني w4 lacks the governing bi in بأمانيكم w2 on its final पर. | Coordinated case completeness; retain primary w4, share only पर with w2. Accepted. |
| 4:127 | Repeated “के बारे में” is bundled with والمستضعفين w25 although governing في w13 already supplies that relation for the coordinated objects. | Primary preposition precision, accepted; merge authored 8–24 and 25–31 clauses. |
| 4:136 | Three repeated belief-related पर spans lack governing bi w5; the descent-related पर belongs separately to على w10. | Share w5 only on the three coordinated पर fragments, retain noun primaries. Accepted. |
| 4:136 | Final coordinated को is on واليوم w23 alone. | Keep primary w23, add shared w19/20/21/22 on this narrow case fragment, as jointly agreed. Coordination completeness, not a wrong primary. |
| 4:140 | “यह उतार” is wholly on نزل w2, while أن w6 introduces the nominalized statement. | यह→w6, उतार→w2; primary precision accepted. |
| 4:140 | Final coordinated को is on والكافرين w30 alone. | Share only को with المنافقين w29; coordinated object-case completeness, accepted. |

Important retained decisions from the actual para 5 reading:

- 4:25's supplied marriage action remains legitimate contextual wording with
  an explicit explanatory note. The lead separately read it and agreed.
- Generic objects such as “यह कहो” without an explicit following nominalizer
  were not reassigned just because similar Hindi appeared elsewhere.
- 4:75's generic list जिनमें was not forced onto a later relative word;
  unlike 4:69 there is no preceding relative source for that fragment.
- 4:113's actual result lam, 4:119's repeated first-person/emphasis sharing,
  4:135's coordinated खिलाफ़ and possessive case, and 4:141's two separate
  conditional responses were read and retained.
- 4:101/102/103/104/105/107/108/130/133/134/137/142/143/144/145/146/147
  retain their legitimate phrase groups, explicit or supplied connectors,
  correctly scoped negative constructions and explained contextual cards.
  No new defect was asserted in 4:141–147.

Additional independent adjudications completed during this reading:

- 5:41 final जिनके: primary الذين w52, shared explicit possessive قلوبهم
  w58; दिलों को remains w58.
- 5:48 final जिनमें: जिन primary بما w48, shared فيه w50; में primary
  w50, with the joined spelling preserved.
- 6:109's currently neutral तब भी can use the conditional owner إذا w18.
  This is link completeness, not an incorrect previous Arabic primary.
  The note should distinguish concessive भी from the literal meaning of إذا.
- The lead retained 5:94's min across the full partitive “कुछ शिकार” and
  5:97's ordinary Hindi object case को. These were discussed candidates,
  not confirmed semantic errors. 5:94's explicit possessive/case sharing was
  accepted separately.

Production/source corrections remain solely with the lead. This reviewer
will reread the corrected full ayahs and assist with independently derived
native interaction expectations after the regenerated snapshot is ready.

### Corrected-row reread after the second fix round: complete

I manually reread all 69 changed ayahs in the second correction round. Each
row was read in full, including Arabic, literal scope and meaning, contextual
card and word note, groups, every Hindi primary/shared span, complete Hindi,
and summary. I separately reread every authoritative clause note and connector
for those rows. The exact coverage is:

- Surah 4: 24, 31, 32, 34, 38, 48, 56, 66, 69, 77, 90, 92, 116, 121, 123,
  127, 136, 140.
- Surah 5: 14, 33, 41, 48, 52, 58, 60, 61, 81, 82, 83, 88, 89, 94, 95,
  96, 101, 104, 111.
- Surah 6: 20, 22, 36, 39, 42, 47, 57, 58, 76, 77, 78, 82, 89, 109, 110,
  111, 116, 124, 136, 148.
- Surah 7: 53, 100, 149, 150, 155, 165, 185.
- Surah 8: 2, 29.
- Surah 9: 39, 50, 58.

The first combined attempt to display 5:89/94 was truncated and counted as
unread. Both were redisplayed and fully read. The corrected clause merges
in 4:90/127, 5:111, 7:149/185 preserve the Hindi while allowing the actual
cross-clause source words to own their repeated fragments. The joined
spellings in 4:69, 5:41/48, 6:136, and 7:53 retain their original spaces.
Real result lam and sudden-response constructions remain deliberately distinct
from a bare verb following a condition.

This reread produced one further relative-chain precision improvement at
5:60 and two small card/note wording improvements. The lead independently
read the candidates and applied them:

| Verse | Final decision | Classification |
| --- | --- | --- |
| 5:60 | In जिनसे and जिनमें, जिन now belongs primarily to मَن w10 and shares the explicit pronouns in w14/w16; से and में से कुछ को stay on those prepositions. जिन्होंने also returns to w10, while और and पूजा की remain on وَعَبَدَ w19. | Relative-chain primary precision, not a change to the sentence meaning. |
| 5:48 w38 | The note now refers to the given चीज़ rather than introducing the material noun सामान. | Note precision only. |
| 4:34 w19 | Literal base is उससे जो / जिसके ज़रिए; the chosen contextual Hindi remains उस चीज़ की … जिसकी. | Literal/context distinction. |
| 4:48 w18 | Context visibly marks the omitted object: उसने झूठ गढ़कर … किया. | Card readability only. |

After regeneration I reread the complete final 5:60 row, all its cards and
spans, and the final changed cards in 4:34/48 and 5:48. These match the agreed
decisions. The source clause notes for 5:60 remain the same three already
reread notes. No unresolved primary mapping defect remains from my manual
review. Native regression expectations and checks follow separately; they
are not counted as manual reading or physical-device taps.
