# Para 7 publication boundary

The accepted predecessor is main commit `5d376b0c7badfb3937517aa85a1144480b0c1f09`, tree `9a2fb64db9579e083fdd152a6e05fb85f8f8240f`, containing 3,667 tracked files. It includes the concurrently merged Para 9 review and the preceding Para 14 review. Every earlier publication receipt, native result, translation source, production reader implementation, and historical workflow remains an accepted input to this boundary.

## Current scope

`integration.py` allows exactly fourteen existing files to change:

| Files | Allowed change |
| --- | --- |
| Surah 5 and 6 source, expanded export, compact Android assets: six files | Only 5:82–120 and 6:1–110. The complete ordered inventories remain present; all 408 other row instances across the three layers remain unchanged. |
| `tools/build_easy_hindi.py` | Only edition 1.3.91, the Para 7 review metadata, and its appended review status. Builder logic and every older review record remain unchanged. |
| Both Hindi manifests | Identical metadata mirrors and the current Surah 5/6 source/runtime hashes and alignment-group counts. Every other surah entry remains unchanged. |
| `ReaderHitTest.java` | Four new Para 7 methods, a stronger existing Para 7 traversal, and seven precisely recorded helper successors. The other 302 accepted test bodies remain exact. The complete inventory grows from 303 to 307 methods. |
| Native `run_all.py` and its parallel-runner control fixture | Only the new `native-fixture-transitions.json` input is added. All existing dependencies and execution logic remain unchanged. |
| The original Juz 6–7 verifier | Four lines authenticate and reverse the new rows before its existing checks. Every previous assertion remains present. |
| The offline-content workflow | The authenticated outer replay routing, the five current Para 7 commands and the exact verify-job budget increase from 35 to 60 minutes described below. |

The fourteen-file list is closed. All other accepted files must match their original Git blob and mode. The existing generated SQLite allowance remains limited to a correct `sqlite_sha256` in the content manifest; it cannot change any other content-manifest field. New evidence is confined to this review directory and is individually hashed.

`publication.json` pins the exact before/after SHA-256 for all fourteen successors and every new evidence file. The integration control's normalized hash is included; its only normalized bytes are its own receipt-hash declaration. This prevents an edited control from satisfying an unchanged receipt. `freeze_publication.py` is an explicit authoring operation and is never invoked by CI. Before sealing it runs the current semantic, scope, metadata, native-preservation, runner, historical-preservation and workflow checks. It rejects an unrelated tracked change or an unlisted input outside this directory.

## Historical replay

The immediate accepted wrapper is `juz-09-main-integration-2026-12-09/integration.py`. The new workflow retains all **28 existing invocations and every argument**, routing them through the new Para 7 guard. The direct Para 9 integration-control script runs in the exact accepted checkout through `--para9-test test_integration.py`. Each earlier wrapper then receives the arguments it already understood. No current content is substituted into an old publication receipt.

The two direct Para 9 semantic commands remain live and unchanged: `juz-09-deep-review-2026-12-09/verify.py --json` and its `test_review.py`. They validate their own Surahs 7/8 and canonical Arabic; the Para 7 publication preserves those six source/export/runtime files as exact accepted bytes.

The outer wrapper has distinct private options:

- `--para7-current-only` runs the complete current publication check without requesting a historical replay.
- `--para7-baseline-snapshot PATH` selects the exact accepted checkout, defaulting to `$RUNNER_TEMP/accepted-para7-main9-baseline` or `/tmp/accepted-para7-main9-baseline`.
- `--para9-test test_integration.py` runs the accepted Para 9 integration controls.

Incoming `--para9-current-only`, `--para9-baseline`, and `--para9-accepted-script` remain with the accepted Para 9 wrapper. Its existing `--current-only`, `--para14-baseline-snapshot`, `--para11-test`, `--verify-current-only`, `--accepted-baseline`, and every older lineage option also pass through unchanged. Combining the private current-only option with a requested replay is rejected. A direct accepted test cannot consume an unrelated historical request.

The accepted checkout must be separate, have the exact commit and tree, and preserve every tracked file and mode. It is checked before and after execution. The current publication is also checked before and after execution, including when a replay fails. The subprocess receives its original argument order, runs from the accepted checkout, and cannot inherit Python import or Git directory overrides. Newer source files are never written into the accepted checkout.

## CI and real execution

Both offline jobs add the following exact new snapshot preparation; all existing ancestor fetches and worktree preparation remain unchanged:

```bash
accepted=5d376b0c7badfb3937517aa85a1144480b0c1f09
git fetch --no-tags --depth=1 origin "$accepted"
test "$(git rev-parse "$accepted^{tree}")" = 9a2fb64db9579e083fdd152a6e05fb85f8f8240f
git worktree add --detach "$RUNNER_TEMP/accepted-para7-main9-baseline" "$accepted"
git -C "$RUNNER_TEMP/accepted-para7-main9-baseline" diff --exit-code "$accepted" --
```

The current offline job adds `verify.py`, `test_review.py`, `verify_preservation.py`, `test_preservation.py`, and `test_integration.py` from this directory. The live Para 9, Para 10 and Para 13 semantic commands remain present. The complete native job, Android packaging and lint commands, historical replay matrix and networking restrictions remain unchanged. Only the current verify-job budget increases from 35 to 60 minutes for the observed runtime reason recorded below. Native execution discovers all 307 methods, including the four additions; it is never replaced by the focused review run.

The current guard and its negative controls can be reproduced after preparing the exact snapshot:

```bash
python3 -B docs/easy-hindi-reviews/juz-07-reread-2026-12-09/integration.py --para7-current-only
python3 -B docs/easy-hindi-reviews/juz-07-reread-2026-12-09/test_integration.py
```

The tests exercise actual refusal of changed receipts, altered old evidence, adjacent out-of-scope ayahs, missing ayahs, removed native methods, unapproved helper changes, weakened runner inputs, changed historical checks, dropped workflow commands and dirty accepted snapshots. Separate forwarding controls inspect the precise subprocess argument list and require reauthentication after failure. These controls establish publication preservation; the semantic ledgers, independent fixtures and native execution receipts establish the content and UI evidence. Each receipt retains the identity and limitations of the actual run it records.

## Preserved pre-merge results

Before Para 9 merged, the local Para 7 checkpoint was `beac302d33ec32e75f7cf7e47a747ffe89c468ee` on accepted main `590a42962349cf02859fca1803766ddddeaaa18c`. Its 28 integration controls passed, its current publication guard passed, and its inherited `--current-only` invocation successfully executed the accepted Para 14 guard. The unchanged accepted Para 14 integration suite also passed all 59 tests.

`publication-verification.json` and `tests/publication/accepted-para14-integration-tests.*` retain those actual outcomes. They do not claim to test the later Para 9 composition. `publication-before-main9.json`, `integration-before-main9.py.txt`, and `PUBLICATION-before-main9.md` preserve the exact checkpoint control/evidence bytes. `publication-tested-before-main9.json` preserves the exact earlier receipt named by the completed controls; its SHA-256 was checked against the recorded result before saving it. Current composition outcomes are recorded separately, without rewriting this history.

The Para 9 merge changes no Para 7 source, expanded export or Android asset. Its four additional native tests and its ninth-para Hindi target-count correction remain accepted. The composed native contract records the same eight Para 7 method/helper successors against that new predecessor, keeping all 303 incoming method identities and adding the four reviewed Para 7 methods.

## CI verification budget follow-up

The accepted Para 9 main run `48319228153` ended its `verify` job `148357165402` with conclusion **cancelled** at approximately 35 minutes 12 seconds. Its complete log contained no assertion failure or traceback: 163 core checks, the 6,236-address checks and corpus retrieval had passed, while Android packaging/lint had not yet been reached. The cancellation timing is consistent with the inherited 35-minute job budget; the log and normalized metadata do not definitively identify the cancellation mechanism.

The first Para 7 PR run `48322160947` then reproduced the cancellation after approximately 35 minutes 12 seconds (`verify` job `148367599840`). Its only error line was “The operation was canceled.”; no assertion failure or traceback appeared. It had passed the 57 Para 24 addendum controls and a complete offline content build and was verifying the accepted Para 24 note follow-up when interrupted. Android packaging had not started. Both historical matrix jobs and all 307 native reader methods passed in this same run. These are earlier-head results; the amended head still requires the full hosted gates.

The scoped follow-up gives only the current `verify` job **60 minutes**. Every command, assertion, network restriction, native job and historical matrix job remains unchanged. No translation, source, runtime asset, native method or fixture changes. The exact workflow transformation and its control also reject restoring the shorter budget. The new head must run the complete CI suite; an earlier run is not substituted for that gate.

`ci-budget-successor.json` records the observed predecessor evidence and exact change. The pre-budget publication/control/workflow bytes and documentation are preserved separately. Earlier receipts keep their original outcomes and tested identities.
