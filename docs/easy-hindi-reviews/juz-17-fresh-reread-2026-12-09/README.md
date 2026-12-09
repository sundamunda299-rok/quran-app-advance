# Para 17: fresh Arabic–Hindi reading and exact tap review

Review date: 9 December 2026. Accepted baseline: `363add2e85716f52d06115f24e80ca88079acf4e`.

This review covers **all of Al-Anbiya (21:1–112) and Al-Hajj (22:1–78)**: 190 ayahs, 2,443 body Arabic words and eight opening Bismillah words. The resulting easy-Hindi edition is **1.3.81**. Arabic source text is unchanged.

## Reading coverage and decisions

The primary reviewer for each surah read every Arabic word, complete Hindi paragraph, clause, base meaning, context meaning, teaching note, and primary/shared Hindi owner. Root independently read the Arabic sequence and every complete Hindi paragraph and displayed clause/owner fragment across all 190 ayahs. Root then reread the changed rows and their word-card details. The other semantic reviewer independently cross-reviewed each surah's changed rows: all 23 changes in Surah 21 and all 22 in Surah 22.

This is not a claim of two independent readings of every unchanged generic word-card note: those were covered by the primary per-surah reviewers. The per-ayah ledgers record the actual coverage and reasoning. Interpretations that remained defensible were retained, including the specifically considered passages 21:30, 21:63, 21:65, 21:85, 21:87, 21:95, 21:104, 22:5, 22:15, 22:52, 22:55, 22:67 and 22:73. Some suspected missing prepositions in Surah 22 were retracted after inspecting existing shared-owner metadata.

| Final content inventory | Count |
| --- | ---: |
| Reviewed ayahs | 190 |
| Arabic body word cards | 2,443 |
| Runtime clauses | 380 |
| Alignment links | 2,435 |
| Genuine multiword phrase groups | 6 |
| Shared Hindi segments | 39 |
| Hindi body touch targets | 5,131 |
| Opening Hindi touch targets | 24 |
| Total Hindi targets per width/layout | 5,155 |
| Meaningful Hindi fragments without an owner | 0 |

The manifest's established `alignmentGroups` field counts **all links**: 1,165 for Surah 21 and 1,270 for Surah 22. It must not be confused with the six genuine multiword groups above.

## Corrections

There are **45 changed source ayahs**, **43 changed runtime ayahs**, and **66 changed effective runtime word cards**. Among those cards, 28 base meanings, 59 context meanings and 45 notes changed; these categories overlap. The difference between source and runtime row counts includes source synchronization and a stale hidden note whose effective runtime counterpart was already correct.

Six complete Hindi paragraphs changed:

| Ayah | Reading improvement |
| --- | --- |
| 21:84 | “एक याद-दिहानी” becomes “याद दिलाने वाली बात.” |
| 22:5 | “आकार पाई हुई” becomes “आकार ले चुकी.” |
| 22:9 | The sentence now naturally reads “क़यामत के दिन हम उसे … स्वाद चखाएँगे.” |
| 22:11 | The idiom is expressed as “वह ईमान से पीछे हट जाता है.” Its complete Arabic phrase remains linked, with distinct literal cards for its three members. |
| 22:53 | “बहुत दूर तक विरोध” becomes “गहरे विरोध.” |
| 22:78 | “सहारा मज़बूती से पकड़ो” becomes “सहारा मज़बूती से थामे रहो.” |

Representative ownership fixes are listed below. The complete before/after source rows and reasons are in the two change ledgers.

