# Para 15: complete independent word rereview

Date: 2026-12-08. Reviewed Para 15 reading edition: 1.3.52. Final combined Hindi delivery edition: **1.3.54**.

This rereview covers **17:1–111 and 18:1–74: 185 ayahs, 2,684 body Arabic words and eight opening Bismillah word occurrences**. Two AI reviewers each read the entire range, including every Arabic word, the complete Hindi paragraph, individual base/context meanings, teacher notes and Hindi ownership. All 99 changed authored rows received a final correction reread. The remaining 86 rows preserve their reviewed baseline identities.

The initial reading baseline is `0fbb5720d13e34e6971e7b9830facc9f908377b1`. This is a new full rereview; the earlier Para 15 publication was not treated as sufficient proof of current correctness. Human scholarly certification and physical-device testing are not claimed.

## Findings and corrections

The changes affect 54 authored ayahs in Al-Isra and 45 in Al-Kahf. Many changes are individual word cards or explanatory notes; the number does not mean that 99 complete translations were replaced.

| Area | Examples and resulting behavior |
|---|---|
| Clear main Hindi | 17:6 expresses regained advantage once; 17:29 retains the possessive in “अपनी गर्दन”; 17:34 says reaching a mature age; 17:38 distinguishes the evil in the preceding matters from the good commands; 17:75 clarifies the consequence after death; 18:4 expresses the continuing purpose naturally; 18:8 restores the explicit emphasis. |
| Word boundaries | 17:39 gives “समझदारी” to हिकमत, rather than मिन; 17:66 gives the contextual “रोज़ी” to फ़ज़्ल, rather than the seeking verb; 18:6 gives “पर” to the prefixed preposition in बिहाज़ा. |
| Independent Arabic selections | All 11 former multiword groups, covering 22 Arabic words, were split. Each Arabic word now has its own identity and card. A shared Hindi expression can still belong to more than one individual Arabic word. |
| Minimal shared Hindi | Kinship and traveler expressions in 17:26, conditional syntax in 17:74, action/cognate nouns in 17:80, pronouns in 17:84 and 18:39, “को” in 17:92/104, and “के लिए” in 18:56 are shared only where their actual grammatical contribution requires it. |
| Base versus context | Negative particles remain negative in their literal cards even when a negative/exception construction is rendered with “सिर्फ़” or “ही”. Possessive suffixes, participles and emphasis are retained in individual meanings. |
| Idioms | The bird/deeds image in 17:13, the date-pit fiber in 17:71, turning the back in 17:46, hand-wringing in 18:42, support/arm in 18:51, tracing steps in 18:64 and encompassing knowledge in 18:68 are explained without treating every contextual phrase as a separate literal word. |
| Continued clauses | 17:74–75 remains counterfactual. The demand quotation in 17:90–93 stays open until the response. The conditions and alternatives in 18:39–41 and the continuing dialogue in 18:67–68 are documented. The Para boundary after 18:74 does not end the story. |

The delivery check found **46 stale single-word link glosses across 30 ayahs**. The reviewed expanded cards already had the intended context meanings, but the packaged runtime used the old gloss. Those source glosses were reconciled to their individually reviewed context meanings. Both reviewers read the complete reconciliation list. Reversing exactly the 46 copies reconstructs the entire previous 185-row source snapshot. No main Hindi, Arabic, selected ownership, base meaning or teacher note was changed by that reconciliation.

The new verifier compares **all 2,684 packaged word-card triplets**—base, context and note—with the reviewed expanded export and explicit source overrides. This prevents a correct review export from masking a stale card in the Android app.

## Honest treatment of supplied Hindi

A natural Hindi sentence sometimes supplies a verb or introduction that is implicit in the Arabic. A nonexistent local Arabic word is not manufactured to satisfy a link count.

Exactly five reviewed supplied regions remain neutral, with a visible explanation in the owning clause:

| Ayah | Supplied Hindi | Reason |
|---|---|---|
| 17:7 | हमने उन्हें भेजा | The sending verb is elided in this second-promise clause. The earlier sending in 17:5 describes the first event, so it is not presented as this second event's direct word. |
| 17:60 | याद करो, | The Arabic opens with “and when”; remembering is an explanatory introduction. |
| 17:87 | इस पैगाम का बना रहना | This completes the contrast with the condition in 17:86; it is not the literal meaning of “रहमत”. |
| 18:48 | उनसे कहा जाएगा, | The Arabic begins the quoted speech directly. “सचमुच” alone belongs to लक़द. |
| 18:60 | याद करो, | This is another explanatory introduction to “and when”. |

Native tests require taps/holds on these regions to preserve the current local selection without falsely selecting a neighboring Arabic word. Punctuation and whitespace are also neutral.

Eight other supplied fragments have explicit earlier-ayah owners:

