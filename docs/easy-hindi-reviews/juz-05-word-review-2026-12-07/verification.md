# Final local execution verification

Date: 2026-12-07. Hindi data edition: **1.3.39**.

**All local data, lint and build gates, plus the corrected retained-reader method, passed.** The complete local API 35 native reader run executed **137 tests: 136 passed and one failed on a superseded expectation for 4:77 word 4**. Its complete retained method subsequently passed after the exact fixture reconciliation. **The final complete 137-test gate is required on the exact GitHub commit before merge.** Core lint reported zero issues. Debug and release lint each passed with **zero errors and 45 warnings in unchanged source files**; warning identities are retained below. Debug APK, unsigned release APK and release AAB were built successfully.

The machine-readable [verification receipt](verification.json) records gate outcomes, artifact hashes, input identity and scope. Exact commands, working directories, start/end times and exit codes are retained in `tests/*.execution.json`. The [initial full JUnit XML](tests/superseded-para5-pronoun-expectation.xml) lists all 137 methods and the one stale assertion. The [targeted successful XML](tests/retained-pronoun-reconciliation.xml) records the corrected retained method separately.

## Runtime coverage

The reader run uses the production Java classes with **Robolectric 4.16.1, Android API 35 and native graphics**, at **360 px and 510 px**. Its [toolchain record](tests/final-toolchain.json) identifies the runtime, SDK and build tools. All 132 previous reader tests remain, with five independent Para 5 fixture entry points added.

The Para 5 traversal covers **124 ayahs and 2,579 Arabic body words at each width**. Every Arabic word is tapped from a clear reader and after a different word has already been selected. The checks retain exact Arabic identity, selected Hindi character positions, Arabic underline, visible contextual meaning, base meaning and explanatory note.

At each width, **5,435 linked Hindi lexical targets** pass reverse taps in both collapsed and expanded layouts. The separately authored fixtures cover **204 literal selections, 200 reverse owners, 99 contextual cards/notes and 14 additional lexical bases**. The reverse fixture checks use fresh taps and long presses with independently specified Arabic identities: **1,136 fresh gesture checks per width**, or **2,272 across both widths**.

All **37 independently reviewed neutral fragments** are exercised: 34 lexical additions, one punctuation fragment and two layout-only spaces. They pass **296 exact no-clickable-span checks** and **320 real visible-token/punctuation tap/hold checks** across both widths and layouts. The complete source-neutral traversal independently passes another **320 gestures**. The two spacing cases use precise literal offsets and structural span checks because their layout has no stable visible glyph box.

The [target inventory](final-para5-touch-count.json) explains the retained count assertion's exact change from 5,430 to 5,435. The complete final inventory contains 5,435 linked runs and 39 intentionally neutral lexical runs. These counts reflect the reviewed pronoun wording, supplied connective/predicate decisions and four resumed relative-pronoun fragments.

## Gate results

| Gate | Result | Execution log |
|---|---|---|
| build content | PASS | [final-build-content.log](tests/final-build-content.log) |
| hindi validation | PASS | [final-hindi-validation.log](tests/final-hindi-validation.log) |
| hindi tests | PASS | [final-hindi-tests.log](tests/final-hindi-tests.log) |
| retained para1 2 | PASS | [final-retained-para1-2.log](tests/final-retained-para1-2.log) |
| retained para6 7 | PASS | [final-retained-para6-7.log](tests/final-retained-para6-7.log) |
| offline check | PASS | [final-offline-check.log](tests/final-offline-check.log) |
| hadith data | PASS | [final-hadith-data.log](tests/final-hadith-data.log) |
| hadith runtime | PASS | [final-hadith-runtime.log](tests/final-hadith-runtime.log) |
| core gradle | PASS | [final-core-gradle.log](tests/final-core-gradle.log) |
| retained pronoun reconciliation | PASS | [retained-pronoun-reconciliation.log](tests/retained-pronoun-reconciliation.log) |
| assemble debug | PASS | [final-assemble-debug.log](tests/final-assemble-debug.log) |
| assemble release | PASS | [final-assemble-release.log](tests/final-assemble-release.log) |
| app lint | PASS | [final-app-lint.log](tests/final-app-lint.log) |
| bundle release | PASS | [final-bundle-release.log](tests/final-bundle-release.log) |

Hindi validation covers all **6,229 authored ayahs plus seven Fatiha ayahs**; all **89 Hindi validator tests** pass. The offline check also passes **seven gloss-mapping tests**, **163 core checks**, complete corpus/source-coordinate checks, resource compilation, Android Java compilation, shipped Hindi hashes and all **31,180 archived translation texts and footnotes**. The verified Hadith pack and production `HadithStore` host tests pass search, navigation, pagination and cancellation checks.