| Ayah | Exact ownership decision |
| --- | --- |
| 21:1 | The one written “का” remains primarily with “लोगों” and is shared with the possessive suffix in `حِسَابُهُمْ`. Tapping that Arabic word now includes “का हिसाब.” |
| 21:36 | The pronoun in `وَهُم` shares “वे,” while “ख़ुद” stays with its emphasis word. Reverse selection retains its explicit primary owner. |
| 21:41 | “उन्हें” belongs to the relative construction, rather than a verb without an object suffix. |
| 21:44 | `نَنقُصُهَا` shares “ज़मीन को” because its attached object pronoun refers to the Earth. |
| 21:71, 21:81 | Inside the joined word “जिसमें,” the relative and the locative pronoun retain their exact individual/shared fragments. |
| 21:77 | “उन” follows the object suffix in the drowning verb; “सबको” follows the separate totality word. |
| 21:101 | “जिनके” is shared with the pronominal prepositional phrase, while Hindi reverse targets remain precise. |
| 21:102 | “मनचाही” stays visually joined. “मन” selects the selves/minds noun; “चाही” selects the desire verb. |
| 22:35, 22:53 | “जिनके” is shared with the possessive heart noun without making the whole noun phrase a blanket group. |
| 22:37 | Within “उसके लिए,” “उस” belongs to the relative referent and “के लिए” to the preposition. |
| 22:40 | The two occurrences of “उसकी” have different owners. The emphatic helping verb no longer acquires an object pronoun absent from its Arabic. |
| 22:44 | “मूसा को” remains with the proper name; the additive “भी” belongs to the passive rejection construction. |
| 22:57 | The expressed recipient “ऐसे लोगों” is shared with `لَهُمْ`; its Hindi primary owner is retained. |
| 22:65 | Hindi “न” expresses the preventing/holding predicate. It does not belong to the positive falling verb. The note explains the construction without inventing a separate Arabic negative particle. |

The engineering review also found **29 scalar context-meaning discrepancies** between the expanded export and Android's effective runtime values: eight in Surah 21 and 21 in Surah 22. Examples included concatenated strings such as “से से” and “जिससे होते होते.” Scoped source links and card values now agree. The global compilation algorithm was preserved; only its edition/review metadata changed.

All 2,443 final base/context/note triplets match the Android-loaded values. An independent semantic reviewer additionally checked all 45 changed rows across source, runtime and export, including the primary and shared owners of every significant Hindi character.

## Native interaction evidence

The focused final run used **Robolectric 4.16.1, Android API 35, native graphics**, production reader classes and real `MotionEvent` delivery. All seven selected methods passed, with zero failures, errors or skipped tests, in 80.454 test seconds. All 587 captured inputs were unchanged during the run.

| Interaction check | Observed result |
| --- | --- |
| Widths | 360 and 510 pixels |
| Arabic starts | Clear selection and another word already selected |
| Arabic traversal | All 2,451 body/opening targets; 9,804 taps across states and widths |
| Hindi layouts and gestures | Every target, collapsed/expanded, short tap/long press |
| Hindi traversal | 5,155 targets; 41,240 gestures across layouts, gestures and widths |
| Independent forward literals | 33 cases, 66 checks |
| Independently specified reverse owners | 43 cases, 456 gestures |
| Visible word-card examples | Seven cases, 28 Arabic taps |
| Complete runtime/export card parity | 2,443 base/context/note triplets |
| Retained Juz 17–20 fixtures | All 1,527 cases passed at both widths |
| Existing native-runner controls | All 21 passed |
| Parallel-runner controls after completing their synthetic inputs | All 32 passed |

These independent literals supplement exhaustive structural traversal: the traversal alone cannot establish whether a self-consistent owner is semantically correct. Baseline negative controls reproduced the missing possessive in 21:1 and wrong “मन” owner in 21:102 before the fixes. One newly authored forward expectation initially omitted the conjunction in 21:84 word 15 (`وَذِكْرَىٰ`); the Arabic and application correctly included “और.” Only that expectation was corrected, followed by the complete seven-method passing run.

A final reread of the audit record corrected transition 81 to name the exact canonical forms `ٱشْتَهَتْ` and `أَنفُسُهُمْ`, replacing different grammatical forms in its explanation. Application data, all eight retained expectations and all native assertions stayed unchanged; only the explanation and its authenticated digest changed. The seven-method run and its 587-input capture were repeated after that correction.

All **257 previous native test methods remain**, with four new methods bringing the inventory to **261**. The focused local run does not claim to execute all 261; the full inventory remains in the repository CI workflow. This evidence is native simulation, not physical-device or AVD testing, and the content review is AI review rather than human scholar certification.

## Preserving accepted work

