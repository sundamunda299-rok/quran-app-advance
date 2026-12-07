# Paras 5–10: independent manual rereading and exact Hindi tap corrections

Date: 2026-12-07. Baseline: `7dc155ee3f7242a249a6b25819f141a18d776b7a`
(main after PR #130). Easy-Hindi edition: **1.3.33**.

## Outcome and scope

Both readers completed an independent, continuous reading of every ayah in
paras 5–10. They read the Arabic words, complete Hindi paragraphs, summaries,
literal/context meaning cards, teacher notes, Hindi primary/shared owners,
and the separately stored source clause notes. Findings were discussed against
the actual row before any edit was accepted, then reread after correction.
No unresolved content or alignment finding remains in that review.

The final changes affect **103 source ayahs and 196 displayed word-card
records**. The complete Hindi paragraphs and teacher summaries are unchanged.
The changes refine exact word selection, shared reverse highlighting, and the
explanations shown with selected words. Production reader Java did not need a
change for the confirmed defects.

| Para | Inclusive ayah scope | Ayahs read by each reader | Body Arabic words | Opening word occurrences | Source ayahs changed |
| --- | --- | ---: | ---: | ---: | ---: |
| 5 | 4:24–147 | 124 | 2,579 | 0 | 18 |
| 6 | 4:148–176; 5:1–81 | 110 | 2,503 | 4 | 20 |
| 7 | 5:82–120; 6:1–110 | 149 | 2,774 | 4 | 37 |
| 8 | 6:111–165; 7:1–87 | 142 | 2,566 | 4 | 7 |
| 9 | 7:88–206; 8:1–40 | 159 | 2,487 | 4 | 15 |
| 10 | 8:41–75; 9:1–92 | 127 | 2,389 | 0 | 6 |
| **Total** | **4:24–9:92** | **811** | **15,298** | **16** | **103** |

The opening Bismillah was checked at surahs 5, 6, 7 and 8. Surah 9 has no
opening Bismillah. These are occurrences in the reviewed scope, not a count
of distinct words in the common opening asset.

## Actual reading and correction sequence

The user's revised instruction replaced the earlier fixed five-loop request
with continued reading, fixing and rereading until both readers were satisfied.
The work in this audit was:

1. Complete first team pass of paras 6–10: root read 6–7; the independent reader
   read 8–10. Each read every field, with bounded displays of consecutive ayahs.
2. First correction round: 51 explicitly specified span edits in 46 ayahs,
   plus the associated word cards. Rebuild and reread the changed content.
3. Swap assignments for the next continuous pass: root read 10→9→8; the
   independent reader read 7→6→5. All candidate changes were adjudicated by root.
4. Second correction round: 75 explicitly specified span edits in 69 ayahs,
   plus card/note refinements. The independent reader reread every one of those
   69 complete changed ayahs and their authoritative source notes.
5. Root independently read all of para 5, 4:24–147, after the second round.
   This gives para 5 the same two-independent-reader coverage as paras 6–10.
6. Final delta round: three further spans in 5:60 and small card wording
   refinements. Both readers reread the resulting 5:60 and final cards.

Some ayahs changed in more than one round, so 46 + 69 + 1 must not be presented
as the number of distinct affected ayahs. The baseline-to-final count is 103.

`jq` was used only to display the minified records in readable consecutive
ranges. It did not decide meaning or approve mappings. Truncated displays were
reopened before being counted. Scripts wrote explicitly accepted edits,
regenerated assets, recorded mechanical diffs and ran software tests; they did
not replace the manual semantic reading.

The two reading ledgers record the actual work and disagreements:

- [Root reading and adjudication](root-reading.md)
- [Independent reading, findings and retained cases](independent-review.md)
- [Complete span-edit and changed-card ledger](changes.json)

## What was corrected

### Exact Hindi-to-Arabic ownership

Relative pronouns and their resumed references now select the actual relative
word or explicit pronoun, rather than a neighbouring noun or lexical verb.
Examples include 5:33 `उनकी` → الَّذِينَ; 7:148 `उनकी` → مُوسَى;
7:162 `उसकी` → الَّذِي; 8:6 `उस` → الْحَقِّ; and 9:79 `उन्हीं पर` → مِنْهُمْ.
The preposition or verb retains its own Hindi fragment.

The fused Hindi forms in 5:48 and 8:6 preserve their spelling while the tap
regions separate their sources: `उस` and `में`, or `उस` and `के बारे में`.
At 7:53, `उस` returns to the relative word while `से अलग` stays on غَيْر.

Separable groups at 4:152, 5:25, 5:53, 5:77 and 5:81 now expose the correct
individual words. For example, 4:152 selects مِنْهُمْ for `उनके`, بَيْنَ for
`बीच`, and أَحَدٍ for `कोई`, instead of selecting the whole three-word group.

At 4:48, 4:116 and 4:140, the anticipatory `यह` refers to the following
`कि` clause and belongs to أَنْ. It is separated from the nearby bare verb.
At 6:104 the repeated second `देखेगा` returns to أَبْصَرَ, leaving `अपने भले
के लिए` on فَلِنَفْسِهِ. At 6:138 `झूठ` belongs to the fabrication verb;
the nominalizer retains `उस`, `का` and `जो`.

### Conditional Hindi and genuine Arabic conjunctions

Where Hindi supplies `तो` to complete an Arabic condition but the following
verb has no result marker, that `तो` now selects the condition word. This was
read and decided individually in the affected ayahs, including 5:58/61/83,
6:31/47/76/77/78/111/124, 7:100/149/155/165, 8:2/19/29 and
9:39/47/50/58/92. The lexical action remains on its verb.

Actual prefixed fa, result lam, emphasis and sudden-response constructions
were retained. In particular, 5:48's lam-bearing result and the later emphatic
or sudden `तो` in 6:77/78, 7:149 and 9:58 are controls against a blanket rule.

Eleven supplied Hindi `और` fragments before adjectives, plus 4:171's supplied
`यही`, are neutral. They continue to display normally without falsely selecting
an Arabic adjective as though it contained that conjunction.

### Shared reverse highlighting and connected clauses

Hindi tap has one precise primary owner. Arabic-to-Hindi selection can also
include genuinely shared meaning. The corrections distinguish these directions:

- At 7:166, `जिस` is shared with the explicit pronoun, and `से` with the
  preposition. Cross-category aliases were removed.
- At 6:67/71/74/108, case/preposition fragments no longer falsely belong to
  the adjacent noun or appositive name.
- At 4:123/136 and 6:42, a repeated coordinated postposition keeps its
  grammatical shared source without adding the conjunction to that source.
- At 4:136/140, the final `को` is shared by the coordinated objects, while
  the separate `और` stays with its own Arabic word.
- At 5:60, the repeated relative chain `जिन्हें … जिनसे … जिनमें … जिन्होंने`
  returns to مَن. Explicit pronouns remain shared owners where present,
  and the prepositions and पूजा करना retain their distinct lexical spans.

Source clauses were joined at 7:185, 4:90, 4:127, 5:111 and 7:149 where a
repeated Hindi fragment needed an earlier owner in the same supported clause.
The ordinary clause refiner preserves these real dependencies. A duplicate
note introduced in the first 7:185 join was caught and removed on rereading.

### Word cards

Literal meanings are distinguished from contextual Hindi. Notes explain the
split constructions and shared references rather than attributing the whole
neighbouring phrase to a small function word. Final wording refinements include
4:34's بِمَا literal base, the ellipsis in 4:48's split verb, 5:48's preposition
note, 8:2's natural verb wording, and the discontinuous cards at 6:116/148 and
7:150. All final changed values are in [changes.json](changes.json).

## Cases deliberately retained

Not every multiword highlight is a defect. Supported idioms, names, negative
exception phrases and inseparable constructions retain their documented groups.
The review also retained contextual implicit objects, 4:25's supplied marriage
action, the partitive sharing at 5:94, ordinary Hindi object case at 5:97, and
the coordinated postposition at 5:114. Both readers examined these candidates;
they were not silently skipped or automatically changed.

## Software verification

Content generation and native verification are separate from semantic reading.
The new independently authored expectations cover exact Hindi tap ownership,
Arabic-to-Hindi selected fragments, neutral supplied fragments and meaning
cards, using the production reader with actual Android `MotionEvent` input.
The focused tests use 360 and 510 px widths, with Hindi reverse/neutral checks
in collapsed paragraphs and expanded clauses.
Existing complete para 5–10 traversals cover every Arabic word and each
rendered linked Hindi target.

### Resumed completion verification

The saved checkpoint was resumed on 7 December 2026. Its existing reading
ledgers were preserved; the following software gates were executed again on
the final 1.3.33 content:

| Gate | Result | Evidence |
| --- | --- | --- |
| Complete offline content generation | PASS | [Build output](tests/content-build.log) |
| Hindi structural validation | PASS: 6,229 authored ayahs, no missing ayahs or pending clauses | [Validation output](tests/validate.log) |
| Complete Hindi regression suite | PASS: 89 tests | [Regression output](tests/hindi-regressions.log) |
| Preserved Para 1–2 review identities | PASS | [Verification output](tests/retained-para-1-2.log) |
| Preserved Para 6–7 identities through the new corrections | PASS: exact current pins and reversible historical reconstruction | [Verification output](tests/retained-para-6-7.log) |

[Local execution metadata](tests/local-verification.json) records commands,
exit codes and saved results. The independent final implementation review
checks the source delta, the five joined clauses, the focused expectations
and strict historical reconstruction; it does not count as another complete
semantic reading of all paras.

The complete native harness now contains **131 methods**, including four new
methods for 145 literal selections, 218 reverse-owner cases, 45 meaning cards
and 12 neutral fragments. All six complete para traversals remain included.
The full native suite and offline/Android packaging workflow are required
GitHub merge gates. Their exact commit, execution results and permanent run
links are recorded in the publishing pull request. Local Maven was unavailable
in the resumed environment, so a local full native run is not claimed.

A successful structural build is not reported as a touch test, and a test
derived from loaded mappings is not presented as independent linguistic
evidence.

### Full-suite compatibility corrections after publication

The first complete GitHub reader run on published head
`2c55230bd1cc2beae4d7449c7eeeb09d5d473eea`
([run 47738322321](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/47738322321))
executed **131 methods: 4 failures, 0 errors and 0 skipped**. The offline
verification and Android packaging/lint job passed. The four reader failures
exposed older regression expectations that had not followed the manually
reviewed corrections; they were not accepted as a successful native gate.

Both readers checked the affected Arabic, Hindi, cards and review decisions
again. The legacy expectations were corrected without changing source content,
runtime assets, the reader, or the assertion helpers:

- **4:24:** the old exact forward case and adjacent tap/hold test now require
  all of `जिससे` for بِهِۦ, including its explicit pronoun. Hindi primary taps
  remain `जिस` → w22 and `से` → w24. The popup must show `जिससे` too.
- **4:38:** the old w12 note expectation requires the explanation that the
  explicit pronoun in لَهُ returns to the same relative antecedent.
- **4:69:** the old w7 forward expectation also includes `जिन` in `जिनमें`,
  and its note expectation checks that repeated antecedent. These two stale
  expectations were found by inspecting the remaining cases after the first
  failure, before rerunning the suite.
- **5:53:** the old w8/w9 cases now distinguish `पक्की-पक्की` from `कसमें`.
  The oath verb's genuine shared `कसमें` expectation remains.
- **5:81:** the old cases separately require w9 `न`, w10 `उन्हें अपने` and
  `बनाते`, and w11 `साथी`. The negative uses the unambiguous `साथी न` anchor.

The same 131 native methods remain enabled. Exact meaningful-character-set
equality, precise primary owners, tap/hold states, and card checks remain in
place. These changes reconcile older tests with the already documented human-
readable expectations; they do not generate expected owners from production
mappings. The complete native suite and the offline/Android workflow must run
again on the resulting commit. Their final results are recorded in
[PR #131](https://github.com/sundamunda299-rok/quran-app-advance/pull/131).

## Review limits

This is an AI-assisted content and software review by two independent readers.
It is not a new human scholar certification. Native Android checks use
Robolectric API 35 and the application's font and production classes; no
physical handset test was performed. The audit records the defects found and
resolved and the actual verification coverage, without claiming that software
testing proves every possible interpretation or every device layout.
