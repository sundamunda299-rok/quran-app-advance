# Para 7: complete Arabic–Hindi rereading and precise selections

**Scope: 5:82–120 and 6:1–110 — 149 ayahs, 2,774 Arabic body words and four opening Bismillah words.** The editable data changes are confined to this range. The canonical Arabic, the frozen comparison translations and production reader implementation are unchanged.

The review began on `0e6b6c88084d6959e15a15cc624acd9dc6bd3a21`. During the work, Para 14 reached main. Its complete accepted changes were fast-forwarded before the final build and native tests. Before publication, Para 9 also reached main at `5d376b0c7badfb3937517aa85a1144480b0c1f09`. Its Surah 7/8 content, four native methods and runner inputs are preserved. The final publication baseline is that Para 9 merge; edition **1.3.91** adds this review while retaining all earlier metadata. The reading/content comparison baseline remains `590a42962349cf02859fca1803766ddddeaaa18c`, whose six Para 7 files are identical in the incoming merge.

## Reading and corrections

Three primary reviewers read separate, complete ranges: 5:82–120, 6:1–55 and 6:56–110. Each read the Arabic text, Hindi paragraph and summary, every effective word-card base/context/note, clause boundaries, Hindi fragments and primary/shared ownership. Root independently read all 149 ayahs and all effective word meanings, traced selections in both directions, then reread the corrections. The root display deduplicated repeated boilerplate notes; its record explicitly distinguishes this from the primary reviewers' complete note coverage.

The comparison material was the repository's frozen Uthmani Arabic, Omari Hindi, Saheeh English and Jalandhari Urdu. Difficult passages received additional reference checks against the [Quranic Arabic Corpus](https://corpus.quran.com/wordbyword.jsp?chapter=5&verse=107), [Quran.com](https://quran.com/5/107), and the [Omari publisher](https://quranenc.com/en/browse/hindi_omari/5). The boundary follows the repository's para table. Alternative legitimate interpretations were not silently replaced with a single new interpretation.

The final source changes affect **73 ayahs: 19 in Surah 5 and 54 in Surah 6**. Ten main paragraphs change; most corrections instead concern individual cards, small shared Hindi fragments, explanatory notes or complete clause boundaries.

| Area | Concrete correction |
| --- | --- |
| 5:89 | Replaced the awkward phrase about deliberately binding oaths with ordinary Hindi about taking oaths deliberately. All expiation alternatives and the inability condition before fasting remain intact. |
| 5:90 | Clarified divining arrows as arrows used for taking an omen; the note describes the old practice without saying arrows actually decide fate. |
| 5:103 | Replaced an unwieldy list of long descriptions with all four custom names—बहीरा, साइबा, वसीला, हाम—and retained each separate definition in its own card. |
| 5:110 | Clarified bringing the dead out alive and completed the blind person's shared को. All repeated permission phrases remain present. |
| 6:29, 30, 31, 53 | Improved possessive order, the recompense sentence, the regret exclamation and the question about favored people. |
| 6:93, 96 | Used मौत की तकलीफ़ों and clarified night as आराम का वक़्त. |
| Negative particles | Restored the individual negative base for إِنْ / مَا where the whole negative-plus-exception construction means सिर्फ़ or बस. The single Hindi restriction legitimately remains shared. |
| Neighboring meanings | Removed neighboring nouns/persons from conjunction/preposition cards, including 6:3, 6:19, 6:25, 6:32, 6:40, 6:44, 6:58, 6:64, 6:84 and 6:99. |
| Relative pronouns | Completed only the necessary जिस/जिन fragment for the relative and resumed pronoun. The separate case marker remains with its own source. |
| Exclusion compounds | Treated مِن دُونِ as a genuine shared Hindi exclusion relationship. An isolated के or को is no longer presented as the independent equivalent of مِن. Suffix-bearing forms retain their pronouns with the word that contains them. |
| दुनिया की ज़िंदगी | Assigned दुनिया की to the Arabic adjective and ज़िंदगी to the life noun in 6:29, 6:32 and 6:70. |
| Shared cases and possessives | Completed small shared को, पर, हमारे and उनके fragments, including the prophet-name lists at 6:84–86. A neighboring name, adjective or noun does not join the selection. |
| Following revelation | At 6:50 and 6:106, पर belongs to the following verb; the relative keeps उसी/जो. |
| Complete clauses | Kept the vocative declaration at 6:78 together, and kept leaving the people with their wandering state at 6:110. |

The source-only clause-note clarification at 5:101 is not a field in the expanded export, so the expanded Surah 5 file changes 18 rows while source and runtime each change 19. This difference is intentional and checked.

## What precise selection means

Every Arabic body word remains an independently selectable target. Where Hindi expresses two actual Arabic contributions in one fragment, both Arabic words can select that shared fragment. Tapping the Hindi fragment selects its explicit primary Arabic owner. This preserves the real language relationship without inventing a false one-to-one equivalence or including unrelated neighboring words.

The data check covers all **422 generated clauses, 3,269 Hindi segments, 3,268 lexical Hindi segments, 120 shared segments and 2,774 base/context/note triplets**. All lexical Hindi segments have a primary owner. Source, expanded export and compact runtime paragraphs/summaries agree, and every runtime card agrees with its expanded counterpart.

These segment counts are distinct from the native touch inventory. The native traversal tests **6,054 Hindi touch targets per width**, including 12 opening targets, because its actual hit positions can split a longer linked fragment into several readable touch targets.

## Executed validation

