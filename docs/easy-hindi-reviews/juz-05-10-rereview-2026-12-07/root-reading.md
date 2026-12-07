# Current review — primary reader

Baseline: `7dc155ee3f7242a249a6b25819f141a18d776b7a`.
Date: 7 December 2026, Asia/Kolkata.

This is an in-progress reading log, not a completion claim. Prior review
reports are background only. Standard `jq` displays the minified source in
bounded ordered batches; no automatic semantic reading or approval is used.
Every displayed Arabic token, base/context card, note, Hindi span and owner
is read by the reviewer. Truncated batches are reopened before coverage counts.

## Pass 1

- 4:148–4:176: complete Hindi paragraphs/summaries, all Arabic words,
  base/context cards and word notes, and Hindi primary/shared owners read.
  Truncated 4:160–161 output was reopened in 4:160–167; 4:170 was reopened.
  The first view used an incorrect shared-alias field name in 4:148–159;
  a dedicated subsequent view of every Hindi span and its actual
  `sharedLinkIds` completed this part of the reading.
- 5:1–5:120: all the same fields read, in consecutive bounded batches.
  Truncated 5:3–5, 5:12 and 5:16 were reopened in full before counting them.
  A 5:59–63 call whose output was unavailable at compaction was repeated.
- The four opening words before 5:1 and 6:1 were read against the common
  Bismillah Arabic text and the full `fatiha-hindi.json` verse-1 mapping,
  including its shared `जो` and `है` fragments and neutral punctuation.
- 6:1–6:110: all the same fields read, in consecutive bounded batches.
- Clause-level Hindi, connectors and notes (distinct from the word notes
  above) were then read from the source vault in order for the entire
  4:148–6:110 range. An unavailable 5:82–100 output was reopened in full.
- The primary reader's assigned first pass, paras 6–7, is complete:
  259 ayahs and the two four-word opening Bismillah mappings. This does
  not count as a second full reading. The independent reader is covering
  paras 8–10; a post-fix swap and para 5 are still outstanding.

## Findings and decisions

- **Accepted, awaiting implementation — 4:152, w7–w9.** The Hindi fragment
  `उनके बीच कोई` is linked to all three Arabic words. Its pieces have separate
  meanings: `उनके` → w9 مِنْهُمْ, `बीच` → w7 بَيْنَ, `कोई` → w8 أَحَدٍ.
  Preserve the paragraph, split the links, and give each word its own card.
  The independent reviewer confirmed this exact decomposition.
- **Retained after both reviewers checked — 4:157 w21; 4:159 w10; 4:162 w21.** Context
  cards repeat the neighboring noun although their literal base and note
  explain the construction. Hindi spans themselves are already separated.
  These are explanatory context cards, not incorrect Hindi tap owners.
- **Accepted, awaiting implementation — 4:171 c6.** Supplied `यही` is neutral;
  `बेहतर है` remains w33 خَيْرًا. Compare the already separated 4:170.
- **Accepted, awaiting implementation — 5:25 c3.** Split `इन`/`लोगों` → w12,
  `नाफ़रमान` → w13, `से` → w11; preserve the complete Hindi sentence.
- **Accepted, awaiting implementation — 5:33 c1.** `उनकी` resumes w3 الذين;
  `सज़ा` alone belongs to w2 جزاء.
- **Accepted, awaiting implementation — supplied Hindi conjunctions.** Neutral
  `और` before separate adjectives at 4:148 w14, 4:158 w8, 4:165 w15,
  4:170 w23, 5:38 w13, 5:54 w20/w37, 5:88 w6 and 5:95 w49.
  The adjectives and their Arabic words remain linked. Their context cards
  should not teach the supplied conjunction as part of the Arabic adjective.
- **Accepted, awaiting implementation — 5:48 c6.** Split `उस` → w39 ما,
  `में` → w38 في, without inserting a space inside `उसमें`.
- **Accepted, awaiting implementation — 5:53 c1.** `पक्की-पक्की` → w8 جهد;
  `कसमें` → w9 أيمانهم, preserving the existing shared owner w6 أقسموا.
  The relative/faith noun phrase at w2–3 was independently discussed and
  deliberately retained; neither reviewer found an incorrect member.
- **Accepted, awaiting implementation — 5:77 c2.** `सच` → w9 الحق;
  `से हटकर` → w8 غير, with individual base/context cards.
- **Accepted, awaiting implementation — 5:81 c1.** Split the negative clause:
  `तो` → w1 ولو, `उन्हें अपने`/`बनाते` → w10 اتخذوهم,
  `साथी` → w11 أولياء, `न` → w9 ما. Both reviewers agree that the negative,
  object and action have distinct Hindi fragments here.
- **Accepted, awaiting implementation — 5:93 c1.** `उन` → w3 الذين;
  `पर` → w2 على.
