# Independent final review of root's Para 5 changes

Date: 2026-12-09. Comparison baseline: `5d376b0c7badfb3937517aa85a1144480b0c1f09`.

This final review reads the **actual source delta against the baseline**, not merely the earlier proposed replacement file. Scope is the 15 changed source rows in **4:106–4:147**: 4:108, 4:123, 4:125, 4:127, 4:128, 4:129, 4:131, 4:133, 4:134, 4:135, 4:136, 4:140, 4:142, 4:144 and 4:147. It also reads their changed word cards in the current generated export and verifies the actual built runtime rows.

This report supersedes the earlier proposal review. In particular, existing conditional `तो`, shared case markers and already-shared subjects are **not counted as new repairs**.

## Reviewed snapshot

| Artifact | SHA-256 |
|---|---|
| Final root-range changed rows, extracted in source order to `/tmp/para5-final-root-delta.json` | `0ea08df983df842ca59e77dfb068d5a8e1c7f44f2d7d875ff65ebc8becc99610` |
| `source-vault/easy-hindi/surah-004.json` | `4190a595e1db3f51d72398d61c3515c4a5afc80a7c42b25347598613fbcc47ea` |
| `data/easy-hindi/004.json` | `c1978f166a0e5343d4f304fc85e3517f5e5e4cfd9d7a55130b7cdfc9f34d3487` |
| `app/src/main/assets/easy-hindi/004.json` | `f6f9686f0022a9b7ce569d1ab2c0327cb7234c59abfde62b459848cf2d2442fc` |

The whole-surah hashes identify the files read; this independent final check is confined to the root-range changes listed above.

Final snapshot refresh: after the card-parity normalization, the only changes within these 15 rows since the preceding independent snapshot are `contextMeaning` at **4:108 w5** (`वे … छिपते` → `वे छिपते`) and **4:127 w33** (`तुम … करो` → `तुम करो`). Both now exactly equal their existing runtime gloss. Main Hindi, clause text, summaries, semantic notes and all tap owners are unchanged by this refresh; the whole runtime file is byte-identical. The 15-row validation and exact generated-output comparisons below were repeated successfully against these refreshed bytes.

## Verdict

**No blocking semantic, span-ownership or generated-card regression found in the final root-range changes.** The changes to explicit written subjects share only the pronoun; each verb's own action, adjacent objects and separate negatives remain independently owned. The current generated cards contain the expected final notes, so no source-note override has silently discarded them.

## Actual changes versus retained baseline

