# Para 18: Arabic/Hindi word review and exact reader selection

Reviewed on **8 December 2026**. Publication: **Easy Hindi 1.3.59**.

## Scope and reading evidence

This review covers **23:1–118, 24:1–64 and 25:1–20**: **202 ayahs, 2,641 Arabic body words and 12 opening Bismillah words**. The canonical Tanzil Arabic text was preserved. Surah 25:21–77 and the other paras' source and generated Hindi data were preserved against the integrated publication baseline.

Two AI readers divided the complete word-level reading: `review_muminun` read all 118 ayahs of Surah 23; `review_nur_furqan` read the other 84 ayahs. Each inspected the Arabic tokens, the effective base and contextual Hindi meanings, word notes, full Hindi paragraphs, every Hindi owner, and clause and quotation boundaries. Separately, `reader_review` read every changed Surah 23 row and `root` read every changed Nur/Furqan row, then reread the requested corrections. Root also read the full Arabic/Hindi paragraphs for all 202 ayahs. This is **one complete word-level reading plus independent review of every changed row**, not two independent complete word-level readings of all unchanged rows.

`reading-ledger.json` links all 202 final source hashes to actual verse-specific reading receipts. Every one of the **142 changed rows** has a different second reviewer. Hash validation authenticates what was read; it does not turn an automated data check into a linguistic reading. Human scholarly certification is not claimed.

The initial reading began from `74f9135e608088e5083c45640a0d89f04fc62560`. While work continued, Para 14 PR #154, the Para 16 precision reconciliation PR #152, Para 20 PR #155, Para 19 PR #157, Para 22 PR #159, and then Para 30 PR #160 were merged upstream. All are integrated and preserved; the publication baseline is **`f13af502fe8d548843f4d1f4b8dbe600d68237b4`**, Git tree **`954d49e145d122ee9b1c875ec2ad08bf2934e79e`**. The earlier `7c424a4`, `3dd322c`, `452e5d3`, `da72868` and `f977b4f` baseline archives and identities remain immutable separate receipts. Earlier native evidence records the actual inputs it tested rather than being relabeled as a later run.

## What changed

| Measure | Surah 23 | Nur / Para 18 Furqan | Total |
|---|---:|---:|---:|
| Ayahs read | 118 | 84 | 202 |
| Arabic body words read | 1,050 | 1,591 | 2,641 |
| Changed source rows | 79 | 63 | 142 |
| Changed full Hindi paragraphs | 20 | 13 | 33 |
| Paragraphs with wording changes | 11 | 11 | 22 |
| Paragraphs with punctuation changes only | 9 | 2 | 11 |
| Changed effective word cards | 145 | 158 | 303 |
| Former grouped Arabic links split | 8 | 7 | 15 |
| Explicitly explained shared Hindi fragments | 30 | 28 | 58 |

All **2,641 Arabic body links are single-word links**. A tap never expands an Arabic selection to a neighboring word. Hindi grammatical expressions that genuinely represent more than one Arabic contributor have a narrow, explicitly recorded shared span and one primary reverse owner. For example, the single Hindi **हमने** can represent both first-person endings in **سمعنا وأطعنا**, while **सुना** and **और माना** remain separate. The 58 cases are individually explained in `shared-cases.json`; they are not blanket phrase grouping.

### Meaning, idiom and word ownership corrections