- **Accepted, awaiting implementation — 5:97 c2.** `उसे` → w17 ما with shared
  w20 وما, and `जानता है` → w16 يعلم; the verb has no object suffix.
- **Accepted by both readers — 5:101 w25; 5:118 w11.** Further supplied
  conjunctions before the adjective, analogous to the accepted cases above.
- **Accepted by both readers — 5:105 c3.** `तो` currently shares the span
  `तो जो` on w8 من; conditional `तो` belongs to w10 إذا, while `जो` stays w8.
- **Accepted by both readers — 5:107 c1.** `उनमें से` is wholly on w10 من;
  `उन` resumes the relative group w11–13 and `में से` belongs to w10.
- Necessary idiomatic groups (negation plus exception, infinitive particles,
  and `जो लोग ईमान लाए` rendered as `ईमान वाले`) are not automatically defects.
  A different reviewer suggesting a change is not sufficient reason to edit.

### Further first-pass findings (accepted by both readers, awaiting edits)

- **6:31:** `इस बात` → w15 ما; `पर` → w14 على.
- **6:45:** `उनकी` → w4 الذين; `क़ौम` → w3 القوم.
- **6:67:** `के लिए` → w1 لكل only; remove the noun w2 نبإ as an owner.
- **6:71:** `के आगे` → w38 لرب only, not the preceding verb w37 لنسلم.
- **6:74:** `से` → w4 لأبيه only, not the appositive name w5 آزر.
- **6:104:** the second `देखेगा` also belongs to w7 أبصر; w8 فلنفسه
  owns `अपने भले के लिए`. Its existing note explicitly describes this.
- **6:108:** `के लिए` → w15 لكل only; w16 أمة owns `क़ौम`.
- **6:14, retained:** `हरगिज़ न` is a joint emphatic negative construction;
  the negative particle is a legitimate primary owner. No forced reassignment
  of the negative phrase to an affirmative verb is justified.

### Root adjudication of the independent reader's candidates

The full bodies/cards/word notes/owners of the following candidate ayahs
were actually read by the primary reader; these spot checks do not replace
the planned continuous second pass through paras 8–10.

- **7:132:** accept `इस्तेमाल करो` → w8 بها, with an instrumental-rendering
  note. w7 لتسحرنا already owns `हम पर जादू करने के लिए`.
- **7:148:** accept `उनकी` → w3 موسى; `क़ौम ने` → w2 قوم.
- **7:162:** accept `उसकी` → w7 الذي; `जगह`/`कह दी` → w1 فبدل.
- **7:166:** `जिस` keeps primary w4 and shared w6, drops w3;
  `से` keeps primary w6 and shared w3, drops w4. Existing notes distinguish
  the relative/pronoun from the preposition, contrary to the overbroad aliases.
- **7:168:** accept `उतने` → w9 ذلك; the rest of the comparative explanation
  stays w8 دون. Explain the demonstrative degree in the card.
- **7:185:** accept repeated `पर` → w3 في; `और इस`/`कि` stay w12 وأن.
- **8:6:** accept `उस` → w3 الحق and `के बारे में` → w2 في; preserve the
  exact joined spelling `उसके` without adding a space or duplicating `के`.
- **8:2, 8:19, 8:29:** accept conditional `तो` on the corresponding
  condition words w9, w11 and w4. The rest remains on the original verbs.
  These are ownership refinements, not rewritten Hindi translations.
- **6:138:** both readers accepted `झूठ` → w26 يفترون; `उस`/`का`/`जो`
  remain w24 بما. The nominalizer card must not teach झूठ as its own literal
  meaning. The full Hindi sentence stays unchanged.

## First implementation checkpoint

After the complete team first pass through paras 6–10, 46 source ayahs were
edited with 51 explicit, asserted Hindi span replacements and the associated
word cards/notes. No Hindi paragraph or teacher summary changed. The source
clauses 7:185 w1–11 and w12–18 were joined, preserving their text and notes,
because repeated `पर` belongs to w3 in both coordinated parts. The normal
refiner retains this dependency. No reader Java change has been made.

The additional adjudicated first-pass rows were 9:39, 9:47, 9:50, 9:58
(conditional `तो`), 9:79 (`उन्हीं पर` → w17 منهم) and 9:92 (`तो` → g4_5).
5:101 and 6:31 received the same explicitly inspected conditional split.
5:48's conditional `तो` was deliberately retained on w33 لَجَعَلَكُمْ:
the actual Arabic has a result-marking lam. 9:62's contextual waw connective
was retained too. None of these decisions was an automatic pattern replacement.

`python3 tools/build_easy_hindi.py` passed for 6,229 authored ayahs plus
the seven existing Fatiha ayahs and regenerated all changed runtime/exports.
This build establishes structural validity, not semantic reading or touch
verification. The writing utility is temporary and is not an audit reader.

