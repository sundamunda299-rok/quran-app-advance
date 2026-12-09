# Verification of the Para 24 fresh reread

Date: 9 December 2026. Baseline: `23dc4622397386c1f2b3b559bd116190f7648ad6`.

The initial checks below used the original reading baseline. The final integrated edition is **1.3.74**, preserving subsequently accepted main `7200dccee529bcfaae322b8278fa1da0a2737def`. Separate results for both intervening main updates are recorded below; earlier receipts retain their actual execution inputs.

The semantic review is documented by six per-ayah reading ledgers. This document records the separate engineering checks. Script output and input hashes do not establish translation correctness on their own.

## Source and generated-data checks

| Check | Observed result |
| --- | --- |
| `tools/build_easy_hindi.py` | PASS; complete authored Easy Hindi layer rebuilt. |
| `tools/build_content.py` | PASS; Quran content and all five attributed translations rebuilt, then Easy Hindi rebuilt. |
| `tools/validate_easy_hindi.py` | PASS; structural release checks accept the generated layer. |
| `tools/test_easy_hindi_validation.py` | **110 tests passed**, with all inherited test classes unchanged. |
| Fresh Para 24 `verify_integration.py` | PASS; exact successors, scope, source/export/runtime/card agreement and preserved historical inputs. |
| Fresh Para 24 `test_integration.py` | **12 corruption controls passed**. |
| Fresh Para 24 authenticated historical replay | PASS; accepted source tree and live source tree authenticated before and after the replay. |
| Historical Para 24 gate and controls on accepted main | PASS; **16 controls passed**. |
| Historical fresh Para 25 gate and controls on accepted main | PASS; **11 controls passed**. |
| Current Para 29 line gate, Para 28 deep gate and Para 28 follow-up gate | PASS; unchanged content remains accepted. |
| `tools/check.py` | PASS; **163 core checks**, corpus/coordinate/source checks, content hashes, all Easy Hindi packs and attributed translation identity. |
| Native runner corruption controls | PASS; exact method accounting remains enforced. |

The first run of the historical Para 24 assertions against corrected live data correctly rejected the obsolete `39:61` owner. The global test suite also rejected old `39:48`/`39:50` literal expectations. These failures were resolved through **18 explicit, sealed before/after fixture transitions**, preserving every historical fixture file and test body. They were not silenced by dropping tests or allowing arbitrary successor values.

### Verified current Para 24 structure

| Measure | Result |
| --- | ---: |
| Ayahs | 175 |
| Arabic body-word targets | 2,520 |
| Opening Arabic word targets | 8 |
| Hindi body targets | 5,302 |
| Shared Hindi spans | 124 |
| Runtime clauses | 389 |
| Hindi fragments | 2,991 |
| Grouped Arabic links | 0 |
| Unlinked Hindi lexical spans | 0 |
| Changed source ayahs | 68 |
| Changed full Hindi paragraphs | 16 |
| Changed teacher summaries | 2 |
| Retained literal/reverse/card assertions | 726 |
| Fresh literal/reverse/card assertions | 515 |
| Fresh summary assertions | 2 |

The source gate also verifies every unchanged row outside the Para 24 boundary within Surahs 39 and 41. All accepted tracked files outside the explicitly reviewed source, generated-data, manifest and verification changes remain byte-identical. Arabic and imported attributed translations are part of that preserved set.

## Native reader execution

The prepared native harness copies the current production reader classes and records their hashes. It uses Java 17, Robolectric 4.16.1, API 35, native graphics, the pinned AndroidX archives and the pinned instrumented Android runtime.

The initial local focused run **passed all 8 methods**, with **0 failures, 0 errors and 0 skipped tests**. It covers the complete Para 24 traversal, its four existing fixture/opening methods, and the three new fresh-reread methods. The [exact result receipt](tests/native-focused/results.json), [input hashes](tests/native-focused/inputs.json), Maven logs and Surefire XML are retained under `tests/native-focused/`.

Raw Maven output is stored as `maven.log.gz` to preserve its exact bytes, including Maven's trailing spaces. `maven-log-archives.json` records the original and compressed hashes; decompression recovers the original log without normalization. Surefire XML and receipts are stored unchanged.

Execution used three fresh JVM batches of 1, 4 and 3 methods, each limited to 1,536 MB, with no test reruns. All 377 recorded repository inputs and six recorded host inputs remained unchanged. Total wall time was 79.356 seconds. The focused run is distinct from the complete **226-method** suite enforced by the repository's `reader-taps` CI job.

