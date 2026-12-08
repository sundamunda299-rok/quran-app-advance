# Para 24: complete word, Hindi and reader review

Review date: **2026-12-08**. Edition: **1.3.64**.
Only **39:32–75, 40:1–85 and 41:1–46** were edited for this review.
Two independent AI reviewers each read the entire range, then cross-reviewed all changed rows. All 175 reviewed Para 24 row objects remain unchanged. Accepted main advanced through `6a36f6e8` (Para 29), `3550508d` (Para 25), `2613a2d9` (Para 23), and `c0197189` (Para 26) during successive final CI runs. The first three integrations passed their complete 189-, 193- and 193-method GitHub suites, with packaging and lint. The current integration preserves exact accepted `c0197189`, including its additional Para 26 continuation test. Surah 39 rows 1–31 retain accepted Para 23 and rows 32–75 retain this review; Surah 41 rows 1–46 retain this review and rows 47–54 retain accepted Para 25. Historical receipts remain tied to their own trees. The complete **194-method suite** and packaging must pass on the final combined tree before merge.

## Coverage and resulting changes

| Range | Ayahs read by each reviewer | Arabic body words |
|---|---:|---:|
| 39:32–75 | 44 | 651 |
| 40:1–85 | 85 | 1,219 |
| 41:1–46 | 46 | 650 |
| **Total** | **175** | **2,520** |

The two surah openings contribute another **8 Arabic words**. The reviewed Hindi contains **5,291 body touch targets**, plus **24 opening targets**, in each width/layout. Every canonical Arabic word has an individual link and visible meaning. There are **zero grouped Arabic links** and **zero unlinked lexical Hindi fragments**. The remaining **76 shared Hindi fragments** express actual idioms, pronoun references, grammatical relations or tense/emphasis; each has one reverse primary.

The change affects **95 source rows**, including **20 full paragraphs** when continuation punctuation is counted, and **165 word cards** when meaning/note changes are counted. All Arabic text and token identities remain unchanged. The **39 adjacent ayahs outside Para 24** in the touched files remain unchanged, and the publication gate authenticates the rest of accepted main.

- [First complete reading](first-reading.md) and [first-reading receipt](first-reading-receipt.json)
- [Independent second complete reading](second-reading.md) and [second-reading receipt](second-reading-receipt.json)
- [Per-ayah reading ledger](reading-ledger.json), [scope](scope.json), [paragraph changes](main-text-changes.json), and [word-card changes](word-card-changes.json)

The ledger records completed readings and row identities. It is not an automated semantic verdict. No human scholarly certification or physical-device test is claimed.

## Important corrections

| Location | Correction and resulting behavior |
|---|---|
| 39:39–40 | The warning now visibly continues into its object clause. `किस` belongs to `مَن`; the coming verb with its object pronoun owns contextual `पर … आएगी`. The disgrace and continuing punishment remain explicit. |
| 39:56 | Natural Hindi order for regret over neglecting Allah's right; every phrase remains linked individually. Notes connect 39:55–59 and identify the regretting speaker and the response. |
| 39:61 | Reordered successful-deliverance wording without losing the success meaning. |
| 40:3; 40:22 | `ٱلْعِقَاب` correctly owns the noun `सज़ा`; it is no longer taught as a person giving punishment. The severe-punishment construction has its own explanation. |
| 40:3; 40:15 | Split the separable `बहुत नेमतें / देने वाला` and `ऊँचे … वाला / दर्जों` components. Tapping one Arabic member no longer selects the neighboring member through a group ID. |
| 40:50 | Visible notes distinguish the three `قَالُوا` speakers: keepers, condemned people, keepers. |
| 40:67 | Removed the extra supplied action `ज़िंदा रखता है` from the direct word-linked paragraph. The purpose verbs now express reaching full strength and becoming old. `बूढ़े` retains its own word/card. |
| 40:75 | The joined Hindi word `नाहक़` has separate character targets: `ना` → `بِغَيْرِ`, `हक़` → `ٱلْحَقِّ`. Both tap directions are covered. |
| 40:83; 40:85 | Replaced awkward `इल्म में से जो था` with `जो ज्ञान था`, with the explanatory `مِن` contribution documented. Added the missing completed-past `थे`. |
| 41:22; 41:31 | Distinguished literal hearing power from contextual `कान`; corrected `हम` to the angels speaking from 41:30, instead of a generic divine-plural note. |
| 41:38 | `وَهُم` now explicitly includes `और वे`. |
| 41:41 | Preserved the Arabic ellipsis and explained the understood warning in visible notes. `إِنَّ` owns only `बेशक`, not an added `तबाही है`. |

