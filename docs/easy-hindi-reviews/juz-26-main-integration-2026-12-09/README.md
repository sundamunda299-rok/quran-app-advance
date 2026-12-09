# Complete Para 26 integration with accepted main

This integrates the already reviewed Para 26 candidate into the later accepted
main. It makes no claim of an additional translation reading. The original
195-ayah review, its 100 changed source rows, 539 executed expectation entries,
85 inherited fixture migrations and all reading receipts remain unchanged.

| Parent | Commit | Exact Git tree |
|---|---|---|
| Accepted main, including the fresh Para 20, 25, 27 and 29 reviews | `7200dccee529bcfaae322b8278fa1da0a2737def` | `b363fe71b304550cf905cbca053dc980295d014c` |
| Reviewed Para 26 candidate | `c25ac9e70ad5109fa8dfca226e4559770ed9f370` | `21bb2ebd5d493b3c0de1d45849186a2af26ef2c6` |

The combined Hindi edition is **1.3.74**. Every source, runtime and expanded
Para 26 file is identical to the reviewed candidate. Every other source/data
file is identical to accepted main, including the Para 27 half of surah 51.
All original review directories and publication controls retain their exact
parent bytes. The six shared merged files are separately authenticated by the
new integration contract. Canonical Arabic and production Java are identical
to accepted main, including its new Para 29 continuation-highlighting behavior.

## Shared fixture authentication

The later Para 25 review applies three precise overlays to the historical
Para 25/26 literal fixture. The Para 26 candidate had independently corrected
46 other literal rows in that file, all inside Para 26. The current readers
retain both sets of answers.

`para25-literal-predecessor.json` contains the exact accepted-main fixture
bytes. The Java/Python compatibility helper authenticates those bytes, the
exact reviewed Para 26 successor and the unchanged migration receipt. It then
checks each explained Para 26 transition and the complete resulting array.
Only that authenticated predecessor is supplied to the earlier raw-file hash
check. Actual fixture rows keep the Para 26 changes, after which the unchanged
three Para 25 overlays apply with their exact original identities and values.
No case is dropped and no broad hash exception is introduced.

## Test and metadata continuity

The native suite contains **233 methods**: all 229 accepted-main methods plus
the four Para 26 additions. The exact inherited method bodies include the
deliberate Para 26 upgrades already reviewed in its parent. All **111 concrete
Hindi validation tests** remain. The Para 25 traversal retains its reviewed
5,733 Hindi targets including openings, and Para 26 retains its 5,807 targets.
The accepted Para 20 traversal retains its 5,353 local body targets and 24
opening targets, including the complete opening-word and inherited-fixture fixes.

The builder's executable AST remains unchanged. Its metadata preserves every
accepted receipt, saves the previous latest Para 20 audit under
`priorJuzTwentyFreshRereadAudit`, and selects the unchanged Para 26 audit as
the latest review. The old review receipt continues to identify its original
edition 1.3.70; the combined pack identifies edition 1.3.74. The accepted main's
existing `priorJuzTwentyFiveFreshRereadAudit` and
`priorJuzTwentyNineSecondReadingAudit` are preserved exactly.

## Current checks and exact historical replay

`verify_integration.py` authenticates both fixed Git trees, every retained
file, the exact shared successors, review metadata and the complete native and
Python method union. It then runs the existing Para 26 semantic verifier and
the retained Para 20/25/27/29 semantic functions on the live combined data.
The Para 20 checks authenticate its unchanged reading evidence, all 171 current
ayahs, new exact semantic and supplied-fragment cases, every retained Para 17–20
fixture, and the final changed-row reread receipts. Its original complete
publication guard still runs unchanged in the authenticated main snapshot.

The original full publication gates describe their original complete trees.
They therefore run unchanged in authenticated parent checkouts. The replay
extracts each parent's entire original offline workflow body from its pinned
Git object, removes only YAML indentation, and executes it with the original
command order, arguments and working directory. This includes both content
builders, every nested publication replay, all earlier live review gates,
the Hindi/core checks and the offline Hadith checks. The pinned setup
snapshots are authenticated before and after replay. The only tracked-byte
exception is a host-generated Quran SQLite digest, which must match the
actual generated database. No other content-manifest field may change.

Both historical offline workflows run sequentially. Current global, complete
native, Android packaging and lint checks run on the combined checkout. The
historical native/Android packaging jobs are not duplicated: their original
successful CI remains attached to each parent, and the complete current
jobs verify their combined result.

Run current checks:

```sh
python3 tools/build_easy_hindi.py
python3 docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09/verify_integration.py
python3 docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09/test_integration.py
python3 docs/easy-hindi-reviews/juz-26-deep-review-2026-12-09/test_semantics.py
python3 tools/test_easy_hindi_validation.py
```

The workflow prepares the exact original baseline snapshots and invokes:

```sh
python3 docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09/verify_integration.py \
  --replay-both \
  --main-snapshot "$RUNNER_TEMP/accepted-main-before-para26" \
  --para26-snapshot "$RUNNER_TEMP/reviewed-para26-before-main"
```

The 39 integration controls check the accepted union and reject reverting
either parent's reviewed content,
changing outside-scope rows or the surah 51 boundary, changing old sealed
controls, losing native/Python methods or metadata, tampering with the new
contract, and omitting/reordering replay commands or changing their arguments
and working directories. They also reject unauthenticated SQLite exceptions
and independently mutate all three raw inputs to the fixture compatibility
helper: the live literal file, its predecessor archive and its migration receipt.

`seal_contract.py` is an explicit authoring tool for this new integration
contract. It cannot change the parent pins or any older contract. It first
verifies all independent live invariants; it never runs during CI verification.
The shared-file successor hashes must be sealed only after those changes have
been reviewed. CI receipts and the final merge identity are recorded on PR #175.
