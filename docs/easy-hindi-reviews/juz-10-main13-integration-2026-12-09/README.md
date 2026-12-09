# Para 10 integration with the accepted Para 13 main publication

This publication boundary combines the published Para 10/main12 result with the subsequently accepted Para 13 review. The combined easy-Hindi edition is **1.3.87**. All earlier review files and seals remain unchanged.

## Accepted inputs and scope

| Input | Commit | Authenticated tracked files |
| --- | --- | ---: |
| Shared accepted main with Para 12 | `68ccc016017975b207af586010ec9fc87b3f62fd` | 3,367 |
| Published Para 10/main12 integration | `87037541f6fe75d7583743e5d4252addf452d92d` | 3,446 |
| Accepted main with Para 13 | `2982bc64c4e4096e349ae7ce9f8e612af0803485` | 3,405 |

The boundary authenticates the **3,484-file union** before adding this directory's evidence. It imports **89 exact files** from the published Para 10/main12 result: ten existing Para 10 content/control/documentation successors, 49 original Para 10 review files and all 30 previous main12-integration files. Every other accepted main input remains exact, except the five explicitly merged files: builder metadata, the two manifest mirrors, the native test class and the workflow.

The source, expanded export and runtime files for surahs 12, 13 and 14 come byte-for-byte from accepted Para 13 main. Surahs 8 and 9 come byte-for-byte from published Para 10. `content-scope.json` accounts independently for all **343 content files**: six from the published Para 10 result and 337 from the incoming accepted main. All 32 incoming changed source rows are confined to Para 13. Builder algorithms and text outside the manifest literal remain unchanged against both parents.

Historical metadata keeps its original meaning: Para 10 and Para 12 remain recorded at edition **1.3.85**, and Para 13 remains recorded at **1.3.86**. The global edition becomes 1.3.87. The review-status sequence preserves both accepted new status tokens and all preceding history.

`publication.json` seals the exact two predecessor hashes and resulting hash for each merged file, every imported file, and all new evidence. The wrapper authenticates the full accepted trees, file kinds/modes, and the complete resulting file inventory. Undeclared publication inputs are rejected. The existing generated-SQLite checksum rule remains in force.

## Shared surah 12 and native behavior

Para 12 ends at 12:52; the incoming Para 13 changes begin at 12:53. The live wrapper compares every one of the **170 retained Para 12 ayahs** with the accepted Para 10/main12 publication in all three layers: **510 exact source/runtime/export rows**. The older Para 12 whole-file publication assertion runs unchanged on its accepted checkout. Both current semantic gates also run: the six Para 10 alignment/meaning controls and the incoming Para 13 verifier covering **154 ayahs and 2,614 Arabic body words**. The full Python alignment suite is still part of CI.

All **285 native test bodies** are unchanged from the published Para 10/main12 result. Incoming Para 13 preserves its 281 accepted bodies and contributes three fixture-helper changes. `native-union.json` records the independent review: the current Java file is exactly the conflict-free `git merge-file -p` result of published 8703, common 68ccc and incoming 2982. The wrapper independently reproduces that merge using only the three authenticated texts in a temporary directory. This checks the full helper implementation as well as every test body.

## Historical workflow routing

The workflow starts with accepted Para 13 main. All **15 incoming wrapper argument tails** remain unchanged: fourteen older-history routes and the accepted Para 12 regression suite. They run through the exact incoming accepted checkout. The three additional routes from the previous Para 10/main12 workflow are also preserved verbatim behind an explicit selector for that accepted checkout. Its original current-publication gate and all sixteen boundary controls run there unchanged.

The incoming Para 13 `verify.py` remains a live workflow check. Its complete `test_review.py` runs on accepted 2982, preserving its historical 281-method publication assertion. The new wrapper verifies the combined current tree before and after each accepted replay, including failed child executions. Snapshot identity, all accepted file bytes and the permitted inventory are authenticated before and after replay.

New CLI options use the **`--main13-*` prefix**. Earlier `--accepted-lineage`, `--lineage-script`, `--lineage-snapshot`, `--snapshot`, `--accepted-check` and older history flags pass through untouched. New snapshot paths are resolved once and the same canonical path is used for authentication, command construction, working directory and final authentication. Focused controls exercise every incoming historical tail, all three prior extra tails, the old flag namespaces and the failure path.

The previous Para 10/main12 preparation block is copied exactly. The workflow additionally prepares `accepted-para10-main12` at 8703 and `accepted-main13` at 2982. All older snapshot-preparation steps remain intact, including `accepted-para13-baseline` at 68ccc.

## Verification evidence

| Check | Result | Evidence |
| --- | --- | --- |
| Both predecessor publications' complete CI | Four successful jobs each | `predecessor-ci.json` |
| Published Para 10/main12 full native CI | 285 passed across 63 batches; zero failures, errors or skips | `tests/predecessor-ci/reader-taps.log.gz` |
| Combined content rebuild | PASS | `tests/root/build-content.log` |
| Combined complete Python alignment suite | 117 passed | `tests/root/validation-tests.log` |
| Current content and metadata union | PASS, 343 content files | `content-scope.json` |
| Independent native helper/body merge | PASS, 285 exact retained bodies | `native-union.json` |
| Current focused native execution | 23 passed; zero failures, errors or skips | `tests/native/results.json` |
| New combined boundary controls | 17 passed | `tests/boundary-controls.log` |
| Actual accepted-lineage control replays | 20 original Para13 and 16 original main12-integration controls passed; combined checks passed before/after | `tests/accepted-para13-controls-route.log`, `tests/accepted-combined-controls-route.log` |

The current focused native run adds seven accepted Para 13 cases to the previous sixteen selected methods. It uses Robolectric 4.16.1 with API 35 native graphics and the 360- and 510-pixel layouts. All **465 input hashes** remain unchanged during execution. Three fresh batches preserve their exact commands, Maven logs, Surefire reports, selection and before/after hashes. `tests/run_combined_native.py` is the exact scratch driver used and retains that environment's dependency paths. This is Robolectric evidence, not a physical-device claim. The earlier 456- and 460-input receipts remain unchanged in their original folders.

The successful predecessor runs are [48303339063](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/48303339063) for published head 8703 and [48302269014](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/48302269014) for the accepted Para 13 publication. The latter ran on head `08fac73257b13ae53716291f1894c98c2de2ef4a`, whose tree is exactly the accepted 2982 tree. Its earlier cancelled run is not counted as passing evidence. Completed predecessor verification and reader logs are archived with hashes in `predecessor-ci.json`.

`tests/boundary-verification.json` identifies the candidate receipt used for those successful executions. The logs, that receipt and the final README result rows are then included in the final seal. The final current-publication verifier runs with output outside the repository; the tested implementation is unchanged apart from its self-normalized seal declaration.

## Replaying the new boundary

With the exact accepted worktrees prepared as in the workflow:

```sh
python3 docs/easy-hindi-reviews/juz-10-main13-integration-2026-12-09/integration.py --main13-current-only
python3 docs/easy-hindi-reviews/juz-10-main13-integration-2026-12-09/test_integration.py
python3 docs/easy-hindi-reviews/juz-10-main13-integration-2026-12-09/integration.py --main13-script test_review.py
python3 docs/easy-hindi-reviews/juz-10-main13-integration-2026-12-09/integration.py --main13-lineage combined --main13-script test_integration.py
```

The workflow retains the complete shared history and prior extra routes. Final verification output is written outside the repository after sealing so that the recorded evidence remains immutable.
