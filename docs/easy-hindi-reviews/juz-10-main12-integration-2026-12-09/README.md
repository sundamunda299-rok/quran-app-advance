# Para 10 integration with the accepted Para 12 main publication

This is the publication boundary for the concurrent merge of the completed Para 10 review and the accepted Para 12 review. It combines their accepted results without changing either review's original evidence or interpretation. The combined easy-Hindi edition is **1.3.86**.

## Accepted inputs and exact scope

| Input | Commit | Authenticated tracked files |
| --- | --- | ---: |
| Shared accepted main | `3494c42760bf614c649965ddd54f609eb302202b` | 3,339 |
| Published Para 10, including the parallel-control fixture correction | `6f484c7991933ea3cb5976114646db009c11eb20` | 3,388 |
| Accepted main with Para 12 | `68ccc016017975b207af586010ec9fc87b3f62fd` | 3,367 |

The new boundary authenticates the complete **3,416-file union** of the accepted main and the imported Para 10 files. The exact Para 10 import set contains **59 files**: six source/export/runtime files for surahs 8 and 9, the Python alignment tests, the native input-hash runner, the corrected parallel-runner test fixtures, the easy-Hindi documentation, and all 49 files of the original Para 10 review. The source/export/runtime files for surahs 11 and 12 and all 28 original Para 12 review files remain byte-identical to accepted main.

Only **five files** are merged rather than copied from their accepted parent: the builder metadata, the two manifest mirrors, the native test class, and the workflow. `publication.json` gives each file's two exact predecessor hashes, resulting hash, and reason. Every other accepted main file is authenticated against its original Git blob. Additional publication inputs are rejected. Generated SQLite data retains the existing checksum verification rule.

`content-scope.json` independently accounts for all 343 content files: six exact Para 10 files, six exact Para 12 files, and 331 exact shared-base files. Builder algorithms and all text outside the manifest literal remain unchanged. Both historical review metadata objects retain their original edition **1.3.85**; only the combined global edition becomes 1.3.86.

## Test and workflow preservation

`native-union.json` records the exact **280 shared + 4 Para 10 + 1 Para 12 = 285** native test-body union. The complete combined Java file is the accepted Para 10 file plus the exact accepted Para 12 method insertion. All Para 10 tap, card-parity and fixture-transition helpers remain unchanged. The complete native runner still discovers this combined inventory in CI.

The workflow starts with the accepted Para 12 workflow. Its fourteen older-history command tails are compared with those in the accepted Para 10 workflow, normalizing only the two names for the same direct Para 15 script selector. The inventories must match exactly. These shared historical gates execute through the authenticated Para 12 checkout with every old argument and snapshot option preserved. The workflow additionally runs the original Para 10 publication verifier and all fourteen original Para 10 boundary controls on the exact published Para 10 checkout.

The original Para 12 `test_review.py` runs unchanged on `68ccc016017975b207af586010ec9fc87b3f62fd`, where its historical inventory correctly contains 281 native methods. Its assertion is preserved. On the combined checkout, the new boundary checks the complete 285-method union and runs both live semantic gates: the six `JuzTenDeepReviewGate` tests and the unchanged Para 12 `verify.py` covering all 170 Para 12 ayahs.

Each accepted replay is authenticated before and after execution, including failed executions. The combined checkout is checked again after a replay. A relative snapshot argument is resolved once, and the same canonical path is used for authentication, the command, its working directory, and the final check. New routing flags cannot consume older gate flags or silently discard a requested historical check.

## Verification evidence

| Check | Result | Evidence |
| --- | --- | --- |
| Complete combined content rebuild | PASS | `tests/root/build-content.log` |
| Complete Python alignment suite | 117 passed | `tests/root/validation-tests.log` |
| Original Para 10 publication controls on its exact accepted checkout | 14 passed | `tests/root/accepted-para10-controls.log` |
| Original Para 12 controls on its exact accepted checkout | 11 passed | `tests/root/accepted-para12-controls.log` |
| Independent content and builder union | PASS, 343 content files | `content-scope.json` |
| Independent native body union | PASS, 285 methods | `native-union.json` |
| Focused combined native execution | 16 passed; no failures, errors or skips | `tests/native/results.json` |
| New combined boundary controls | 16 passed | `tests/boundary-controls.log` |
| Combined live Para 10 and Para 12 publication gate | PASS before and after both accepted-lineage routes | `tests/accepted-para10-route.log`, `tests/accepted-para12-route.log` |

The native run uses Robolectric 4.16.1 with API 35 native graphics and the 360- and 510-pixel layouts. It runs the original fifteen focused Para 10 methods together with the exact new Para 12 regression. All **460 input hashes** match before and after the run. This is fresh combined evidence; the original Para 10 456-input receipts remain unchanged in their original folder. `tests/native/` preserves both batch commands, Maven logs, Surefire reports, exact method selection, before/after hashes and results. `tests/run_combined_native.py` is the exact scratch driver used for this recorded run and retains that environment's harness/dependency paths. The native evidence is a Robolectric execution, not a physical-device claim.

`tests/boundary-verification.json` records the candidate seal used for these runs. Their own logs, that receipt and the README result rows are then included in the final seal. Final verification is rerun with output outside the repository to avoid changing sealed evidence.

The original Para 10 publication receipt and its `eb11e552d8ec1e2cb47ddb38efed0188bd07e199c1b83ce41040ee2655588a0e` seal remain unchanged. The original Para 12 evidence is also unchanged. This directory supplies a new publication receipt for their combined result.

## Replaying the combined checks

The workflow prepares separate accepted checkouts at `$RUNNER_TEMP/accepted-para10` and `$RUNNER_TEMP/accepted-main12`, plus each original review's shared-base checkout. Its existing preparation steps still supply all older historical snapshots. With those exact checkouts available:

```sh
python3 docs/easy-hindi-reviews/juz-10-main12-integration-2026-12-09/integration.py --combined-current-only
python3 docs/easy-hindi-reviews/juz-10-main12-integration-2026-12-09/test_integration.py
python3 docs/easy-hindi-reviews/juz-10-main12-integration-2026-12-09/integration.py --lineage-script test_review.py
python3 docs/easy-hindi-reviews/juz-10-main12-integration-2026-12-09/integration.py --accepted-lineage para10 --lineage-current-only
python3 docs/easy-hindi-reviews/juz-10-main12-integration-2026-12-09/integration.py --accepted-lineage para10 --lineage-script test_integration.py
```

The unchanged older-history argument tails in `.github/workflows/verify-offline-content.yml` exercise the complete shared replay chain. The new receipt seals this directory's evidence; subsequent verification output should be written outside the repository rather than changing a sealed log.
