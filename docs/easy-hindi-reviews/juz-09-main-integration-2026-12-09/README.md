# Para 9 integration with accepted main

This integration preserves the published Para 14 revision
`590a42962349cf02859fca1803766ddddeaaa18c` (tree
`dfa200d25633506a1eb2786333e12d5b701848a0`) and adds the independently reviewed
Para 9 correction. The live review covers only **7:88–8:40**, all 159 ayahs.
Its reading evidence and independent semantic fixtures are in
`../juz-09-deep-review-2026-12-09/`.

## What the boundary checks

`publication.json` records the exact accepted and reviewed SHA-256 values for
thirteen existing files: two editable surahs, their four runtime/export files,
the builder metadata, mirrored manifests, native tests, native input inventory,
the synthetic parallel-runner input setup, and workflow. Every other accepted file remains authenticated against the
published tree. Only the two new Para 9 review directories may add evidence.
The accepted SQLite host-serialization exception is preserved and continues
to require a matching generated database hash.

The source, runtime and export each retain all 122 neighbouring ayahs exactly.
The 159 reviewed ayahs produce 477 scoped layer rows. Arabic source text,
translation archives and every old review fixture remain unchanged. The
retained Para 5–10 and Para 8–10 fixtures required no new transition overlay.

All 299 existing native test bodies remain exact. Four named Para 9 tests are
added. The only existing native helper change updates the independently
observed linked Hindi token count from 5,505 to 5,514. The native runner adds
the source and expanded Surah 7 files to its before/after input hashes; its
other behavior remains unchanged. Builder code is unchanged outside the
explicit Para 9 review metadata and edition `1.3.90`.

## Current and historical verification

Run the current sealed checks from the repository root:

```sh
python3 -B docs/easy-hindi-reviews/juz-09-deep-review-2026-12-09/verify.py --json
python3 -B docs/easy-hindi-reviews/juz-09-deep-review-2026-12-09/test_review.py
python3 -B docs/easy-hindi-reviews/juz-09-main-integration-2026-12-09/integration.py --para9-current-only
python3 -B docs/easy-hindi-reviews/juz-09-main-integration-2026-12-09/test_integration.py
```

The normal integration command also executes the requested accepted command
in a separate checkout at the exact published revision. Its default location
is `$RUNNER_TEMP/accepted-para9-baseline`, or
`/tmp/accepted-para9-baseline` when `RUNNER_TEMP` is absent. CI prepares that
checkout before each offline verification job. A local checkout can be supplied
with `--para9-baseline /absolute/path`.

All inherited command options pass through unchanged to the accepted Para 14
wrapper. Only `--para9-current-only`, `--para9-baseline` and
`--para9-accepted-script` belong to this wrapper. For example, the following
runs the accepted Para 14 current gate after authenticating the live Para 9
successor:

```sh
python3 -B docs/easy-hindi-reviews/juz-09-main-integration-2026-12-09/integration.py --current-only
```

The full inherited replay commands still need the same older snapshot
worktrees as the accepted workflow. This change preserves those preparation
steps, all 25 inherited integration routes and their argument order, and the
three direct accepted verifier/control routes. The accepted tree and current tree
are authenticated before and after each historical subprocess, including
when that subprocess fails. The subprocess environment cannot redirect Python
or Git to an unreviewed tree.

Historical replay is accompanied by live semantic checks: the current Para 9
verifier, the existing Para 10 semantic class and Para 13 verifier run on current
data. The wrapper separately recompiles all 151 current Para 11 ayahs and
compares all 2,657 cards, both openings, every independent semantic fixture and
the exact three continuation fragments/two source connections. The wrapper also recompiles all 227 current Para 14 ayahs and 2,499 cards,
checks all retained fixtures, seven continuations and their source connections,
six clause relationships and historical negative controls. The unmodified
full Para 14 verifier and both control suites run in the exact accepted tree;
the preserved Para 14 routes also replay the earlier Para 11 publication,
retaining their historical whole-repository preservation assertions. Current
repository preservation is enforced by this new sealed successor, including
every accepted file outside the explicit Para 9 boundary. The integration
negative tests reject altered neighbouring ayahs, old review history, native
assertions, helper code, provenance inputs, fixture bytes, workflow routes,
receipt bytes and incorrect replay checkouts.

The publication receipt is sealed only after the complete final artifacts are
reviewed. Its hash is embedded in `integration.py`; that one hash declaration
is normalized when authenticating the controller itself, avoiding a circular
file hash. Unsealed or altered receipts fail closed.

The Para 9 semantic verification and negative-control baseline remains
`0e6b6c88084d6959e15a15cc624acd9dc6bd3a21`: its Surah 7/8 and canonical Arabic
inputs are identical in the accepted Para 14 revision. The original reading
receipts retain their recorded baseline `0f71b7f554913a80c2bad45e7d4c341e3f794fe4`.
This integration uses
the newer published revision to protect the complete newly merged tree.
