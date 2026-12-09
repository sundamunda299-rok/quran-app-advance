# Complete Para 26 integration with accepted main

This integrates the already reviewed Para 26 candidate into the later accepted
main. It makes no claim of an additional translation reading. The original
195-ayah review, its 100 changed source rows, 539 executed expectation entries,
85 inherited fixture migrations and all reading receipts remain unchanged.

| Parent | Commit | Exact Git tree |
|---|---|---|
| Accepted main, including the fresh Para 20, 21, 24, 25, 27 and 29 reviews | `4174b8ac7fcd8f52b3c716dc8505deca5cfe57d2` | `34f6cc5e516c7e96f832776c758b46836592a483` |
| Reviewed Para 26 candidate | `c25ac9e70ad5109fa8dfca226e4559770ed9f370` | `21bb2ebd5d493b3c0de1d45849186a2af26ef2c6` |

The combined Hindi edition is **1.3.76**. Every source, runtime and expanded
Para 26 file is identical to the reviewed candidate. Every other source/data
file is identical to accepted main, including the Para 27 half of surah 51.
All original review directories and publication controls retain their exact
parent bytes. The six shared merged files are separately authenticated by the
new integration contract. Canonical Arabic and production Java are identical
to accepted main, including its Para 29 continuation-highlighting behavior and
the exact additional connection for 30:17–18.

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

The native suite contains **243 methods**: all 239 accepted-main methods plus
the four Para 26 additions. The exact inherited method bodies include the
deliberate Para 26 upgrades already reviewed in its parent. All **111 concrete
Hindi validation tests** remain. The Para 25 traversal retains its reviewed
5,733 Hindi targets including openings, and Para 26 retains its 5,807 targets.
The accepted Para 20 traversal retains its 5,353 local body targets and 24
opening targets, including the complete opening-word and inherited-fixture fixes.
The accepted Para 21 traversal retains 5,410 local body targets and 48 opening
targets, with the two exact 30:18 continuation fragments and all new native methods.

The builder's executable AST remains unchanged. Its metadata preserves every
accepted receipt, saves the previous latest Para 21 audit under
`priorJuzTwentyOneDeepReviewAudit`, and selects the unchanged Para 26 audit as
the latest review. The old review receipt continues to identify its original
edition 1.3.70; the combined pack identifies edition 1.3.76. The accepted main's
existing `priorJuzTwentyFourFreshRereadAudit` (the earlier 82-row review),
`priorJuzTwentyFreshRereadAudit`, `priorJuzTwentyFiveFreshRereadAudit` and
`priorJuzTwentyNineSecondReadingAudit` are preserved exactly. Its
`priorJuzTwentyFourFinalRereadAudit` retains the later 91-row, 148-card review
without overwriting the earlier Para 24 receipt.

## Current checks and exact historical replay

`verify_integration.py` authenticates both fixed Git trees, every retained
file, the exact shared successors, review metadata and the complete native and
Python method union. It then runs the existing Para 26 semantic verifier and
the retained Para 20/21/24/25/27/29 semantic functions on the live combined data.
The Para 20 checks authenticate its unchanged reading evidence, all 171 current
ayahs, new exact semantic and supplied-fragment cases, every retained Para 17–20
fixture, and the final changed-row reread receipts. Its original complete
publication guard still runs unchanged in the authenticated main snapshot.
Surah 29 contains both Para 20 and Para 21. The unchanged accepted Para 21
adapter compares every current Para 20 source/runtime/export row against its
exact 7200dcce publication, including 29:1–45. The remaining 29:46–69 rows and
all other incoming content remain authenticated to the newer accepted main.
The live Para 21 checks retain all 178 source seals, compiler output, 719
semantic cases, both complete recorded readings and exact native target count.
Its original full publication and focused execution receipts are verified
unchanged on the historical parent.
The Para 24 checks retain all published and additional cases, exact structural
coverage, 91 changed rows, 16 main paragraphs and 148 effective cards, including
the nine-row/fourteen-card addendum. They use unchanged semantic functions without
invoking an earlier whole-publication check on the newer combined tree.

