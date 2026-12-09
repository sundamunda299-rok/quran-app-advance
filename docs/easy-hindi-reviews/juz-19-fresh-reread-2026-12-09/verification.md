# Para 19 verification record

## Accepted content and publication boundary

The final reviewed scope is **25:21–77, 26:1–227, and 27:1–55**: 339 ayahs,
2,611 Arabic body words, and eight opening words. The content readings began
at `c3d3baeebbf023ca6e46cbbface4cfdd1fd6f07e`. The review branch subsequently
merged accepted main `31aaaede180cda2b1ee81ca315a44479f3475b68`, including the
concurrent Para 24 publication, before final validation.

There are **79 changed source rows, 79 runtime rows, 79 expanded export rows,
14 full Hindi paragraphs, and 110 effective word cards**. All 2,611 effective
base/context/teaching-note triples agree between the runtime and expanded
export. All eight reading ledgers identify their individual ayahs and final
accepted inputs. Their coverage qualifications are stated in [README.md](README.md).
The 35 older PR #180 corrections have individual reconciliation decisions;
17 additional current-preserving successors are included in the final 79 rows.

`reviewed-inputs.json` binds the accepted semantic data and independent
fixtures. Its SHA-256 is
`f2eda2c4e1d29be945434eb8f0ab53ad9dd423649edefd317efb8196855ccea2`.
`integration-inputs.json` separately binds the accepted-main successors and
the complete new evidence directory. The two controls do not accept an
unsealed receipt or generate approval during ordinary verification.

## Local content and control checks

All commands below run from the repository root. These results concern the
final 79-row revision, rather than the earlier 67-row checkpoint.

| Command | Observed result | Evidence |
| --- | --- | --- |
| `python3 tools/build_easy_hindi.py` | PASS: 6,229 authored ayahs plus seven Fatiha ayahs | [build.log](tests/build.log) |
| `python3 tools/validate_easy_hindi.py` | PASS: 6,229 expected rows, 9,550 clauses, 76,934 groups; zero missing ayahs or pending clauses | [structure.log](tests/structure.log) |
| `python3 tools/test_easy_hindi_validation.py` | 111 tests passed | [validation-tests.log](tests/validation-tests.log) |
| `python3 tools/check.py` | 163 core checks passed; all 6,236 coordinates, 77,881 word ranges, and 31,180 archived translation texts/notes checked | [core.log](tests/core.log) |
| `python3 docs/easy-hindi-reviews/juz-19-fresh-reread-2026-12-09/verify.py` | PASS: complete scope, exact compilation, meanings, targets, readings, reconciliation, and retained historical cases | [semantic.log](tests/semantic.log) |
| `python3 docs/easy-hindi-reviews/juz-19-fresh-reread-2026-12-09/test_verification.py` | 43 semantic controls passed | [semantic-controls.log](tests/semantic-controls.log) |
| `python3 docs/easy-hindi-reviews/juz-19-fresh-reread-2026-12-09/test_integration.py` | 16 integration controls passed | [integration-controls.log](tests/integration-controls.log) |

The semantic controls deliberately inject concrete failures: a missing shared
pronoun, wrong primary reverse owner, identical Hindi words at the wrong
positions, a missing emphatic contribution, a false oath-verb attachment,
missing closing quotation, a supplied verb attached to a neighboring Arabic
word, an invented continuation, a stale export card, a missing reading, an
overwritten reconciliation correction, and weakened historical assertions.
Each must be rejected. Full-paragraph fixtures cover all 14 changed paragraphs.

The first local core-check attempt exposed an incomplete host Java installation
without the Java 17 compiler signature archive. The successful run used the
matching official Debian OpenJDK 21 compiler package with `--release 17`.
No repository code or test was changed to accommodate that environment issue.

## Native reader execution

The actual production reader classes run under **Robolectric 4.16.1, Android
API 35, native graphics**, with **360- and 510-pixel widths**. Maven 3.9.9 and
the API 35 runtime were checksum-verified. Each invocation uses a fresh bounded
test JVM, `forkCount=1`, `reuseForks=false`, and zero automatic retries.

Each receipt contains the exact command, expected method list, observed
testcase list, input hashes captured before and after execution, and log/XML
hashes. The published Surefire XML removes only host system properties; test
outcomes, timing, counts, and captured output remain. Both the original and
published XML hashes are recorded.

These local runs occurred before the final publication commit. Their recorded
Git HEAD identifies the branch checkpoint; the captured file hashes identify
the actual final working-tree assets, fixtures, and harness that were executed.

The five new methods passed on the final content with zero failures, errors,
or skipped methods. They independently assert:

| Evidence | Cases and executed assertions |
| --- | --- |
| Literal Arabic-to-Hindi ownership | 110 authored cases; 440 exact character-selection checks across both widths and layouts |
| Hindi-to-Arabic ownership | 121 authored cases; 1,312 tap/hold checks across both widths and clear/different-word states |
| Visible word cards | 114 authored cases; 456 visible base/context/note checks |
| Supplied remembering verbs | Three exact fragments; 120 no-op tap/hold checks from clear, selected, and pinned states |
| Full paragraphs and quotation | 14 exact paragraphs; 84 collapsed/expanded selection states |

The five-method evidence is in [tests/new-cases](tests/new-cases/receipt.json).
The complete Para 19 traversal and retained Para 17–20 suite are executed
separately and recorded in the final execution table below.

| Final invocation | Observed result | Receipt |
| --- | --- | --- |
| Five new independent methods | 5 passed; zero failed, errored, or skipped | [new cases](tests/new-cases/receipt.json) |
| `productionTapsForEveryJuzNineteenWord` | 1 passed; every scoped Arabic word and 5,680 local Hindi targets at each width | [complete Para 19](tests/full-19/receipt.json) |
| `juzSeventeenToTwentyIndependentMeaningsAndHindiHolds` | 1 passed; 1,527 Arabic selections, 13,964 automatic Hindi tap/hold checks, and 3,208 independent reverse checks at each width | [retained Para 17–20](tests/legacy-17-20/receipt.json) |

All **seven methods passed in three fresh JVMs**, without failure, error,
skip, or retry. All three invocations captured the same input set, unchanged
before and after execution, with input-set SHA-256
`d8bdf2002358878b850844e34625146c96a57fb3aa403b9a78b71f133420b5ac`.
The aggregate is [tests/results.json](tests/results.json).

At each width, the complete traversal checks all 2,619 Arabic body/opening
words from a different selected word and all 5,680 local Hindi targets with
fresh taps and long presses in both collapsed and expanded layouts. The
5,680 comprise 5,656 body targets and 24 opening targets. Opening-specific
assertions additionally cover 32 Arabic taps, 136 Hindi tap/holds, and 32
shared-meaning checks across the two surahs, widths, and layouts.

The inherited 1,527-case fixture remains byte-for-byte unchanged. The accepted
Para 20 overlay is also unchanged. The new review applies exactly 27 explained
Para 19 successors. Only the formerly contiguous “ग़ौर किया” assertion at
25:45 is split into the two actual Hindi words around “नहीं”; both original
lexical checks remain, and explicit reverse assertions increase from 746 to
747. The real neutral “याद करो” fragments are tested as no-ops separately.

The earlier six-method native checkpoint is retained under
`tests/pre-reconciliation/`. It predates the PR #180 reconciliation and is
not presented as proof of the final revision. An earlier failed new-case
attempt revealed four runtime/export context differences at 26:44, 26:49,
and 26:79. Those data were harmonized to the approved meanings, and strict
all-card parity plus the later successful native executions cover the repair.
No failing assertion was removed to obtain a pass.

## Preserving other published work

The accepted-main integration gate authenticates all 2,997 baseline files.
Only the 15 named Para 19 data, metadata, validation, reader-test, and workflow
successors are permitted, plus the sealed new review directory. Source rows
outside Para 19 remain exact accepted inputs. Canonical Arabic, production
Android Java, and executable Hindi-builder logic are unchanged.

All 248 accepted native test methods remain, with five added methods, for
**253 methods** in the complete CI inventory. The native CI job itself is
unchanged. The inherited current-content checks for the other paras remain
active, including the exact Para 20 data and its 5,353 body Hindi targets.

The local historical publication preflight authenticated accepted main and
all seven fixed publication snapshots before and after replay. All ten
top-level commands and their bounded delegated checks passed. The exact
arguments, snapshot identities, and outcomes are preserved in
[publication-replay-command.json](tests/publication-replay-command.json),
[publication-replay-receipt.json](tests/publication-replay-receipt.json),
[publication-replay-result.json](tests/publication-replay-result.json), and
[publication-replay.log](tests/publication-replay.log).
The complete deeper historical workflow chain is owned by the retained CI
historical jobs; this bounded local preflight does not claim to execute it.

The final live integration run passed: all 2,997 accepted files authenticated,
79 scoped source/runtime/export successors matched, all 253 native methods
retained in the current inventory, and the current Para 19 plus retained
Para 20/21/22/24/25/26/27/29 semantic checks passed. Its complete result is
[tests/integration.json](tests/integration.json). The final sealed inputs are
verified again after adding this record; no content or native fixture changes
are made during that publication step.

## Publication checks and limits

Before merge, the PR must pass the complete `Verify offline content` workflow:
the 253-method native reader suite, current offline generation and verification,
debug/release Android packaging and lint, and both historical replay jobs.
Those remote results belong to the PR's exact tested head/merge revision.
This committed local report does not predeclare their outcome.

The reading receipts record AI reviews, and the native evidence records
software execution. No human scholar review or physical-phone test is claimed.
Passing finite checks establishes the stated coverage without promising that
no future defect can exist.