| Native check | Observed result |
| --- | --- |
| Complete Para 24 production traversal | PASS at both widths, including all 5,326 rendered Hindi targets with openings; expanded taps and fresh long presses in both layouts. |
| Four retained Para 24 fixture/opening methods | PASS; all 201 prior reverse cases and both opening identities remain covered. |
| Three new fresh-reread methods | PASS; 169 literal selection cases, 232 reverse cases and 114 word-card cases. |
| Fresh reverse gestures | 1,328 independently anchored tap/hold checks at each width, covering both layouts. |

Both **360 px and 510 px** widths and collapsed/expanded Hindi layouts are required by the Para 24 tests. Fresh reverse checks use independently authored Hindi anchors, begin expanded gestures with a different Arabic word selected, and assert the resulting exact primary Arabic target, underline and individual-word details. Cases explicitly cover the adjacent `तुम`/`से` fragments at 41:30 and shared pronouns/conjunctions without including neighboring nouns.

## Historical preservation and CI

The workflow prepares the exact accepted `23dc4622` commit/tree and runs the original Para 24 and fresh Para 25 gates and control tests there. The current Para 24 gate applies only enumerated fixture successors to live data and authenticates all preserved files. The original Para 25/27 nested replay chain remains active. The initial complete native runner retained all **223 inherited method bodies** and added three fresh Para 24 methods; the integrated inventory is 227 as described below.

CI also rebuilds content with networking disabled, rejects a rebuild that differs from checked-in Hindi assets, verifies the other retained gates, and runs Android debug/release packaging, lint and release bundle checks. The PR checks provide the execution result for that exact head commit; local focused results do not stand in for the full CI suite.

The first complete [PR CI run](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/48205622721), on head `dd40a8173d8d0f97f5a24c2938168d1a32360592`, passed both jobs. Its native receipt records **226/226 passed**, zero failures/errors/skips, 55 fresh JVM batches, exact method coverage and unchanged inputs. Native wall time was 1,980.421 seconds. The downloaded artifact was verified against SHA-256 `96032882f586ab4711157446e77ce43dc1d477bf1ea6914d6a40d86b0f4ef732`. Android debug/release packaging, lint and release bundle also passed. This run predates the shared reader change on the concurrently accepted main and is not presented as verification of the integrated runtime.

## First integration with the concurrently accepted main

Accepted main advanced to `d11874a4b6bab6253733fcbd065a08bb7f6c1a7a` while the first complete CI run was executing. The integration keeps that commit's Para 29 source, generated assets, production reader, fixtures and tests. The reviewed Para 24 source predecessors in Surahs 039–041 are byte-identical between the original reading baseline and this accepted main; the 68 corrected records, 16 paragraphs, 116 effective word-card changes and 18 declared fixture transitions therefore remain unchanged.

The manifest kept the actual reading baseline and separately recorded this integration baseline. This intermediate branch used content edition **1.3.73**; the accepted Para 29 review's historical edition remained **1.3.72**. Its live gate protected 2,724 accepted files and all 224 accepted native method bodies, with precisely three new Para 24 methods. All 110 accepted Python test identities and class bodies remained intact.

| Integrated check | Observed result |
| --- | --- |
| Easy Hindi rebuild | PASS; source/export/runtime parity at edition 1.3.73. |
| Complete content rebuild, structural validation and core checks | PASS after integration; 6,236 ayahs, all five attributed translations and 163 core checks retained. |
| Fresh live Para 24 gate | PASS; original source transitions and exact coverage retained against the new integration baseline. |
| Corruption controls | **14/14 passed**; includes rejection of reverting the accepted reader and dropping its newly accepted continuation test. |
| Global Easy Hindi validation tests | **110/110 passed**. |
| Authenticated original-baseline replay | PASS; original Para 24 gate plus 16 controls and original Para 25 gate plus 11 controls, with live and frozen inputs checked before/after. |
| Current Para 29 gate and controls | PASS; all 13 live controls passed with its accepted fixture updates. |
| Current Para 28 deep/follow-up gates | PASS. |
| Fresh integrated native run | **9/9 passed**, zero failures/errors/skips; all eight Para 24 methods plus the accepted main's cross-ayah continuation regression. |

