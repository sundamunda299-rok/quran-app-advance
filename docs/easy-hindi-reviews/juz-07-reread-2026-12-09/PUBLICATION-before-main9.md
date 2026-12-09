# Para 7 publication boundary

The accepted predecessor is main commit `590a42962349cf02859fca1803766ddddeaaa18c`, tree `dfa200d25633506a1eb2786333e12d5b701848a0`, containing 3,614 tracked files. It includes the concurrently merged Para 14 review. Every earlier publication receipt, native result, translation source, production reader implementation, and historical workflow remains an accepted input to this boundary.

## Current scope

`integration.py` allows exactly fourteen existing files to change:

| Files | Allowed change |
| --- | --- |
| Surah 5 and 6 source, expanded export, compact Android assets: six files | Only 5:82–120 and 6:1–110. The complete ordered inventories remain present; all 408 other row instances across the three layers remain unchanged. |
| `tools/build_easy_hindi.py` | Only edition 1.3.90, the Para 7 review metadata, and its appended review status. Builder logic and every older review record remain unchanged. |
| Both Hindi manifests | Identical metadata mirrors and the current Surah 5/6 source/runtime hashes and alignment-group counts. Every other surah entry remains unchanged. |
| `ReaderHitTest.java` | Four new Para 7 methods, a stronger existing Para 7 traversal, and seven precisely recorded helper successors. The other 298 accepted test bodies remain exact. The complete inventory grows from 299 to 303 methods. |
| Native `run_all.py` and its parallel-runner control fixture | Only the new `native-fixture-transitions.json` input is added. All existing dependencies and execution logic remain unchanged. |
| The original Juz 6–7 verifier | Four lines authenticate and reverse the new rows before its existing checks. Every previous assertion remains present. |
| The offline-content workflow | The authenticated outer replay routing and the five current Para 7 commands described below. |

The fourteen-file list is closed. All other accepted files must match their original Git blob and mode. The existing generated SQLite allowance remains limited to a correct `sqlite_sha256` in the content manifest; it cannot change any other content-manifest field. New evidence is confined to this review directory and is individually hashed.

`publication.json` pins the exact before/after SHA-256 for all fourteen successors and every new evidence file. The integration control's normalized hash is included; its only normalized bytes are its own receipt-hash declaration. This prevents an edited control from satisfying an unchanged receipt. `freeze_publication.py` is an explicit authoring operation and is never invoked by CI. Before sealing it runs the current semantic, scope, metadata, native-preservation, runner, historical-preservation and workflow checks. It rejects an unrelated tracked change or an unlisted input outside this directory.

## Historical replay

The immediate accepted wrapper is `juz-14-fresh-reread-2026-12-09/integration.py`. The new workflow retains all **25 existing invocations and every argument**, routing them through the new Para 7 guard. Its three direct Para 14 verifier/control commands run in the exact accepted checkout through `--para14-test`. Each earlier wrapper then receives the arguments it already understood. No current content is substituted into an old publication receipt.

The outer wrapper has distinct private options:

- `--para7-current-only` runs the complete current publication check without requesting a historical replay.
- `--para7-baseline-snapshot PATH` selects the exact accepted checkout, defaulting to `$RUNNER_TEMP/accepted-para7-baseline` or `/tmp/accepted-para7-baseline`.
- `--para14-test verify.py`, `test_review.py`, or `test_integration.py` runs that accepted direct script.

An incoming `--current-only`, `--para14-baseline-snapshot`, `--para11-test`, `--verify-current-only`, `--accepted-baseline`, or any older lineage option passes through unchanged. Combining the private current-only option with a requested replay is rejected. A direct accepted test also cannot consume an unrelated historical request.

The accepted checkout must be separate, have the exact commit and tree, and preserve every tracked file and mode. It is checked before and after execution. The current publication is also checked before and after execution, including when a replay fails. The subprocess receives its original argument order, runs from the accepted checkout, and cannot inherit Python import or Git directory overrides. Newer source files are never written into the accepted checkout.

## CI and real execution

Both offline jobs add the following exact new snapshot preparation; all existing ancestor fetches and worktree preparation remain unchanged:

```bash
accepted=590a42962349cf02859fca1803766ddddeaaa18c
git fetch --no-tags --depth=1 origin "$accepted"
test "$(git rev-parse "$accepted^{tree}")" = dfa200d25633506a1eb2786333e12d5b701848a0
git worktree add --detach "$RUNNER_TEMP/accepted-para7-baseline" "$accepted"
git -C "$RUNNER_TEMP/accepted-para7-baseline" diff --exit-code "$accepted" --
```

The current offline job adds `verify.py`, `test_review.py`, `verify_preservation.py`, `test_preservation.py`, and `test_integration.py` from this directory. The live Para 10 and Para 13 semantic commands remain present. The complete native job, Android packaging and lint commands, historical replay matrix, networking restrictions and timeouts remain unchanged. Native execution discovers all 303 methods, including the four additions; it is never replaced by the focused review run.

The current guard and its negative controls can be reproduced after preparing the exact snapshot:

```bash
python3 -B docs/easy-hindi-reviews/juz-07-reread-2026-12-09/integration.py --para7-current-only
python3 -B docs/easy-hindi-reviews/juz-07-reread-2026-12-09/test_integration.py
```

The tests exercise actual refusal of changed receipts, altered old evidence, adjacent out-of-scope ayahs, missing ayahs, removed native methods, unapproved helper changes, weakened runner inputs, changed historical checks, dropped workflow commands and dirty accepted snapshots. Separate forwarding controls inspect the precise subprocess argument list and require reauthentication after failure. These controls establish publication preservation; the semantic ledgers, independent fixtures and native execution receipts establish the content and UI evidence. Each receipt retains the identity and limitations of the actual run it records.
