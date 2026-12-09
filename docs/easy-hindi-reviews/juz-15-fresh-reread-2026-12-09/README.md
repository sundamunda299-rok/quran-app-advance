# Para 15: fresh complete rereading, Hindi precision and exact taps

Review date: **9 December 2026**. Easy-Hindi data edition: **1.3.85**.

This review covers exactly **Al-Isra 17:1–111 and Al-Kahf 18:1–74**: **185 ayahs, 2,684 Arabic body words and eight opening words**. The source paragraphs, summaries, clauses, individual word meanings and teaching notes were read against the Arabic, and every primary/shared Hindi owner was traced in both directions. The executable checks supplement that reading; they do not replace semantic review.

The original reading baseline was `079a7cd8834f3fbb2105a865ed2def12ebc937e3`. During the work, **PR #192** merged another Para 15 review into main at `3494c42760bf614c649965ddd54f609eb302202b`. That newer commit is the **publication and preservation baseline**. Every overlapping source change was compared before integration. Valid incoming prose, word meanings, continuation mappings, production reader repairs and historical tests are retained.

## Reading evidence and its limits

Three primary ranges were read in full: 17:1–55 by `root`, 17:56–111 by `audit_isra_late`, and 18:1–74 by `audit_kahf`. Primary reading included every Arabic token, complete Hindi paragraph, summary, clause, base/context meaning, teaching note and ownership segment. Archived Hindi Omari, English Saheeh and/or Urdu Jalandhari translations supplied comparison material; the Quranic Arabic Corpus was consulted for grammatical questions.

A separate reviewer read all Arabic/base/context/Hindi-owner sequences and complete paragraphs, summaries and clause notes in each range. Changed teaching-note triplets were compared individually. We do **not** claim that every unchanged generic teaching note was read twice. Root read the full final Kahf sequence, then its incremental changes; the Kahf reviewer independently checked all 22 rows altered during that final cross-review. The interaction reviewer also caught two dropped incoming base fields and an overbroad participle subject before any successor expectations were accepted.

[`reading-ledger.json`](reading-ledger.json) has one ordered record for every ayah, with actual reviewer identities, specific reading focus, canonical word count and before/after source hashes. [`reading-stages/`](reading-stages/) distinguishes initial drafts, three-way decisions and final readings. Stage hashes are historical evidence, not claims that an earlier candidate equals the final data.

This is an **AI editorial and engineering review**, not human scholar certification. Native execution uses Robolectric with Android API 35 and native graphics; it is not a physical-phone test or a guarantee about every device/font configuration.

## Actual changes

Counts below compare the final data with the **newer accepted main, `3494c427`**. They therefore exclude improvements already supplied by PR #192.

| Measure | Count |
| --- | ---: |
| Changed authored ayahs | 147 |
| Changed Android runtime ayahs | 144 |
| Changed expanded-export ayahs | 144 |
| Changed full Hindi paragraphs | 18 |
| Changed effective runtime word-card triplets | 308 |
| Cards with changed base meaning | 219 |
| Cards with changed contextual meaning | 138 |
| Cards with changed teaching note | 278 |

Card categories overlap. Explicit authored card metadata that already matched compiled output accounts for the three source-only row changes. Relative to the **original** reading baseline, 161 source rows, 160 runtime/export rows, 25 full paragraphs and 448 effective runtime cards changed. Those larger numbers include the concurrent accepted review and are not presented as this publication's new work. Complete differences are in [`change-summary.json`](change-summary.json) and [`word-card-deltas.json`](word-card-deltas.json).

### Full-paragraph refinements

