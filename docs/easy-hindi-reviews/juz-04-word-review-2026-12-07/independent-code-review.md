# Independent code and retained-evidence review

**Snapshot: initial commit `d7a07df98dea7e5802007407b837362429148818`.** The reviewed hashes and overlay checks below identify that initial snapshot. Later note-only corrections require the separately recorded refreshed inverse checks; they do not retroactively change this initial evidence. Exact originals are retained under `tests/initial-d7a07df/`.

**Decision: accepted; no blocking defect found in the reviewed changes.**

Reviewer: `arabic_reference`, independently of the QA implementation author. Date: 2026-12-07. Baseline: `1fd54220d61528a19deeebfad944b6c0b635468e`.

This review inspected the Java test changes, production-class preparation, Maven/API configuration, workflow filters, all new fixture entries, changes to retained fixtures, and the Para 4 inverse overlay. It does not claim a local Android execution or replace the final GitHub CI result.

## Test retention and meaningful assertions

All **138 previous JUnit test methods remain**, with **three new methods** for **141 total** and no `@Ignore`. The retained focused literal fixture keeps all 85 cases; the previous Para 3/4 final fixture keeps all 24 literal cases and all 18 note cases. Existing case identities remain present. Updated expectations follow the independently reviewed content changes: for example, 4:23 now separates the auxiliary **था** from the marital-relation verb, instead of expecting both words to highlight the whole predicate.

The new standalone fixtures contain **193 literal selections, 228 reverse targets and 31 base/context/note cases**. Together with the two retained literal files there are 302 literal cases, of which 292 belong to Para 4. Expected strings, anchors and Arabic positions are explicitly authored JSON values. The independent literal helper compares exact selected letter/mark/digit positions against those values, rather than deriving the expected selection from production owners. It rejects missing or ambiguous anchors. Reverse expectations come directly from each fixture's Arabic position. Shared ownership is handled deliberately: the forward 4:4 word 8 case includes **दे दें**, while its reverse fixture selects primary word 6; the shared **तुमने** at 4:23 selects word 32 in reverse.

The historical base-card assertion change does not hide an absent meaning. It still checks the exact stored base and the visible context, and requires a separate **आम अर्थ:** line whenever the base differs from the context. When they are equal, the same meaning is already displayed as the context.

## API 35, production classes and selection state

The test class specifies Robolectric SDK 35 and native graphics. Its new `@Before` additionally asserts both `RuntimeEnvironment.getApiLevel()` and Android's `Build.VERSION.SDK_INT` equal 35. `prepare.py` copies the current production `QuranText`, `LinkedAyahTranslation`, `ReadingAlignment`, `RoundedTextHighlight`, stores and supporting classes, and records their hashes. The harness loads packaged Hindi assets and the bundled Amiri Quran font, then delivers Android `MotionEvent` gestures to these production views.

The complete Para 4 traversal explicitly runs at **360 and 510 pixels**, each constrained with `MeasureSpec.EXACTLY`. Its count assertions cover **131 ayahs, 2,506 Arabic body words, four opening words and 5,574 linked Hindi runs per width**. Hindi targets run in collapsed and expanded layouts. New literal and card helpers loop over both widths; reverse fixtures additionally loop over tap/hold and both layouts.

Selected-state checks cannot pass merely because a target was preselected. Every Hindi gesture must emit exactly one fresh callback containing the independently expected word and tap/hold identity. The complete traversal also checks actual Arabic underlines and Hindi selected spans. For Arabic reselection, the expanded-start branch selects a different word, verifies that seed, then requires the target identity and exact painted selection after the tap. Every retained phrase member must have its own nonempty base, context and teaching note.

The workflow adds the new review directory to both push and pull-request filters. Existing production/source/data filters and the full `-Dtest=ReaderHitTest` execution remain. The retained Para 6/7 verifier is still called by the offline CI job, so the new overlay is exercised through that gate. No prior test job or packaging/lint gate was removed.

## Exact historical inverse and rejection checks

The pinned gzip receipt has SHA256 `c54ac27d48af4e97aefe779474b3ff87c0a4212032ecd0e51d9258a97dd051d4`. It covers exactly source 004, expanded 004 and runtime 004, with 22 changed rows in each, all confined to 4:1–23. The loader verifies its pin, ancestry, paths, unique ordered row identities and zero added Para 6 reading credit. The inverse checks current whole-file identity, exact current/prior row hashes, unique row bytes and the reconstructed historical whole-file hash, before applying the older Para 5 overlay.

I independently executed the inverse for each of the three files and compared the result directly with `git show` at the baseline: **all reconstructed bytes matched exactly**. All 153 protected rows, 4:24–176, also compare equal individually. Sixteen bounded negative checks rejected a corrupt receipt, extra outside bytes, an omitted restoration row, incorrect current/prior row digests and an incorrect historical whole-file digest. Their results are recorded in [independent-overlay-check.json](independent-overlay-check.json). No production or fixture file was mutated by these checks.

## Execution limit

Acceptance here covers code, independently specified expectations and exact retained-evidence reconstruction. Final API 35 execution, full tests, lint and packaging must pass on the final integration head. The local environment record explicitly states that local Android simulation and packaging were not executed; this review makes no physical-device or AVD claim.

## Reviewed file identities

The following hashes identify the files inspected for this review.

| File | SHA256 |
| --- | --- |
| `docs/easy-hindi-reviews/native-reader/ReaderHitTest.java` | `0547793bb3da0baa264be77dc2b659a70c107b93b7def849160eac0a7989e5b8` |
| `.github/workflows/verify-offline-content.yml` | `6c83a154af5ad691961b5564c23213567932cbc8c8dd8ab7f531be148eb4c19c` |
| `docs/easy-hindi-reviews/juz-06-07-fixes-2026-12-07/verify.py` | `ddeddf6540fb4c4bf1f55be0c3870aaab119e469242de0ecc8980c1129cd11c2` |
| `docs/easy-hindi-reviews/juz-04-word-review-2026-12-07/literal-cases.json` | `9be6485b8ce15dd8944cd13e54676f574553939f62be11d0c7ea51b3ea441efa` |
| `docs/easy-hindi-reviews/juz-04-word-review-2026-12-07/reverse-cases.json` | `f21f3ec13e4a3c570eecda242e962479d83ce39ae0c54b0341baa2fa36ae4c2e` |
| `docs/easy-hindi-reviews/juz-04-word-review-2026-12-07/note-cases.json` | `94a8c48d71e70fb63011f7bb2bc495f8ce29595a9dd05f812e64a30a7cacc52b` |
| `docs/easy-hindi-reviews/juz-04-word-review-2026-12-07/retained-para6-identity.json.gz` | `c54ac27d48af4e97aefe779474b3ff87c0a4212032ecd0e51d9258a97dd051d4` |
