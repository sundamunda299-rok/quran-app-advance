# Para 15: complete Arabic–Hindi rereading and precise word taps

Review date: **9 December 2026**. Original reading and defect baseline: `82cef20175e6ab9be1cbeeb500fb9602541c9904`. Accepted main after the concurrent Para 16 merge: `079a7cd8834f3fbb2105a865ed2def12ebc937e3`. Easy-Hindi edition: **1.3.84**.

The scope is exactly **Al-Isra 17:1–111 and Al-Kahf 18:1–74**: 185 ayahs, 2,684 Arabic body words, eight opening words, 284 authored clauses and 402 runtime clauses. The remainder of Al-Kahf, beginning at 18:75, belongs to Para 16 and is preserved. Canonical Arabic, imported reference translations and unrelated content are unchanged.

## Reading stages and concurrent review

The two semantic reviewers each read every Arabic word, complete Hindi paragraph, summary, clause, base/context card, note and Hindi owner in their assigned range. They compared the text with archived reference translations and investigated grammatical questions using the Quranic Arabic Corpus. Both then reread their entire assigned range after the first repairs. Their before/after ledgers contain a decision for every ayah.

Root independently read all 185 Arabic word sequences, base/context meanings, complete Hindi paragraphs, summaries, clauses and Hindi primary/shared owners, then reread the first 58 changed rows and their changed notes. Unchanged generic boilerplate notes were covered by the semantic reviewers; root does not claim a separate reading of every unchanged boilerplate note. The interaction reviewer traced every mapping and retained phrase group.

The first reviewed publication was `85aa323bb7c45640bc77604058e84a9e75f0e253`. During the concurrent-main check, another Para 15 review, PR #190 at exact head `843fc6930e3f345a614d0e895c78999d93176c6f`, became available. We compared its complete changes instead of treating the earlier passing checks as sufficient. Root read all ten alternative paragraphs and all **83 incremental source-row reconciliations**. The semantic reviewers read the parallel ledgers and every changed card/owner, then reread all incremental generated rows. Concrete improvements were accepted; defensible existing phrasing and our unique fixes were retained.

The final per-ayah receipts distinguish complete earlier readings from the final changed-row reread. Unchanged final rows retain their earlier manual coverage; no third complete reread is claimed. These are AI semantic reviews, not human scholar certification.

PR #191 subsequently merged the separate Para 16 review into main. Its work is integrated: all 185 reviewed Para 15 rows in the source, expanded export and runtime remain identical to the completed reading stage; all 36 Al-Kahf rows from 18:75 onward match accepted main. The six source/export/runtime files for Surahs 19 and 20 and all 43 incoming review files are byte-identical to accepted main. Both review metadata records are retained. The current preservation boundary uses `079a7cd`; the original `82cef20` remains the negative-control baseline.

## Final data changes

| Change measure against the original reading baseline | Count |
| --- | ---: |
| Changed authored ayahs | 116 |
| Changed expanded-export ayahs | 114 |
| Changed Android runtime ayahs | 114 |
| Changed complete Hindi paragraphs | 7 |
| Changed effective runtime word cards | 213 |
| Cards with a changed base meaning | 170 |
| Cards with a changed context meaning | 61 |
| Cards with a changed teaching note | 116 |

The card categories overlap. Counts describe actual Android-loaded values, including five cases whose expanded export was already correct while the compact runtime gloss was stale. Source-only editorial changes explain the differing row counts. All **178 other complete Hindi paragraphs** remain unchanged.

### Seven paragraph refinements

| Ayah | Reviewed improvement |
| --- | --- |
| 17:5 | Use `इन दोनों में से पहले` and `वे घरों के बीच घुसकर छानबीन करने लगे।` The action, intervening location and houses have distinct owners. |
| 17:30 | Use `जिसके लिए चाहता है, रोज़ी बढ़ा देता है` instead of the awkward `जिसकी रोज़ी चाहता है बढ़ा देता है`. The recipient construction is clear. |
| 17:38 | Use `इन सब बातों में जो बुराई है` so the sentence does not appear to condemn the preceding good instructions. |
| 17:83 | Replace awkward `नेमत करते हैं` with natural `मेहरबानी करते हैं`. |
| 18:8 | Restore the conjunction/emphasis and use `और जो कुछ उस पर है, हम उसे ज़रूर बंजर मैदान बना देंगे।` |
| 18:19 | Use the more natural order `अपने ये चाँदी के सिक्के`. |
| 18:67 | Include the explicit emphasis: `बेशक तुम मेरे साथ सब्र नहीं कर सकोगे।` |