The review removed **35 grouped links**. Repeated `مِن دُون`, `مِن قَبْل`, `مِن بَعْد`, `بَيْن أَيْدِي` and related expressions were adjudicated individually. Separate suffixes now have separate owners at **39:42, 39:67, 40:29, 40:42, 40:43, 41:14 and 41:34**. For example, tapping `के` in `जिसके साथ` selects the relationship word `بِهِ`, while `जिस` selects its relative-pronoun source.

True shared idioms remain honest: `ला जरम` has a visible whole-idiom explanation, and `चारों ओर`, temporal `पहले/बाद`, and similar indivisible Hindi phrases keep a minimal shared span with one reverse primary. The state expressions `فِي ضَلَال` and `فِي تَبَاب` distinguish a state of futility/destruction from a literal movement verb.

## Clause and cross-ayah behavior

Reviewed calls to the Lord or to a people stay attached to their request/proposition. `keepTogether` prevents punctuation alone from detaching a vocative or the 39:59 rebuttal. Sixteen authored clause expectations protect those units and the 41:41 ellipsis boundary.

Fifty-eight visible-note expectations protect continuation and speaker context, including 39:39→40, 39:55–59, 40:2→3, 40:7–9, 40:23→24, 40:36→37, 40:69–74, 41:2–4, 41:6–7, 41:19–20, 41:30–32, 41:34→35 and 41:41→42. Punctuation now leaves unfinished dependencies open where appropriate.

## Independent expectations and native gestures

| Fixture | Cases | What it verifies |
|---|---:|---|
| [Literal](literal-cases.json) | 149 | Complete selected Hindi character sets; neighboring words must not be absorbed. |
| [Reverse](reverse-cases.json) | 201 | Independently specified primary Arabic identity for Hindi tap/hold, including intra-word suffixes. |
| [Word cards](note-cases.json) | 42 | Exact base/context meanings and visible note excerpts. |
| [Clauses](clause-cases.json) | 16 | Reviewed joined ranges and exact ellipsis boundaries. |
| [Continuation notes](continuation-notes-cases.json) | 58 | Correct visible cross-ayah or speaker explanation. |
| [Full text](full-text-cases.json) | 7 | Critical complete sentences or independently authored sentence excerpts. |

The inherited Para 24 **284 literal, 1 reverse and 49 note cases** remain in the previous review's fixtures. Their identities/order and every case outside this para are preserved. Only expectations invalidated by the reviewed corrections were reconciled.

The production reader is tested with **Robolectric Android API 35 native graphics**, at **360 px and 510 px**, in **collapsed and expanded** Hindi layouts. The complete para traversal verifies every Arabic word from a cleared state and from a different selected word; every Hindi lexical target receives fresh tap and long-press gestures. Assertions check callback identity, exact selected Hindi characters, the sole Arabic underline, clause selection, and visible meaning/note ownership. Separate opening checks cover both Bismillahs, including the shared `जो/है` behavior.

The first reviewed tree (`8e2923a4`) completed the focused **5/5 methods** and then the complete **184/184 methods in 50 batches**, with no failures, errors, skips or retries. Its **292 input hashes** were unchanged. Independent reverse fixtures produced **1,044 fresh tap/hold checks per width**, and each full-para traversal covered **2,528 Arabic and 5,315 Hindi targets** per width, with the additional states/layouts verified.

The `6a36f6e8` integration separately passed **189/189 methods in 50 batches** both locally and in GitHub run [48012241689](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/48012241689), with zero failures/errors/skips and 310 unchanged inputs within each run. That proof belongs to tree `5f7579b5`.

