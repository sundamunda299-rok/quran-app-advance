# Para 11: fresh Arabic–Hindi reading and exact word links

Review date: **2026-12-09**. Original reading baseline: **3494c42760bf614c649965ddd54f609eb302202b**. Final accepted integration baseline: **0f71b7f554913a80c2bad45e7d4c341e3f794fe4**, including the concurrently merged Para 10, Para 12 and Para 13 reviews. Combined Easy Hindi edition: **1.3.88**.

## Scope and reading coverage

This review covers **9:93–129, all of 10:1–109, and 11:1–5**: **151 ayahs, 2,657 body words, eight opening words, 347 authored clauses, and 387 reader clauses**. The canonical Arabic text is unchanged. The surrounding rows of Surahs 9 and 11 and all other surahs retain their accepted data.

Three independent review assignments read every Arabic word, full Hindi paragraph, word-card base/context meaning and note, clause, and primary/shared Hindi owner. Their reports contain an observation for every assigned ayah:

| Reading | Scope | Ayahs | Body words |
|---|---|---:|---:|
| [Tawbah and Hud](primary-tawbah-hud.json) | 9:93–129; 11:1–5 | 42 | 824 |
| [Yunus, first part](primary-yunus-001-055.json) | 10:1–55 | 55 | 996 |
| [Yunus, second part](primary-yunus-056-109.json) | 10:56–109 | 54 | 837 |

The integrating reviewer independently read all 151 ayahs, their Arabic sequences, full Hindi, every base/context card, clause and ownership segment. This second pass read all changed notes; it does not claim a second reading of every unchanged generic teacher note. [Root reading decisions](root-second-reading.json) distinguish that coverage explicitly.

After integration, another reviewer reread all **23 changed ayahs, 503 Arabic cards, 65 generated clauses, and 658 Hindi segments**. Their [changed-row review](changed-row-crossreview.json) records the actual source/export/runtime row hashes, checks all three card fields for parity, and includes 62 independently stated selection checks. The source and generated files are the deliverable; these reading records explain their decisions.

## Corrections

**23 source rows changed; four full paragraphs were clarified; 41 visible card triples changed.** [The change ledger](change-ledger.json) records every changed paragraph and card field.

| Ayah(s) | Correction and resulting behavior |
|---|---|
| 9:116; 10:61; 10:72 | Explain the emphatic **مِن** in its negative context. Its card no longer teaches a generic origin/partitive meaning where the sentence says no one or not even one thing. |
| 9:118 | Separate the carried **तौबा कबूल की** from local **وَعَلَى** and link it to **9:117 word 22, تَابَ**. Keep local **और … की भी** local. Clarify the refuge sentence to **अल्लाह से बचने के लिए पनाह सिर्फ़ उसी के पास है**; the restriction **सिर्फ़** is shared only by **لَا / إِلَّا**. |
| 9:122 | **उसे** refers to the people, **قَوْمَهُمْ**. The warning verb selects only **और … ख़बरदार करें**, without taking the object word. |
| 9:124; 9:127 | Split **وَإِذَا / مَا**. Emphatic **مَا** shares **जब**, without also selecting **और** or the later conditional result. |
| 10:10 | Clarify the final declaration: **और उनकी पुकार का अंत यह होगा कि…**. **أَنِ** owns **यह … कि**, and **होगा** stays with the predication about the end. |
| 10:13; 10:16; 10:39 | Split **مِن / قَبْلِـ** into the exact Hindi **से** and the separate preceding pronoun/temporal word. Selecting **से** no longer selects **तुम**, **इस**, or **उन**. |
| 10:14; 10:74; 10:75 | Split **مِن / بَعْدِـ**. Only **बाद** remains shared; the attached pronoun, including the resolved **नूह के**, belongs to the word carrying that suffix. |
| 10:15; 10:90 | Move conditional **तो** to **إِنْ / إِذَا**, preserving the paragraph. The emphatic first-person word and the saying verb no longer acquire that separate conditional connection. |
| 10:22 | Remove the duplicated **आ जाती है है** in the clause note and make the explanatory quotation read naturally. |
| 10:28 | Repair the relative clause to **जिन्हें वे पूजते थे, वे कहेंगे**. The resumed subject **वे** belongs to the same subject word. |
| 10:37 | Clarify the sentence to **बल्कि यह इससे पहले आई किताबों को सच्चा ठहराता है…**. The books/object remain separate from the confirmation verb. The established **بَيْنَ يَدَيْهِ** temporal idiom remains a phrase. |
| 10:105 | Preserve the paragraph but connect **मुझे यह हुक्म … मिला** to **10:104 word 22, وَأُمِرْتُ**. The local **وَأَنْ** selects **और … भी**. This is the contextual continuation chosen by this Hindi edition, not a claim that the previous verb is literally repeated in the Arabic of 10:105. |
| 10:108 | The two restrictive **ही** fragments belong only to **فَإِنَّمَا**. The benefit/harm phrases no longer claim that separate restriction word. |
| 11:3 | Restore the enjoyment/benefit sense in the base card for **يُمَتِّعْكُمْ**: **वह तुम्हें सुख उठाने देगा**. Keep the natural full sentence and its separate **सुख से** phrase. |
| 11:5 | Share **उनकी** between the two plural verbs, while keeping **छिपी** and **खुली** separate. Tapping the reveal verb does not highlight **छिपी**. |

