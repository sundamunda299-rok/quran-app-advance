# Para 7 publication composed with accepted Para 5 and Para 8 main

The current publication baseline is **`1f8e215ace453f1726da3cd7a26d82cb77c87a81`**, tree **`a3e8b11ae27e7fbc0c8c1612bc3573560e73e93d`**, containing 3,730 tracked files. This is the accepted Para 5 merge on top of Para 8 and Para 9. The combined edition is **1.3.93**. All incoming Para 5/8 content, production-reader behavior, fixtures, metadata and evidence are preserved.

The Para 7 review remains **5:82–120 and 6:1–110**. All source/export/runtime Surah 5 and 6 files remain exactly the published **0dd** files; no content changes were needed for this merge. Surah 4, Surah 7, the production reader and validation controls remain exact accepted1f8 bytes. The existing Surah 6 composition still consists of the published271 Para 7 prefix and accepted426 Para 8 suffix.

## Closed successor scope

| Accepted path group | Allowed successor |
| --- | --- |
| Surah 5/6 source, expanded export and Android runtime: six files | Only the 149 Para 7 rows. All 408 neighboring row instances remain identical to accepted1f8, including incoming Para 8 changes. |
| `tools/build_easy_hindi.py` | Only edition 1.3.93, the Para 7 metadata record and its appended review status. Every prior record, including `paraFiveFreshReview` and `paraEightFreshReview`, and all builder logic remain exact. |
| Both Hindi manifests | Exact mirrored metadata plus the current Surah 5/6 hashes and group counts. Other surah entries remain exact. |
| `ReaderHitTest.java` | Four new Para 7 methods; the existing Para 7 traversal and seven shared helpers have exact documented before/after bodies. Incoming Para 5 and Para 8 behavior is preserved within those bodies. |
| Native runner and its parallel-runner control | Only our transition-file dependency is added to the complete incoming inventory. |
| Original Juz 6–7 verifier | Only the existing authenticated, read-only historical-content hook. |
| Offline-content workflow | The exact outer replay transformation described below. Incoming 60-minute verification, native and historical budgets remain unchanged. |

These are fourteen existing-file successors. Every other accepted file and executable mode is authenticated against the Git inventory. In particular, the canonical Arabic, Surahs 4/7, incoming production `LinkedAyahTranslation.java`, incoming validation controls and every accepted Para 5/8 review file remain byte-identical. The existing content-manifest policy permits only a generated SQLite checksum change, paired with verification of that database.

`publication.json` pins every successor's exact before/after SHA-256 and every added evidence file. The integration control is also pinned, with only its own receipt-hash declaration normalized. `freeze_publication.py` is an explicit authoring operation and never runs in CI. Before sealing it validates current scope, metadata, native preservation, runner inputs, historical preservation, exact workflow, live Para 8 semantics and current Para 7 semantics. A changed or unknown input prevents sealing or replay.

## Accepted commands and current semantics

All **34 incoming Para 5 verification/replay wrapper lines** keep their exact arguments and order, with only the executable prefix changed to the Para 7 outer guard. The **two `--para5-prepare-snapshot` calls remain completely unchanged**, including their executable prefix. They prepare the independent accepted426 archive before the new Para 7 snapshot exists. The published Para 5 preservation commit `2ea5f8b9dfca4bc44a9324e7b40d5ee6db825984` and its explicit incoming fetch/tree check also remain unchanged.

Incoming Para 5 private flags are passed through: `--para5-current-only`, `--para5-baseline`, `--para5-accepted-script` and `--para5-prepare-snapshot`. All Para 8/9/14/11 and older option families also remain unconsumed and unchanged.

The original Para 5 **`verify_content.py` and `test_content.py` remain direct live commands**. Their full verifier already limits preservation to Surah 4 and canonical inputs, so it is compatible with the disjoint Para 7 changes and new global edition. It checks all124 ayahs/2,579 card triplets, exact compiled source/export/runtime ownership, literal fixtures, the4:23→4:24 continuation, untouched Surah4 row bytes and its manifest entry. No replacement or reduced Para 5 checker is introduced.

Only the original Para 5 `test_integration.py` moves to the exact accepted1f8 checkout through `--para5-test`. The older full Para 8 verifier/tests continue unchanged through the incoming Para 5 accepted-script routes on authenticated426; their original preservation pins are kept.

