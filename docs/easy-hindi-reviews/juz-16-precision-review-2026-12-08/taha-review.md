# Taha: reconciliation of both Para16 reviews

The accepted main publication `ae1e0f0353ec198cfe7c187e5ac1bcc74e98a217` and the independently prepared precision publication `2abfa1a772c07800f036829daa195a827e11058e` were compared at source and actual compiled runtime level. The accepted main Taha source is identical to the previously compared PR151 source at `f702631177611597ce07e7cbb35ab86387baa2f9`; no later Taha source changes were missed.

The final source contains all 135 ayahs and 1,335 Arabic body words. **98 source rows differ from accepted main**; every one was reread in full against the Arabic words, complete Hindi paragraph, meanings, ownership and clause explanations. The remaining 37 retain accepted-main source rows. Affected rows were reread again after the narrow pronoun/card/note corrections, including all 19 compiled word cards and 3 clauses of 20:53 and the seven final follow-up rows. This is not a claim of another complete independent reading of all 135 ayahs.

The final source SHA-256 is `f95ee98c72982982657edfb14f0c1b16683d901b06f0b461c1311c3467a194a5`. The [Taha case bundle](taha-cases.json) pins all 135 canonical row identities; the source-review receipt separately identifies the 98 newly reread rows. Canonical Arabic was not edited.

## What the reconciliation preserves and corrects

- All 41 useful accepted-main-only cards are retained, including verbal subjects, dual addressees, noun/verb distinctions, idiom explanations and contextual references. Their actual compiled predecessors were compared; absence of an explicit source override was not treated as proof of a missing meaning.
- The seven remaining paired Arabic selections are split:20:22 words 7–8;20:40 words 14–15;20:71 words 16–17;20:84 words 4–5;20:85 words 6–7;20:104 words 7–8;20:110 words 3–4. Each Arabic word retains its own target; genuine Hindi grammar can be narrowly shared without selecting an unrelated Arabic neighbour.
- The dual noun in20:47 owns **दोनों**. The preposition and demonstrative in20:128 own **में** and **इस** separately. Existing precise ownership in20:87,90,115 and134 is retained.
- In20:45, both Arabic complementizers share the written **कि**. The second no longer claims **जाए**. In20:36,47,48,80 and85, completed-action cards match their actual auxiliary or completed-action targets.
- Eight additional adjacent explicit/embedded pronoun pairs share only their Hindi pronoun:20:13 **मैंने**,20:45 **हमें**,20:58 **हम**,20:73 **हम**,20:85 **हमने**,20:94 **मुझे**,20:119 **तुम**,20:134 **हम**. Nearby emphasis, conjunctions, negation and predicates remain separately owned.
- The20:58 **हम** card now identifies Pharaoh and his side. A narrow audit of all Taha we-family cards found the other generic majesty notes only at20:104 and20:132, where Allah is the speaker.20:134's **हमारे रब** note correctly belongs to the quoted hypothetical plea.
- 20:40 **فُتُونًا** teaches the emphatic verbal noun **ख़ूब आज़माना** rather than a plural noun.20:67 **نَفْسِهِ** keeps the self/mind referent while excluding **में**, which belongs to the preceding **فِي**.
- Detailed main clause notes are preserved. The previous explicit links20:33→34,20:53→52 and20:106→107, and the connected instruction in20:44, are also retained. Notes quoting earlier wording were aligned with the final paragraphs.
- The final independent cross-read corrected the 20:73 **जादू** note so it no longer teaches the separate **भी** as part of that noun. The 20:134 following verb now has a complete base and an explicit gap for the separate **तेरी आयतों** object.
- A follow-up of the confirmed shared-pronoun issue covers 20:40, 20:80, 20:97, 20:113 and 20:132. Only the appropriate **हमने**, **हम**, **उसे** or **वे** is shared. In 20:80, the three actions form one explicit `keepTogether` clause, words 1–14, so their common subject remains available without also sharing the first action’s **तुम्हें**. The 20:113 तक़वा explanation is retained while the card now includes its plural subject.
- The final bounded pronoun screen also restores **वह** to both feared actions in 20:45 and the quoted people’s second **हम** to both condition verbs in 20:134. The earlier divine **हम**, **ताकि**, and existing **होने** boundaries remain distinct.
- Continuous quotation punctuation is retained. The message in20:47–48 is an inner quotation inside the divine speech in20:46–48; both levels now have separate quotation fixtures.

There are **32 changed full paragraphs versus accepted main: 12 wording changes and 20 punctuation-only changes**. Additional emphasis wording is distinguished from necessary ownership fixes; acceptable alternate synonyms were not presented as objective errors. No new paragraph wording was added by the final pronoun-sharing or card repairs. The repository’s one-row-per-line source format is preserved.

## Independent expectations and lineage

The final bundle contains **164 literal, 173 reverse-owner, 153 card/note and 34 clause cases**: 524 expectations. The seven quotation cases preserve all six accepted-main ranges and add the enclosing20:46–48 range.

Every applicable case from both predecessor reviews has an explicit lineage entry: **286 precision cases,157 accepted-main Taha cases and6 accepted-main quotation cases**. Unchanged cases map to themselves. Replaced expectations map to an existing final case and include a linguistic reason. No original case is silently omitted. Changes include the expanded purpose wording, the separate active/passive message verbs in20:38, the connected question in20:92–93, exact possessive/case ownership, and deterministic primary ownership for genuinely shared **बस**.

The new expectations were authored from the Arabic/Hindi reasoning and checked afterward against the implementation. All 524 match the exact production compilation of the frozen source: complete lexical selection coverage, primary reverse owner, exact card base/context/note, and clause ranges/notes. The final read-only comparison passed: all 135 persisted Taha runtime rows exactly match the canonical production compilation of their frozen source rows. All seven quotation ranges were also checked for their opening, closing and single matching quote pair at the appropriate level. These read-only checks are distinct from the required final native API 35 suite.

## Newly reread source rows

20:1, 20:3, 20:7, 20:8, 20:10, 20:11, 20:12, 20:13, 20:14, 20:15, 20:16, 20:17, 20:18, 20:21, 20:22, 20:23, 20:24, 20:25, 20:26, 20:27, 20:28, 20:29, 20:30, 20:31, 20:32, 20:33, 20:34, 20:35, 20:36, 20:37, 20:38, 20:39, 20:40, 20:41, 20:42, 20:43, 20:44, 20:45, 20:46, 20:47, 20:48, 20:50, 20:53, 20:55, 20:56, 20:57, 20:58, 20:59, 20:60, 20:63, 20:64, 20:65, 20:67, 20:68, 20:69, 20:70, 20:71, 20:72, 20:73, 20:77, 20:80, 20:81, 20:83, 20:84, 20:85, 20:86, 20:87, 20:88, 20:90, 20:92, 20:93, 20:94, 20:96, 20:97, 20:98, 20:100, 20:101, 20:103, 20:104, 20:105, 20:106, 20:107, 20:108, 20:110, 20:111, 20:113, 20:114, 20:115, 20:117, 20:118, 20:119, 20:120, 20:121, 20:123, 20:124, 20:128, 20:132, 20:134.

## Limits and remaining integration gate

The source reconciliation and fixture validation are complete. The coordinating agent owns the complete Android API 35 simulation at 360/510 px, Hindi/history/core checks, Android packaging and lint, publication and merge. This reading does not substitute for those final gates, a booted emulator or physical-device test, or an independent human scholarly review.
