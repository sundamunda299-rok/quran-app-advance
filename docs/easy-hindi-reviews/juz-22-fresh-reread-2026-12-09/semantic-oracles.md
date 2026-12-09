# Independent semantic and native expectations for the fresh Para 22 reread

These expectations were authored from the fresh Arabic/Hindi reading, then compared with the source and runtime-equivalent data. The expected owners, selected Hindi wording, literal bases, contextual cards and explanatory excerpts were written explicitly. They are not calculated from the ownership arrays being tested. Mechanical inspection of the actual arrays was used afterwards to detect mistakes in an oracle, ambiguous substring anchors, incomplete selections and inconsistent card wording.

## What the fixtures assert

| Fixture set | Fresh explicit cases | Preserved inherited cases |
|---|---:|---:|
| Exact Arabic-to-Hindi selection | 157 | 101 |
| Exact Hindi-to-Arabic primary owner | 199 | 100 |
| Literal base, contextual meaning and teaching note | 200 | 42 |
| Complete clause ranges | 6 | 16 |
| Neutral supplied fragments | 2 | 3 |
| Cross-ayah continuations | 0 | 2 |
| Quotations | 0 | 9 |

All 200 effective cards changed in this reread have a fresh explicit card expectation. The combined sets contain no duplicate case objects; the four authenticated inherited replacements remain in their original case positions.

- **Literal cases** require the complete set of selected Hindi letters and marks for a specified Arabic word. A missing shared subject, a missing verb meaning or an extra neighboring noun fails the exact equality.
- **Reverse cases** specify the primary Arabic word independently. Shared Hindi text can highlight from more than one Arabic word, while a Hindi tap still has one reviewed primary owner. Tests include nearby words to distinguish the correct boundary, such as `भी` versus `चीज़`, `में` versus `औलाद`, `उन्हें` versus `पुकारो`, and an auxiliary `थे` versus its predicate.
- **Note cases** specify each changed effective card's literal base, contextual meaning and an informative explanation excerpt. Literal and contextual meanings are deliberately different for idioms, supplied objects, negative-plus-exception constructions and honorific pronouns.
- **Clause cases** give complete independent Arabic ranges for the changed vocative or shared-subject units. The native test taps both ends from collapsed and already-expanded layouts at both widths, checking exact selected word, Arabic clause boundaries, full Hindi paragraphs and visible notes.
- **Ellipsis cases** add only the newly neutral `निकाह करने` at 33:37 and `कहने` at 33:53. The three previous neutral fragments remain in the inherited set. A neutral fragment has no local owner or invented cross-ayah target; tap and hold preserve the previous selection and underline.
- The inherited two continuation cases still navigate to the actual comparison verb at 35:19:2. The inherited quotation cases remain active. Empty fresh continuation and quotation files mean there is no additional case in those categories, not that the existing cases are skipped.

## Independent distinctions covered

The fresh selections distinguish a verb from its cognate emphatic noun while allowing the one Hindi lexical expression to be shared: remember/remembrance, scatter/scattering, curse/curse, succeed/success, burden-bearing/burden and swearing/oaths. The lexical Hindi word keeps its noun as reverse primary when that noun supplies the visible standalone expression.

A shared grammatical marker applies to each coordinated role or noun without sharing the other noun: `बनाकर`, object `को`, genitive `का/की` and comparative `में`. First-person and plural predicate suffixes share only their exact displayed subject. A resumed relative or attached object pronoun selects its actual referent, rather than making an unrelated imperative or reporting verb own an object absent from its Arabic form.

Negative-plus-exception constructions are read as complete grammatical constructions. Positive Hindi `बस`, `ही`, `हर चीज़` or `हर` can represent their combined restriction or universality, while the card retains an appropriate literal negative/exception base and explains the contextual form. Partitive or negative emphatic `मिन` does not absorb an entire garden, thing or reward noun.

Natural Hindi sentence corrections retain the Arabic meaning: 34:50 states the consequence of going astray, 35:15 explains divine independence in ordinary words, 35:18 separates kinship from its holder, and 36:9 places the wall-making predicate coherently. 34:48 keeps the attested revelation/sending interpretation with a note identifying the literal casting sense.

## Historical assertions and counts

Historical fixture files remain byte-for-byte unchanged. `inherited-fixture-transitions.json` pins the original file hash and four exact before/after assertions, including their coordinates and individual reasons. The native loader applies this transition after the existing Para 25 overlay, preserving all earlier overlays and all unchanged assertions. Six byte-equivalent fresh additions were omitted because their original assertions are already active; no unique expectation was removed.

`native-count-transitions.json` independently counts Unicode letter/mark/number runs in every one of the 169 authored rows before and after the review. Shared owners do not duplicate a target. The six changed row counts give a net increase of four local Hindi targets. The unchanged three openings add 36 Hindi targets; neutral and continued tokens are accounted for separately. The traversal assertion therefore changes from 5,494 to 5,498 local targets, while the five neutral fragments contain 17 lexical tokens and receive 136 tap/hold checks across two widths and two layouts.

