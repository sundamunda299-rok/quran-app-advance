# Para 15 runtime ownership and continuation review

Reviewed current implementations in `LinkedAyahTranslation.java`, `QuranText.java`, `ReadingAlignment.java`, `RoundedTextHighlight.java`, and the reader integration plus selection coordinator in `MainActivity.java`. Existing native fixtures were read to distinguish intended behavior from defects. This document records code-path reasoning; gesture execution results belong to the separate native test run.

## Confirmed contracts

1. `ReadingAlignment.readClause` stores the primary `Segment.link` separately from `Segment.owners`. The primary is included among owners; added owners must be distinct existing source links. Invalid, duplicated, unknown or empty shared-owner lists are rejected.
2. Arabic selection resolves the target through the complete canonical source word ID. `HindiSpan.isActive` paints a span when its owner list contains the selected target. This is why an Arabic particle may correctly light a small Hindi fragment whose primary owner is a different contributor.
3. Hindi selection calls `HindiSpan.activate`, which deliberately chooses the primary target only. It does not select every shared owner. Existing native test `sharedExactFragmentsKeepArabicMeaningNotesAndHindiReverseTarget` explicitly protects this contract. A Hindi multiword *group* can choose that group's full contiguous Arabic range; a shared span with individual owners keeps only its authored primary on the reverse path.
4. `QuranText.selectAligned` keeps the precise word/group ink and underline separate from the broader clause context background. The code does not identify neighboring words as the selected word merely because their clause has context shading.
5. Hindi hit testing uses Android shaped selection geometry on the actual visible line, trims edge whitespace and requires press/release to resolve to the same span. Arabic testing similarly uses per-word shaped bounds and rejects drags beyond touch slop. Both use source code-point to UTF-16 conversion where necessary; authored Arabic text is unchanged.
6. Neutral explanatory fragments create no `HindiSpan`. Tapping/holding them is intentionally a no-op that preserves the prior selection/pin state, rather than pretending they have an Arabic owner. Existing neutral native tests explicitly assert this behavior. Notes for the new 17:87 neutral fragment explain its supplied context when its clause is selected.
7. Continuation fragments are distinct from neutral fragments: they carry an exact canonical source word ID. When a matching preceding reader is connected, reverse taps delegate to that reader and source Arabic selection paints the continued Hindi. Off-page sources use the existing exact-word details fallback.

## Concrete integration defect and fix

The authoring data already represented 17:51's repeated “बन जाओ” as a continuation of `Q:17:50:W:2`, but `MainActivity` connected preceding readers only for surahs 67–77 and 30:18. Thus a visible 17:50/51 pair could not use the existing two-way live-reader continuation behavior.

With root approval, the `MainActivity` condition now additionally enables only these three reviewed Para 15 cases:

| Continued ayah | Exact previous source |
|---|---|
| 17:51 | 17:50, word 2 |
| 18:2 | 18:1, words 4 and 7 |
| 18:24 | 18:23, word 2 |

`connectContinuationFrom` still rejects a nonmatching source reader: a continuation is connected only if its full canonical ID exists in the candidate reader and is an individual source link. The two distinct source IDs for 18:2 reside in the same preceding reader and are resolved independently. If pagination omits the source, the precise source-word details fallback remains unchanged.

Only the `MainActivity.java` condition was modified. `runtime-changes.json` records the exact unique before/after source substitution for byte-level preservation. `git diff --check` passed. The Kahf reviewer was asked to add paired-reader native gestures at 360 and 510 px for all three cases, including forward source painting and reverse primary delegation. No additional renderer changes were made.

## Expected examples after the data edits

| Location | Arabic selection | Hindi reverse selection |
|---|---|---|
| 17:56 | w5 paints सिवा; w6 paints उसके सिवा | उसके and सिवा choose primary w6 |
| 17:80 | w3 paints मुझे + दाख़िल कर; w4 paints दाख़िल कर; w5 paints first सच्चाई के साथ | दाख़िल कर chooses primary w3; first truth phrase chooses w5 |
| 17:80 | w6 paints और + बाहर निकाल; w7 paints बाहर निकाल; w8 paints second सच्चाई के साथ | बाहर निकाल chooses primary w6; second truth phrase chooses w8 |
| 17:85 | w9 paints और + ही; w13 paints ही | ही chooses primary w13 |
| 17:92 | w10 paints अल्लाह + को; w11 paints और फ़रिश्तों + को | को chooses primary w11; अल्लाह chooses w10 |
| 17:104 | w2 paints बाद; w3 paints उसके बाद | उसके and बाद choose primary w3 |
| 17:107 | w11 paints से; w12 paints इस + से + पहले | से chooses primary w11; इस/पहले choose w12 |

The initial message suggesting a shared Hindi reverse tap selects every contributor was corrected after inspecting the renderer. These expectations use the actual primary-only reverse contract.