The `3550508d` integration passed **193/193 methods in 51 batches** in [GitHub run 48018529724](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/48018529724), with zero failures/errors/skips, exact coverage and **315 unchanged inputs**. It also passed the complete packaging/Hadith/lint pipeline. The [downloaded CI proof](tests/integration-355/ci-receipt.json) belongs to tree `2b219854`.

The `2613a2d9` integration passed its complete **193-method suite**, with **320 unchanged inputs**, in [GitHub run 48025184877](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/48025184877). Its full packaging/Hadith/lint pipeline also passed. The [retained CI proof](tests/integration-2613/ci-receipt.json) belongs to tree `2822bf04`.

The final `c0197189` integration contains **194 methods: all 190 latest accepted methods plus four Para 24 methods**. Accepted main adds one Para 26 continuation test and strengthens its traversal conditions. All accepted method bodies and our four additions remain unchanged. The shared helper retains both Para 24 and Para 26 conditions. Production Java is unchanged from accepted main. Focused local coverage checks Para 24 and all changed Para 26/shared 25–26 fixtures; the complete 194 methods remain mandatory in final-tree CI.

The complete suite is a mandatory merge check. Its `run_all.py` result must report exact method coverage, zero failures/errors/skips and unchanged inputs; the GitHub Actions run attached to the PR provides the final full-suite and packaging artifacts. API-level simulation is distinct from a booted AVD or a physical phone.

## Reproducible verification

```bash
python3 tools/build_easy_hindi.py
python3 docs/easy-hindi-reviews/juz-24-deep-review-2026-12-08/verify_review.py
python3 docs/easy-hindi-reviews/juz-24-deep-review-2026-12-08/test_review_gate.py
python3 docs/easy-hindi-reviews/juz-24-deep-review-2026-12-08/publication.py
python3 docs/easy-hindi-reviews/juz-24-deep-review-2026-12-08/test_publication.py
python3 docs/easy-hindi-reviews/juz-24-deep-review-2026-12-08/prior_review.py
python3 tools/build_content.py
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
```

The live gate checks all 175 rows, canonical Arabic, exact source/runtime/export parity for paragraphs, clause boundaries, word meanings, notes and targets, all authored expectations, and canonical openings. Its mutation controls reject wrong cards, misleading shared owners, extra groups, unlinked Hindi, lost clause/continuation behavior and neighboring selection absorption.

The repository's global pipeline additionally runs Quran gloss/core/corpus/resource checks, offline Hadith generation/data/production-runtime checks, the full API 35 native suite and its runner controls, Debug and Release APK builds, `:core:lint`, `:app:lintDebug`, `:app:lintRelease`, and the Release AAB build. Host dependencies are checksum verified and never enter the APK.

The initial host Java installation lacked the full compiler/`ct.sym` files. The affected host compilation and packaging checks were rerun using the complete checksum-verified Temurin **17.0.17+10** JDK, with their original `--release 17` requirements intact. Native simulations use the separately recorded Java 21 runtime and target-17 classes. This environment repair does not change production code or relax tests.

## Verified intermediate integration at 6a36f6e8

The combined checkout passed **5/5 focused Para 24 methods**, with **310 unchanged native inputs**, on the complete Temurin 17 JDK. Both widths retain the exhaustive target, fresh gesture, layout, opening and visible-note assertions. Its native runner controls passed **21/21**. The live data-gate controls passed **16/16**, and the updated publication/replay controls passed **20/20**. The latter also protects both generations of immutable baseline evidence and the newly accepted Para 29 files.

See the [integrated focused results](tests/integrated-focused-native/results.json) and [integrated engineering controls](tests/integrated-engineering-controls.json). The complete 189-method suite and all packaging checks subsequently passed in [GitHub run 48012241689](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/48012241689). The [CI receipt](tests/integration-6a/ci-receipt.json), native results/input hashes and executed logs are retained alongside the complete local receipt. Generated SQLite outputs are validated within each environment; their serialized bytes can differ across host versions.