Surah 41 contains both Para 24 and Para 25. Complete current source/runtime/export
files for surahs 41–45 must first match accepted main exactly. The original
Para 25 source-transition helper then verifies its unchanged ledger and sealed
successors within 41:47–45:37, retaining exactly 22 changed rows and four main
paragraphs. The accepted Para 24 half remains authenticated to main. Neither
side of this boundary has a general exception, and the original complete Para 25
publication check still runs unchanged in historical replay.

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

CI runs the two historical offline workflows in separate jobs of an unconditional
`historical-replays` matrix with parents `main` and `para26`. Each job receives
its own runner, identical preparation, both exact parent checkouts and all eleven
nested snapshots. Each executes one complete original parent workflow, with
all parent, nested and live inputs authenticated before and after, including
after a failed command. Both matrix jobs are required alongside the current
verification and complete native jobs before merge. The live guard independently
checks the complete matrix, matching preparation and exact parent-selection
command before a new integration seal can be authored.

Current global, complete native, Android packaging and lint checks run on the
combined checkout. The
historical native/Android packaging jobs are not duplicated: their original
successful CI remains attached to each parent, and the complete current
jobs verify their combined result.

## Complete native suite in two isolated workspaces

`run_parallel_reader.py` retains the unchanged original runner and its exact
method discovery, batch plan, eight-method limit, bounded fresh test JVMs,
Surefire validation and input-hash checks. It runs the first original batch
before using two separate Maven workspaces for the remaining original batches.
Every method must still occur exactly once. The complete batch receipts,
logs, XML results and combined exact-coverage report use the existing artifact
layout. `test_parallel_reader.py` checks the added scheduling and isolation
behavior alongside the unchanged original runner controls.

The live publication guard derives the reader job from accepted main and
allows only the additional wrapper-test command and the reviewed parallel
invocation. The original SDK digest, Maven arguments, preparation, failure
reporting and artifact upload remain unchanged. Both new Python files are
included in the separately sealed eight-file integration inventory.

Run current checks:

```sh
python3 tools/build_easy_hindi.py
python3 docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09/verify_integration.py
python3 docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09/test_integration.py
python3 docs/easy-hindi-reviews/juz-26-deep-review-2026-12-09/test_semantics.py
python3 tools/test_easy_hindi_validation.py
```

Each historical CI job prepares the exact original baseline snapshots and invokes:

```sh
python3 docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09/verify_integration.py \
  --replay-parent "${{ matrix.parent }}" \
  --main-snapshot "$RUNNER_TEMP/accepted-main-before-para26" \
  --para26-snapshot "$RUNNER_TEMP/reviewed-para26-before-main"
```

The existing sequential local interface remains available with its original
parent order, complete commands, arguments and working directories:

```sh
python3 docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09/verify_integration.py \
  --replay-both \
  --main-snapshot "$RUNNER_TEMP/accepted-main-before-para26" \
  --para26-snapshot "$RUNNER_TEMP/reviewed-para26-before-main"
```

The 61 integration controls check the accepted union and reject reverting
either parent's reviewed content,
changing outside-scope rows or the surah 51 boundary, changing old sealed
controls, losing native/Python methods or metadata, tampering with the new
contract, and omitting/reordering replay commands or changing their arguments
and working directories. They also reject unauthenticated SQLite exceptions
and independently mutate all three raw inputs to the fixture compatibility
helper: the live literal file, its predecessor archive and its migration receipt.
The routing controls reject missing or optional matrix legs, omitted runner
preparation, an ignored parent selector, and empty/unknown/duplicate/reordered
parent selections. Execution controls verify the exact selected shell scripts,
arguments, directories and complete before/after authentication for one parent,
both parents and a failed command.
They also reject changes on either side of the 29:45–46 boundary, broadened
30:18 continuation behavior, lost Para 21 evidence or tests, omitted wrapper
controls, reused worker directories and changed native runtime arguments.

`seal_contract.py` is an explicit authoring tool for this new integration
contract. It cannot change the parent pins or any older contract. It first
verifies all independent live invariants; it never runs during CI verification.
The shared-file successor hashes must be sealed only after those changes have
been reviewed. CI receipts and the final merge identity are recorded on PR #175.
