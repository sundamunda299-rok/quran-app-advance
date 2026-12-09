# Independent preservation review after concurrent Para 8 merge

Date: 2026-12-09. Review is read-only against the rebuilt working tree in `/tmp/quran-para5-20261209`.

## Incoming accepted publication

- Incoming main commit: `42623728faa491c0e9920d131172e8d2de71662b` (Para 8 PR #200).
- Authenticated incoming tree: `2d217d901c789a0ff831f1dd518fc66f22fbc559`.
- Common prior main: `5d376b0c7badfb3937517aa85a1144480b0c1f09`.
- Incoming delta: **55 paths**. Six are the shared builder, manifest mirrors, reader, native test and workflow files; the remaining **49 paths are byte-identical to incoming main** in the combined working tree.

## Verdict on source, generated content, evidence and separate helpers

**PASS.** All incoming Para 8 source, generated content, review evidence, publication receipt, verification code, tests and separate runner/helper changes are preserved exactly. Comparing the complete `source-vault/easy-hindi`, `data/easy-hindi` and `app/src/main/assets/easy-hindi` paths against incoming main shows differences only in **surah 004** and the two manifest mirrors. No 006/007 content or other surah changed during the Para 5 integration.

### Exact preserved Para 8 content

| Path | SHA-256, matching incoming main |
|---|---|
| `app/src/main/assets/easy-hindi/006.json` | `9a696c2c93761b87b9c637d8f9b5058fa1ddaaad6e18dce9dc8303256c99f275` |
| `app/src/main/assets/easy-hindi/007.json` | `c6df9ec090d454f55f723a4b4b3cd7b7b85998c8ae5124cfcb07aad55f2bc825` |
| `data/easy-hindi/006.json` | `91cc580aac6c72e30e8f3b2b0228c7d70637730dc6e1cdf5966266951ece4592` |
| `data/easy-hindi/007.json` | `4e6a4d815b74288418a244b244f88873032ce631fd99b583e38f1e3332417dcf` |
| `source-vault/easy-hindi/surah-006.json` | `31ecea070d27635eee9ba76089eb351cd9c7e270c99809d3da9d08e71a028958` |
| `source-vault/easy-hindi/surah-007.json` | `53d7991038174ceb962a5df50fccb99e97f138994b69813ccb69f6daa7474dd7` |

### Evidence and separate test/helper preservation

All **40 files** in `docs/easy-hindi-reviews/juz-08-fresh-reread-2026-12-09` were compared byte-for-byte against incoming main, including `publication.json`, `integration.py`, `test_integration.py`, `verify_taps.py`, `test_review.py`, native/validation transition contracts, reading records, independent reviews and recorded results. Incoming directory tree identity: `8aa0714031610d7344992ec46008bce7cb09b8ea`.

The three additional incoming helper/test files are also byte-identical:

| Path | SHA-256, matching incoming main |
|---|---|
| `docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09/test_parallel_reader.py` | `836ddbc29526d143f6affedf4a88d68742138ff76f2f5145f0e6b068d250567c` |
| `docs/easy-hindi-reviews/native-reader/run_all.py` | `6afc846378d4e3e03d2999596334ea9ffaa678fc1a4b8c5a90ff04e31ed69e73` |
| `tools/test_easy_hindi_validation.py` | `ed7be8280e4ccc13edc935d7fdfa7cc7cde3fe0d9ca24d5c2423243d62928419` |

The comparison covers the accepted test changes and their explicit fixture successor records together; it does not replace their old expectations silently.

## Combined metadata and builder

**PASS.** Both manifest copies are byte-identical. The current metadata inventory is the exact incoming inventory plus `paraFiveFreshReview`.

- Publication version advances to **1.3.92**. The incoming `paraEightFreshReview` remains exactly unchanged, including its **1.3.91** edition.
- The incoming `reviewStatus`, including the complete Para 8 review entry, and every other incoming metadata object remain unchanged.
- The new Para 5 metadata equals the reviewed object in published commit `2ea5f8b9dfca4bc44a9324e7b40d5ee6db825984` apart from advancing its edition to 1.3.92. Its tree is `1aa90e25cac9c5bd92fd58497942ac1a55fda3ce`; comparison does not depend on a locally unpublished commit.
- Only the surah 4 manifest record differs from incoming main, and only its source hash, runtime hash and alignment-group count may differ. Surah inventories and all other records are exact.
- Independently recomputed source/runtime hashes and runtime alignment-group counts agree with the manifest for surahs 4, 6 and 7.
- Builder AST comparison removes only the manifest values: the remaining builder algorithm is identical to incoming main. Every incoming manifest expression except the publication version is also AST-identical; the only added expression is `paraFiveFreshReview`.

Reviewed rebuilt manifest SHA-256: `dd3cf0f47cd4ea04c7b41dfba7e99940273b187aae8cd999ed8719db4271e7ed`.
Reviewed rebuilt builder SHA-256: `0626885a6eae92d9ce83e8322d05c421059cff88cf7fb46e0d68f78abefa389e`.

## Constraints read from the preserved incoming publication gate

The incoming gate pins the exact prior 5d376b0 publication and preserves its historical replay commands and arguments. Its current checks require complete Para 8 semantics for **142 ayahs / 2,566 words**, retained live Para 9 semantic checks including independent fixture checks and negative controls, and retained Para 11/14 live verification. Its old full Para 9 preservation verifier cannot run directly against current surah 7 after Para 8; the incoming retained-live function is the appropriate current semantic path.

### Independent Java/native union review

The separate reviewer of the merged Java/native diff reported **PASS**:

- Production reader code equals incoming main except the intended adjacent **4:24 → 4:23** routing condition and its explanatory comment.
- All incoming Para 8 destinations remain intact: **6:157 → 6:156**, and the earlier-reader searches for **7:65, 7:73, 7:80 and 7:85**. The exact authored word-ID guard is unchanged.
- There are **313 distinct native test methods**: all 309 incoming methods plus the four reviewed Para 5 additions, with none missing or duplicated.
- All 309 incoming test bodies are byte-identical except the two documented Para 5 fixture-loader substitutions. Those two successor bodies and all four new Para 5 methods match published Para 5 commit `2ea5f8b9dfca4bc44a9324e7b40d5ee6db825984` exactly.
- The remaining native diff consists of the planned Para 5 overlay/helper additions, full-gesture inclusion and the **5,447** local-target count. No incoming Para 8 assertion or helper was removed.

This is the other reviewer’s independent static union check, incorporated here with attribution. This report does not claim a second native execution.

## Final independent control-file review

**PASS; no blocking gate, workflow or preservation regression found.** This final follow-up reads the complete resolved `integration.py`, the `test_integration.py` delta against published Para 5, the native-contract delta and the full workflow delta against incoming main.

### Accepted history and current semantics

- The successor gate pins incoming commit `42623728faa491c0e9920d131172e8d2de71662b`, tree `2d217d901c789a0ff831f1dd518fc66f22fbc559`, and **3,707** accepted tracked files. Every unchanged incoming file is checked against its accepted Git blob and mode. Only the nine stated Para 5 successor paths have specialized change checks.
- Historical replay uses an independent authenticated archive of that incoming commit. The archive's commit, tree, inventory, modes and file contents are checked before and after replay. The existing narrow regenerated-SQLite digest allowance retains its content-manifest and actual-database checks.
- Current Para 5 verification runs on the actual combined checkout. Current Para 8 verification also runs in full on that checkout, requiring **142 ayahs / 2,566 words**, using the pinned published Para 5 commit/tree as the outside-Para-8 comparison. No locally unpublished commit is required.
- The byte-preserved incoming `verify_retained_live_semantics` runs current Para 9 data checks, independent fixtures and historical negative controls, plus current Para 11/14 semantic checks. Their original publication contracts still replay on their original accepted trees.
- Replay uses checked subprocesses and cleaned Python/Git environment variables. Both archive authentication and current verification run again in nested `finally` blocks even if the historical command fails. Para 5 current-only mode cannot swallow a requested replay; its accepted-script option cannot swallow historical arguments.
- File checks continue to reject symlinks, redirected paths, missing accepted inputs, unexpected paths outside the new review directory, and unreviewed native or renderer mutations. New review files remain constrained to regular non-executable files in their own directory. Existing Para 8 files, runners, tests and evidence are outside the mutable successor set.

### Workflow preservation

An independent reverse-diff comparison removed only the documented Para 5 additions and reversed the documented command routing; the result equals the incoming workflow **byte-for-byte**.

- All **31 incoming wrapper invocations** retain their complete argument suffixes, ordering and multiplicity.
- All three incoming direct Para 8 scripts (`verify_taps.py`, `test_review.py`, `test_integration.py`) execute with their unchanged zero-argument entry points on the authenticated incoming archive. Their frozen publication checks were routed, not disabled. Current Para 8 semantic checks remain part of every live successor verification.
- The incoming **60-minute** verification budget, both Para 8 snapshot-preparation steps, all prior snapshot arguments and accepted-script options, current native/build/validation/APK commands, and network-isolation shell are preserved.
- The two added preparation steps fetch and check both incoming main and published Para 5 commit/tree identities before preparing the independent incoming-main archive. The only other additions are review-directory triggers and the current Para 5 verifier/control invocations.

### Controls and native contract

All **32** previously reviewed Para 5 integration test methods remain; **three** additional methods protect immutable incoming Para 8 files, all six incoming Para 8 native test bodies, and the published preservation tree, giving **35** methods. Existing workflow and route tests now cover the enlarged accepted inventory, all 31 routes, the incoming 60-minute budget, incoming snapshot preparations and every accepted direct script.

The native contract changes the accepted/current inventory from 303/307 to **309/313**, retains the exact four Para 5 addition hashes and two permitted fixture-loader substitutions, and pins the independently reviewed combined helper digest. The gate verifies every preserved method body against incoming main plus those explicit substitutions. The separate native union result above provides the corresponding source-level review; this reviewer did not rerun the test suite.

### Final reviewed control hashes

| Artifact | SHA-256 |
|---|---|
| `docs/easy-hindi-reviews/juz-05-deep-review-2026-12-09/integration.py` | `7e574f6d627b1d687270d8480fdfc31c5bbdce4a5552e5c9f35d523ac88ea654` |
| `docs/easy-hindi-reviews/juz-05-deep-review-2026-12-09/test_integration.py` | `b0af149ecb306cc93523bb1170fb9886e535527118865484d57dbefe3e956a14` |
| `docs/easy-hindi-reviews/juz-05-deep-review-2026-12-09/native-contract.json` | `35c89ae69d70f6e63cdd22c9e034eaee144e89d327ca30d0310b4eed50c4b29f` |
| `.github/workflows/verify-offline-content.yml` | `04169921359431fc6329841d8f4501c51a7286e6901251a2a3df61f6ba0c8ad5` |

The 49 incoming nonconflicting paths were re-compared after the final control-file resolution and remain byte-identical to incoming main. The rebuilt manifest and builder hashes recorded above remain current.

## Verification scope

This review uses immutable incoming Git blobs, exact current byte comparisons, JSON metadata comparisons, independently recomputed digests/group counts, builder/test AST comparisons, an independent workflow reverse-diff comparison, and manual control-flow review. It does not duplicate the project's full CI or claim physical-device testing. No repository source, generated data, shared code or git ref was edited by this reviewer.