Eight overly broad two-word groups were split. **19 genuine phrase groups remain**, with individual word meanings retained. Shared Hindi is intentional where the two languages express a grammatical relation together. In each case the primary owner still determines the Hindi-to-Arabic target, while the explicit additional owners determine the exact shared forward selection.

## Continuations in the reader

The three supplied Hindi fragments have explicit canonical owners:

| Displayed ayah | Hindi fragment | Source word |
|---|---|---|
| 9:118 | तौबा कबूल की | `Q:9:117:W:22` |
| 10:105 | मुझे यह हुक्म | `Q:10:104:W:22` |
| 10:105 | मिला | `Q:10:104:W:22` |

`LinkedAyahTranslation` permits these two ayahs to connect to their immediately preceding displayed reader. The existing exact-ID routing handles the actual word selection. Selecting the source verb can therefore paint its continued Hindi fragment; tapping or holding that Hindi can select the source verb. If the immediate source is absent, the existing exact canonical-word fallback remains in force. The local conjunction and neighboring Arabic words do not inherit the carried verb.

There are **5,884 local Hindi lexical targets including the 24 opening targets**, plus **seven continued Hindi lexical tokens**. These counts describe targets, not the number of gestures: native tests repeat gestures across widths, layouts and selection states.

## Verification

The fixed expected selections were authored from the reviewed Arabic–Hindi decisions, separately from the runtime owner traversal:

- **55** complete Arabic-to-Hindi selection cases, including adjacent and retained-phrase controls.
- **75** independent Hindi-to-Arabic primary-owner cases.
- **41** exact base/context card cases with explanatory-note checks.
- **Three** exact continuation fragments, **two** connected source/child cases, and **one** corrected clause-note case.

`verify.py` checks the complete 151-ayah source/export/runtime relationship, canonical word positions, individual cards, paragraph reconstruction, all Hindi targets, exact continuation inventory and preservation outside the requested para. The accepted baseline must fail the new semantic expectations; successful reconstruction alone does not count as proving their meaning. `test_review.py` exercises deliberate wrong-owner, wrong-continuation, stale-data, coherent-data and scope mutations.

The native reader suite uses production Java classes with **Android API 35, Robolectric native graphics and real MotionEvent dispatch**, at **360 and 510 px**. Six additional methods cover fixed forward/reverse/card expectations, continuation fallback, visible connected selection and missing-predecessor behavior. The continuation checks include taps, long presses, collapsed/expanded starts, pin/clear behavior, neighboring targets, invalidation, bitmap painting and detach cleanup. The existing complete Para 11 traversal also checks its actual targets. This is an Android test harness, not a physical-device test.

The original **280 accepted native test methods remain unchanged**. The concurrent Para 12 review added one independently preserved method, Para 10 added four, and this Para 11 review adds six, so the combined suite contains **291** methods. Nine historical fixture expectations have explicit reviewed successors in [native-fixture-transitions.json](native-fixture-transitions.json). The predecessor files, their hashes, case counts, coordinates and all unaffected expectations remain intact; the loader rejects a changed predecessor or unrelated replacement.

Reproducible local gates:

```sh
python3 tools/build_content.py
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
python3 docs/easy-hindi-reviews/juz-11-fresh-reread-2026-12-09/verify.py
python3 docs/easy-hindi-reviews/juz-11-fresh-reread-2026-12-09/test_review.py
python3 docs/easy-hindi-reviews/juz-11-fresh-reread-2026-12-09/test_integration.py
python3 docs/easy-hindi-reviews/juz-11-fresh-reread-2026-12-09/integration.py --verify-current-only
```

Initial local execution passed the full data verifier, all **111** then-existing structural validation tests, all **22** initial semantic mutation tests, and the **11-method** focused native run. After strengthening exact reverse underlines and details, its targeted rerun also passed **912** fresh gestures. [Initial native receipt](native-focused-initial.json) and [exact-reverse receipt](native-reverse-exact.json) preserve their separate actual input hashes; [initial data verification](verification.json) records the complete coverage and baseline failures. The later concurrent-integration sections below identify the additional controls and executions on each subsequent union.