| Current ayah | Hindi | Exact source word |
|---|---|---|
| 17:10 | यह भी बताता है | Q:17:9:W:8 |
| 17:51 | बन जाओ | Q:17:50:W:2 |
| 18:2 | उसने | Q:18:1:W:4 |
| 18:2 | इसे | Q:18:1:W:7 |
| 18:2 | उतारा है | Q:18:1:W:4 |
| 18:4 | यह किताब | Q:18:1:W:7 |
| 18:4 | उतारी है | Q:18:1:W:4 |
| 18:24 | यह कहने के | Q:18:23:W:2 |

The structural validator now accepts an existing word in any strictly earlier ayah of the same surah, which is needed for 18:4 → 18:1. It still rejects same/future ayahs, another surah, nonexistent coordinates, malformed IDs and nonlexical fragments. Eight new adversarial tests preserve the previous 91 Hindi tests. Exact semantic targets are independently enumerated in the review fixtures.

## Reading and regression evidence

`reading-ledger.json` covers every ayah in canonical order and binds it to the two independent receipts. The receipts distinguish the complete baseline reading, changed-row rereading and unchanged baseline identity. They do not describe automated assertions as semantic reading, or pretend that a hash is proof of scholarly authority.

| Independent fixture | Count |
|---|---:|
| Complete Arabic → Hindi selections | 93 |
| Hindi → primary Arabic owners | 91 |
| Individual base/context/note cases | 145 |
| Neutral supplied regions | 5 |
| Earlier-ayah continuation actions | 8 |
| Clause partitions/explanations | 24 |
| Quotation/continuing-sentence facts | 13 |
| Complete Hindi paragraphs | 7 |

The source contains 284 authored clauses. The deterministic reading layout refines them to 402 runtime/export clauses without changing a single lexical owner or the Hindi paragraph. There are 57 minimal shared Hindi fragments. Each layout/width contains 5,744 local Hindi targets including the two openings; the 15 neutral and 17 continued lexical runs are checked separately.

The native harness uses production Android text, layout, highlight, pin and selection code, real `MotionEvent` tap/hold events and Robolectric's Android API 35 runtime at **360 px and 510 px**. Both collapsed and expanded Hindi layouts are exercised. Arabic selections are checked from a clear state and from a different selected word. Hindi targets require a fresh callback and exact primary word, not a stale selection left over from an earlier tap. This is native Android simulation, not an AVD or physical-device claim.

## Publication and verification

The Para 15 publication gate authenticates its predecessor bytes and exact reviewed successor, preserves canonical Arabic/word identities and rejects unauthorized changes outside the reviewed range. Historical review receipts and semantic checks remain active. The new gates are part of the offline CI workflow.

### Preserve the independently published neighboring reviews

While this rereview was being verified, main incorporated Para 16 in PR #151 (`ae1e0f0353ec198cfe7c187e5ac1bcc74e98a217`), Para 17 in PR #153 (`74f9135e608088e5083c45640a0d89f04fc62560`), and Para 14 in PR #154 (`7c424a436025a85fb3f4b3a94ca7425663fa7b84`). The final source, expanded export and packaged runtime preserve each exact published row from those reviews. Surah 18 is combined at the exact 18:74/75 boundary. All six Para 15 data files remain byte-identical to the earlier combined Para 15/16 checkpoint; no Para 15 meaning was silently changed during this integration.

The original published Para 15 checkpoint is `a10e80ee24340dca8bae116825117b30b2a5b168`, with tree `7e3a326cdf37211b8c53bfc70e9d61b5dd78618d` and sole parent `0fbb5720d13e34e6971e7b9830facc9f908377b1`. Its tree is identical to local reading checkpoint `75540600e074dc210216ed983e77d01bcdb68773`; GitHub assigned different commit metadata. The subsequent combined Para 15/16 checkpoint is `7dca9b12140301a0a38a7bfe92ac44950de6b2d8`, with tree `eff7e30e778c4d2390b6d94aeac98f4299687c6c`. Local/public commit mappings, exact tree equality and fetched parent identities are retained in the verification evidence.

`concurrent-publications.json.gz` and `integration-publication.json` authenticate **47 integration paths, 621 preserved inputs and 235 archived versions**, including the five exact baseline/publication versions of each integration path. The archive contains 24 content files for Surahs 15–22 across the three data layers. The original Para 15 publication receipt, scopes and both original reading receipts remain unchanged. Their complete-Surah-18 file hashes describe the actual pre-integration reading snapshot; per-ayah hashes authenticate the reviewed first 74 rows, and the integration proof authenticates the separately published remainder. The reading-edition stamps are not rewritten as delivery-edition stamps.

The final native harness retains all 165 earlier tests, four published Para 16 tests and four new Para 15 tests: **173 methods**. Its **234 test/helper declarations** consist of 228 exact prior combined bodies, five exact published Para 14 imports and one independently reviewed merged traversal helper. Baseline imports, fields and the API 35/NATIVE configuration are preserved. All **35 integration adversaries** pass, including repinned weakened assertions, skipped 510 px traversal, changed API level, incorrect boundary rows and altered reading receipts. The Hindi validation suite preserves all prior assertions and now has **103 passing tests**.

