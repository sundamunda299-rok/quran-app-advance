# Para 4: fresh Arabic/Hindi reading and exact native taps

Review date: **2026-12-10**. Reading starting commit: **c83ce2e6da8cac3f3982211cea2a14fb8cf67980**. Final integration accepts concurrent main **98e6cf06ce63ec8a159b5c8fe101aa52b9c3d915**, which merged Para 2 in PR #206 and includes the earlier Para 6 merge in PR #205. Easy Hindi edition: **1.3.96**.

The app's immutable Tanzil Juz table defines Para 4 as **3:93–200 and 4:1–23**: **131 ayahs and 2,506 body words**, plus the four opening Bismillah words at Surah 4. This review follows those app boundaries. It does not change the Arabic, archived translations, other paras, or the 4:23–24 continuation.

## Reading coverage and decisions

Every ayah received two complete readings by different AI reviewers. Reading included the Arabic, main Hindi, summary, every effective base/context meaning and teaching note, every source clause note, and primary/shared Hindi owners traced in both directions. Reading was performed on the actual source and generated rows; a token inventory or automated semantic score was not treated as a reading. Truncated output was reopened before recording coverage.

| Range | Ayahs | Body words | First reader | Independent second reader |
| --- | ---: | ---: | --- | --- |
| 3:93–146 | 54 | 846 | root | reference_audit |
| 3:147–200 | 54 | 1,058 | read_ali_imran_late | root |
| 4:1–23 | 23 | 602 | reference_audit | read_ali_imran_late |

All changed rows were then cross-read. The exact coverage and per-ayah receipts are in `reading-coverage.json`, the two `root-*-reading.json` files, `imran-first-independent-reading.json`, `imran-late-first-reading.json`, `nisa-first-reading.json`, and `nisa-independent-reading.json`.

The accepted result changes **31 source ayahs**, **7 main paragraphs**, **1 summary**, and **51 effective word cards**. Source, expanded export and compact Android data have the same 31 changed ayah identities. Full before/after card text, reasons and canonical source-row hashes are recorded in `reviewed-changes.json`.

### Main Hindi corrections

| Ayah | Change and reason |
| --- | --- |
| 3:96 | Put **सारी दुनिया के लिए** before **राह दिखाने वाला** for natural Hindi order. All meanings remain present. |
| 3:111 | Say **तुम्हें पीठ दिखाकर भागेंगे** so the second-person object in يُوَلُّوكُمُ is expressed. Keep **पीठ** on the separate ٱلْأَدْبَارَ word. |
| 3:122 | Say **दो दल हिम्मत हारने के क़रीब थे**. This expresses approaching loss of courage without claiming it happened. The complete final sentence about believers trusting Allah is retained. |
| 3:149 | Move **तुम** beside **अगर**, giving **अगर तुम इनकार करने वालों की बात मानोगे**. |
| 3:185 | Say **तुम्हें तुम्हारे कामों का पूरा बदला दिया जाएगा** for natural order while retaining the separate subject, reward and recompense meanings. |
| 4:6 | Clarify إِسْرَافًا as **फ़िज़ूलख़र्ची करके**; the separate haste word still owns **और जल्दी-जल्दी**. |
| 4:11 | Replace **फ़ायदे में ज़्यादा क़रीब** with **ज़्यादा फ़ायदेमंद**. The literal proximity sense remains in أَقْرَبُ's base/note, and benefit remains on نَفْعًا. Inheritance fractions and conditions are unchanged. |

The 3:97 summary replaces **सामर्थ्य** with **ताक़त और साधन**, retaining the ability condition for Hajj.

### Exact word ownership and cards

- **3:100, 3:186, 4:19:** Split the Hindi resumptive pronouns from the adjacent preposition/quantifier: **उन + में से**, **उन + से**, and **उस + में से कुछ**. No space is inserted inside **उनमें**, **उनसे**, or **उसमें**. Arabic relative words own their corresponding pronouns.
- **3:152:** مَا owns the reference **उसके** to the described event. أَرَىٰكُم owns **उसने तुम्हें … दिखा दिया**. The temporal phrase retains its separate **बाद**.
- **3:158:** The emphatic prefix in لَإِلَى owns **ज़रूर**; the gathering verb owns **इकट्ठे किए जाओगे**. Its literal base is **ज़रूर ... की ओर**.
- **3:142 and 3:188:** Hindi **ही** in **ही नहीं** belongs with the negative construction. It is no longer selected as part of the independent testing/doing verb.
- **3:180:** The relative-person ending **वाले लोग** belongs to ٱلَّذِينَ; **कंजूसी करने** belongs to the verb.
- **3:133, 3:173, 3:188, 3:193, 3:199 and 4:12:** Record genuinely shared comparison, relative, subject, case or preposition fragments. Keep each noun/action separate. Examples include **जितनी है**, **जिनसे**, **किए**, **हमने**, inherited **पर**, and the **किसी / की** shared by the two alternative nouns in 4:12. Reverse selection retains the explicitly reviewed primary owner instead of selecting a neighbor opportunistically.
- Clarify standalone guidance, possessive, conjunction and discontinuous cards in **3:101, 3:106, 3:118, 3:156, 3:166, 3:169, 3:178, 3:180, 3:188, 3:195, 3:198, 3:199 and 4:7**. Base meanings remain distinct from idiomatic contextual phrases.