| Ayah | Final improvement |
| --- | --- |
| 17:16 | `ऐशो-आराम में रहने वाले` precisely describes the affluent people; the note distinguishes the command from their subsequent disobedience. |
| 17:64 | `घुड़सवार` makes the cavalry meaning explicit; both cavalry and foot companions retain the shared possessive. |
| 17:70 | `कहीं ऊँचा दर्जा` replaces the awkward comparative wording. |
| 17:73, 17:76 | `सचमुच` restores the emphatic construction. |
| 17:75 | `मौत के बाद` makes the second punishment setting clear. |
| 17:79 | `तारीफ़ किए जाने वाले दर्जे` accurately expresses the praised status. |
| 17:93 | `तुम्हारे चढ़ने का … यक़ीन नहीं करेंगे` correctly identifies the object of disbelief. |
| 18:5 | Ordinary Hindi expresses lack of knowledge and the seriousness of the claim. |
| 18:9, 10, 11, 16, 17, 21, 25 | `गुफ़ा` replaces `ग़ार`, with the necessary Hindi gender changes. In 18:17, the protective helper is also clearer. |
| 18:50 | `ज़ुल्म करने वालों के लिए` preserves the prefixed preposition; the substitute is a noun, without inventing a separate choosing verb. |
| 18:56 | Normalize `ख़ुशख़बरी` spelling. |

All 167 other full Hindi paragraphs remain byte-identical as text to accepted main. Existing sound wording was retained, including incoming improvements at 17:5, 17:30, 17:38, 18:8, 18:19 and 18:67.

### Representative word and tap corrections

| Reference | Exact distinction now preserved |
| --- | --- |
| 17:4, 17:19 | Shared subjects/actions are limited to the words that actually encode them; an action and its verbal noun have separate individual cards. |
| 17:17 | `कितनी ही` expresses the counting relation; the generations noun alone owns `पीढ़ियाँ`. |
| 17:33, 18:74 | The killing verb also selects the `जान` part of the Hindi expression `जान लेना`; the noun retains primary reverse ownership. The base card cannot be mistaken for “know.” |
| 17:34 | The method pronoun is distinguished from a Hindi copula, and the orphan-benefit reference has its own owner. |
| 17:80, 17:84 | Entry/exit and truthfulness, and distinct pronouns, retain separate cards and precise selection. |
| 18:28 | The final `जिसका` shares the relative-person reference; `काम` remains with its local noun. |
| 18:32 | One written `हमने` is shared with all three finite first-person plural verbs. |
| 18:37 | Circumstantial `وَهُوَ` means “while he”; it selects the companion reference and the Hindi circumstance marker, without taking the possessor or `ने`. |
| 18:63 | Both object suffixes in `أَنسَىٰنِيهُ` are restored; only the relevant `उसका` reference is shared with the forgetting verb. |
| 18:64 | The seeking verb has its own first-person subject; the preceding verb supplies the past/progressive context. |
| 18:8 | A plural participle is **not** treated as a first-person suffix. `हम` stays with the explicit pronoun; the justified emphasis is shared. |