The repository workflow additionally runs the complete bounded native suite, offline-content gates, Android packaging/lint and historical-publication replays. Execution results belong to the checks for the published commit. The final integration guard authenticates the accepted Para 10/main13 union, including its preserved Para 12 and Para 13 reviews, permits only the 17 reviewed Para 11 successor files and sealed new review evidence, and forwards every previous verification command to its exact accepted checkout. It does not overwrite earlier review records or weaken their assertions to match this edition.

### CI setup follow-up

The first CI execution stopped before launching the Android suite because the synthetic repository in the parallel-runner controls did not contain the new mandatory Para 11 transition-file input. One entry was added to that existing synthetic-input list. All **32** parallel-runner controls then passed, with every assertion and scenario unchanged. Production input hashing remains mandatory. The publication guard permits only that exact setup-line insertion as its seventeenth successor and that publication used **32** controls, including three checks for this precise boundary. [The follow-up receipt](ci-reader-setup-followup.json) records the failure, correction and unchanged test bodies.

## Concurrent Para 12 integration

The first Para 11 publication, `bc23162ac6954627a13ae898fb695ff7ebd66bf6`, passed every job in [CI run 48298203502](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/48298203502). Its native artifact was independently inspected: **286 unique methods executed exactly once, zero failures/errors/skips, all 63 batches completed, and every recorded input hash unchanged**. The artifact ZIP SHA-256 is `87e649dd5195512ed17d4ec0a326e9a1a59eb326e34136468bd99394d79717d0`.

Before the merge, PR #195 advanced main to `68ccc016017975b207af586010ec9fc87b3f62fd`. Both branches changed the Surah 11 file, but their source rows were disjoint: Para 11 changed **11:3 and 11:5**; Para 12 changed **11:6 and 11:62**. The merge retained the exact reviewed row bytes from each side, then rebuilt both generated representations. Surah 12 and all Para 12 reading records, assertions and accepted native method remain unchanged. Its `paraTwelveFreshReview` metadata still records its own edition **1.3.85**; the combined manifest and Para 11 metadata advance to **1.3.86**.

[Concurrent preservation evidence](concurrent-para12-preservation.json) compares all **170 Para 12 ayahs** against accepted main and all **151 Para 11 ayahs** against the already tested Para 11 publication. [Combined native execution](concurrent-native-receipt.json) records the targeted rerun on the combined reader and data. That integration guard authenticated **3,367 accepted files** and used accepted main as its immutable baseline, so its outside-Para-11 preservation checks also protect every Para 12 correction. That combined publication used **24 semantic mutation tests** and **37 integration tests**, with explicit controls against rolling back the incoming Hud/Yusuf changes, altering Para 12 metadata or its native method, modifying its frozen validator, or dropping inherited workflow arguments. [The data verification for that merge](verification-after-para12-merge.json) retains the original 3494c427 negative control and its 122 failing expectations. The frozen Para 12 verifier still executes in its authenticated accepted checkout; its whole-surah scope is not weakened to accommodate unrelated Para 11 changes.

## Subsequent concurrent Para 13 integration

While the combined Para 11/12 CI run was still executing, PR #197 advanced main to `2982bc64c4e4096e349ae7ce9f8e612af0803485`. Its accepted Para 13 changes affect Surahs **12–14**; our Para 11 changes affect **9–11**, so the source changes are disjoint. That second union took the incoming Surahs 12–14 unchanged, kept our reviewed Surahs 9–11 unchanged, and preserved all frozen Para 12 and Para 13 reading records and publication guards. [The second preservation receipt](concurrent-para13-preservation.json) checks every Para 11, Para 12 and Para 13 row against its correct parent.

That publication advanced the global and Para 11 edition to **1.3.87**. The accepted Para 12 and Para 13 metadata retained their original **1.3.85** and **1.3.86** editions respectively. Its guard authenticated **3,405 accepted files**, with the same 17 precisely permitted successor paths. That review had **25 semantic mutation controls** and **39 integration controls**, including exact Para 13 rollback and input-inventory checks. All 15 inherited Para 13 wrapper calls and both direct script executions retained their accepted-snapshot routing. The unchanged Para 13 semantic verifier also ran on the live combined data.

Para 13 adds a pinned fixture-successor loader for its own fixture directory; our Para 11 loader acts on a separate directory. Both helper paths and all **287 test bodies** were retained in that union. The incoming `fixture-successors.json` filename is outside the runner's existing `*cases.json` scan, so it is added explicitly to mandatory before/after input hashing. Its matching synthetic-fixture entry is also present. All existing runner controls and fixture assertions remain intact. [The second combined native receipt](concurrent-para13-native-receipt.json) records its **12-method** targeted execution, including Para 11/12 and Para 13/14 exhaustive traversals.

