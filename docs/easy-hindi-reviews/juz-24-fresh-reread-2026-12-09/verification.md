# Verification of the Para 24 fresh reread

Date: 9 December 2026. Baseline: `23dc4622397386c1f2b3b559bd116190f7648ad6`.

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

The local focused run **passed all 8 methods**, with **0 failures, 0 errors and 0 skipped tests**. It covers the complete Para 24 traversal, its four existing fixture/opening methods, and the three new fresh-reread methods. The [exact result receipt](tests/native-focused/results.json), [input hashes](tests/native-focused/inputs.json), Maven logs and Surefire XML are retained under `tests/native-focused/`.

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

The workflow prepares the exact accepted `23dc4622` commit/tree and runs the original Para 24 and fresh Para 25 gates and control tests there. The current Para 24 gate applies only enumerated fixture successors to live data and authenticates all preserved files. The original Para 25/27 nested replay chain remains active. The complete native runner retains all **223 inherited method bodies** and adds three fresh Para 24 methods.

CI also rebuilds content with networking disabled, rejects a rebuild that differs from checked-in Hindi assets, verifies the other retained gates, and runs Android debug/release packaging, lint and release bundle checks. The PR checks provide the execution result for that exact head commit; local focused results do not stand in for the full CI suite.

## Independent engineering review

After finishing its Surah 40 semantic work, reviewer `read_surah40` independently read the final new gate, all 18 transition records, sealed receipt, 12 corruption controls, Python/native overlays and workflow routing. It found no blocking defect. It specifically checked retention of old case counts and method bodies, exact source scope, stale compilation/card rejection, and authentication before and after historical replay. A documentation wording correction clarified that 39:61's relative group is the object of the saving verb.

No physical-device test or human scholarly certification is claimed.