Lint reports are retained separately: [core](tests/core-lint-results.xml), [debug](tests/app-lint-debug-results.xml) and [release](tests/app-lint-release-results.xml). Core has zero issues; each app variant has zero errors and 45 warnings: 38 `DrawAllocation`, three `ViewConstructor`, two `UsableSpace`, one `InlinedApi` and one `DataExtractionRules`. Every referenced Java/manifest file is byte-identical to the baseline, as recorded in [warning source identities](tests/lint-warning-identity.json). The lint configuration, issue severities and suppressions were unchanged by this review.

## Frozen input and historical integrity

The [before](tests/final-inputs-before.json) and [after](tests/final-inputs-after.json) inventories contain identical hashes for all **237** recorded reader, data and new-fixture inputs throughout local execution and Android builds. The separate retained 4:77 word 4 fixture reconciliation is explicitly recorded in the JSON receipt; its source and runtime data were unchanged. The copied production Java classes also match their [prepared source identities](tests/native-production-inputs.json). No production Java change was required for this review's data corrections.

The strict [Para 6 identity receipt](retained-para6-identity.json.gz) records exactly **69 source, 67 expanded-export and 69 runtime row changes**, all confined to **4:24–147**. Reversing those recorded row bytes reproduces the complete original three files. The existing Para 6–7 verifier then checks every original historical whole-file/canonical pin without weakening its protected scope. Its new receipt carries zero additional Para 6 semantic reading credit.

The [in-memory controls](retained-overlay-controls.json) pass three exact whole-file restorations and reject six unrecorded edits, covering both a Para 5 row and a protected Para 6 row in each of the three representations. Live data was unchanged by these rejection controls.

The [retained fixture journal](retained-fixture-updates.json) contains the 13 exact, reviewed before/after fixture expectations. Their case identities and counts remain intact. Two matching hardcoded expectations for 4:58 word 13 and 4:142 word 18 were reconciled in the reader harness. The [independent code review](independent-code-review.md) confirms preserved tests, fixture counts and the historical reconstruction.

## Defect controls and environment fixes

The initial complete local run failed only because the old retained 4:77 word 4 case still expected **उन्हें … जिन**. The independently reviewed new card expects **उन लोगों … जिन**. After that gloss reconciliation, the same case's retired generic-note assertion was also replaced with the independent specific expectation **को पिछले إِلَى का अलग संबंध**. All 71 retained cases and their base/context/note checks remain; the targeted method then passed with zero failures, errors or skips. Both failed attempts are preserved in `tests/superseded-para5-pronoun-*.log` and their XML receipts. The full 137-method run will be repeated by exact-commit CI before merge; a second local full pass is not claimed.

Five independently selected expectations were run against the original packaged data and failed for the intended wrong owner or excessive highlight. The [baseline negative controls](baseline-negative-controls.json) retain the exact observed failures and first-width stopping behavior. All five new independent regression methods pass against the corrected data in the complete local run. The final exact-commit CI rerun is required for the complete reconciled test set.

During first-half validation, native popup checks exposed the singleton context precedence: the runtime card takes the singleton link gloss. The six confirmed mismatched link glosses were corrected in authored data and regenerated; the semantic reviewer subsequently reread all changed first-half rows. The retained early positive logs document that stage; the complete local reader run passes the five new fixture methods and both full Para 5 traversal methods.

Two local environment issues were resolved before their final successful gates. The host's initial Java installation lacked `ct.sym`, which prevented `--release 17`; a complete official Zulu JDK was downloaded and verified against the distributor's SHA-256 metadata. Its HTTPS trust was then configured to use the existing managed system Java trust store, preserving normal certificate validation. Original setup-failure logs are retained as `tests/environment-*.log`; each final gate log above records the successful rerun with unchanged tests.

## Android build artifacts

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| debug-apk | 101,888,778 | `c473b4d657d9bf588d7c231c4a4a327cb63d27bdf248307363fa1a4cd682af86` |
| unsigned-release-apk | 81,600,350 | `7e9c3c3c58307448f5a2e3e4bde63f8a1b62e9810ef993d5352f64a61a4d2c0d` |
| release-aab | 81,607,793 | `f703b1237de6a326382261a054d74ef3e58b4f7a75abbcd0b0fabd29e224978b` |

Artifact paths and embedded data hashes are recorded in [verification.json](verification.json). Both `004.json` and `manifest.json` were extracted from each APK and from the AAB `base/assets/` directory: all six embedded byte sequences exactly match the frozen packaged Hindi inputs. Release outputs are unsigned validation builds. The execution environment is Android simulation and host/build tooling; physical-device and AVD runs are outside this receipt. The separate reading ledgers document the word-level semantic decisions, while these gates verify the specified data and runtime behavior.
