# Independent review of the Para 4 / Para 6 integration

Reviewed on 2026-12-07 by the independent Arabic/reference reviewer after the
combined 1.3.42 content build. **Accepted: no integration blocker found.** This
review verifies preservation of the previously reviewed content and test
coverage. It does not add semantic reading credit or claim that the final
combined native CI has already completed.

## Exact parents and content preservation

The integration combines the note-corrected Para 4 parent
`5ee79e2e807daa587e017e1de35430ee6bfae5d1` with the actual merged Para 6 main
commit `878b7fbebbe5abc16e3e1d6bdad67063db713a90`. Their common parent is
`1fd54220d61528a19deeebfad944b6c0b635468e`.

I independently compared the final source, expanded export, and runtime
content with those Git objects. All three complete Surah 003 files equal the
Para 4 parent byte-for-byte; all three complete Surah 005 files equal the
upstream parent byte-for-byte. In every shared Surah 004 file:

- Rows 4:1–23 equal the Para 4 parent.
- Rows 4:148–176 equal the merged upstream parent.
- All 124 rows 4:24–147 equal both parents and the common parent.
- All 176 row identities remain present and ordered.

Consequently, all **131 Para 4 ayahs** and all **110 Para 6 ayahs** retain their
previously reviewed source, export, and runtime objects. This is an identity
check following the earlier manual readings, not a new reading inferred from
hashes.

I also reconstructed the parents directly from their Git row objects,
independently of the integration receipt and its restoration implementation.
Undoing only Para 4 produces the exact complete upstream file bytes. Undoing
only Para 6 produces the exact complete Para 4 file bytes. Both reversal
orders produce the exact complete common-parent file bytes. This protects
serialization, envelope fields, whitespace, and untouched content as well as
the reviewed JSON rows. The actual verifier returned those same upstream
bytes for all three files.

| Shared file | Para 4 changed rows | Para 6 changed rows | Final SHA-256 |
| --- | ---: | ---: | --- |
| `source-vault/easy-hindi/surah-004.json` | 22 | 25 | `6a8fdcd1ae02a4e8a2b108d5d55ba6394890cf59eabc833a7ed60a422d1aa40a` |
| `data/easy-hindi/004.json` | 22 | 23 | `b5d74a71cc9ac218d6ec570cb2d8415e27ac097e72e4b554b955ace23ef86a42` |
| `app/src/main/assets/easy-hindi/004.json` | 22 | 25 | `df2915e9fe2e122eed6f40dd0dd26a7e8e6621648991dd37ff5111e1280febd6` |

## Strict historical identities

I read the new integration functions and the complete new corruption-test
section. The combined identity pins both actual parents, their common
parent, the three exact shared-file states, the original receipt hashes, and
the disjoint ranges. Its SHA-256 is
`c367e27eae113e1d496db2e890755eb3d79987ee4ace79b40549c76ab064f080`.

The original Para 4 receipt remains exactly the `ff4dcddd...` receipt from
the corrected parent. The original Para 5 receipt, Para 6 archive, and
upstream Para 5/6 integration identity also remain byte-identical to their
reviewed parents. The integration does not replace these archives or loosen
their row hashes. Both exact reversal orders are checked before the existing
historical Para 5/6 restoration proceeds.

All **18 upstream overlay tests** remain, with **8 additional tests** for
the combined Para 4/6 state. The additional tests cover altered reviewed and
untouched rows even after updating the current-file digest, omitted deltas,
before/after row pins, every parent-file pin, valid-JSON envelope and trailing
byte drift, a tampered integration identity, and a tampered original Para 4
archive. I inspected the actual-tree
[26-test passing log](tests/integration-overlay-regressions.log) and the
[passing historical gate log](tests/integration-historical-gate.log) produced
by the QA agent.

## Reader methods, fixtures, and production execution

Independent method extraction finds **145 distinct `@Test` methods**: all
141 from the Para 4 parent and all 142 from upstream, with 138 shared methods.
Every final test-method body exactly matches one of those reviewed parents.
No test method was dropped, duplicated, or invented while resolving the
merge. The three Para 4 fixture methods and four complete Para 6 fixture
methods all remain.

All **54 case JSON files** across the retained review directories are
byte-identical to the appropriate parent: six files carrying Para 4 changes,
twelve carrying upstream changes, and 36 unchanged files. No fixture file
required a conflicting merge. The independent literal, reverse-owner, and
word-card expectations therefore retain their reviewed values.

I read the complete Java diffs against both parents. The shared traversal
conditions preserve both `fourthJuzOnly` and `sixthJuzOnly` checks. Para 4
still tests 131 ayahs, 2,506 body Arabic targets, four opening targets, and
5,574 linked Hindi targets at 360 and 510 px. Para 6 retains its upstream
110-ayah / 2,503-body-target traversal and 5,455 Hindi-target assertion.
Expanded Hindi clauses, selecting Arabic from another selected word, exact
phrase-member meanings, and fresh reverse tap/hold callbacks remain covered.
The explicit API 35 assertions run before every method.

Production reader classes, `prepare.py`, and `pom.xml` are unchanged from
upstream. Preparation still copies the actual production classes. The
upstream asset-cache change is retained; the bounded runner checks input
hashes before and after execution, so the cached asset snapshot cannot
silently justify a changed final input.

## Bounded runner and workflow

`run_all.py` and its test file remain byte-identical to upstream. I read the
runner: it discovers every test, executes fresh bounded Maven JVM batches,
checks exact method multiplicity and Surefire suite/count agreement, rejects
missing, extra, duplicate, skipped, failed, errored, or rerun outcomes, and
requires unchanged inputs. I inspected the QA agent's actual-tree
[21-test passing regression log](tests/integration-runner-regressions.log),
including killed-process, malformed-report, and input-drift rejection.

The workflow retains both review path filters, the bounded full-suite runner,
the existing offline validation and Android packaging/lint gates, and the
checksum-authenticated Maven mirror fallback. It now also preserves each
batch's `maven.log` alongside the aggregate input/results and batch receipts,
so the final CI review can inspect actual width and target diagnostics.

| Reviewed implementation | SHA-256 |
| --- | --- |
| `ReaderHitTest.java` | `d22be588061422fde30dda7363480bfb03672f5088a0fdf1770d759ef4709dcd` |
| `verify.py` | `3c3c0add00e3cb3ef44930426cf234c1e4c4a1c7287bd886a60fdbe71dc75f5b` |
| `test_para6_overlay.py` | `1d1a97cd301623c96ea2fe6c61f8e8bdfd8ecb90ac6cfe081e06cbe397ef82f9` |
| `run_all.py` | `0cd890adba8e45fd73326c4b3b683a678bd6f1a551256ccc91c06f218aab9ee0` |
| `verify-offline-content.yml` | `c27b35ee9e5e177b30115db966f79ef19b33056be9187dc3e7fa4cc836b8a7e3` |

The earlier 141-method CI success applies to the initial Para 4 snapshot.
The combined 145-method native run and the final Android build/lint results
must be recorded against the subsequently published integration head.
