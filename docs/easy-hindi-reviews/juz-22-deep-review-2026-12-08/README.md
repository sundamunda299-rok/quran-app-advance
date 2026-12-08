# Para 22: Hindi meanings, clauses and precise reader selections

Scope: **33:31–73, 34:1–54, 35:1–45, 36:1–27**. Baseline: `452e5d322be2a7f0f904bad8ca4215003c4c2fe7`.

Two independent complete readings covered **169 ayahs, 2,638 body Arabic words and 12 opening words**. The first reading and rationale are in `first-reading.md`; the independent second reading and correction recheck are in `second-reading.md`. The publication ledger binds each reviewed row to its final content.

The corrected edition is **1.3.57**. Changes are confined to Para 22 in the four affected surahs. The canonical Arabic, neighbouring ayahs and reader production code are preserved. The final publication also preserves the concurrently merged Para 19 review at `da72868e700a417f613155590fb3a2441bf17ccb`; its source rows and independent expectations are retained byte for byte.

## What changed

- Corrected gender, verb/relative-pronoun meanings, possessive suffixes and context notes; 109 source ayahs have a substantive wording, mapping, word-card or clause-note change.
- Fixed false neighbouring or remote highlights, including 34:11, 34:19, 34:23, auxiliaries such as था/थे, and short markers such as के, को, पर, से and लेकर.
- Split the remaining two grouped Arabic links in 34:19 and 34:46. All 2,638 body words now have their own Arabic selection identity.
- Kept vocatives with their message, corrected quotation boundaries and explained dependencies across ayahs, including 36:26→27.
- Linked बराबर in 35:20–21 to the exact comparison verb in 35:19. Three genuinely supplied Hindi explanations remain neutral, with visible explanations and dedicated no-selection gesture tests.

## Verification

The reviewed expectations contain 101 exact literal-selection cases, 100 independent reverse-owner cases, 42 word-card cases, 16 clause cases, two continuation cases, three ellipsis cases and nine quotation cases. The gate checks every shipped word card against the reviewed export, all source/runtime selections and the complete preserved scope. Negative controls reproduce the original remote-highlight, auxiliary, case-marker, gender, continuation and quotation failures.

Android API 35 simulation uses the actual production reader views through Robolectric, with real tap and hold dispatch at **360 px and 510 px**. It exercises collapsed and expanded Hindi layouts and Arabic selection from both clear and previously selected states. Per width, Para 22 has 5,494 local Hindi tap targets including openings; two continuation targets and 14 supplied-context lexical targets have separate gesture checks.

The complete local verification and final GitHub checks are recorded in `validation.md` when finished. No existing reader method is removed or skipped. Historical review archives are replayed against their authenticated original inputs; exact successor maps bind the current files without rewriting the old evidence.

## Reproduce

Run the normal offline content build, then:

```bash
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
python3 docs/easy-hindi-reviews/juz-22-deep-review-2026-12-08/verify.py
python3 docs/easy-hindi-reviews/juz-22-deep-review-2026-12-08/test_review_gate.py
```

The repository's `Verify offline content` workflow also runs the full native reader inventory, preserved review gates, offline content/runtime checks, debug and release APK builds, lint and the release AAB build.

These checks are simulation and AI-assisted textual review, not human scholarly certification or a physical-device test.