The final content has **385 compiled clauses**, **2,975 lexical Hindi segments**, and **59 shared Hindi segments**. Real many-to-many translations remain where a separate Hindi division would be misleading. Every Arabic body word has lexical Hindi coverage and its own nonempty base/context/note triplet.

Five already explained Hindi insertions remain deliberately neutral: **उनसे कहा जाएगा** at 3:106; **यह बँटवारा** at 4:11 and 4:12; and the supplied **और** and **उनकी बेटियों से निकाह करने में** at 4:23. They do not translate a separate Arabic word. The tests require the exact ayah, clause range, text and explanation, and verify that touching them does not select an unrelated Arabic word.

## Validation

The focused verifier regenerates each reviewed row in memory, compares every source/export/runtime result, checks all **2,506 base/context/note triplets**, protects the canonical Arabic and opening data, and verifies **735 adjacent layer rows** outside Para 4 are identical to the accepted baseline. Original source encoding is preserved at one ayah per line, including byte-identical untouched source lines.

Independent expectations contain **40 exact Arabic-to-Hindi selections, 43 Hindi-to-Arabic cases, 30 explicit word-card cases, 9 complete-clause cases and 5 neutral cases**. They were authored from the readings, not generated from the same owner arrays under test. Thirty reverse cases additionally assert the complete shared-owner set. Negative controls deliberately corrupt scope, notes, mappings and the publication evidence to verify rejection.

Native execution uses **Android API 35, Robolectric 4.16.1 and native graphics** with the production reader/store classes. Both **360 px and 510 px** widths exercise collapsed/expanded Hindi, fresh selection and reselection, and actual touch/long-press events. The complete Para 4 traversal covers **131 ayahs, 2,506 body plus 4 opening Arabic targets, and 5,576 Hindi targets per width**. Target count changes from 5,574 are accounted for: 3:100 +1, 3:111 +1, 3:186 +1, 4:11 −2, and 4:19 +1.

The focused suite also exercises **244 explicit reverse tap/hold checks per width**, **72 clause-boundary taps**, **280 neutral no-op checks**, and all Android-loaded card triplets. The full current native inventory retains every method from the accepted concurrent main and adds six: **325 → 331**, with none removed. This includes all four Para 2 methods and all four Para 6 methods from the concurrent reviews.

Execution evidence is stored under `tests/`:

- `verification-results.json`: final source/fixture verification and all 14 exact predecessor/successor assertions.
- `native-focused-result.json`: the focused API 35 run and complete Para 4 traversal.
- Compressed logs/XML preserve the underlying tool output.

The completed local focused run passed **7 tests with zero failures, errors or skips**. All **117 existing Hindi validation tests**, **21 native-runner control tests** and **32 parallel-runner control tests** passed, and the complete offline pack rebuilt successfully. The **full 331-method current native suite and Android package build are required CI gates before merge**; their complete results, fingerprints and logs are published by the repository's [verification workflow](https://github.com/sundamunda299-rok/quran-app-advance/actions/workflows/verify-offline-content.yml). This report does not label a partial local full-suite run as a completed result.

After the earlier Para 6 concurrent-main reconciliation, the Para 4 focused suite was rerun on that merged harness: **7/7 passed in 89.07 seconds**. A separate Para 6 preservation run also passed **5/5 in 139.4 seconds**, including its full 110-ayah traversal at both widths, all 2,503 Android-loaded cards and its independent literal/reverse/card expectations. Both runs had zero failures, errors or skips; their separate evidence is retained under `tests/`.

Reproduce the content checks from the repository root:

```sh
python3 tools/build_easy_hindi.py
python3 docs/easy-hindi-reviews/juz-04-fresh-reread-2026-12-10/verify.py
python3 tools/test_easy_hindi_validation.py
python3 docs/easy-hindi-reviews/juz-04-fresh-reread-2026-12-10/test_review.py
python3 docs/easy-hindi-reviews/juz-04-fresh-reread-2026-12-10/test_integration.py
python3 docs/easy-hindi-reviews/juz-04-fresh-reread-2026-12-10/integration.py
```

Use the shared `native-reader` preparation and full runner documented in its README for Android execution. The original CI dependency/bootstrap, SDK and package-build steps remain in the workflow.

## Earlier evidence and concurrent work

No old review JSON or receipt is overwritten. Fourteen explicit historical assertion successors are needed for the reviewed prose/ownership changes in **3:122, 3:142, 3:149, 3:185 and 3:188**. `native-fixture-transitions.json` records the exact old/new cases; original file hashes, lengths, indices, fields and Arabic identities are checked. Every original assertion still runs. Both independent reviewers approved the transitions; see `inherited-fixture-transition-review.json` and the two integration review receipts.

The final integration gate authenticates the accepted **3,969-file** concurrent-main tree, exact allowed successors, new evidence and native inventory. It executes the original accepted offline commands from a separate, authenticated copy of that tree and also executes the live current content checks, all 117 existing Hindi validation tests, pack checks and current native suite. A historical check is not silently interpreted as a check of changed content. The old command bodies and arguments remain exact. The sealed publication rejects changes outside the explicitly reviewed scope.

The existing parallel-runner controls construct a small synthetic repository. Its setup list includes all five required Para 4 source/export/transition paths. Concurrent main already provides the shared Surah 004 paths; the union adds only Surah 003 source/export and the Para 4 transition path. The integration gate permits exactly that three-line insertion in `juz-26-main-integration-2026-12-09/test_parallel_reader.py` as the thirteenth successor file; every pre-existing line and test assertion remains identical to the accepted concurrent-main baseline. The runner still requires all real inputs, and all 32 controls execute. Historical replay uses the original test file from its accepted tree.

The concurrent merge changed 88 Para 6 source/runtime rows, disjoint from our 31 changed Para 4 rows. An independent comparison of all 340 source/export/runtime chapter files confirmed that all 131 Para 4 rows still match our reviewed result, all other rows match accepted `c438…`, and the incoming Para 6 evidence remains intact. The 87 expanded Para 6 deltas differ from its 88 source/runtime deltas only because its 4:148 edit changes a group note not represented in the expanded row. See `concurrent-main-data-review.json` for the exact identities and counts, and `concurrent-main-technical-review.json` for the independently checked native/helper/workflow union. The original `c83…` reading and inherited-fixture lineage remain explicitly historical. That first reconciliation used `c438…`; the final accepted integration baseline is now `98e6…` after Para 2 merged.

The starting tree is deliberately fixed. If `main` advances before merge, reconcile the new accepted baseline and review/verify its exact successors. Never restore another para's new work to satisfy an older fingerprint. Merge with an expected head SHA after current CI is green.

### Shallow CI parent checkout correction

The first combined CI run, [48421349002](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/48421349002), stopped before offline validation in all three non-native jobs. The accepted Para 6 parent `c83…` was successfully fetched into the live shallow checkout, but its unchanged `git clone --shared --no-checkout` helper could not check out that separately fetched commit. A detached shallow Git 2.56.1 reproduction confirmed the exact failure and the correction: pin the fetched commit to the job-local `refs/heads/accepted-para6-parent` before invoking the original helper. An arbitrary non-head ref did not fix the failure.

The extended reproduction also checks older commits fetched before that parent, because the original offline replay reads those historical trees. Pinning only the parent permits its checkout but leaves three of the source's ten objects unavailable in the small fixture. Explicitly setting the standalone clone's standard Git object-store alternates file to the live checkout restores access to all ten objects, including every separately fetched commit, tree and file. Both checkouts retain their exact HEAD/tree/bytes and the source remains shallow.

The workflow adds the local parent reference before the helper and the explicit shared-object path after it in both parent-preparation blocks. The helper, accepted parent commit/tree, all 30 incoming Para 6 files, offline command bodies and native tests remain unchanged. The scoped workflow guard requires exactly those four inserted lines. The portable reproduction script, results and independent follow-up are retained with this review. No reference is pushed to the remote repository. This bootstrap failure is not reported as a completed offline or packaging check; the repaired head requires a fresh full CI run.

## Full verification job budget