The circumstantial analysis at 18:37 and the two objects/first-person seeking forms at 18:63–64 were checked against the [Corpus grammar](https://corpus.quran.com/grammar.jsp?chapter=18&verse=37) and [Corpus morphology](https://corpus.quran.com/wordbyword.jsp?chapter=18&verse=63). Further source-specific references appear in the range ledgers. Individual words inside all **seven retained genuine phrase groups** retain explicit base/context/note cards; grouping does not conceal missing lexical meanings.

## Supplied Hindi and earlier-ayah continuations

Exactly **six meaningful supplied spans** have no local Arabic owner:

| Ayah | Exact supplied text |
| --- | --- |
| 17:7 | `हमने उन्हें भेजा` |
| 17:60 | `याद करो,` |
| 17:87 | `इस पैगाम का बना रहना` |
| 18:38 | `कहता हूँ,` |
| 18:48 | `उनसे कहा जाएगा, “` |
| 18:60 | `याद करो,` |

Each has a visible explanation. Tapping these spans must not falsely select a neighboring word or disturb an existing selection/pin. Their allowlist is exact by ayah, clause bounds, text and explanation; it does not permit arbitrary unlinked Hindi.

The **eight continued segments** in 17:10, 17:51, 18:2, 18:4 and 18:24 retain exact earlier Arabic IDs. For example, 17:10's reporting phrase continues 17:9 word 8; the book/descent in 18:2 and 18:4 continue 18:1. At 18:24, only `यह कहने` continues 18:23, while `के` remains with the local exception construction.

PR #192's production reader repairs remain byte-identical: exact on-page source lookup, nonadjacent sources, multiple dependent readers, repaint/detach handling, and scrolling before source selection. The retained connected-reader regressions exercise those real integration paths, not only a callback in an isolated view. This follow-up does not claim authorship of those incoming Java repairs.

## Executable evidence

The current source compiler and structural gate verify all **185 ayahs, 2,684 exact canonical words, 2,684 runtime/export card triplets, 284 authored clauses and 402 rendered clauses**. The final data has seven phrase groups, 102 shared Hindi segments, six neutral spans and eight continuation spans. All **36 out-of-scope Kahf ayahs, 18:75–110, are preserved in all three layers**.

The fresh independently authored expectations comprise **159 full forward selections, 154 primary reverse targets, 99 word cards, eight continuations and six neutral spans**. They are hand-authored semantic expectations, not targets copied automatically from the final alignment. Native traversal additionally delivers real MotionEvents to every canonical word and every linked Hindi lexical target at widths **360 and 510 pixels**, with different selection states, collapsed/expanded layouts, tap and long press.

Historical expectations are preserved through exact, authenticated successor records: 68 inherited cards, six forward cases and three reverse cases change for documented semantic reasons. Original fixture files remain untouched. Of the 280 accepted native test bodies, **279 remain byte-identical**; the only current-body successor changes the exact neutral-span total from three to six. All 280 original bodies remain intact in the authenticated historical checkout. Six additional tests bring the complete suite to **286 methods**.

The full offline Hindi build passes for **6,229 authored ayahs plus the seven existing Fatiha ayahs**. All **426 independent cases** pass against source, runtime and expanded views. All **20 semantic controls** pass, including 18 deliberate corruption/preservation negatives: wrong reverse ownership despite unchanged forward owners, an over-shared causative verb, missing words, card divergence, invented neutral links, wrong/missing continuations and out-of-scope changes. See [`semantic-results.json`](semantic-results.json), [`semantic-controls.log`](semantic-controls.log) and the seven frozen input hashes in [`finalreviewed-inputs.json`](finalreviewed-inputs.json).

The final focused native run passes **all 26 requested methods**, each executed once across three fresh JVM batches, with **zero failures, errors or skips**. It includes all six new methods, all eleven incoming Para 15 production/connected-page regressions, and nine retained combined, Para 16 and legacy-continuation regressions. All **454 recorded input fingerprints remain unchanged** before and after the run. See [`native-focused/receipt.json`](native-focused/receipt.json) and its XML/log/input files.

The exhaustive traversal covers **10,768 Arabic taps** across both widths and clear/prior-selection states, and **46,032 linked Hindi tap/hold gestures** across both widths and both layouts. The exact neutral checks perform **340 gestures** across five selection/pin states; the continuation checks perform **128 gestures**. These coverage categories overlap other fixture/regression methods and must not be added as counts of unique words. All 2,684 Android-loaded card triplets and 1,664 explicit authored card fields also match their reviewed data.

The complete **286-method publication suite** remains a separate CI gate. Baseline-native results are explicitly separated and must not be mistaken for evidence about the final product. The publication receipt records the reviewed current tree and exact accepted predecessor.

## Reproducing the checks

```bash
python -B tools/build_easy_hindi.py
python -B docs/easy-hindi-reviews/juz-15-fresh-reread-2026-12-09/verify.py
python -B docs/easy-hindi-reviews/juz-15-fresh-reread-2026-12-09/test_review.py
python -B docs/easy-hindi-reviews/juz-15-fresh-reread-2026-12-09/integration.py
python -B docs/easy-hindi-reviews/juz-15-fresh-reread-2026-12-09/test_integration.py
```

The publication guard authenticates the 3,339-file accepted tree, keeps unrelated files and prior metadata fixed, and routes every historical command to its unmodified accepted checkout. Current semantic checks always run on current data. The workflow retains the full native suite, offline/content checks, Android debug/release packaging and lint, and both historical replay jobs.