| Validation | Actual local result |
| --- | --- |
| Complete offline content generation and Hindi regeneration | Passed |
| Complete shipped Hindi validation | Passed for all 6,236 ayahs |
| Existing validation negative controls | 117 passed |
| New Para 7 scope, canonical text, card parity and independent expectations | Passed for all 149 ayahs / 2,774 words |
| New review negative controls | 12 passed |
| Historical row reversal and evidence preservation | Passed for all six complete files and 214 previous evidence files |
| Preservation negative controls | 9 passed |
| Existing Juz 6–7 verifier and overlay controls | Passed; all 26 overlay controls retained |
| New native fixture methods | Passed: 120 forward selections, 94 independent reverse cases, 95 cards and 12 complete-clause cases |
| Complete Para 7 native traversal | Passed at 360 and 510 px: all Arabic targets from clear/previous-selection states, and all Hindi targets by tap/long press in collapsed/expanded layouts |
| Final native compatibility run | Six methods passed, including the retained older Para 7 and Juz 6–7 expectations |
| Fresh native integration after incoming Para 9 | All ten relevant methods passed again in three batches; all 497 recorded input hashes remained unchanged throughout |

Native execution uses Android API 35 under Robolectric native graphics. The focused execution record contains ten distinct passing methods across the documented correction iterations. After the full traversal passed, the old inline expectations for 6:32 words 2/3 were given exact successors; production code and the reviewed content/owners did not change. The final compatibility run passed against the completed three-case inline contract. The initial compatibility failure remains in the local logs and is not counted as a pass.

After combining the accepted Para 9 merge, all ten relevant methods were executed afresh against the final combined native inputs: four new fixture methods, five retained compatibility methods, and the complete Para 7 traversal. All passed, and all 497 input hashes were identical before and after the run. The separate `native-main9-integration-results.json` receipt and its three original logs/XML reports record this execution; it is not inferred from the earlier runs.

The local environment has a JRE without the compiler's `ct.sym` release data. `tools/check.py` completed its content/source checks but stopped at `--release 17`; attempts to obtain a full JDK from official sources were blocked. The workflow retains the complete command under its full JDK 17 setup. The full **307-method** native suite and Android build/lint are also required hosted checks; the focused local run does not replace them. Their commit-specific Actions results are the publication evidence for those gates.

## Preserving other work and old tests

All **408 neighboring row instances** in Surahs 5/6 across source/export/runtime remain unchanged. Every other accepted repository file is authenticated against the current accepted main, except the closed set of fourteen documented successors. The canonical Arabic and frozen comparison translations are byte-identical.

No previous reading receipt is relabeled as a review of these new rows. The direct historical verifier reads a hash-checked inverse of only the new Para 7 rows, proving its old inputs exactly, before executing its existing checks. All old fixtures remain present. Nine JSON expectations and three inline expectations receive complete, hash-bound before/after successors at the same Arabic identities.

All 303 accepted native methods remain present; four new methods bring the total to 307. The only changed accepted test body is the strengthened Para 7 traversal, accompanied by seven exact helper successors. The runner gains only the transition-file input. The workflow preserves all 28 incoming Para 9 wrapper argument lists, its direct integration test, and its two live semantic checks. Earlier Para 14 and older checks continue through their unchanged accepted wrappers. Historical publications are replayed in their exact authenticated checkouts while this review is validated separately. See [PUBLICATION.md](PUBLICATION.md).

## Records

- [Every-ayah independent root rereading](root-second-reading.json)
- [Changed ayahs and final hashes](change-summary.json)
- [Current data verification](verification.json)
- [Actual initial focused native executions](native-results.json)
- [Fresh native run after the Para 9 merge](native-main9-integration-results.json)
- [Incoming Para 9 preservation proof](main9-incoming-preservation.json)
- [Local command results and JRE limitation](offline-results.json)
- [Exact prior-content preservation](preservation-contract.json)
- [Native code successors](native-code-successors.json)
- [Publication boundary](PUBLICATION.md)

This records careful AI editorial review and executed software checks. It does not claim human scholar certification, a physical-device run or a mathematical guarantee that no translation judgment can ever be improved.

## CI verification budget follow-up

The accepted Para 9 main run `48319228153` ended its `verify` job `148357165402` with conclusion **cancelled** at approximately 35 minutes 12 seconds. Its complete log contained no assertion failure or traceback: 163 core checks, the 6,236-address checks and corpus retrieval had passed, while Android packaging/lint had not yet been reached. The cancellation timing is consistent with the inherited 35-minute job budget; the log and normalized metadata do not definitively identify the cancellation mechanism.

The first Para 7 PR run `48322160947` then reproduced the cancellation after approximately 35 minutes 12 seconds (`verify` job `148367599840`). Its only error line was “The operation was canceled.”; no assertion failure or traceback appeared. It had passed the 57 Para 24 addendum controls and a complete offline content build and was verifying the accepted Para 24 note follow-up when interrupted. Android packaging had not started. Both historical matrix jobs and all 307 native reader methods passed in this same run. These are earlier-head results; the amended head still requires the full hosted gates.

The scoped follow-up gives only the current `verify` job **60 minutes**. Every command, assertion, network restriction, native job and historical matrix job remains unchanged. No translation, source, runtime asset, native method or fixture changes. The exact workflow transformation and its control also reject restoring the shorter budget. The new head must run the complete CI suite; an earlier run is not substituted for that gate.

`ci-budget-successor.json` records the observed predecessor evidence and exact change. The pre-budget publication/control/workflow bytes and documentation are preserved separately. Earlier receipts keep their original outcomes and tested identities.