The [integrated native result](tests/native-integrated-focused/results.json), [before/after input hashes](tests/native-integrated-focused/inputs.json), static preservation comparison, batch commands, receipts, compressed raw logs and Surefire reports are retained separately from the original run. Execution used four fresh JVM batches with a 1,536 MB heap and no reruns. All 377 repository inputs and six host inputs remained unchanged. Wall time was 86.968 seconds. Complete Para 24 traversal and all fresh literal/reverse/card assertions passed at both widths; the separate Para 29 continuation regression also passed. Both production reader files remain byte-identical to accepted main.

Integrated rebuild, structural validation, core, live-gate and historical-replay logs for this intermediate branch are retained under `tests/integration/`. Its sealed input contract SHA-256 was `810aa0a6b2451f8a4e127b5af89058cf57d32487a4d7af01f6649c69e9c2ea97`. YAML parsing and shell syntax checks passed for all 13 workflow run steps. The 227-method run on this intermediate branch was superseded by the later accepted main update described next.

## Final integration with the accepted Para 20 publication

Main advanced again to `7200dccee529bcfaae322b8278fa1da0a2737def`, tree `b363fe71b304550cf905cbca053dc980295d014c`, while the intermediate branch was undergoing CI. The final content edition is **1.3.74**. Para 20's source, generated data, review evidence, audit metadata, fixture transitions, and five new native methods are preserved. Its intentionally updated historical native/Python assertions are retained exactly. The original Para 24 readings and all corrected source rows are unchanged.

The [static preservation receipt](tests/integration-main20-preservation.json) compares the prior published integration `e2619a8a7c0e2271df99900838906ff7d2e9f2d2` with this final combination. All 30 prepared production Java inputs, all nine Para 24 source/export/runtime files, and all nine previously executed native method bodies remain unchanged. Shared native helper conditions retain both Para 20 and Para 24 coverage. The earlier focused run remains identified as earlier execution evidence; it is not relabeled as a new 232-method run.

| Final integrated check | Observed result |
| --- | --- |
| Content rebuild, structural validation and core checks | PASS; all 6,236 ayahs, five attributed translations and 163 core checks. |
| Global Easy Hindi validation tests | **110/110 passed** with accepted main's test bodies. |
| Fresh Para 24 live gate | PASS; 2,742 accepted files preserved, all 68 source changes and 18 explicit fixture transitions intact. |
| Fresh gate corruption controls | **15/15 passed**, including rejection of swapped reading/integration snapshots and dropped accepted native tests. |
| Retained live Para 20 semantics | PASS; 322 fresh semantic cases, 11 neutral cases and 1,527 inherited Para 17–20 cases, including 572 Para 20 cases and 746 explicit reverse cases. |
| Frozen original reading-baseline replay | PASS on exact `23dc4622`, including 16 old Para 24 controls and 11 Para 25 controls. |
| Frozen accepted Para 20 publication replay | PASS on exact `7200dcce`, including its unchanged gate and all **25 controls**, with live/frozen inputs authenticated before and after. |
| Workflow syntax | PASS for YAML and all 14 shell run steps. |

The final gate retains all **229 accepted native method bodies**, adds only the three fresh Para 24 methods, and preserves all **110 Python test identities and classes**. The complete native CI requirement is therefore **232 methods**. The updated [PR 179](https://github.com/sundamunda299-rok/quran-app-advance/pull/179) also requires the offline evidence, Android debug/release packaging, lint and release bundle jobs.

The final sealed input contract SHA-256 is `f5fc7a60618d67b71d7b666f32645380d3e1043eb4ca8ec240f6d4f60a8950da`. Final local gate, replay, rebuild and core logs are retained under `tests/final-integration/`. The accepted Para 20 exact-publication gate remains unchanged and runs on its own authenticated snapshot; its compilation and meaning/ownership fixtures also execute against the current live data before and after rebuilding.

## Independent engineering review

After finishing its Surah 40 semantic work, reviewer `read_surah40` independently read the final new gate, all 18 transition records, sealed receipt, 12 corruption controls, Python/native overlays and workflow routing. It found no blocking defect. It specifically checked retention of old case counts and method bodies, exact source scope, stale compilation/card rejection, and authentication before and after historical replay. A documentation wording correction clarified that 39:61's relative group is the object of the saving verb.

No physical-device test or human scholarly certification is claimed.