## Pass 2 — primary reader, swapped assignment (in progress)

- Para 10: **8:41–75 complete** (every body field and every separate source
  clause Hindi/connector/note); **9:1–45 body complete**, with separate source
  clause notes complete through **9:35**. Continue at 9:46; 9:36 onward
  supplementary notes still outstanding.
- No output truncation in these second-pass body batches.
- **8:47, retained after both readers reread:** the second `लोगों को` is an
  implicit generic object of रोकना (w10), not an explicit resumption of the
  audience named by w9. Identical Hindi text does not establish identical
  Arabic ownership. Comparable implicit objects remain legitimate.
- 9:39's first-fix conditional owner is correct on the reread.
- Small self-detected wording polish remains in new conditional card notes;
  replace the awkward `यह शब्द … की क्रिया` template with a quoted meaning.
  8:2 w13's newly authored base `उनका बढ़ाती हैं` needs grammatical correction
  to `उनमें बढ़ोतरी करती हैं`, with context `उनका … बढ़ जाता है`.
- The independent reader's new para-7 candidates are awaiting actual root
  adjudication. Their suggestions are not automatically accepted.

### PASS 2 — para 10 complete

Manually reread all fields for 8:41–75 and 9:1–92, including every Arabic token, base/context word card, word note, Hindi primary/shared owner, full paragraph and summary. Separately read all source clause Hindi, connectors and notes for the same scope. The interrupted 9:46–50 output was reopened in full before counting it. The corrected conditional owners at 9:39/47/50/58/92 and the pronoun/verb split at 9:79 are correct. The conditional-card wording polish already logged remains pending. No additional mapping defect found in this para on this pass. Kept actual lām-bearing result verbs (e.g. 9:46/57/65/75), contextual waw at 9:62, and contextual implicit object at 8:47; did not move them by a blanket pattern. Continuing para 9 at 7:88.

### PASS 2 — para 9, 7:88–206 complete

All expanded fields and all source clause notes/connectors for 7:88–206 were read in bounded consecutive displays. Confirmed with the reviewer four additional conditional owners: 7:100 (तो from bare verb 12 to लो 10), 7:149 (तो from कालू 9 to वलम्मा 1, requiring a connected source clause), 7:155 (second conditional तो from अह्लक्तहुम 14 to लौ 12), and 7:165 (तो from अन्जैना 6 to फ़लम्मा 1). Existing lām-bearing result verbs, emphatic तो, and genuine waw conjunctions stay in place. 7:150 word 13 needs a clear literal card and an ellipsis in the separated contextual phrase, not a mapping change. Rereading the source note at 7:185 also caught a duplicate identical note introduced when I merged its clauses; remove that duplicate in the next edit round. First-round changes at 7:132/148/162/166/168/185 all reread correctly. Next para-9 body range is 8:1–40 and the opening Bismillah.

Native environment smoke verification: three existing production Android tests actually ran and passed (opening Bismillah/body identities, exact shared fragments with notes and reverse selection, malformed shared owner rejection). This is not yet the full revised-scope tap verification. Full content build also passed. These automated checks are separate from the manual semantic reading.

### PASS 2 — para 9 completed

Read 8:1–40, including every expanded Arabic token, literal/context card, teacher note, Hindi token, primary owner and shared owner; read all source clause Hindi, connectors and notes separately. Reopened the truncated 8:27–31 display before counting it. Reread all four opening Bismillah words and their shared asset mapping before 8:1. Together with 7:88–206 already recorded, para 9 is complete on the second root reading. No further primary defect found in 8:1–40; the previously recorded 8:2 card wording remains in the pending second correction round. 8:31 already separates the conditional तो from قالوا and retains emphatic قد and prefixed لقلنا. 8:34 correctly shares उन्हें with the explicit object suffix. Next: para 8, 6:111–165 followed by 7:1–87.

### PASS 2 — para 8, first surah section completed

Read all 55 ayahs 6:111–165 in order, every expanded body/card/note/Hindi primary/shared field, followed by all source clause Hindi/connectors/notes. Confirmed with the independent reviewer: 6:111 तब भी belongs to conditional ولو (w1), separate from वे/كانوا (w14); 6:124 तो belongs to وإذا (w1), separate from कहते हैं/قالوا (w4); 6:136 उन belongs to the मा inside مما (w3), while में से has primary من (w5) and shared مما (w3). Add ellipses to the discontinuous context cards 6:116 w12 and 6:148 w31. Rechecked prior 6:138, 6:145 and 6:165 pronoun/preposition repairs and the relative/object aliases in 6:114/118/119/121/125/135/143/144/164. They read correctly. Read the four Arabic Bismillah words and every common opening Hindi/card/note/owner before continuing into 7:1. Pending para 8 section: 7:1–87.