The final local data and Android runs used commit `f5fc9db06dbf396318e4dc66fa00f4806fa750a2`, tree `97b45490a70f10b0eef627a449fb2e1554cb149f`. Its equivalent public code commit is `3f93ab494b6d237dbb67bd26655d78e3b5947887`. The affected native run used the preceding integration commit `a7d51602d42100de0fb0faa2c7c963959a2bf6c0`; all 255 native inputs were subsequently verified against the final root after the test-only repair and all Android builds.

### A failed historical test was repaired without relaxing its checks

The first complete final data run stopped at phase 20. A Para 2 negative test deliberately corrupted a private input to test a particular semantic rejection, but the newly mandatory publication-identity check correctly rejected the corrupted bytes earlier. The failure was an exact expected-message mismatch, not a failed current Quran data check. The run's unchanged-input snapshot was retained, and its failed result is not counted as a pass.

The test-only repair preserves all 11 original cases, including the six exact semantic rejection messages. It first authenticates the live publication, adds six direct tests proving that the real publication gate rejects the six exact corrupted file paths, and then runs the original semantic cases with a narrowly isolated, already authenticated identity view inside the test process. All **17 cases** pass. The production verifier, content, Android reader and native test harness are unchanged by this repair. The integration proof also reconstructs this exact test adaptation from the archived original, so merely repinning a weakened test is rejected.

### Results and evidence boundaries

| Verification stage | Result | Evidence |
|---|---|---|
| Complete local reader suite before the later Para 14/17 publications | **173/173 methods, 48/48 batches; zero failures, errors or skips** | [Complete run](tests/pre-latest-main-native/results.json); API 35 native graphics, both widths, 255 unchanged inputs |
| Final affected native suite after integrating published Para 14/17 | **19/19 methods, 14/14 batches; zero failures, errors or skips** | [Focused run](tests/final-local/native/results.json); explicitly records `fullSuiteExecuted: false`; [all 255 inputs match the final root](tests/final-local/native/root-input-parity.json) |
| Complete final CI Python sequence | **29/29 phases pass; all 2,047 inputs unchanged** | [All 29 phases](tests/final-local/data/results.json), commands, durations and log digests |
| Debug APK, release APK, release AAB and lint | **4/4 phases pass** with separate offline Gradle JVMs | [Four fresh Gradle phases](tests/final-local/android/summary.json) |
| Packaged content | **411/411 direct byte comparisons pass**: all 137 assets in each of three artifacts | [Exhaustive artifact comparison](tests/final-local/android/final-packaged-asset-parity.json) |
| Native runner controls | **21/21 pass** | [Runner receipt](tests/native-runner-controls/receipt.json) |
| Final complete GitHub verification | The published PR's `reader-taps` and `verify` jobs rerun the complete suite on the final submitted tree | Their authoritative status and run links are recorded in the PR; this pre-publication evidence does not prefill a future CI result |

The first native attempt was interrupted for the Para 16 integration and is not counted as a completed pass. The later complete 173-method local run is a successful, distinct run. Its bytes predate the final Para 14/17 integration; the final 19-method local run covers every affected method and the Para 15 union guards, and is not represented as a second complete local suite. The final PR requires the complete 173-method CI run as well.

Within Para 15, the complete traversal covers all **185 ayahs, 2,684 body Arabic words, eight opening words and 5,744 local Hindi targets per width/layout**. Both Hindi layouts at both widths, each with a fresh tap and hold, yield **45,952 local Hindi gestures**. Neutral supplied regions and the exact earlier-ayah continuation actions are checked separately. The independently authored fixtures ensure these checks do not merely reproduce the current generated output.

Lint passes with **zero errors**. Core has no reported issues. App debug and release report the same **45 existing warnings**: 38 `DrawAllocation`, three `ViewConstructor`, two `UsableSpace`, one `InlinedApi` and one `DataExtractionRules`. All nine reported source files are byte-identical to the review baseline. No suppression or unrelated Java/manifest modification was used to obtain the passing result. The [lint summary](tests/final-local/android/lint-report-summary.json) records the original report hashes and the unchanged-file proof.

The local 29-phase data run used verified pinned dependencies and retained its actual network-namespace setting. GitHub CI repeats the evidence rebuild inside a fresh network namespace with external networking disabled. Final logs preserve their real execution commits, command lines, timestamps, input hashes and artifact hashes. The [evidence inventory](tests/evidence-inventory.json) authenticates copied receipts against their original output files. No pre-integration APK/AAB is represented as a final artifact, and no AVD or physical-device run is claimed.

## Reference material

The complete local comparison used the immutable Tanzil Uthmani Arabic stream and the repository's Omari Hindi reference. Focused grammatical checks used the Quranic Arabic Corpus and Quran.com verse/tafsir pages. URLs and purposes are recorded in `scope.json`; relevant checks include 17:7, 17:52, 17:74, 18:12, 18:23–24 and 18:58. Existing valid interpretations were retained when a new wording was merely stylistic.