| Ayah | Actual change in this task | Baseline behavior retained / independent assessment |
|---|---|---|
| **4:108** | Add w5 as a shared owner of the written `वे` owned by w1; update w5's base/context meaning and note. | Main Hindi unchanged. The two छिपना predicates and the separate `नहीं` are still distinct. Correct limited subject sharing. |
| **4:123** | Clarify w4's note in source links and `wordMeanings`: replace the stale source-note reference to `पर` with the actual `से` relation and explain it precisely. | The second `से` was **already shared** with the initial बि-bearing word; no Hindi span or ownership was newly repaired here. Generated w4 changes only its teaching note. |
| **4:125** | Replace `अपना गहरा दोस्त` with `अपना बहुत करीबी दोस्त`; update the corresponding gloss and add precise base/context meanings and a note for खलील. | All other reading text and coordinates retained. Natural wording accurately preserves very close friendship. |
| **4:127** | Rewrite the final clause as `और तुम जो भी भलाई करो…`; adjust the split तुम/करो spans; group `مِنْ خَيْرٍ` honestly as भलाई and supply individual word cards. | The earlier `तुम` shared by w18/w22 was **already correct** and remains unchanged. No new ownership was added to the controlled infinitive w24. The new grouped note explicitly avoids giving भलाई as the standalone meaning of مِن. |
| **4:128** | Split and share `तुम` between w22/w23. Split `तुम्हारे किए कामों` so only कामों is shared between w28 and the relative component of بِمَا w27; update the corresponding notes/cards. | Main Hindi unchanged. `की` remains with بِمَا, and each finite predicate retains its own action span. Both new shares are semantically justified. |
| **4:129** | Split and share `तुम` between w16/w17; update w17's gloss/card/note. | Main Hindi unchanged. Only the subject of सुधार करो / डरो is shared. |
| **4:131** | Add commas around the relative clause and change `दी गई` to `दी गई थी`; update that verb's gloss. | The two groups addressed—earlier scripture recipients and the current addressees—were already linked. The edit makes their sentence boundary natural and unambiguous. |
| **4:133** | Split `वह` from चाहे and share it with w3/w6; update both verb cards/notes. Replace the awkward clause note using बेबदल with `इंसान यह न समझे कि उसके बिना काम नहीं चल सकता।` | Conditional `अगर … तो` was **already correctly assigned to w1**. It was not repaired in this task. Main reading text is unchanged; the new subject sharing correctly serves चाहे / हटा सकता है / ले आ सकता है. |
| **4:134** | Replace `जो … चाहता है, तो…` with natural conditional `अगर कोई … चाहता हो, तो…`; update w1/w2 text/gloss and w1's explanatory card. | World/afterlife nouns and shared `दोनों का` were **already present** and remain unchanged. |
| **4:135** | Add कामों to the final phrase `तुम्हारे किए कामों की`, share only that noun between w36 and بِمَا w35, and update the two cards/notes. | The earlier `तुम` shared by the finite alternatives w29/w31 was **already in the baseline**. It is retained, not counted as a new fix. |
| **4:136** | Clarify and synchronize w23's teaching note about the existing final `को`. | Main Hindi, Hindi spans, shared `को` owners, base/context meanings and the earlier relative-subject structure are unchanged. This is **note clarification only**, not a new shared-case repair. Optional additional relative-subject/card changes were not applied. Generated w23 changes only `teacherNote`. |
| **4:140** | Add w16 as a shared owner of the written `तुम` under w8; update w16's base/context meanings and note. Replace the vague final-clause note with an explicit warning about the two named groups. | The final `को` was **already shared** by the two object classes, and w29's contextual gloss/note were already present. Those are retained baseline, not new repairs. Main Hindi unchanged. The actual new subject share correctly connects सुनो / बैठो while keeping मत separate. |
| **4:142** | Share the one written `वे` under w8 with w11/w13/w16 and update the three cards/notes. | Main Hindi unchanged. Each standing/showing-off/remembering predicate remains independent apart from that subject; surrounding manner, object and restriction spans are not shared. |
| **4:144** | Replace summary-only `विरोधियों` with `इनकार करने वालों`. | Main translation and all word cards/spans unchanged. The revised summary matches `ٱلْكَافِرِينَ` and the main Hindi. |
| **4:147** | Share `तुम` between w6/w7 and update w7's card. Rewrite the final descriptors as `क़दर करने वाला, सब जानने वाला है`; place the one copula with وَكَانَ and update w11's card/note. | The condition's अगर/तो relation is retained. The new descriptor structure preserves both attributes with precise copula ownership. |

## Final decisions on earlier suggestions

- **Accepted and independently verified in actual source and generated cards:** 4:133 `वह` w2/w3/w6 and 4:140 `तुम` w8/w16.
- **Not applied:** optional 4:136 relative-subject sharing and contextual-card wording changes. The final review does not treat those as missing work or request further cosmetic changes.
- **Retained correctly:** 4:127's existing w18/w22 subject sharing; controlled infinitive w24 was not given additional subject ownership.

## Narrow final verification

For each of the 15 actual changed root-range rows:

1. Validate source coordinates and reconstruction with `check_row`.
2. Apply the actual builder functions `refine` and `enrich`; validate the resulting row.
3. Generate the expanded export; validate it and compare the **entire generated row exactly** with the current `data/easy-hindi/004.json` row.
4. Serialize the runtime clauses and compare the **entire runtime row exactly** with the current `app/src/main/assets/easy-hindi/004.json` row, including text, summary, word count, meanings, notes and owner arrays.

**All 15 rows pass and match both actual built outputs exactly.** This is a focused final verification, not a rerun or claim of the project's wider test suite. No device/UI testing was performed by this reviewer. No shared source, generated file, or git ref was edited; only this review report and its temporary extracted snapshot were written.