- **23:20:** The Hindi **हमने बनाया** repeats the creation verb from the previous ayah. It now opens **Q:23:19:W:1** instead of assigning the verb to the local tree noun. Both Hindi words are tested as continuation targets.
- **23:27:** **ज़ौजैन** and **इस्नैन** select their separate Hindi **जोड़ीदार** and **दो-दो** portions. The note distinguishes two mates from two separate pairs. Relative pronouns and their following case markers also have separate owners.
- **23:55–56:** The incomplete Hindi relative construction was repaired as a clear **जो कुछ … उससे** relationship continuing into the next ayah.
- **23:66:** **उलटे** belongs to the turning-back verb. Only the relational **पाँव** fragment is shared by the heel noun and its preposition; the direction does not attach to the preposition.
- **23:95, 23:98 and 23:102–103:** Infinitive endings and possessive markers are separated from verb stems and relative pronouns. A tap inside the Hindi suffix selects its actual Arabic contributor.
- **24:10 and 24:20:** The Arabic leaves the result of the counterfactual condition unspoken. The supplied **तो तुम मुश्किल में पड़ जाते** was removed from the main text and the ellipsis is explicitly explained in the note.
- **24:27–28 and 24:33:** The Hindi negative in **जब तक … न** belongs to the until construction. The following positive Arabic verbs are no longer taught as if they themselves contained a negative.
- **24:30–31:** Gaze nouns, possessives and the lowering verb have individual links. The limiting **मِن** has its own literal **में से** card and an explicit note explaining the narrow contextual sharing of **नीची**. The note expressly rejects treating **नीची** as its literal meaning.
- **24:31:** The two nephew expressions were expanded to the natural **अपने भाइयों के बेटों** and **अपनी बहनों के बेटों**, allowing each Arabic kinship noun to select its precise Hindi portion.
- **24:40–41:** The negative/near construction shares only **मुश्किल से**. Each creature's own prayer and glorification are distinguished from the object of glorification; the possessive tasbih note was corrected.
- **24:55 and 24:61:** Succession is retained in **استخلف**; **इस** and **के बाद** have separate owners. Kinship cards retain their attached possessive pronouns, and **जिनकी चाबियाँ** separates the relative **जिन** from the possessive **की**.
- **25:2, 25:16 and 25:19–20:** The relative **वही है जिस** and ownership **की** are separate. Eternal residence stays with its governing provision clause. The speaker/recipient change, negative/exception scope and explicit certainty markers are preserved and explained.

Attached pronouns, conjunctions, emphasis and contextual auxiliaries were checked throughout the complete assigned reading. The detailed before/after records are in `muminun-changes.json` and `nur-furqan-changes.json`.

### Clause and quotation behavior

The published reader has **407 clauses** in this para. Corrected punctuation and visible notes retain dependencies such as **23:45–46**, **23:55–56**, **23:57–61**, **24:14–15**, **24:23–24**, and **24:36–38**. Speech tests cover both continuing quotations and quotations that close in the middle of an ayah: **23:99–100** closes before **हरगिज़ नहीं!**, and **25:7–8** closes before a separate accusation begins. The full **24:54** instruction remains within the speech introduced by **कहो**.

A production reader bug was also fixed: a populated word note previously hid a distinct clause explanation. `LinkedAyahTranslation.learningNote()` now shows both, deduplicating an explanation already contained in the other. The native clause regression actually taps the expected Arabic word and checks the required explanation in the **visible TextView**, in both layouts at both widths. Checking only the stored clause field would not have caught this bug.

## Independent expectations and verification

| Reviewed expectation | Count |
|---|---:|
| Exact complete Hindi highlights | 157 |
| Independently specified primary Hindi-to-Arabic targets | 171 |
| Exact base/context meanings and required notes | 205 |
| Exact clause boundary cases | 60 |
| Required visible clause-note excerpts | 67 |
| Quotation-boundary cases | 14 |
| Previous-ayah continuation case | 1, containing 2 Hindi targets |
| Documented shared Hindi fragments | 58 |

The full traversal covers **2,641 body Arabic targets plus 12 opening targets**, and **5,455 local Hindi body targets plus 36 opening Hindi targets** per width/layout. The two previous-ayah Hindi targets are checked separately for the exact remote word identity, tap/hold callback behavior, cleared stale selection and pin state. Widths are **360 px and 510 px**, with collapsed and expanded Hindi layouts. Arabic reselection starts from a different selected word as well as a clear state.