## Verified intermediate integration at 3550508d

[Independent integration review](tests/final-integration-review.json) confirms exact Surah 41 row ownership, all 189 accepted native method bodies, all four Para 24 additions, and unchanged production Java. The live Para 24 gate and its **16 controls** pass; the final publication/replay gate and its **22 controls** also pass. See the [final engineering receipt](tests/final-engineering-controls.json) and [independent gate review](tests/final-gate-review.json). Both focused sets passed separately: **Para 24 5/5 and Para 25 5/5**, with **315 unchanged inputs**, plus **21/21 runner controls, 108/108 Hindi tests, 163 core checks and 7/7 gloss tests**. See the [final local validation receipt](tests/final-local/validation-summary.json). The [complete historical replay](tests/final-prior-review.json) also passed: all three unchanged Para 25 commands, both setup builders, its 25-command predecessor chain and nested older gates.

That integration subsequently passed **193/193 methods in 51 batches** and all APK/AAB/lint/Hadith checks in GitHub run 48018529724. See [the retained 355 CI receipt](tests/integration-355/ci-receipt.json). Its local focused runs and GitHub full run remain separate evidence, and neither certifies the later `2613a2d9` integration.

## Verified intermediate integration at 2613a2d9

That compiler used edition **1.3.63**, preserving the exact accepted Para 23 and Para 25 metadata. Source rows and inherited fixtures combine the accepted adjacent Para 23 changes with the unchanged reviewed Para 24 corrections. The live production Java is byte-identical to `2613a2d9`.

[Source integration proof](tests/integration-2613/source-integration.json) verifies all 175 Para 24 source objects are unchanged and every adjacent row equals accepted main. [Independent integration review](tests/integration-2613/integration-review.json) confirms the exact source/export/runtime union, all inherited fixture identities, all 189 accepted method bodies and two new Para 23 helpers, all four Para 24 additions, and the preserved production Java/compiler behavior. The [focused/global receipt](tests/integration-2613/validation-summary.json) records **17/17 native methods passed**: Para 23 **5/5**, Para 24 **5/5**, Para 25 **5/5**, and the two existing group/member-note regressions **2/2**, with zero failures/errors/skips and **320 unchanged inputs**. Runner controls **21/21**, Hindi tests **108/108**, core checks **163/163**, and gloss tests **7/7** all passed. This is focused local coverage; the full 193 methods and Hadith/packaging run in GitHub CI. [Engineering controls](tests/integration-2613/engineering-controls.json) passed **16/16** live review and **22/22** publication/replay controls. The [independent gate review](tests/integration-2613/gate-review.json) approved the exact accepted baseline, four-command replay order, adjacent-row protections and retained evidence. Its complete **193-method native suite, global content/Hadith checks, APK/AAB builds and lint subsequently passed in CI run 48025184877**. See [the archived CI receipt](tests/integration-2613/ci-receipt.json). This proof is bound to tree `2822bf04`.

## Final integration with accepted Para 26 main

The current compiler uses edition **1.3.64** while retaining all accepted Para 23, 25 and 26 metadata. [Source integration proof](tests/integration-c019/source-integration.json) confirms every source row in Surahs 39–41 equals the previously reviewed candidate, including all 175 Para 24 ayahs; adjacent rows match accepted main. The new global Hindi regression is preserved, so the current suite contains **109 Hindi tests**. The native inventory is **194 methods**, with **320 frozen inputs**.