The homes/searching wording in 17:5 was compared with the Arabic and the [Corpus translation comparison](https://corpus.quran.com/translation.jsp?chapter=17&verse=5). Source-specific references for the other decisions are in the reading and reconciliation ledgers.

### Representative word and ownership repairs

| Ayah | Reviewed correction |
| --- | --- |
| 17:1 | The possessive in `حَوْلَهُ` includes the referenced mosque and its Hindi case marker. The relative-pronoun card selects its own `उस मस्जिद` slice. |
| 17:3 | `औलाद` and `उन लोगों की` have separate owners. |
| 17:7 | `का` belongs with `तुम्हारे चेहरों`, rather than the purpose verb. The contextually supplied sending phrase remains precisely neutral. |
| 17:12, 17:36 | Distinguish lexical erasing/bounty and hearing/sight from fluent contextual darkness/livelihood and ears/eyes. |
| 17:29 | `पूरा का पूरा` belongs to totality; `खोल दो` is shared by the opening verb and its verbal noun. |
| 17:33 | Replace the ambiguous standalone card `तुम जान लो` with `मार डालो`; the full Hindi prohibition remains intact. |
| 17:47, 17:85, 18:56 | Restriction expressed jointly by a negative and an exception receives the correct shared ownership. Standalone negative cards remain negative. |
| 17:55 | `में से` belongs to the partitive `بَعْضَ`; the prophets noun selects `नबियों`. |
| 17:66 | `रोज़ी` belongs to the contextual bounty. The seeking verb and lexical `उसकी मेहरबानी` remain distinct. |
| 17:76 | Distinguish emphatic `इन` from a conditional or negative particle and retain the expulsion verb’s object `तुम्हें`. |
| 17:80 | Separate entering/leaving nouns from the two truthfulness nouns; preserve shared action meanings and both object suffixes. |
| 17:88, 17:94 | `तो` belongs to the conditional/temporal construction rather than a neighboring comparison or prevention word. |
| 17:104 | Split `مِن` and `بَعْدِهِ`: `उसके` belongs only to the latter; `बाद` is shared. |
| 17:107 | Share `से` with the before-it word, repairing the broken contextual card `इस पहले`. |
| 18:6 | `पर` belongs to the prefixed preposition in `بِهَٰذَا`; the following noun selects only `पैगाम`. |
| 18:23 | Share `हरगिज़` with the emphatic ending on the saying verb. |
| 18:38, 18:42, 18:65 | Restore contrast/pronoun, passive voice, and the teaching verb’s subject/object in isolated cards. |
| 18:68, 18:70, 18:74 | Distinguish understanding from preceding negation, initiating mention from contextual explanation, and taking a life from neighboring descriptors. |

Repeated **min/dun** exclusions were reviewed individually: `मेरे` or `उसके` stays with its pronoun-bearing word, while the exclusion fragment is shared. Coordinated Hindi case markers are shared without expanding reverse selection to unrelated neighbors. Conjunctions, emphasis, attached subjects and objects are restored in standalone cards where omitted; circumstantial constructions such as 18:34 retain their distinct meaning rather than mechanically translating every waw as `और`.

All **eight remaining phrase groups** were reread and retained as justified expressions. Three overbroad groups were separated: two in 17:80 and one in 17:104.

## Continuations and supplied context

Eight Hindi segments explicitly continue earlier Arabic words in 17:10, 17:51, 18:2, 18:4 and 18:24. The already-correct 17:51 source is preserved. The repeated revelation verb/book in 18:2 and 18:4 refer to 18:1. In 18:24, only `यह कहने` continues 18:23; `के` stays with the Hindi `सिवाय … के` construction.

Exactly three meaningful fragments remain neutral because their predicate is supplied by context at that location:

| Ayah | Exact supplied fragment |
| --- | --- |
| 17:7 | `हमने उन्हें भेजा` |
| 17:87 | `इस पैगाम का बना रहना` |
| 18:48 | `उनसे कहा जाएगा, “` |

Each has an explanatory note. None falsely selects a nearby Arabic word. Native tests exercise every lexical run with no selection, either neighboring selection, and either neighbor pinned. The allowlist is exact by ayah, clause bounds, text and explanation; it does not exempt arbitrary unlinked Hindi.

## Reader integration repairs

Data-only continuation tests correctly exercised the off-page word-details callback but did not establish same-page bidirectional highlighting. Inspecting the parallel review exposed the missing Para 15 page wiring. The production reader now resolves each continuation by its exact earlier word ID, including non-adjacent 18:1 → 18:4. A source may have multiple dependent readers, so selecting the revelation verb or book in 18:1 updates **both 18:2 and 18:4**. Every dependent view is invalidated, and detached relationships are removed.

The same production routing helper is called by MainActivity and the native regressions. Para 15 scans earlier displayed alignments; the existing adjacent-only policy for 30:18 and Surahs 67–77 is preserved, including null preceding readers. An absent on-page source retains the exact word-details fallback.

A real ScrollView reproduction found another integration defect: selecting the source and then scrolling to it let MainActivity’s clear-on-scroll listener immediately erase the new selection. The reader now scrolls immediately **before** selecting the source. Tests check the subsequent layout, exact selection/pin state, and that a later ordinary user scroll still clears it.

Two negative controls prove these regressions detect the defects: the old scroll order loses the selected source, and invalidating only the last child fails the 18:1 → 18:2 repaint assertion. The corrected implementation passes both scenarios.

## Structural and independent expectations

All **2,684 base/context/note triplets** match the Android runtime and expanded export. Verification checks canonical Arabic order, complete Hindi reconstruction, clause boundaries, every word’s lexical target, primary reverse owners, shared aliases and exact continuation targets. Final data contains **eight phrase groups, 61 shared segments, three neutral fragments and eight continuation segments**.

The **441 independent cases** are 114 forward slices, 103 reverse owners, 213 cards, eight continuations and three neutral fragments. All pass. The original baseline fails **333**: 69 forward, 41 reverse, 213 card, seven continuation and three neutral cases. A separate connected graph verifies five source words, seven source/child relationships and all eight continued fragments; four source cases fail against the original data.

All 213 changed effective cards have exactly one reviewed card fixture. Six precise successor expectations and 206 additions reconcile the first publication’s fixtures without silently deleting earlier assertions. The retained 17:47 private-helper expectation gains the newly justified `बस` slice. All **269 native test bodies from accepted main remain byte-identical**, including its three new Para 16 methods. Our 11 additions bring the total to 280.

The complete offline Hindi validator passes for all 6,229 authored ayahs, and the 111 existing validator controls pass. All **12 semantic mutation controls** pass, including coherent three-layer corruption, wrong primary selection despite unchanged forward owners, incorrect verb/book continuation, omission of the second dependent reader, and rollback of the newly accepted Para 16 tail or Surah 19/20 files. All other surah files and all 18:75–110 rows in three layers are preserved against accepted main `079a7cd`.

## Native execution and evidence stages

The first publication’s eight-method run passed with zero failures/errors/skips in 85.958 test seconds. Its four evidence files are preserved unchanged under `stage-one-native/`. That was stage-one evidence, before the later semantic reconciliation and production continuation repairs. It must not be treated as verification of the final product code.

The completed Para 15 run before the concurrent Para 16 merge passed **15 methods, with zero failures, errors or skips, in 87.145 test seconds**. It uses production reader classes, real MotionEvent delivery, Robolectric 4.16.1/native graphics, Android API 35, the bundled Quran font, and widths **360 and 510 pixels**. All **163 recorded input fingerprints** stayed unchanged, and all **115 assets from the actual frozen native test APK** matched that checkout. It includes all 11 new methods, both retained Para 15–16 methods, and the retained Para 21/29 connected-continuation checks. The root-level `native-receipt.json`, `final-native.xml`, log and input files retain this exact execution. All reviewed Para 15 rows and both production reader files remain identical after the merge; subsequent combined-tree evidence is recorded separately.

| Final focused coverage | Count |
| --- | ---: |
| Arabic body/opening targets per width and state | 2,684 + 8 |
| Arabic taps across widths and clear/already-selected states | 10,768 |
| Linked Hindi body/opening targets per width and layout | 5,727 + 24 |
| Linked Hindi taps/holds across widths and collapsed/expanded layouts | 46,008 |
| Independent forward checks | 228 |
| Independent reverse taps/holds | 1,336 |
| Visible changed-card cases / taps | 213 / 426 |
| Retained phrase-member cards per width | 16 |
| Continued lexical runs, checked separately | 16 |
| Neutral lexical runs, checked separately | 11 |
| Connected source Arabic / child Hindi gestures | 40 / 128 |
| Missing-source fallback gestures | 128 |
| Neutral-fragment tap/hold checks | 220 |
| Real ScrollView navigation checks | 4 |
| Legacy continuation-policy checks | 32 |

Connected tests additionally check source and child character slices, native bitmap backgrounds, every child’s invalidation, real scrolling, detachment, exact fallback, and preserved legacy routing. A note-hint false positive found during preparation is also fixed: `नकार` could match `इनकार` in a combined clause note, so Para 15 assertions now require the hint in the selected word’s own note and require that complete note to be visible.

After integrating accepted Para 16, the combined run passed **12 methods with zero failures, errors or skips in 83.863 test seconds**. It exercises both Para 15/16 exhaustive traversals at both widths, our forward/reverse/card fixtures and connected graph, all three incoming Para 16 methods, all three retained Para 16 fixture methods, and the retained shared phrase oracle. Every one of **451 recorded source/data/fixture inputs** stayed unchanged, and **115 actual frozen APK assets** matched. The incoming Para 16 assertions, including its 17 authenticated replacements and all 2,747 runtime/export card triplets, pass. The exact run is preserved under `combined-native/`; the earlier 15-method evidence is untouched.

Existing native-runner controls pass **21 serial and 32 parallel tests**, including a repeated run after the concurrent merge. Discovery finds **280 unique native methods in 62 bounded batches**, with every method scheduled exactly once. Both accepted runner files are byte-identical to `079a7cd`. The expected-failure scroll and child-invalidation reproductions, the matching passing seven-method repair run, and exact code differences are preserved in the `continuation-*` evidence and `continuation-runtime-receipt.json`.

Native simulation does not claim physical-device or AVD execution. Final full-suite and Android packaging results belong to the actual PR checks; a local focused run does not replace them.

## Preserving accepted main and historical checks

The publication boundary authenticates all **3,251 accepted-main files**, permitting exactly **13 reviewed successor paths** for source/generated assets, metadata, reader integration, native assertions and derived CI routing. Earlier accepted evidence remains unchanged. The unchanged Para 16 guard and both test suites replay from an authenticated accepted-main checkout; its Para 17/18 and earlier historical arguments and routes remain enabled. The builder’s compilation algorithm is preserved.

At the completed 82cef20 integration stage, all 19 final boundary controls passed, as did the unchanged accepted Para 17 publication guard and its seven tests, the forwarded Para 18 integration suite (18 tests), and the accepted verification suite (36 tests). The original stage-one publication evidence remains unchanged under `stage-one-publication/`. These results precede integration of the subsequently merged Para 16 work and must not be mistaken for verification of that combined tree.

The completed 82cef20 reconciliation-stage boundary evidence is preserved under `stage-two-publication/`. The combined-tree boundary adds controls for the incoming Para 16 test body, its parent-review flag, and its direct publication-test route.

The final combined-tree cycle passed all **22 publication controls**, the unchanged accepted Para 16 integration and semantic suites (**18 and 17 tests**), the retained Para 17 review (**7 tests**), the forwarded Para 18 integration and verification suites (**18 and 36 tests**), and the recursive accepted publication replay. Every replay wrapper also authenticated the current 3,251-file boundary, the 13 successors, the 269→280 native inventory, all 441 fixtures and the current semantic audit. The root-level `local-verification.json` and named logs record these observed executions. The final PR checks independently run the complete native suite and Android packaging on the published head.

## Evidence index and reproduction

- `surah-17-first-review.json`, `surah-18-first-review.json` and their original `postfix-review` companions: complete initial reading stages.
- `surah-17-reconciliation.json`, `surah-18-reconciliation.json`: every parallel-review disposition and incremental before/after row.
- `surah-17-final-review.json`, `surah-18-final-review.json`: staged final per-ayah receipts and exact final row hashes.
- `root-reading-review.json`: root’s actual reading coverage, decisions and limitations.
- `source-changes.json`, `effective-card-deltas.json`: all 116 final source changes and 213 effective runtime card changes against the original baseline.
- The named selection/card/continuation fixtures and their reconciliation record: independent expectations and precise successors.
- Structural, semantic-control, native and publication receipts: observed executions tied to their stated stages and inputs.
- `concurrent-para16-data-preservation.json` and `combined-native/`: independent preservation of the concurrent main changes and native execution on the combined tree.

From the repository root:

```bash
python3 tools/build_easy_hindi.py
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
python3 docs/easy-hindi-reviews/juz-15-deep-review-2026-12-09/verify.py
python3 docs/easy-hindi-reviews/juz-15-deep-review-2026-12-09/test_review.py
python3 docs/easy-hindi-reviews/juz-15-deep-review-2026-12-09/integration.py --current-only
python3 docs/easy-hindi-reviews/juz-15-deep-review-2026-12-09/test_integration.py
```

The integration script’s help documents authenticated predecessor replay. The workflow fetches the pinned accepted and first-publication objects, prepares the historical snapshots, and runs the retained offline, native and packaging checks.