Current Para 8 content is additionally validated on the **actual combined source/export/runtime files** by `verify_live_para8`. It uses the unchanged Para 8 compiler and semantic helper functions to check all **142 ayahs / 2,566 words**, complete card parity, paragraph reconstruction, Arabic identities, forward targets, nine continued fragments and the exact **170 independent fixtures**. Its preserved totals include 387 clauses, 3,099 linked segments, 82 shared segments and 5,689 Hindi targets including the opening. Repository preservation for this live check is supplied by the outer exact file/scope seal.

New corruption controls demonstrate that current export/runtime drift fails, changing original base/continuation fixtures fails, and a consistently wrong meaning compiled into source, export and runtime still fails the independent base fixture. These controls cannot pass by inspecting only the accepted snapshot. The complete original Para 8 controls still execute on accepted426.

## Replay isolation and CI

Private Para 7 options are:

- `--para7-current-only`: current union verification only; it rejects any simultaneous replay request.
- `--para7-baseline-snapshot`: exact accepted1f8 checkout; default `$RUNNER_TEMP/accepted-para7-main5-baseline`.
- `--para5-test`: the exact original Para 5 integration-control command; it rejects leftover historical arguments.

Both offline jobs prepare the accepted snapshot with its complete commit/tree identity:

```sh
accepted=1f8e215ace453f1726da3cd7a26d82cb77c87a81
git fetch --no-tags --depth=1 origin "$accepted"
test "$(git rev-parse "$accepted^{tree}")" = a3e8b11ae27e7fbc0c8c1612bc3573560e73e93d
snapshot="$RUNNER_TEMP/accepted-para7-main5-baseline"
git worktree add --detach "$snapshot" "$accepted"
git -C "$snapshot" diff --exit-code "$accepted" --
```

The complete current publication and complete accepted snapshot are authenticated before and after every replay, including a failed replay. Environment variables that redirect Python or Git are removed. No branch tip, unpublished local checkpoint, changed old receipt or user-written path can replace the fixed accepted snapshot.

The five current Para 7 commands remain live: `verify.py`, `test_review.py`, `verify_preservation.py`, `test_preservation.py` and `test_integration.py`. The complete incoming native job is unchanged and discovers **317 methods**: 313 accepted methods plus four new Para 7 methods. The two full historical matrix jobs, every ancestor fetch, every previous argument, the networking restriction and all Android packaging/lint commands remain present.

The accepted Para 5 workflow retains the verify job **60 minutes**. This composition preserves that exact setting; it does not apply the earlier 35→60 change a second time. The271 hosted result,0dd run state and earlier cancellation evidence remain attributed to their actual heads. The new composition requires its own complete hosted execution.

## Historical data and concurrent Surah 6 preservation

The original Para 7 archive, preservation contract, reading ledgers and results remain immutable. `main8-preservation.json` separately authenticates the exact 19 incoming Para 8 suffix-row changes across the three Surah 6 files. That bounded inverse first reconstructs the exact published271 Surah 6 bytes; the original Para 7 inverse then reconstructs its original accepted predecessor. Both scopes are exact and disjoint. No old reading credit is assigned to changed rows. The later Para 5 merge changes none of these six files, so this composition receipt and both original inverses remain unchanged.

The original historical verifier and all original controls remain runnable. The existing main8 composition added controls for tampering with either parent's rows, unexpected suffix changes and malformed composition receipts, without rewriting the earlier evidence.

## Preserved publication history

The earlier main590 composition, main5d/Para9 composition and CI-budget receipts keep their original results and tested identities. Before the Para 8 merge, the published Para 7 head was **`271dcb2e8c157ed953d8811fc430a3fa0925b5ad`**, tree **`9f591947c443e8202513ac07fb34204d4301b0e9`**. Its publication, integration control, control tests, freezer, workflow and documentation are preserved byte-for-byte in the `before-main8` archives, with hashes in `publication-main8-predecessor.json`.

Those archives and earlier execution receipts are evidence for their own versions. They are neither relabelled nor used as a substitute for current union verification. Active tools authenticate archived bytes by file hashes and do not require an unpublished local commit object. Current composition execution is recorded separately after the actual commands complete.

Before the Para 5 merge, the published Para 7/8 union was **`0ddc6a11023129f40f0f483bb94d34dea3326910`**, tree **`7a6e9f9a67504e66c285c80da79aefcc86af9864`**. Exact publication/control/test/freezer/workflow/documentation bytes are preserved in the `before-main5` archives and authenticated by `publication-main5-predecessor.json`. The31 current and42 accepted controls recorded for that version remain historical results. The current accepted1f8 replay and integration controls receive separate execution receipts after running. Earlier pending or completed hosted results are never substituted for this union's required317-method native suite and complete offline/Android gates.