The [final focused/global receipt](tests/integration-c019/validation-summary.json) records **13/13 native methods passed**: Para 24 **5/5** and Para 26/shared 25–26 **8/8**, with zero failures/errors/skips and **320 unchanged inputs**. Runner controls **21/21**, Hindi tests **109/109**, core checks **163/163** and gloss tests **7/7** all passed. [Independent integration approval](tests/integration-c019/integration-review.json) confirms the complete harness equals the previous reviewed harness plus only the exact accepted Para 26 changes, all 190 accepted method bodies plus our four, unchanged production Java and preserved audit metadata. These local results do not claim a complete local 194-method run or a newly generated local Hadith pack. [Engineering controls](tests/integration-c019/engineering-controls.json) passed the live gate, **16/16** review controls, exact publication authentication and **26/26** publication/replay controls. The [independent gate review](tests/integration-c019/gate-review.json) approved all 2,392 accepted objects, the 16 allowed transitions, the exact 29-file restoration, command routing/order, controls and retained evidence. The current evidence is recorded in [this directory](tests/integration-c019/). The complete 194-method native suite and full APK/AAB/lint/Hadith pipeline are mandatory GitHub checks for this exact final tree.

The inherited workflow now has two distinct historical working directories. Its Hindi builder and four Para 23 commands execute on exact **2613a2d9**; its trailing content builder executes on exact **c0197189**. The offline replay authenticates and reconstructs both snapshots, preserving their complete file identities and the original command order and working directories. It does not run the Para 23 publication gates on the wrong successor tree.


## Recorded checks on the first reviewed tree

| Check | Executed result |
|---|---|
| Global Hindi tests | **97/97 passed** |
| Core checks | **163 passed** |
| Quran gloss regressions | **7/7 passed** |
| New live review controls | **16/16 passed** |
| Publication/replay controls | **19/19 passed**, also independently rerun |
| Actual inherited review replay | **All 19 commands passed**, including their nested Para 16/22 checks |
| Native runner controls | **21/21 passed** |
| Focused API 35 Para 24 methods | **5/5 passed**, both widths and all requested states/layouts |
| Complete original API 35 suite | **184/184 passed**, 50 batches, 0 failures/errors/skips, 292 unchanged inputs |
| Offline corpus, content, Hadith data and production runtime | **Passed** |
| Debug APK / Release APK / Release AAB | **All built successfully** |
| Core Lint / app Debug and Release Lint | **Passed; 0 errors**. Each app variant reports the same 45 pre-existing warning count recorded by the inherited review. |

The compressed executed logs and structured receipts are in [tests](tests/), including [build/global results](tests/build-and-global-checks.json), [independent engineering review](tests/independent-engineering-review.json), [focused native proof](tests/focused-native/results.json), and the [complete original 184-method receipt](tests/original-full-native/receipt.json). These initial receipts retain their original tree identities. The [independent integration review](tests/integrated-native-review.json) verifies preservation of all 185 accepted methods and the four Para 24 additions. The final integrated 194-method completion and current global Hindi suite are reported by the PR's exact commit workflow; neither an earlier tree nor a smaller focused run substitutes for that result.

## Preserving accepted work

`publication.py` authenticates **2,392 accepted-main files**, their executable modes and the fixed Git tree of `c0197189`. Only **16 explicit existing-file transitions** are allowed. It checks the Para 24 row boundary, all unrelated rows, previous manifest history, all retained fixture identities, the 190 unchanged native test bodies, and the four named additions. Unexpected new source/tool files or redirected inputs are rejected. The `ff72bb15`, `6a36f6e8`, `3550508d` and `2613a2d9` snapshot pairs remain immutable historical evidence; the active publication baseline is `c0197189`.

Earlier whole-tree review gates describe their own accepted snapshots. `prior_review.py` authenticates the live publication, reconstructs exact accepted `c0197189` files, restores and authenticates the separately pinned `2613a2d9` snapshot, then preserves the original scoped execution: Hindi builder and **all four direct Para 23 commands unchanged** on `2613a2d9`, followed by the content builder on `c0197189`. The nested Para 23 and Para 25 parent workflows remain byte-identical. Live publication is authenticated again in `finally`. Controls reject a wrong parent, altered restoration bytes, incorrect command/working-directory order and omission of the trailing builder. Adjoining rows and accepted Para 23/25/26 metadata and evidence remain protected. Global Hindi, core checks and the complete native suite run on the current live app. No accepted verifier or historical baseline is weakened.

Specific linguistic references and decisions are recorded in the two complete-reading documents. They distinguish direct Arabic meanings, contextual Hindi grammar, justified shared idioms and explanatory notes.