[Second-union data verification](verification-after-para13-merge.json) uses accepted main `2982bc64` for preservation and retains original `3494c427` as the semantic negative control. Earlier reading records and execution receipts remain as evidence of their named historical revisions; they are not rewritten to describe later inputs.

## Final concurrent Para 10 integration

PR #198 then advanced main to `0f71b7f554913a80c2bad45e7d4c341e3f794fe4`. Para 10 ends at **9:92**, immediately before this review starts at **9:93**. Surah 9 was combined by retaining each authored row's exact bytes from the appropriate accepted parent: **53 incoming Para 10 rows** and our five changed rows, **9:116, 118, 122, 124 and 127**. Both generated representations were rebuilt from that union. The merged source file's SHA-256 is `753aa7eefca73307288bcf6a22bdb70319bc5644d2921b59ea5230b500c8e29d`.

[Third preservation evidence](concurrent-para10-preservation.json) independently compares **1,806 source/export/runtime rows**: 127 Para 10 ayahs, 151 Para 11 ayahs, 170 Para 12 ayahs and 154 Para 13 ayahs. It verifies all **3,503 incoming tracked files outside the 17 permitted successors**, including all **115 frozen Para 10 files** and **66 Para 12/13 files**. The global and Para 11 edition advance to **1.3.88**; incoming review metadata retains its original edition numbers. No additional Para 11 translation or production Java change was needed for this merge.

The final guard authenticates **3,520 accepted files**, preserves all **21 inherited wrapper routes** and the accepted union's direct integration-test route, and includes **27 semantic mutation controls** and **40 integration controls**. The incoming Para 13 semantic verifier remains in the live workflow, alongside the six scoped Para 10 semantic tests. [Final data verification](verification-after-para10-merge.json) checks the final union against `0f71b7f5` while keeping `3494c427` as the original negative baseline. Its 122 failing semantic expectations and two failing connected-continuation checks remain effective negative controls.

The exact native composition preserves all **285 incoming method bodies** and all **287 method bodies** from the preceding Para 11 union, resulting in **291 distinct methods**. Para 10's inline/fixture successors, Para 13's loader, and Para 11's exact ownership/continuation paths coexist. The final `ReaderHitTest.java` SHA-256 is `845180e28fe37333db72325174396eca6b7958bd262e6825670817927ea3f7df`. [Final combined native execution](concurrent-para10-native-receipt.json) records the **30-method** selection in fresh workdirs, covering all 23 incoming focused methods, all six fresh Para 11 methods and the complete Para 11/12 traversal. It authenticates **464 mandatory inputs** plus 12 additional provenance files before and after execution.

The final combined tree also passes the complete content build, content validation and all **117 structural validation tests**. The **32 parallel-runner controls** retain every accepted assertion and scenario. This final union is published for the normal GitHub merge path after its local gates pass and GitHub's required checks are satisfied. The initial publication's complete **286-method** hosted CI pass remains evidence for that exact earlier revision; it is not relabeled as a complete 291-method execution of this later union. Hosted CI continues on the final published revision and main merge, with its actual status visible in GitHub checks.

## References and limits

Scope was checked against [QUL Juz 11 metadata](https://qul.tarteel.ai/resources/quran-metadata/68?juz=11). The repository's canonical Tanzil Arabic and attributed translation/reference material were read alongside the Hindi. The primary review reports record the exact additional sources used.

The detailed grammatical points were checked against the Quranic Arabic Corpus, including [9:118](https://corpus.quran.com/grammar.jsp?chapter=9&verse=118), [9:124](https://corpus.quran.com/grammar.jsp?chapter=9&verse=124), [9:127](https://corpus.quran.com/grammar.jsp?chapter=9&verse=127), [10:105](https://corpus.quran.com/grammar.jsp?chapter=10&verse=105), [10:15 word 32](https://corpus.quran.com/wordmorphology.jsp?location=(10:15:32)), and [10:108](https://corpus.quran.com/wordbyword.jsp?chapter=10&verse=108). For the emphatic **مَا**, the detailed grammar pages identify its function more precisely than the broad morphology label.

This is a documented AI review with independent rereadings and executable regression checks. It is not a claim of approval by a human Quran scholar or a guarantee of religious infallibility. Established interpretive choices were retained where the Arabic and notes supported them, including 9:102, 9:110, 9:115, 10:59, 10:83, 10:87, 10:88, 10:92 and 10:104.