The original 1,527-case fixture and the accepted Para 20/19 overlays remain byte-identical. `native-retained-transitions.json` binds eight exact successor expectations to the reviewed source hashes. It preserves each case's ayah, tapped Arabic word, assertion categories and reverse/visible-note assertion counts. No historical case is removed or skipped.

The new publication guard checks all 3,134 accepted baseline files. Only the explicitly recorded Para 17 source/generated assets, review metadata, native tests/recorded inputs, the five required synthetic fixture inputs and CI routing may differ. Every added review artifact is sealed. The builder's non-metadata syntax tree, unrelated source data, canonical Arabic, and earlier review evidence must remain unchanged.

Earlier publication guards and their two test suites execute **unchanged** on a separate authenticated checkout of the exact accepted commit and tree. The wrapper verifies that snapshot before and after execution, forwards all existing historical replay parameters, and rechecks the live review afterward. The full historical matrix and current native suite remain enabled. Two issues found during independent integration review—the established alignment-link count and safe loading of generated SQLite—were corrected before sealing.

The first PR CI run exposed an additional fixture setup omission before Android tests could start: the parallel-runner controls construct a small synthetic repository, which lacked the five newly recorded Para 17 inputs. Exactly five filenames were added to its existing dummy-file list. All 32 parallel controls and 21 runner controls then passed locally, and five negative probes confirmed that deleting any required input still fails. The publication guard removes only those five added list entries from a temporary syntax tree and requires the entire remaining test file to equal the original; no assertions, scenarios or runner logic may change. The original test file remains unchanged in the accepted historical checkout.

## Reproduce the checks

From the repository root:

```bash
python3 tools/build_easy_hindi.py
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
python3 docs/easy-hindi-reviews/juz-17-fresh-reread-2026-12-09/integration.py --current-only
python3 docs/easy-hindi-reviews/juz-17-fresh-reread-2026-12-09/test_review.py
```

For unchanged predecessor replay, prepare a separate clean checkout of `363add2e85716f52d06115f24e80ca88079acf4e`, then run the new integration script with `--baseline-snapshot /absolute/path/to/checkout`. Its `--parent-test test_integration.py` and `--parent-test test_verification.py` routes execute the accepted predecessor suites. The workflow prepares all additional historical snapshots and runs the existing complete offline/native checks.

## Evidence index

- `surah-21-review.json`, `surah-22-review.json`: every-ayah reading ledgers.
- `surah-21-changes.json`, `surah-22-changes.json`: full before/after rows and reasons.
- `peer-surah-21.json`, `peer-surah-22.json`, `peer-generated-check.json`: independent cross-reviews and generated-data checks.
- `root-reading-review.json`: exact second-reading scope, decisions and limits.
- `effective-card-deltas.json`: actual effective runtime card changes.
- `baseline-card-mismatches.json`: the 29 original export/runtime mismatches.
- `structural-card-audit.json`, `audit_alignment.py`: complete canonical/card/owner audit and reproducible implementation.
- `native-receipt.json`, `native-inputs.json`, `native-run.log`, `native-results.xml`: final focused execution and stable input evidence. The XML omits host JVM properties; its testcase results and captured output are retained. The receipt records original scratch paths; the corresponding evidence is preserved here under these filenames.
- `baseline-negative-controls.log`, `native-runner-tests.log`: original-defect reproduction and runner controls.
- `native-retained-transitions.json`: eight exact reviewed successors to retained assertions.
- `peer-integration-review.json`: independent integration/workflow code review.
- `ci-fixture-repair.json`, `parallel-reader-controls.log`, `ci-followup-peer-review.json`: the reproduced CI fixture omission, passing controls and independent review of its narrow fix.
- `local-verification.json`, `validation-tests.log`: observed local validation and accepted-baseline replay results.
- `explanation-correction-record.json`, `wordform-peer-review.json`: exact canonical-word correction to an audit explanation, its independent confirmation and unchanged-program proof.
- `publication.json`, `integration.py`, `test_review.py`: sealed publication boundary and semantic/mutation controls.

Primary reference URLs consulted for interpretive questions are recorded in the per-surah review ledgers. Final PR/merge status and full CI results belong to the repository's actual pull request and check records, rather than a pre-publication claim in this report.