All 223 inherited native test methods remain enabled. Four focused fresh Para 22 methods are added. The only intentionally revised inherited test body is the neutral gesture test, which keeps the three prior cases and adds the two fresh ones. The historical method transition is recorded by the publication verifier. No production Java behavior was changed to make the expectations pass.

The tests establish reproducible data and actual Android reader behavior in the native harness. They do not replace the full textual reading or claim a physical handset inspection. The parent task records the completed native runs and any environment limits.

## Integration with the newer accepted main

The textual reading and original native work above used accepted commit `23dc4622397386c1f2b3b559bd116190f7648ad6`, whose native inventory was 223 tests. Before publication, accepted main first advanced to `d11874a4b6bab6253733fcbd065a08bb7f6c1a7a` with one additional Para 29 test, `paraTwentyNineContinuationHighlightsBothAyahs`, and production support for linked continuations. That first integration retained the complete upstream test byte-for-byte and all 224 accepted test methods, then added the same four fresh Para 22 methods: 228 enabled native tests.

Removing only the exact new upstream test block from that first integrated native file reproduced the already reviewed Para 22 native file byte-for-byte. The upstream production Java remained unchanged. The parent task records its native run against the updated production reader separately from the earlier successful 23dc-based run.

Accepted main subsequently advanced to `7200dccee529bcfaae322b8278fa1da0a2737def`, which added five fresh Para 20 native methods and brought its accepted inventory to 229. The second integration preserved all five additions, the three accepted historical test-body updates, the exact Para 20 neutral inventory, its opening-prefix handling and its authenticated historical-fixture loader. It also preserved the Para 29 continuation method, all four fresh Para 22 methods and the exact 136-gesture Para 22 neutral test: 233 enabled native tests in total.

The two native merge conflicts were resolved by retaining both Para 20 and Para 22 strict reverse checks and both independent traversal counts: 5,377 local Hindi targets for Para 20 and 5,498 for Para 22. The Para 20 historical loader and the existing Para 27, Para 25 and Para 22 overlay chain remain active. Every incoming test body is unchanged except the already documented Para 22 neutral-test transition; the four fresh Para 22 bodies and their helper assertions remain intact. No production Java was edited during this merge. The original Para 22 readings, source corrections, semantic fixture expectations, authenticated inherited transitions and counts remain unchanged; new integration execution evidence is recorded separately.

Accepted main then advanced to `dd3e027c6f2488f11214347a2594b03641857771`, adding four Para 24 native methods and its authenticated 18-transition overlay. Its accepted native inventory is 233 methods. The third integration preserves all of those methods, including the earlier Para 20 and Para 29 changes, and adds the same four fresh Para 22 methods: **237 enabled native tests**. The incoming Para 24 change revises no inherited test body; its four new bodies and its complete transition helper remain byte-for-byte unchanged in the merge.

The combined loader retains the incoming Para 27, Para 25 and Para 24 overlay order, then applies the unchanged Para 22 overlay. Para 24 and Para 22 transition disjoint historical fixture files, so neither replaces the other's assertions. Strict reverse checks remain enabled for Para 20, Para 22 and Para 24. The Para 22 neutral helper, 136-gesture test, four fresh test bodies and 5,498-target traversal remain unchanged from the preceding integration. Production Java, the original Para 22 reading records and all Para 22 semantic fixtures are unchanged by this third merge; execution against the combined 237-method inventory is recorded separately.

Before the next publication, accepted main advanced through `4174b8ac7fcd8f52b3c716dc8505deca5cfe57d2` with Para 21 and then `ff57365da24d0e55777268a089fd5726fb685173` with Para 26. The first adds six native methods and the second adds four, giving the final accepted parent 243 methods. The combined merge retains every accepted method and the same four fresh Para 22 additions: **247 enabled native tests**. The intermediate 243-method local integration was a checkpoint, not a separately executed or published test result.

Para 21's complete traversal, two exact Arabic idioms, three finite neutral words and connected 30:17–18 praise checks remain intact. Its accepted `MainActivity` change adds only 30:18 to the existing inline continuation condition for surahs 67–77; the Para 22 continuations at 35:20–21 retain their earlier-word details fallback. The native harness exercises the actual connected reader views and fallback gestures; it does not compile `MainActivity`, whose exact accepted condition was inspected separately.

Para 26's exact neutral-token offset helper, 13 supplied-fragment cases, 5,807-target traversal and authenticated Para 25 literal-predecessor adapter also remain intact. The adapter validates the accepted 85-migration receipt and all 46 literal migrations while retaining the other overlays. The shared strict reverse assertions include Para 21, Para 22 and Para 26, and their independent local Hindi totals remain 5,458, 5,498 and 5,807 respectively. The entire accepted native file is reproduced byte-for-byte when only the documented Para 22 additions and transitions are removed from the combined file.

The accepted two-worker parallel runner and its controls are unchanged and discover the complete combined method inventory. Execution receipts record the actual completed runs separately. The Para 22 readings, source corrections, semantic expectations, neutral inventory and inherited transition contracts are unchanged by these final integrations.
