# Para 7 publication composed with accepted Para 8 main

The current publication baseline is **`42623728faa491c0e9920d131172e8d2de71662b`**, tree **`2d217d901c789a0ff831f1dd518fc66f22fbc559`**, containing 3,707 tracked files. This is the accepted Para 8 merge on top of Para 9. The combined metadata edition is **1.3.92**. All incoming Para 8 content, production-reader changes, fixture transitions, metadata and historical evidence are retained.

The Para 7 review remains **5:82–120 and 6:1–110**. Incoming Surah 6 rows 111–165 remain exact accepted Para 8 rows in source, export and runtime. Surah 5 retains the published Para 7 data; Surah 7 and the incoming production reader/validation-test changes remain exact accepted426 bytes. The combined Surah 6 is the published271 prefix and accepted426 suffix in every representation.

## Closed successor scope

| Accepted path group | Allowed successor |
| --- | --- |
| Surah 5/6 source, expanded export and Android runtime: six files | Only the 149 Para 7 rows. All 408 neighboring row instances remain identical to accepted426, including incoming Para 8 changes. |
| `tools/build_easy_hindi.py` | Only edition 1.3.92, the Para 7 metadata record and its appended review status. Every prior record, including `paraEightFreshReview`, and all builder logic remain exact. |
| Both Hindi manifests | Exact mirrored metadata plus the current Surah 5/6 hashes and group counts. Other surah entries remain exact. |
| `ReaderHitTest.java` | Four new Para 7 methods; the existing Para 7 traversal and seven shared helpers have exact documented before/after bodies. Incoming Para 8 behavior is preserved within those bodies. |
| Native runner and its parallel-runner control | Only our transition-file dependency is added to the complete incoming inventory. |
| Original Juz 6–7 verifier | Only the existing authenticated, read-only historical-content hook. |
| Offline-content workflow | The exact outer replay transformation described below. Incoming 60-minute verification, native and historical budgets remain unchanged. |

These are fourteen existing-file successors. Every other accepted file and executable mode is authenticated against the Git inventory. In particular, the canonical Arabic, Surah 7, incoming production `LinkedAyahTranslation.java`, incoming validation controls and every accepted Para 8 review file remain byte-identical. The existing content-manifest policy permits only a generated SQLite checksum change, paired with verification of that database.

`publication.json` pins every successor's exact before/after SHA-256 and every added evidence file. The integration control is also pinned, with only its own receipt-hash declaration normalized. `freeze_publication.py` is an explicit authoring operation and never runs in CI. Before sealing it validates current scope, metadata, native preservation, runner inputs, historical preservation, exact workflow, live Para 8 semantics and current Para 7 semantics. A changed or unknown input prevents sealing or replay.

## Accepted commands and live Para 8 semantics

All **31 incoming Para 8 wrapper invocation lines** keep their exact arguments and order. Only their executable prefix changes to this Para 7 outer guard. Incoming private flags remain unconsumed: `--para8-verify-current-only`, `--para8-accepted-baseline` and `--para8-accepted-script`. The full Para 9/14/11 and older option families also remain unchanged.

The three original direct Para 8 commands—`verify_taps.py`, `test_review.py` and `test_integration.py`—run unchanged in the authenticated accepted426 checkout through the private `--para8-test` option. Their full original preservation rules pin unrelated data to the pre-Para8 baseline; those rules correctly exclude the new Para 7 changes and are not edited or disabled.

Current Para 8 content is additionally validated on the **actual combined source/export/runtime files** by `verify_live_para8`. It uses the unchanged Para 8 compiler and semantic helper functions to check all **142 ayahs / 2,566 words**, complete card parity, paragraph reconstruction, Arabic identities, forward targets, nine continued fragments and the exact **170 independent fixtures**. Its preserved totals include 387 clauses, 3,099 linked segments, 82 shared segments and 5,689 Hindi targets including the opening. Repository preservation for this live check is supplied by the outer exact file/scope seal.

New corruption controls demonstrate that current export/runtime drift fails, changing original base/continuation fixtures fails, and a consistently wrong meaning compiled into source, export and runtime still fails the independent base fixture. These controls cannot pass by inspecting only the accepted snapshot. The complete original Para 8 controls still execute on accepted426.

## Replay isolation and CI

Private Para 7 options are:

- `--para7-current-only`: current union verification only; it rejects any simultaneous replay request.
- `--para7-baseline-snapshot`: exact accepted426 checkout; default `$RUNNER_TEMP/accepted-para7-main8-baseline`.
- `--para8-test`: one of the three exact original direct commands; it rejects leftover historical arguments.

Both offline jobs prepare the accepted snapshot with its complete commit/tree identity:

```sh
accepted=42623728faa491c0e9920d131172e8d2de71662b
git fetch --no-tags --depth=1 origin "$accepted"
test "$(git rev-parse "$accepted^{tree}")" = 2d217d901c789a0ff831f1dd518fc66f22fbc559
snapshot="$RUNNER_TEMP/accepted-para7-main8-baseline"
git worktree add --detach "$snapshot" "$accepted"
git -C "$snapshot" diff --exit-code "$accepted" --
```

The complete current publication and complete accepted snapshot are authenticated before and after every replay, including a failed replay. Environment variables that redirect Python or Git are removed. No branch tip, unpublished local checkpoint, changed old receipt or user-written path can replace the fixed accepted snapshot.

The five current Para 7 commands remain live: `verify.py`, `test_review.py`, `verify_preservation.py`, `test_preservation.py` and `test_integration.py`. The complete incoming native job is unchanged and discovers **313 methods**: 309 accepted methods plus four new Para 7 methods. The two full historical matrix jobs, every ancestor fetch, every previous argument, the networking restriction and all Android packaging/lint commands remain present.

The accepted Para 8 workflow already grants the verify job **60 minutes**. This composition preserves that exact setting; it does not apply the earlier 35→60 change a second time. The 271 head's hosted result and earlier cancellation evidence remain attributed to their actual heads. The new composition requires its own complete hosted execution.

## Historical data and concurrent Surah 6 preservation

The original Para 7 archive, preservation contract, reading ledgers and results remain immutable. `main8-preservation.json` separately authenticates the exact 19 incoming Para 8 suffix-row changes across the three Surah 6 files. That bounded inverse first reconstructs the exact published271 Surah 6 bytes; the original Para 7 inverse then reconstructs its original accepted predecessor. Both scopes are exact and disjoint. No old reading credit is assigned to changed rows.

The original historical verifier and all original controls remain runnable. The composition adds controls for tampering with either parent's rows, unexpected suffix changes and malformed composition receipts, without rewriting the earlier evidence.

## Preserved publication history

The earlier main590 composition, main5d/Para9 composition and CI-budget receipts keep their original results and tested identities. Before the Para 8 merge, the published Para 7 head was **`271dcb2e8c157ed953d8811fc430a3fa0925b5ad`**, tree **`9f591947c443e8202513ac07fb34204d4301b0e9`**. Its publication, integration control, control tests, freezer, workflow and documentation are preserved byte-for-byte in the `before-main8` archives, with hashes in `publication-main8-predecessor.json`.

Those archives and earlier execution receipts are evidence for their own versions. They are neither relabelled nor used as a substitute for current union verification. Active tools authenticate archived bytes by file hashes and do not require an unpublished local commit object. Current composition execution is recorded separately after the actual commands complete.