The native environment is **Robolectric Android API 35**, running the production Java reader and real `MotionEvent` touch paths. It is an Android framework simulation, not a physical-device or booted-AVD test. The retained full suite has **180 test methods in 49 bounded batches**: all 174 accepted-main method identities plus six Para 18 additions, including all five accepted Para 22 checks. Historical Para 17–20 fixtures retain all **1,527 accepted-main identities in their original order**, including the 11 cases added by the accepted Para 20 review and the 17 cases added by the accepted Para 19 review; 34 Para 18 expectations were manually reconciled with these reviewed corrections. Their former and replacement values and reasons are recorded in `legacy-case-corrections.json`.

### Reproducible evidence

- `tests/baseline-native/` contains an executed negative control on the original data. It failed as expected at **23:27, word 17, 360 px**, where the selected Arabic group ended at word 18. This is recorded as a failure that demonstrates the bug, never counted as a passing test.
- The final focused native receipt, compressed Maven output, Surefire XML and production-input hashes are stored under `tests/` by the native runner. Any attempt whose inputs changed during execution is retained separately and is not used as the final exact-input pass.
- `tests/local/receipt.json` records commands, exit codes, durations and compressed-log hashes for the retained review gates. The new Para 18 verifier checks the publication baseline, all preserved inputs, source/export/runtime scope, exact ownership, the complete reading ledger and independent expectations.
- The **15 mutation controls** reject wrong Arabic neighbors, Hindi primary owners, base/context/note meanings, clause boundaries, unlinked Hindi, wrong previous-ayah targets, altered content outside this para, changed historical cases, ambiguous short-particle anchors, unknown publication predecessors and swallowed quotation boundaries.

Before the latest main integration, the final focused local native receipt recorded **8/8 selected methods passed, zero failures/errors/skips, Maven exit 0, and all 270 captured inputs unchanged**. It includes the full Para 18 traversal and the historical Para 17–20 fixture sweep. All **95 Hindi validation tests**, all **19 retained/new review-gate commands**, and the final core/corpus/source checks also passed locally; their actual output is retained in `tests/local/`.

The first full CI run subsequently found one older hard-coded oracle in `reviewedJuzTenToTwentyPhrasesKeepCompleteMeanings`: it still expected **पहले भी** for **23:83 word 6**. The reviewed source assigns the shared temporal **पहले** to words 6/7 and contextual **भी** only to word 7. That oracle now checks the exact **पहले** fragment, and a paired word-7 oracle protects **पहले भी**. This is an expectation correction with no production or translation change. The earlier focused receipt predates this small harness-only follow-up; the final PR CI authenticates the current harness.

After integrating accepted main `3dd322c`, a fresh focused native run passed **5/5 methods, zero failures/errors/skips, with every captured input unchanged**. It exercised the complete Para 15/16 traversal at both widths, the current precision literal/reverse/card fixtures and continuations, and the repaired historical oracle. Exact output and input identities are in `tests/integrated-native/`. This focused preflight supplements the required full 175-method CI run. The integrated publication also passed all 95 Hindi validation tests, 21 native-runner controls, 17 live review-gate commands, 10 new adapter controls, and the unchanged replayed precision/original review gates with their 36 and 20 controls. Actual review-gate output is retained in `tests/integrated-local/`.