### PASS 2 — paras 10, 9 and 8 completed by root

Read 7:1–87 in order, every full Hindi paragraph, summary, Arabic word/card/teacher note and Hindi primary/shared token. Separately read every source clause Hindi, connector and note 7:1–87. Para 8 is now complete with 6:111–165 already recorded. The only further finding in this section is 7:53: split उससे अलग so उस belongs to relative الذي (w28) and से अलग to غير (w27), independently confirmed by the reviewer. Preserve the displayed spelling and spacing. Existing conditional links in 7:12/22/28/34/37/38/47/57/77/85, explicit fa/lam/emphatic links, supported phrase groups, and supplied neutral words read correctly. Root has completed the swapped second reading of all 428 ayahs in paras 10→9→8. Reviewer is completing paras 7→6→5. Second correction round and changed-row rereads remain pending; no completion claim for the whole task yet.

## Second implementation checkpoint

The reviewer completed every para-7 and para-6 body/card/note/owner and source clause note, then every para-5 ayah 4:24–147. Root reopened and adjudicated each proposed change against its actual source row. Retained the supplied marriage action at 4:25, the partitive phrase sharing at 5:94, ordinary Hindi object case at 5:97, and the coordinated postposition at 5:114. No automatic linguistic rule was used to change matching text.

The second writing round changed 69 ayahs using 75 explicitly specified, text-preserving span replacements plus associated card/gloss/note updates. This includes relative and pronoun ownership, genuine conditional-result markers, narrower explicit-pronoun reverse links, coordinated case sharing, and grammar in the first-round cards. Source clauses were joined at 4:90, 4:127, 5:111 and 7:149 to keep a real Arabic owner and its Hindi fragments in one supported clause. Removed the repeated merged note at 7:185. The complete Hindi paragraphs and teacher summaries remain unchanged.

The content build initially rejected four new notes containing the heavy vocabulary word तथा. Rephrased those notes in simple Hindi, polished four other new notes, and reran the unchanged validator successfully: 6,229 authored ayahs plus seven Fatiha ayahs. A later reread of 4:34 w19 led both readers to refine its literal base to उससे जो / जिसके ज़रिए, keeping the selected contextual reading and owners unchanged. These are explicitly tracked writing/validation operations, not a substitute for reading.

## Root independent complete reading of para 5, after round 2

4:24–45 are complete: every Arabic word, literal/context card, word note, Hindi primary/shared fragment, full paragraph and summary, followed by every source clause Hindi/connector/note for that same range. No output was truncated. Reread changed rows 4:24/31/32/34/38; their mappings are correct, including the 4:31 group gloss. The 4:34 literal-base polish above is the only additional finding so far. Continue at 4:46.

### Para 5 second independent reading completed

Continued consecutively through **4:46–147**, reading every full paragraph,
summary, Arabic token, literal/context card, word note, and Hindi primary/shared
owner. Separately read every authoritative source clause Hindi, connector and
note through 4:147. The context-truncated 4:103–106 display was reopened before
counting it; no truncated display counts as read. Together with 4:24–45 above,
all 124 para-5 ayahs have now been independently read by both readers.

No new primary mapping defect was found in this final continuous section.
The small contextual-card ellipsis at 4:48 w18 was agreed with the reviewer:
`उसने झूठ गढ़कर … किया` accurately shows the intervening noun. The literal
base refinement at 4:34 w19 was also reread after regeneration. Existing
conditional owners at 4:130/133/141/142/147, repeated question/negation
owners, coordinated case at 4:135/136/140, and phrase-level idioms remain
supported by the actual Arabic, rather than by a blanket text pattern.

### Final correction reread

The independent reader reread all 69 second-round changed ayahs with their
source notes, then the final refinements. Both readers accepted the additional
three explicitly inspected spans in 5:60: repeated `जिन`/`जिन्होंने` return to
relative مَن (w10), while `से` and `में से कुछ को` keep their preposition/pronoun
owners w14 and w16; the separate `और` remains on وَعَبَدَ (w19).
Root reread the whole regenerated 5:60, every card and owner, and every source
clause note after this third correction round. Root also reopened the final
cards at 4:34 w19, 4:48 w18, and 5:48 w38. They match the accepted decisions.

The manual content review now covers **811 ayahs in paras 5–10**, each in
two complete independent readings across the two readers. This includes
15,298 body Arabic words and the 16 opening Bismillah word occurrences in
paras 6–9. The first full team pass was paras 6–10; the swapped second pass
ran 10→5; root's extra complete para-5 reading supplied its independent
second reader. These are the actual passes, not a claim of five or ten
fixed loops. Changed rows received additional adjudication and rereads.

No unresolved content/alignment finding remains between the two readers.
Native regression verification and merge checks are still separate pending
gates at this checkpoint; semantic reading is not inferred from their results.
