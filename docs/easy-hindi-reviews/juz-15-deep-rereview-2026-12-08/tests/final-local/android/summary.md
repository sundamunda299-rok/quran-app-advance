# Final latest-main Android gates

All four prescribed offline Gradle phases passed in separate JVMs, sequentially with one worker. Earlier build stages are excluded.

| Phase | Exit | Seconds | Log SHA-256 |
|---|---:|---:|---|
| 01-assemble-debug | 0 | 20.120 | `27f996f031edf565cf650b95c7c452d534a467e537f581b6263cd86952ead47c` |
| 02-assemble-release | 0 | 15.427 | `cf6054f0219a54e77eb4228fa7a1aee890aa61d029bc83f152da1012935d9363` |
| 03-lint | 0 | 23.561 | `0e1b494d48c175770f458d46545ec439556013f499330fac81a7ca4f377ab016` |
| 04-bundle-release | 0 | 30.173 | `cbc08aa6d1edef6135d607713fc7d29a1747befb1a800bb19b4fb16a8c869084` |

The 203 tracked production inputs and all 137 app assets remained unchanged across every phase. Both manifests have identical hashes in all four command receipts.

## Lint

- `core/build/reports/lint-results.xml`: 0 issues; severities {}; IDs {}.
- `app/build/reports/lint-results-debug.xml`: 45 issues; severities {"Warning": 45}; IDs {"InlinedApi": 1, "DataExtractionRules": 1, "DrawAllocation": 38, "UsableSpace": 2, "ViewConstructor": 3}.
- `app/build/reports/lint-results-release.xml`: 45 issues; severities {"Warning": 45}; IDs {"InlinedApi": 1, "DataExtractionRules": 1, "DrawAllocation": 38, "UsableSpace": 2, "ViewConstructor": 3}.

All 9 reported source files unchanged from review baseline: True. No lint suppression or source change was applied.

## Artifacts

| Artifact | Bytes | MiB | SHA-256 |
|---|---:|---:|---|
| app-debug.apk | 102213125 | 97.478 | `868fc55397d1879cd94ef47afc939828c18fb8e4534e1b1a4e95082a06f6add4` |
| app-release-unsigned.apk | 81760678 | 77.973 | `341d8a93772ea2d3f91522dfcb858b3ee3050d74d7f6bc9d51fd1923df1558de` |
| app-release.aab | 81768121 | 77.980 | `3e959669f48004622435648354e98135090a62d3056bec8a54ee169cbefd02c8` |

## Exhaustive packaged-asset comparison

PASS: all 137 final app assets, including generated SQLite and manifests, exactly match their uncompressed member bytes in each of the debug APK, release APK and release AAB. This covers 411 complete file comparisons and 368,482,397 uncompressed asset bytes per archive. There are no missing, unexpected, duplicate, mismatched or unreadable asset entries. Every archive hash and size matches the recorded fresh build. All 203 tracked production input hashes also match.

The read-only comparison used direct equality of 256 KiB-or-smaller chunks, plus full SHA-256 and byte counts. It completed in 4.940 seconds with 14,816 KiB peak RSS. Source assets, archives and production inputs remained unchanged throughout. The full per-file receipt is `final-packaged-asset-parity.json` (SHA-256 `9d4eacf566dc54ed9443a64e54376d34dee892a5dfd277cf89331826652ccd4c`).