The required GitHub workflow is [Verify offline content](https://github.com/sundamunda299-rok/quran-app-advance/actions/workflows/verify-offline-content.yml). Its jobs run the full native suite, all Hindi and retained review tests, offline content/core/Hadith checks, Debug APK, Release APK, core/debug/release lint, and Release AAB. The PR's checks and their uploaded artifacts are the authoritative record of the exact tested commit; this report does not substitute a requested check for an executed one.

### Run the Para 18 checks

```bash
python3 tools/build_easy_hindi.py
python3 docs/easy-hindi-reviews/juz-18-deep-review-2026-12-08/verify.py
python3 docs/easy-hindi-reviews/juz-18-deep-review-2026-12-08/test_review_gate.py
python3 docs/easy-hindi-reviews/juz-18-deep-review-2026-12-08/test_prior_review.py
python3 docs/easy-hindi-reviews/juz-18-deep-review-2026-12-08/prior_review.py
python3 tools/build_content.py
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
```

The full native runner, pinned Android/Maven dependencies and packaging commands are specified in the existing workflow and `docs/easy-hindi-reviews/native-reader/`. No production network dependency was added.

## Sources and preservation

The original Arabic comes from `source-vault/tanzil/quran-uthmani.txt`. The Surah 23 reader compared every paragraph with `source-vault/translations/english_saheeh.json`, with targeted comparison of the repository's Omari Hindi and Jalandhari Urdu translations. Targeted external morphology and interpretation checks are documented in `muminun-reading.json` and `nur-furqan-sources.json`, including:

- [Arabic Corpus, 23:20](https://corpus.quran.com/wordbyword.jsp?chapter=23&verse=20), [23:27](https://corpus.quran.com/wordbyword.jsp?chapter=23&verse=27), and [23:66](https://corpus.quran.com/wordbyword.jsp?chapter=23&verse=66).
- [Arabic Corpus, 24:30](https://corpus.quran.com/wordbyword.jsp?chapter=24&verse=30), [24:40](https://corpus.quran.com/wordbyword.jsp?chapter=24&verse=40), [24:41](https://corpus.quran.com/wordbyword.jsp?chapter=24&verse=41), [24:55](https://corpus.quran.com/wordbyword.jsp?chapter=24&verse=55), and [25:20](https://corpus.quran.com/wordbyword.jsp?chapter=25&verse=20).
- Quran.com comparisons for [24:10](https://quran.com/24/10), [24:20](https://quran.com/24/20), [24:26](https://quran.com/24/26) and [24:33](https://quran.com/24/33), and the [Ibn Kathir note on 23:67](https://quran.com/al-muminun/67/tafsirs/en-tafisr-ibn-kathir).

The frozen baseline archive and identity authenticate **all 2,079 tracked accepted-main files**, reconstructing their fixed Git tree from modes and Git blob identities as well as checking SHA-256. `tools/para18_publication.py` lists **18 exact predecessor/successor transitions** for the scoped data publication, retained-test integration and visible-clause-note fix. Unknown predecessor hashes do not inherit authorization. Historical receipts and the integrated Para 14/16/17/19/20/22/30 work remain intact.

The accepted Para 16 precision and Para 22 gates bind the 174-method accepted publication and cannot directly accept the later 180-method reader and successor edition. `prior_review.py` first authenticates every live accepted-main input and the 18 permitted transitions, reconstructs the exact accepted `f13af50` snapshot, and runs its **unchanged precision verifier, all 36 mutation controls, historical replay of the original deep review, and the unchanged Para 22 verifier with all 11 controls**. It checks the live checkout again afterwards. All nine live Para 16, nine live Para 20 and twelve live Para 22 source/export/runtime files, every inherited fixture and reading record, and the upstream verifiers and controls remain byte-identical to accepted main. The production native suite continues to use the **live merged app**, including Para 16's corrected 5,903 local Hindi targets and Para 18's 5,491 targets; no native test is replaced by historical replay.

The publication chain applies the accepted Para 16, Para 17, Para 14, Para 16 precision, Para 20, Para 19, Para 22, Para 30 and Para 18 transitions in chronological order. Both Para 16 audit generations have distinct manifest keys; the precision audit is not silently overwritten by the earlier word-review audit. Full checkout authentication and historical replay run **before SQLite regeneration**, preserving upstream's treatment of host-dependent SQLite serialization. The subsequent existing core and corpus checks validate the rebuilt pack and its manifest together.

The second integration retains the accepted Para 20 neutral-verb behavior for exactly three explained Hindi regions, separately from Para 18’s exact previous-ayah continuation. It retains all 1,510 accepted literal-case identities while changing only the 34 previously reviewed Para 18 expectations. The unchanged Para 18 readings and source rows are not relabeled as a new semantic reading merely because the publication baseline advanced.

After the Para 20 integration, a fresh API 35 preflight passed **4/4 methods with zero failures/errors/skips and unchanged inputs**: complete Para 18 and Para 20 traversals, all 1,510 historical literal/reverse cases, and the corrected older hard-coded oracles. Para 18 retained 5,491 local Hindi targets and Para 20 5,391 at each width/layout; all 48 neutral supplied-verb gesture checks passed. The exact native evidence is in `tests/para20-integration-native/`. All **96 Hindi tests**, **17 live review-gate commands**, **10 adapter controls**, and the unchanged precision/original gates with their **36 and 20 controls** passed. Their actual logs are in `tests/para20-integration-local/`; these focused results supplement the final complete GitHub run.

The third integration preserves Surah 25 by its exact juz boundary: rows 25:1–20 are the frozen Para 18 reading, and rows 25:21–77 are the accepted Para 19 review. All three source/export/runtime layers are checked against those separate identities. All accepted Para 19 rows in Surahs 26/27 remain intact, and its five exact previous-ayah continuations have a separate closed inventory beside Para 18’s continuation and Para 20’s neutral verbs. Its single-word Arabic ayah correctly uses only the clear selection state, because no different seed word exists; all multiword Para 18 ayahs retain both selection states.


### Para 19 integration verification and historical full CI

After integrating accepted main `da72868e700a417f613155590fb3a2441bf17ccb`, a fresh API 35 preflight passed **5/5 methods, with zero failures/errors/skips, exact selected-method coverage and all 279 input hashes unchanged**. It ran from **05:48:25 to 05:50:23 UTC on 8 December 2026**. The five methods cover complete Para 18 and Para 19 traversal, Para 18's continued verb, the merged independent Para 17–20 cases, and the older hard-coded phrase oracles. Raw receipt and input bytes, plus gzip copies of the Maven log and Surefire XML, are in `tests/para19-integration-native/`.

Para 18 retains **5,491 local Hindi targets** per width/layout and all **2,653 Arabic reselection targets**. Para 19 passes **339 ayahs, 2,611 body Arabic targets, eight opening Arabic targets and 5,680 local Hindi targets** at each width/layout, with singleton owners throughout. Its two independently checked Bismillah openings and all five previous-ayah continuation cases passed. Para 18's separate continuation test passed all **16** tap/hold gestures. At each width, the merged legacy suite passed **1,527 Arabic selections, 13,876 Hindi tap/hold checks and 3,208 independently specified reverse checks**. The one-word Para 19 ayah retains the upstream clear-state-only exception; no impossible different-word reselection is claimed for it.

The current integration also passed **96 Hindi validation tests**, **17 live review-gate commands**, **10 adapter controls**, and the unchanged replayed precision/original review gates with their **36 and 20 controls**. The 17 gate logs and their receipt, the adapter/replay logs, and the baseline-refresh metadata are preserved in `tests/para19-integration-local/`. The 96-test result was executed and observed in the tool transcript (20.015 seconds); no local log was saved for that execution, and none has been reconstructed or substituted. Original execution timestamps, paths and hashes in the copied receipts remain unchanged.

The preceding Para 20 integration completed its full GitHub workflow successfully: [run 47993222721](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/47993222721), head `ffc058577cbf65f1ba74f1a0799ae96af0ed1b87`, exact tree `1fca9db73826d805aedd82146bf3d67dcf583c74`. Its reader artifact proves **175/175 methods in 48 batches, with zero failures/errors/skips**, verified independently from every raw XML and Maven log. The independent audits authenticated all recorded input hashes; the second additionally proved the complete 279-path inventory and the actual synthetic checkout tree. The original 240,190-byte ZIP and both audit reports are preserved under the explicitly historical `tests/para20-full-ci/` directory. That run predates the Para 19 integration; it is retained as evidence of its actual tested head and is not relabeled as the complete run of the later union.


### Para 22 accepted-main integration

A fourth accepted-main update, Para 22 PR #159, arrived while the preceding combined reader CI was still running. The Para 18 source/export/runtime files remain byte-for-byte identical to the frozen `3a627734` candidate. All twelve accepted Para 22 files, all its reading records, fixtures, verifier and controls are preserved exactly. The combined Hindi edition is **1.3.58**, retaining the Para 22 audit's actual **1.3.57** publication identity.

The complete live native inventory is the exact union of **174 accepted-main methods plus six Para 18 methods: 180 methods in 49 batches**. The input inventory grows only by Para 22's seven authored case files, to **286 paths**. Single-word ayahs retain the required clear-state check; alternate-state selection is exercised only when a distinct seed word exists. The Para 19/22 log wording now describes eligible targets instead of claiming an impossible alternate selection for a single-word ayah.

The authenticated replay requires all five unchanged inherited commands: Para 16 precision verification, its 36 controls, its original-review replay, and Para 22 verification and all 11 controls. Exact live authentication before and after replay protects every Para 22 layer and fixture, while the full native suite exercises the actual combined renderer. Adapter controls explicitly reject live Para 22 source/export/runtime/fixture/reading/gate corruption and require either Para 22 command's failure to propagate.

Before this update, the `3a627734` verify job in [run 47998039702](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/47998039702) passed all **284 Python tests**, including **96 Hindi tests**, all **163 core checks**, the offline corpus/Hadith checks, and all four build/lint phases. Its lint output had zero errors and the same 45 prior warnings per app variant. This records that earlier generation's executed result; the newer 180-method publication requires its own complete workflow.

The fresh Para 22 integration preflight passed **7/7 methods**, with zero failures/errors/skips and all **286 input hashes unchanged**, in 86.1 seconds. It exercises complete Para 18 and Para 21/22 traversal plus all five new Para 22 methods. Para 18 retains **5,491 local Hindi targets and 2,653 Arabic reselections** at both widths/layouts; Para 22 retains **5,494 local Hindi targets** and singleton Arabic owners. Its new checks passed all 101 literal cases per width, 100 reverse cases/400 gestures per width, 42 visible card cases, 112 neutral-fragment gestures and 16 exact continuation gestures. Actual receipt, inputs and compressed Maven/XML evidence are in `tests/para22-integration-native/`.

The current edition also passed all **96 Hindi tests** in 19.704 seconds, the **10 adapter controls**, and the unchanged inherited precision/original/Para 22 controls with **36, 20 and 11 tests** respectively. Actual raw logs and refresh metadata are retained in `tests/para22-integration-local/`; these focused checks supplement the required complete 180-method CI.

All **17 live review-gate commands** also passed on the Para 22 union. Their exact logs and `live-gates-receipt.json`, together with the independent 2,077-file/18-transition preservation proof, are stored in `tests/para22-integration-local/`. The independent native-body comparison preserved all five Para 22 tests and its neutral helper exactly; 233 of the prior 236 Java methods/helpers are byte-identical, with the other three matching only the necessary scope/neutral/reselection-summary integration.


### Para 30 accepted-main integration

Accepted Para 30 PR #160 advanced main to `f13af502fe8d548843f4d1f4b8dbe600d68237b4` while the preceding reader CI was running. The fifth integration preserves all 111 Para 30 source/export/runtime files, its three revised Para 29/30 fixture sets, new dependent-clause Hindi regression and publication archive/helper. All nine Para 18 source/export/runtime files remain unchanged from the preceding `7f5c42f` candidate. The combined Hindi edition is **1.3.59**, retaining Para 30's actual audit edition **1.3.58** and Para 22's **1.3.57**.

Native coverage remains **180 methods in 49 batches with 286 input paths**. The native merge adds only Para 30's accepted singleton and eligible-reselection guards while retaining all earlier scopes and the single-word precondition. Accepted Para 30 changes are replayed through the chronological publication chain before the exact Para 18 successor. All five unchanged inherited replay commands remain required, with additional adapter corruption cases for Para 30's content, three fixture sets, helper and archive.

The preceding `7f5c42f` verify job in [run 48001137575](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/48001137575) passed **295 Python tests**, **96 Hindi tests**, **163 core checks**, all corpus/Hadith checks and all four build/lint phases; lint had zero errors and the same 45 previous warnings per app variant. That records the actual preceding generation. The new accepted-main union requires its own complete CI; subsequent local checks and final results are recorded in the PR and its exact-head workflow, without relabeling earlier receipts.
