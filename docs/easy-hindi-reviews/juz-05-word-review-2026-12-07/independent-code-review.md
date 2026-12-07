# Independent code and retained-evidence review

Date: 2026-12-07

Reviewer: independent second-half semantic reviewer, performing a separate code review after the content freeze.

Baseline: `3a61b4c8d802d2fc51a593775993b29095ec9da1`.

## Conclusion and scope

No confirmed defect, test bypass, removed test case, or weakened historical integrity check was found in the reviewed changes.

This was a **read-only diff review, helper-code inspection, and independent baseline/receipt comparison**. The reviewer did not change code, production data, or fixtures and did not rerun the full native, Hindi-data, lint, or build suites during this review. **Full native/build/lint execution and its results belong to the testing agent and the associated test evidence; they are not independently executed results of this code review.** This document records the state inspected before those final gate results were reported.

Files and areas reviewed:

- `docs/easy-hindi-reviews/native-reader/ReaderHitTest.java`: the complete diff and the literal, reverse, visible-meaning, neutral-touch, and complete-traversal helpers used by the changes.
- `.github/workflows/verify-offline-content.yml`: both event path filters and the retained suite invocations.
- The changed literal and note fixtures in `juz-05-final-audit-2026-12-06`, and literal and meaning fixtures in `juz-05-focused-audit-2026-12-05`.
- `docs/easy-hindi-reviews/juz-06-07-fixes-2026-12-07/verify.py`: the complete diff and its surrounding restoration and historical-verification flow.
- `retained-para6-identity.json.gz`: metadata, pinned hash, every recorded row preimage, and exact restoration against the Git baseline.
- The metadata-only diff in `tools/build_easy_hindi.py`.

## Native reader assertions

All **132 pre-existing `@Test` methods remain**. Five new methods bring the inspected total to **137**; no previous test was removed or marked to be skipped.

The new literal tests send real Arabic touch events. Expected Hindi fragments come from separately authored fixtures, and the helper compares the exact set of highlighted meaning-character positions against those expectations. Extra highlighted letters from a neighbouring word therefore fail the assertion.

The reverse tests send actual taps and long presses to each Hindi token at **360 px and 510 px**, in collapsed and expanded layouts. They check the independently specified Arabic identity, one fresh Hindi selection callback, tap/hold identity, pin state, and visible note. They do not derive the expected Arabic word from the runtime span being tested.

The base, context, and note methods reject empty case arrays and exercise a real Arabic tap before checking the popup and note. The additional base-only file supplies 14 nonempty base expectations; its method is not an empty placeholder.

The new neutral tests check that supplied lexical text and punctuation have no overlapping clickable span and send real tap/hold gestures to their visible tokens. They assert no callback, no selection change, no painted-selection change, and no pinned word. The two standalone spacing cases use exact span-boundary checks because a layout-only space has no stable visible glyph box. The complete Para 5 neutral traversal is also invoked.

The existing Para 5 traversal still requires **124 ayahs and 2,579 Arabic words** at both widths. The change adds a second Arabic-tap starting state, with a different word already selected, rather than replacing the original clear-reader state. Exact selected Arabic identity, Hindi fragments, Arabic underline, word meaning, and teaching note remain asserted.

The class retains **Robolectric API 35** configuration. CI still invokes the complete `ReaderHitTest` class.

## Fixture preservation and revised expectations

The retained fixture files were compared with the Git baseline by case identity and order. No case was removed or reordered.

| Retained fixture | Before | After | Removed cases |
| --- | ---: | ---: | ---: |
| Final audit literal cases | 105 | 105 | 0 |
| Final audit note cases | 29 | 29 | 0 |
| Focused audit literal cases | 113 | 113 | 0 |
| Focused audit meaning cases | 71 | 71 | 0 |

The changed expected fragments match the approved semantic corrections. These include the nominalizer selecting only `करो` in 4:58, the shared `तकलीफ़` in 4:104, removing the supplied `कि` from 4:92 word 38, and restricting 4:142 word 18 to `ही`. The revised 4:77 anchors reflect the reviewed pronoun wording.

The new audit files contain **204 literal, 200 reverse, 99 note, 14 base, and 37 neutral cases**. All five corresponding native test entry points are connected.

The complete Para 5 Hindi-target assertion changes from **5,430 to 5,435 linked lexical runs**. The final inventory records **5,435 linked and 39 neutral lexical runs**, for 5,474 total runs within segments. The recorded delta is consistent with the reviewed pronoun wording and supplied/shared ownership corrections; the count assertion was retained.

## Historical Para 6–7 integrity

The new compressed receipt has the expected SHA-256:

```text
f3de0f07719ee53e2b687b7c58adad94ee922ddf60329fd7f46396487fd7dca1
```

The new restoration step is constrained to exactly three shared Surah 4 files:

- `source-vault/easy-hindi/surah-004.json`
- `data/easy-hindi/004.json`
- `app/src/main/assets/easy-hindi/004.json`

The verifier authenticates the receipt itself, baseline identity, scope, file set, and ordered unique changed references. Only **4:24–147** may appear in its restoration rows, and all 176 Surah 4 rows must remain present and ordered.

Before replacement, it verifies the current whole-file hash, each recorded live-row hash, the exact prior-row hash, and the live row's unique byte occurrence. After replacement, it verifies the entire prior-file hash. The reconstructed bytes then proceed through the existing historical verification chain. The old receipt pins, whole-file checks, canonical checks, and coverage checks remain in place.

An independent read-only script compared every receipt `before` object with the actual Git baseline and applied the recorded replacements in memory. Results:

| File | Recorded changed rows | Reconstructed bytes equal the Git baseline | Rows outside 4:24–147 unchanged |
| --- | ---: | --- | --- |
| Source Surah 4 | 69 | Yes | Yes |
| Expanded export Surah 4 | 67 | Yes | Yes |
| Runtime Surah 4 | 69 | Yes | Yes |

Thus **4:1–23 and 4:148–176 remain unchanged**, and the receipt cannot mask an unrecorded change outside the reviewed Para 5 range while satisfying these whole-file checks. It explicitly records **zero new Para 6 semantic reading credit**.

## CI and build metadata

The new audit directory was added to both the push and pull-request path filters. Existing paths, triggers, and verification commands were retained. The workflow still runs the full native reader class, Hindi validation/tests, retained historical verifiers, and Android packaging/lint gates.

The reviewed `tools/build_easy_hindi.py` diff updates the edition and audit metadata, preserving the preceding audit under its own field. It does not bypass or alter validation or content-generation logic.

## Evidence boundary

This review establishes what the inspected code asserts, that retained cases were not removed, and that the new historical restoration receipt reproduces the real baseline exactly. It is not a substitute for the testing agent's execution evidence, and it does not claim a physical-device test or an additional semantic reading pass.