Run [48423814015](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/48423814015), for head `e5e3fda1c467a41d65c2cac98f779e7747530c35`, completed the full native suite: **327/327 exact methods in 69 batches, zero failures/errors/skips, and 527 unchanged inputs**. Its artifact ZIP was independently authenticated against GitHub SHA-256 `77b0879028e1dac18a1fa6142aa445d92998f4a5eee6b4e62de387528ed82f6a`. Both historical replay jobs also succeeded.

The separate `verify` job reached its configured 60-minute whole-job budget and was cancelled during the inherited offline replay at **2026-12-09 23:47:18 UTC**. Its last completed 14-test batch passed; the next accepted `tools/build_content.py` invocation was interrupted. Android debug/release packaging and lint were consequently skipped. This cancelled job is not a completed validation result.

Only `jobs.verify.timeout-minutes` is increased to **120**. The scoped guard requires the exact unique original `verify` header before applying this one-value replacement. The native and historical jobs retain 60-minute budgets. All commands, assertions, replay bodies, source/data files, production code and native methods remain unchanged. The refreshed publication and six integration controls authenticate this limited operational correction; a fresh complete CI run on its final head is required before merge.

## Second concurrent-main integration: Para 2

While the final checks for `759f41ca051b999e2b42735bfe150d4e5975e709` were running, PR #206 merged into `main` as **98e6cf06ce63ec8a159b5c8fe101aa52b9c3d915**, tree **63f6c91ad563326af5a0b7c71777b57577ae3e87**. The final union accepts all **3,969** files of this new baseline. Para 2 changes Surah 002; our 31 reviewed Para 4 rows are in Surahs 003/004. All incoming Para 2 and Para 6 rows, their complete metadata blocks and all **50** new Para 2 evidence files are retained. The global edition advances to **1.3.96**, while the incoming Para 2 review retains its historical edition **1.3.95**.

The shared reader retains all **325** incoming tests and adds exactly the same six Para 4 tests, giving **331**. The expectation loader composes both independently reviewed sets of exact fixture transitions; it keeps the original fixture files and all test assertions. The live gate also calls the unchanged incoming Para 2 semantic verifier on its **111 ayahs and 2,579 word cards**, in addition to the unchanged Para 6 preservation checks. This is preservation testing, with no new reading credit claimed for other paras.

The incoming workflow already contains a separately tested standalone snapshot helper and a 120-minute verify budget. Both are kept exactly. The older Para 4 branch's four bootstrap lines are therefore superseded by the accepted incoming helper. The final workflow authenticates and replays the incoming workflow bodies verbatim from the exact `98e6…` checkout, then validates current Para 4 data. No inherited command, assertion, native test, build phase or lint phase is removed.

The earlier focused/full-native results above remain evidence for their explicitly named historical heads. On the combined Para 2/4/6 harness, eight focused native methods passed with zero failures/errors/skips in **42.520 seconds** of XML suite time (**40.713 seconds** summed test-case time; **54.819 seconds** total). They exercise both fresh reverse/card branches and all 14 Para 4 plus one Para 2 inherited fixture transitions. All **532** captured inputs and **38** prepared files remained unchanged. All **117** global validation tests, six scoped review controls, the positive integration gate and six integration controls also passed on the union. Complete **331-method** CI and Android packaging/lint remain required on the final union before merge. Independent data and technical preservation receipts are recorded as `concurrent-main2-data-review.json` and `concurrent-main2-technical-review.json`.

## References and limits

The canonical Arabic and stored reference translations are unchanged. Review references include `source-vault/tanzil/quran-uthmani.txt`, the archived Hindi Omari and English Saheeh translations, and targeted primary-source checks documented in the reading receipts. Useful targeted checks include [3:122 hammat morphology](https://corpus.quran.com/wordmorphology.jsp?location=(3:122:2)), [3:122 full context](https://quran.com/ali-imran/122), [3:158 emphatic prefix and gathering verb](https://corpus.quran.com/wordbyword.jsp?chapter=3&verse=158), [4:6 full context](https://quran.com/an-nisa/6), and the separate [4:19:14 partitive](https://corpus.quran.com/wordmorphology.jsp?location=(4:19:14)) and [4:19:15 relative pronoun](https://corpus.quran.com/wordmorphology.jsp?location=(4:19:15)). Existing documented interpretation choices and cross-ayah continuations were preserved.

This records two complete AI readings and real native test execution. It does not claim review by a human Quran scholar or a test on a physical phone. A native test can prove the implemented selection/card behavior, not independently establish a translation's religious authority.
