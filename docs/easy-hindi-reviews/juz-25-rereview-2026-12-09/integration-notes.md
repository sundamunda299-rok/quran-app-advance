# Preserving earlier publication checks

The accepted baseline for this review is commit
`78d1f837bf302a1491d2b22427d06a97987ff960`, tree
`a3dc9ef6eb18cdee903fbfb5e034f5054d83d911`. Its complete Git inventory contains
2,704 files. The second Para 27 publication gate authenticates that exact
publication, including sources outside Para 27, workflow bytes, builder
metadata and the complete review-file inventory. A subsequent, reviewed Para
25 change therefore needs a new publication scope while retaining that earlier
gate on the tree it describes.

## Exact command routing

Only these three commands move to a detached worktree at the accepted baseline:

| Original command | Position retained in the current workflow |
| --- | --- |
| `python3 docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/prior_review.py --snapshot "$RUNNER_TEMP/accepted-para27-second-baseline"` | The `prior` phase, immediately after the live second Para 27 semantic checks. |
| `python3 docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py` | First command of the `publication` phase, after the live `tools/build_content.py` command. |
| `python3 docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/test_publication.py` | Second command of the same phase, immediately after the preceding publication check. |

The nested prior-review snapshot argument still resolves to the original
accepted second Para 27 baseline. Each historical script is loaded from the
authenticated worktree, with its original script arguments and order. A failed
child process fails the phase. The interpreter's `-B` flag prevents cache writes.

The Para 24, second Para 27, Para 28 and Para 29 semantic checks remain on the
live checkout. Their mutation controls, the complete native reader suite,
offline rebuilding, content validation, Android packaging and lint also retain
their existing workflow commands. The Para 28 preservation mutation tests use
their archived baseline inputs and remain compatible with this live review.
The new Para 25 semantic gate and its mutation controls run immediately after
the live Hindi build.

`expected_workflow` defines the complete permitted workflow difference from the
accepted Git bytes: two path-filter additions, one authenticated worktree
preparation step, two new live review commands and the two phased routing
replacements above. Every other workflow byte remains unchanged. The separate
command-inventory check confirms that all three original command lines occur
exactly once with the original arguments and order in the accepted workflow.

## Authentication before and after replay

`prior_review.py` requires a separately reviewed `publication-scope.json` whose
complete SHA-256 is pinned in `SCOPE_SHA256`. Expected values are not calculated
from candidate files during verification. Every existing-file transition must
identify its accepted Git blob and exact reviewed successor SHA-256. Every new
review file has a fixed mode and digest. Only the scope document and the guard
that pins it omit their own circular self-digests.

Before and after each phase, the guard:

1. Verifies the fixed accepted commit/tree and full 2,704-file inventory.
2. Checks every live accepted file, mode and explicitly reviewed transition,
   then every new review file. Unlisted files and redirected paths are rejected.
3. Checks the entire workflow against the permitted transformation.
4. Runs the actual live Para 25 semantic and changed-row scope gate, including
   preservation of the Para 24 prefix of surah 41 and all other para content.
5. Authenticates the historical worktree's root, HEAD, tree, every accepted
   file/mode and its extra-file inventory.

The only tracked generated-file exception is the Quran content manifest's
`sqlite_sha256`. All its other fields must match the accepted manifest, and a
changed digest must match the actual generated database. Existing local build
directories and the established generated database files retain their bounded
exclusions. They do not admit extra source, fixture or verifier files.

Existing untracked Python caches cannot substitute code for authenticated
source. The live semantic import uses a new temporary `sys.pycache_prefix` and
disables bytecode writes. Historical children receive a new temporary
`PYTHONPYCACHEPREFIX`, disabled bytecode writes and no inherited `PYTHONPATH`.
The nested earlier replay inherits those restrictions.

## Focused control checks

The implementation was checked with 11 isolated controls covering a wrong
baseline tree, modified accepted snapshot bytes, attempts to use the live
checkout as history, unlisted/symlink inputs, an unsealed publication scope,
unreviewed source changes, missing/reordered/altered historical commands,
removed live workflow checks, original snapshot-argument resolution, child
failure propagation, before/after authentication and publication-command order.

A separate cache control constructed a timestamp-valid stale `.pyc`: an ordinary
import returned its cached value, while the isolated-cache import read the
current source value. The workflow's complete expected transformation was also
checked after that hardening. Execution receipts for the full accepted commands
and the sealed live publication are recorded with the overall review results.
